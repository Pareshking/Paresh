"""S311, the audit's D4: NSE shut at short notice on 31 Dec 2026 (user, 24 Dec 2026: "Keep 30 Dec, this year").

The January books stay ranked on 30 Dec, the plan the pages showed that evening, and are bought at the next session's
close. Before, every replay after 1 Jan ranked them on 29 Dec and bought them at the 30 Dec close, which nobody could
have traded."""
from __future__ import annotations

import datetime as dt

import pandas as pd
import pytest

from src.engine import rebalance_calendar as rc
from tests.test_s245_last_session_fill import _days, _market, _run

D29, D30, D31, J1 = (pd.Timestamp(d) for d in ("2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01"))


@pytest.fixture
def listed(monkeypatch):
    """NSE has since added the closure to its holiday list, which covers 2027 too."""
    real = rc.nse_calendar.not_a_session
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)
    monkeypatch.setattr(rc.nse_calendar, "not_a_session",
                        lambda d: "shut at short notice" if d == D31.date() else real(d))


def test_a_replay_keeps_the_planned_day():
    held = _days("2026-11-02", "2027-01-15")
    shut = held[held != D31]
    assert rc.signal_day("2026-12", held) == D30 == rc.signal_day("2026-12", shut)
    assert D29 not in [shut[i] for i in rc.signal_positions(shut)]
    # Research on the rule throughout reads the same day; the record's old rule for that month is not in question.
    assert rc.signal_day("2026-12", shut, rc.THROUGHOUT) == D30


def test_the_plan_on_the_pages_does_not_skip_january_once_nse_lists_the_closure(listed):
    """The list then says December's last session is 30 Dec, so its second-last is 29 Dec: a page on 30 Dec's data
    went on to the late-January rebalance and dropped January's plan."""
    assert rc.next_rebalance(D30) == (D30, J1)
    assert rc.signal_day("2026-12", _days("2026-11-02", "2026-12-30")) == D30


def test_the_ultra_nano_list_stays_due_on_the_planned_day(listed):
    from scripts import build_extra_universe as b
    assert b.due_signal_day(dt.datetime(2026, 12, 30, 23, 0)) == D30.date()
    assert b.due_signal_day(dt.datetime(2026, 12, 29, 23, 0)) != D29.date()


def test_no_session_on_30_dec_itself_falls_back_to_the_day_before():
    held = _days("2026-11-02", "2027-01-15")
    assert rc.signal_day("2026-12", held[held != D30]) == D29


def test_the_engine_buys_the_january_book_on_1_jan_and_starts_january_at_the_30_dec_close():
    px, bench = _market(41, "2027-01-15")
    meta = _run(px.drop(D31), bench.drop(D31), "s311_shut")["live_meta"]
    assert (meta["signal_date"], meta["fill_date"], meta["mtd_from"]) == (D30, J1, D30)
    assert meta["mtd_basis"] == "rebalanced book" and meta["mtd_cost"] > 0
    # The month frozen in February is the one January showed: its last session's figure, from the same close.
    px, bench = _market(41, "2027-02-10")
    eq = _run(px.drop(D31), bench.drop(D31), "s311_shut_frozen")["equity_curve"]
    j15 = pd.Timestamp("2027-01-15")
    assert meta["strategy_mtd"] == pytest.approx(eq[j15] / eq[D30] - 1.0, abs=2e-4)


def test_nothing_changes_when_31_dec_trades(monkeypatch):
    px, bench = _market(41, "2027-02-10")
    pinned = _run(px, bench, "s311_open_pinned")["equity_curve"]
    monkeypatch.setattr(rc, "PLANNED_SIGNALS", {})
    pd.testing.assert_series_equal(pinned, _run(px, bench, "s311_open_free")["equity_curve"])
