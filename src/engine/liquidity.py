"""The liquidity floor: a stock's 20-day average traded value, in ₹ crore.

Owner, 2026-09-27: an option in Configuration, off by default, set in ₹ Cr of
20-day average traded value, for every system. When on, the Portfolio book
and the Backtest pass over a stock whose average falls below it -- at each
rebalance, on the value known that day. The track record's pinned
configuration does not use it.

Traded value is close x volume, both from the ranking's own source, so a
price and its volume are never from two vendors. A stock with no volume
record for the window has no known liquidity and does not pass the floor.

The most traded part of the list (S329, `below_most_traded`): a second rule, off
in every live record. The practice book "Best mix" does not buy a stock in the
most traded fifth of that day's members, by the median of its daily traded value
over 60 sessions. The Screener's "Best mix" pill reads the same functions.
"""

from __future__ import annotations

import pandas as pd

from src.core.logger import logger


WINDOW = 20
MIN_SESSIONS = 15
DEFAULT_FLOOR_CR = 5
# A traded-value row more than this many calendar days before the signal is
# stale: the value file has stopped while prices went on (S264 C04-014).
STALE_DAYS = 7


def average_traded_value(value_cr: pd.DataFrame | None) -> pd.DataFrame | None:
    """Each stock's trailing WINDOW-session average of its daily traded value, already in ₹ crore.

    The one rolling average `passes` reads. The Backtest builds it from the long file's value column
    (`nse_long.average_value`); until 2 Dec 2026 the tests checked a second, test-only copy that took
    close x volume in rupees (S264 C04-013).
    """
    if value_cr is None or value_cr.empty:
        return None
    return value_cr.rolling(WINDOW, min_periods=MIN_SESSIONS).mean()


def passes(traded_value: pd.DataFrame | None, columns: pd.Index, on,
           floor_cr: float) -> pd.Series | None:
    """True for each column whose average on `on` is at least the floor.

    None when the floor is off or there is no traded-value record at all --
    the caller then applies no liquidity condition.

    A signal before the record starts has no known liquidity, so no stock
    passes (the rule above), and a row read from more than STALE_DAYS before
    the signal is an old average. Both are kept as they were and now said in
    the log, since either can empty or skew a book unseen (S264 C04-014).
    """
    if not floor_cr or floor_cr <= 0 or traded_value is None or traded_value.empty:
        return None
    day = pd.Timestamp(on)
    upto = traded_value.loc[:day]
    if upto.empty:
        logger.warning("Liquidity floor on %s: the traded-value record starts on %s, so no stock passes.",
                       f"{day:%d %b %Y}", f"{pd.Timestamp(traded_value.index[0]):%d %b %Y}")
        return pd.Series(False, index=columns)
    last = pd.Timestamp(upto.index[-1])
    if (day - last).days > STALE_DAYS:
        logger.warning("Liquidity floor on %s: the latest traded value is from %s.",
                       f"{day:%d %b %Y}", f"{last:%d %b %Y}")
    row = upto.iloc[-1].reindex(columns)
    return (row >= floor_cr).fillna(False)


# ── The most traded part of the list (S329) ──────────────────────────────────
#
# The rule as written down on 24 Dec 2026, before its first signal
# (docs/archive/S327_STRATEGIES_2026-12-24.md, section 10): "Not in the most traded
# 20% of the list: the median of NSE's daily traded value over 60 sessions (30 at
# least) is at or below the 80th percentile of the members." It binds buying only;
# a stock already held may become one of the most traded (backtester, with the
# holdings in hand).
TRADED_WINDOW = 60
TRADED_MIN_SESSIONS = 30
# Fewer members than this with a known median is a broken value file, not a list
# of new listings: every member had one at each month end from 2010 to 2026 (750
# of 751 on 30 Nov 2026).
TRADED_MIN_KNOWN = 0.95


class TradedValueMissing(ValueError):
    """The most-traded rule is on and the traded value it needs is not there. Raised, never skipped:
    a book struck without the rule would be another book under this one's name."""


def median_traded_value(value_cr: pd.DataFrame | None, on) -> pd.Series:
    """Each stock's median daily traded value (₹ crore) over the TRADED_WINDOW sessions to `on`, that day
    included; NaN with fewer than TRADED_MIN_SESSIONS values among them.

    `value_cr`: the RAW daily value, one row a session, not `average_traded_value`'s averages. Raises
    TradedValueMissing when there is none, or when `on` itself has no row: an older window is another
    day's reading."""
    day = pd.Timestamp(on).normalize()
    if value_cr is None or value_cr.empty:
        raise TradedValueMissing(f"no daily traded value for the signal of {day:%d %b %Y}")
    upto = value_cr.loc[:day]
    if upto.empty or pd.Timestamp(upto.index[-1]).normalize() != day:
        held = f"the file holds nothing before it (it starts {pd.Timestamp(value_cr.index[0]):%d %b %Y})" if upto.empty \
            else f"the last session on file before it is {pd.Timestamp(upto.index[-1]):%d %b %Y}"
        raise TradedValueMissing(f"no traded value on the signal day, {day:%d %b %Y}: {held}")
    window = upto.iloc[-TRADED_WINDOW:].astype("float64")
    return window.median().where(window.notna().sum() >= TRADED_MIN_SESSIONS)


def traded_place(median: pd.Series, members: pd.Series | None = None) -> pd.Series:
    """Each stock's place by traded value among `members`, as a share: 1.0 is the most traded, 0.5 the middle.
    NaN for a stock outside the list and for one whose traded value is not known; neither is counted."""
    known = median if members is None else median.where(members.reindex(median.index).fillna(False).astype(bool))
    return known.rank(pct=True)


def below_most_traded(value_cr: pd.DataFrame | None, columns: pd.Index, on, max_pct: float | None,
                      members: pd.Series | None = None) -> pd.Series | None:
    """True for each of `columns` that may be bought: its place by traded value among `members` on `on` is at or
    below `max_pct` (0.80: not in the most traded fifth). None when the rule is off (`max_pct` None).

    A stock whose traded value is not known (under TRADED_MIN_SESSIONS values) has no place, so it does not pass,
    as in the research the rule comes from (strategy_lab_runs: a NaN place is not <= 0.8). Raises TradedValueMissing
    as median_traded_value does, and when under TRADED_MIN_KNOWN of the members have a known value."""
    if max_pct is None:
        return None
    median = median_traded_value(value_cr, on).reindex(columns)
    place = traded_place(median, members)
    # With no dated list, the stocks that traded at all in the window stand for it, not every column ever held.
    on_list = (value_cr.loc[:pd.Timestamp(on)].iloc[-TRADED_WINDOW:].notna().any() if members is None else members)
    listed = int(on_list.reindex(columns).fillna(False).astype(bool).sum())
    known = int(place.notna().sum())
    if known < TRADED_MIN_KNOWN * listed or not known:
        raise TradedValueMissing(f"only {known} of the {listed} stocks on the list have a known traded value for the "
                                 f"signal of {pd.Timestamp(on):%d %b %Y}")
    return place <= float(max_pct)
