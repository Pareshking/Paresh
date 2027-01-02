"""What one run was worth beside today's rule and beside the index, and how sure that is (S434).

    one(line, index)                 a line by itself: its swings, its spans of 1, 3 and 5 years, its falls, its worst months, its years
    replays(a, b)                    two lines over the same months: in how many of 100 put-together pasts the first was ahead, and by how much
    beside(line, other)              the same whole, before 2010 and since, and in how many spans the first was ahead
    with_cash(line, part)            a line with so much of its money in cash on every day: the yardstick for a run that waited much

Every definition is the page's own (counts.facts, counts.Verdicts): the swings of months times the root of twelve, the Sharpe ratio with no interest taken off,
pieces of twelve months from anywhere, wrapped round. So today's rule has one figure here and on the page. Nothing is run or read here; a figure that cannot be had is
None. Which statistics were built, which were not, and whose they are: docs/archive/S434_OWN_TEST_STATISTICS.md.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.config import RISK_FREE_RATE
from src.engine.metrics import drawdown
from src.engine.owntest.counts import BEFORE, r1
from src.engine.owntest.results import a_year, calendar_years, day, monthly, pct

SPANS = (1, 3, 5)               # years
REPLAYS = 10_000
SEED = 1
PIECE = 12                      # months of one piece
LEAST = 60                      # with fewer months the pieces are the whole past over and over, and a replay says nothing
DEEPEST = 5                     # falls told one by one
FALL = 20.0                     # a fall that counts, % (the page's own line)


# ── a line by itself ──────────────────────────────────────────────────────────

def swings(m: pd.Series, x: pd.Series) -> dict:
    """The swing of a year %, the Sharpe and the Sortino ratio with no interest taken off, how far it moves with the index, and [the Sharpe
    ratio when the site's assumed interest is taken off, that interest % a year (config.RISK_FREE_RATE)]. From log returns a month."""
    r, ix = np.expm1(m.to_numpy()), np.expm1(x.to_numpy())
    swing, down = r.std(ddof=0) * 12 ** .5, np.sqrt((np.minimum(r, 0) ** 2).mean()) * 12 ** .5
    part = lambda a, b: pct(a / b) if b > 1e-12 else None
    return dict(swing=pct(100 * swing), sharpe=part(r.mean() * 12, swing), sortino=part(r.mean() * 12, down),
                beta=part(np.cov(r, ix)[0, 1], ix.var(ddof=1)) if len(r) > 1 else None, less=[part(r.mean() * 12 - RISK_FREE_RATE, swing), pct(100 * RISK_FREE_RATE, 2)])


def spans(m: pd.Series, *others: pd.Series) -> list[list]:
    """For 1, 3 and 5 years, over every start at a month's end: [years, starts, the middle, the worst, the best % a year, how many gained, how many were ahead of
    each of `others`]. A length the run does not reach is left out."""
    sums = lambda v: np.r_[0, np.cumsum(v.to_numpy())]
    own, rest, out = sums(m), [sums(v) for v in others], []
    for y in SPANS:
        k = 12 * y
        if len(m) < k:
            break
        over = lambda c, k=k: c[k:] - c[:-k]
        g = 100 * np.expm1(over(own) / y)
        out.append([y, len(g), pct(np.median(g)), pct(g.min()), pct(g.max()), int((g > 1e-9).sum()), *(int((over(own) > over(c) + 1e-12).sum()) for c in rest)])
    return out


def falls(line: pd.Series) -> list[list]:
    """Every fall by daily closes: [the day of the high, the lowest day, the day it was whole again or None, how deep %, days down, days back up], the deepest
    first. The days are those of the calendar; of a fall that is not over, `days back up` is None."""
    v, t, out, at, n = line.to_numpy(), line.index, [], 0, len(line)
    for i in range(1, n + 1):
        if i < n and v[i] < v[at]:
            continue
        if i - at > 1:
            low, back = at + int(np.argmin(v[at:i])), t[i] if i < n else None
            out.append([day(t[at]), day(t[low]), None if back is None else day(back), pct(100 * (v[low] / v[at] - 1)), (t[low] - t[at]).days,
                        None if back is None else (back - t[low]).days])
        at = i
    return sorted(out, key=lambda r: r[3])


def longest(f: list[list], end: str) -> list | None:
    """Of all falls the one that lasted longest, from the high to the day it was whole again, or to `end`: [the day of the high, the day it was whole or None, days]."""
    lasted = lambda r: (pd.Timestamp(r[2] or end) - pd.Timestamp(r[0])).days
    far = max(f, key=lasted, default=None)
    return far and [far[0], far[2], lasted(far)]


def below(line: pd.Series) -> dict:
    """Under its highest close so far: on how many of 100 days; and by the lowest close of each week, as the page counts it: in how many of 100 weeks by 20% or more, the
    middle and the average depth %."""
    d = 100 * drawdown(line)
    w = d.resample("W-FRI").min().dropna()
    return dict(days=pct(100 * float((d < -1e-9).mean())), deep=pct(100 * float((w.map(r1) <= -FALL).mean())), middle=pct(w.median()), average=pct(w.mean()))


def worst(m: pd.Series) -> dict:
    """The worst month, and the worst twelve months in a row: [the first month, the last one, %]."""
    i = int(np.argmin(m.to_numpy()))
    year = None
    if len(m) >= 12:
        s = m.rolling(12).sum()
        j = int(np.nanargmin(s.to_numpy()))
        year = [str(m.index[j - 11]), str(m.index[j]), pct(100 * np.expm1(s.iloc[j]))]
    return dict(month=[str(m.index[i]), pct(100 * np.expm1(m.iloc[i]))], year=year)


def one(line: pd.Series, index: pd.Series) -> dict:
    """All of it for a line of daily closes, the index on the same days beside it. `low`: how far under its high the lowest close of each month stood, one decimal, for
    the picture; `from`: the first month of it."""
    m, x = monthly(line), monthly(index)
    f, d = falls(line), 100 * drawdown(line)
    low = d.groupby(d.index.to_period("M")).min().reindex(m.index)
    return dict(**swings(m, x), spans=spans(m, x), falls=f[:DEEPEST], many=sum(r1(r[3]) <= -FALL for r in f), long=longest(f, day(line.index[-1])), below=below(line), worst=worst(m), low=[r1(v) for v in low],
                years=[[y, n, got] for y, n, got, _ in calendar_years(m, x)], **{"from": str(m.index[0])})


# ── two lines over the same months ────────────────────────────────────────────

def replays(a, b, many: int = REPLAYS, seed: int = SEED) -> dict | None:
    """The past cut into pieces of twelve months and put together again by chance, the same pieces for both (counts.pieces; the sums of every piece are made once,
    so ten thousand pasts take no time). a, b: log returns a month. Gives:
    ahead   in how many of 100 the first had grown more
    gap     by how many points a year it was ahead in the past as it was
    low, high   9 of 10 replays lie between these points a year
    sharpe  in how many of 100 its Sharpe ratio was the higher one
    luck    were the two truly equal, in how many of 100 a lead like this one or a larger one would come by chance
    None when the months are too few; {"same": True} when the two are one and the same."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = len(a)
    if n < LEAST:
        return None
    if np.abs(a - b).max() < 1e-9:
        return {"same": True}
    s = np.random.default_rng(seed).integers(0, n, (many, n // PIECE + 1))      # the draw of counts.pieces
    rest = n % PIECE

    def total(v: np.ndarray) -> np.ndarray:
        c = np.r_[0, np.cumsum(np.r_[v, v[:PIECE]])]
        whole, short = c[PIECE:n + PIECE] - c[:n], c[rest:n + rest] - c[:n]
        return whole[s[:, :-1]].sum(1) + short[s[:, -1]]

    ga, gb, ra, rb = total(a) / n, total(b) / n, np.expm1(a), np.expm1(b)
    ratio = lambda r: (lambda mean: mean / np.sqrt(np.maximum(total(r * r) / n - mean ** 2, 1e-18)))(total(r) / n)
    grown, real = lambda g: 100 * np.expm1(12 * g), float((a - b).mean())
    gap = grown(ga) - grown(gb)
    low, high = np.percentile(gap, (5, 95))
    return dict(ahead=round(100 * float((ga > gb).mean())), gap=pct(grown(a.mean()) - grown(b.mean())), low=pct(low), high=pct(high),
                sharpe=round(100 * float((ratio(ra) > ratio(rb)).mean())), luck=round(100 * float((ga - gb - real >= real).mean()), 2))


def together(a: pd.Series, b: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Two lines' months, those both have: a check on another day of the month can begin a month sooner."""
    both = a.index.intersection(b.index)
    return a[both], b[both]


def beside(line: pd.Series, other: pd.Series) -> dict:
    """One line against another: the replays of all months, of those before 2010 and of those since, and [years, in how many spans it was ahead, of how many]."""
    a, b = together(monthly(line), monthly(other))
    cut = pd.Period(BEFORE[1], "M")
    part = lambda who: (lambda d: d and {k: d[k] for k in ("same", "ahead", "gap") if k in d})(replays(a[who], b[who]))
    return dict(all=replays(a, b), before=part(a.index <= cut), since=part(a.index > cut), spans=[[r[0], r[6], r[1]] for r in spans(a, b)])


def with_cash(line: pd.Series, part: float) -> dict:
    """% a year and the deepest fall of `line` when `part` of its money (0 to 1) had lain in cash on every day, at no interest."""
    g = (1 + (1 - part) * line.pct_change().fillna(0.0)).cumprod()
    return dict(y=pct(a_year(g)), fall=pct(100 * float(drawdown(g).min())))
