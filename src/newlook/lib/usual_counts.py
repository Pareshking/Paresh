"""What is usual on the Total Market list, counted at the end of every month since October 2021 with the members of that day: how long a place
lasts, how far it moves, how many shares pass the filters or make a new high. So a number of today can be held against an ordinary one.

The order of a past day is the site's own (src/engine/rank_history.snapshots). Kept until NSE's long file, the member lists or the code change.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.newlook.lib import guide_counts, past_prices, shares, version

BANDS = ((1, 20), (21, 50), (51, 100), (101, 300), (301, 500), (501, 750))
AFTER = (1, 3, 6, 12)           # months after which the strongest hundred are looked at again
TENTHS = (10, 50, 90)


def _spread(v) -> list[int]:
    """[the middle, the tenth and the ninetieth of a hundred]."""
    low, mid, high = np.percentile(list(v), TENTHS)
    return [round(float(mid)), round(float(low)), round(float(high))]


def count(x: pd.DataFrame, history: dict) -> dict:
    """`x`: the closes of every company that was a member, former ones included, to the last day of the long file."""
    from src.engine.rank_history import snapshots
    ends, weeks = guide_counts.days_of(x.index)
    base, checks, at = ends[1], ends[2], {d: i for i, d in enumerate(x.index)}
    later = [x.index[at[d] + 1] for d in base if at[d] + 1 < len(x.index)]
    r = snapshots(x, sorted({*base, *checks, *later, *weeks}), membership=history)
    r = r[r["in_index"]].dropna(subset=["score"])
    place = r.assign(p=r.groupby("date")["score"].rank(ascending=False, method="first")).pivot(index="date", columns="symbol", values="p")
    good = r[r["qualifies"].astype(bool)].groupby("date")["symbol"].agg(set)
    row, at_day = place.to_numpy(), {d: i for i, d in enumerate(place.index)}
    best = lru_cache(maxsize=None)(lambda d, n: set(place.columns[row[at_day[d]] <= n]))
    closes = x.ffill()

    out: dict = {"months": len(base) - 1, "from": str((base[0] + pd.Timedelta(days=5)).date())[:7], "to": str(base[-1].date())[:7]}
    up, all_, ahead = [], [], []
    for a, b in zip(base, base[1:]):
        g = (closes.loc[b] / closes.loc[a] - 1)[list(place.columns[place.loc[a].notna()])].dropna()
        top = g[[s for s in best(a, 100) if s in g.index]]
        up.append(float((top > 0).mean() * 100))
        all_.append(float((g > 0).mean() * 100))
        ahead.append(float(top.mean() - g.mean()))
    out["rose"] = [round(float(np.mean(up))), round(float(np.mean(all_)))]
    out["single"] = [round(min(up)), round(max(up)), *_spread(up)[1:]]
    out["better"] = int(sum(v > 0 for v in ahead))
    out["still"] = [round(float(np.mean([len(best(a, 100) & best(b, 100)) for a, b in zip(base, base[m:])]))) for m in AFTER]
    out["fresh50"] = _spread([len(best(b, 50) - best(a, 50)) for a, b in zip(base, base[1:])])
    out["month"] = round(float(np.median([len(best(b, 20) - best(a, 20)) for a, b in zip(base, base[1:])])))
    out["week"] = round(guide_counts.place_moves(r, weeks)["others"])           # every week, as the Guide says it: of the five sessions after a month's end alone it was six, not five
    spans = []                          # [the places at the first days of each pair, how far each share moved to the second]
    for pairs in (zip(base, later), zip(weeks, weeks[1:]), zip(base, base[1:])):
        a, b = (row[[at_day[d] for d in days]] for days in zip(*pairs))
        spans.append((a, np.abs(b - a)))
    out["moves"] = [[f"{low}-{high}", *(round(float(np.median(moved[(a >= low) & (a <= high) & ~np.isnan(moved)]))) for a, moved in spans)] for low, high in BANDS]
    out["passes"] = _spread([len(good.get(d, ())) for d in checks])
    out["place100"] = out["still"][0]
    out["rulepass"] = round(float(np.mean([len(good[a] & good.get(b, set())) / len(good[a]) * 100 for a, b in zip(base, base[1:]) if len(good.get(a, ()))])))
    out["high10"] = _near_high(r, base)
    out["highs"], out["lows"] = _new_ones(x, weeks, history)
    return out


def _near_high(r: pd.DataFrame, base: list[pd.Timestamp]) -> int:
    """Of a hundred shares within 10% of their high, how many were so a month later."""
    near = r[r["pct_of_high"] >= .9].groupby("date")["symbol"].agg(set)
    here = r.groupby("date")["symbol"].agg(set)
    return round(float(np.mean([len(near[a] & near[b]) / len(near[a] & here[b]) * 100 for a, b in zip(base, base[1:]) if a in near.index and b in near.index])))


def _new_ones(x: pd.DataFrame, weeks: list[pd.Timestamp], history: dict) -> tuple[list[int], list[int]]:
    """How many of the members had made a new one-year high, and a new low, in the last twenty sessions: at the end of every week."""
    from src.engine.pit_breadth import member_mask
    flags = [f.rolling(shares.LATELY, min_periods=1).max().loc[weeks].astype(bool) for f in shares.new_ones(x, len(x))]
    members = member_mask(history, x.index, list(x.columns)).loc[weeks].reindex(columns=x.columns, fill_value=False).astype(bool)
    high, low = (_spread((f & members).sum(axis=1)) for f in flags)
    return high, low


def asked(tm) -> dict | None:
    """The counts for the list `tm` (lib/systems.System); None without the long file."""
    from src.engine.index_universe import ever_members
    from src.engine.systems import membership_for
    from src.loaders import former_members

    key = disk_memo.digest("usual", version.long_file(), version.stamp(version.held("membership_history.json")), disk_memo.code_fingerprint())

    def made() -> dict:
        history = membership_for(tm.system)
        if not history:                 # of no past month is it known who was in the index
            return {}
        long, reach = past_prices.daily(former_members.with_former_members(tm.deep, history), ever_members(history), "2020-06-01", filed=True)
        if reach is None:
            return {}
        long = long[:reach]
        return count(past_prices.one_block(long[[c for c in long.columns if c in ever_members(history)]]), history)
    return version.counted("newlook_usual", key, made, slot="usual") or None
