"""S264 C04-023: the backtester gives no rate a year for a run under a year, the rule the page and the record use.

GIPS: "Returns for periods of less than one year must not be annualized" (C05-002 gave the record that rule and
`backtest_page.a_year` already had it). The engine's `ann_return`, `cagr_gross` and `ann_bench` still scaled a
part-year up, and the Calmar was built on the scaled figure, so a six-month run's "A year before costs" on the
Backtest page read a doubled half-year beside "A year, compounded" reading "–". One helper, `metrics.a_year_rate`,
now holds the rule for both.
"""
from __future__ import annotations

import numpy as np
import pytest

from src.engine import backtest_page as bp
from src.engine.metrics import MIN_YEARS_TO_ANNUALISE, a_year_rate, cagr
from src.ui import formats as fmt
from tests._synthetic import walk


def test_the_helper_gives_no_rate_under_a_year():
    assert MIN_YEARS_TO_ANNUALISE == 1.0
    assert np.isnan(a_year_rate(0.10, 0.5))
    assert np.isnan(a_year_rate(0.10, 0.999))
    assert a_year_rate(0.10, 1.0) == pytest.approx(0.10)
    assert a_year_rate(0.21, 2.0) == pytest.approx(cagr(0.21, 2.0))
    assert a_year_rate(-1.0, 2.0) == -1.0, "nothing left is still -100% a year"
    assert np.isnan(a_year_rate(float("nan"), 2.0)), "no index is no rate, not -100% (cagr's answer for NaN)"


def _run(months: int):
    from src.engine.backtester import run_backtest

    run = run_backtest
    while hasattr(run, "__wrapped__"):
        run = run.__wrapped__
    px = walk(900, 30, 7, start="2018-01-01", drift=0.0004, vol=0.015)
    return run(f"c04_023_{months}", px, top_n=10, _benchmark_close=px.mean(axis=1), backtest_months=months,
               stateful_history=True)


def test_a_run_under_a_year_gives_no_rate_a_year_and_the_page_reads_a_dash():
    res = _run(6)
    st, eq = res["stats"], res["equity_curve"]
    assert st["window_years"] < 1
    for k in ("ann_return", "cagr_gross", "ann_bench", "calmar"):
        assert np.isnan(st[k]), k
    assert bp.a_year(eq) is None, "the engine and the page agree"
    assert fmt.pct(st["cagr_gross"], signed_=False) == fmt.DASH, "'A year before costs' reads a dash"
    assert np.isfinite(st["total_return"]) and np.isfinite(st["sharpe"]), "the figures that are not a rate stay"


def test_a_run_over_a_year_is_unchanged():
    res = _run(24)
    st, eq = res["stats"], res["equity_curve"]
    assert st["window_years"] > 1
    assert st["ann_return"] == pytest.approx(cagr(st["total_return"], st["window_years"]))
    assert st["ann_return"] == pytest.approx(bp.a_year(eq))
    assert st["calmar"] == pytest.approx(st["ann_return"] / abs(st["max_drawdown"]))
    assert np.isfinite(st["cagr_gross"]) and np.isfinite(st["ann_bench"])
