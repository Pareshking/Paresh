"""The trades of a list since its record began, on a day its share closed at a price limit against us: bought at the highest price allowed that day, sold at the lowest
(S389). There nobody can be sure to deal, and the record books the close all the same. What the same trades would have brought one session later is
counted in points of the list's own result since it began to run.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.core.logger import logger
from src.newlook.lib import record
from src.newlook.lib.book_figures import iso, number, periods


def count(y: Any, trades: list[list], start: pd.Timestamp, limits: Any, closes: pd.DataFrame) -> dict | None:
    """{"since": the close they are counted from, "trades": purchases and sales since, "at": [[share, day, "buy" or "sell", one price all day, price, the next day's, points]], "later": points
    that all of them together would have brought one session later}. None when the evening's file of limits is not here, or the closes of a day on which
    it dealt are not."""
    if not limits.known:
        return None
    worth = y.series.equity.dropna()
    end, base = worth.index[-1], worth.asof(start)
    weight = {pd.Timestamp(d): w for d, w in periods(y)}
    deals = [(r, pd.Timestamp(r[1]), "buy") for r in trades if pd.Timestamp(r[1]) >= start] + [(r, pd.Timestamp(r[2]), "sell") for r in trades if r[2] and pd.Timestamp(r[2]) >= start]
    if not {d for _, d, _ in deals} <= limits.held:         # a day of theirs is not in the files: no count of them
        logger.warning("New look: the closes at a price limit begin on %s and lack a day of the list's trades: none of them is counted.", iso(min(limits.held)) if limits.held else "no day")
        return None
    if lack := {r[0] for r, *_ in deals} - set(closes.columns):      # sold, and no longer among the companies the list chooses from: two of the six of the smaller list (S415)
        more = record.frame(y, filled=False)        # a day without a trade is no day on which it could have been sold
        closes = pd.concat([closes, more[[s for s in lack if s in more.columns]]], axis=1)
    out, whole = [], 0.0
    for r, d, side in deals:
        s = r[0]
        at = limits.on(s, d)
        if at is None or at[0] != ("H" if side == "buy" else "L") or s not in closes:
            continue
        px = closes[s].dropna()
        after = [x for x in px.index[px.index > d] if x in limits.held and (limits.on(s, x) or ("", False))[1] is False]        # the first later session that was not one price all day
        points = None
        if after and d in px.index:
            p, n = px[d], px[after[0]]
            if side == "buy":
                z = pd.Timestamp(r[2]) if r[2] else end
                w = weight.get(d, pd.Series(dtype=float)).get(s)
                if w is not None and z >= after[0]:
                    points = w * (px.asof(z) / n - px.asof(z) / p) * worth.asof(d) * worth[end] / worth.asof(z) / base * 100
            else:
                lists = [a for a in weight if a < d and s in weight[a].index]
                if lists:
                    a = max(lists)
                    points = weight[a][s] * p / px.asof(a) * (n / p - 1) * worth.asof(a) * worth[end] / worth.asof(d) / base * 100
        whole += points or 0
        out.append([s, iso(d), side, int(at[1]), number(px.get(d), 2), number(px[after[0]], 2) if after else None, None if points is None else number(points, 4)])
    return {"since": iso(start), "trades": len(deals), "at": out, "later": number(whole, 4)}


def limited(limits: Any, shares: list[str]) -> dict[str, str]:
    """{share: since which day every trade in it must be delivered}, of those the exchange keeps on that list today."""
    now = {s: limits.shares.get(s) or {} for s in shares}
    return {s: v["delivery_since"] for s, v in now.items() if v.get("delivery_since")}
