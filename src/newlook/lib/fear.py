"""The fear index beside a usual day, and how often the Nifty 50 stayed within what it expected (S389).

What traders pay for insurance on the Nifty 50, as a yearly swing in %. A month's part of it is the year's over the root of twelve.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.newlook.lib import market_figures as mf
from src.newlook.lib.book_figures import number

MONTH = 21                  # trading days
LATE = 7                    # days the index may be behind the shares
NEAR = .1                   # "about this low": within a tenth of today's reading


def figures(vix: pd.Series, nifty50: pd.Series, day: pd.Timestamp) -> dict | None:
    """Today, the usual day and the range of eight days in ten since the index began; the move it expects within a month, and how often such a move
    held on past days with about the same reading. None when the index is not held up to the day."""
    v, c = vix.dropna()[:day], nifty50.dropna()[:day]
    if len(v) < 250 or day - v.index[-1] > pd.Timedelta(days=LATE):
        return None
    ahead = (c.shift(-MONTH) / c - 1).abs().dropna() * 100
    past = v.reindex(ahead.index).dropna()
    near = past[(past / v.iloc[-1] - 1).abs() <= NEAR]
    held = (ahead[near.index] <= near / np.sqrt(12)).mean() if len(near) >= 100 else None
    return {**mf.usual(v, 1), "to": v.index[-1].date().isoformat(), "range_pct": number(v.iloc[-1] / np.sqrt(12), 0), "held_of_10": None if held is None else int(round(held * 10)), "held_days": len(near)}
