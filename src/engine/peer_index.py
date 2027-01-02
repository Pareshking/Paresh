"""One construction for an industry and for the market it is compared with (S147).

An industry's strength is its equal-weighted index of member stocks; the
benchmark it is measured against is the same construction over every ranked
stock. Comparing an equal-weighted industry with the cap-weighted Nifty 500
mixes two questions: on 18 Nov 2026 a 12-week large-company rally put 17 of 20
industries behind the Nifty 500 and 4 behind the equal-weighted market. That
gap, the typical stock against the index, is size leadership, reported on its
own (`size_gap`).

The index is daily-rebalanced: each session's return is the mean of its
members' returns that session, so a stock with no print that day neither
counts nor reads as flat. Its move across the gap counts on its next print,
taken from its last print up to five sessions back, as the ranking's returns
take it (`calendar_momentum.gap_log_returns`, S264 C05-027); a longer gap
stays out on both sides. RRG has always built its industry series this way;
Sectors and the Dashboard's industry tables now read the same series, so the
pages cannot disagree about what an industry did.

Practice: an index and its benchmark are built alike (sector indices against
their parent index; equal-weight sectors against the equal-weight index, as
S&P DJI and FTSE Russell publish them). A median is a typical-stock statistic,
not an index series, and is not used here.
"""

from __future__ import annotations

import pandas as pd

from src.engine.calendar_momentum import ANCHOR_STALENESS_LIMIT


def equal_weight_level(prices: pd.DataFrame) -> pd.Series:
    """Level of a daily-rebalanced equal-weighted index of `prices`' columns.

    1.0 on the first session; NaN before any member has two prints. A session
    where no member printed carries the level forward. A member's return on a
    print after a gap of up to ANCHOR_STALENESS_LIMIT sessions is from its last
    print, so the move across the gap is counted once, on the day it is seen;
    it was left out until 11 Dec 2026 (S264 C05-027).
    """
    if prices is None or prices.empty:
        return pd.Series(dtype=float)
    px = prices.sort_index()
    filled = px.ffill(limit=ANCHOR_STALENESS_LIMIT)
    daily = filled.pct_change(fill_method=None).where(px.notna()).mean(axis=1, skipna=True)
    observed = daily.notna()
    if not observed.any():
        return pd.Series(index=px.index, dtype=float)
    level = (1 + daily.fillna(0)).cumprod()
    first = observed.idxmax()
    # The session before the first return is the base, 1.0.
    pos = px.index.get_loc(first)
    base = px.index[pos - 1] if pos > 0 else first
    level = level / level.loc[base]
    level[level.index < base] = float("nan")
    return level


def row_on_or_before(index: pd.Index, when: pd.Timestamp) -> int:
    """Where the last entry on or before `when` sits in a sorted index; -1 before its first date, or when the
    index cannot be compared with a date at all (a truncated benchmarks.csv gives a string index).

    "The last close on or before a day" as a row number: every place in the engine that needs one reads this (S259).
    calendar_momentum has it for a whole index at once (calendar_start_positions, year_window_starts), held to this
    one by tests/test_s259_one_rule.py; those give row 0, not -1, for a date before the prices, as their callers need."""
    try:
        return int(index.searchsorted(pd.Timestamp(when), side="right")) - 1
    except TypeError:
        return -1


def on_or_before(index: pd.Index, when: pd.Timestamp) -> pd.Timestamp | None:
    """The last date of a sorted index on or before `when`; None before its first date, never the first date in
    its place, and None for an index that is not dates.

    The one "on or before" rule (S264 C04-037): the Dashboard, Sectors, the market questions, the industry tables
    and sector breadth had a copy each, and Sectors' had read the first close for a date before the prices.
    indices_page.on_or_before takes a series with holes and keeps the same None rule."""
    pos = row_on_or_before(index, when)
    return index[pos] if pos >= 0 else None


def without_holes(close: pd.Series) -> pd.Series:
    """`close.dropna().sort_index()`, and `close` itself, not a copy, when it has no hole and is sorted.
    The same values in the same order either way: sort_index leaves an index already in order as it is."""
    s = close.dropna() if close.hasnans else close
    return s if s.index.is_monotonic_increasing else s.sort_index()


def window_returns(close: pd.Series | None, windows) -> list[float | None]:
    """window_return's fraction for each (start, end) in `windows`, the series cleaned once (S304, 12 Dec 2026).

    A clean copy per window cost a cold Sectors page about 3 s: its lead history reads some 150 weeks for each of
    20-odd groups. The rule is window_return's, which reads one window through this."""
    if close is None:
        return [None] * len(windows)
    s = without_holes(close)
    idx, vals = s.index, s.to_numpy()
    out: list[float | None] = []
    for start, end in windows:
        i, j = row_on_or_before(idx, start), row_on_or_before(idx, end)
        a = float(vals[i]) if i >= 0 else None
        b = float(vals[j]) if j >= 0 else None
        out.append(None if a is None or b is None or a == 0 else b / a - 1)
    return out


def window_return(close: pd.Series | None, start: pd.Timestamp, end: pd.Timestamp, *,
                  as_percent: bool = False) -> float | None:
    """Return of a close or level series from the last value on or before `start` to the last on or before `end`:
    a fraction, or with `as_percent` a percent. None without a value on or before either date, or from a zero.

    The one window return (S264 C02-004). The Dashboard and the ETF check read it as a percent, the industry
    tables as a fraction; each caller names its unit, so a fraction is never set beside a percent (PAGE_DESIGN
    "Units")."""
    r = window_returns(close, [(start, end)])[0]
    if r is None:
        return None
    return r * 100 if as_percent else r


def industry_levels(prices: pd.DataFrame, groups: pd.Series, min_stocks: int = 2
                    ) -> tuple[dict[str, pd.Series], pd.Series, dict[str, int]]:
    """Each industry's equal-weighted level, the market's (every grouped stock),
    and each industry's member count. `groups` maps symbol -> industry."""
    g = groups.dropna().astype(str).str.strip()
    g = g[(g != "") & (g.str.lower() != "nan") & g.index.isin(prices.columns)]
    levels, counts = {}, {}
    for name, members in g.groupby(g).groups.items():
        members = list(members)
        if len(members) < min_stocks:
            continue
        levels[str(name)] = equal_weight_level(prices[members])
        counts[str(name)] = len(members)
    market = equal_weight_level(prices[list(g.index)]) if len(g) else pd.Series(dtype=float)
    return levels, market, counts


def relative_points(level: pd.Series, market: pd.Series, start: pd.Timestamp,
                    end: pd.Timestamp) -> float | None:
    """The industry's return less the market's over the same sessions, in points."""
    return relative_points_many(level, market, [(start, end)])[0]


def relative_points_many(level: pd.Series, market: pd.Series, windows) -> list[float | None]:
    """relative_points for each (start, end) in `windows`, each series cleaned once (S304)."""
    return [None if r is None or m is None else (r - m) * 100
            for r, m in zip(window_returns(level, windows), window_returns(market, windows))]


# How far the market's session may sit before the index's at an end of the window (market_questions._rel).
SAME_DATES_DAYS = 4


def size_gap(market: pd.Series, index_close: pd.Series, start: pd.Timestamp,
             end: pd.Timestamp) -> float | None:
    """Size leadership: the equal-weighted market's return less a cap-weighted
    index's over the same window, in points. Below zero, large companies led.

    Both are read on the index's own sessions, its close on or before `start` and
    on or before `end`, the market on or before each within SAME_DATES_DAYS; None
    when it has no reading that close. Each read on or before the window's ends in
    its own series could end on different days (an index file a week behind the
    prices) and mix two windows, the 7 Nov fault `_rel` was fixed for (S264 C05-028)."""
    idx = pd.to_numeric(index_close, errors="coerce").dropna().sort_index()
    mkt = market.dropna().sort_index()
    t0, t1 = on_or_before(idx.index, start), on_or_before(idx.index, end)
    if t0 is None or t1 is None:
        return None
    m0, m1 = on_or_before(mkt.index, t0), on_or_before(mkt.index, t1)
    if m0 is None or m1 is None or (t0 - m0).days > SAME_DATES_DAYS or (t1 - m1).days > SAME_DATES_DAYS:
        return None
    a0, a1, b0, b1 = float(mkt.loc[m0]), float(mkt.loc[m1]), float(idx.loc[t0]), float(idx.loc[t1])
    if a0 == 0 or b0 == 0:
        return None
    return ((a1 / a0 - 1) - (b1 / b0 - 1)) * 100
