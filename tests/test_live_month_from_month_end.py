"""The live month is measured as its frozen month will be (owner, 12 Oct 2026).

A month that holds a rebalance was marked from the FILL close, so the fill-day
session -- earned by the old book -- sat in neither the frozen month before nor
the live one until the month froze. On 12 Oct 2026 Portfolio showed the Nifty 500
at -7.6% in the record and -8.4% from daily closes for the same months; measured
like-for-like from the first fill, both are -8.5%.
"""

import numpy as np
import pandas as pd
import pytest

from src.engine.backtester import run_backtest
from tests._synthetic import index_walk, walk

DATES = pd.bdate_range("2023-01-02", "2026-11-04")


def _market(seed: int = 11, cols: int = 40):
    rng = np.random.default_rng(seed)    # one generator: the benchmark draws after the stocks
    px = walk(len(DATES), cols, rng, index=DATES, drift=0.0004)
    bench = index_walk(DATES, rng, drift=0.0002, vol=0.01, level=1000)
    return px, bench


def _run(px, bench, tag, end, start="2025-11-01", months=12):
    return run_backtest(
        tag, px.loc[:end], _benchmark_close=bench.loc[:end], top_n=10, rebal_freq=21,
        ema_period=20, high_pct=0.0, cost_bps=30.0, buffer_n=15,
        stateful_history=True, history_start=pd.Timestamp(start), backtest_months=months,
    )


def test_the_live_month_equals_its_frozen_month_over_the_same_days():
    px, bench = _market()
    live = _run(px, bench, "lm_live", "2026-10-09")["live_meta"]
    frozen = _run(px, bench, "lm_frozen", "2026-11-04", months=13)
    assert live["mtd_basis"] == "rebalanced book" and live["fill_date"] == pd.Timestamp("2026-10-01")
    assert live["mtd_from"] == pd.Timestamp("2026-09-30"), "from the last close of September"
    assert live["mtd_pre_fill"] != 0.0, "the old book earned the fill day"

    eq, bm = frozen["equity_curve"], frozen["benchmark"]
    s30, o9 = pd.Timestamp("2026-09-30"), pd.Timestamp("2026-10-09")
    assert live["strategy_mtd"] == pytest.approx(eq[o9] / eq[s30] - 1.0, abs=2e-4)
    assert live["benchmark_mtd"] == pytest.approx(bm[o9] / bm[s30] - 1.0, rel=1e-9)
    assert live["benchmark_mtd"] == pytest.approx(bench[o9] / bench[s30] - 1.0, rel=1e-9)


def test_a_systems_first_month_starts_at_its_first_fill():
    """No old book before the first fill: the strategy and the index both start there."""
    px, bench = _market(seed=5)
    meta = _run(px, bench, "lm_first", "2026-10-09", start="2026-10-01", months=1)["live_meta"]
    fill = meta["fill_date"]
    assert fill == pd.Timestamp("2026-10-01")
    assert meta["mtd_from"] == fill and meta["mtd_pre_fill"] == 0.0
    o9 = pd.Timestamp("2026-10-09")
    assert meta["benchmark_mtd"] == pytest.approx(bench[o9] / bench[fill] - 1.0, rel=1e-9)


def test_the_live_month_gross_is_the_net_chain_without_the_cost():
    """(1 + gross) = (1 + pre-fill) x (1 + book), so gross - net = (1 + pre-fill) x cost; net + cost
    was short by pre-fill x cost (S264 C04-009)."""
    px, bench = _market()
    live = _run(px, bench, "lm_gross", "2026-10-09")["live_meta"]
    pre, cost = live["mtd_pre_fill"], live["mtd_cost"]
    assert pre != 0.0 and cost > 0.0
    assert live["strategy_mtd_gross"] - live["strategy_mtd"] == pytest.approx((1.0 + pre) * cost, rel=1e-9)


def test_the_rebalance_schedule_is_not_cached_on_the_whole_price_frame():
    """S264 C04-011: `_build_rebalance_schedule` reads only the price index, so a st.cache_data on it hashed
    the whole frame each call for nothing; `run_backtest`'s own cache covers repeated runs."""
    import inspect

    import src.engine.backtester as bt

    assert inspect.isfunction(bt._build_rebalance_schedule)
