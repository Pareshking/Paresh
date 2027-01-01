"""S388: what a second count of the Indices page found (1 January 2027): a week by its date, a record since the market's top, who had fallen of those
that left, and lists drawn by chance often enough that another draw says the same."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.newlook.figures import indices

T = pd.Timestamp


def test_a_week_with_a_holiday_goes_back_to_the_same_weekday():
    """Christmas Day 2026: five rows back from Thursday the 31st is Wednesday the 23rd, a week back is Thursday the 24th."""
    days = pd.bdate_range("2026-12-01", "2026-12-31").drop(T("2026-12-25"))
    close = pd.DataFrame({k: np.where(days < T("2026-12-24"), 110.0, 100.0) for k in indices.SIX.values()}, index=days)
    close.loc[days[-1]] = 101.0
    rows, _ = indices.six_now(close, {1: None, 3: None, 12: days[0]}, days[-1])
    assert [r["d"][1] for r in rows.values()] == [1.0] * 6
