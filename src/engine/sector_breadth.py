"""
Sector leadership: did a sector beat the market over the last month, and do
most of its stocks agree? "The market" is the equal-weighted index of every
grouped stock (S147), not the Nifty 500.

Two readings per sector, a month apart:

- x: the sector's return over the period less the market's over the same
  closes. Both are daily-rebalanced equal-weighted indices (S147,
  src/engine/peer_index): the sector's of its own stocks, the market's of
  every grouped stock. An equal-weighted sector against the cap-weighted
  Nifty 500 read a large-company rally as every sector lagging.
- y: the share of its stocks above their N-day EMA, out of the stocks that have
  both a close and an EMA that day (a stock with no print is not "below").

A period is calendar months (1 or 3): the last session on or before the same
date that many months earlier.

Each sector also names its two "Leaders": the stocks with the largest returns
over the latest period. (The sector's own figure is a daily-rebalanced index,
so a stock's share of it is not exactly its return / N.)
"""

from __future__ import annotations

import pandas as pd

from src.engine import peer_index as pi
from src.engine.peer_index import on_or_before
from src.engine.breadth import ema_warmup

EMA_SPANS: tuple[int, ...] = (20, 50, 100, 200)
# A group of one is a stock, not a sector.
MIN_STOCKS = 2


def _ret(frame: pd.DataFrame | pd.Series, a: pd.Timestamp, b: pd.Timestamp):
    return frame.loc[b] / frame.loc[a] - 1


def leadership_dates(index: pd.DatetimeIndex, months: int = 1
                     ) -> tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp] | None:
    """(two periods back, one period back, today) as sessions in `index`."""
    if len(index) == 0:
        return None
    now = index[-1]
    then = on_or_before(index, now - pd.DateOffset(months=months))
    if then is None:
        return None
    before = on_or_before(index, then - pd.DateOffset(months=months))
    if before is None:
        return None
    return before, then, now


def sector_leadership(
    prices: pd.DataFrame,
    groups: pd.Series,
    bench: pd.Series,
    span: int = 200,
    min_stocks: int = MIN_STOCKS,
    months: int = 1,
    shared: dict | None = None,
) -> pd.DataFrame:
    """One row per sector: where it is today and where it was a month ago.

    shared: a dict the caller passes to every call over the same prices and groups (sectors_page.leadership_views'
    eight maps), so the industry levels and each span's EMA are built once, not per call (S304: ~3 s of a cold
    Sectors page). Leave it out for a single call.

    prices: adjusted closes, dates x symbols. groups: symbol -> sector.
    bench: Nifty 500 closes by date (read as of each session, so a benchmark a
    day ahead of the prices does not matter). It only gates; `market_now` is the
    equal-weighted market's return over the latest period.
    """
    cols = ["Sector", "Stocks", "Then", "Now", "x_then", "x_now", "y_then", "y_now",
            "above_then", "obs_then", "above_now", "obs_now", "ret_now", "market_now", "Months", "Leaders"]
    if prices is None or prices.empty or groups is None or groups.empty:
        return pd.DataFrame(columns=cols)
    groups = groups.dropna().astype(str).str.strip()
    groups = groups[(groups != "") & groups.index.isin(prices.columns)]
    prices = prices[groups.index].sort_index()
    dates = leadership_dates(prices.index, months)
    bench = pd.to_numeric(bench, errors="coerce").dropna().sort_index()
    if dates is None or bench.empty:
        return pd.DataFrame(columns=cols)
    before, then, now = dates
    # `bench` (the Nifty 500) only gates that there is a market to read; the
    # comparison is against the equal-weighted market of these stocks.
    memo = {} if shared is None else shared
    if ("levels", min_stocks) not in memo:
        levels, market, _ = pi.industry_levels(prices, groups, min_stocks=min_stocks)
        memo[("levels", min_stocks)] = ({k: pi.without_holes(v) for k, v in levels.items()}, pi.without_holes(market))
    levels, market = memo[("levels", min_stocks)]
    market_then = pi.window_return(market, before, then)
    market_now = pi.window_return(market, then, now)
    if market_then is None or market_now is None:
        return pd.DataFrame(columns=cols)

    if ("ema", span) not in memo:
        memo[("ema", span)] = prices.ewm(span=span, min_periods=ema_warmup(span)).mean()   # the one warm-up (S264 C07-021)
    ema = memo[("ema", span)]
    snap = {}
    for d in (then, now):
        p, e = prices.loc[d], ema.loc[d]
        observed = p.notna() & e.notna()
        snap[d] = ((p > e) & observed, observed)
    r_then = _ret(prices, before, then)
    r_now = _ret(prices, then, now)
    # Each group's counts, summed once per date over the columns in `groups`' order, not looked up by symbol for
    # every group (S304: ~1,000 lookups on the eight maps). The same integers.
    key = groups.to_numpy()
    count = {d: (snap[d][0].groupby(key).sum(), snap[d][1].groupby(key).sum()) for d in (then, now)}
    seen_then = r_then.notna().groupby(key).sum()

    rows = []
    for name, members in groups.groupby(groups).groups.items():
        members = list(members)
        if len(members) < min_stocks:
            continue
        a_t, o_t = count[then][0][name], count[then][1][name]
        a_n, o_n = count[now][0][name], count[now][1][name]
        rt_seen, rn = seen_then[name], r_now[members].dropna()
        lvl = levels.get(str(name))
        st_then = None if lvl is None else pi.window_return(lvl, before, then)
        st_now = None if lvl is None else pi.window_return(lvl, then, now)
        if not o_t or not o_n or not rt_seen or rn.empty or st_then is None or st_now is None:
            continue
        rows.append({
            "Sector": str(name), "Stocks": len(members), "Then": then, "Now": now,
            "x_then": float(st_then - market_then), "x_now": float(st_now - market_now),
            "y_then": float(a_t / o_t), "y_now": float(a_n / o_n),
            "above_then": int(a_t), "obs_then": int(o_t),
            "above_now": int(a_n), "obs_now": int(o_n),
            "ret_now": float(st_now), "market_now": float(market_now),
            "Months": int(months),
            # The two largest returns over the latest period.
            "Leaders": [(str(k), float(v)) for k, v in rn.sort_values(ascending=False).head(2).items()],
        })
    return pd.DataFrame(rows, columns=cols)
