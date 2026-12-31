"""
Market Breadth analytics: Moving Average Breadth and 52W High/Low Time Series.
"""

from __future__ import annotations

from typing import Any
from collections.abc import Sequence

import numpy as np
import pandas as pd
import streamlit as st

YEAR_WINDOW = 252   # the picker's "52W" choice: read as the last 365 days, rolling, not 252 rows


def ma_warmup(period: int) -> int:
    """Sessions a stock needs before its moving average counts: four fifths of the period, at least 5 (S259).
    The one warm-up for every page's "% above" reading, EMA and SMA alike."""
    return max(int(period * 0.8), 5)


def ema_warmup(span: int) -> int:
    """Prints a stock needs before its EMA counts. The ranking's 50D EMA asks `EMA_MIN_PRINTS` (30; owner, 10 Nov
    2026), and so does every page that counts a stock above its 50D EMA, so the Screener's "above the 50D EMA" and
    the share Market and Sectors count are one test (S264 C05-017: the pages asked 40). Any other span asks
    `ma_warmup`'s four fifths (S259)."""
    from src.engine.backtester import EMA_MIN_PRINTS
    from src.engine.track_record import TRACK_RECORD_CONFIG

    return int(EMA_MIN_PRINTS) if span == int(TRACK_RECORD_CONFIG["ema_period"]) else ma_warmup(span)


def extremes_warmup(window: int) -> int:
    """Closes a stock needs inside the window before a new high or low counts. The 52-week window asks
    `HIGH_52W_MIN_OBSERVATIONS` (126), the number the Screener and the backtester ask for the same high (owner
    reaffirmed 13 Oct 2026; 4 Dec 2026, C05-017: "the pages take the ranking's settings"); it asked 151, three
    fifths of 252, until 11 Dec 2026 (S264 C04-028). Any other window asks three fifths of it, at least 20.
    The one rule for the three high/low readings below."""
    from src.core.config import HIGH_52W_MIN_OBSERVATIONS

    if window == YEAR_WINDOW:
        return int(HIGH_52W_MIN_OBSERVATIONS)
    return max(int(window * 0.6), 20)


def _rolling_extremes(prices: pd.DataFrame, window: int, min_p: int, tail: int | None = None
                      ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(high, low) over each session's window. The 52-week window is the last 365 days, rolling (never a
    calendar or financial year), from the last session on or before the date a year back (owner, 24 Nov
    2026: "Use calendar date everywhere"; 4 Dec 2026: "52 week high is rolling week never a calendar or
    financial year"); any
    other window is that many sessions. Only the last `tail` rows are filled for the 365-day window (the
    tables read no more), the rest are NaN."""
    if window != YEAR_WINDOW:
        return (prices.rolling(window, min_periods=min_p).max(),
                prices.rolling(window, min_periods=min_p).min())
    from src.engine.calendar_momentum import rolling_year
    r = rolling_year(prices.astype("float64"), min_p)
    hi, lo = r.max(), r.min()
    if tail is not None and tail < len(prices):
        hi.iloc[: len(prices) - tail] = np.nan
        lo.iloc[: len(prices) - tail] = np.nan
    return hi, lo



# Suffix marking the companion count column for a breadth series.
OBSERVED_SUFFIX: str = "__observed"


@st.cache_data(show_spinner=False, ttl=3600)
def compute_ma_breadth(
    prices_hash: str,
    _prices: pd.DataFrame,
    sel_mas: Sequence[str],
    lookback: int = 126,
    ma_type: str = "SMA",
    _members: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Computes the % of stocks above specified moving averages over time. `_members` (sessions x symbols, bool)
    counts a stock only on the days it was in the index; its average still reads its whole history (S263 C-F6).
    The caller folds the mask into `prices_hash`. An average it does not know is an error, not 50 days."""
    if _prices is None or _prices.empty:
        return pd.DataFrame()
    members = None if _members is None else _members.reindex_like(_prices).fillna(False).astype(bool)

    ma_periods = {"10D": 10, "20D": 20, "50D": 50, "100D": 100, "200D": 200}
    unknown = [label for label in sel_mas if label not in ma_periods]
    if unknown:
        raise ValueError(f"Unknown moving average {', '.join(map(str, unknown))}; known: {', '.join(ma_periods)}")
    results: dict[str, pd.Series] = {}

    for label in sel_mas:
        period = ma_periods[label]
        mp = ema_warmup(period) if ma_type == "EMA" else ma_warmup(period)
        if ma_type == "EMA":
            ma = _prices.ewm(span=period, min_periods=mp).mean()
        else:
            ma = _prices.rolling(period, min_periods=mp).mean()

        # A stock that did not print is not a stock below its moving average.
        # `_prices > ma` is False wherever either side is NaN, and mean(axis=1)
        # then divided by the FULL column count -- so every missing print was
        # counted as a failure. Yahoo (the source until 2 Oct 2026) holed a
        # median of 33 symbols per session in this universe and 135 on
        # 2026-07-21, so the reading was biased
        # down by roughly 4% on an ordinary day and 18% on a bad one, on a
        # number read as a market-regime signal.
        #
        # Mask the unobserved cells to NaN; mean(axis=1) skips them, which
        # divides by the stocks that actually have both a price and an MA.
        observed = _prices.notna() & ma.notna()
        if members is not None:
            observed &= members
        above = (_prices > ma).where(observed).astype(float)
        results[label] = above.iloc[-lookback:].mean(axis=1) * 100
        # The DENOMINATOR, published alongside the percentage. Changing the
        # engine to divide by the observed stocks silently invalidated its only
        # caller, which still multiplied the ratio by the full column count and
        # printed a stock count that was wrong on 113 of 252 sessions (max 83
        # stocks out). A ratio without its denominator is not enough to render.
        results[f"{label}{OBSERVED_SUFFIX}"] = observed.iloc[-lookback:].sum(axis=1)

    return pd.DataFrame(results)


@st.cache_data(show_spinner=False, ttl=3600)
def compute_hl_timeseries(
    prices_hash: str,
    _prices: pd.DataFrame,
    window: int = YEAR_WINDOW,
    lookback: int = 126,
    _members: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    Computes daily new highs and new lows time series over rolling window. `_members` as in compute_ma_breadth.
    """
    if _prices is None or _prices.empty:
        return pd.DataFrame()

    if window == YEAR_WINDOW:
        # One count for the year on the whole page: the question's (S351 row 23: 21 highs and 107 lows stood under
        # 20 and 103, this one counting shares listed less than a year).
        from src.engine.market_questions import _hl_flags
        is_high, is_low, can = _hl_flags(_prices, _members)
    else:
        min_p = extremes_warmup(window)
        high_w, low_w = _rolling_extremes(_prices, window, min_p, tail=lookback)
        tol = _prices * 0.001
        is_high = (_prices >= high_w - tol)
        is_low = (_prices <= low_w + tol)
        can = _prices.notna() & high_w.notna() & low_w.notna()
        if _members is not None:
            members = _members.reindex_like(_prices).fillna(False).astype(bool)
            is_high, is_low, can = is_high & members, is_low & members, can & members
    is_high, is_low = is_high.astype(float), is_low.astype(float)

    # The denominator is the stocks that COULD register a high or low today:
    # a price and enough history for the rolling window. Counting every stock
    # with a price divided by names that cannot yet have a 52-week high, which
    # biased both percentages down -- the same error compute_ma_breadth fixed.
    n_stocks = can.sum(axis=1)
    daily_highs = is_high.sum(axis=1)
    daily_lows = is_low.sum(axis=1)

    df = pd.DataFrame(
        {
            "New Highs": daily_highs,
            "New Lows": daily_lows,
            "Total Stocks": n_stocks,
            # No stock able to register (a session with no prices) is no reading, not 0% (S264 C04-029).
            "% New Highs": (daily_highs / n_stocks.replace(0, np.nan) * 100).round(2),
            "% New Lows": (daily_lows / n_stocks.replace(0, np.nan) * 100).round(2),
            "Net New Highs": daily_highs - daily_lows,
        }
    )
    return df.iloc[-lookback:]


def _three_month_rows(index: pd.Index, end: pd.Timestamp) -> int:
    """Rows new_extreme_counts reads: the sessions in the three months to `end`, plus one."""
    return int((index > end - pd.DateOffset(months=3)).sum()) + 1


def new_extreme_counts(
    prices_df: pd.DataFrame, window: int = YEAR_WINDOW, as_of: pd.Timestamp | None = None,
    _extremes: tuple[pd.DataFrame, pd.DataFrame] | None = None,
) -> dict[str, pd.DataFrame]:
    """How many sessions each stock printed a new 52-week high, or low, in the last
    calendar month and the last three.

    Same test as the events table (a close at or within 0.1% of the rolling
    extreme, today included), counted per session: a stock that makes new highs
    on 15 Aug and 19 Aug scores 2 for August. Repeated highs are strength.

    Returns {"high": df, "low": df}, each indexed by symbol with columns "1M" and "3M".
    `_extremes` is (high, low) already computed over at least the last three
    months (get_recent_hl_events passes its own, so the year is not walked twice).
    """
    empty = pd.DataFrame(columns=["1M", "3M"], dtype=float)
    if prices_df is None or prices_df.empty:
        return {"high": empty, "low": empty.copy()}
    tol = prices_df * 0.001
    end = pd.Timestamp(as_of if as_of is not None else prices_df.index[-1])
    if _extremes is None:
        _extremes = _rolling_extremes(prices_df, window, extremes_warmup(window),
                                      tail=_three_month_rows(prices_df.index, end))
    high_w, low_w = _extremes
    is_high = prices_df >= high_w - tol
    is_low = prices_df <= low_w + tol
    out = {}
    for name, flags in (("high", is_high), ("low", is_low)):
        cols = {}
        for label, months in (("1M", 1), ("3M", 3)):
            since = end - pd.DateOffset(months=months)
            cols[label] = flags.loc[(flags.index > since) & (flags.index <= end)].sum()
        out[name] = pd.DataFrame(cols).astype(int)
    return out


def get_recent_hl_events(
    prices_df: pd.DataFrame,
    rank_df: pd.DataFrame,
    window: int = YEAR_WINDOW,
    lookback: int = 20,
) -> pd.DataFrame:
    """Finds exact stocks hitting new highs or new lows with dates, CMP, and industry."""
    if prices_df is None or prices_df.empty:
        return pd.DataFrame()

    min_p = extremes_warmup(window)
    tail = max(lookback, _three_month_rows(prices_df.index, pd.Timestamp(prices_df.index[-1])))
    high_w, low_w = _rolling_extremes(prices_df, window, min_p, tail=tail)

    tol = prices_df * 0.001
    is_high = prices_df >= high_w - tol
    is_low = prices_df <= low_w + tol

    if window == YEAR_WINDOW:   # the same shares as the counts above the list (S351 row 23)
        from src.engine.market_questions import _hl_flags
        can = _hl_flags(prices_df)[2]
        is_high, is_low = is_high & can, is_low & can

    sub_high = is_high.iloc[-lookback:]
    sub_low = is_low.iloc[-lookback:]

    ind_map = (
        rank_df.set_index("Symbol")["Industry"].to_dict()
        if "Industry" in rank_df.columns
        else {}
    )
    ret_map = (
        rank_df.set_index("Symbol")["3M Return"].to_dict()
        if "3M Return" in rank_df.columns
        else {}
    )
    rk_map = (
        rank_df.set_index("Symbol")["Rank"].to_dict()
        if "Rank" in rank_df.columns
        else {}
    )

    counts = new_extreme_counts(prices_df, window, _extremes=(high_w, low_w))
    # The window the reader picked, not always 52 weeks.
    span = "52W" if window == YEAR_WINDOW else f"{window}D"
    records: list[dict[str, Any]] = []
    for dt in reversed(sub_high.index):
        # No leading zero, as every other date on the site reads (design
        # audit, 8 Nov 2026: this table alone said "06 Nov 2026").
        _d = pd.to_datetime(dt)
        dt_str = f"{_d.day} {_d:%b %Y}"
        # Highs
        h_series = sub_high.loc[dt]
        for sym in h_series[h_series].index:
            cmp_val = (
                float(prices_df.loc[dt, sym]) if sym in prices_df.columns else np.nan
            )
            records.append(
                {
                    "Date": dt_str,
                    "Event": f"New {span} high",
                    "Symbol": sym,
                    "Industry": ind_map.get(sym, "–"),
                    "CMP": cmp_val,
                    "3M Return": ret_map.get(sym, np.nan),
                    "Rank": rk_map.get(sym, np.nan),
                    "Count 1M": int(counts["high"].at[sym, "1M"]) if sym in counts["high"].index else 0,
                    "Count 3M": int(counts["high"].at[sym, "3M"]) if sym in counts["high"].index else 0,
                }
            )
        # Lows
        l_series = sub_low.loc[dt]
        for sym in l_series[l_series].index:
            cmp_val = (
                float(prices_df.loc[dt, sym]) if sym in prices_df.columns else np.nan
            )
            records.append(
                {
                    "Date": dt_str,
                    "Event": f"New {span} low",
                    "Symbol": sym,
                    "Industry": ind_map.get(sym, "–"),
                    "CMP": cmp_val,
                    "3M Return": ret_map.get(sym, np.nan),
                    "Rank": rk_map.get(sym, np.nan),
                    "Count 1M": int(counts["low"].at[sym, "1M"]) if sym in counts["low"].index else 0,
                    "Count 3M": int(counts["low"].at[sym, "3M"]) if sym in counts["low"].index else 0,
                }
            )

    return pd.DataFrame(records)
