"""Counts by group (a sector, an industry): how far its middle company is ahead of the middle one of all, how many stand above their average,
what one giant does to the whole, whether a lead lasted. The groups are the exchange's own list, by today's label.

A share's change between two days is share_past.moved everywhere (a company that left keeps its last price), so a sector's middle company here is
the one Market prints. Nothing here reads a file.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core import once
from src.engine.metrics import drawdown
from src.newlook.lib.book_figures import iso, number, to_show
from src.newlook.lib.index_counts import falls as falls_of
from src.newlook.lib.share_past import TEN

RANKED = 10             # a group of fewer companies is shown and not ranked: one of them moves the middle


class Moves:
    """share_past.moved for hundreds of pairs of days: the closes carried forward once, then two rows for each pair."""

    def __init__(self, prices: pd.DataFrame):
        self.days, self.cols = prices.index, prices.columns
        self.start = prices.ffill(limit=TEN - 1).to_numpy("float32")
        self.end = prices.ffill().to_numpy("float32")
        there = np.where(prices.notna().to_numpy(), np.arange(len(prices), dtype="int32")[:, None], -1)
        self.last = np.maximum.accumulate(there, axis=0).astype("int32")

    def __call__(self, who, a: pd.Timestamp, b: pd.Timestamp) -> pd.Series:
        i, j, at = self.days.get_loc(a), self.days.get_loc(b), self.cols.get_indexer(sorted(who))
        at = at[at >= 0]
        with np.errstate(invalid="ignore", divide="ignore"):
            r = (self.end[j, at] / self.start[i, at] - 1) * 100
        r[self.last[j, at] < i] = np.nan
        return pd.Series(r.astype(float), index=self.cols[at]).dropna()


def lead(change: pd.Series, group: dict[str, str]) -> dict[str, list]:
    """{group: [points its middle company is ahead of the middle one of all, the middle one's own change, companies]}"""
    once.step()
    of, middle = change.groupby(change.index.map(group)), change.median()
    return {g: [number(v.median() - middle, 4), number(v.median(), 4), len(v)] for g, v in of}


def week_by_week(moves: Moves, members, weeks: list[pd.Timestamp], group: dict[str, str], groups: list[str], enough: int = 5) -> dict[str, np.ndarray]:
    """The lead over the six months to each of `weeks`, each with the members of its own first day; no figure under `enough` companies."""
    out = {g: np.full(len(weeks), np.nan) for g in groups}
    for i, d in enumerate(weeks):
        a = moves.days[moves.days <= d - pd.DateOffset(months=6)]
        who = members(a[-1]) if len(a) else None
        if not who:
            continue
        for g, (points, _, n) in lead(moves(who, a[-1], d), group).items():
            if g in out and n >= enough:
                out[g][i] = points
    return out


def month_by_month(moves: Moves, members, ends: list[pd.Timestamp], group: dict[str, str]) -> dict[str, list]:
    """The lead in each month between two of `ends`, with the members of its first day."""
    out: dict[str, list] = {}
    for i, (a, b) in enumerate(zip(ends, ends[1:])):
        for g, (points, _, _) in lead(moves(members(a) or (), a, b), group).items():
            out.setdefault(g, [None] * (len(ends) - 1))[i] = to_show(points, 3)
    return out


def dealt_blind(change: pd.Series, sizes: list[int], leads: list[float], deals: int = 4000) -> dict | None:
    """The same companies dealt out by chance into groups of the same sizes: how far the best group then leads, and whether the first and the last
    place of the real groups reach further than all but one deal in twenty: `first` and `last` are [the real lead, the lead it was tested against]."""
    if len(change) < sum(sizes) or not sizes:
        return None
    rng, v, middle = np.random.default_rng(371), np.sort(change.to_numpy("float32")), change.median()      # sorted: the order of the shares is not the day's
    dealt = rng.permuted(np.tile(v, (deals, 1)), axis=1)
    cut = np.cumsum([0, *sorted(sizes)])
    z = np.stack([np.median(dealt[:, a:b], axis=1) - middle for a, b in zip(cut, cut[1:])], axis=1)
    best, last = z.max(axis=1), z.min(axis=1)
    first, end = [max(leads), float(np.quantile(best, .95))], [min(leads), float(np.quantile(last, .05))]
    return {"groups": len(sizes), "best": to_show(np.median(best)), "first": [to_show(v, 4) for v in first], "last": [to_show(v, 4) for v in end], "first_holds": bool(first[0] > first[1]),
            "last_holds": bool(end[0] < end[1])}


def with_and_without(value: pd.Series, change: pd.Series, largest: str) -> list:
    """[the group's change by value, the same without its largest company, its middle company, companies]"""
    ok = value.notna() & change.notna() & (value > 0)
    w, r = value[ok], change[ok]
    mean = lambda q: to_show(float(np.average(r[q], weights=w[q])), 3) if len(q) else None  # noqa: E731
    return [mean(r.index), mean(r.index.drop(largest, errors="ignore")), to_show(r.median(), 3) if len(r) else None, len(r)]


def lifted(value: pd.Series, change: pd.Series, top: int = 2) -> list | None:
    """[the group's change by value, [[share, its points, its own change] of the two that added most]]"""
    ok = value.notna() & change.notna() & (value > 0)
    if ok.sum() < 2:
        return None
    points = (value[ok] * change[ok] / value[ok].sum()).sort_values(ascending=False)
    return [to_show(points.sum(), 3), [[s, to_show(points[s]), to_show(change[s], 3)] for s in points.index[:top]]]


def explained(change: pd.Series, group: dict[str, str]) -> list:
    """[companies, of 100 parts of their differences how many the group explains], the part so many groups explain by luck taken out."""
    g = pd.Series(change.index.map(group), index=change.index)
    y = np.log(1 + change[g.notna()].clip(lower=-99) / 100)
    g = g[g.notna()]
    n, k = len(y), g.nunique()
    if n <= k + 1:
        return [n, None]
    part = 1 - ((y - y.groupby(g).transform("mean")) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return [n, number((1 - (1 - part) * (n - 1) / (n - k)) * 100)]


def explained_by_year(moves: Moves, members, group: dict[str, str], first: int = 2011) -> dict | None:
    """`explained` for each calendar year that is over, with the members of its first day: the lowest, the middle and the highest of the years."""
    from src.engine.rebalance_calendar import closes_month
    end, parts = moves.days[-1], {}
    for year in range(first, end.year + 1 if end.month == 12 and closes_month(end) else end.year):
        a, b = (moves.days[moves.days <= pd.Timestamp(y, 12, 31)] for y in (year - 1, year))
        if len(a) and (who := members(a[-1])) and (v := explained(moves(who, a[-1], b[-1]), group)[1]) is not None:
            parts[year] = v
    return {"first": min(parts), "last": max(parts), "low": to_show(min(parts.values()), 2), "middle": to_show(np.median(list(parts.values())), 2), "high": to_show(max(parts.values()), 2)} if len(parts) > 2 else None


# ── does a lead last ──────────────────────────────────────────────────────────

PARTS = (("2010 to mid-2015", "2010-01-01", "2015-06-30"), ("mid-2015 to 2020", "2015-07-01", "2020-12-31"), ("since 2021", "2021-01-01", "2100-01-01"))


def lead_lasts(moves: Moves, members, group: dict[str, str], enough: int = 8) -> dict[str, dict]:
    """At each month's end: the three leading groups of the last six months against the three weakest, over the six months that follow (the middle
    company of each group of `enough` or more). In separate half-years, and by every monthly start."""
    from src.engine.rebalance_calendar import closes_month
    days = pd.Series(moves.days, moves.days)
    ends = list(days.groupby([moves.days.year, moves.days.month]).max())
    if ends and not closes_month(moves.days[-1]):    # by NSE's calendar: March 2026 was over on the 30th, before a holiday
        ends = ends[:-1]
    rows = []
    for i, d in enumerate(ends):
        if i < 6 or i + 6 >= len(ends) or d < pd.Timestamp("2010-01-01") or not (who := members(d)):
            continue
        a, f = moves(who, ends[i - 6], d), moves(who, d, ends[i + 6])
        t = pd.DataFrame({"a": a, "f": f}).dropna()
        g = t.groupby(t.index.map(group)).agg(a=("a", "median"), f=("f", "median"), n=("a", "size"))
        g = g[g["n"] >= enough].sort_values("a")
        if len(g) >= 6:
            rows.append((d, g["f"].iloc[-3:].mean() - g["f"].iloc[:3].mean(), g["f"].iloc[-3:].mean() - t["f"].median()))
    r, out = pd.DataFrame(rows, columns=["d", "gap", "lead"]).set_index("d"), {}
    for name, a, b in PARTS:
        q = r[a:b]
        if len(q):
            half = q[q.index.month.isin([6, 12])]["gap"]
            out[name] = {"best_beat_worst": round((q["gap"] > 0).mean() * 100), "points": number(q["gap"].mean()), "top_beat_middle": round((q["lead"] > 0).mean() * 100), "starts": len(q),
                         "won": int((half > 0).sum()), "half_years": len(half)}
    return out


def ahead_again(close: pd.DataFrame, keys: list[str], market: str, last: int, first: int = 2013) -> dict | None:
    """Sector indices ahead of `market` in a calendar year: how often they were ahead again in the next. `last`: the last year counted."""
    level = close[[*keys, market]].ffill().groupby(close.index.year).last()
    r = (level / level.shift(1) - 1).loc[first:last]
    ahead = r[keys].sub(r[market], axis=0) > 0
    was, then = ahead.to_numpy()[:-1], ahead.to_numpy()[1:]
    return {"indices": len(keys), "first": first, "ahead": int(was.sum()), "again": int(then[was].sum())} if was.sum() else None


# ── falls ─────────────────────────────────────────────────────────────────────

INDICES = {"Media": "nifty_media", "State-owned banks": "nifty_psu_bank", "Medicines": "nifty_pharma", "Property": "nifty_realty", "IT": "nifty_it", "Metals": "nifty_metal",
           "Autos": "nifty_auto", "FMCG": "nifty_fmcg", "Banks": "nifty_bank", "Finance": "nifty_financial_services", "Energy": "nifty_energy", "Private banks": "nifty_private_bank",
           "Consumer durables": "nifty_consumer_durables", "Oil and gas": "nifty_oil_gas", "Healthcare": "nifty_healthcare_index", "Nifty 500": "nifty_500"}
HELD_UP = ("Medicines", "FMCG", "IT", "Property", "Finance", "Metals", "Autos", "State-owned banks")


def deepest(s: pd.Series) -> dict:
    """The deepest fall of an index, when it was made good, and the longest time it was without a new high."""
    s = s.dropna()
    under = drawdown(s)
    low = under.idxmin()
    high = s[:low].idxmax()
    back = s[low:][s[low:] >= s[high]]
    at = list(s[under == 0].index)
    wait = max((((b or s.index[-1]) - a), -i, a, b) for i, (a, b) in enumerate(zip(at, [*at[1:], None])))
    return {"start": iso(s.index[0]), "worst_fall": to_show(under.min() * 100, 1), "high": iso(high), "low": iso(low), "back": iso(back.index[0]) if len(back) else None,
            "longest_wait_months": to_show(wait[0].days / 30.4375, 1), "wait_from": iso(wait[2]), "wait_to": iso(wait[3]), "below_high_now": number(under.iloc[-1] * 100)}


def held_up(close: pd.DataFrame, market: str) -> dict:
    """Every fall of a tenth or more of `market` and every rise between two of them, with what each sector index did."""
    m = close[market].dropna()
    f = falls_of(m)
    names = [n for n in HELD_UP if INDICES[n] in close]

    def leg(a, b, first, second):
        moved = lambda s: to_show((s.get(b, np.nan) / s.get(a, np.nan) - 1) * 100, 1)  # noqa: E731
        return {first: iso(a), second: iso(b), "market": moved(m)} | {n: moved(close[INDICES[n]]) for n in names}
    return {"falls": [leg(a, b, "high", "low") for a, b in f], "rises": [leg(a[1], b[0], "low", "high") for a, b in zip(f, f[1:])]}


def forty_down(close: pd.DataFrame, market: str) -> tuple[list[dict], int]:
    """Each time a sector index stood 40% below its high: how much further it fell before a new one, and what it did in one and three years, beside
    `market`; and in how many separate bad spells (cases less than 200 days apart are one)."""
    out, m, end = [], close[market].dropna(), close.index[-1]
    for k in INDICES.values():
        if k == market or k not in close:
            continue
        s = close[k].dropna()
        high, armed = s.iloc[0], True
        for d, v in s.items():
            if v >= high:
                high, armed = v, True
            elif armed and v / high - 1 <= -.4:
                armed = False
                new = s[d:][s[d:] >= high]
                case = {"sector": k, "day": iso(d), "further": number((s[d:new.index[0] if len(new) else end].min() / v - 1) * 100, 4)}
                for y in (1, 3):
                    t = d + pd.DateOffset(years=y)
                    case[f"y{y}"] = number((s.asof(t) / v - 1) * 100, 4) if t <= end else None
                    case[f"m{y}"] = number((m.asof(t) / m.asof(d) - 1) * 100, 4) if t <= end else None
                out.append(case)
    days = sorted(pd.Timestamp(c["day"]) for c in out)
    return out, sum((b - a).days > 200 for a, b in zip(days, days[1:])) + bool(days)
