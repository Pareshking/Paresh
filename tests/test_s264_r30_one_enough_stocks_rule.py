"""One named rule for how many stocks a Market reading needs (S264 C05-016, round 30).

The floor was typed twice in src/engine/market_questions.py: `_enough` (the daily shares, against the most stocks
ever counted, 40%) and `_beat_index_12m` (ahead of the index over a year, against the stocks in the list, 20%). Both
now read `enough_stocks`, with each share named; the floors are exactly what they were, so no reading moves.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine import market_questions as mq


def test_the_floor_is_the_one_stated_in_the_docstring():
    most = mq.SHARE_OF_MOST_COUNTED
    assert (mq.enough_stocks(750, most), mq.enough_stocks(220, most), mq.enough_stocks(150, most)) == (300, 100, 75)
    assert (mq.enough_stocks(750, mq.SHARE_OF_MEMBERS), mq.enough_stocks(500, mq.SHARE_OF_MEMBERS)) == (150, 100)
    assert mq.ENOUGH_STOCKS == 100


def test_the_named_rule_is_the_old_floor_at_every_count():
    for n in range(0, 2001):
        assert mq.enough_stocks(float(n), mq.SHARE_OF_MOST_COUNTED) == max(min(100.0, 0.5 * n), 0.4 * n), n
        assert mq.enough_stocks(n, mq.SHARE_OF_MEMBERS) == max(min(100, 0.5 * n), 0.2 * n), n


def test_both_readings_read_the_one_rule(monkeypatch):
    idx = pd.bdate_range("2022-01-03", periods=400)
    prices = pd.DataFrame({f"S{i}": np.linspace(100, 100 + i, len(idx)) for i in range(150)}, index=idx)
    bench = pd.Series(np.linspace(1000, 1050, len(idx)), index=idx)
    counts = pd.Series([150, 150, 150])
    assert mq._enough(counts).all()
    assert mq._beat_index_12m(prices, bench, idx[-1])[0] is not None
    monkeypatch.setattr(mq, "enough_stocks", lambda of, share: float("inf"))
    assert not mq._enough(counts).any()
    assert mq._beat_index_12m(prices, bench, idx[-1]) == (None, None)
