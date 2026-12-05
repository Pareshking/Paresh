"""A trade measured over the month but not over 3 months is counted and named (S264 C05-045, round 30).

Round 9 named a trade whose month was over but could not be measured. One whose price ran past its
21 sessions and stopped before its 63 was in the month's figures and fell out of the 3-month ones
without a word; it is now counted in `unmeasured_3m` and named on Actions under the figures over 3 months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine.swap_evidence import MONTH, QUARTER, SwapEvidence, evidence


def _frames():
    days = pd.bdate_range("2026-01-01", periods=90)
    market = pd.Series(np.linspace(100, 110, len(days)), index=days)
    rising = np.linspace(100, 130, len(days))
    prices = pd.DataFrame({"A": rising, "B": rising, "C": rising, "S": rising}, index=days)
    prices.loc[days[40]:, "B"] = np.nan       # B: past its month, short of its 3 months
    prices.loc[days[10]:, "C"] = np.nan       # C: short of its month too
    return days, market, prices


def test_a_trade_short_of_its_3_months_is_counted_once():
    days, market, prices = _frames()
    ev = evidence([("A", days[0]), ("B", days[0]), ("C", days[0])], [("S", days[0])], prices, market)
    assert ev.buys == 2 and ev.unmeasured == ("C",)
    assert ev.unmeasured_3m == ("B",)          # C is named once, by the month
    assert ev.buy_3m is not None               # A alone over 3 months


def test_a_trade_still_inside_its_3_months_is_waiting_not_unmeasured():
    days, market, prices = _frames()
    late = days[-QUARTER + 5]                  # 21 sessions have passed, 63 have not
    assert len(days) - days.get_loc(late) > MONTH
    ev = evidence([("A", days[0]), ("B", late)], [("S", days[0])], prices.assign(B=prices["A"]), market)
    assert ev.unmeasured == () and ev.unmeasured_3m == ()


def test_actions_names_it_under_the_3_month_figures():
    from src.ui.views import actions_page as ap
    first, last = pd.Timestamp("2026-01-30"), pd.Timestamp("2026-10-30")
    ev = SwapEvidence(4, 3, 1.0, -0.5, 2.0, 0.4, 0, first, last, unpriced=("A",), unmeasured=("B",),
                      unmeasured_3m=("C", "D"))
    said = ap.swaps_sentences(ev)
    at = said.index("Over 3 months: +2.0 against +0.4 points.")
    assert said[at + 1] == "C, D could not be measured over the 3 months after the trade and are left out of the figures over 3 months."
    assert said[-2:] == ["A has no price here and is left out.",
                         "B could not be measured over the month after the trade and is left out."]
    one = ap.swaps_sentences(SwapEvidence(4, 3, 1.0, -0.5, 2.0, 0.4, 0, first, last, unmeasured_3m=("C",)))
    assert "C could not be measured over the 3 months after the trade and is left out of the figures over 3 months." in one
    # No 3-month figures on the page, no sentence about them.
    assert not any("over 3 months" in t for t in ap.swaps_sentences(
        SwapEvidence(4, 3, 1.0, -0.5, None, None, 0, first, last, unmeasured_3m=("C",))))
