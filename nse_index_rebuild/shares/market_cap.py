"""Market cap on a day = that day's ACTUAL close x the shares in issue that day (S335).

    from market_cap import shares_on, market_caps

`closes` is a table of actual closes, one column per today's ticker (never the adjusted history: it
is divided by later splits, so shares x adjusted close would be wrong by each of them).

A count is given only when it is known. counts.csv says between which two days each change fell; where
that change is over `doubt` (a fifth) and not a dated split or bonus, the days in between are left
empty: the old count and the new one would give market caps a fifth or more apart. One case is known
all the same: a share that first trades inside that gap was issuing its shares to list, so the count
after it holds from its first trade. A share already trading in the table's first month was listed
before the table starts: its first price there is no listing, and its count waits for its own date.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

COUNTS = Path(__file__).resolve().parent / "counts.csv"


def shares_on(days: pd.DatetimeIndex, tickers: list[str], first_trade: dict[str, pd.Timestamp] | None = None,
              doubt: float = .2, counts: pd.DataFrame | None = None) -> pd.DataFrame:
    """Shares in issue, days x tickers; NaN where not known."""
    c = pd.read_csv(COUNTS, parse_dates=["from", "not_before"]) if counts is None else counts
    first, by, out = first_trade or {}, dict(tuple(c[c.ticker.isin(tickers)].groupby("ticker"))), {}
    d = days.values.astype("datetime64[ns]")
    for t in tickers:
        v = np.full(len(d), np.nan)
        if t in by:
            q = by[t].sort_values("from")
            start, seen, n = (q[k].values for k in ("from", "not_before", "shares"))
            start, seen = start.astype("datetime64[ns]"), seen.astype("datetime64[ns]")
            at = np.searchsorted(start, d, side="right") - 1
            v[at >= 0] = n[at[at >= 0]]
            listed = np.datetime64(first[t], "ns") if t in first else None
            for i in range(len(q)):
                gap = (d > seen[i]) & (d < start[i])
                if listed is not None and (i == 0 or seen[i] < listed) and listed <= start[i] and (i == 0 or abs(n[i] / n[i - 1] - 1) > doubt):
                    # the first count of a share that lists shortly before it (a year at most)
                    if i or start[i] - listed <= np.timedelta64(366, "D"):
                        v[(d >= listed) & (d < start[i])] = n[i]
                elif i and abs(n[i] / n[i - 1] - 1) > doubt:
                    v[gap] = np.nan
        out[t] = v
    return pd.DataFrame(out, index=days)


def market_caps(closes: pd.DataFrame, **kw) -> pd.DataFrame:
    """Rs crore, days x tickers."""
    start = closes.index[0] + pd.Timedelta(days=31)
    first = {t: d for t, s in closes.items() if (d := s.first_valid_index()) is not None and d > start}
    return closes * shares_on(closes.index, list(closes), first_trade=first, **kw) / 1e7
