"""S310, the 23 Dec 2026 audit's Screener-price findings (docs/archive/AUDIT_2026-12-23.md section 5).

F2 (U04-02): the extras (from 31 Dec the Ultra Nano list) get the band's per-stock NSE check before they are written,
from the 1 Jan 2027 session (the 30 Dec signal and the 31 Dec fill run as before). A held stock then gets NSE's close
after the write (S324, tests/test_s324_nse_close_for_extras.py).
(F3, U04-03, the catch-up and a walk cut short, is deferred: the store alone cannot tell it from a smaller universe.)
F4 (U04-05): today's close is judged settled at the walk's start, in IST, at both call sites.
F5 (U04-04): a former member's committed NSE tail is kept when the rebuild's Screener series comes back shorter.
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime

import numpy as np
import pandas as pd

from scripts import sync_screener as sync
from src.core.market_time import INDIA_TZ

DAYS = pd.bdate_range("2027-01-04", "2027-01-22")      # 15 sessions, all inside the check's 21 days
JAN = date(2027, 1, 22)                                   # a run's IST date once the check has started


def _frame(values: dict[str, float], days=DAYS) -> pd.DataFrame:
    cols = pd.MultiIndex.from_tuples([(s, f) for s in values for f in ("Close", "Volume")])
    data = [[v if f == "Close" else 1000.0 for s, v in values.items() for f in ("Close", "Volume")] for _ in days]
    return pd.DataFrame(data, index=pd.DatetimeIndex(days), columns=cols)


def _nse(values: dict[str, float], days=DAYS) -> pd.DataFrame:
    return pd.DataFrame({s: float(v) for s, v in values.items()}, index=pd.DatetimeIndex(days))


# ── F2: the extras' NSE check ────────────────────────────────────────────────

def test_an_extra_off_nses_close_is_held_and_the_rest_written():
    """31 of the 37 stocks Screener served BSE's close for (23 Oct-4 Dec 2026) are on the January Ultra Nano list."""
    frame = _frame({"TCS": 3.0, "GOOD": 1.0, "BSECLOSE": 9.12, "NEWBIE": 5.0})
    nse = _nse({"TCS": 3.5, "GOOD": 1.0, "BSECLOSE": 9.13}, DAYS)
    nse.loc[DAYS[:-3], "NEWBIE"] = np.nan                       # 3 sessions with both: not judged, written
    nse.loc[DAYS[-3:], "NEWBIE"] = 5.0
    out, held = sync.hold_extras_off_nse(frame, ["GOOD", "BSECLOSE", "NEWBIE", "NOTSERVED"], nse, today=JAN)
    assert held == ["BSECLOSE"]
    # Only the extras are judged: TCS (the 750) is off here too, and is written as before (the S92 vote judges it).
    assert sorted(set(out.columns.get_level_values(0))) == ["GOOD", "NEWBIE", "TCS"]


def test_a_held_extra_keeps_its_stored_rows(tmp_path, capsys):
    store = tmp_path / "screener_prices.parquet"
    _frame({"BSECLOSE": 9.13, "GOOD": 1.0}).to_parquet(store)      # stored: NSE's close
    tonight = _frame({"BSECLOSE": 9.12, "GOOD": 1.01})
    out, held = sync.hold_extras_off_nse(tonight, ["BSECLOSE", "GOOD"], _nse({"BSECLOSE": 9.13, "GOOD": 1.01}),
                                         today=JAN)
    sync.sl.merge_into_store(out, path=str(store))
    closes = sync.sl.closes(pd.read_parquet(store))
    assert held == ["BSECLOSE"] and closes["BSECLOSE"].eq(9.13).all() and closes["GOOD"].eq(1.01).all()
    said = capsys.readouterr().out
    assert "Extra universe NSE check (S310): newest 21 days, 2 of 2 judged; held back 1: ['BSECLOSE']" in said
    assert "::warning::Extra universe: 1 stock(s) not written tonight" in said


def test_the_check_starts_with_the_1_jan_2027_session(capsys):
    """A held extra has no close that night, and on a signal night it is not bought or is sold (L4): the 30 Dec 2026
    signal and the 31 Dec fill are written as before; the owner confirms the rule before the 28 Jan signal."""
    assert date(2027, 1, 1) == sync.EXTRAS_CHECK_FROM
    nse = _nse({"BSECLOSE": 9.13}, pd.bdate_range("2026-12-14", "2027-01-08"))
    dec = _frame({"BSECLOSE": 9.12}, pd.bdate_range("2026-12-14", "2026-12-31"))
    assert sync.hold_extras_off_nse(dec, ["BSECLOSE"], nse, today=date(2026, 12, 31)) == (dec, [])
    # The 31 Dec night started after midnight IST (GitHub's late start, the 00:07 or 02:07 IST slot): still as before.
    assert sync.hold_extras_off_nse(dec, ["BSECLOSE"], nse, today=date(2027, 1, 1)) == (dec, [])
    said = capsys.readouterr().out
    assert said.count("Extra universe NSE check (S310): starts with the 01 Jan 2027 session; tonight's newest is "
                      "2026-12-31, so the extras are written unchecked, as before.") == 2
    assert "::warning::" not in said
    jan = _frame({"BSECLOSE": 9.12}, pd.bdate_range("2026-12-14", "2027-01-01"))
    out, held = sync.hold_extras_off_nse(jan, ["BSECLOSE"], nse, today=date(2027, 1, 1))
    assert held == ["BSECLOSE"] and out.shape[1] == 0


def test_without_nses_closes_the_extras_are_written_unchecked_with_a_warning(capsys):
    frame = _frame({"BSECLOSE": 9.12})
    assert sync.hold_extras_off_nse(frame, ["BSECLOSE"], None, today=JAN) == (frame, [])
    assert sync.nse_for_checks(date(2026, 12, 4), read=lambda a, b: None) is None

    def broken(a, b):
        raise OSError("no R2")
    assert sync.nse_for_checks(date(2026, 12, 4), read=broken) is None
    said = capsys.readouterr().out
    assert said.count("::warning::NSE's daily files on R2 could not be read: the extra universe is written unchecked") == 2
    asked = []
    sync.nse_for_checks(date(2026, 12, 4), read=lambda a, b: asked.append((a, b)) or _nse({"X": 1.0}))
    assert asked == [(date(2026, 11, 6), date(2026, 12, 4))]       # 21 days and a week's slack, as the band


def _wire_run(monkeypatch, tmp_path, served_close: float, nse_close: float):
    """run() with the 750 = AAA and the extra list = AAA + XTRA; Screener serves XTRA at `served_close`."""
    monkeypatch.setattr(sync, "PENDING_FILE", tmp_path / "pending.json")
    extra = tmp_path / "ind_nanocap_list.csv"
    pd.DataFrame({"Symbol": ["AAA", "XTRA"]}).to_csv(extra, index=False)
    monkeypatch.setattr(sync, "EXTRA_LIST", str(extra))
    monkeypatch.setattr(sync, "RECORDED_LIST", str(tmp_path / "none.csv"))
    monkeypatch.setattr(sync, "BAND_LIST", str(tmp_path / "none.csv"))
    monkeypatch.setattr(sync, "BAND_STORE", str(tmp_path / "none.parquet"))
    monkeypatch.setattr(sync, "fetch_indices_data", lambda selected: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(sync.sl, "load_store", lambda *a, **k: _frame({"AAA": 1.0, "XTRA": nse_close}))
    monkeypatch.setattr(sync.sl, "load_ids", lambda: {})
    monkeypatch.setattr(sync.sl, "save_ids", lambda ids: None)
    monkeypatch.setattr(sync, "_deep_check_due", lambda: False)
    monkeypatch.setattr(sync.metrics, "snapshot", lambda: {"facts": {}})
    seen = {}

    def unsettled(frame, now=None, early=None):
        seen.setdefault("now", []).append(now)
        return frame, []
    monkeypatch.setattr(sync, "_drop_unsettled", unsettled)
    monkeypatch.setattr(sync.sl, "fetch_universe", lambda symbols, **k: (
        _frame({s: (served_close if s == "XTRA" else 1.0) for s in symbols}), k["ids"], []))
    monkeypatch.setattr(sync, "band_nse_closes", lambda a, b: _nse({"AAA": 1.0, "XTRA": nse_close}))

    def merge(frame, **kwargs):
        seen["written"] = sorted(sync.sl.closes(frame).columns)
        return _frame({"AAA": 1.0, "XTRA": nse_close}), 0, 0
    monkeypatch.setattr(sync.sl, "merge_into_store", merge)
    return seen


def test_the_nightly_run_checks_the_extras_before_it_writes_them(monkeypatch, tmp_path):
    monkeypatch.setattr(sync, "ist_now", lambda: datetime(2027, 1, 22, 22, 40, tzinfo=INDIA_TZ))
    seen = _wire_run(monkeypatch, tmp_path, served_close=9.12, nse_close=9.13)
    assert sync.run() == 0
    assert seen["written"] == ["AAA"]                    # XTRA held: Screener's close is not NSE's
    seen = _wire_run(monkeypatch, tmp_path, served_close=9.13, nse_close=9.13)
    assert sync.run() == 0
    assert seen["written"] == ["AAA", "XTRA"]
    # Before the 1 Jan 2027 session (the 30 Dec signal night), the same night writes XTRA as before.
    monkeypatch.setattr(sync, "ist_now", lambda: datetime(2026, 12, 30, 22, 40, tzinfo=INDIA_TZ))
    seen = _wire_run(monkeypatch, tmp_path, served_close=9.12, nse_close=9.13)
    assert sync.run() == 0
    assert seen["written"] == ["AAA", "XTRA"]


# ── F4: today's close is judged at the walk's start ─────────────────────────

def test_the_walk_is_judged_settled_at_its_start_in_ist(monkeypatch, tmp_path):
    """A walk started at 21:50 IST and ending 22:42 kept the closes it fetched before 22:30 (U04-05)."""
    start = datetime(2026, 12, 30, 21, 50, tzinfo=INDIA_TZ)
    monkeypatch.setattr(sync, "ist_now", lambda: start)
    seen = _wire_run(monkeypatch, tmp_path, served_close=1.0, nse_close=1.0)
    assert sync.run() == 0
    assert seen["now"] == [start]


def test_the_settle_rule_at_the_walks_start_drops_a_close_its_end_would_keep():
    frame = _frame({"A": 1.0}, pd.DatetimeIndex(["2026-12-29", "2026-12-30"]))
    started = datetime(2026, 12, 30, 21, 50, tzinfo=INDIA_TZ)
    ended = datetime(2026, 12, 30, 22, 42, tzinfo=INDIA_TZ)
    assert sync._drop_unsettled(frame, now=started)[1] == ["2026-12-30"]
    assert sync._drop_unsettled(frame, now=ended)[1] == []


def test_the_band_is_judged_at_the_runs_start_too(monkeypatch, tmp_path):
    path = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["OLD1"], "AsOf": "2026-12-04"}).to_csv(path, index=False)
    store = tmp_path / "s.parquet"
    _frame({"OLD1": 1.0}).to_parquet(store)
    monkeypatch.setattr(sync.sl, "fetch_universe", lambda g, **k: (_frame({s: 1.0 for s in g}), k["ids"], []))
    monkeypatch.setattr(sync.metrics, "snapshot", lambda: {"facts": {}})
    seen = []
    monkeypatch.setattr(sync, "_drop_unsettled", lambda frame, now=None, early=None: (seen.append(now), (frame, []))[1])
    start_ist = datetime(2026, 12, 4, 22, 10, tzinfo=INDIA_TZ)
    sync.collect_band([], {}, datetime(2026, 12, 4, 16, 40), path=str(path), store=str(store),
                      now=lambda: datetime(2026, 12, 4, 16, 50), nse=_nse({"OLD1": 1.0}), started_ist=start_ist)
    assert seen == [start_ist]
    src = open(sync.__file__, encoding="utf-8").read()
    run = src[src.index("def run()"):]
    assert "_drop_unsettled(frame, now=started_ist, early=" in run and "started_ist=started_ist" in run
    assert "_drop_unsettled(frame)" not in src


# ── F5: the former members' committed NSE tail ───────────────────────────────

def test_a_committed_nse_tail_is_kept_when_screener_comes_back_shorter():
    """BAYERCROP's Screener series ends 28 Sep 2026; past TAIL_DAYS the rebuild cut its NSE tail (U04-04)."""
    import scripts.sync_former_member_prices as fmp

    idx = pd.bdate_range("2026-09-21", "2026-10-09")
    old = pd.DataFrame({"LEFT": np.r_[np.linspace(100, 104, 6), np.linspace(105, 112, len(idx) - 6)],
                        "OTHER": 50.0}, index=idx).astype("float32")
    scr_last = idx[5]
    new = old.copy().astype(float)
    new.loc[new.index > scr_last, "LEFT"] = np.nan             # the rebuild: Screener's series only
    adj, kept = fmp.keep_committed_tail(new, old, {"LEFT": "screener", "OTHER": "screener"})
    assert kept == ["LEFT"]
    assert np.allclose(adj["LEFT"].to_numpy(), old["LEFT"].to_numpy(), rtol=1e-6)
    # A junction that disagrees (Screener restated the series): left as rebuilt, and named.
    moved = new.copy()
    moved["LEFT"] = moved["LEFT"] * 0.5
    adj2, kept2 = fmp.keep_committed_tail(moved, old, {"LEFT": "screener"})
    assert kept2 == [] and adj2["LEFT"].dropna().index.max() == scr_last
    # NSE-priced names and series carried on tonight are not touched.
    assert fmp.keep_committed_tail(new, old, {"LEFT": "nse"})[1] == []
    assert fmp.keep_committed_tail(new, old, {"LEFT": "screener+nse"})[1] == []


def test_the_rebuild_keeps_the_tail_and_does_not_rebuild_for_it_again(monkeypatch, tmp_path):
    import scripts.sync_former_member_prices as fmp

    idx = pd.bdate_range("2026-09-21", "2026-10-09")
    committed = pd.DataFrame({"LEFT": np.linspace(100, 112, len(idx))}, index=idx).astype("float32")
    prices, meta = tmp_path / "former.parquet", tmp_path / "former.json"
    committed.to_parquet(prices)
    meta.write_text(json.dumps({"by_source": {"screener+nse": 1}}), encoding="utf-8")
    monkeypatch.setattr(fmp, "PRICES_FILE", prices)
    monkeypatch.setattr(fmp, "META_FILE", meta)
    monkeypatch.setattr(fmp, "load", lambda: pd.read_parquet(prices))
    monkeypatch.setattr(fmp, "fetch_indices_data", lambda indices: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(fmp, "load_history", lambda: {})
    monkeypatch.setattr(fmp, "symbols_needed", lambda h, cur: ["LEFT"])
    monkeypatch.setattr(fmp, "nifty_1000_former", lambda h, cur: [])
    monkeypatch.setattr(fmp, "nano_former", lambda cur: [])
    monkeypatch.setattr(fmp, "nifty_500_former", lambda: [])
    monkeypatch.setattr(fmp, "MIN_SESSIONS", 1)
    rebuilt = committed.astype(float).copy()
    rebuilt.loc[rebuilt.index > idx[5], "LEFT"] = np.nan       # 120+ days on: Screener's series only
    monkeypatch.setattr(fmp, "fetch", lambda needed: (rebuilt, {"LEFT": "screener"}))
    monkeypatch.setattr(sys, "argv", ["sync_former_member_prices.py"])
    assert fmp.main() == 0
    written = pd.read_parquet(prices)
    assert written["LEFT"].dropna().index.max() == idx[-1]
    m = json.loads(meta.read_text(encoding="utf-8"))
    assert m["nse_tail_kept"] == ["LEFT"] and m["by_source"]["screener+nse"] == 1
    # The nightly check does not rebuild for a kept tail (its column ends before the newest close).
    monkeypatch.setattr(fmp, "newest_close", lambda: pd.Timestamp("2026-10-16"))
    monkeypatch.setattr(fmp, "dates_behind", lambda old, newest: False)
    monkeypatch.setattr(fmp, "out_of_date", lambda needed, cols, missing: [])
    monkeypatch.setattr(sys, "argv", ["sync_former_member_prices.py", "--only-if-out-of-date"])
    monkeypatch.setattr(fmp, "fetch", lambda needed: (_ for _ in ()).throw(AssertionError("rebuilt")))
    assert fmp.main() == 0
