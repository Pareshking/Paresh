"""S236 F15: the Market page builds its breadth readings once (mq.raw_readings) and passes them down; what it passes
is what each reading gives on its own."""
import numpy as np
import pandas as pd

from src.engine import market_questions as mq


def _prices(n=420, k=150):
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2024-01-01", periods=n)
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (n, k)), axis=0)), index=idx,
                        columns=[f"S{i}" for i in range(k)])


def test_raw_readings_equal_each_reading_built_alone():
    px = _prices()
    raw = mq.raw_readings(px)
    pd.testing.assert_series_equal(raw["above_200"], mq._share_above_ema(px, 200))
    pd.testing.assert_series_equal(raw["above_50"], mq._share_above_ema(px, 50))
    pd.testing.assert_series_equal(raw["net_new_highs"], mq._net_new_highs(px))
    pd.testing.assert_frame_equal(raw["highs_lows"], mq.highs_lows(px))


def test_breadth_answer_is_the_same_with_the_readings_passed_in():
    px = _prices()
    bench = px.mean(axis=1)
    a, b = mq.breadth_answer(px, bench), mq.breadth_answer(px, bench, raw=mq.raw_readings(px))
    assert a == b


def test_the_flags_are_built_once(monkeypatch):
    calls = []
    orig = mq._hl_flags
    monkeypatch.setattr(mq, "_hl_flags", lambda *a, **k: calls.append(1) or orig(*a, **k))
    mq.raw_readings(_prices())
    assert len(calls) == 1
