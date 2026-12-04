"""Shared statistics of an equity curve.

Drawdown was written out six times -- the record's summary, the book risk
panel, the Portfolio page twice and three research scripts -- always as the
same expression, `curve / curve.cummax() - 1`. One helper, so a reader can see
that every "max drawdown" on the site is the same arithmetic.

`hit_rate` is the one share-of-periods-won (S264 C05-003): the record's and the backtest's "win" and
"beat" rates were four bases under two names (a count against a share; calendar months against fill
periods; the month in progress in or out). The arithmetic is here; the basis is the caller's, named
beside the figure.

What differs between those six is the CURVE, not the formula, and that stays
with the caller: the record's figure is struck on month-end values and
Portfolio's "Max drawdown, daily" on daily closes, which is why the same book
reads -9.9% in one place and -13.5% in the other (both correct; each names its
basis). Nothing here resamples, re-bases or windows a curve.

Every volatility on the site is the POPULATION standard deviation
(``std(ddof=0)``), sizing and reported alike (owner, 11 Nov 2026: "OK, match
everything"). What still differs between callers is the window and the return
basis -- 63 sessions of log returns for sizing, 126 daily simple returns for
the book's risk panel -- which is why the window stays with the caller. See
docs/TRACK_RECORD.md and docs/TODO.md S119.

The backtest's annual figures (S264 C05-004) are here too, moved unchanged from
backtester.py, which struck them for the book and, by the same formulas, for its
index: `calendar_years` and `cagr` (365.25-day years from the curve's base
point), and on daily simple returns `annual_volatility`, `sharpe` and
`sortino` (MAR-aligned at the risk-free rate, NaN below MIN_DOWNSIDE_OBS
sessions under it). The other pages' copies use other bases and stay theirs
(C05-005).

Where a reading sits in its own record is one rule (S264 C09-028, owner 4 Dec 2026: "One rule: strictly
higher"): `percentile` is the share of the record strictly below the reading and `share_above` the share
strictly above it. A day that ties with today counts for neither side, so "higher than on 62% of days" and
"lower than on 30% of days" can both be true of one reading. Market, Indices and the Dashboard call these;
until 4 Dec, Market's cards and its highs-and-lows line counted ties as lower and its breadth line, by
100 less that, counted them as higher.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import DAYS_PER_YEAR, RISK_FREE_RATE, SESSIONS_PER_YEAR

# A semideviation from five sessions below the risk-free rate is not a risk estimate: the
# Sortino is NaN below this many (backtester._calculate_backtest_metrics says why there is
# no fallback to total volatility).
MIN_DOWNSIDE_OBS = 6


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


def percentile(history: pd.Series, value: float) -> float:
    """The share of `history` strictly below `value`, in %: "higher than on this share of days". Ties count for
    neither side (see `share_above`). NaN for an empty record."""
    h = pd.to_numeric(pd.Series(history), errors="coerce").dropna()
    return float((h < value).mean() * 100) if len(h) else float("nan")


def share_above(history: pd.Series, value: float) -> float:
    """The share of `history` strictly above `value`, in %: "lower than on this share of days". With
    `percentile`, the two and the ties make 100."""
    h = pd.to_numeric(pd.Series(history), errors="coerce").dropna()
    return float((h > value).mean() * 100) if len(h) else float("nan")


def hit_rate(returns, against=None) -> float | None:
    """The share of periods with a return above zero or, given `against`, above it in the same period,
    as a fraction (0.6 is 60%). A period missing on either side is left out, not counted as a miss;
    None when no period is left. Which periods (calendar months or fill to fill, the month in progress
    or not) is the caller's to say."""
    r = pd.Series(returns, dtype=float)
    if against is None:
        r = r.dropna()
        return float((r > 0).mean()) if len(r) else None
    r, b = r.align(pd.Series(against, dtype=float), join="inner")
    ok = r.notna() & b.notna()
    return float((r[ok] > b[ok]).mean()) if ok.any() else None


def calendar_years(start, end) -> float:
    """Calendar time from `start` to `end` in 365.25-day years, never less than one day
    (owner, 21 Nov 2026, Backtest decision D: calendar time, not sessions / 252)."""
    return max((pd.Timestamp(end) - pd.Timestamp(start)).days, 1) / DAYS_PER_YEAR


def cagr(total_return: float, years: float) -> float:
    """A total return (0.25 is 25%) as a compound rate a year over `years`; -1.0 when
    nothing is left. Under a year it scales the part-year up: a figure the site shows
    goes through `a_year_rate`, which gives none."""
    return float((1 + total_return) ** (1.0 / years) - 1) if (1 + total_return) > 0 else -1.0


# GIPS: "Returns for periods of less than one year must not be annualized" (S264 C05-002, C04-023).
MIN_YEARS_TO_ANNUALISE = 1.0


def a_year_rate(total_return: float, years: float) -> float:
    """`cagr` for a figure the site shows: NaN under a year of calendar time, or when there
    is no return, so a part-year is never scaled up into a rate a year (S264 C04-023)."""
    if total_return is None or not np.isfinite(total_return) or years < MIN_YEARS_TO_ANNUALISE:
        return float("nan")
    return cagr(total_return, years)


def annual_volatility(daily: pd.Series) -> float:
    """Population SD (ddof=0) of daily simple returns, annualised by sqrt(SESSIONS_PER_YEAR)."""
    return float(daily.std(ddof=0) * np.sqrt(SESSIONS_PER_YEAR))


def annual_excess(daily: pd.Series) -> float:
    """The mean daily return a year (x SESSIONS_PER_YEAR) less RISK_FREE_RATE: the Sharpe's
    and the Sortino's numerator, an arithmetic mean, not the CAGR."""
    return float(daily.mean() * SESSIONS_PER_YEAR) - RISK_FREE_RATE


def sharpe(daily: pd.Series) -> float:
    """annual_excess / annual_volatility; NaN with no volatility."""
    vol = annual_volatility(daily)
    return float(annual_excess(daily) / vol) if vol > 0 else float("nan")


def sharpe_by_column(daily, rf: float = RISK_FREE_RATE) -> np.ndarray:
    """`sharpe` of each column of a sessions-by-series matrix of daily simple returns, at the rate `rf`
    (the research sweeps score a whole grid at once and take the rate from their own run, S264 C12-026);
    NaN for a column with no volatility."""
    r = np.asarray(daily, dtype=float)
    vol = r.std(axis=0, ddof=0) * np.sqrt(SESSIONS_PER_YEAR)
    excess = r.mean(axis=0) * SESSIONS_PER_YEAR - rf
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(vol > 0, excess / vol, np.nan)


def sortino(daily: pd.Series) -> float:
    """annual_excess over the target semideviation at the same rate,
    sqrt(mean(min(r - rf_daily, 0)^2)) over every session, annualised; NaN with fewer
    than MIN_DOWNSIDE_OBS sessions below rf_daily or no shortfall at all."""
    rf_daily = RISK_FREE_RATE / SESSIONS_PER_YEAR
    msd = float((np.minimum(daily - rf_daily, 0.0) ** 2).mean()) if len(daily) else 0.0
    if int((daily < rf_daily).sum()) >= MIN_DOWNSIDE_OBS and msd > 0.0:
        return float(annual_excess(daily) / float(np.sqrt(msd) * np.sqrt(SESSIONS_PER_YEAR)))
    return float("nan")
