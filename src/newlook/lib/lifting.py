"""Which sectors moved the market since a quarter's end: points of the Nifty Total Market by sector (S389).

A company weighs as much as its part that the founders do not hold is worth, on the first day; its points are that weight times its change in price.
These are our own weights: the index also leaves out some shares others may not sell, and it changes its list in between. So the parts are shown with
their own sum beside the index's own change. Members are those of the first day.
"""
from __future__ import annotations

import pandas as pd

from src.newlook.lib.book_figures import number

LEAST = .05                 # an index counts no company with less than a twentieth of it outside the founders' hands; so do we not go below
APART = 28                  # days a quarter's end must lie back to say something
KNOWN = .97                 # part of the members that must have a price on both days and a value


def start(sessions: pd.DatetimeIndex, day: pd.Timestamp) -> pd.Timestamp | None:
    """The last session of the newest quarter that ended four weeks ago or earlier."""
    end = (day - pd.Timedelta(days=APART) + pd.offsets.Day(1)).to_period("Q").start_time
    before = sessions[sessions < end]
    return before[-1] if len(before) else None


def parts(members: set[str], sector: dict[str, str], then: pd.Series, now: pd.Series, worth: pd.Series, founders: pd.Series) -> pd.DataFrame | None:
    """symbol, sector, weight %, points, change %. `worth`: each company's value now."""
    who = sorted(members)
    t = pd.DataFrame({"sector": [sector.get(s) for s in who], "then": then.reindex(who).to_numpy(), "now": now.reindex(who).to_numpy(), "worth": worth.reindex(who).to_numpy(),
                      "outside": (1 - founders.reindex(who).fillna(0) / 100).clip(lower=LEAST).to_numpy()}, index=who).dropna()
    if founders.empty or not who or len(t) < KNOWN * len(who):
        return None
    ratio = t["now"] / t["then"]
    w = t["worth"] / ratio * t["outside"]
    t["weight"], t["change"] = w / w.sum() * 100, (ratio - 1) * 100
    t["points"] = t["weight"] * t["change"] / 100
    return t


def figures(t: pd.DataFrame | None, index: pd.Series, first: pd.Timestamp, day: pd.Timestamp) -> dict | None:
    """{"from", "sum": [our parts, the index's own change, None while its close of the day is missing], "sectors": {name: [weight, points, middle company's change, the two that gave most]}}"""
    level = index.dropna()[:day]
    if t is None or level[:first].empty or (day - level.index[-1]).days > 7:
        return None
    out = {}
    for g, q in t.groupby("sector"):
        if q["weight"].sum() >= .1:
            top = q.sort_values("points", ascending=False).head(2)
            out[g] = [number(q["weight"].sum(), 4), number(q["points"].sum(), 4), number(q["change"].median(), 4), [[s, number(p, 4)] for s, p in top["points"].items()]]
    return {"from": f"{first:%Y-%m-%d}", "sum": [number(t["points"].sum(), 4), number((level.iloc[-1] / level[:first].iloc[-1] - 1) * 100, 4) if level.index[-1] == day else None], "sectors": out}
