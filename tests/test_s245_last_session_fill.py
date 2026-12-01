"""S245: from the January 2027 book, signal at the month's second-last close, fill at its last.

Owner, 1 Dec 2026: "Let's move our rebalancing" (TODO S245). Up to the December 2026 book a
month's book is signalled at the last session of the month before and bought at the first
session of its month; from the January 2027 book it is signalled at the second-last session of
the month before and bought at its last close, so it holds the calendar month.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from src.engine import rebalance_calendar as rc
from src.engine.backtester import run_backtest


@pytest.fixture
def covered(monkeypatch):
    """NSE's list as if it covered 2027 (the committed one ends with 2026): weekdays trade,
    25 Dec 2026 does not."""
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)


def _days(start: str, end: str) -> pd.DatetimeIndex:
    d = pd.bdate_range(start, end)
    return d[d != pd.Timestamp("2026-12-25")]


def test_the_change_over_dates(covered):
    held = _days("2026-10-01", "2027-02-26")
    assert not rc.last_session_fill("2026-12") and rc.last_session_fill("2027-01")
    assert rc.signal_day("2026-11", held) == pd.Timestamp("2026-11-30")      # December book: old rule
    assert rc.signal_day("2026-12", held) == pd.Timestamp("2026-12-30")      # January book: second-last
    assert rc.signal_day("2027-01", held) == pd.Timestamp("2027-01-28")      # 29 Jan is the last session
    sig = rc.signal_positions(held)
    assert [held[i] for i in sig][1:4] == [pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-30"),
                                           pd.Timestamp("2027-01-28")]
    assert [held[i + 1] for i in sig][1:4] == [pd.Timestamp("2026-12-01"), pd.Timestamp("2026-12-31"),
                                               pd.Timestamp("2027-01-29")]


def test_next_rebalance_for_the_actions_page(covered):
    assert rc.next_rebalance(pd.Timestamp("2026-11-15")) == (pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-01"))
    assert rc.next_rebalance(pd.Timestamp("2026-12-01")) == (pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31"))
    assert rc.next_rebalance(pd.Timestamp("2026-12-30")) == (pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31"))
    assert rc.next_rebalance(pd.Timestamp("2026-12-31")) == (pd.Timestamp("2027-01-28"), pd.Timestamp("2027-01-29"))


def test_a_closure_on_the_planned_last_session_fills_at_the_next_one():
    # NSE shut on 31 Dec (say): the held days end the month on 30 Dec, so the signal is
    # 29 Dec and the fill the next session held, 30 Dec -- the book is still bought in time.
    held = _days("2026-11-02", "2027-01-15")
    held = held[held != pd.Timestamp("2026-12-31")]
    assert rc.signal_day("2026-12", held) == pd.Timestamp("2026-12-29")


def test_an_uncovered_year_gives_no_signal_until_the_month_closes(monkeypatch):
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: year <= 2026)
    held = _days("2027-01-01", "2027-01-20")
    assert rc.signal_day("2027-01", held) is None
    assert rc.signal_day("2027-01", _days("2027-01-01", "2027-02-02")) == pd.Timestamp("2027-01-28")


def _market(seed: int, end: str, cols: int = 30):
    days = _days("2025-06-02", end)
    rng = np.random.default_rng(seed)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (len(days), cols)), axis=0)),
                      index=days, columns=[f"S{i}" for i in range(cols)])
    # Its own generator, so a longer run keeps the shorter one's index path as its prefix.
    bench = pd.Series(1000 * np.exp(np.cumsum(np.random.default_rng(seed + 1000).normal(0.0002, 0.01, len(days)))),
                      index=days)
    return px, bench


def _run(px, bench, tag):
    return run_backtest(tag, px, _benchmark_close=bench, top_n=8, rebal_freq=21, ema_period=20,
                        high_pct=0.0, cost_bps=30.0, buffer_n=12, stateful_history=True,
                        history_start=pd.Timestamp("2026-01-01"), backtest_months=24)


def test_mid_january_holds_the_book_bought_at_the_31_dec_close(covered):
    px, bench = _market(41, "2027-01-15")
    meta = _run(px, bench, "s245_mid_jan")["live_meta"]
    assert meta["signal_date"] == pd.Timestamp("2026-12-30")
    assert meta["fill_date"] == pd.Timestamp("2026-12-31")
    assert meta["mtd_basis"] == "rebalanced book"
    assert meta["mtd_from"] == pd.Timestamp("2026-12-31"), "January runs from December's last close"
    assert meta["mtd_cost"] > 0, "the January book's cost is January's"
    frozen = _run(*_market(41, "2027-02-10"), "s245_mid_jan_frozen")
    eq = frozen["equity_curve"]
    d31, j15 = pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-15")
    assert meta["strategy_mtd"] == pytest.approx(eq[j15] / eq[d31] - 1.0, abs=2e-4)


def test_the_last_session_applies_both_pending_books(covered):
    px, bench = _market(42, "2027-01-29")
    res = _run(px, bench, "s245_last_session")
    meta = res["live_meta"]
    assert meta["signal_date"] == pd.Timestamp("2027-01-28")
    assert meta["fill_date"] == pd.Timestamp("2027-01-29"), "the February book is bought at today's close"
    assert meta["mtd_basis"] == "sold book", "January is the book sold at today's close"
    assert meta["mtd_from"] == pd.Timestamp("2026-12-31")
    assert meta["mtd_cost"] > 0, "January's own cost (its book bought at 31 Dec), not February's"
    # The live January equals January as the record freezes it later (same prices, longer run).
    frozen = _run(*_market(42, "2027-02-10"), "s245_last_session_frozen")
    eq, bm = frozen["equity_curve"], frozen["benchmark"]
    d31, j29 = pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-29")
    assert meta["strategy_mtd"] == pytest.approx(eq[j29] / eq[d31] - 1.0, abs=2e-4)
    assert meta["benchmark_mtd"] == pytest.approx(bm[j29] / bm[d31] - 1.0, rel=1e-9)


def test_december_2026_stays_on_the_old_rule_in_the_frozen_curve(covered):
    px, bench = _market(43, "2027-02-10")
    res = _run(px, bench, "s245_frozen")
    tb = res["tradebook"]
    starts = sorted(pd.to_datetime(tb["Period Start"]).unique())
    assert pd.Timestamp("2026-12-01") in starts and pd.Timestamp("2026-12-31") in starts
    assert pd.Timestamp("2027-01-01") not in starts
    # The January book is held over January's sessions: the curve's January runs 31 Dec -> 29 Jan.
    eq = res["equity_curve"]
    assert pd.Timestamp("2026-12-31") in eq.index and pd.Timestamp("2027-01-29") in eq.index


def test_the_list_for_the_january_book_is_built_on_30_dec():
    from src.engine import extra_universe as xu
    held = {d.date() for d in _days("2026-11-02", "2026-12-31")}
    assert xu.membership_day({d for d in held if d <= date(2026, 12, 29)}, date(2026, 12, 29)) == date(2026, 11, 30)
    assert xu.membership_day({d for d in held if d <= date(2026, 12, 30)}, date(2026, 12, 30)) == date(2026, 12, 30)
    assert xu.membership_day(held, date(2026, 12, 31)) == date(2026, 12, 30), "not rebuilt at the fill"
