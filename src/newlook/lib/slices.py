"""One company cut into more slices: Vodafone Idea since December 2018, for "It was ₹38 once. Can it go back?" (S389).

The price of that day as it was dealt: no split or free share since, but new shares sold and given for debts. The numbers of shares are
src/loaders/share_counts.py's.
"""
from __future__ import annotations

import pandas as pd

from src.loaders import share_counts
from src.newlook.lib.book_figures import number

COMPANY, THEN, PRICE_THEN = "IDEA", pd.Timestamp("2018-12-31"), 37.75


def figures(price_now: float | None, day: pd.Timestamp, held: list | None = None) -> dict | None:
    held = share_counts.by_company([COMPANY], day).get(COMPANY) if held is None else held
    then, now = share_counts.on(held, THEN), share_counts.on(held, day)
    if not then or not now or price_now is None or pd.isna(price_now) or now / then < 2:
        return None
    return {"price_then": PRICE_THEN, "price_now": number(price_now, 2), "shares_crore_then": number(then, 0), "shares_crore_now": number(now, 0),
            "value_times": number(price_now * now / (PRICE_THEN * then), 1)}
