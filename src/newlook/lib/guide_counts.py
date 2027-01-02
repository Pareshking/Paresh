"""What the Guide says of past prices, counted from NSE's long daily file: does a share near the top go on doing better, how far does a
place move in a week, how many shares passed both filters in the hard months. `ranked`: the site's own order of past days
(src/engine/rank_history.py: snapshots). Kept until the long file, the member lists or the code change (`asked`)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.core.logger import logger
from src.newlook.lib import past_prices, version

TOP = 20
FIRST = "2021-10"           # the month whose last close begins the count: the Nifty Total Market's first
SINCE = "2021-11"           # so the first month a share could do better in
HARD = ("2008-10", "2020-03")
BAD_MONTH = -.10            # "fell over 10%"


def days_of(sessions: pd.DatetimeIndex, first: str = FIRST) -> tuple[dict[int, list[pd.Timestamp]], list[pd.Timestamp]]:
    """({1: the last trading day of each finished month from `first` on, 2: the last but one, 3: the one before that}, the last trading
    day of each finished week). The month and the week of the last day count when a later one has begun."""
    s = pd.Series(sessions, index=sessions)
    month, week = s.index.to_period("M"), s.index.to_period("W-FRI")
    ends = {n: [g.iloc[-n] for p, g in s.groupby(month) if pd.Period(first, "M") <= p < month[-1]] for n in (1, 2, 3)}
    weeks = [g.iloc[-1] for p, g in s.groupby(week) if p.start_time > pd.Period(first, "M").end_time and p < week[-1]]
    return ends, weeks


def next_month(ranked: pd.DataFrame, closes: pd.DataFrame, days: list[pd.Timestamp], top: int = TOP) -> dict:
    """Of the `top` best by place at each of `days`: how many of 100 did better than the middle member by the next of those days, the
    mean of the months; in how many months fewer than half did; the mean by calendar year; and how many of 100 fell over 10%, beside
    all members. A share without a price keeps its last one."""
    kept = closes.ffill()
    better, fell, fell_all, year = [], [], [], {}
    of = {d: g for d, g in ranked[ranked["in_index"]].groupby("date")}
    for a, b in zip(days, days[1:]):
        g = of[a]
        r = (kept.loc[b] / kept.loc[a] - 1).reindex(g["symbol"]).dropna()
        best = [s for s in g.dropna(subset=["score"]).nlargest(top, "score")["symbol"] if s in r.index]
        better.append(float((r[best] > r.median()).mean()))
        fell.append(float((r[best] < BAD_MONTH).mean()))
        fell_all.append(float((r < BAD_MONTH).mean()))
        year.setdefault(b.year, []).append(better[-1])
    v = np.array(better) * 100
    return {"months": len(v), "of_100": float(v.mean()), "half": float(2 * v.std(ddof=0) / (len(v) - 1) ** .5), "under": int((v < 50).sum()),
            "years": {y: float(np.mean(x)) * 100 for y, x in sorted(year.items())}, "fell": float(np.mean(fell)) * 100, "fell_all": float(np.mean(fell_all)) * 100}


def place_moves(ranked: pd.DataFrame, weeks: list[pd.Timestamp], top: int = TOP) -> dict:
    """From one week's end to the next: how many of the `top` best are others, and how many places a share moves that stood among
    them or in the middle of the list (300th to 500th). The usual week: the middle of all of them."""
    r = ranked[ranked["in_index"] & ranked["date"].isin(weeks)].dropna(subset=["score"])
    place = r.assign(p=r.groupby("date")["score"].rank(ascending=False, method="first")).pivot(index="date", columns="symbol", values="p").sort_index()
    before, moved = place.shift().iloc[1:], place.diff().iloc[1:].abs()
    best = [set(row.index[row <= top]) for _, row in place.iterrows()]
    return {"others": float(np.median([len(b - a) for a, b in zip(best, best[1:])])), "top": float(np.nanmedian(moved.where(before <= top).to_numpy())),
            "mid": float(np.nanmedian(moved.where((before >= 300) & (before <= 500)).to_numpy())), "weeks": len(place) - 1}


def passed(ranked: pd.DataFrame, days: list[pd.Timestamp]) -> list[int]:
    """How many of the index's members passed both filters at each of `days`."""
    ok = ranked[ranked["in_index"] & ranked["qualifies"].astype(bool)].groupby("date").size()
    return [int(ok.get(d, 0)) for d in days]


def asked(own: pd.DataFrame, history: dict, h500: dict) -> dict:
    """{"next_month": [last evening, one earlier, two earlier], "moves", "hard": [[month, how many of the Nifty 500 passed]]}; {} without
    the long file or without the lists of members. `own`: the site's closes of the Nifty Total Market's companies, former ones included."""
    from src.engine.index_universe import ever_members
    from src.engine.rank_history import snapshots

    history, h500 = history or {}, h500 or {}
    if not history:
        logger.warning("New look: who was in the index is not known (membership_history.json); the Guide counts nothing of past months.")
        return {}
    key = disk_memo.digest("guide", version.long_file(), version.stamp(version.held("membership_history.json")), disk_memo.code_fingerprint())

    def count() -> dict:
        long, reach = past_prices.daily(own, ever_members(history) | ever_members(h500), "2007-01-01", filed=True)
        if reach is None:
            return {}
        long = long[:reach]
        x = past_prices.one_block(long.loc["2020-06-01":, [c for c in long.columns if c in ever_members(history)]])
        ends, weeks = days_of(x.index)
        ranked = snapshots(x, sorted({*weeks, *(d for v in ends.values() for d in v)}), membership=history)
        out = {"next_month": [next_month(ranked, x, ends[n]) for n in (1, 2, 3)], "moves": place_moves(ranked, weeks), "hard": []}
        for month in HARD if h500 else ():
            p = long.loc[:pd.Period(month, "M").end_time, [c for c in long.columns if c in ever_members(h500)]]
            if len(p) > 150 and p.index[-1].to_period("M") == pd.Period(month, "M"):
                p = past_prices.one_block(p.tail(600).dropna(axis=1, how="all"))
                out["hard"].append([month, passed(snapshots(p, [p.index[-1]], membership=h500), [p.index[-1]])[0]])
        return out
    return version.counted("newlook_guide", key, count, slot="guide")
