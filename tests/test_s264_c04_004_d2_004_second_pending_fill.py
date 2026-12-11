"""S264 C04-004 and D2-004: a month's last session has two pending fills (S245), this month's book and next
month's, bought at that close. The second is now costed and sized as the record will strike it once the month
is in its window (owner, 11 Dec 2026: "Fix now")."""
from __future__ import annotations

import pandas as pd
import pytest

from src.engine import backtester as bt
from src.engine import rebalance_calendar as rc
from tests._synthetic import index_walk, walk

# 29 Jan 2027 is the month's last session: 31 Dec's fill (January's book) and today's (February's) are both pending.
LAST_SESSION = "2027-01-29"
LATER = "2027-03-15"


@pytest.fixture
def frames(monkeypatch):
    monkeypatch.setattr(rc.nse_calendar, "covers", lambda year: True)
    days = pd.bdate_range("2025-06-02", LATER)
    days = days[days != pd.Timestamp("2026-12-25")]
    px = walk(len(days), 30, 42, index=days, drift=0.0005)
    bench = index_walk(days, 1042, drift=0.0002, vol=0.01, level=1000)
    return px, bench


def _run(px, bench, end, tag):
    return bt.run_backtest(
        f"s264_c04_004_{tag}_{end}", px.loc[:end], _benchmark_close=bench.loc[:end], top_n=8, rebal_freq=21,
        ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=12, stateful_history=True,
        history_start=pd.Timestamp("2026-01-01"), backtest_months=24,
        hold_cap=0.15, hold_cap_from="2026-01-01", buy_size=0.05, weight_reset_months=(3, 9))


def test_d2_004_the_second_pending_fill_buys_what_the_record_strikes(frames):
    px, bench = frames
    now = _run(px, bench, LAST_SESSION, "now")
    assert now["live_meta"]["fill_date"] == pd.Timestamp(LAST_SESSION), "two pending fills: 31 Dec's and today's"
    book = now["live_book"]
    fill = pd.to_datetime(book["Entry Date"]) == pd.Timestamp(LAST_SESSION)
    bought = book.loc[fill].set_index("Symbol")["Weight %"]
    kept = float(book.loc[~fill, "Weight %"].sum())
    assert len(bought) and bought.max() < (100.0 - kept) / len(bought) - 1e-6, \
        "the buys must be at the buy size, not sharing the cash the sells freed, for the account to show"

    # The same fill once the record holds it in its window: the in-window loop takes the first fill's cost off
    # the account before sizing the buys (`acct *= (1.0 - friction_drag)`).
    tb = _run(px, bench, LATER, "later")["tradebook"]
    struck = tb[(pd.to_datetime(tb["Period Start"]) == pd.Timestamp(LAST_SESSION))
                & tb["Action"].str.contains("BUY")].set_index("Symbol")["Weight %"]
    assert sorted(struck.index) == sorted(bought.index)
    # Before the fix the buys were sized on an account that had not paid the first fill's cost, so each was
    # smaller by that cost's share (about 1e-4 of the weight here).
    assert bought.sort_index().to_numpy() == pytest.approx(struck.sort_index().to_numpy(), rel=1e-12, abs=1e-12)


def test_c04_004_a_buy_into_a_name_the_old_book_never_held_is_costed():
    cols = pd.Index(["A", "B", "C", "D"])
    standing = pd.Series({"A": 0.6, "B": 0.4})          # the first pending book, held to its holdings
    new = pd.Series({"A": 0.5, "C": 0.5})                # C is bought now
    # |0.5 - 0.6| + |0 - 0.4| + |0.5 - 0| = 1.0, one way 0.5; at 30 bps 0.0015 (C left out: 0.25, 0.00075).
    assert bt._fill_cost(new, standing, cols, 30.0) == pytest.approx(0.0015, abs=1e-15)
    full = standing.reindex(cols, fill_value=0.0)
    assert bt._fill_cost(new, full, cols, 30.0) == bt._fill_cost(new, standing, cols, 30.0)


def test_c04_004_the_second_pending_fill_is_costed_over_every_column(frames, monkeypatch):
    px, bench = frames
    calls: list[tuple[pd.Series, pd.Series, float]] = []
    real = bt._fill_cost

    def spy(new_wts, standing, columns, cost_bps):
        out = real(new_wts, standing, columns, cost_bps)
        calls.append((new_wts.copy(), standing.copy(), out))
        return out

    monkeypatch.setattr(bt, "_fill_cost", spy)
    _run(px, bench, LAST_SESSION, "spy")
    assert len(calls) == 2, "two pending fills on the month's last session"
    new_wts, standing, cost = calls[1]
    buys = [s for s in new_wts.index if s not in standing.index]
    assert buys, "the second fill buys names the first book does not hold"
    cols = px.columns
    by_hand = (new_wts.reindex(cols, fill_value=0.0) - standing.reindex(cols, fill_value=0.0)).abs().sum() / 2.0
    assert cost == pytest.approx(float(by_hand) * 30.0 / 10000.0, rel=1e-12)
