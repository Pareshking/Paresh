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


def test_runtime_contains_no_removed_quantitative_r2_tokens() -> None:
    root = Path(__file__).resolve().parents[1]
    # R2 is now a deliberate infrastructure boundary. This legacy guard is
    # about removed quantitative/UI terminology, so storage infrastructure is
    # outside its scope.
    paths = [
        root / "app.py",
        *sorted(p for p in (root / "src").rglob("*.py") if "src/storage" not in str(p.relative_to(root))),
    ]
    forbidden = ("R²", "R^2", "Sharpe × R")
    offenders = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if any(token in text for token in forbidden):
            offenders.append(str(path.relative_to(root)))
    assert offenders == []


def test_known_price_paths_do_not_forward_fill_prices_or_benchmark_returns() -> None:
    root = Path(__file__).resolve().parents[1]
    paths = [
        root / "src/loaders/price_loader.py",
        root / "src/ui/views/qualified_view.py",
    ]
    offenders = [
        str(p.relative_to(root))
        for p in paths
        if ".ffill(" in p.read_text(encoding="utf-8")
    ]
    assert offenders == []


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
    rank_slow = calc_slow.get_rankings(index_info, mcaps, close_prices_df=close_p, high_prices_df=high_p)

    # Fast path: _precompute_signals first
    calc_fast = MomentumEngine(prices, high_df=high_p, low_df=low_p, close_df=close_p, volume_df=vol_p, weights=[0.2]*5)
    apply_calendar_momentum(calc_fast)
    calc_fast._precompute_signals(mcaps, close_p)
    rank_fast = calc_fast.get_rankings(index_info, mcaps, close_prices_df=close_p, high_prices_df=high_p)

    # Both paths must produce the same set of symbols and the same column list
    assert set(rank_slow["Symbol"]) == set(rank_fast["Symbol"])
    static_cols = [
        "CMP", "Above 50 EMA", "% 50 EMA", "52W High", "% High",
        "Near 52W High", "ATH", "% ATH", "At ATH",
        "1M Return", "3M Return", "6M Return", "9M Return", "12M Return",
        "1M Sharpe", "3M Sharpe", "6M Sharpe", "9M Sharpe", "12M Sharpe",
        "Max DD 1M", "Max DD 3M", "Max DD 6M", "Max DD 9M", "Max DD 12M",
        "ATR", "ATR %", "Stop Loss", "Chand Exit",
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
    calc.get_rankings(index_info, mcaps, close_prices_df=close_p, high_prices_df=high_p)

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
