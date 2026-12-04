"""S264 C04-018 (b): a holding that is not ranked frees its money in the plan, as it does in the record.

The finding read `plan_rebalance` as spending the money of a holding it leaves out of the plan (not ranked, so not
`known`), and proposed taking that weight out of the free cash. The record does the same as the plan: a name that
drops out of the ranking is not in `full_ranked`, so `_select_holdings` sells it, and `_fixed_buys` counts free cash
as 1 less the kept names, whatever `prev_holdings` holds. Taking the weight out would make the Kite basket buy less
than the record buys, so the plan is left as it is (by rule, owner to confirm, 4 Dec 2026). This pins the two equal.
"""
from __future__ import annotations

import pandas as pd
import pytest

from src.engine.actions import plan_rebalance
from src.engine.backtester import _fixed_buys, _select_holdings


def _ranking():
    # GONE is held but not in today's ranking (it left the list, or has no close).
    return pd.DataFrame({"Symbol": ["A", "B", "N1"], "Industry": ["X", "Y", "Z"], "Rank": [1, 2, 3],
                         "Above 50 EMA": [True, True, True], "Near 52W High": [True, True, True]})


def test_an_unranked_holdings_money_buys_what_the_record_buys():
    held = ["A", "B", "GONE"]
    standing = pd.Series({"A": 0.20, "B": 0.10, "GONE": 0.60})
    plan = plan_rebalance(_ranking(), held, top_n=3, buffer_n=6, stock_cap=1.0, sector_cap=1.0,
                          standing=standing, hold_cap=0.5, buy_weight=0.5)
    assert (plan.sells, plan.holds, plan.buys) == ([], ["A", "B"], ["N1"]), "GONE is listed apart, not judged"
    assert "GONE" not in plan.weights.index

    # The record's own step, with every prior holding passed in.
    full_ranked = pd.Series([3.0, 2.0, 1.0], index=["A", "B", "N1"])
    book = _select_holdings(full_ranked, held, 3, 6)
    assert book == ["A", "B", "N1"], "the record sells a name that is not ranked"
    target = pd.Series(1.0 / len(book), index=book)
    record = _fixed_buys(target, standing, held, 0.5, 0.5, {"A": "X", "B": "Y", "N1": "Z"}, 1.0)
    pd.testing.assert_series_equal(plan.weights.sort_index(), record.sort_index(), check_names=False)
    assert plan.weights["N1"] == pytest.approx(0.5), "GONE's 60% is free cash: the buy gets its full size"
    assert plan.weights.attrs["cash"] == pytest.approx(record.attrs["cash"])
