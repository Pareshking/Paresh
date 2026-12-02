"""A run rebalanced every N sessions ranks on its own signal day's index list (S264 C04-001).

The S245 timing (rank on the second-last close, read the book month's list) was applied
to every signal, so a 10-session run's mid-June signal counted as "July's book": it read
the list effective 1 July, three weeks early, and its window moved a month.
"""
from __future__ import annotations

import pandas as pd

from src.engine import rebalance_calendar
from src.engine.backtester import run_backtest
from src.engine.membership import empty_history, record_snapshot
from tests.test_point_in_time_membership import _prices


def _run(px, tag, freq, history):
    return run_backtest(tag, px, top_n=20, rebal_freq=freq, ema_period=20, high_pct=0.0, cost_bps=30.0,
                        buffer_n=30, _membership=history, fill_rule_from=rebalance_calendar.THROUGHOUT)


def _joined_in_july():
    px = _prices()
    cols = list(px.columns)
    h, _ = record_snapshot(empty_history(), "2026-01-02", cols[10:])
    h, _ = record_snapshot(h, "2026-07-01", cols)
    return px, h, set(cols[:10])


def test_a_ten_session_run_never_buys_a_stock_before_it_joined():
    px, history, newcomers = _joined_in_july()
    tb = _run(px, "c04001_ten", 10, history)["tradebook"]
    start = pd.to_datetime(tb["Period Start"])
    assert not (set(tb.loc[start < "2026-07-01", "Symbol"]) & newcomers)
    assert set(tb.loc[start >= "2026-07-01", "Symbol"]) & newcomers      # the fixture bites after the join


def test_the_monthly_calendar_keeps_the_s245_list():
    # Monthly, the July book is signalled on 29 June and ranked on the list effective 1 July (S245),
    # which NSE publishes about four weeks ahead: that is the rule, not a look-ahead.
    px, history, newcomers = _joined_in_july()
    tb = _run(px, "c04001_monthly", 21, history)["tradebook"]
    start = pd.to_datetime(tb["Period Start"])
    july = tb[(start >= "2026-06-25") & (start < "2026-07-05")]
    assert set(july["Symbol"]) & newcomers
