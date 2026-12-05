"""S198 (c): the Ultra Nano Cap price band is built nightly and collected into a store of its own.

The band (scripts/build_ultra_nano_band.py) is every main-board stock of ₹800 Cr or more outside the Nifty 1000, by
src/engine/ultra_nano.py's rule; scripts/sync_screener.py fetches the stocks it does not already collect into
screener_ultra_nano.parquet, never into the store the app loads, and stops starting groups at its time budget.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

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
        ("SUSP", "EQ", 1_100 * CR, "Suspended", "Susp Ltd"),        # not Listed
    ])
    out = band.build_band(caps, {"BIGIN1000"}, {"WASELIG": "eligible"}, date(2026, 12, 4))
    assert list(out.columns) == band.COLUMNS
    assert list(out["Symbol"]) == ["ELIG", "BOTH", "PRICED", "WASELIG"]
    assert dict(zip(out["Symbol"], out["State"])) == {
        "ELIG": "eligible", "BOTH": "eligible", "PRICED": "priced", "WASELIG": "tracked"}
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


def _wire(monkeypatch, tmp_path, store_symbols=("OLD1",)):
    path = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["NEW1", "NEW2", "OLD1", "GONE"], "Series": "EQ", "MarketCapCr": 1.0,
                  "State": "priced", "AsOf": "2026-12-04"}).to_csv(path, index=False)
    store = tmp_path / "screener_ultra_nano.parquet"
    days = pd.bdate_range("2026-11-02", "2026-11-27")
    _frame(store_symbols, days).to_parquet(store)
    calls = {"new": [], "old": []}

    def new_history(group, ids):
        calls["new"].append(list(group))
        return _frame([s for s in group if s != "GONE"], days), ids, []

    def universe(group, days=None, ids=None, delay_s=None):
        calls["old"].append(list(group))
        return _frame([s for s in group if s != "GONE"], pd.bdate_range("2026-11-30", "2026-12-03")), ids, []

    monkeypatch.setattr(sync_screener, "fetch_new_history", new_history)
    monkeypatch.setattr(sync_screener.sl, "fetch_universe", universe)
    monkeypatch.setattr(sync_screener.metrics, "snapshot", lambda: {"facts": {}})
    return path, store, calls


def test_the_band_goes_to_its_own_store_new_stocks_with_full_history(monkeypatch, tmp_path, capsys):
    path, store, calls = _wire(monkeypatch, tmp_path, store_symbols=("OLD1", "GONE"))
    app_store = tmp_path / "screener_prices.parquet"
    monkeypatch.setattr(sync_screener.sl, "SCREENER_PRICES_FILE", str(app_store))
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), store=str(store),
                               now=lambda: started + timedelta(minutes=40))
    assert calls["new"] == [["NEW1", "NEW2"]] and calls["old"] == [["OLD1", "GONE"]]   # largest first
    closes = sync_screener.sl.closes(pd.read_parquet(store))
    assert {"NEW1", "NEW2", "OLD1"} <= set(closes.columns)
    assert closes.index.max() == pd.Timestamp("2026-12-03")
    assert not app_store.exists()                      # the store the app loads is never written
    out = capsys.readouterr().out
    assert "Ultra Nano band (S198 c): 4 stocks" in out
    assert "served 3 (2 new" in out and "not served 1: ['GONE']" in out and "not reached tonight 0" in out


def test_the_band_starts_no_group_past_its_budget(monkeypatch, tmp_path, capsys):
    path, store, calls = _wire(monkeypatch, tmp_path)
    before = store.read_bytes()
    started = datetime(2026, 12, 4, 19, 0)
    sync_screener.collect_band([], {}, started, path=str(path), store=str(store),
                               now=lambda: started + timedelta(minutes=sync_screener.BAND_BUDGET_MIN))
    assert calls == {"new": [], "old": []}
    assert store.read_bytes() == before
    assert "not reached tonight 4 (the 70-minute budget)" in capsys.readouterr().out


def test_the_nightly_job_runs_the_band_after_the_app_store_is_written():
    src = open(sync_screener.__file__, encoding="utf-8").read()
    run = src[src.index("def run()"):]
    assert run.index("sl.merge_into_store(frame, rebased=rebased)") < run.index("collect_band(")
    assert run.index("collect_band(") < run.index("_validate_current_price_coverage(symbols, c)")


def test_no_band_step_can_hold_back_the_app_store():
    """The band's fold runs inside the main fold step, under `set -e`: a failure there must be a warning, or the sync
    step after it is skipped. Its publish has its own step that never fails the job."""
    wf = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "screener_sync.yml").read_text(encoding="utf-8")
    fold = wf[wf.index("--store data_cache/screener_ultra_nano.parquet"):]
    assert fold[:fold.index("else")].rstrip().endswith('the band continues from the cache."')
    publish = wf[wf.index("- name: Publish the Ultra Nano band store"):wf.index("- name: Commit the company id map")]
    assert "exit 1" not in publish and "if: always()" in publish
