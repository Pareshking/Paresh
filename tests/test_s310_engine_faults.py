"""S310 (audit 23 Dec, PR 5): engine faults F6, F7, F8 and F9."""
from __future__ import annotations

import pandas as pd
import pytest

from src.engine import backtester as bt
from src.engine import rebalance_calendar as rc
from tests._synthetic import index_walk, walk


# ── F6: a non-monthly run's month so far is measured on the book it holds ─────


@pytest.fixture
def frames(monkeypatch):
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)
    days = pd.bdate_range("2025-06-02", "2026-12-22")
    px = walk(len(days), 30, 7, index=days, drift=0.0005)
    bench = index_walk(days, 1007, drift=0.0002, vol=0.01, level=1000)
    return px, bench


def _run(px, bench, freq, tag):
    return bt.run_backtest(
        f"s310_f6_{tag}", px, _benchmark_close=bench, top_n=8, rebal_freq=freq, ema_period=20, high_pct=0.0,
        cost_bps=30.0, buffer_n=12, stateful_history=True, history_start=pd.Timestamp("2026-01-01"),
        backtest_months=24, fill_rule_from=rc.THROUGHOUT)


def test_f6_a_mid_month_fill_on_a_10_session_run_is_this_months_book(frames):
    px, bench = frames
    live = _run(px, bench, 10, "ten")["live_meta"]
    # The audit's case: signal 16 Dec, fill 17 Dec. It was read as January's book bought at today's close, and the
    # month was measured on the book it sold, from 30 Nov (-2.28%).
    assert (live["signal_date"], live["fill_date"]) == (pd.Timestamp("2026-12-16"), pd.Timestamp("2026-12-17"))
    assert live["mtd_basis"] == "rebalanced book" and live["mtd_from"] == pd.Timestamp("2026-12-17")


def test_f6_the_monthly_schedule_still_maps_a_signal_to_the_next_months_book(frames):
    """The record's schedule is untouched: the helper reads book_month on 21 sessions."""
    import inspect
    src = inspect.getsource(bt.run_backtest)
    body = src[src.index("def _book_month_of"):src.index("rebal_idx: int | None = None")]
    assert "rebal_freq == SESSIONS_PER_MONTH" in body and "rebalance_calendar.book_month(prices.index[i])" in body
    assert "rebalance_calendar.book_month(rebal_signal_dt)" not in src


# ── F7: the after-tax replay is valued on the curve's last session ────────────


def test_f7_the_replay_is_valued_at_the_curves_end_not_the_frames():
    from types import SimpleNamespace

    from src.engine.after_tax import valuation_day
    frame = pd.DataFrame({"A": [1.0, 2.0, 3.0]}, index=pd.to_datetime(["2026-11-27", "2026-11-30", "2026-12-01"]))
    res = {"equity_curve": pd.Series([1.0, 1.1], index=pd.to_datetime(["2026-11-27", "2026-11-30"]))}
    struck = lambda *d: [SimpleNamespace(curve={pd.Timestamp(x): 1.0 for x in d})]   # noqa: E731
    assert valuation_day(frame, res, struck("2026-11-27")) == pd.Timestamp("2026-11-30")
    # A replay fill past the curve, or no curve at all, keeps the frame's end.
    assert valuation_day(frame, res, struck("2026-12-01")) == pd.Timestamp("2026-12-01")
    assert valuation_day(frame, {}, struck()) == pd.Timestamp("2026-12-01")


# ── F8: a year whose prior 31 Dec is no session keeps its first return ────────


def test_f8_risk_years_start_at_the_last_session_before_the_year():
    from src.engine import portfolio_report as pr
    days = pd.bdate_range("2027-06-01", "2029-03-30")
    book = pd.Series(range(len(days)), index=days, dtype=float) + 100.0
    assert pd.Timestamp("2028-12-31").day_of_week == 6         # a Sunday: the year 2029 opens on 29 Dec 2028
    rows = {r.label: r for r in pr.risk(book, book)}
    y2029 = next(r for k, r in rows.items() if k.startswith("2029"))
    # Every 2029 session's return, 1 Jan's (from 29 Dec) included; the slice from 31 Dec dropped it.
    assert y2029.first == pd.Timestamp("2029-01-01") and y2029.sessions == int((days.year == 2029).sum())


# ── F9: a system's own record starts at the formation its list is valid for ───


def _first_month(monkeypatch, baseline: str) -> pd.Period:
    from src.engine import system_momentum as sm
    from src.engine import momentum_health as mh
    seen = {}
    monkeypatch.setattr(sm, "membership", lambda system: {"baseline": {"date": baseline, "symbols": ["A"]}})
    monkeypatch.setattr(mh, "monthly_spreads", lambda close, hist, first_month=None: seen.setdefault("m", first_month))
    close = pd.DataFrame({"A": 1.0}, index=pd.bdate_range("2026-09-01", "2026-12-22"))
    sm.build("1000", close)
    return seen["m"]


def test_f9_a_list_dated_on_the_months_last_session_forms_that_month(monkeypatch):
    assert _first_month(monkeypatch, "2026-10-30") == pd.Period("2026-10", "M")    # the 1000's list: November's row


def test_f9_a_list_dated_after_the_last_session_waits_for_the_next_month_end(monkeypatch):
    assert _first_month(monkeypatch, "2026-10-31") == pd.Period("2026-11", "M")    # a Saturday: 30 Oct is before it
    assert _first_month(monkeypatch, "2026-11-01") == pd.Period("2026-11", "M")


def test_f9_a_mid_month_list_forms_at_its_own_month_end(monkeypatch):
    assert _first_month(monkeypatch, "2026-10-15") == pd.Period("2026-10", "M")
