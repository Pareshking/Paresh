"""What one list did and what it holds, as the new pages show it. Everything is read from the site's own record, series and plan
(src/newlook/lib/systems.System); here it is only cut into the pages' figures. Percent throughout; a figure that cannot be had
is None.
"""
from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.engine.dashboard_insights import first_fill, month_end_before
from src.engine.extra_universe import RECORDED_FROM, SYSTEM_500, SYSTEM_NANO
from src.engine.membership import members_on
from src.engine.metrics import drawdown
from src.engine.peer_index import window_return
from src.loaders import index_weights
from src.newlook.lib import names
from src.newlook.lib.systems import System
from src.newlook.lib.yardstick import MARKET_NAME, Yardstick

# The five sizes of company the Nifty Total Market is made of, largest first: what the pages call them, NSE's index.
SIZES = (("Nifty 50", "nifty_50"), ("next 50", "nifty_next_50"), ("150 middle-sized", "nifty_midcap_150"),
         ("250 small", "nifty_smallcap_250"), ("250 micro", "nifty_microcap_250"))
SMALLER = "smaller still"
MARKET = "nifty_total_market"
MICRO = "nifty_microcap_250"
KEPT_BESIDE = "Nifty 500"             # the index every month is recorded beside: told apart (`was`) where the list's own is another
# The first month of the first figure of a list whose months before it were calculated from past prices, whatever its own record holds: the Total Market's. Under
# every button the same words then cover the same time; +24.6% of a year beside +2.2% of three months read as the better list (S446). It moves with the Total Market's.
SPAN_FROM = {SYSTEM_500: "2026-10"}
MOMENTUM = ("nifty500_mom50", "nifty200_mom30", "midcap150_mom50", "smallcap250_mq100", "total_market_mq50")


def number(v, digits: int = 1) -> float | None:
    """A figure as the page's script reads it: None when there is none, never minus nought. It is rounded once: here, to the decimals the page shows;
    or on the page, when it shows fewer or counts with it, and then it is sent with four (`to_show`)."""
    if digits >= 4:
        return to_show(v, digits)
    return None if v is None or pd.isna(v) or not np.isfinite(v) else round(float(v) + 1e-9 * (1 if v >= 0 else -1), digits) + 0.0


def to_show(v, digits: int = 2) -> float | None:
    """A figure the page rounds when it shows it. One that ends in a five stands on the border of that rounding (\u221232.15 for \u221232.152): it is sent a hair to
    its own side of it, a true half away from nought, so that the screen says what rounding once would. With two decimals for long lists that are
    only shown; a figure the page counts with needs more. 0: whole crores the page shows in hundreds or in lakh crores."""
    if v is None or pd.isna(v) or not np.isfinite(v):
        return None
    v = float(v) + 1e-9 * (1 if v >= 0 else -1)
    r = round(v, digits) + 0.0
    if not (repr(r) if digits else repr(r)[:-2].rstrip("0")).endswith("5"):
        return r
    return round(r + (1 if v > r else -1) * 10.0 ** -(digits + 2), digits + 2)


def iso(day) -> str | None:
    return None if day is None or pd.isna(day) else f"{pd.Timestamp(day):%Y-%m-%d}"


# ── the live record ───────────────────────────────────────────────────────────

def record_from(y: System) -> str | None:
    """The first month of this site's own record of a list, as "2026-10": the first that was written down as it happened, or the one a list with none yet begins
    with. What January 2027 of the Nifty 500 is hangs on one word alone, extra_universe.RECORDED_FROM (S446). None: a list whose first month is the running one."""
    months = y.ledger.get("months") or {}
    return min((m for m in months if months[m].get("origin") == "recorded"), default=None) or RECORDED_FROM.get(getattr(y, "system", None))


def live_start(y: System) -> tuple[pd.Timestamp, float]:
    """(the close the live record is measured from, the list's value there). A list with months before its first recorded one
    starts at that month's first close; a young list at its first purchase, worth what was put in, so its first costs count. The Nifty 500 starts where
    the Total Market does (SPAN_FROM), before and after its own record begins."""
    months, eq, first = y.ledger.get("months") or {}, y.series.equity, SPAN_FROM.get(getattr(y, "system", None)) or record_from(y)
    first, now = pd.Period(first or y.as_of.to_period("M"), "M"), y.as_of.to_period("M")
    if first > now:
        first = pd.Period(min(months), "M") if months else now
    base = month_end_before(eq.index, first.start_time)
    if any(m < str(first) for m in months) and base is not None:
        return pd.Timestamp(base), float(eq[base])
    fill = first_fill(y.deep.iloc[:, 0], first)
    return pd.Timestamp(fill if fill is not None else eq.index[0]), float(eq.iloc[0])


def from_past(y: System) -> dict:
    """{"past": [the last month calculated from past prices]} of a list whose first figure holds such months, {"past": []} while it holds no other; {} for every other list."""
    first = record_from(y)
    if getattr(y, "system", None) not in SPAN_FROM or first is None:
        return {}
    return {"past": [str(pd.Period(first, "M") - 1)] if first <= str(y.as_of.to_period("M")) else []}


def emptied(y: System, beside: Yardstick) -> dict:
    """{"empty": what a page says of a list that holds no share}: when its last ones were sold, and what it has made since it is live beside
    its index, which is named where it is not the market. {} for every other list."""
    if getattr(y, "unread", None) or not y.emptied:
        return {}
    (start, value), index = live_start(y), beside.levels
    said = {} if beside.name == MARKET_NAME else beside.words(start, "ix")
    return {"empty": {**y.emptied, "since": iso(start), "a": number((float(y.series.equity.iloc[-1]) / value - 1) * 100),
                      "b": number(window_return(index, start, y.as_of, as_percent=True)) if index.index[-1] >= y.as_of else None, **said}}


def line(y: System, index: pd.Series, market: pd.Series) -> list[list]:
    """[day, the list, its index, the market] each session since the live start, all 100 there."""
    start, value = live_start(y)
    eq = y.series.equity[start:] / value * 100
    out = []
    for day, v in eq.items():
        row = [window_return(s, start, day, as_percent=True) if len(s[:day]) and s[:day].index[-1] == day else None for s in (index, market)]
        out.append([iso(day), 100 if day == start else number(v, 4), *(100 if day == start else None if r is None else round(100 + r, 4)
                                                                     for r in row)])
    if out and out[0][0] != iso(start):
        out.insert(0, [iso(start), 100, 100, 100])
    return out


def months(y: System) -> list[dict]:
    """The live months, the running one first: {month, from, to, list, recorded_index, finished}. A finished month reads the
    record's ledger, a month the record has not frozen yet the daily value."""
    kept, eq, as_of = y.ledger.get("months") or {}, y.series.equity, y.as_of
    start, value = live_start(y)
    first = start.to_period("M") if start == first_fill(y.deep.iloc[:, 0], start.to_period("M")) and str(start.to_period("M")) in kept \
        else start.to_period("M") + 1
    first = min(first, as_of.to_period("M"))
    out = []
    for m in pd.period_range(first, as_of.to_period("M"), freq="M")[::-1]:
        before = month_end_before(eq.index, m.start_time)
        a = start if m == first else pd.Timestamp(before)
        inside = eq[:min(m.end_time, as_of)]
        if inside.empty:
            continue
        b = pd.Timestamp(inside.index[-1])
        row, finished = kept.get(str(m)) or {}, m < as_of.to_period("M")
        own = row.get("strategy")
        base = value if a == start else float(eq[a])
        out.append({"month": m, "from": a, "to": b, "finished": finished, "list": float(own) * 100 if own is not None else
                    (float(inside.iloc[-1]) / base - 1) * 100, "recorded_index": None if row.get("benchmark") is None else row["benchmark"] * 100})
    return out


def results(y: System, index: pd.Series, momentum: dict[str, pd.Series]) -> list[dict]:
    """The page's table: since the start, the running month, the finished ones. r: NSE's five momentum indices, lowest and highest."""
    def row(kind: str, label: str, own: float, a, b, **more) -> dict:
        five = {k: window_return(s, a, b, as_percent=True) if len(s) and s.index[-1] >= b else None for k, s in momentum.items()}
        have = [v for v in five.values() if v is not None]
        return {"k": kind, "l": label, "a": number(own), "b": number(window_return(index, a, b, as_percent=True) if index.index[-1] >= b else None),
                "r": [number(min(have)), number(max(have))] if len(have) == len(momentum) else None, "m": number(five.get(MOMENTUM[0])), **more}
    start, value = live_start(y)
    out = [row("since", "", (float(y.series.equity.iloc[-1]) / value - 1) * 100, start, y.as_of, **{"from": iso(start)})]
    for m in months(y)[:4]:         # the running month and the last three finished; every month is on Portfolio
        whole = m["finished"] or whole_month(m["to"])
        more = {} if m["from"] == month_end_before(y.series.equity.index, m["month"].start_time) else {"from": iso(m["from"])}
        out.append(row("month", f"{m['month']:%B}" + ("" if whole else " so far"), m["list"], m["from"], m["to"], **more,
                       **({"done": 1} if m["finished"] else {})))
    return out


def whole_month(day: pd.Timestamp) -> bool:
    from src.engine.rebalance_calendar import closes_month
    return closes_month(day)


def standing(rows: list[list], index: pd.Series) -> dict:
    """How far the list is below its own high since the live start, its worst fall and when, and the index over those same days."""
    v = pd.Series([r[1] for r in rows], index=pd.to_datetime([r[0] for r in rows]))
    depth = drawdown(v)
    worst = depth.idxmin()
    top = v[:worst].idxmax()
    return {"below_high_pct": number(depth.iloc[-1] * 100), "high_on": iso(v.idxmax()), "worst_fall_pct": number(depth.min() * 100),
            "worst_on": iso(worst), "fell_from": iso(top), "index_same_days_pct": number(window_return(index, top, worst, as_percent=True)) if index.index[-1] >= worst else None}


# ── what it holds ─────────────────────────────────────────────────────────────

def traded_a_day(symbols, close: pd.DataFrame, volume: pd.DataFrame | None, sessions: int = 20) -> dict[str, float | None]:
    """₹ crore of each share that change hands on a usual day: the middle of its last 20 sessions, close times shares traded."""
    if volume is None:
        return dict.fromkeys(symbols)
    from src.newlook.lib import shares
    middle = shares.usual_day(shares.rupees_traded(close[[s for s in symbols if s in close.columns]], volume), sessions).dropna()
    return {s: number(middle[s], 4) if s in middle.index else None for s in symbols}


THIN = 10                # ₹ crore a day: below it a share is hard to buy or sell at the price that is printed


def hardly_traded(traded: dict[str, float | None]) -> list[int] | None:
    """[how many of a list's shares trade less than ₹10 crore on a usual day, of how many], when those are half of them or more; None when they are
    fewer or nothing is known. A page says it near the top: what such a list made on paper few could have had."""
    known = [v for v in traded.values() if v is not None]
    n = sum(v < THIN for v in known)
    return [n, len(known)] if known and 2 * n >= len(known) else None


def whole_shares(prices: pd.Series, parts: int = 20) -> dict | None:
    """The smallest sum with which each of these shares can be held in whole shares, when every one is to be an equal part: {s, p: the dearest and
    its price, all: one share of it is a whole part, even: from here on every part comes within a tenth of its size}. What is left of a part is
    less than one share; from nine shares in a part on it is never more than a tenth of it."""
    known = pd.to_numeric(prices, errors="coerce").dropna()
    if not len(known):
        return None
    s, p = known.idxmax(), float(known.max())
    return {"s": s, "p": number(p, 4), "all": number(p * parts, 0), "even": number(p * parts * 9, 0)}


def last_days(symbol: str, close: pd.DataFrame, volume: pd.DataFrame | None, sessions: int = 5) -> list[list]:
    """[close of, price, change on the day in %, ₹ crore traded] of a share's last sessions, oldest first."""
    px = close[symbol].dropna()
    traded = (volume[symbol].reindex(px.index) * px / CRORE) if volume is not None and symbol in volume.columns else pd.Series(dtype=float)
    moved = px.pct_change() * 100
    return [[iso(d), number(px[d], 2), number(moved[d]), number(traded.get(d), 4)] for d in px.index[-sessions:]]


RULES = {"rank buffer": "place", "\u221220% line": "price"}     # exit_watch.nearest_rule's names; the averages are "average"


def nearest(row, rules) -> tuple[str | None, float | None]:
    """The selling rule with the least room and that room, as exit_watch.nearest_rule words it. A share without a close on the day is
    sold for that, whatever its last price says: "close", without a room."""
    from src.engine.exit_watch import nearest_rule
    if "without a close" in str(row.get("why")):
        return "close", None
    said = nearest_rule(row, rules)
    if not said:
        return None, None
    rule, room = said.split(" \u00b7 ")
    return RULES.get(rule, "average"), float(room.replace("\u2212", "-").replace("%", "").replace(" places", ""))


def drawn(g) -> str:
    """How a share's growth is drawn: a dot; "edge", the far right, from a loss or almost nothing a year ago (more than eleven times
    as much); "no figure" where there is no profit now and none a year ago, or no result, or one too small for whole crores (profits.growth);
    "not compared" where one of the two quarters bore an odd tax (profits.odd_tax)."""
    if g is None or pd.isna(g["now"]) or pd.isna(g["was"]) or (g["now"] <= 0 and g["was"] <= 0) or (g.get("small", False) and pd.isna(g["growth"])):
        return "no figure"
    if g.get("odd", False):
        return "not compared"
    return "edge" if g["was"] <= 0 or g["now"] / g["was"] > 11 else "dot"


def holdings(y: System, volume_close: pd.DataFrame, volume: pd.DataFrame | None, places: dict[str, list], growth: pd.DataFrame, times: pd.DataFrame,
             full: dict[str, str], short: dict[str, str]) -> list[dict]:
    """The shares held, the one with the least room first."""
    table, base = y.series.table.set_index("Symbol"), y.record["live_meta"]
    bought = last_review(y)
    traded = traded_a_day(list(table.index), volume_close, volume)
    last = {s: (last_days(s, volume_close, volume, 1) or [[None] * 4])[-1][3] if s in volume_close.columns else None for s in table.index}
    year = volume_close[y.as_of - pd.Timedelta(days=364):]
    below_high = lambda s: (year[s].dropna().iloc[-1] / year[s].max() - 1) * 100 if s in year and year[s].notna().any() else None  # noqa: E731 - off the list: not ranked
    out = []
    for r in y.assessed.to_dict("records"):
        s = r["Symbol"]
        t, g, p = table.loc[s], growth.loc[s] if s in growth.index else None, times.loc[s] if s in times.index else None
        rule, room = nearest(r, y.rules)
        how = drawn(g)
        out.append({
            "s": s, "n": full.get(s, s), "z": short.get(s, s), "i": names.sector(r.get("Industry") or t.get("Industry")),
            "hi": to_show(high := r["vs 52W high %"] if pd.notna(r.get("vs 52W high %")) else below_high(s), 1), "hx": number(high, 4), "w": number(t["Weight %"], 4), "c": number(t["MTD %"] * 100),
            "nw": bool(pd.Timestamp(t["Entry Date"]) >= bought and base.get("rebalanced", True)), "t": traded[s], "tl": last[s], "k": None, "kc": None,
            "g": number(g["growth"], 0) if how == "dot" else None, "dr": how,
            "pe": None if p is None else number(p["without"], 4),
            **({"pa": None, "pq": None, "xa": None, "xq": None} if g is None else
               {"pa": number(g["filed_was"], 4), "pq": number(g["filed_now"], 4), "xa": number(g["was"], 4), "xq": number(g["now"], 4)}),
            "p": places.get(s) or [None] * 3, "rule": rule, "room": room, "st": r["status"]})
    return out


# ── the month in steps ────────────────────────────────────────────────────────

def periods(y: System) -> list[tuple[pd.Timestamp, pd.Series]]:
    """[(the close the list was bought at, each share's weight there as a part of 1)] for every list of the record, oldest first."""
    trades = y.record["tradebook"]
    kept = trades[~trades["Action"].astype(str).str.contains("SELL")]
    return [(pd.Timestamp(d), g.set_index("Symbol")["Weight %"].astype(float) / 100) for d, g in kept.groupby("Period Start", sort=True)]


def later_evenings(y: System) -> list[pd.Timestamp]:
    """The closes between two reviews at which a sale that had to wait was made, or a purchase that waited (S390): days of their own in the record, and no reviews."""
    trades = y.record["tradebook"]
    return sorted(pd.to_datetime(trades.loc[trades["Review"].notna(), "Period Start"]).unique()) if "Review" in trades else []


def reviews(y: System) -> list[tuple[pd.Timestamp, pd.Series]]:
    """`periods` without the later evenings: the list each check led to, as it was bought."""
    later = set(later_evenings(y))
    return [h for h in periods(y) if h[0] not in later]


def last_review(y: System) -> pd.Timestamp:
    """The close at which the last check's list was bought; `fill_date` is the day of the last trade, which can be a later evening (S390)."""
    meta = y.record["live_meta"]
    return pd.Timestamp(meta["fill_date"] if meta.get("review_fill") is None else meta["review_fill"])


def sold_at(y: System, day: pd.Timestamp) -> int:
    """How many shares were sold at the trades of `day`."""
    t = y.record["tradebook"]
    return int(t.loc[t["Period Start"] == day, "Action"].astype(str).str.contains("SELL").sum())


def waiting(y: System) -> dict:
    """Who waits since the last check (S390): {"d": the day of its trades, "locked": its shares that could not be sold yet, "for": [[share still to be bought, "sale":
    once one of these is sold, "limit": once it closes below its highest price allowed, "free": a sale is done and it may not be bought now]]}. {} when nobody
    waits, and on the evening of the next check, where it is judged afresh with all the others."""
    from src.engine.buy_after_sale import still
    from src.engine.rebalance_calendar import next_rebalance
    last = still(y.record)
    if last is None or next_rebalance(y.as_of)[0] <= y.as_of:
        return {}
    return {"d": iso(last["fill"]), "locked": list(last["still"]["locked"]), "for": [[b["share"], b["for"]] for b in last["still"]["waiting"]]}


def parts(y: System, day: pd.Timestamp, w: pd.Series, moved: pd.Series | None = None) -> pd.Series:
    """The list bought at `day`, its shares moved on since by `moved`, as parts of the whole. Where a purchase of it waited (S390) the money for that lay in cash and is
    a part of the whole too; the little that stays over at every other purchase is not."""
    cash = max(0.0, 1 - w.sum()) if any(r["waiting"] and r["fill"] <= day <= max([r["fill"], *(d["day"] for d in r["deals"])]) for r in y.record.get("waits") or []) else 0.0
    w = w if moved is None else w * (1 + moved)
    return w / (w.sum() + cash)


def _moves(prices: pd.DataFrame, symbols, a, b) -> pd.Series:
    px = prices.reindex(columns=list(symbols)).ffill()
    return (px[:b].iloc[-1] / px[:a].iloc[-1] - 1).fillna(0.0)


def late(y: System) -> list[str]:
    """The shares of the month's list whose close of the day has not come yet. One that is no longer among the companies the list chooses from is
    priced from the file of former members, and for the minutes between the site's prices and that night's files it ends a day earlier: on 31
    December 2026 ten of twenty stood still for a day and the steps came to -7.4 where the list had made -7.9. A share that did not trade is not
    late: then the file has the day."""
    from src.loaders import former_members
    held = [w for d, w in periods(y) if d < y.as_of]
    away = [s for s in held[-1].index if s not in y.deep.columns] if held else []
    kept = former_members.load() if away else None
    if kept is None or not len(kept) or kept.index[-1] >= y.as_of:
        return []
    return [s for s in away if s in kept.columns]


def steps(y: System) -> dict | None:
    """What each share added to the running month, in points of the list's value when the month began: the shares of the month's list
    one by one, the ones sold at its purchase together, then what the trades cost. They add up to the month's result.

    The month's list is the newest one bought before today's close: a list bought at today's close has not moved yet (the last
    session of a month, when the next month's list is bought)."""
    meta, marks = y.record["live_meta"], y.series.marks
    base = pd.Timestamp(meta["mtd_from"])
    held = [(d, w) for d, w in periods(y) if d < y.as_of]
    if not held or late(y):
        return None
    fill, new = held[-1]
    from src.loaders import former_members
    px = marks if marks is not None else y.deep
    old = next((h for h in reversed(held[:-1]) if h[0] <= base), None) if fill > base else None
    lacking = [s for s in {*new.index, *(old[1].index if old else ())} if s not in px.columns]
    if lacking:
        kept = former_members.load()
        px = pd.concat([px, *(f[[s for s in lacking if s in f.columns]].reindex(px.index) for f in (kept, y.deep))], axis=1)
        px = px.loc[:, ~px.columns.duplicated()]
    points, sold, level = pd.Series(0.0, index=new.index), pd.Series(dtype=float), 1.0
    if old:
        (day, w), at, done = old, base, None
        part = parts(y, day, w, _moves(px, w.index, day, base))
        for d, then in [h for h in held if h[0] > base]:        # more than one only where a sale of the last check waited (S390)
            gain = level * part * _moves(px, part.index, at, d)
            level += gain.sum()
            done = gain if done is None else done.add(gain, fill_value=0.0)
            at, part = d, parts(y, d, then)
        points = points.add(done.reindex(new.index), fill_value=0.0)
        sold = done[~done.index.isin(new.index)]
    elif fill < base:                               # a list kept over a month's end: its weights as they stood when the month began
        new = new * (1 + _moves(px, new.index, fill, base))
        new = new / new.sum()
    cost = float(meta.get("mtd_cost") or 0.0)
    level -= cost
    points += level * new * _moves(px, new.index, max(fill, base), y.as_of)
    points = points.sort_values(ascending=False) * 100
    rows = [*points.items(), *([("SOLD", float(sold.sum() * 100))] if len(sold) else []), *([("COSTS", -cost * 100)] if cost else [])]
    out, at = [], 0.0
    for s, p in rows:
        out.append([s, number(p, 4), number(at, 4), number(at + p, 4)])
        at += p
    best, total = points.iloc[:3].sum(), at
    return {"rows": out, "sold": int(len(sold)), "bought": iso(fill), "values": {"total": number(total), "best_three": number(best, 4), "the_rest": number(total - best, 4),
            "best_one": number(points.iloc[0], 4), "without_best_one": number(total - points.iloc[0], 4),
            "worst_three": number(points.iloc[-3:].sum(), 4), "without_worst_three": number(total - points.iloc[-3:].sum())}}


# ── sizes and sectors ─────────────────────────────────────────────────────────

def weighed(day: pd.Timestamp) -> tuple[pd.Timestamp, float, float] | None:
    """(the month's end, the Nifty 50's part of the Nifty Total Market in percent, the 250 micro companies') by the index company's own sheets: they
    settle these two, the second as what the Nifty 500 leaves. None when there is no sheet, or when the weights have changed since: they do
    after the last close of a quarter, and the sheet of that day has the new ones."""
    fifty, most = (index_weights.part(k, MARKET, day) for k in ("nifty_50", "nifty_500"))
    if not fifty or not most or fifty[0] != most[0] or (fifty[0] + pd.Timedelta(days=7)).to_period("Q") < pd.Timestamp(day).to_period("Q"):
        return None
    return fifty[0], fifty[1], 100 - most[1]


def market_money(closes: pd.DataFrame) -> dict[str, float] | None:
    """{size: its part of the Nifty Total Market in percent}, from NSE's own index levels. Between two quarter-ends the index is
    so many units of each of its five parts, so the units come out of the levels alone. A quarter younger than 15 sessions reads
    the one before, moved by the parts' own levels. None when the levels do not add up to the index.
    Where the index company's sheet settles a part (`weighed`), that is taken, carried on with the part's move beside the index since; the three
    between share what is left as the levels say. On 31 December 2026 the levels still made the Nifty 50 54.7, the new weights 54.4."""
    keys = [k for _, k in SIZES]
    if not {MARKET, *keys} <= set(closes.columns):
        return None
    lv = closes[[*keys, MARKET]].dropna()
    if lv.empty:
        return None
    quarter = lv.index.to_period("Q")
    of = lv[quarter == quarter[-1]]
    if len(of) < 15:
        of = lv[quarter == quarter[-1] - 1]
    if len(of) < 15:
        return None
    units = np.linalg.lstsq(of[keys].values, of[MARKET].values, rcond=None)[0]
    if np.abs(of[keys].values @ units / of[MARKET].values - 1).max() > 1e-4 or (units < 0).any():
        return None
    part = units * lv[keys].values[-1]
    part = part / part.sum() * 100
    sheet = weighed(lv.index[-1])
    if sheet and len(then := lv[:sheet[0]]):
        moved = lv.iloc[-1] / then.iloc[-1]
        first, last = (v * moved[k] / moved[MARKET] for v, k in zip(sheet[1:], (keys[0], keys[-1])))
        part = [first, *(part[1:-1] / part[1:-1].sum() * (100 - first - last)), last]
    return dict(zip((n for n, _ in SIZES), part))


def whole_numbers(parts: dict[str, float]) -> dict[str, int]:
    """The parts in whole numbers that add up to 100: what is left over goes to the largest remainders."""
    out = {k: int(v) for k, v in parts.items()}
    for k in sorted(parts, key=lambda k: out[k] - parts[k])[:100 - sum(out.values())]:
        out[k] += 1
    return out


def sizes(y: System, closes: pd.DataFrame, history: dict, money: dict[str, float] | None, full: dict[str, str]) -> dict:
    """The list beside the five sizes of company since its live start: how many of its shares, how much of its money on average,
    how its own shares of that size moved and what they added. The smaller companies are outside all five: the index side alone."""
    start, _ = live_start(y)
    end, whole = y.as_of, whole_numbers(money) if money else {}
    index = {n: number(window_return(closes[k].dropna(), start, end, as_percent=True)) if k in closes and closes[k].dropna().index[-1] >= end else None
             for n, k in SIZES}
    rows = [{"n": n, "m": number(money[n], 4) if money else None, "p": whole.get(n), "i": index[n]} for n, _ in SIZES]
    if y.system == SYSTEM_NANO:
        return {"since": iso(start), "rows": rows}
    held = periods(y)
    spans = [(d, w) for d, w in held if d > start] if any(d < start for d, _ in held) else [(d, w) for d, w in held if d >= start]
    px = y.series.marks if y.series.marks is not None else y.deep
    from src.loaders import former_members
    kept = former_members.load()
    lacking = [s for _, w in held[-len(spans) - 1:] for s in w.index if s not in px.columns and s in kept.columns]
    px = pd.concat([px, kept[list(dict.fromkeys(lacking))].reindex(px.index)], axis=1) if lacking else px
    before = [(d, w) for d, w in held if d <= start]
    if before and (not spans or spans[0][0] > start):      # the list held when the record began, as its prices had moved it by then; alone until the next purchase
        day, w = before[-1]
        w = w * (1 + _moves(px, w.index, day, start))
        spans.insert(0, (start, w / w.sum()))
    group, level, days = {n: {"move": 1.0, "pts": 0.0, "avg": 0.0, "had": set()} for n in (*(n for n, _ in SIZES), SMALLER)}, 1.0, 0
    lists = history.get("indices") or {}
    for i, (a, w) in enumerate(spans):
        b = spans[i + 1][0] if i + 1 < len(spans) else end
        w, m, t = w / w.sum(), _moves(px, w.index, a, b), max((b - a).days, 0)
        inside = {n: members_on(lists[k], a, canonical=True) or set() for n, k in SIZES if k in lists}
        of = pd.Series({s: next((n for n, have in inside.items() if s in have), SMALLER) for s in w.index})
        days += t
        for n, g in group.items():
            mine = of.index[of == n]
            g["avg"] += w[mine].sum() * t
            if len(mine):
                g["had"] |= set(mine)
                g["move"] *= 1 + (w[mine] * m[mine]).sum() / w[mine].sum()
                g["pts"] += level * (w[mine] * m[mine]).sum()
        level *= 1 + (w * m).sum()
    now = y.series.table.set_index("Symbol")["Weight %"]
    entry = pd.to_datetime(y.series.table.set_index("Symbol")["Entry Date"])
    for n, g in group.items():
        mine = [s for s in now.index if of.get(s) == n]
        if n == SMALLER:
            if not g["had"]:
                continue
            rows.append({"n": n, "m": None, "p": None, "i": None})
        row = next(r for r in rows if r["n"] == n)
        one = next(iter(g["had"])) if len(g["had"]) == 1 else None
        # held alone until the last purchase, days ago: the group's figure is that share's own (Glenmark came to Laurus on 31 December 2026)
        late = [s for s in mine if entry.get(s) == spans[-1][0]]
        alone = g["had"] - set(late) if late and len(spans) > 1 and (end - spans[-1][0]).days <= 10 else set()
        if len(alone) == 1 and (s := next(iter(alone))) in mine:
            row["mostly"] = [full.get(s, s), number(float(_moves(px, [s], max(start, entry[s]), end).iloc[0]) * 100)]
        row.update(c=len(mine), avg=number(g["avg"] / days * 100) if days else None, own=number((g["move"] - 1) * 100) if g["had"] else None,
                   pts=number(g["pts"] * 100), now=number(sum(now[s] for s in mine), 4),
                   one=None if one is None else full.get(one, one) + (f", held since {entry[one].day} {entry[one]:%B}" if one in entry.index and
                                                                    entry[one] > start else "" if one in entry.index else ", sold since"))
    return {"since": iso(start), "rows": rows}


def largest_sector(y: System) -> list | None:
    """[the sector with most of the list's money, its percent of the list, its percent of the range by full market value]."""
    table, ranking = y.series.table, y.ranking.set_index("Symbol")
    industry = y.assessed.set_index("Symbol")["Industry"]
    part = table.set_index("Symbol")["Weight %"].groupby(industry).sum()
    cap = pd.to_numeric(ranking["Market Cap (Cr)"], errors="coerce")
    if part.empty or not cap.sum():
        return None
    top = part.idxmax()
    return [names.sector(top), to_show(part[top], 1), to_show(cap[ranking["Industry"] == top].sum() / cap.sum() * 100, 1)]


# ── the whole list ────────────────────────────────────────────────────────────

def last_close(prices: pd.DataFrame, day, sessions: int | None = 10) -> pd.Series:
    """Each share's last close by `day`, no older than ten sessions: a share does not trade every day. `sessions=None`: however old."""
    return prices[:day].ffill(limit=sessions).iloc[-1]


def average_share(prices: pd.DataFrame, members: set[str], a, b) -> pd.Series:
    """Each member's own change from a to b, in percent, on its last close by each day. One that left the exchange in between counts with the last
    price it had, as Sectors counts it (JB Chemicals, last traded on 16 July 2026: without it the average of healthcare was 0.6 points too high)."""
    px = prices.reindex(columns=[s for s in members if s in prices.columns])
    return ((last_close(px, b, None) / last_close(px, a) - 1) * 100).dropna()


def list_figures(y: System, *, beside: Yardstick, market: pd.Series, momentum: dict[str, pd.Series], closes: pd.DataFrame,
                 history: dict, pool: Callable[[pd.Timestamp], set[str]], prices: pd.DataFrame, places: dict[str, list], growth: pd.DataFrame,
                 times: pd.DataFrame, middle: Callable[[pd.DataFrame], float | None], money: dict[str, float] | None,
                 full: dict[str, str], short: dict[str, str], volume: pd.DataFrame | None) -> dict:
    """Everything the page says about one list."""
    start, _ = live_start(y)
    index = beside.levels
    rows = line(y, index, market)
    res = results(y, index, momentum)
    since, month = res[0], res[1]
    gone = [s for s in y.book["Symbol"] if s not in y.deep.columns and s in prices.columns]      # held, and on another list now
    own = pd.concat([y.deep, prices[gone].reindex(y.deep.index)], axis=1) if gone else y.deep
    held = holdings(y, own, volume, places, growth, times, full, short)
    mine, range_ = [h["s"] for h in held], y.ranking["Symbol"].tolist()
    stood = standing(rows, index)
    share = average_share(prices, pool(start), start, y.as_of)
    months_ = months(y)
    step = steps(y)
    fell = min((h for h in held if h["c"] is not None), key=lambda h: h["c"], default=None)
    grown, all_grown = growth.reindex(mine), growth.reindex(range_)
    pe = times.reindex([s for s in mine if s in times.index])
    middle_range = middle(times.reindex([s for s in range_ if s in times.index]))
    sure = pd.to_numeric(pe["without"], errors="coerce")
    base = pd.Timestamp(y.record["live_meta"]["mtd_from"])
    fill, later = last_review(y), {s: pd.Timestamp(d) for s, d in zip(y.book["Symbol"], y.book["Entry Date"])} if later_evenings(y) else {}
    moved = lambda d: window_return(index, d, y.as_of, as_percent=True) if index.index[-1] >= y.as_of else None  # noqa: E731
    index_month, index_fill = moved(base), moved(fill)
    ahead = None if index_month is None else sum(h["c"] > ((moved(later[h["s"]]) if later else index_fill) if h["nw"] else index_month) for h in held if h["c"] is not None)
    under = [h["t"] for h in held if h["t"] is not None]
    return {
        **beside.words(start), "start": iso(start), **from_past(y), "line": rows, "res": res,
        "was": [[f"{m['month']:%B}", number(m["recorded_index"])] for m in months_ if m["finished"] and m["recorded_index"] is not None and beside.name != KEPT_BESIDE],
        "use": {"list_since_start_pct": since["a"], "list_month_pct": month["a"], "index_since_start_pct": since["b"],
                "index_month_pct": month["b"], "list_below_its_high_pct": stood["below_high_pct"], "high_on": stood["high_on"],
                "worst_fall_pct": stood["worst_fall_pct"], "worst_on": stood["worst_on"], "fell_from": stood["fell_from"],
                "index_same_days_pct": stood["index_same_days_pct"]},
        "avg": number(share.mean()) if len(share) else None, "fails": sum(h["st"] == "sell" for h in held), "h": held,
        "steps": step["rows"] if step else [], "stepv": step["values"] if step else None, "soldn": step["sold"] if step else 0,
        "stepon": step["bought"] if step else None, **({"steplate": True} if step is None and late(y) else {}),
        "stepnames": {r[0]: [full.get(r[0], r[0]), short.get(r[0], r[0])] for r in (step["rows"] if step else []) if r[0] not in {*mine, "SOLD", "COSTS"}},
        "month": {"name": f"{y.as_of:%B}", "base": iso(base), "bought": iso(fill), "whole": whole_month(y.as_of)},
        "bead": {"how_did_they_do": {"up": sum((h["c"] or 0) > 0 for h in held), "down": sum((h["c"] or 0) < 0 for h in held),
                                     "beat_the_index": ahead, "list_pct": month["a"], "index_pct": month["b"]},
                 "easy_to_sell": {"under_30_crore_a_day": sum(v < 30 for v in under), "under_10_crore_a_day": sum(v < 10 for v in under)}
                 if under else None},
        "back": {"earned_more_of_20": int((grown["now"] > grown["was"]).sum()), "cost_over_100_times": int((sure > 100).sum()),
                 "costs_known": int(sure.notna().sum()), "cost_less_than_middle_of_range": None if middle_range is None else int((sure < middle_range).sum()),
                 "middle_growth_of_list_pct": number(grown["about"].median(), 0), "middle_growth_of_range_pct": number(all_grown["about"].median(), 0)},
        "dear": {"list_middle": number(middle(pe), 0), "range_middle": number(middle_range, 0)},
        "sizes": sizes(y, closes, history, money, full), "sector": largest_sector(y),
        "rules": {"place": y.rules.buffer_n, "price": round((1 - y.rules.high_pct) * 100), "average": y.rules.exit_ema},
        "fell": None if fell is None or fell["s"] not in own.columns else {"s": fell["s"], "c": number(y.series.table.set_index("Symbol").loc[fell["s"], "MTD %"] * 100, 4), "days": last_days(fell["s"], own, volume)},
        "done": {"finished": sum(m["finished"] for m in months_), "running": sum(not m["finished"] for m in months_)},
    }
