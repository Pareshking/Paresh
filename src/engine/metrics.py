"""Shared statistics of an equity curve.

Drawdown was written out six times -- the record's summary, the book risk
panel, the Portfolio page twice and three research scripts -- always as the
same expression, `curve / curve.cummax() - 1`. One helper, so a reader can see
that every "max drawdown" on the site is the same arithmetic.

What differs between those six is the CURVE, not the formula, and that stays
with the caller: the record's figure is struck on month-end values and
Portfolio's "Max drawdown, daily" on daily closes, which is why the same book
reads -9.9% in one place and -13.5% in the other (both correct; each names its
basis). Nothing here resamples, re-bases or windows a curve.

Volatility is not here either, but the two conventions it used to have are
gone: every volatility on the site is now the POPULATION standard deviation
(``std(ddof=0)``), sizing and reported alike (owner, 11 Nov 2026: "OK, match
everything"). What still differs between callers is the window and the return
basis -- 63 sessions of log returns for sizing, 126 daily simple returns for
the book's risk panel -- which is why it stays with the caller. See
docs/TRACK_RECORD.md and docs/TODO.md S119.

`ema` is the exponential moving average as the ranking takes it, on the session
calendar with a stock's missing sessions kept (S264 D2-003).
"""
from __future__ import annotations

import pandas as pd


def drawdown(curve: pd.Series) -> pd.Series:
    """Fall from the running peak, as a fraction (-0.12 is 12% below the peak).

    The peak is the highest value of this curve so far -- no window, no
    calendar -- so the first point is always 0 and the series is never
    positive. NaNs are kept where they are: a caller plotting the line needs it
    to stay the same length as the curve, and `.min()` ignores them anyway.
    """
    return curve / curve.cummax() - 1.0


def max_drawdown(curve: pd.Series) -> float:
    """The deepest point of `drawdown(curve)`; NaN for an empty curve."""
    return float(drawdown(curve).min())


def ema(close: pd.Series | pd.DataFrame, span: int, min_prints: int,
        sessions: pd.Index | None = None) -> pd.Series | pd.DataFrame:
    """The exponential moving average as the ranking takes it: `close.ewm(span, min_periods=min_prints)` on
    the session calendar, a session without a close kept as a NaN row (the ranking's 50D EMA,
    `momentum.py`, on the ranking frame).

    pandas' default (`ignore_na=False`) counts that row: the older closes' weights decay across it as
    they do across a session that traded. Dropping the holes first (`close.dropna().ewm(...)`, the
    stock chart's way until 4 Dec 2026) closes them up and weighs the older closes more, so the chart's
    line and the "% 50 EMA" beside it were two numbers (S264 D2-003). `min_prints` counts closes, not
    rows.

    `sessions` is the calendar, for a series that holds only the sessions it printed: the ranking
    frame's index. The result is then on `close`'s dates joined with it. None takes `close` as already
    on its calendar (a frame, or a frame's column with its NaNs).
    """
    if sessions is not None:
        close = close.reindex(pd.DatetimeIndex(close.index).union(pd.DatetimeIndex(sessions)))
    return close.ewm(span=span, min_periods=int(min_prints)).mean()
