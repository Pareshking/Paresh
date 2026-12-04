"""S264 C05-014: one rank per stock, a tie ordered by symbol, in the Screener and the rank history alike.

The Screener gave two equal scores one shared rank (method="min") and the rank history two ranks in whatever order
its sort left them, so the same tie could read 7 and 7 on one page and 7 and 8 in another, in either order. The owner
approved the rule on 4 Dec 2026 for after the freeze; no ranking held a tie on 4 Dec in any system.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine.calendar_momentum import rank_by_score


def test_highest_first_and_a_tie_ordered_by_symbol():
    s = pd.Series({"ZED": 1.0, "ABC": 2.0, "MID": 1.0, "NOS": np.nan, "TOP": 3.0})
    r = rank_by_score(s)
    assert r["TOP"] == 1 and r["ABC"] == 2 and r["MID"] == 3 and r["ZED"] == 4 and np.isnan(r["NOS"])
    assert list(r.index) == list(s.index), "the caller's order is kept"


def test_the_same_tie_ranks_the_same_way_whatever_the_input_order():
    a = pd.Series({"BBB": 1.0, "AAA": 1.0, "CCC": 0.5})
    b = a[["CCC", "AAA", "BBB"]]
    assert rank_by_score(a).to_dict() == rank_by_score(b).to_dict() == {"AAA": 1.0, "BBB": 2.0, "CCC": 3.0}


def test_a_repeated_symbol_does_not_break_it():
    s = pd.Series([1.0, 2.0, 1.0], index=["AAA", "BBB", "AAA"])
    assert rank_by_score(s).tolist() == [2.0, 1.0, 3.0]


def test_the_screener_and_the_rank_history_use_it():
    import inspect

    from src.engine import momentum, rank_history

    assert 'method="min"' not in inspect.getsource(momentum.MomentumEngine)
    assert "rank_by_score(" in inspect.getsource(momentum.MomentumEngine)
    assert "rank_by_score(" in inspect.getsource(rank_history)
