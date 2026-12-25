"""The liquidity floor: a stock's 20-day average traded value, in ₹ crore.

Owner, 2026-09-27: an option in Configuration, off by default, set in ₹ Cr of
20-day average traded value, for every system. When on, the Portfolio book
and the Backtest pass over a stock whose average falls below it -- at each
rebalance, on the value known that day. The track record's pinned
configuration does not use it.

Traded value is close x volume, both from the ranking's own source, so a
price and its volume are never from two vendors. A stock with no volume
record for the window has no known liquidity and does not pass the floor.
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
