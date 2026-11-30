"""The OHLC indicators of scripts/research/ohlc_indicator_screen.py read the right way round (owner, 30 Nov 2026:
the screen accepted). A steady rise must show a strong trend, +DI ahead of -DI, the close at the top of its range
and closing near the day's high; a missing high is left out, not guessed."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research"))
import ohlc_indicator_screen as ois  # noqa: E402


def _rise(n: int = 80):
    idx = pd.bdate_range("2026-01-01", periods=n)
    close = pd.DataFrame({"UP": 100 * 1.01 ** np.arange(n)}, index=idx)
    return close, close * 1.005, close * 0.99


def test_a_steady_rise_reads_as_a_strong_up_trend_at_the_top_of_its_range():
    close, high, low = _rise()
    ind = ois.indicators(close, high, low)
    last = {k: float(v["UP"].iloc[-1]) for k, v in ind.items()}
    assert last["adx14"] > 60
    assert last["di_spread14"] > 30
    assert last["stoch_k14"] > 95
    assert 0.005 < last["atr_pct14"] < 0.03
    assert abs(last["clv20"] - 1 / 3) < 1e-9                      # (0.01 - 0.005) / 0.015
    assert last["parkinson21"] > 0


def test_a_missing_high_is_left_out_not_guessed():
    close, high, low = _rise()
    high.iloc[-1] = np.nan
    ind = ois.indicators(close, high, low)
    assert np.isnan(ind["stoch_k14"]["UP"].iloc[-1])              # 13 highs of 14: no range, no reading
    assert abs(ind["clv20"]["UP"].iloc[-1] - 1 / 3) < 1e-9          # the 20-day mean skips the day, adds nothing
    assert not np.isnan(ind["stoch_k14"]["UP"].iloc[-2])
    assert set(ois.SPEC_OHLC) == set(ind)
