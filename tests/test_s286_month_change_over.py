"""S286: a month closed but not yet frozen reads its return off the record's daily curve.

Owner, 6 Dec 2026, chose "A: Read off curve": "Launch day shows December +0.87%, and the value
and sizes that will stand. Nothing jumps at the freeze; all 247 sessions show; December never
leaves the month table." S245 buys a month's book at the month's last close, and the freeze
writes the month only once the next month's first session is on file, so between the two:
the month's last-session night (the engine's `closed_leg`) and the next month's first days
before the freeze (`curve_months`, read by `track_record.awaiting_freeze`).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import rebalance_calendar as rc
from src.engine.track_record import awaiting_freeze, calendar_month_returns
from src.ui.views.portfolio_view import build_portfolio_history, daily_with_live
from tests.test_s245_last_session_fill import _market, _run


@pytest.fixture
def covered(monkeypatch):
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)


# ── The engine ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize("end, start, close", [
    ("2026-12-31", "2026-11-30", "2026-12-31"),   # the change-over: December's book was bought on 1 Dec
    ("2027-01-29", "2026-12-31", "2027-01-29"),   # a month on the last-session rule
])
def test_the_last_session_night_reads_the_month_the_freeze_will_write(covered, end, start, close):
    meta = _run(*_market(44, end), f"s286_{end}")["live_meta"]
    frozen = _run(*_market(44, "2027-02-10"), "s286_frozen")
    a, b = pd.Timestamp(start), pd.Timestamp(close)
    assert meta["mtd_basis"] == "sold book"
    assert meta["mtd_from"] == a, "from the previous month's last close, as the curve measures it"
    for live, curve in (("strategy_mtd", "equity_curve"), ("strategy_mtd_gross", "equity_gross"),
                        ("benchmark_mtd", "benchmark")):
        eq = frozen[curve]
        assert meta[live] == pytest.approx(eq[b] / eq[a] - 1.0, rel=1e-12, abs=1e-15), live
    leg = meta["closed_leg"]
    assert leg.index[0] > a and leg.index[-1] == b
    assert list(leg.index) == [d for d in frozen["equity_curve"].index if a < d <= b], "every session of the month"


def test_31_dec_counts_the_old_books_1_dec_session(covered):
    meta = _run(*_market(44, "2026-12-31"), "s286_prefill")["live_meta"]
    assert meta["mtd_pre_fill"] != 0.0, "the November book earned 30 Nov -> 1 Dec"
    assert meta["closed_leg"].index[0] == pd.Timestamp("2026-12-01")


def test_a_mid_month_night_has_no_closed_leg(covered):
    meta = _run(*_market(44, "2026-12-15"), "s286_mid")["live_meta"]
    assert meta["closed_leg"] is None


def test_the_next_months_first_session_carries_the_closed_month(covered):
    res = _run(*_market(44, "2027-01-01"), "s286_jan1")
    months = res["live_meta"]["curve_months"]
    assert list(months)[-1] == "2026-12"
    frozen = calendar_month_returns(_run(*_market(44, "2027-02-10"), "s286_frozen")["equity_curve"])
    assert months["2026-12"]["strategy"] == pytest.approx(float(frozen[pd.Period("2026-12", "M")]), rel=1e-12)


# ── Which months are awaiting the freeze ────────────────────────────────────


def _meta(live: str, **months) -> dict:
    return {"mtd_period": live,
            "curve_months": {k.replace("_", "-"): {"strategy": v, "benchmark": -v} for k, v in months.items()}}


def _ledger(*keys: str) -> dict:
    return {"inception": "2026-01", "months": {k: {"strategy": 0.01, "benchmark": 0.0} for k in keys}}


def test_only_closed_months_after_the_last_frozen_one():
    meta = _meta("2027-01", **{"2026_10": 0.01, "2026_11": 0.02, "2026_12": 0.0087254117})
    assert awaiting_freeze(_ledger("2026-10", "2026-11"), meta) == {
        "2026-12": {"strategy": 0.008725, "benchmark": -0.008725}}, "rounded as the freeze stores it"
    assert awaiting_freeze(_ledger("2026-10"), meta).keys() == {"2026-11", "2026-12"}
    assert awaiting_freeze(_ledger("2026-10", "2026-11", "2026-12"), meta) == {}


def test_not_the_month_in_progress_nor_across_a_gap():
    meta = _meta("2026-12", **{"2026_11": 0.02, "2026_12": 0.01})
    assert awaiting_freeze(_ledger("2026-10"), meta).keys() == {"2026-11"}
    assert awaiting_freeze(_ledger("2026-08"), meta) == {}, "September is missing: nothing is chained across it"
    assert awaiting_freeze(None, meta) == {}
    assert awaiting_freeze(_ledger("2026-10"), {"mtd_period": "2026-12"}) == {}


# ── The Portfolio's month chain and daily path ──────────────────────────────


def _curve(start: str, end: str, seed: int) -> pd.Series:
    days = pd.bdate_range(start, end)
    r = np.random.default_rng(seed).normal(0.0006, 0.01, len(days))
    r[0] = 0.0
    return pd.Series(np.cumprod(1.0 + r), index=days)


def _record(end: str) -> tuple[dict, pd.Series, pd.Series]:
    eq, bm = _curve("2026-09-30", end, 1), _curve("2026-09-30", end, 2)
    return {"equity_curve": eq, "benchmark": bm}, eq, bm


def _frozen(eq: pd.Series, bm: pd.Series, *keys: str) -> dict:
    s, b = calendar_month_returns(eq), calendar_month_returns(bm)
    return {"inception": "2026-10", "months": {
        k: {"strategy": round(float(s[pd.Period(k, "M")]), 6), "benchmark": round(float(b[pd.Period(k, "M")]), 6),
            "origin": "recorded"} for k in keys}}


def test_before_the_freeze_the_closed_month_stays_in_the_chain():
    record, eq, bm = _record("2026-12-31")
    s, b = calendar_month_returns(eq), calendar_month_returns(bm)
    meta = {"mtd_period": "2027-01", "strategy_mtd": 0.01, "benchmark_mtd": 0.005, "as_of": pd.Timestamp("2027-01-01"),
            "curve_months": {str(p): {"strategy": float(s[p]), "benchmark": float(b[p])} for p in s.index[-3:]}}
    before = build_portfolio_history(record, 1e7, _frozen(eq, bm, "2026-10", "2026-11"), meta,
                                     today=pd.Timestamp("2027-01-01"))
    after = build_portfolio_history(record, 1e7, _frozen(eq, bm, "2026-10", "2026-11", "2026-12"), meta,
                                    today=pd.Timestamp("2027-01-01"))
    grid = before["monthly_grid"].set_index("Period")
    assert grid.loc["2026-12", "Origin"] == "Closed, awaiting freeze"
    assert grid.loc["2026-12", "Strategy Net"] == round(float(s[pd.Period("2026-12", "M")]), 6)
    assert before["equity"].iloc[-1] == pytest.approx(after["equity"].iloc[-1], rel=1e-15), "nothing jumps at the freeze"
    assert before["equity_daily"].equals(after["equity_daily"])
    dec = before["equity_daily"].loc["2026-12-01":"2026-12-31"]
    assert len(dec) == len(eq.loc["2026-12-01":"2026-12-31"]), "December's sessions, not one step"


def test_a_refused_nifty_1000_month_is_not_chained():
    record, eq, bm = _record("2026-12-31")
    s = calendar_month_returns(eq)
    meta = {"mtd_period": "2027-01", "curve_months": {"2026-12": {"strategy": float(s.iloc[-1]), "benchmark": 0.0}}}
    record["unpriced"] = {"2026-12-30": ["ABC"]}
    hist = build_portfolio_history(record, 1e7, _frozen(eq, bm, "2026-10", "2026-11"), meta)
    assert "2026-12" not in set(hist["monthly_grid"]["Period"])


def test_the_last_session_night_draws_the_months_sessions():
    record, eq, bm = _record("2026-11-30")
    full_s, full_b = _curve("2026-09-30", "2026-12-31", 1), _curve("2026-09-30", "2026-12-31", 2)
    days = full_s.loc["2026-12-01":].index
    leg = pd.DataFrame({"strategy": full_s.pct_change().loc[days], "benchmark": full_b.pct_change().loc[days]})
    dec_s = float(full_s.iloc[-1] / full_s.loc["2026-11-30"] - 1.0)
    dec_b = float(full_b.iloc[-1] / full_b.loc["2026-11-30"] - 1.0)
    meta = {"mtd_period": "2026-12", "mtd_basis": "sold book", "strategy_mtd": dec_s, "benchmark_mtd": dec_b,
            "closed_leg": leg, "fill_date": days[-1], "as_of": days[-1]}
    hist = build_portfolio_history(record, 1e7, _frozen(eq, bm, "2026-10", "2026-11"), meta,
                                   today=pd.Timestamp("2026-12-31"))
    daily = hist["equity_daily"]
    assert list(daily.loc["2026-12-01":].index) == list(days), "every December session"
    assert daily.iloc[-1] == pytest.approx(hist["equity"].iloc[-1], rel=1e-12), "ends on the account value"
    assert hist["benchmark_daily"].index[-1] == days[-1]
    # Today's fill bought January's book: nothing after the closed month to add.
    table = pd.DataFrame({"Symbol": ["ABC"], "Shares": [10.0]})
    prices = pd.DataFrame({"ABC": 100.0}, index=full_s.index)
    eq_out, _bm = daily_with_live(hist, table, prices, meta, None, float(hist["equity"].iloc[-1]), 1000.0)
    assert eq_out.index[-1] == days[-1] and len(eq_out) == len(daily)
