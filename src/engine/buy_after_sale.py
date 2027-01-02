"""A new share is bought only for an old one that could really be sold (S390; user, 1 January 2027: "New buy only after existing shares sold, let's say
this month total 3 buy and 3 sell, 1 sell locked in circuit, we will buy and 2 and wait for circuit to go, once 3rd sell finished we will buy remaining 1").

From February 2027's book on: core/config.BUY_AFTER_SALE. What it earned and cost when counted: docs/archive/S390_LOCKED_SHARES_2027-01-01.md; how it is built:
docs/archive/S390_LIVE_2027-01-02.md; what the pages say of it: docs/archive/S390_ON_2027-01-02.md. The engine (backtester.run_backtest) asks this file two things, and everything else stays the engine's.

On the evening of a review (`Month`)
  - A share the review sells that closed at the lowest price the exchange allowed that day ("L") is locked: it stays, at the weight it stands at.
  - As many of the new shares wait as sales are locked: the lowest in the ranking. The others are bought, one for each finished sale.
  - A new share that closed at the highest price allowed ("H") could not be bought: it waits too, beside them, and takes nobody's turn.
  - A share kept is not cut back while at "L" nor added to while at "H". Short of cash, every purchase is cut in the same measure.
On each evening after it, until the next review (`Month.deals`)
  - A locked share is sold at the first close at which it is traded and not at "L". Until then its money stays in it and earns what it earns.
  - Each sale frees one waiting purchase, the best ranked first. It is the share of the plan, unless by the ranking of the evening before it is to be
    sold, or stands at "H" today: then the next of that ranking that may be bought (the counted reading R1). With nothing to buy the money waits.
  - It costs what it was planned to, or an equal part of the cash where there is less; never more than the sector limit leaves. Half the round trip's cost
    is charged on each side, on its own day.
What still waits at the next review is judged afresh there. A day whose limits are not on file finishes no sale and is named in `waits`.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from src.engine import rebalance_calendar

KEY = "buy_after_sale_from"        # in the record's configuration, only when the switch is on: the first book month
TINY = 1e-12


def for_run(cfg: dict[str, Any], prices: pd.DataFrame, limits: Any = None) -> dict[str, Any] | None:
    """run_backtest's `_after_sale`: {"from", "closed": {day: {share: "L" or "H"}}, "worked_out": [day]}, for the sessions of `prices` from the first review
    the rule governs. None while the configuration has no such rule or no such review has been filled: then nothing at all differs from a run without it.

    `closed` holds the sessions on file only: the exchange counts a limit from the close it printed the day before, so its list is right on the day of a
    demerger too, whose fall the prices here leave out. The last session's list comes later in the night than its prices: until then it is worked out
    (`_worked_out`) and the day named in `worked_out`."""
    since, days = cfg.get(KEY), pd.DatetimeIndex(prices.index)
    if not since or not len(days):
        return None
    signal = rebalance_calendar.signal_day(pd.Period(since, "M") - 1, days, cfg.get("fill_rule_from", rebalance_calendar.LAST_SESSION_FILL_FROM))
    days = days[:0] if signal is None else days[days > signal]
    if not len(days):
        return None
    if limits is None:
        from src.loaders import price_limits

        limits = price_limits.AtLimit(days[-1])
    closed = {d: v for d, v in limits.sides(prices.columns, days[0]).items() if pd.Timestamp(d) in days}
    last, guessed = f"{days[-1]:%Y-%m-%d}", []
    if last not in closed and len(prices) > 1 and limits.as_of == prices.index[-2]:
        closed[last], guessed = _worked_out(prices, limits), [last]
    return {"from": str(since), "closed": closed, "worked_out": guessed}


def _worked_out(prices: pd.DataFrame, limits: Any) -> dict[str, str]:
    """Who closed at a limit on the last session, from its closes, those of the day before and the limits the exchange named that evening
    (price_limits.by_close: 35 of 45 found, none wrongly). Asked of the prices as they are here and of those NSE printed: a split moves the price the limit
    is counted from, a demerger does not, and only one of the two stands still on such a day."""
    from src.loaders import nse_prices, price_limits

    printed = (nse_prices.load() or {}).get("closes")
    pairs = [prices.iloc[-2:]] + ([printed.loc[prices.index[-2:]]] if printed is not None and prices.index[-2:].isin(printed.index).all() else [])
    out = {}
    for s in map(str, prices.columns):
        band = (limits.shares.get(s) or {}).get("band")
        side = next((x for p in pairs if s in p.columns and (x := price_limits.by_close(float(p[s].iloc[0]), float(p[s].iloc[1]), band))), "")
        if side:
            out[s] = side
    return out


def digest(given: dict[str, Any] | None) -> str:
    """For the cache key of a run: "" without the rule, so that key is the one it always was."""
    return "" if given is None else "_" + hashlib.sha256(json.dumps(given, sort_keys=True).encode()).hexdigest()[:16]


def months_without_limits(result: dict[str, Any] | None, months: list[str]) -> dict[str, list[str]]:
    """{month: [days]} of `months` with a day on which the rule had to guess or to wait for want of the exchange's limits: no month is frozen on one."""
    return {w["month"]: days for w in (result or {}).get("waits") or [] if w["month"] in months and (days := sorted({*w["unknown"], *w["worked_out"]}))}


def still(record: dict[str, Any] | None) -> dict[str, Any] | None:
    """The last review of a record while a sale or a purchase of it still waits at the record's last close; None when nobody waits. What the pages ask."""
    last = ((record or {}).get("waits") or [None])[-1]
    return last if last and any((last.get("still") or {}).values()) else None


def began(day: Any, since: str | None) -> pd.Timestamp | None:
    """The first close at which the rule trades (29 January 2027), from the evening of its first check on; None before that evening, and without the rule."""
    if since is None:
        return None
    check, fill = rebalance_calendar.next_rebalance((pd.Period(since, "M") - 1).start_time)
    return fill if pd.Timestamp(day) >= check else None


@dataclass
class Deal:
    """One evening between two reviews on which a sale finished or a waiting share was bought. `weights`: the whole book after it. `cost`: of the book's
    value before it."""
    idx: int
    weights: pd.Series
    cost: float
    sold: list[str]
    bought: list[dict[str, Any]]


@dataclass
class Rule:
    """What a run knows, as `Month` asks for it. `printed`, `filled`: the closes, and with the last one carried forward (rows x columns of `columns`).
    `ranking(row)`: (each share's score at that close, may it be bought, may one held stay, the place it is kept to, each share's sector or {})."""
    given: dict[str, Any]
    columns: pd.Index
    days: pd.DatetimeIndex
    printed: np.ndarray
    filled: np.ndarray
    ranking: Callable[[int], tuple[pd.Series, pd.Series, pd.Series, int, dict[str, str]]]
    sector_slots: int
    sector_cap: float
    cost: float                                     # of a round trip, as a fraction
    same_company: dict[str, str] = field(default_factory=dict)       # two share lines of one company take one place
    stored: dict[pd.Timestamp, dict[str, float]] = field(default_factory=dict)
    waits: list[dict[str, Any]] = field(default_factory=list)

    def governs(self, signal) -> bool:
        return rebalance_calendar.book_month(signal) >= pd.Period(self.given["from"], "M")

    def sides(self, i: int) -> dict[str, str] | None:
        """{share: "L" or "H"} at the close of row i; None when nobody knows."""
        return self.given["closed"].get(f"{self.days[i]:%Y-%m-%d}")

    def grown(self, money: dict[str, float], a: int, b: int) -> dict[str, float]:
        """`money` put into each share at the close of row a, at that of row b; a share without a price keeps its value, as in the engine."""
        pos = self.columns.get_indexer(list(money))
        with np.errstate(divide="ignore", invalid="ignore"):
            k = self.filled[b, pos] / self.filled[a, pos]
        return {s: m * (float(g) if np.isfinite(g) and g > 0 else 1.0) for (s, m), g in zip(money.items(), k, strict=True)}

    def traded(self, s: str, i: int) -> bool:
        return s in self.columns and bool(self.printed[i, self.columns.get_loc(s)] > 0)


class Month:
    """One review under the rule, and the evenings after it."""

    def __init__(self, rule: Rule, *, signal: int, fill: int, plan: pd.Series, standing: pd.Series, held: list[str], places: list[str]):
        """`plan`: the weights the review chose. `standing`: the old book as it stands at the fill. `places`: the review's ranking, best first."""
        self.rule, self.fill, before = rule, fill, {s: float(standing.get(s, 0.0)) for s in held}
        sides, rank = rule.sides(fill), {s: n for n, s in enumerate(places)}
        at = (sides or {}).get
        w = {s: float(x) for s, x in plan.items()}
        new = sorted((s for s in w if before.get(s, 0.0) <= TINY), key=lambda s: rank.get(s, len(rank)))
        self.sells = [s for s in held if s not in w]
        locked = [s for s in self.sells if before[s] > TINY and at(s) == "L"]
        self.full = max((w[s] for s in new), default=0.0)               # what a new share costs, for one the plan did not name
        late = new[-len(locked):] if locked else []
        self.slots = [{"share": s, "money": w[s], "why": "sale" if s in late else "limit"} for s in new if s in late or at(s) == "H"]
        stays = {s: before[s] for s in w if before.get(s, 0.0) > TINY and ((w[s] < before[s] and at(s) == "L") or (w[s] > before[s] and at(s) == "H"))}
        self.locked = {s: fill for s in locked}
        if locked or self.slots or stays:
            w |= stays
            for b in self.slots:
                w.pop(b["share"])
            over = sum(w.values()) + sum(before[s] for s in locked) - 1.0
            if over > TINY:                                     # the locked money is not there to spend: every purchase gives the same part of itself
                more = {s: w[s] - before.get(s, 0.0) for s in w if w[s] > before.get(s, 0.0)}
                part = min(1.0, over / sum(more.values())) if more else 0.0
                w |= {s: w[s] - x * part for s, x in more.items()}
            w |= {s: before[s] for s in locked}
            struck = pd.Series(w, dtype=float)
            struck.attrs = dict(plan.attrs)
        else:
            struck = plan                                       # nothing waits: the review's own book, to the last bit
        self.weights = struck
        day = rule.days
        self.log = {"month": str(rebalance_calendar.book_month(day[signal])), "signal": day[signal], "fill": day[fill], "before": list(held), "buys": new,
                    "sells": self.sells, "plan": {s: float(x) for s, x in plan.items()}, "book": {s: float(x) for s, x in struck.items()},
                    "locked": {s: before[s] for s in locked}, "uncut": list(stays), "waiting": [{"share": b["share"], "for": b["why"]} for b in self.slots], "deals": [],
                    "unknown": [] if sides is not None else [f"{day[fill]:%Y-%m-%d}"], "worked_out": []}
        self._seen(fill)
        rule.waits.append(self.log)

    def _seen(self, i: int) -> None:
        day = f"{self.rule.days[i]:%Y-%m-%d}"
        if day in self.rule.given.get("worked_out", []):
            self.log["worked_out"].append(day)

    def hold(self, weights: pd.Series) -> None:
        """A frozen month's book, held as it was stored (freeze_bundle.pins): its later deals are the stored ones too, and nothing is chosen again."""
        self.weights, self.slots, self.locked = weights, None, {}
        self.log["book"] = {s: float(x) for s, x in weights.items()}

    def deals(self, end: int) -> list[Deal]:
        """Every deal at the closes of the rows after the fill and before row `end`, in order."""
        self.money, self.at = {s: float(x) for s, x in self.weights.items()}, self.fill
        self.cash = max(1.0 - sum(self.money.values()), 0.0)
        out = []
        for i in range(self.fill + 1, end):
            deal = self._stored(i) if self.slots is None else self._evening(i) if self.locked or self.slots else None
            if deal is not None:
                out.append(deal)
                self.log["deals"].append({"day": self.rule.days[i], "sold": deal.sold, "bought": deal.bought, "cost": deal.cost})
        self.log["still"] = {"locked": list(self.locked), "waiting": [{"share": b["share"], "for": b["why"]} for b in self.slots or []]}
        return out

    def _struck(self, i: int, worth: float, sold: list[str], bought: list[dict[str, Any]]) -> Deal:
        """The book as it now stands, with what the day cost since it was worth `worth`."""
        after = self.cash + sum(self.money.values())
        self.at = i
        return Deal(i, pd.Series({s: m / after for s, m in self.money.items()}, dtype=float), 1.0 - after / worth, sold, bought)

    def _stored(self, i: int) -> Deal | None:
        rule, book = self.rule, self.rule.stored.get(self.rule.days[i].normalize())
        if book is None:
            return None
        was, half = rule.grown(self.money, self.at, i), rule.cost / 2
        worth = self.cash + sum(was.values())
        sold, bought = [s for s in was if s not in book], [s for s in book if s not in was]
        # The stored weights are of the book after its costs: half a round trip of what was sold and of what was spent.
        after = (worth - half * sum(was[s] for s in sold)) / (1.0 + half / (1.0 - half) * sum(book[s] for s in bought))
        self.money, self.cash = {s: x * after for s, x in book.items()}, after * max(1.0 - sum(book.values()), 0.0)
        return self._struck(i, worth, sold, [{"share": s, "planned": None, "why": "stored", "place": None} for s in bought])

    def _evening(self, i: int) -> Deal | None:
        rule, sides = self.rule, self.rule.sides(i)
        self._seen(i)
        if sides is None:                               # not known is not the same as not at its limit
            self.log["unknown"].append(f"{rule.days[i]:%Y-%m-%d}")
            return None
        half, money = rule.cost / 2, rule.grown(self.money, self.at, i)
        worth = self.cash + sum(money.values())
        sold = [s for s in self.locked if rule.traded(s, i) and sides.get(s) != "L"]
        for s in sold:
            self.cash += money.pop(s) * (1.0 - half)
            self.locked.pop(s)
        for b in [b for b in self.slots if b["why"] == "sale"][:len(sold)]:
            b["why"] = "free"
        shut = lambda s: not rule.traded(s, i) or sides.get(s) == "H"  # noqa: E731
        bought, planned = [], {b["share"] for b in self.slots}
        for b in [b for b in self.slots if b["why"] == "free" or (b["why"] == "limit" and not shut(b["share"]))]:
            share, why, place, room = self._choose(b["share"], i - 1, money, worth, planned, shut)
            parts = sum(x["why"] in ("free", "limit") for x in self.slots)
            spend = min(b["money"] if share == b["share"] else self.full, self.cash / parts, room)
            if share is None or spend <= TINY:
                continue                                # nothing may be bought: its money waits, and the next evening asks again
            money[share], self.cash = spend * (1.0 - half), self.cash - spend
            self.slots.remove(b)
            bought.append({"share": share, "planned": b["share"], "why": why, "place": place})
        if not sold and not bought:
            return None
        self.money = money
        return self._struck(i, worth, sold, bought)

    def _choose(self, share: str, row: int, money: dict[str, float], worth: float, planned: set[str],
                shut: Callable[[str], bool]) -> tuple[str | None, str, int | None, float]:
        """(the share to buy for the waiting `share` or None, why it is another one, its place, what its sector's limit leaves for it), by the ranking at
        the close of `row`."""
        score, buy, stay, keep_to, sector = self.rule.ranking(row)
        may = buy | (stay & score.index.isin([*money, share]))
        order = score[may & score.notna()].sort_values(ascending=False).index
        place = {s: n + 1 for n, s in enumerate(order)}
        company = self.rule.same_company.get
        lines = {company(s) for s in money} - {None}

        def room(s: str) -> float:
            return self.rule.sector_cap * worth - sum(m for x, m in money.items() if sector.get(x, "Other") == sector.get(s, "Other")) if sector else worth

        why = "rule" if place.get(share, keep_to + 1) > keep_to else "limit" if shut(share) else "sector" if room(share) <= TINY else ""
        if not why:
            return share, why, place[share], room(share)
        held = [sector.get(s, "Other") for s in money]
        for s in order:
            if (buy[s] and s not in money and s not in self.sells and s not in planned and not shut(s) and company(s) not in lines
                    and (not sector or held.count(sector.get(s, "Other")) < self.rule.sector_slots) and room(s) > TINY):
                return s, why, place[s], room(s)
        return None, why, None, 0.0
