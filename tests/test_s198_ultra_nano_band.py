"""S198 (c), (e) D1: the Ultra Nano Cap price band is built nightly and collected into the store the app loads.

The band (scripts/build_ultra_nano_band.py) is every main-board stock of ₹800 Cr or more outside the Nifty 1000, by
src/engine/ultra_nano.py's rule. scripts/sync_screener.py fetches the stocks it does not already collect, after the
night's prices are stored, and starts no group past its time budget. From 7-8 Dec 2026 to D1 the band had a store of
its own (screener_ultra_nano.parquet); the sync folds it into the main store once and removes it (fold_band_store),
so the January ranking finds a joiner's ten years where it reads.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import build_ultra_nano_band as band
from scripts import sync_screener

CR = 1e7


def _caps(rows):
    return pd.DataFrame(rows, columns=["symbol", "series", "mcap", "category", "security"])


def test_the_band_follows_the_ultra_nano_rule():
    caps = _caps([
        ("BIGIN1000", "EQ", 3_000 * CR, "Listed", "Big Ltd"),       # in the Nifty 1000: its own system
        ("ELIG", "EQ", 1_500 * CR, "Listed", "Elig Ltd"),           # eligible
        ("BOTH", "BE", 1_200 * CR, "Listed", "Both Ltd"),           # EQ kept before BE
        ("BOTH", "EQ", 1_200 * CR, "Listed", "Both Ltd"),
        ("PRICED", "EQ", 900 * CR, "Listed", "Priced Ltd"),         # ₹800-1,000 Cr: priced
        ("WASELIG", "EQ", 600 * CR, "Listed", "Was Ltd"),           # was eligible: tracked to ₹500 Cr
        ("SMALL", "EQ", 600 * CR, "Listed", "Small Ltd"),           # never a member: below ₹800 Cr
        ("NIFTYBEES", "EQ", 5_000 * CR, "Listed", "Nifty ETF"),     # a fund
        ("SMEONE", "SM", 2_000 * CR, "Listed", "SME Ltd"),          # SME board
        ("SUSP", "EQ", 1_100 * CR, "Suspended", "Susp Ltd"),        # neither Listed nor Permitted
        ("KOVAI", "EQ", 1_050 * CR, "Permitted", "Kovai Ltd"),      # listed on BSE, traded on NSE by permission (F97)
    ])
    out = band.build_band(caps, {"BIGIN1000"}, {"WASELIG": "eligible"}, date(2026, 12, 4))
    assert list(out.columns) == band.COLUMNS
    assert list(out["Symbol"]) == ["ELIG", "BOTH", "KOVAI", "PRICED", "WASELIG"]
    assert dict(zip(out["Symbol"], out["State"])) == {
        "ELIG": "eligible", "BOTH": "eligible", "KOVAI": "eligible", "PRICED": "priced", "WASELIG": "tracked"}
    assert out.set_index("Symbol").loc["BOTH", "Series"] == "EQ"
    assert set(out["AsOf"]) == {"2026-12-04"}
    assert out.set_index("Symbol").loc["PRICED", "MarketCapCr"] == 900.0


def test_a_short_band_is_refused_and_a_first_one_is_not():
    assert band.shrink_refusal(70, 100, 0.20).startswith("::error::ULTRA NANO BAND")
    assert band.shrink_refusal(80, 100, 0.20) is None
    assert band.shrink_refusal(5, 0, 0.20) is None


def test_the_band_list_skips_what_is_collected_above(tmp_path):
    path = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["AAA", "BBB", "DUMMYX", "CCC"], "Series": "EQ", "MarketCapCr": 1.0,
                  "State": "priced", "AsOf": "2026-12-04"}).to_csv(path, index=False)
    names, as_of = sync_screener.band_symbols(["BBB"], str(path))
    assert names == ["AAA", "CCC"] and as_of == "2026-12-04"
    pd.DataFrame({"Symbol": ["ZED", "ABC"], "AsOf": "2026-12-04"}).to_csv(path, index=False)
    assert sync_screener.band_symbols([], str(path))[0] == ["ZED", "ABC"]     # the list's order, largest first
    assert sync_screener.band_symbols([], str(tmp_path / "missing.csv")) == ([], "")


def _frame(symbols, dates):
    cols = pd.MultiIndex.from_product([list(symbols), ["Close", "Volume"]])
    return pd.DataFrame(np.ones((len(dates), len(cols))), index=pd.DatetimeIndex(dates), columns=cols)


STORE_DAYS = pd.bdate_range("2026-11-02", "2026-12-03")


def _nse(symbols, value=1.0, days=STORE_DAYS):
    """NSE's adjusted closes as band_nse_closes returns them: dates x symbols."""
    return pd.DataFrame(value, index=pd.DatetimeIndex(days), columns=list(symbols), dtype=float)


def _wire(monkeypatch, tmp_path, store_symbols=("OLD1",)):
    path = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["NEW1", "NEW2", "OLD1", "GONE"], "Series": "EQ", "MarketCapCr": 1.0,
                  "State": "priced", "AsOf": "2026-12-04"}).to_csv(path, index=False)
    store = tmp_path / "screener_prices.parquet"
    _frame(store_symbols, STORE_DAYS).to_parquet(store)
    calls = {"new": [], "old": []}

    def new_history(group, ids):
        calls["new"].append(list(group))
        # A weekly point on a Saturday the store has no row for (the 8 Dec band added 238 such sessions).
        days = pd.bdate_range("2026-11-02", "2026-11-27").append(pd.DatetimeIndex(["2026-11-28"]))
        return _frame([s for s in group if s != "GONE"], days), ids, []

    def universe(group, days=None, ids=None, delay_s=None):
        calls["old"].append(list(group))
        return _frame([s for s in group if s != "GONE"], pd.bdate_range("2026-11-23", "2026-12-03")), ids, []

    monkeypatch.setattr(sync_screener, "fetch_new_history", new_history)
    monkeypatch.setattr(sync_screener.sl, "fetch_universe", universe)
    monkeypatch.setattr(sync_screener.metrics, "snapshot", lambda: {"facts": {}})
    return path, store, calls


def test_the_band_goes_into_the_main_store_new_stocks_with_full_history(monkeypatch, tmp_path, capsys):
    path, store, calls = _wire(monkeypatch, tmp_path, store_symbols=("OLD1", "GONE", "TCS"))
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band(["TCS"], {}, started, path=str(path), store=str(store),
                               now=lambda: started + timedelta(minutes=40), nse=_nse(["NEW1", "NEW2", "OLD1"]))
    assert calls["new"] == [["NEW1", "NEW2"]] and calls["old"] == [["OLD1", "GONE"]]   # largest first
    closes = sync_screener.sl.closes(pd.read_parquet(store))
    assert {"NEW1", "NEW2", "OLD1", "TCS"} <= set(closes.columns)      # the night's own stocks stay
    assert list(closes.index) == list(STORE_DAYS)                     # the store's own dates: the Saturday is not added
    out = capsys.readouterr().out
    assert "store after the band: 24 sessions x 5 stocks, +0 new session(s)" in out
    assert "held back 0: []" in out and "1 session(s) the store has no row for left out" in out
    assert "Ultra Nano band (S198 c): 4 stocks" in out
    assert "served 3 (2 new" in out and "not served 1: ['GONE']" in out and "not reached tonight 0" in out


def test_without_a_path_the_band_writes_the_store_the_app_loads(monkeypatch, tmp_path):
    path, store, _ = _wire(monkeypatch, tmp_path)
    monkeypatch.setattr(sync_screener.sl, "SCREENER_PRICES_FILE", str(store))
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), now=lambda: started,
                               nse=_nse(["NEW1", "NEW2", "OLD1"]))
    assert {"NEW1", "NEW2"} <= set(sync_screener.sl.closes(pd.read_parquet(store)).columns)


def test_a_stock_off_nses_close_is_not_written_and_keeps_its_cells(monkeypatch, tmp_path, capsys):
    """Screener served BSE's close for 37 band stocks from 23 Oct to 4 Dec 2026 (ALLCARGO 26 Nov: 9.12, NSE 9.13)."""
    path, store, _ = _wire(monkeypatch, tmp_path)
    _store(store, {"OLD1": 2.0}, STORE_DAYS)                    # stored: NSE's close
    nse = _nse(["NEW1", "OLD1"], 2.0).assign(NEW1=1.0)          # NEW1 matches; NEW2 and OLD1 come back a paisa off
    nse["NEW2"] = 1.01
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), store=str(store), now=lambda: started, nse=nse)
    closes = sync_screener.sl.closes(pd.read_parquet(store))
    assert "NEW1" in closes and "NEW2" not in closes
    assert closes["OLD1"].eq(2.0).all()                           # held: the stored cells stay
    out = capsys.readouterr().out
    assert "held back 2: ['NEW2', 'OLD1']" in out
    assert "::warning::Ultra Nano band: 2 stock(s) not written tonight" in out


def test_the_check_needs_a_quarter_of_five_sessions(tmp_path):
    days = pd.bdate_range("2026-11-16", "2026-12-04")             # 15 sessions, all inside the 21 days
    frame = _frame(["A", "B", "C", "D"], days)
    nse = _nse(["A", "B", "C"], 1.0, days)
    nse.loc[days[-3:], "A"] = 1.02                                # 3 of 15 off: 20%, written
    nse.loc[days[-4:], "B"] = 1.02                                # 4 of 15 off: 27%, held
    nse.loc[days[:-4], "C"] = np.nan                              # 4 sessions with both: not judged, written
    assert sync_screener.band_check(frame, nse) == (["B"], ["C", "D"])
    older = _frame(["E"], pd.bdate_range("2026-10-01", "2026-11-13")).join(_frame(["F"], days), how="outer")
    off = _nse(["E", "F"], 1.0, older.index)
    off.loc[:"2026-11-13", "E"] = 5.0                             # off only before the newest 21 days: not judged
    assert sync_screener.band_check(older, off) == ([], ["E"])
    assert sync_screener.band_check(frame.iloc[:0], nse) == ([], [])


def test_nses_close_is_adjusted_for_a_split_as_screener_adjusts_it(monkeypatch):
    """KAPSTON on 14 Dec: Screener 106.68 against NSE's raw 533.40, a 1:5 split; the check compares adjusted closes."""
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "load", lambda *a, **k: None)          # no committed actions in a test
    days = pd.bdate_range("2026-11-16", "2026-12-04")
    raw = [533.40] * 10 + [106.70] * 5
    prices = pd.DataFrame({"date": days, "mkt": "N", "series": "EQ", "symbol": "KAPSTON", "close": raw,
                           "prev_close": raw, "high": raw, "low": raw, "volume": 1.0, "value": 1.0})
    actions = pd.DataFrame([{"symbol": "KAPSTON", "series": "EQ", "kind": "split", "ex_date": days[10],
                             "purpose": "FACE VALUE SPLIT (SUB-DIVISION) - FROM RS 10/- PER SHARE TO RS 2/- PER SHARE",
                             "price_factor": 0.2, "face_value": 2.0}])
    seen = {}

    def read(start, end):
        seen["window"] = (start, end)
        return prices, actions

    nse = sync_screener.band_nse_closes(days[0].date(), days[-1].date(), read=read)
    assert seen["window"] == (days[0].date(), days[-1].date())
    assert nse["KAPSTON"].iloc[0] == pytest.approx(106.68, abs=0.001)
    screener = _frame(["KAPSTON"], days) * 0 + 106.68
    screener.loc[days[10]:, ("KAPSTON", "Close")] = 106.70
    assert sync_screener.band_check(screener, nse) == ([], [])
    assert sync_screener.band_check(screener * 5, nse)[0] == ["KAPSTON"]  # the raw, unadjusted series is held


def test_without_nses_closes_nothing_is_fetched_folded_or_written(monkeypatch, tmp_path, capsys):
    assert sync_screener.band_nse_closes(date(2026, 11, 1), date(2026, 12, 4), read=lambda s, e: None) is None
    path, store, calls = _wire(monkeypatch, tmp_path)
    before = store.read_bytes()
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), store=str(store), now=lambda: started, nse=None)
    band_store = tmp_path / "screener_ultra_nano.parquet"
    _store(band_store, {"NEW1": 1.0}, STORE_DAYS)
    assert sync_screener.fold_band_store(str(band_store), str(store), nse=None) == []
    assert calls == {"new": [], "old": []} and store.read_bytes() == before and band_store.exists()
    out = capsys.readouterr().out
    assert "Ultra Nano band not fetched tonight" in out and "band store not folded tonight" in out


def _store(path, values: dict, days):
    cols = pd.MultiIndex.from_product([list(values), ["Close", "Volume"]])
    data = np.column_stack([np.full(len(days), v) for v in values.values() for _ in (0, 1)])
    pd.DataFrame(data, index=pd.DatetimeIndex(days), columns=cols).to_parquet(path)


def test_the_retired_band_store_is_folded_in_once_and_removed(tmp_path, capsys):
    days = pd.bdate_range("2026-11-02", "2026-11-27")
    main, band_store = tmp_path / "screener_prices.parquet", tmp_path / "screener_ultra_nano.parquet"
    _store(main, {"TCS": 4000.0, "OLD1": 1.0}, days)
    # The band's copy has a Saturday the main store has no row for; NEW3 is off NSE's close, NEW4 has no NSE close.
    _store(band_store, {"OLD1": 5.0, "NEW1": 7.0, "NEW2": 9.0, "NEW3": 3.0, "NEW4": 4.0},
           days.append(pd.DatetimeIndex(["2026-11-28"])))
    nse = _nse(["OLD1", "NEW1", "NEW2", "NEW3"], 0.0, days).assign(OLD1=1.0, NEW1=7.0, NEW2=9.0, NEW3=3.1)
    assert sync_screener.fold_band_store(str(band_store), str(main), nse=nse) == ["NEW1", "NEW2"]
    closes = sync_screener.sl.closes(pd.read_parquet(main))
    assert closes["OLD1"].eq(1.0).all()                 # a stock the main store holds keeps its own series
    assert closes["NEW1"].eq(7.0).all() and closes["TCS"].eq(4000.0).all()
    assert list(closes.index) == list(days)             # the store's own dates
    assert "NEW3" not in closes and "NEW4" not in closes  # left to tonight's fetch
    assert not band_store.exists()
    out = capsys.readouterr().out
    assert "2 stocks added" in out and "held by the NSE check 1 ['NEW3'], not judged 1 ['NEW4']" in out
    before = main.read_bytes()
    assert sync_screener.fold_band_store(str(band_store), str(main), nse=nse) == []   # gone: nothing to fold
    _store(band_store, {"NEW1": 3.0}, days)                                       # the release copy again
    assert sync_screener.fold_band_store(str(band_store), str(main), nse=nse) == []
    assert main.read_bytes() == before and not band_store.exists()


def test_the_band_starts_no_group_past_its_budget(monkeypatch, tmp_path, capsys):
    path, store, calls = _wire(monkeypatch, tmp_path)
    before = store.read_bytes()
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), store=str(store),
                               now=lambda: started + timedelta(minutes=sync_screener.BAND_BUDGET_MIN),
                               nse=_nse(["NEW1"]))
    assert calls == {"new": [], "old": []}
    assert store.read_bytes() == before
    assert "not reached tonight 4 (the 70-minute budget)" in capsys.readouterr().out


def test_the_nightly_job_runs_the_band_after_the_app_store_is_written():
    src = open(sync_screener.__file__, encoding="utf-8").read()
    run = src[src.index("def run()"):]
    # S310 (audit U04-02): NSE's closes are read before the write, to check the extras; the band still writes after it.
    assert run.index("nse_for_checks()") < run.index("hold_extras_off_nse(")
    assert run.index("hold_extras_off_nse(") < run.index("sl.merge_into_store(frame, rebased=rebased, weekly=deep)")
    assert run.index("sl.merge_into_store(frame, rebased=rebased, weekly=deep)") < run.index("fold_band_store(nse=nse)")
    assert run.index("fold_band_store(nse=nse)") < run.index("collect_band(")
    assert run.index("collect_band(") < run.index("_validate_current_price_coverage(symbols, c)")


def test_no_band_step_can_hold_back_the_app_store():
    """The retired band store's fold runs inside the main fold step, under `set -e`: a failure there must be a warning,
    or the sync step after it is skipped. Nothing publishes the band store any more (D1)."""
    wf = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "screener_sync.yml").read_text(encoding="utf-8")
    fold = wf[wf.index("--store data_cache/screener_ultra_nano.parquet"):]
    assert fold[:fold.index("else")].rstrip().endswith('the band refetches what it lacks."')
    assert "Publish the Ultra Nano band store" not in wf
    sync_step = wf[wf.index("- name: Run screener sync"):]
    sync_step = sync_step[:sync_step.index("run: python scripts/sync_screener.py")]
    assert all(f"{k}: ${{{{ secrets.{k} }}}}" in sync_step for k in
               ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_ENDPOINT", "R2_BUCKET"))
    assert not [line for line in wf.splitlines() if "release upload" in line and "ultra_nano" in line]
