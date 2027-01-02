"""What the stock page says of past weeks and past prices: a share's place among those that pass, week by week; and what became of shares that had
doubled in a year, or stood far below their high. Counted with the members of each day, companies that left included.

Kept on the machine's disk: the weeks until the prices or the member lists change, the two studies until NSE's long file does (once a week).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.core import disk_memo
from src.engine.metrics import drawdown
from src.newlook.lib import past_prices, share_past, version

WEEKS = 54
# why a share had no place in a week, as the page says it
WHY = ("not in the index", "too few prices", "below its 50-day average", "over 20% under its high", "both conditions failed")
BOOKS = ("membership_history.json", "nanocap_membership.json")


def _stamps() -> tuple:
    return tuple(version.stamp(version.held(f)) for f in BOOKS)


def week_ends(days: pd.DatetimeIndex, since: pd.Period | None, n: int = WEEKS) -> list[pd.Timestamp]:
    """The last session of each of the last `n` weeks, the newest day last; none from before the member list begins."""
    ends = pd.Series(days, index=days).groupby(days.to_period("W-SUN")).last().tail(n)
    return [d for d in ends if since is None or d >= since.start_time]


def weekly(y: Any) -> dict:
    """{"days": [...], "of": [how many passed], "place": {code: [place among them, or -1 to -5 for one of WHY]}} of the list `y`
    (lib/systems.System), by today's rule."""
    from src.engine.index_universe import first_month
    from src.engine.rank_history import snapshots
    from src.engine.systems import membership_for
    last = y.prices.iloc[-1].dropna()
    key = disk_memo.digest("stock_weeks", y.system, str(y.as_of), len(last), float(last.sum()), version.long_file(), _stamps(), disk_memo.code_fingerprint())

    def made() -> dict:
        history = membership_for(y.system)
        if not history:                 # its place then is not told among the companies of today
            return {"days": [], "of": [], "place": {}}
        x = daily(y, y.as_of - pd.DateOffset(years=3))
        days = week_ends(x.index, first_month(history))
        r = snapshots(x, days, membership=history)
        r["why"] = np.select([~r["in_index"].astype(bool), r["score"].isna(), ~r["above_ema"].astype(bool) & (r["pct_of_high"] < .8), ~r["above_ema"].astype(bool)], [-1, -2, -5, -3], -4)
        r["v"] = r["rank"].where(r["rank"].notna(), r["why"]).astype(int)
        t = r.pivot(index="date", columns="symbol", values="v").reindex(days)
        t = t.loc[:, (t != -1).any()].fillna(-1).astype(int)
        return {"days": [str(d.date()) for d in days], "of": [int(n) for n in (t > 0).sum(axis=1)], "place": {s: t[s].tolist() for s in t.columns}}
    return disk_memo.get("newlook_stock_weeks", key, made, slot=y.system)


def since(w: dict, s: str, y: Any) -> list | None:
    """Since when the weeks of `weekly`'s table count this share, where it is later than the table's own first week: ["joined", the day it came onto the list], or
    ["young", the first week with enough prices]. None: as long as the list itself is held. The page said of every list that it was held only since then."""
    from src.engine.membership import members_on
    from src.engine.systems import membership_for
    row = w["place"].get(s) or []
    out = next((i for i, v in enumerate(row) if v != -1), 0)
    if out:
        history, day = membership_for(y.system), pd.Timestamp(w["days"][out - 1]) + pd.Timedelta(days=1)
        while day < pd.Timestamp(w["days"][out]) and s not in (members_on(history, day, canonical=True) or ()):
            day += pd.Timedelta(days=1)
        return ["joined", str(day.date())]
    young = next((i for i, v in enumerate(row) if v != -2), 0)
    return ["young", w["days"][young]] if young else None


def daily(y: Any, since: pd.Timestamp) -> pd.DataFrame:
    """The closes of every session since `since` of every company that was on the list `y`, those that left included: the site's own are daily for the last
    months only, NSE's long file has the days before."""
    from src.engine.index_universe import ever_members
    from src.engine.systems import membership_for
    from src.loaders import former_members
    history = membership_for(y.system)
    x = past_prices.daily(former_members.with_former_members(y.prices, history), ever_members(history), str(since.date()))[0]
    return past_prices.one_block(x[since:y.as_of].dropna(axis=1, how="all"))


def studies() -> dict:
    """{"twice": {"up": [of 100 shares that had doubled in a year so many stood higher a year later, of all shares], "fell": [so many once fell 30% from a
    later high, of all shares], "since"}, "back": [of 100 shares 20 to 30% below their high so many were back within a year, of all shares so many rose as
    much, back within three years]}: Nifty 500 members at the ends of quarters and months since 2010. {} without the long file."""
    key = disk_memo.digest("stock_studies", version.long_file(), _stamps()[0], disk_memo.code_fingerprint())

    def made() -> dict:
        from src.engine.index_universe import ever_members, index_history
        from src.engine.pit_breadth import member_mask
        from src.loaders import nse_long
        history = index_history("nifty_500")
        x = nse_long.load_columns(sorted(ever_members(history)), start=pd.Timestamp("2008-06-01"))
        if x is None or x.empty:
            return {}
        x = past_prices.one_block(x)
        m = member_mask(history, x["2010-01-01":].index, list(x.columns)).astype(bool)
        come = share_past.come_back(x, m)
        three = next((r[2] for r in come["rows"] if r[0].startswith("20 to")), None)
        return {"back": [come["back"], come["rose_as_much"], three], "twice": doubled(x, m), "since": 2010}
    return version.counted("newlook_stock_studies", key, made, slot="stock_studies")


def doubled(x: pd.DataFrame, members: pd.DataFrame) -> dict | None:
    """Members at each quarter's end whose close stood more than 100% over that of a year before, beside all members of the same days; each day counts as
    often as it has such shares."""
    ends = pd.Series(members.index, index=members.index).groupby(members.index.to_period("Q")).last()
    up, fell, all_up, all_fell, n = 0, 0, 0.0, 0.0, 0
    for d in ends:
        if d + pd.DateOffset(years=1) > x.index[-1]:
            continue
        who = [s for s in members.columns[members.loc[d]] if s in x.columns]
        now, was = x.loc[d, who], x[:d - pd.DateOffset(years=1)].tail(share_past.TEN).ffill().iloc[-1][who]
        ok = now.notna() & was.notna()
        w = x.loc[d:d + pd.DateOffset(years=1), ok.index[ok]].ffill()
        higher, deep = w.iloc[-1] > w.iloc[0], drawdown(w).min() <= -.3
        g = (now / was - 1)[ok] > 1
        k = int(g.sum())
        n, up, fell = n + k, up + int(higher[g].sum()), fell + int(deep[g].sum())
        all_up, all_fell = all_up + k * float(higher.mean()), all_fell + k * float(deep.mean())
    pct = lambda v: round(v / n * 100)  # noqa: E731
    return {"up": [pct(up), pct(all_up)], "fell": [pct(fell), pct(all_fell)], "cases": n} if n >= 100 else None
