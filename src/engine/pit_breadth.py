"""Breadth counted over the stocks in an index on each date (S150).

Counting today's members back in time leaves out the stocks that later left
the index, mostly the ones that fell: measured 20 Nov 2026 on the Nifty 500,
weekly since Jun 2016, today's members read on average 4.5 points more stocks
above their 200D EMA, 5.0 more ahead of the index over a year and a median
stock 4.9 points better than the members of the day did. Today's readings then
looked worse against their history than they were (the share ahead of the
index over a year: 29th percentile on today's members, 50th on the members of
the day).

`member_mask` turns a membership timeline (src/engine/membership.py) into a
sessions x symbols table of booleans that the breadth measures in
src/engine/market_questions.py accept as `members`.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.engine import membership
from src.engine.breadth import YEAR_WINDOW
from src.loaders.app_pack import resolve as _pack


def member_mask(history: dict[str, Any], index: pd.DatetimeIndex, columns) -> pd.DataFrame:
    """True where the stock was in the index on that session. Sessions before the
    timeline starts are all False: unknown is not today's list."""
    index = pd.DatetimeIndex(index)
    cols = list(columns)
    grid = np.zeros((len(index), len(cols)), dtype=bool)      # written here and made a table once: a write into the table for each change of a list took 0.3 s (S393)
    base = history.get("baseline") or {}
    if not base:
        return pd.DataFrame(grid, index=index, columns=cols)
    starts = [pd.Timestamp(base["date"])] + [pd.Timestamp(c["date"]) for c in history.get("changes") or []]
    starts = sorted(set(starts))
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else None
        rows = (index >= start) & ((index < end) if end is not None else True)
        if not rows.any():
            continue
        on = membership.members_on(history, start, canonical=True) or set()
        grid[np.ix_(rows, [c in on for c in cols])] = True
    return pd.DataFrame(grid, index=index, columns=cols)


FILE = __import__("pathlib").Path(__file__).resolve().parents[2] / "data" / "breadth_history.csv"


def load(universe: str, path=FILE) -> pd.DataFrame | None:
    """One universe's readings by date (scripts/build_breadth_history.py), or None."""
    try:
        f = pd.read_csv(_pack(path), parse_dates=["date"])
    except (OSError, ValueError) as exc:
        # A warning even when absent: without the file the past is read from today's members, the
        # bias this module exists to remove (S264 C05-030: it fell back without a word).
        logger.warning("%s not read (%s: %s); breadth uses today's members for the past.", path, type(exc).__name__, exc)
        return None
    f = f[f["universe"] == universe].drop(columns="universe").set_index("date").sort_index()
    return f if len(f) else None


def splice(live: pd.Series, history: pd.DataFrame | None, column: str) -> pd.Series:
    """The members-of-the-day reading up to its last date, the live one after.
    The live reading counts today's members, which is right for today and
    wrong for the past; the file is written weekly-to-daily, so the two meet
    within days of the present."""
    if history is None or column not in history:
        return live
    past = pd.to_numeric(history[column], errors="coerce").dropna()
    if past.empty:
        return live
    if live is None or live.empty or not isinstance(live.index, pd.DatetimeIndex):
        return past
    return pd.concat([past, live[live.index > past.index[-1]]]).sort_index()


def splice_highs_lows(live: pd.DataFrame, history: pd.DataFrame | None, window: int) -> pd.DataFrame:
    """The Market page's new highs and lows (src/engine/breadth.compute_hl_timeseries's columns) on the members of
    each day to the file's last date (`hl{window}_highs/_lows/_total`, S263 C-F6), today's members after it."""
    keys = {k: f"hl{window}_{k}" for k in ("highs", "lows", "total")}
    if history is None or live is None or live.empty or any(c not in history for c in keys.values()):
        return live
    past = history[list(keys.values())].apply(pd.to_numeric, errors="coerce").dropna()
    past = past[past.index >= live.index[0]]
    if window == YEAR_WINDOW:
        # The latest session is counted live, as the question above counts it: its members are today's, and a file
        # built before the rule of S351 row 23 holds that day's count the old way.
        past = past[past.index < live.index[-1]]
    if past.empty:
        return live
    hi, lo, n = past[keys["highs"]], past[keys["lows"]], past[keys["total"]]
    den = n.replace(0, np.nan)
    old = pd.DataFrame({"New Highs": hi, "New Lows": lo, "Total Stocks": n,
                        "% New Highs": (hi / den * 100).round(2),
                        "% New Lows": (lo / den * 100).round(2),
                        "Net New Highs": hi - lo})
    return pd.concat([old, live[live.index > old.index[-1]]]).sort_index()[list(live.columns)]
