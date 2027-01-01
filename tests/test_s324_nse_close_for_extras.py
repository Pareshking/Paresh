"""S324 (owner, 24 Dec 2026: "NSE wins if we don't have screener data").

From the 1 Jan 2027 session an extra (the Ultra Nano list) whose Screener close is missing tonight, or is another
exchange's (held back, S310), gets NSE's close of that night, as NSE printed it. It stays without a close where a corporate action or a move no list
explains lies in between, where NSE has no close, or where the action list cannot be read. It replaces S310 F2's
"not written": hold_extras_off_nse still keeps Screener's own close out of the store.
"""
from __future__ import annotations

import json
from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest

from scripts import check_corporate_actions as cca
from scripts import reconcile_report as rr
from scripts import sync_screener as sync
from src.core.market_time import INDIA_TZ
from src.engine.corporate_actions import detect

DAYS = pd.bdate_range("2027-01-04", "2027-01-22")      # 15 sessions, all inside the check's 21 days
TONIGHT, LAST = DAYS[-1], DAYS[-2]
JAN = date(2027, 1, 22)
FILLED = "Extra universe, NSE's close for Screener's (S324): "
LEFT = "Extra universe, left without a close for 2027-01-22 (S324): "


def _frame(values: dict, days=DAYS, volume: float = 1000.0) -> pd.DataFrame:
    """A Screener-shaped frame; a value is one number for every session, or a list."""
    cols = {(s, f): (v if f == "Close" else volume) for s, v in values.items() for f in ("Close", "Volume")}
    return pd.DataFrame(cols, index=pd.DatetimeIndex(days), dtype="float64")


def _nse(values: dict, days=DAYS) -> pd.DataFrame:
    return pd.DataFrame(values, index=pd.DatetimeIndex(days), dtype="float64")


@pytest.fixture(autouse=True)
def actions(tmp_path, monkeypatch):
    """NSE's two committed action files, empty but for one ordinary dividend that keeps the announced list current.
    Call it with (symbol, subject, ex_date) rows to announce more."""
    committed = tmp_path / "actions.parquet"
    pd.DataFrame(columns=["symbol", "kind", "ex_date", "purpose"]).to_parquet(committed)
    recent = tmp_path / "recent.json"

    def announce(*rows):
        rows = [("OTHER", "Interim Dividend - Rs 1 Per Share", "2027-02-01"), *rows]
        recent.write_text(json.dumps([{"symbol": s, "series": "EQ", "subject": subject,
                                       "exDate": f"{pd.Timestamp(ex):%d-%b-%Y}"} for s, subject, ex in rows]))
    announce()
    monkeypatch.setattr(cca, "NSE_ACTIONS", committed)
    monkeypatch.setattr(cca, "NSE_RECENT", recent)
    announce.committed, announce.recent = committed, recent
    return announce


def _night(tmp_path, stored: pd.DataFrame, nse: pd.DataFrame | None, extras=("XTRA",), today=JAN,
           fetched: pd.DataFrame | None = None) -> pd.DataFrame:
    """The store after the fill: `stored` is what the night's write left."""
    path = tmp_path / "screener_prices.parquet"
    stored.to_parquet(path)
    fetched = _frame({"AAA": 1.0}, stored.index) if fetched is None else fetched
    sync.fill_extras_from_nse(stored, fetched, list(extras), nse, today=today, path=str(path))
    return pd.read_parquet(path)


def _short(values: dict, missing: int = 1, days=DAYS) -> pd.DataFrame:
    """A store that lacks each stock's newest `missing` closes and volumes (AAA, a 750 stock, has every session)."""
    frame = _frame({"AAA": 1.0, **values}, days)
    for s in values:
        frame.loc[days[-missing:], [(s, "Close"), (s, "Volume")]] = np.nan
    return frame


def _close(store: pd.DataFrame, sym: str = "XTRA", day=TONIGHT) -> float:
    return store.at[day, (sym, "Close")]


# ── the fill ─────────────────────────────────────────────────────────────────

def test_an_extra_screener_did_not_serve_gets_nses_close_to_the_paisa(tmp_path, capsys):
    printed = list(np.round(np.linspace(91.35, 98.05, len(DAYS)), 2))
    store = _frame({"AAA": 1.0, "XTRA": printed})          # stored closes are NSE's
    store.loc[TONIGHT, [("XTRA", "Close"), ("XTRA", "Volume")]] = np.nan
    out = _night(tmp_path, store, _nse({"XTRA": printed}))
    assert _close(out) == printed[-1]
    assert out.index.equals(store.index)                   # no session is added
    assert out[store.columns].drop(index=TONIGHT).equals(store.drop(index=TONIGHT))
    assert FILLED + "2027-01-22: XTRA" in capsys.readouterr().out


def test_a_stored_close_of_another_exchange_does_not_shift_the_filled_one(tmp_path):
    """Stored 200.40, BSE's, where NSE printed 200.00: tonight is NSE's 206.00, not 206.41 (the gap carried on)."""
    nse = _nse({"XTRA": [200.0] * 14 + [206.0]})
    assert _close(_night(tmp_path, _short({"XTRA": 200.4}), nse)) == 206.0          # BSE's on every stored session
    stored = _short({"XTRA": [200.0] * 12 + [200.4] * 3})                           # NSE's, then BSE's
    assert _close(_night(tmp_path, stored, nse)) == 206.0


def test_a_stored_close_of_another_exchange_proves_no_basis(tmp_path, actions, capsys):
    """BSE's close on the ex-date itself can be on either side of the step: only sessions stored as NSE's count."""
    actions(("XTRA", "Bonus 1:10", DAYS[-3]))
    nse = _nse({"XTRA": [200.0] * 14 + [206.0]})
    stored = _short({"XTRA": [200.0] * 11 + [200.4] * 4})
    assert pd.isna(_close(_night(tmp_path, stored, nse)))
    assert "NSE lists a bonus with ex-date 20 Jan 2027: XTRA" in capsys.readouterr().out


def test_a_stored_close_on_another_basis_is_not_filled_onto(tmp_path, capsys):
    """Twice NSE's figure, with no action listed: NSE's close would read as a 50% fall."""
    nse = _nse({"XTRA": [100.0] * 14 + [103.0]})
    assert pd.isna(_close(_night(tmp_path, _short({"XTRA": 200.0}), nse)))
    assert LEFT + "its stored close of 21 Jan 2027 is not on NSE's level: XTRA" in capsys.readouterr().out


def test_only_the_extras_and_only_those_without_tonights_close(tmp_path):
    store = _short({"CORE": 5.0, "XTRA": 5.0})
    store[("SERVED", "Close")] = 7.0
    store.loc[LAST, ("SERVED", "Close")] = np.nan           # an earlier gap of a stock with tonight's close
    store[("SERVED", "Volume")] = 1.0
    out = _night(tmp_path, store, _nse({"CORE": 5.0, "XTRA": 5.0, "SERVED": 7.0}), extras=["XTRA", "SERVED"])
    assert _close(out) == 5.0 and pd.isna(_close(out, "CORE")) and pd.isna(_close(out, "SERVED", LAST))


def test_every_missing_session_of_the_window_is_filled_and_none_before_january(tmp_path, capsys):
    days = pd.bdate_range("2026-12-21", "2027-01-08")
    printed = list(np.arange(100.0, 100.0 + len(days)))
    store = _frame({"AAA": 1.0, "XTRA": printed}, days)
    gone = [pd.Timestamp(d) for d in ("2026-12-30", "2027-01-06", "2027-01-08")]
    store.loc[gone, ("XTRA", "Close")] = np.nan
    out = _night(tmp_path, store, _nse({"XTRA": printed}, days), today=date(2027, 1, 8))
    assert pd.isna(_close(out, day=gone[0]))               # a December session: as before
    assert [_close(out, day=d) for d in gone[1:]] == [printed[list(days).index(d)] for d in gone[1:]]
    assert FILLED + "2027-01-06: XTRA; 2027-01-08: XTRA" in capsys.readouterr().out


def test_the_volume_is_nses_and_missing_where_nses_is_not_carried(tmp_path):
    nse = _nse({"XTRA": [5.0] * 15})
    out = _night(tmp_path, _short({"XTRA": 5.0}), nse)
    assert pd.isna(out.at[TONIGHT, ("XTRA", "Volume")])     # closes only: no volume to carry
    nse.attrs["as_printed"] = sync.AsPrinted(nse.copy(), _nse({"XTRA": [7.0] * 14 + [4321.0]}), None)
    assert _night(tmp_path, _short({"XTRA": 5.0}), nse).at[TONIGHT, ("XTRA", "Volume")] == 4321.0


# ── the dates ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("today, last", [(date(2026, 12, 30), "2026-12-30"), (date(2026, 12, 31), "2026-12-31"),
                                          (date(2027, 1, 1), "2026-12-31")])   # GitHub's start after midnight IST
def test_the_30_and_31_dec_nights_are_as_before(tmp_path, capsys, today, last):
    days = pd.bdate_range("2026-12-14", last)
    store = _short({"XTRA": 5.0}, days=days)
    out = _night(tmp_path, store, _nse({"XTRA": 5.0}, days), today=today)
    assert out.equals(store) and capsys.readouterr().out == ""
    jan = pd.bdate_range("2026-12-14", "2027-01-01")        # the first night that fills
    out = _night(tmp_path, _short({"XTRA": 5.0}, days=jan), _nse({"XTRA": 5.0}, jan), today=date(2027, 1, 1))
    assert _close(out, day=jan[-1]) == 5.0


# ── when it stays without a close ────────────────────────────────────────────

@pytest.mark.parametrize("subject, kind", [
    ("Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share", "split"),
    ("Bonus 1:2", "bonus"),
    ("Consolidation Of Shares From Re 1 To Rs 10", "consolidation"),
    ("Demerger", "demerger"),
    ("Rights 5:9 @ Premium Rs 20/-", "rights"),
    ("Scheme Of Arrangement", "scheme"),
    ("Capital Reduction", "other"),
])
def test_an_announced_action_since_the_last_common_session_refuses(tmp_path, capsys, actions, subject, kind):
    actions(("XTRA", subject, TONIGHT))
    out = _night(tmp_path, _short({"XTRA": 5.0}), _nse({"XTRA": 5.0}))
    assert pd.isna(_close(out))
    assert LEFT + f"NSE lists a {kind} with ex-date 22 Jan 2027: XTRA" in capsys.readouterr().out


def test_an_action_inside_a_gap_refuses_but_one_on_the_last_common_session_does_not(tmp_path, actions):
    nse = _nse({"XTRA": 5.0})
    actions(("XTRA", "Bonus 1:1", DAYS[-3]))
    assert pd.isna(_close(_night(tmp_path, _short({"XTRA": 5.0}, missing=4), nse)))
    actions(("XTRA", "Bonus 1:1", LAST))
    assert _close(_night(tmp_path, _short({"XTRA": 5.0}), nse)) == 5.0


@pytest.mark.parametrize("subject", ["Interim Dividend - Rs 2 Per Share", "Special Dividend - Rs 900 Per Share",
                                     "Annual General Meeting", "Buy Back"])
def test_a_dividend_and_other_events_that_step_no_price_do_not_refuse(tmp_path, actions, subject):
    actions(("XTRA", subject, TONIGHT))
    assert _close(_night(tmp_path, _short({"XTRA": 5.0}), _nse({"XTRA": 5.0}))) == 5.0


def test_an_action_only_in_the_rows_read_with_the_closes_refuses(tmp_path):
    nse = _nse({"XTRA": 5.0})
    bc = pd.DataFrame([{"symbol": "XTRA", "kind": "demerger", "ex_date": TONIGHT, "purpose": "DEMERGER"}])
    nse.attrs["as_printed"] = sync.AsPrinted(nse.copy(), nse.copy(), bc)
    assert pd.isna(_close(_night(tmp_path, _short({"XTRA": 5.0}), nse)))


@pytest.mark.parametrize("tonight, filled", [(35.0, False), (135.1, False), (65.1, True), (134.9, True)])
def test_an_nse_move_beyond_35_percent_either_way_refuses(tmp_path, capsys, tonight, filled):
    out = _night(tmp_path, _short({"XTRA": 100.0}), _nse({"XTRA": [100.0] * 14 + [tonight]}))
    assert (_close(out) == tonight) if filled else pd.isna(_close(out))
    assert (LEFT + "NSE's close moved" in capsys.readouterr().out) is not filled


def test_the_35_percent_rule_reads_every_nse_session_since_the_last_common_one(tmp_path):
    """A demerger inside a gap (VEDL -65%) refuses, though the night's own move is small; so does it for a move
    before the last common session not at all."""
    stored = _short({"XTRA": 100.0}, missing=3)
    assert pd.isna(_close(_night(tmp_path, stored, _nse({"XTRA": [100.0] * 12 + [35.0, 35.0, 36.0]}))))
    before = _short({"XTRA": 35.0})
    before.loc[DAYS[:5], ("XTRA", "Close")] = 100.0
    assert _close(_night(tmp_path, before, _nse({"XTRA": [100.0] * 5 + [35.0] * 10}))) == 35.0


@pytest.mark.parametrize("case, why", [
    ("no close tonight", "NSE has no close for it tonight"),
    ("no common session", "no earlier session with both a stored and an NSE close in the check's frame"),
    ("never stored", "no stored close to chain from"),
    ("R2 unread", "NSE's closes could not be read"),
])
def test_what_nse_or_the_store_lacks_leaves_it_without_a_close(tmp_path, capsys, case, why):
    stored, nse, extras = _short({"XTRA": 5.0}), _nse({"XTRA": 5.0}), ["XTRA"]
    if case == "no close tonight":
        nse.loc[TONIGHT, "XTRA"] = np.nan
    elif case == "no common session":
        nse.loc[DAYS[:-1], "XTRA"] = np.nan
    elif case == "never stored":
        extras, nse = ["NEW"], _nse({"NEW": 5.0})
    else:
        nse = None
    out = _night(tmp_path, stored, nse, extras=extras)
    assert out.equals(stored)
    assert LEFT + f"{why}: {extras[0]}" in capsys.readouterr().out


@pytest.mark.parametrize("fault", ["no announced list", "not a list", "stale list", "no action file"])
def test_an_action_list_that_cannot_be_read_refuses(tmp_path, capsys, actions, fault):
    if fault == "no announced list":
        actions.recent.unlink()
    elif fault == "not a list":
        actions.recent.write_text("{}")
    elif fault == "stale list":
        actions.recent.write_text(json.dumps([{"symbol": "OTHER", "subject": "Dividend", "exDate": "21-Jan-2027"}]))
    else:
        actions.committed.unlink()
    assert pd.isna(_close(_night(tmp_path, _short({"XTRA": 5.0}), _nse({"XTRA": 5.0}))))
    assert LEFT + "NSE's action list could not be read: XTRA" in capsys.readouterr().out


def test_a_failure_is_a_warning_and_leaves_the_store(tmp_path, capsys, monkeypatch):
    def broken(*a, **k):
        raise RuntimeError("boom")
    monkeypatch.setattr(sync, "nse_fill", broken)
    stored = _short({"XTRA": 5.0})
    assert _night(tmp_path, stored, _nse({"XTRA": 5.0})).equals(stored)
    assert "::warning::Extra universe: NSE's close could not be filled in (S324, RuntimeError: boom)" in (
        capsys.readouterr().out)


# ── the next night ───────────────────────────────────────────────────────────

def test_screeners_row_replaces_the_filled_one_without_a_rebase_or_a_flag(tmp_path, capsys):
    printed = list(np.round(np.linspace(91.35, 98.05, len(DAYS)), 2))
    store = _frame({"AAA": 1.0, "XTRA": printed})
    store.loc[DAYS[-4:], ("XTRA", "Close")] = np.nan
    path = tmp_path / "screener_prices.parquet"
    filled = _night(tmp_path, store, _nse({"XTRA": printed}))
    assert filled.loc[DAYS[-4:], ("XTRA", "Close")].tolist() == printed[-4:]
    rebased: dict = {}
    merged, new_rows, _ = sync.sl.merge_into_store(_frame({"XTRA": printed}, volume=2000.0), path=str(path),
                                                   rebased=rebased)
    assert rebased == {} and new_rows == 0
    assert merged[("XTRA", "Close")].tolist() == printed and merged.at[TONIGHT, ("XTRA", "Volume")] == 2000.0
    assert detect(sync.sl.closes(merged)).empty


# ── the night's run, from R2's rows to the store ─────────────────────────────

def _r2_rows(values: dict) -> pd.DataFrame:
    return pd.DataFrame([
        {"date": d, "mkt": "N", "series": "EQ", "symbol": s, "close": c, "prev_close": c, "high": c, "low": c,
         "volume": 500.0 + i, "value": 1.0}
        for s, closes in values.items() for i, (d, c) in enumerate(zip(DAYS, closes, strict=True))])


def _wire(monkeypatch, tmp_path, now: datetime, serve: dict):
    """run() with the 750 = AAA and the extras HELD and GONE, on a real store; R2 and Screener are faked."""
    store = tmp_path / "screener_prices.parquet"
    stored = _frame({"AAA": 1.0, "HELD": 9.13, "GONE": 40.0})
    stored.loc[TONIGHT, [(s, f) for s in ("HELD", "GONE") for f in ("Close", "Volume")]] = np.nan
    stored.to_parquet(store)
    extra = tmp_path / "ind_nanocap_list.csv"
    pd.DataFrame({"Symbol": ["AAA", "HELD", "GONE"]}).to_csv(extra, index=False)
    monkeypatch.setattr(sync.sl, "SCREENER_PRICES_FILE", str(store))
    monkeypatch.setattr(sync, "PENDING_FILE", tmp_path / "pending.json")
    monkeypatch.setattr(sync, "EXTRA_LIST", str(extra))
    for name in ("RECORDED_LIST", "BAND_LIST", "BAND_STORE"):
        monkeypatch.setattr(sync, name, str(tmp_path / "none"))
    monkeypatch.setattr(sync, "fetch_indices_data", lambda selected: pd.DataFrame({"Symbol": ["AAA"]}))
    monkeypatch.setattr(sync.sl, "load_ids", lambda: {})
    monkeypatch.setattr(sync.sl, "save_ids", lambda ids: None)
    monkeypatch.setattr(sync, "_deep_check_due", lambda: False)
    monkeypatch.setattr(sync.metrics, "snapshot", lambda: {"facts": {}})
    monkeypatch.setattr(sync, "_drop_unsettled", lambda frame, now=None, early=None: (frame, []))
    monkeypatch.setattr(sync, "ist_now", lambda: now)
    monkeypatch.setattr(sync.sl, "fetch_universe", lambda symbols, **k: (
        _frame({s: serve[s] for s in symbols if s in serve}), k["ids"], []))
    r2 = _r2_rows({"AAA": [1.0] * 15, "HELD": [9.13] * 14 + [9.27], "GONE": [40.0] * 14 + [41.5]})
    monkeypatch.setattr(rr, "read_r2", lambda start, end: (r2, pd.DataFrame(
        columns=["symbol", "series", "kind", "ex_date", "purpose", "price_factor"])))
    monkeypatch.setattr(rr, "load_actions", lambda path, acts: None)
    real = sync.nse_for_checks
    monkeypatch.setattr(sync, "nse_for_checks", lambda: real(now.date()))
    return store


def test_the_night_gives_a_held_and_an_unserved_extra_nses_close_and_volume(monkeypatch, tmp_path, capsys):
    store = _wire(monkeypatch, tmp_path, datetime(2027, 1, 22, 22, 40, tzinfo=INDIA_TZ),
                  serve={"AAA": 1.0, "HELD": 9.12})        # another exchange's close all month; GONE not served
    assert sync.run() == 0
    out = pd.read_parquet(store)
    assert (_close(out, "HELD"), _close(out, "GONE")) == (9.27, 41.5)
    assert out.at[TONIGHT, ("GONE", "Volume")] == 514.0
    assert out[("HELD", "Close")].iloc[:-1].eq(9.13).all()     # Screener's other-exchange close is never written
    assert FILLED + "2027-01-22: GONE, HELD" in capsys.readouterr().out


def test_the_30_dec_night_leaves_both_without_a_close(monkeypatch, tmp_path, capsys):
    store = _wire(monkeypatch, tmp_path, datetime(2026, 12, 30, 22, 40, tzinfo=INDIA_TZ), serve={"AAA": 1.0})
    assert sync.run() == 0
    out = pd.read_parquet(store)
    assert pd.isna(_close(out, "HELD")) and pd.isna(_close(out, "GONE")) and "S324" not in capsys.readouterr().out
