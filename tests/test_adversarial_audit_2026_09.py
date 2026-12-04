"""Regressions from the multi-agent adversarial audit of 2026-09-10.

Every test here failed on the code as it stood before the audit. Each one is
written to fail again if the defect returns, and each names the defect rather
than the fix, so the test survives a reimplementation.

The audit's own governing rule applies to this file too: a passing test is not
evidence of correctness. These pin the specific failures that were reproduced
with counterexamples; they do not certify anything beyond them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

# The engine's own year length: the ratio pins below keep the formula but not a retyped 252 (S264 T01-010).
from src.core.config import HIGH_52W_MIN_OBSERVATIONS, SESSIONS_PER_YEAR
from src.engine import backtester as bt
from src.engine.backtester import (
    _calendar_period_sharpe,
    _composite_z_score,
    _drift_holdings,
    _step_portfolio_allocation,
    run_backtest,
)
from src.engine.calendar_momentum import (
    _calendar_period_metrics,
    _winsorised_cross_section_z,
    calendar_start_positions,
    winsorised_z,
)
from src.engine.portfolio import apply_caps
from tests._synthetic import index_walk, walk


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────
def _universe(n: int = 60, t: int = 800) -> pd.DataFrame:   # the name stays (six tests); drift falls across stocks
    return walk(t, n, 42, start="2023-06-01", drift=np.linspace(0.0012, -0.0004, n), vol=0.018, by_stock=True)


def _benchmark(px: pd.DataFrame, seed: int = 7) -> pd.Series:
    return index_walk(px.index, seed, drift=0.0003, vol=0.009)


# ─────────────────────────────────────────────────────────────────────────────
# A1 — the backtester scored a different signal from the screener
# ─────────────────────────────────────────────────────────────────────────────
def test_backtest_scores_a_holed_anchor_exactly_as_the_screener_does():
    """A one-session gap on the window's opening date must not split the engines.

    The screener carries the anchor forward up to ANCHOR_STALENESS_LIMIT
    sessions; the backtester's copy of the statistic read one exact row. A
    single missing print on the anchor date therefore scored the stock NaN in
    the backtest and a real number on screen -- so the backtest could not have
    bought a name the screener ranked first.

    The pre-existing parity test missed this because its NaN runs were 40
    sessions long, past the staleness limit, where both engines return NaN.
    """
    px = _universe(n=12, t=420)
    end = len(px) - 1
    anchor = int(
        calendar_start_positions(
            pd.DatetimeIndex(px.index), 1, latest_as_of=pd.Timestamp(px.index[-1])
        )[end]
    )
    px.iloc[anchor, px.columns.get_loc("S0")] = np.nan  # exactly one holed session
    lr = np.log(px / px.shift(1))

    backtest, _ = _calendar_period_sharpe(px, lr, end, 1)
    screener, _, _, _ = _calendar_period_metrics(
        px, lr, 1, latest_as_of=pd.Timestamp(px.index[-1])
    )

    assert np.isfinite(screener.iloc[end]["S0"]), "fixture must leave the screener scoring"
    assert np.isfinite(backtest["S0"]), "backtester dropped a stock the screener ranks"
    pd.testing.assert_series_equal(
        backtest.astype(float),
        screener.iloc[end].astype(float),
        check_names=False,
        rtol=1e-9,
        atol=1e-12,
    )


def test_composite_uses_winsorise_then_z_not_z_then_clip():
    """The documented pipeline is winsorise -> z -> clamp, in that order.

    Z-scoring first and clipping afterwards leaves the dispersion inflated by
    the outliers, so every ordinary name scores smaller. Measured on a 200-name
    cross-section with five momentum leaders, 149 names moved by more than 0.05
    and two of the top twenty changed. Rank inside ONE window is unaffected --
    both maps are monotone -- but the composite sums five of them, so a
    fat-tailed window silently carried less than its configured weight.
    """
    rng = np.random.default_rng(7)
    raw = pd.Series(rng.normal(0, 1, 200), index=[f"S{i}" for i in range(200)])
    raw.iloc[:5] = [9.0, 8.2, 7.5, 6.9, 6.1]

    z_then_clip = ((raw - raw.mean()) / raw.std(ddof=0)).clip(-3.0, 3.0)
    engine = winsorised_z(raw)
    reference = _winsorised_cross_section_z(
        pd.DataFrame([raw.to_numpy()], columns=raw.index)
    ).iloc[0]

    pd.testing.assert_series_equal(engine, reference, check_names=False)
    assert (engine - z_then_clip).abs().max() > 0.1, (
        "fixture must actually distinguish the two pipelines"
    )


def test_backtest_composite_matches_the_screener_composite():
    """End to end: one price frame, one date, one set of scores.

    The screener side is the screener's own engine (MomentumEngine and
    apply_calendar_momentum, which the ranking runs), not a composite rebuilt in
    the test (S264 T01-006).
    """
    from src.engine.calendar_momentum import apply_calendar_momentum
    from src.engine.momentum import MomentumEngine

    px = _universe(n=40, t=500)
    lr = np.log(px / px.shift(1))
    end = len(px) - 1
    windows, weights = [1, 3, 6, 9, 12], [0.10, 0.30, 0.30, 0.20, 0.10]

    engine = _composite_z_score(px, lr, end, windows, weights)

    calc = MomentumEngine(px, weights=weights)
    apply_calendar_momentum(calc)
    assert len(calc.prices) == len(px), "the screener must score the same sessions"
    screener = calc.momentum_scores.iloc[end]

    pd.testing.assert_series_equal(engine, screener, check_names=False, rtol=1e-9)


# ─────────────────────────────────────────────────────────────────────────────
# A2 — concentration caps the backtest accepted and ignored
# ─────────────────────────────────────────────────────────────────────────────
def test_backtest_caps_actually_change_the_result():
    """A 1% stock cap used to produce statistics identical to a 100% one.

    run_backtest took stock_cap and sector_cap, put them in its cache key, and
    never read them again. The Configuration tab showed a limit in force while
    the simulation -- and the "Current Holdings" book the tab tells you to
    trade -- ran with none.
    """
    px = _universe()
    smap = {f"S{i}": ("ALPHA" if i < 30 else "BETA") for i in range(60)}
    bench = _benchmark(px)
    common = dict(top_n=20, sector_map=smap, _benchmark_close=bench)

    loose = run_backtest("adv_loose", px, stock_cap=1.0, sector_cap=1.0, **common)
    tight = run_backtest("adv_tight", px, stock_cap=0.06, sector_cap=0.30, **common)

    assert loose is not None and tight is not None
    assert loose["stats"]["total_return"] != tight["stats"]["total_return"]

    capped = tight["live_book"].groupby("Industry")["Weight %"].sum().max()
    uncapped = loose["live_book"].groupby("Industry")["Weight %"].sum().max()
    # A 30% sector cap is not reachable by a 20-name book split across two
    # industries -- the projection relaxes it to the tightest feasible value
    # and says so. What must hold is that the cap BINDS: the concentration has
    # to come down materially from the uncapped book, and no position may
    # exceed the stock cap the run actually enforced.
    assert capped < uncapped - 5.0, f"cap did not bind: {capped:.1f}% vs {uncapped:.1f}%"
    assert uncapped > 70.0, "fixture must produce a genuinely concentrated book"
    assert tight["live_book"]["Weight %"].max() <= 100.0 / 20 * 1.6


def test_caps_are_enforced_or_reported_never_silently_missed():
    """apply_caps must satisfy the caps it reports, on random shapes.

    The shipped projection clipped to the caps and then renormalised the whole
    vector to 1.0, which lifts the clipped names back through the cap. Twenty
    equal weights under a 6% stock cap and a 40% sector cap came out at 6.98%
    and 58.1% -- against a docstring promising both were "strictly satisfied".
    """
    rng = np.random.default_rng(0)
    for _ in range(200):
        n = int(rng.integers(2, 41))
        syms = [f"S{i}" for i in range(n)]
        smap = {s: f"SEC{int(rng.integers(0, 7))}" for s in syms}
        raw = pd.Series(rng.random(n) + 0.01, index=syms)
        raw /= raw.sum()

        w = apply_caps(
            raw, smap,
            sector_cap=float(rng.uniform(0.05, 1.0)),
            stock_cap=float(rng.uniform(0.01, 0.5)),
            hard=False,  # the retained relax-to-feasible path; hard caps: tests/test_hard_caps.py
        )
        by_sector = pd.Series(w.to_numpy(), index=[smap[s] for s in w.index]).groupby(level=0).sum()

        assert w.sum() == pytest.approx(1.0, abs=1e-9)
        assert (w >= -1e-12).all()
        assert w.max() <= w.attrs["effective_stock_cap"] + 1e-8
        assert by_sector.max() <= w.attrs["effective_sector_cap"] + 1e-8


def test_an_infeasible_cap_pair_is_flagged_not_quietly_relaxed():
    """Twenty names in two industries cannot hold a 40% sector cap."""
    syms = [f"S{i}" for i in range(20)]
    smap = {s: ("ALPHA" if i < 14 else "BETA") for i, s in enumerate(syms)}
    w = apply_caps(pd.Series(1 / 20, index=syms), smap, sector_cap=0.40, stock_cap=0.06,
                  hard=False)

    assert w.attrs["caps_relaxed"] is True
    assert w.attrs["effective_sector_cap"] > 0.40
    assert w.attrs["effective_stock_cap"] > 0.06


# ─────────────────────────────────────────────────────────────────────────────
# A3 — headline statistics that did not mean what they were labelled
# ─────────────────────────────────────────────────────────────────────────────
def _stats(tag: str = "adv_stats") -> dict:
    px = _universe()
    res = run_backtest(tag, px, top_n=20, _benchmark_close=_benchmark(px))
    assert res is not None
    return res


def test_win_rate_counts_profitable_periods_not_periods_that_beat_the_index():
    """The card read "Profitable Periods" and showed the alpha win rate.

    On the audit fixture it printed 83% while every month in the run was
    profitable. A month can lose money and still beat a worse benchmark.
    """
    res = _stats("adv_winrate")
    monthly, stats = res["monthly"], res["stats"]

    assert stats["win_rate"] == pytest.approx(float((monthly["Strategy Net"] > 0).mean()))
    assert stats["beat_rate"] == pytest.approx(
        float((monthly["Alpha vs Benchmark"] > 0).mean())
    )


def test_sharpe_is_mean_excess_over_volatility_not_extrapolated_cagr():
    """Sharpe divided an annualised-from-six-months CAGR by annualised vol.

    That is a geometric numerator over an arithmetic denominator, and the
    numerator was extrapolated from half a year, so the compounding of one
    strong month leaked into a statistic describing the average.
    """
    res = _stats("adv_sharpe")
    stats = res["stats"]
    curve = res["equity_curve"].to_numpy()
    net_daily = pd.Series(curve[1:] / curve[:-1] - 1.0)
    # ddof=0: the site has one volatility convention, the population SD
    # (owner, 11 Nov 2026; docs/TRACK_RECORD.md, TODO S119). This mirrors the
    # engine deliberately -- tests/test_volatility_convention.py is what pins
    # the convention itself.
    expected = (net_daily.mean() * SESSIONS_PER_YEAR - stats["risk_free_rate"]) / (
        net_daily.std(ddof=0) * np.sqrt(SESSIONS_PER_YEAR)
    )

    assert stats["sharpe"] == pytest.approx(expected, rel=1e-6)
    cagr_based = (stats["ann_return"] - stats["risk_free_rate"]) / stats["volatility"]
    assert stats["sharpe"] != pytest.approx(cagr_based, rel=1e-4)


def test_sortino_uses_target_semideviation_not_the_sd_of_losing_days():
    """The denominator was std(negative returns): a different statistic.

    It divides by the count of negative days rather than all days, and measures
    dispersion about the mean of the losses rather than about zero. It matches
    no published Sortino and its error does not even have a fixed sign.
    """
    res = _stats("adv_sortino")
    stats = res["stats"]
    curve = res["equity_curve"].to_numpy()
    net_daily = pd.Series(curve[1:] / curve[:-1] - 1.0)

    # MAR-aligned: shortfall is measured against the SAME risk-free rate the
    # numerator uses, not against zero. Two MARs in one ratio matched no
    # published Sortino.
    rf_daily = stats["risk_free_rate"] / SESSIONS_PER_YEAR
    semidev = (
        np.sqrt((np.minimum(net_daily - rf_daily, 0.0) ** 2).mean()) * np.sqrt(SESSIONS_PER_YEAR)
    )
    ann_excess = net_daily.mean() * SESSIONS_PER_YEAR - stats["risk_free_rate"]
    assert stats["sortino"] == pytest.approx(ann_excess / semidev, rel=1e-6)

    sd_of_losers = net_daily[net_daily < 0].std() * np.sqrt(SESSIONS_PER_YEAR)
    assert semidev != pytest.approx(sd_of_losers, rel=1e-4)


def test_a_run_under_a_year_gives_no_annualised_return():
    """Six months raised to the power of two is not a CAGR. It used to ship with its window beside it; from
    S264 C04-023 it is not given at all (GIPS: "Returns for periods of less than one year must not be
    annualized"), and neither is the Calmar built on it."""
    res = _stats("adv_window")
    stats = res["stats"]
    assert 0.3 < stats["window_years"] < 0.75, "the reported window is ~6 months"
    for k in ("ann_return", "cagr_gross", "ann_bench", "calmar"):
        assert np.isnan(stats[k]), k
    assert np.isfinite(stats["total_return"]) and np.isfinite(stats["sharpe"])
    assert np.isfinite(stats["sharpe_stderr_iid"]) and stats["sharpe_stderr_iid"] > 0


def test_risk_free_rate_is_configuration_not_a_number_buried_in_a_ratio(monkeypatch):
    """The ratios follow the configured rate: a changed rate moves the reported rate and the Sharpe.

    A text search for "0.065" passed with 0.0650 or a new local constant (S264 T01-007).
    """
    from src.core.config import RISK_FREE_RATE

    base = _stats("adv_rf")["stats"]
    assert base["risk_free_rate"] == RISK_FREE_RATE
    monkeypatch.setattr(bt, "RISK_FREE_RATE", RISK_FREE_RATE + 0.05)
    # The ratios themselves are struck in src/engine/metrics.py, from the same config rate (S264 C05-004).
    from src.engine import metrics
    monkeypatch.setattr(metrics, "RISK_FREE_RATE", RISK_FREE_RATE + 0.05)
    moved = _stats("adv_rf_moved")["stats"]
    assert moved["risk_free_rate"] == pytest.approx(RISK_FREE_RATE + 0.05)
    # Sharpe's numerator is the mean excess over the rate, so it falls by 0.05 / volatility.
    assert moved["sharpe"] == pytest.approx(base["sharpe"] - 0.05 / base["volatility"], rel=1e-6)


# ─────────────────────────────────────────────────────────────────────────────
# A4 — turnover measured two different things
# ─────────────────────────────────────────────────────────────────────────────
def test_turnover_has_one_definition_across_every_period():
    """Establishment was hard-coded to 1.0 while later periods used sum|dw|/2.

    The same cost_bps then priced full notional on day one and half notional
    afterwards, and the "Avg Period Turnover" KPI averaged terms that did not
    measure the same quantity.
    """
    res = _stats("adv_turnover")
    monthly = res["monthly"]
    assert monthly["Turnover %"].iloc[0] == pytest.approx(50.0), (
        "establishing a book buys 100% and sells nothing: half a round trip"
    )
    assert (monthly["Turnover %"] <= 100.0 + 1e-9).all()
    for _, row in monthly.iterrows():
        assert row["Cost Drag %"] == pytest.approx(row["Turnover %"] * 30.0 / 10000.0)


def test_turnover_is_measured_against_the_drifted_book_not_the_stale_target():
    """Nobody rebalances between rebalances, so the book arrives drifted.

    Turnover was `|new_target - old_target|/2`, which prices a trade nobody
    makes. Re-strike the SAME targets on a book whose names have moved and it
    reports zero: the winners never get sold back down and the losers never
    get topped up, so the cost of holding a weight constant is free.
    """
    cols = pd.Index(["A", "B", "C"])
    px = pd.DataFrame(
        [[100.0, 100.0, 100.0], [110.0, 90.0, 100.0]],
        index=pd.to_datetime(["2026-01-01", "2026-02-01"]),
        columns=cols,
    )
    book = pd.Series([1 / 3, 1 / 3, 1 / 3], index=cols)

    drifted = _drift_holdings(book, px, 0, 1)
    # w_i (1 + r_i) renormalised: 1.1, 0.9 and 1.0 thirds over their sum.
    assert drifted.sum() == pytest.approx(1.0)
    assert drifted["A"] == pytest.approx(1.1 / 3.0)
    assert drifted["B"] == pytest.approx(0.9 / 3.0)
    assert book.equals(pd.Series([1 / 3, 1 / 3, 1 / 3], index=cols)), "mutated its input"

    _, stale, _ = _step_portfolio_allocation(book, book, cols, 30.0)
    _, real, _ = _step_portfolio_allocation(book, drifted, cols, 30.0)
    assert stale == 0.0, "this is the defect: an unchanged target looks free"
    assert real == pytest.approx(0.1 / 3.0), "0.1/3 must be sold out of A into B"


def test_a_missing_print_drifts_by_one_rather_than_redistributing_its_weight():
    """An unpriceable leg contributes nothing to the accrual loop.

    Dropping it here instead would hand its weight to the survivors and
    manufacture turnover out of a data gap, charging real money for it.
    """
    cols = pd.Index(["A", "B"])
    px = pd.DataFrame(
        [[100.0, 100.0], [100.0, np.nan]],
        index=pd.to_datetime(["2026-01-01", "2026-02-01"]),
        columns=cols,
    )
    book = pd.Series([0.5, 0.5], index=cols)
    assert _drift_holdings(book, px, 0, 1).equals(book)

    # No prior book, and a period the loop skipped, both leave it untouched.
    empty = pd.Series(0.0, index=cols)
    assert _drift_holdings(empty, px, 0, 1).equals(empty)
    assert _drift_holdings(book, px, None, 1).equals(book)
    assert _drift_holdings(book, px, 1, 1).equals(book)


def test_equal_weight_turnover_is_no_longer_quantised_to_whole_positions():
    """The signature of stale differencing, and the reason it went unnoticed.

    Two equal-weight books over the same top_n differ only on the names that
    changed, so `sum|dw|/2` collapses to (names swapped)/top_n -- every reading
    an exact multiple of 5% at top_n=20. Real books do not do that, and a KPI
    that only ever prints round numbers was reporting position count, not
    money moved.
    """
    monthly = _stats("adv_drift")["monthly"]
    later = monthly["Turnover %"].iloc[1:]
    assert len(later) >= 3, "need periods past the establishment fill"
    quantised = np.isclose(later.to_numpy() % 5.0, 0.0, atol=1e-6) | np.isclose(
        later.to_numpy() % 5.0, 5.0, atol=1e-6
    )
    assert not quantised.all(), "turnover is still counting positions, not weights"


# ─────────────────────────────────────────────────────────────────────────────
# A5 — survivorship disclosure
# ─────────────────────────────────────────────────────────────────────────────
def test_every_in_app_backtest_call_site_passes_point_in_time_membership():
    """Three of four call sites omitted _membership entirely.

    _index_mask then returned None on every rebalance and every month on screen
    was scored against today's constituent list -- the exact bias
    src/engine/membership.py exists to remove, reintroduced not by a fallback
    but by an argument nobody passed.
    """
    import ast
    from pathlib import Path

    # Every call, read as syntax: a text search passed when any one call in a module (or a
    # comment) named _membership, while the bug was three of four calls without it (S264 T01-007).
    root = Path(__file__).resolve().parents[1]
    calls = []
    for path in [root / "app.py", *sorted((root / "src").rglob("*.py"))]:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) == "run_backtest":
                calls.append((path.relative_to(root).as_posix() + f":{node.lineno}", {k.arg for k in node.keywords}))
    assert any(where.startswith("src/ui/views/backtest_view.py") for where, _ in calls), calls
    assert any(where.startswith("src/engine/model_record.py") for where, _ in calls), calls
    missing = [where for where, kw in calls if "_membership" not in kw]
    assert not missing, f"run_backtest called without _membership (scores against today's universe): {missing}"


def test_survivorship_coverage_is_counted_and_available_to_the_ui():
    px = _universe()
    res = run_backtest("adv_pit", px, top_n=20, _benchmark_close=_benchmark(px))
    stats = res["stats"]
    covered = stats["pit_periods"] + stats["current_universe_periods"]
    assert covered == stats["n_periods"] and covered >= 1
    # With no membership history supplied, every period must be counted as
    # current-universe rather than quietly presented as point-in-time.
    assert stats["pit_periods"] == 0
    assert stats["current_universe_periods"] >= 1


# ─────────────────────────────────────────────────────────────────────────────
# A6 — the Screener tab (audited in a second pass; tab 1, and the one people use)
# ─────────────────────────────────────────────────────────────────────────────
def _screener(px: pd.DataFrame) -> pd.DataFrame:
    from src.engine.momentum import MomentumEngine

    info = pd.DataFrame(
        {"Symbol": list(px.columns), "Industry": "IT", "Indices": "N50"}
    )
    calc = MomentumEngine(
        px, high_df=px, low_df=px, close_df=px,
        volume_df=pd.DataFrame(1e5, index=px.index, columns=px.columns),
    )
    return calc.get_rankings(
        info, pd.Series(1e4, index=px.columns),
        close_prices_df=px, high_prices_df=px,
    )


def test_a_52_week_high_needs_52_weeks_of_history():
    """The gate used to get EASIER the less history a stock had.

    The screener took max() over the trailing 252 rows with no minimum
    observation count, so a name listed 70 sessions ago got a "52-week high"
    drawn from those 70 sessions, sat 0.0% below it, passed Near-52W-High and
    ranked #1 -- while the backtester, which has always used
    rolling(252, min_periods=126), refused to compute one and excluded it.
    Two definitions of one filter, disagreeing precisely on recent listings.
    (The backtester's window is the last 365 days now, `_rolling_high_at`.)
    """
    T = 500
    idx = pd.bdate_range("2024-06-03", periods=T)
    rng = np.random.default_rng(3)
    cols = {
        f"F{i}": 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.015, T))) for i in range(5)
    }
    # Peaked a year ago, now genuinely 25% below a real 52-week high.
    cols["SEASONED"] = np.concatenate(
        [np.linspace(100, 200, 250), np.linspace(200, 150, 250)]
    )
    px = pd.DataFrame(cols, index=idx)
    px["IPO"] = np.nan
    px.iloc[-70:, px.columns.get_loc("IPO")] = np.linspace(120, 150, 70)

    r = _screener(px).set_index("Symbol")

    assert pd.isna(r.loc["IPO", "52W High"]), "70 sessions is not a 52-week high"
    assert not bool(r.loc["IPO", "Near 52W High"])
    assert r.loc["IPO", "Short History"] == "Yes"
    # The seasoned name still gets a real high and still fails the gate honestly.
    assert r.loc["SEASONED", "52W High"] == pytest.approx(200.0)
    assert not bool(r.loc["SEASONED", "Near 52W High"])

    # And the screener now agrees with the backtester's own definition.
    # The backtester's own high today (the last 365 days, at least HIGH_52W_MIN_OBSERVATIONS closes), not a retyped
    # rolling(252) (S264 T01-010, T01-017).
    bt_high = bt._rolling_high_at(px, len(px) - 1)
    assert HIGH_52W_MIN_OBSERVATIONS > 70      # the IPO's 70 sessions are short of it
    assert pd.isna(bt_high["IPO"])
    assert bt_high["SEASONED"] == pytest.approx(r.loc["SEASONED", "52W High"])


def test_rank_delta_is_measured_against_the_same_population():
    """A rank delta over a fixed population sums to zero. This one did not.

    `Rank` is ranked among the rows that survive the score dropna;
    `Rank (-1M)` was ranked over every price column, including names that had a
    score a month ago and have none today -- delistings, suspensions, vendor
    holes. Each occupies a historical slot that no longer exists, so every
    survivor below it appears to have climbed. On a 40-name universe with 5
    names gone dark the mean "improvement" across the whole book was +3.17.
    """
    T = 500
    idx = pd.bdate_range("2024-06-03", periods=T)
    rng = np.random.default_rng(9)
    px = pd.DataFrame(
        {f"S{i}": 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.018, T))) for i in range(40)},
        index=idx,
    )
    for i in range(5):  # go dark in the last fortnight, but keep >=63 observations
        px.iloc[-14:, px.columns.get_loc(f"S{i}")] = np.nan
    # ...and five that ENTER the ranking only recently. Correcting only for the
    # leavers overshoots the other way: new entrants push today's rank numbers
    # out with no historical counterpart, which took the mean to -2.23.
    for i in range(5, 10):
        px.iloc[:-90, px.columns.get_loc(f"S{i}")] = np.nan

    r = _screener(px)
    assert len(r) < 40, "fixture must actually drop names from today's ranking"

    for col in ("Rank Δ 1M", "Rank Δ 3M"):
        delta = r[col].dropna()
        assert len(delta) > 0
        assert delta.sum() == pytest.approx(0.0, abs=1e-9), (
            f"{col} does not sum to zero: population mismatch"
        )
    # A name that was not RANKABLE on the past date gets no delta at all,
    # rather than a fabricated jump. The 90-session entrants had ~27 prints
    # three months ago, below the 63-observation minimum, so they had no rank
    # then -- and the historical mask is now the history that existed on that
    # date rather than today's count applied backwards.
    entrants = r[r["Symbol"].isin([f"S{i}" for i in range(5, 10)])]
    assert entrants["Rank Δ 3M"].isna().all(), (
        "a stock that was not rankable three months ago cannot have moved"
    )
    assert entrants["Rank Δ 1M"].notna().all(), (
        "it WAS rankable one month ago, so that delta is real"
    )
    assert r["Rank (-1M)"].max() <= r["Rank"].max()


def _screener_rows(at) -> list[str]:
    """The symbols the Screener's table draws, in its frame."""
    import re

    frames = [e for e in at.main if getattr(e, "type", "") == "iframe"]
    return sorted({s for f in frames for s in re.findall(r'<tr data-stock="([^"]+)"', f.proto.srcdoc)})


def _screener_probe():
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).parent / "_screener_probe_app.py"), default_timeout=120).run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    return at


def test_every_index_filter_option_matches_something():
    """6 of 11 options returned an empty screener.

    indices_loader writes SHORT FORMS into the Indices column ("N50",
    "MID150"...). The option list added the long names on top -- plus a
    "NIFTY 500" the app does not load as a constituent index at all -- and the
    filter matched by substring, so selecting "NIFTY 50" filtered for a string
    that appears nowhere in the data.

    Driven through the real render_ranking_view (tests/_screener_probe_app.py):
    the test re-implemented the view's label map and match until 3 Dec 2026
    (S264 T01-005).
    """
    at = _screener_probe()
    search = at.selectbox(key="rank_search_predictive")
    labels = [o.removesuffix(" · index") for o in search.options if o.endswith(" · index")]
    assert "NIFTY 50" in labels and "NIFTY NEXT 50" in labels, labels
    assert "NIFTY 500" not in labels, "the app loads no NIFTY 500 constituent file"
    for label in labels:
        search.set_value(f"[INDEX] {label}").run()
        assert not at.exception, [e.value[:300] for e in at.exception]
        assert _screener_rows(at), f"[INDEX] {label} matches nothing"


def test_nifty_50_filter_does_not_leak_nifty_next_50():
    """"NN50" contains "N50", so substring matching returned both indices.

    On the shipped universe the Nifty 50 filter returned 100 stocks. The probe's
    names: S0 N50, S1 and S6 NN50, S3 "N50, MID150", S4 "N50, NN50".
    """
    at = _screener_probe()
    assert len(_screener_rows(at)) == 8, "the unfiltered table draws every name"
    at.selectbox(key="rank_search_predictive").set_value("[INDEX] NIFTY 50").run()
    assert _screener_rows(at) == ["S0", "S3", "S4"]
    at.selectbox(key="rank_search_predictive").set_value("[INDEX] NIFTY NEXT 50").run()
    assert _screener_rows(at) == ["S1", "S4", "S6"]


# ─────────────────────────────────────────────────────────────────────────────
# A7 — the remaining tabs (third pass: Qualified, Breadth, RRG)
# ─────────────────────────────────────────────────────────────────────────────
def test_market_breadth_does_not_count_a_missing_print_as_a_failure():
    """`_prices > ma` is False wherever either side is NaN.

    mean(axis=1) then divided by the FULL column count, so every stock that
    simply did not print was counted as a stock below its moving average. This
    universe holes a median of 33 symbols per session and 135 on 2026-07-21, so
    a number read as a market-regime signal was biased down by roughly 4% on an
    ordinary day and 18% on a bad one.
    """
    from src.engine.breadth import compute_ma_breadth

    T, N = 300, 100
    idx = pd.bdate_range("2025-01-01", periods=T)
    px = pd.DataFrame({f"S{i}": np.linspace(100, 200, T) for i in range(N)}, index=idx)

    clean = compute_ma_breadth("bt_clean", px, ["50D"], lookback=60)
    assert clean["50D"].iloc[-1] == pytest.approx(100.0)

    holed = px.copy()
    holed.iloc[-1, :15] = np.nan
    assert compute_ma_breadth("bt_holed", holed, ["50D"], lookback=60)["50D"].iloc[-1] == (
        pytest.approx(100.0)
    ), "15 stocks that did not print are not 15 stocks below their MA"

    # A genuine failure must still count, and the denominator must be the
    # stocks that were actually observed.
    mixed = px.copy()
    mixed.iloc[-1, :40] = 50.0        # 40 genuinely below
    mixed.iloc[-1, 40:50] = np.nan    # 10 simply absent
    assert compute_ma_breadth("bt_mixed", mixed, ["50D"], lookback=60)["50D"].iloc[-1] == (
        pytest.approx(50 / 90 * 100)
    )




# ─────────────────────────────────────────────────────────────────────────────
# A8 — the independent prosecution's findings against MY fixes (fifth pass)
# ─────────────────────────────────────────────────────────────────────────────
def test_a_stock_cap_that_neutralises_the_weighting_scheme_says_so():
    """A cap at or below 1/n admits exactly ONE fully-invested portfolio.

    Wiring apply_caps into the backtest made the caps bind and thereby destroyed
    the weighting scheme: at the shipped defaults (20 holdings, 5% stock cap)
    "Inverse Volatility" and "Equal Weight" returned byte-identical books with
    the selector still lit on the user's choice. The maths is unavoidable;
    shipping it silently is not.
    """
    syms = [f"S{i}" for i in range(20)]
    smap = {s: f"IND{i % 6}" for i, s in enumerate(syms)}
    rng = np.random.default_rng(1)
    inv = 1.0 / pd.Series(rng.uniform(0.15, 0.60, 20), index=syms)
    inv /= inv.sum()
    equal = pd.Series(1 / 20, index=syms)

    w_iv = apply_caps(inv, smap, sector_cap=0.30, stock_cap=0.05)
    w_eq = apply_caps(equal, smap, sector_cap=0.30, stock_cap=0.05)
    assert np.allclose(w_iv, w_eq), "fixture must reproduce the collapse"
    # Neutralisation is decided from the RESULT, not inferred from `stock_cap
    # <= 1/n`: the capacity relaxation can raise the effective cap above 1/n and
    # leave the projection genuinely non-equal-weight, in which case claiming
    # otherwise on screen is a false statement. `caps_relaxed` is a separate
    # question and is asserted in its own test.
    assert w_iv.attrs["scheme_neutralised"] is True

    # Above 1/n the scheme binds again and must NOT be flagged.
    loose = apply_caps(inv, smap, sector_cap=0.30, stock_cap=0.15)
    assert loose.attrs["scheme_neutralised"] is False
    assert not np.allclose(loose, equal)


def test_a_scheme_zeroed_name_is_not_revived_by_the_cap_projection():
    """Inverse-vol gives 0 to a symbol with unusable volatility. Redistribution
    handed it 5% of the book anyway — a different portfolio, not a projection."""
    syms = [f"S{i}" for i in range(20)]
    smap = {s: f"IND{i % 6}" for i, s in enumerate(syms)}
    raw = pd.Series(1 / 18, index=syms)
    raw.iloc[:2] = 0.0
    raw /= raw.sum()

    w = apply_caps(raw, smap, sector_cap=0.30, stock_cap=0.10)
    assert w["S0"] == pytest.approx(0.0, abs=1e-12)
    assert w["S1"] == pytest.approx(0.0, abs=1e-12)


def test_caps_relaxed_fires_when_a_cap_is_raised_to_its_own_floor():
    """`relaxed` was set only by the joint-capacity test, so the commonest
    relaxation never flagged and the caller's warning was dead for it."""
    syms = [f"S{i}" for i in range(20)]
    one_sector = {s: "ONLY" for s in syms}
    w = apply_caps(pd.Series(1 / 20, index=syms), one_sector,
                   sector_cap=0.30, stock_cap=0.10, hard=False)
    by_sector = w.sum()
    assert by_sector == pytest.approx(1.0), "20 names in one sector IS 100% of it"
    assert w.attrs["caps_relaxed"] is True, "a 100% single-sector book must be flagged"


def test_single_name_book_still_reports_its_caps():
    w = apply_caps(pd.Series([1.0], index=["X"]), {"X": "A"},
                   sector_cap=0.30, stock_cap=0.10, hard=False)
    assert w["X"] == pytest.approx(1.0)
    assert w.attrs["caps_relaxed"] is True
    assert w.attrs["scheme_neutralised"] is True


def test_sharpe_standard_error_matches_lo_2002():
    """The first version passed the ANNUALISED Sharpe with a daily n and did not
    rescale, understating the true standard error ~9x and presenting a 1.4-sigma
    result as 13-sigma."""
    res = _stats("adv_se")
    stats = res["stats"]
    n, s_ann = stats["n_days"], stats["sharpe"]
    expected = np.sqrt(SESSIONS_PER_YEAR) * np.sqrt((1 + 0.5 * (s_ann / np.sqrt(SESSIONS_PER_YEAR)) ** 2) / n)
    assert stats["sharpe_stderr_iid"] == pytest.approx(expected, rel=1e-9)

    naive = np.sqrt((1 + 0.5 * s_ann**2) / n)
    assert stats["sharpe_stderr_iid"] > naive * 3, "the understating formula is back"


def test_row_and_matrix_paths_agree_on_the_as_of_rule():
    """The matrix path replaced the FINAL row's as-of with latest_as_of_date(),
    which was then today's India date for a recent file; the row path always used
    the last observation. On the shipped tape that made 750 of 750 symbols
    disagree at 3M. latest_as_of_date() is now the last observation, so the frame
    ends on a fixed date (S264 T01-009)."""
    rng = np.random.default_rng(3)
    n, t = 60, 501
    idx = pd.bdate_range(end="2026-09-25", periods=t)
    px = pd.DataFrame(
        {f"S{i}": 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.02, t))) for i in range(n)},
        index=idx,
    )
    lr = np.log(px / px.shift(1))
    end = len(px) - 1
    for months in (1, 3, 6, 12):
        row, _ = _calendar_period_sharpe(px, lr, end, months)
        mat = _calendar_period_metrics(px, lr, months)[0].iloc[end]
        both = row.notna() & mat.notna()
        assert both.sum() > 0
        assert (row[both] - mat[both]).abs().max() < 1e-6, f"{months}M diverges"


def test_both_paths_refuse_a_window_the_data_cannot_cover():
    """searchsorted clamps to 0, so a short frame scored '12-month momentum'
    from whatever few sessions existed. The guard was only in the row path."""
    rng = np.random.default_rng(5)
    t = 170
    idx = pd.bdate_range(end="2026-09-25", periods=t)
    px = pd.DataFrame(
        {f"S{i}": 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.02, t))) for i in range(10)},
        index=idx,
    )
    lr = np.log(px / px.shift(1))
    end = len(px) - 1

    row, _ = _calendar_period_sharpe(px, lr, end, 12)
    mat = _calendar_period_metrics(px, lr, 12)[0].iloc[end]
    assert row.isna().all(), "170 sessions cannot support a 12-month window"
    assert mat.isna().all(), "the matrix path must refuse it too"


def test_period_sharpe_at_sorts_like_the_matrix_path():
    """run_backtest never sorts _adj_close before calling it."""
    rng = np.random.default_rng(11)
    t = 420
    idx = pd.bdate_range("2024-01-01", periods=t)
    px = pd.DataFrame(
        {c: 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.015, t))) for c in "ABC"},
        index=idx,
    )
    shuffled = px.sample(frac=1.0, random_state=2)
    # Log returns precomputed from a shuffled frame are meaningless in BOTH
    # paths -- that is the caller's problem, not this function's. What must hold
    # is that the two paths do the same thing with the same bad input: the
    # matrix path sorts and this one did not, so they returned different
    # numbers from what the docstring calls a single definition.
    lr_s = np.log(shuffled / shuffled.shift(1))
    end = len(shuffled) - 1
    wanted = shuffled.index[end]          # the row the CALLER named

    row, _ = _calendar_period_sharpe(shuffled, lr_s, end, 3)
    # The matrix path sorts, so its positional index no longer matches the
    # caller's. Compare by LABEL: the row path must answer about the row it was
    # asked about, and the matrix path's answer for that same date must agree.
    mat_frame = _calendar_period_metrics(shuffled, lr_s, 3)[0]
    mat = mat_frame.loc[wanted]
    both = row.notna() & mat.notna()
    assert both.sum() > 0, "fixture must leave something scored"
    assert (row[both] - mat[both]).abs().max() < 1e-9, (
        "row and matrix paths disagree about the same date on an unsorted frame"
    )

    # And the row path must not silently answer about a DIFFERENT date. Feed the
    # pre-sorted frame the same log returns, so the only variable is whether
    # `end_idx` survived the reorder.
    sorted_px = shuffled.sort_index()
    lr_same = lr_s.reindex(sorted_px.index)
    pos = int(sorted_px.index.get_loc(wanted))
    row_sorted, _ = _calendar_period_sharpe(sorted_px, lr_same, pos, 3)
    same = row.notna() & row_sorted.notna()
    assert same.sum() > 0
    assert (row[same] - row_sorted[same]).abs().max() < 1e-9, (
        "end_idx was not resolved across the sort: the function answered about "
        "a different row from the one the caller named"
    )


def test_neutralisation_is_observed_not_inferred_from_the_raw_cap():
    """`stock_cap <= 1/n` is not the test; the projection's own output is.

    The capacity relaxation raises the effective cap above 1/n, so a book that
    is genuinely NOT equal-weight was being flagged as neutralised and the
    Portfolio tab printed "5.0% in every name" beside a warning saying 5.3% was
    enforced. The production log shows exactly that relaxation.
    """
    syms = [f"S{i}" for i in range(20)]
    rng = np.random.default_rng(1)
    inv = 1.0 / pd.Series(rng.uniform(0.15, 0.60, 20), index=syms)
    inv /= inv.sum()

    # stock_cap is exactly 1/n, but four sectors at a 10% cap bind first, so the
    # book keeps real dispersion. Until 3 Dec 2026 the fixture was twenty one-name
    # sectors at 30%, which no longer relaxes anything: the book came out equal
    # weight, the dispersion `if` was false and its assertion never ran (S264 T01-008).
    four = {s: f"IND{i % 4}" for i, s in enumerate(syms)}
    w = apply_caps(inv, four, sector_cap=0.10, stock_cap=0.05)
    assert float(w.max() - w.min()) > 1e-4 * float(w.mean()), "fixture no longer exercises the relaxed cap"
    assert w.attrs["scheme_neutralised"] is False, (
        "a book with real dispersion must not be called neutralised"
    )

    # A cap that genuinely admits one portfolio is still caught.
    flat = apply_caps(inv, {s: "ONE" for s in syms}, sector_cap=1.0, stock_cap=0.05)
    assert flat.attrs["scheme_neutralised"] is True


def test_scheme_neutralised_is_not_shared_between_concurrent_runs():
    """It lived on a function attribute -- process-global, and Streamlit serves
    concurrent sessions as threads in one process on a public deployment.

    Checked by behaviour: two runs in threads, one whose cap makes every book equal
    weight and one whose cap cannot, each report their own flag. A text search for
    "scheme_neutralised_seen" passed on a comment and ran nothing (S264 T01-007).
    """
    import threading

    px = _universe()
    bench = _benchmark(px)
    out: dict[str, bool] = {}

    def run(tag, **caps):
        res = bt.run_backtest.__wrapped__(tag, px, top_n=20, _benchmark_close=bench,
                                          weight_method="Inverse Volatility", **caps)
        out[tag] = res["stats"]["scheme_neutralised"]

    # 20 names at a 5% cap admit one book, equal weight; at 50% inverse volatility survives.
    # A flat run first, so a flag left in the process by it is seen by the runs after.
    run("adv_conc_flat0", stock_cap=0.05)
    jobs = [threading.Thread(target=run, args=("adv_conc_flat",), kwargs={"stock_cap": 0.05}),
            threading.Thread(target=run, args=("adv_conc_free",), kwargs={"stock_cap": 0.50})]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
    assert out == {"adv_conc_flat0": True, "adv_conc_flat": True, "adv_conc_free": False}, out
    assert not hasattr(bt.run_backtest, "last_scheme_neutralised"), "process-global weighting state is back"
