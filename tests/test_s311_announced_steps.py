"""S311: a 1:2 or 1:3 bonus is flagged when NSE announced it (recorded in S310 as found, not fixed).

The 35% threshold rests on NSE's price bands; a 1:2 bonus is -33.3% and a 1:3 bonus -25%, so such a step stayed in the
ranking's prices until Screener restated. A step NSE's announced action explains is now flagged from 15%.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import corporate_actions as ca

DAYS = pd.bdate_range("2026-12-14", periods=8)
EX = DAYS[5]


def _acts(factor: float, kind="bonus", symbol="ABC", ex=EX) -> pd.DataFrame:
    return pd.DataFrame([{"symbol": symbol, "series": "EQ", "kind": kind, "ex_date": ex, "purpose": "Bonus",
                          "price_factor": factor}])


def _prices(step: float, symbol="ABC") -> pd.DataFrame:
    return pd.DataFrame({symbol: [100.0] * 5 + [100.0 * step] * 3, "FLAT": 50.0}, index=DAYS)


@pytest.mark.parametrize("factor, own", [(2 / 3, 1.0), (0.75, 1.0), (0.75, 1.07), (2 / 3, 1.12), (0.8, 1.0)])
def test_a_small_bonus_nse_announced_is_flagged_and_neutralised(factor, own):
    prices = _prices(factor * own)
    assert ca.detect(prices).empty                                        # NSE's list aside, an ordinary day
    row = ca.detect(prices, actions=_acts(factor)).iloc[0]
    assert (row["Symbol"], row["Date"], row["Kind"]) == ("ABC", EX, "split/bonus")
    assert np.isclose(row["Ratio"], factor) and np.isclose(row["Observed Ratio"], factor * own)
    out, applied = ca.adjust_prices(prices, [{"date": f"{EX:%Y-%m-%d}", "symbol": "ABC", "ratio": row["Ratio"],
                                              "kind": row["Kind"]}])
    assert len(applied) == 1 and np.isclose(out["ABC"].iloc[5] / out["ABC"].iloc[4], own)   # the day's own move stays
    # Once Screener restates, the step is gone and the logged event is not applied again.
    restated = _prices(own)
    assert ca.detect(restated, actions=_acts(factor)).empty
    assert ca.adjust_prices(restated, [{"date": f"{EX:%Y-%m-%d}", "symbol": "ABC", "ratio": factor}])[1] == []


def test_unannounced_steps_keep_the_35_per_cent_threshold():
    assert ca.IMPLAUSIBLE_MOVE == 0.35
    fall = _prices(0.75)
    assert ca.detect(fall, actions=_acts(0.75, symbol="FLAT")).empty       # another stock's action
    assert ca.detect(fall, actions=_acts(0.75, ex=DAYS[2])).empty          # another day's
    assert ca.detect(fall, actions=_acts(0.75, kind="demerger")).empty     # terms do not give its factor
    assert ca.detect(_prices(0.80), actions=_acts(0.5)).empty              # nearer no move than the action
    assert ca.detect(_prices(0.60)).iloc[0]["Kind"] == "unclassified"      # past 35%: flagged, as before


def test_a_small_announced_step_across_a_hole_is_flagged_too():
    prices = _prices(0.75)
    prices.loc[DAYS[4], "ABC"] = np.nan                                    # no print on the session before the ex-date
    assert ca.detect(prices).empty
    row = ca.detect(prices, actions=_acts(0.75)).iloc[0]
    assert row["Kind"] == "split/bonus" and np.isclose(row["Ratio"], 0.75) and row["Last Print"] == DAYS[3]
