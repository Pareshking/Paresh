import numpy as np
import pandas as pd

from src.engine.portfolio import INV_VOL_WINDOW, inverse_volatility


def _returns(periods=80):
    idx = pd.bdate_range("2026-01-01", periods=periods)
    a = np.tile([0.01, -0.01], periods // 2)
    b = np.tile([0.02, -0.02], periods // 2)
    return pd.DataFrame({"A": a, "B": b}, index=idx)


def test_inverse_volatility_uses_only_the_last_63_sessions():
    returns = _returns()
    # A violent start for A, outside the last 63 sessions. Over the whole frame
    # A would be the MORE volatile stock; over the window it is half of B.
    returns.iloc[:17, 0] = np.tile([0.30, -0.30], 9)[:17]
    assert INV_VOL_WINDOW == 63
    weights = inverse_volatility(returns.iloc[-INV_VOL_WINDOW:], ["A", "B"])
    # Volatility ratio over the window is 1:2, so inverse-vol weights are 2:1.
    assert np.isclose(weights["A"], 2.0 / 3.0)
    assert np.isclose(weights["B"], 1.0 / 3.0)
    assert inverse_volatility(returns, ["A", "B"])["A"] < 0.5


def test_zero_volatility_falls_back_to_equal_weight():
    idx = pd.bdate_range("2026-01-01", periods=80)
    returns = pd.DataFrame({"A": 0.01, "B": 0.01}, index=idx)
    weights = inverse_volatility(returns.iloc[-INV_VOL_WINDOW:], ["A", "B"])
    assert np.isclose(weights.sum(), 1.0)
    assert np.all(np.isfinite(weights.values))
    assert np.isclose(weights["A"], 0.5)
    assert np.isclose(weights["B"], 0.5)
