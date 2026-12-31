"""An index on its own, over many years: how long it waited for a record, how its great falls went on, what a year held, what a sum or a
monthly payment became. Closes only, without dividends; percent throughout. The pages ask it of the Nifty 500, whose closes the site has
since June 1999.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine.metrics import drawdown
from src.newlook.lib.book_figures import iso, number, to_show

MONTH = 30.44           # days
YEAR = 248              # trading days of a year, as the counts of these pages take them
QUARTER = 63
LONG = 365.25           # days from which a wait for a record is a long one


def months_between(a, b) -> float:
    return to_show((b - a).days / MONTH, 1)


def thinned(series: pd.Series, daily: int = 260) -> pd.Series:
    """Week ends, and every day of the last `daily`: what a picture of many years draws."""
    s = series.dropna()
    if len(s) <= daily:
        return s
    old = s.iloc[:-daily]
    return pd.concat([old.groupby(old.index.to_period("W-SUN")).tail(1), s.iloc[-daily:]])


def _records(s: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp | None]]:
    """Each record and the next one; the last record has none yet."""
    at = list(s.index[drawdown(s) == 0])
    return list(zip(at, [*at[1:], None]))


def below_record(close: pd.Series) -> list[list]:
    """[day, close, % below the record so far], thinned."""
    s = close.dropna()
    deep = drawdown(s) * 100
    return [[iso(d), number(s[d]), to_show(deep[d], 1) + 0.0] for d in thinned(s).index]


def waits(close: pd.Series, days: float = LONG) -> list[dict]:
    """Every wait of a year or more between two records: from, to (None while it runs), its length in months, the deepest fall in it."""
    s = close.dropna()
    deep, end = drawdown(s) * 100, s.index[-1]
    return [{"from": iso(a), "to": iso(b), "months": months_between(a, b or end), "deepest": to_show(deep[a:b].min(), 1), "on": iso(deep[a:b].idxmin())}
            for a, b in _records(s) if ((b or end) - a).days >= days]


def ten_falls(close: pd.Series, limit: float = 15) -> list[dict]:
    """Each time the index stood `limit` % below its record: how much further it fell from that day to the next record, where it was a year
    after the day, and how long the new record took."""
    s, out = close.dropna(), []
    deep, end = drawdown(s) * 100, s.index[-1]
    for a, b in _records(s):
        low = deep[a:b]
        hit = low.index[low <= -limit]
        if not len(hit):
            continue
        day = hit[0]
        rest = s[day:b]
        year = day + pd.DateOffset(years=1)
        out.append({"record": iso(a), "day": iso(day), "further": number((rest.min() / s[day] - 1) * 100) + 0.0, "lowest": iso(rest.idxmin()),
                    "year_later": number((s[:year].iloc[-1] / s[day] - 1) * 100) if year <= end else None, "back": iso(b),
                    "months": None if b is None else months_between(a, b)})
    return out


def by_year(close: pd.Series, first: int = 2000, limit: float = 10) -> dict:
    """rows: [year, deepest fall from a high of the same year or its opening level, the year's change] since `first`, the running year to its last close; the
    usual deepest fall; how many whole years held a fall of `limit` or more, and how many of them still ended higher."""
    s = close.dropna()
    before = s[:f"{first - 1}-12-31"]
    if before.empty:
        return {"rows": []}
    from src.engine.rebalance_calendar import closes_month
    last, seen = float(before.iloc[-1]), []
    for y, g in s[f"{first}":].groupby(s[f"{first}":].index.year):
        low = drawdown(pd.concat([s[:g.index[0]].iloc[-2:-1], g])).iloc[1:] * 100      # a year that falls from its first day falls from the last close before it
        seen.append((int(y), float(low.min()), (float(g.iloc[-1]) / last - 1) * 100, low.idxmin()))
        last = float(g.iloc[-1])
    over = s.index[-1].month == 12 and closes_month(s.index[-1])
    deep = [r for r in (seen if over else seen[:-1]) if r[1] <= -limit]
    return {"rows": [[y, to_show(a, 1), to_show(b, 1)] for y, a, b, _ in seen], "usual": to_show(np.median([r[1] for r in (seen if over or len(seen) < 2 else seen[:-1])]), 1), "deepest_on": iso(seen[-1][3]),
            "running": not over, "with_a_fall": len(deep), "higher": sum(r[2] > 0 for r in deep)}


def quick_falls(close: pd.Series, pct: float = 3, sessions: int = 4) -> dict:
    """What followed a fall of `pct` or more in `sessions` trading days, falls at least 63 trading days apart: another 5% down within the
    next 63, and higher a year later; the same after any day."""
    s = close.dropna()
    v, hits, last = s.to_numpy(), [], -10 ** 6
    for i in np.flatnonzero((s / s.shift(sessions) - 1).to_numpy() <= -pct / 100):
        if i - last >= QUARTER:
            hits.append(int(i))
            last = i
    ahead = s[::-1].rolling(QUARTER, min_periods=QUARTER).min()[::-1].shift(-1).to_numpy() / v - 1 <= -.05
    known = np.arange(len(v)) + QUARTER < len(v)
    year = (s.shift(-YEAR) / s - 1).to_numpy()
    more, higher = [bool(ahead[i]) for i in hits if known[i]], [year[i] > 0 for i in hits if np.isfinite(year[i])]
    every = year[np.isfinite(year)]
    pct_of = lambda x: number(np.mean(x) * 100, 0) if len(x) else None  # noqa: E731
    return {"falls": len(hits), "more": [sum(more), len(more)], "more_pct": pct_of(more), "any_more_pct": pct_of(ahead[4:][known[4:]]),
            "higher": [int(sum(higher)), len(higher)], "higher_pct": pct_of(higher), "any_higher_pct": pct_of(every > 0),
            "now_pct": number((v[-1] / v[-1 - sessions] - 1) * 100) if len(v) > sessions else None}


def _month_ends(s: pd.Series, whole: bool = False) -> pd.Series:
    """The last close of each month; `whole`: without a month that is still running."""
    m = s.groupby(s.index.to_period("M")).last()
    from src.engine.rebalance_calendar import closes_month
    return m.iloc[:-1] if whole and len(m) and not closes_month(s.index[-1]) else m


def years_kept(close: pd.Series, years: int = 10) -> list[list]:
    """[years, of 100 month-end starts how many ended in a loss, the usual change, the worst, how many starts]."""
    m, out = _month_ends(close.dropna()), []
    for k in range(1, years + 1):
        r = ((m.shift(-12 * k) / m - 1) * 100).dropna()
        if len(r):
            out.append([k, to_show((r < 0).mean() * 100, 1), to_show(r.median(), 1), to_show(r.min(), 1), len(r)])
    return out


def by_start(close: pd.Series) -> dict:
    """One sum put in at each month's end: how far under cost it once was, how many months until it was last under cost, its change to now,
    1 while it still is. `usual`: over the starts at least five years old."""
    s = close.dropna()
    v, at = s.to_numpy(), pd.Series(np.arange(len(s)), index=s.index).groupby(s.index.to_period("M")).last()
    rows = []
    for i in at:
        under = np.flatnonzero(v[i:] < v[i])
        months = months_between(s.index[i], s.index[i + under[-1]]) if len(under) else 0.0
        rows.append([iso(s.index[i]), to_show(min(0, (v[i:].min() / v[i] - 1) * 100), 1) + 0.0, months, to_show((v[-1] / v[i] - 1) * 100, 1), int(v[-1] < v[i])])
    old = [r for r in rows if pd.Timestamp(r[0]) <= pd.Timestamp(s.index[-1].year - 5, 12, 31)]
    return {"rows": rows[:-1], "usual": None if len(old) < 60 else {
        "worst": number(np.median([r[1] for r in old]), 0), "under_20_pct": number(np.mean([r[1] <= -20 for r in old]) * 100, 0),
        "months": number(np.median([r[2] for r in old]), 0), "starts": len(old), "to": old[-1][0]}}


def saving(close: pd.Series, years=(1, 3, 5, 10)) -> dict:
    """The same sum at the last close of each month, for so many years, worth at the last close of the month after: the gain over the
    money paid in, by the month it ended. The last one ends at the last close held."""
    s = close.dropna()
    m, out = _month_ends(s), {}
    for y in years:
        k = 12 * y
        # `k` payments at month ends, worth at the end of the next month
        gain = pd.Series({p: (float((m.iloc[i] / m.iloc[i - k:i]).mean()) - 1) * 100 for i, p in enumerate(m.index) if i >= k})
        if len(gain) < 24:
            continue
        now = float(gain.iloc[-1])
        out[str(y)] = {"now": number(now), "usual": to_show(gain.median(), 1), "worst": number(gain.min()), "loss_pct": number((gain < 0).mean() * 100, 0),
                       "less_pct": number((gain < now).mean() * 100, 0), "rows": [[str(p), number(v)] for p, v in gain.items()] if y == 3 else None}
    if "3" in out:
        ends = pd.Series(s.index, index=s.index).groupby(s.index.to_period("M")).last().iloc[-37:-1]
        out["3"]["a_year"] = number(_rate(s, ends), 0)
    return out


def _rate(s: pd.Series, ends: pd.Series) -> float:
    """The yearly rate at which equal payments on `ends` became what they are worth at the last close."""
    from src.newlook.lib.market_figures import _yearly_rate
    worth = float((s.iloc[-1] / s[ends.to_numpy()]).sum())
    return _yearly_rate([((s.index[-1] - d).days / 365.25, 1.0) for d in ends], worth)


def seen_a_loss(close: pd.Series) -> dict:
    """Of 100 looks at the index, how many show a loss against the day before, a year before, five years before."""
    s = close.dropna()
    return {k: number(((s / s.shift(n) - 1).dropna() < 0).mean() * 100, 0) for k, n in (("day", 1), ("year", YEAR), ("five", 5 * YEAR))}


def profits_in_waits(close: pd.Series, profit: pd.Series, since: str = "2012-01-01") -> dict:
    """In the waits of over a year that began after the index's profit is known and are over: in how many the profit behind it grew."""
    p = profit.dropna()
    seen = []
    for w in waits(close):
        if w["to"] and pd.Timestamp(w["from"]) >= max(pd.Timestamp(since), p.index[0] if len(p) else pd.Timestamp(since)):
            a, b = p[:w["from"]], p[:w["to"]]
            if len(a) and len(b):
                seen.append(float(b.iloc[-1]) > float(a.iloc[-1]))
    return {"waits": len(seen), "grew": int(sum(seen)), "fell": len(seen) - int(sum(seen))}
