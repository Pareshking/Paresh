import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine.calendar_momentum import (
    apply_calendar_momentum,
    latest_as_of_date,
    _winsorised_cross_section_z,
)
from src.engine.momentum import MomentumEngine
from src.ui.components import compute_signals


def _prices(rows: int = 80, cols: int = 3) -> pd.DataFrame:
    idx = pd.date_range("2026-01-01", periods=rows, freq="B")
    base = np.arange(rows, dtype=float) + 100.0
    data = {f"S{i}": base * (1.0 + 0.01 * i) for i in range(cols)}
    return pd.DataFrame(data, index=idx)


def test_calendar_cross_section_missing_factor_is_not_synthetic_zero() -> None:
    prices = _prices()
    prices.iloc[-1, 2] = np.nan
    calc = MomentumEngine(prices, weights=[1.0, 0.0, 0.0, 0.0, 0.0])
    apply_calendar_momentum(calc)
    latest = calc.momentum_scores.iloc[-1]
    assert latest.isna().all()


ROOT = Path(__file__).resolve().parents[1]

# The engine and view files that described the removed Sharpe x R² method. Cloudflare R2 storage has no place in
# them, so a bare "R2" there is the method's residue; elsewhere "R2" is the storage (src/storage, the loaders).
_R2_METHOD_FILES = (
    "src/engine/momentum.py",
    "src/engine/calendar_momentum.py",
    "src/engine/backtester.py",
    "src/ui/views/ranking_view.py",
    "src/ui/views/backtest_view.py",
)


def test_runtime_contains_no_removed_r2_methodology_text() -> None:
    """The R² scoring was removed, and no runtime text may still describe it.

    One test for what two guarded with different file lists and tokens (S264 T04-017; the other was
    tests/test_v1_r2_removed.py): "R²", "R^2" and "Sharpe ×" in app.py and every src/ file, and "R2" as well in the
    five files that described the method. Identifiers such as cs_r2 are lower case and not matched."""
    for rel in _R2_METHOD_FILES:
        assert (ROOT / rel).is_file(), f"{rel} moved: point _R2_METHOD_FILES at its new place"
    offenders = []
    for path in [ROOT / "app.py", *sorted((ROOT / "src").rglob("*.py"))]:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        tokens = ("R²", "R^2", "Sharpe ×") + (("R2",) if rel in _R2_METHOD_FILES else ())
        hits = [t for t in tokens if t in text]
        if hits:
            offenders.append((rel, hits))
    assert offenders == []


# Every forward fill in the app, src/ and the sync scripts, by file, with what it fills (3 Dec 2026). None fills a
# price the ranking reads beyond its bound: the two engine ones are capped (ANCHOR_STALENESS_LIMIT, CARRY_MAX_AGE),
# the rest value a holding on its last print or line a second series up with a chart's or a book's dates.
_REVIEWED_FORWARD_FILLS = {
    "src/engine/actions.py": 1,              # the book valued on each holding's last print
    "src/engine/after_tax.py": 1,            # each holding's last price at the end of the replay
    "src/engine/backtest_page.py": 1,        # a series put on the chart's dates
    "src/engine/limit_study.py": 1,          # a year on, a share that stopped trading at its last close, ten sessions at most (S389)
    "src/newlook/lib/beside_shares.py": 1,   # the yearly dividend yield as last printed, for an estimate of dividends (S389)
    "src/engine/backtest_rules.py": 2,       # a sold stock at its last print, as the book valued it; the index on the
                                             # days of the two curves compared (S329)
    "src/engine/backtester.py": 2,           # holdings on their last print; the benchmark on the price calendar
    "src/engine/book_accounting.py": 2,      # prices at the fill and the last two sessions (from portfolio_view,
                                             # S264 C09-015)
    "src/engine/book_risk.py": 1,            # returns on the last print, as the backtester values holdings
    "src/engine/calendar_momentum.py": 3,    # the anchor price, and the close across a hole for the
                                             # volatility (C04-031), both limit=ANCHOR_STALENESS_LIMIT
    "src/engine/early_history.py": 2,        # a day without a trade, before 2010 only: up to 20 sessions, then a share of
                                             # the last price (S334)
    "src/engine/market_questions.py": 1,     # a stock's last close in the week
    "src/engine/momentum_health.py": 1,      # a member gone during the month at its last close; only names
                                             # priced at the month's start are read, so the fill stays in the
                                             # month (S264 C14-012, C05-024)
    "src/engine/owntest/panel.py": 2,        # a holding on its last print; an index put on
                                             # the shares' days (S388)
    "src/engine/owntest/results.py": 1,      # the index put on the account's days (S388)
    "src/engine/peer_index.py": 1,           # a member's last close across a hole, limit=ANCHOR_STALENESS_LIMIT,
                                             # read only on its own next print (S264 C05-027)
    "src/engine/pipeline.py": 1,             # carry_last_prints, within CARRY_MAX_AGE
    "src/engine/rule_past.py": 8,            # past prices, counted once a week (S389): a series on another's days; a share a past list held at its
                                             # last close, as the engine values it (six); a past evening's shares, five sessions back at most, as track_record's
    "src/engine/system_momentum.py": 1,      # the month-to-date tile's rule, as momentum_health's
    "src/engine/track_record.py": 1,         # limit=5
    "src/loaders/nse_adjusted.py": 2,        # the previous close a day's move is measured from
    "src/loaders/own_test_tables.py": 1,     # the ratio of actual to adjusted price between the days it is kept for (S388)
    "src/loaders/nse_prices.py": 1,          # a scaling ratio between the dates it is known on
    "src/loaders/result_parts.py": 1,        # not a price: which filing of one quarter holds the figures, when a later one names no quarter
    "src/newlook/figures/actions.py": 1,     # the index on the shares' days
    "src/newlook/figures/data.py": 1,        # a share's close before today's, five sessions back at most
    "src/newlook/figures/guide.py": 2,       # a line of a picture on the days it is drawn; the shares of one day at their last close
    "src/newlook/figures/screener.py": 3,    # a past evening's place in the filters, at each share's last close (two; one that has not traded for ten
                                             # days is left out); a day's move across two sessions without a trade at most
    "src/newlook/figures/stock.py": 1,       # the middle share of a period: a member of its first day at its last close, also when it has left
    "src/newlook/figures/watchlist.py": 1,   # a line of a picture on the ends of its weeks
    "src/newlook/lib/data_checks.py": 3,     # two files on one day of a year ago, seven days back at most (two); past prices: a company that left
    "src/newlook/lib/guide_counts.py": 1,    # past prices: a company that left keeps its last price for that month
    "src/newlook/lib/book_figures.py": 2,    # a holding, and a member of the range, at its last close (the second: ten sessions)
    "src/newlook/lib/index_counts.py": 1,    # an index's published yield on the days between two figures of it
    "src/newlook/lib/market_figures.py": 2,  # a member of the year's first day at its last close, also when it has left
    "src/newlook/lib/past_prices.py": 4,     # a scaling ratio between the days two price files both have (twice at their join, once for a gap filled after it); since which day a share has closes
    "src/newlook/lib/record.py": 2,          # the index on the record's days, empty after its own last close; a share the record held at its last close
    "src/newlook/lib/shares.py": 2,          # a day's move across two sessions without a trade at most; a line of a picture, five sessions at most
    "src/newlook/lib/stock_past.py": 2,      # past prices: a share's close a year before, ten sessions back at most; a company that left keeps its last price
    "src/newlook/lib/systems.py": 1,         # the index beside a list that is in cash, on the days after the last sale
    "src/newlook/lib/usual_counts.py": 1,    # past prices: a company that left keeps its last price for that month
    "src/newlook/figures/sectors.py": 4,     # past prices: a company that left (two); an index of the exchange a few days behind (two, five days at most)
    "src/newlook/lib/sector_counts.py": 3,   # past prices: a company that left keeps its last price; the last ten sessions; an index's last close of a year
    "src/newlook/lib/share_past.py": 4,      # past prices: a company that left keeps its last price (two); the last ten sessions; one day's own last print
    "src/newlook/lib/studies.py": 3,         # past prices: a company that left keeps its last price; the index on the shares' days;
                                             # a sector index's last close of a year
    "src/ui/stock_chart.py": 1,              # an overlay on the chart's dates
    "src/ui/views/dashboard_home_view.py": 1,    # a breadth line on the chart's dates
    "src/ui/views/market_questions_view.py": 2,  # chart series on one index
    "src/ui/views/portfolio_page.py": 3,     # the market series on the equity curve's dates
    "src/ui/views/portfolio_view.py": 4,     # holdings from the fill on, and the benchmark on the equity dates
}


def _forward_fills(text: str) -> int:
    """Calls of .ffill() or .pad(), and calls with method="ffill" or "pad" (reindex, fillna), from the syntax tree:
    a comment that names one is not counted."""
    count = 0
    for n in ast.walk(ast.parse(text)):
        if not isinstance(n, ast.Call):
            continue
        named = isinstance(n.func, ast.Attribute) and n.func.attr in ("ffill", "pad")
        by_method = any(k.arg == "method" and isinstance(k.value, ast.Constant) and k.value.value in ("ffill", "pad")
                        for k in n.keywords)
        count += named or by_method
    return count


def test_every_forward_fill_in_the_app_and_the_sync_is_a_reviewed_one() -> None:
    """A forward fill invents a price for a day a stock did not trade. The price loader and the qualified view hold
    none, and every other one is listed above with what it fills; a new one anywhere in app.py, src/ or
    scripts/sync_*.py fails here until it is reviewed and listed (S264 T04-017: this read two files for ".ffill(",
    so one added in the engine or the sync went unseen)."""
    files = [ROOT / "app.py", *sorted((ROOT / "src").rglob("*.py")), *sorted((ROOT / "scripts").glob("sync_*.py"))]
    found = {}
    for path in files:
        n = _forward_fills(path.read_text(encoding="utf-8"))
        if n:
            found[path.relative_to(ROOT).as_posix()] = n
    assert "src/loaders/price_loader.py" not in found and "src/ui/views/qualified_view.py" not in found
    assert found == _REVIEWED_FORWARD_FILLS


def test_cross_section_z_fewer_than_3_obs_is_nan() -> None:
    # A row with fewer than 3 real observations must stay all-NaN —
    # the same contract the retired zscore_series enforced, now on the
    # production function that actually runs in the ranking pipeline.
    scores = pd.DataFrame({"A": [1.0], "B": [2.0], "C": [np.nan]})
    z = _winsorised_cross_section_z(scores)
    assert z.iloc[0].isna().all()


def test_cross_section_z_zero_variance_is_nan() -> None:
    # A constant cross-section (zero spread) must stay all-NaN.
    scores = pd.DataFrame({"A": [5.0, 5.0], "B": [5.0, 5.0], "C": [5.0, 5.0]})
    z = _winsorised_cross_section_z(scores)
    assert z.notna().sum().sum() == 0


def test_cross_section_z_normal_cross_section_is_finite() -> None:
    # A healthy cross-section must produce finite z-scores.
    rng = np.random.default_rng(0)
    data = {f"S{i}": rng.normal(0, 1, 30) for i in range(20)}
    scores = pd.DataFrame(data)
    z = _winsorised_cross_section_z(scores)
    assert np.isfinite(z.to_numpy()[z.notna().to_numpy()]).all()


def test_cross_section_z_nan_stocks_remain_nan() -> None:
    # NaN in a stock's score must propagate as NaN in the z-score.
    scores = pd.DataFrame({"A": [1.0, 2.0], "B": [3.0, np.nan], "C": [2.0, 4.0]})
    z = _winsorised_cross_section_z(scores)
    assert pd.isna(z.loc[z.index[1], "B"])


def test_weight_change_reuses_period_z_scores_without_recompute() -> None:
    # _compute_period_z_scores populates _period_z_scores; _apply_weight_composite
    # reads from it. Changing weights must produce a different composite but must
    # not alter _period_z_scores (proving the expensive Sharpe pass is not repeated).
    from src.engine.calendar_momentum import _compute_period_z_scores, _apply_weight_composite

    prices = _prices(rows=80, cols=5)
    calc = MomentumEngine(prices, weights=[0.2, 0.2, 0.2, 0.2, 0.2])
    _compute_period_z_scores(calc)

    z_before = {m: df.copy() for m, df in calc._period_z_scores.items()}
    scores_equal = _apply_weight_composite(calc, [0.2, 0.2, 0.2, 0.2, 0.2])
    scores_shifted = _apply_weight_composite(calc, [0.5, 0.3, 0.1, 0.05, 0.05])

    # z-scores unchanged across two weight applications
    for m, z in calc._period_z_scores.items():
        assert z.equals(z_before[m]), f"z-scores mutated for {m}M window"

    # composites differ when weights differ
    assert not scores_equal.equals(scores_shifted)


def test_precomputed_signals_match_inline_computation() -> None:
    # _precompute_signals + get_rankings fast path must produce the same
    # signal columns as the inline slow path.
    prices = _prices(rows=120, cols=10)
    close_p = prices * 0.999  # slightly different from adj_close
    high_p = prices * 1.02
    low_p = prices * 0.98
    vol_p = pd.DataFrame(
        {c: [1_000_000.0] * 120 for c in prices.columns},
        index=prices.index,
    )
    mcaps = pd.Series({c: 1e10 for c in prices.columns})
    index_info = pd.DataFrame({"Symbol": list(prices.columns), "Industry": "TEST"})

    # Inline path: no _static_signals
    calc_slow = MomentumEngine(prices, high_df=high_p, low_df=low_p, close_df=close_p, volume_df=vol_p, weights=[0.2]*5)
    apply_calendar_momentum(calc_slow)
    rank_slow = calc_slow.get_rankings(index_info, mcaps, close_prices_df=close_p)

    # Fast path: _precompute_signals first
    calc_fast = MomentumEngine(prices, high_df=high_p, low_df=low_p, close_df=close_p, volume_df=vol_p, weights=[0.2]*5)
    apply_calendar_momentum(calc_fast)
    calc_fast._precompute_signals(mcaps, close_p)
    rank_fast = calc_fast.get_rankings(index_info, mcaps, close_prices_df=close_p)

    # Both paths must produce the same set of symbols and the same column list
    assert set(rank_slow["Symbol"]) == set(rank_fast["Symbol"])
    static_cols = [
        "CMP", "Above 50 EMA", "% 50 EMA", "52W High", "% High",
        "Near 52W High", "ATH", "% ATH", "At ATH",
        "1M Return", "3M Return", "6M Return", "9M Return", "12M Return",
        "1M Sharpe", "3M Sharpe", "6M Sharpe", "9M Sharpe", "12M Sharpe",
        "Max DD 1M", "Max DD 3M", "Max DD 6M", "Max DD 9M", "Max DD 12M",
        "Persistence", "Volume", "Market Cap (Cr)", "Short History",
        "FFill %", "Data Gap",
    ]
    for col in static_cols:
        assert col in rank_fast.columns, f"Column '{col}' missing from fast-path result"
        # Align on Symbol for a fair comparison
        slow_s = rank_slow.set_index("Symbol")[col]
        fast_s = rank_fast.set_index("Symbol")[col]
        shared = slow_s.index.intersection(fast_s.index)
        if pd.api.types.is_numeric_dtype(slow_s):
            np.testing.assert_allclose(
                slow_s[shared].to_numpy(dtype=float, na_value=np.nan),
                fast_s[shared].to_numpy(dtype=float, na_value=np.nan),
                rtol=1e-6,
                equal_nan=True,
                err_msg=f"Column '{col}' diverges between slow and fast paths",
            )
        else:
            assert (slow_s[shared] == fast_s[shared]).all(), (
                f"Column '{col}' (non-numeric) diverges between slow and fast paths"
            )


def test_static_signals_not_recomputed_on_weight_change() -> None:
    # After _precompute_signals populates _static_signals, changing weights and
    # calling get_rankings again must not alter _static_signals.
    prices = _prices(rows=120, cols=8)
    close_p = prices.copy()
    high_p = prices * 1.01
    low_p = prices * 0.99
    mcaps = pd.Series({c: 5e9 for c in prices.columns})
    index_info = pd.DataFrame({"Symbol": list(prices.columns), "Industry": "X"})

    from src.engine.calendar_momentum import _compute_period_z_scores, _apply_weight_composite
    calc = MomentumEngine(prices, high_df=high_p, low_df=low_p, close_df=close_p, weights=[0.2]*5)
    _compute_period_z_scores(calc)
    calc._precompute_signals(mcaps, close_p)
    sig_before = calc._static_signals.copy()

    # Apply new weights and call get_rankings — must hit the fast path
    _apply_weight_composite(calc, [0.5, 0.3, 0.1, 0.05, 0.05])
    calc.get_rankings(index_info, mcaps, close_prices_df=close_p)

    assert calc._static_signals is sig_before or calc._static_signals.equals(sig_before), (
        "_static_signals was mutated by get_rankings on a weight change"
    )


def test_precompute_signals_takes_only_what_it_reads() -> None:
    """S264 C05-010: it took index_info and an intraday high and read neither; the
    high gates read the close."""
    import inspect

    params = list(inspect.signature(MomentumEngine._precompute_signals).parameters)
    assert params == ["self", "market_caps", "close_prices_df"]


def test_historical_dataset_as_of_date_uses_last_observation() -> None:
    idx = pd.date_range("2022-01-03", periods=10, freq="B")
    assert latest_as_of_date(idx) == idx[-1].normalize()


def test_compute_signals_handles_pyarrow_backed_string_flags() -> None:
    rank_df = pd.DataFrame(
        {
            "Symbol": ["A", "B", "C"],
            "Rank": [1, 2, 3],
            "Above 50 EMA": pd.Series(["True", "False", "True"], dtype="string[pyarrow]"),
            "Near 52W High": pd.Series(["True", "True", "False"], dtype="string[pyarrow]"),
            "Composite Rank": pd.Series([1.0, np.nan, 3.0], dtype="float64"),
        }
    )
    signals = compute_signals(rank_df)
    assert isinstance(signals, list)
