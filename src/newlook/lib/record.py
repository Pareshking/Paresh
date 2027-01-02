"""The whole record of one list, as the page Portfolio shows it: its days, its months, its shares and what each of them brought, its
trades, what it was made of. Read from the site's own ledger, series, trades and exposures (src/newlook/lib/systems.System); a month that
is recorded is taken as the ledger holds it and never counted again. Percent throughout; None is a figure that cannot be had.

Two kinds of months, never one figure: worked out afterwards (the ledger's "backfill") and live, from the close before the first
recorded month on (book_figures.live_start).
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.engine.dashboard_insights import first_fill, month_end_before
from src.engine.metrics import drawdown
from src.engine.peer_index import window_return
from src.newlook.lib import book_figures as bf
from src.newlook.lib.systems import System

number, iso = bf.number, bf.iso
OUT, LIVE, RUNNING, WAITING = "worked out", "live", "running", "not recorded yet"
# How a sale's rule is worded; %s is the rule's own number, as the trade has it.
RULES = (("Trend Breakdown", r"< (\d+) EMA", "below its %s-day average"), ("Rank Dropped", r"Buffer (\d+)", "out of the best %s"),
         ("52", r"(\d+)%", "more than %s%% below its one-year high"))


def grown(s: pd.Series | None, a, b) -> float | None:
    """How much an index moved from the close of a to the close of b, in percent; None when it has no close of b yet."""
    if s is None or s.empty or s.index[-1] < pd.Timestamp(b):
        return None
    return window_return(s, a, b, as_percent=True)


def begun(y: System) -> pd.Timestamp:
    """The close the record's first list was bought at."""
    first = min(bf.periods(y), key=lambda p: p[0])[0]
    return first_fill(y.deep.iloc[:, 0], first.to_period("M")) or first


# ── by day ────────────────────────────────────────────────────────────────────

def days(y: System, index: pd.Series, mom: pd.Series, a: pd.Timestamp, b: pd.Timestamp) -> list[list]:
    """[day, the list, its index, Momentum 50] from a to b, all 100 at a; None on a day an index has no close of."""
    def level(s: pd.Series, day) -> float | None:
        if day == a:
            return 100
        r = grown(s[:day], a, day) if day in s.index else None
        return None if r is None else round(100 + r, 4)
    eq = y.series.equity[a:b]
    return [[iso(day), 100 if day == a else number(v / eq.iloc[0] * 100, 4), level(index, day), level(mom, day)] for day, v in eq.items()]


def below(rows: list[list]) -> list[list]:
    """The same days as the distance from the highest close so far."""
    v = pd.DataFrame(rows).set_index(0).astype(float)
    return [[d, *(number(x, 4) for x in r)] for d, r in zip(v.index, v.apply(drawdown).mul(100).to_numpy())]


def fall(rows: list[list], index: pd.Series) -> dict | None:
    """The deepest fall of a stretch: from, lowest, the list, its index over the same days, the day the old high was reached again and how
    many trading days after that high it was."""
    v = pd.Series([r[1] for r in rows], index=pd.to_datetime([r[0] for r in rows]))
    depth = drawdown(v)
    if len(v) < 2 or depth.min() >= 0:
        return None
    low = depth.idxmin()
    top = v[:low].idxmax()
    after = v[low:][v[low:] >= v[top]]
    return {"from": iso(top), "low": iso(low), "a": number(depth.min() * 100), "b": number(grown(index, top, low)),
            "back": iso(after.index[0]) if len(after) else None, "days": int(v.index.get_loc(after.index[0]) - v.index.get_loc(top)) if len(after) else None}


def worst(y: System, index: pd.Series, a, b) -> dict:
    """The worst day of a stretch beside its index, and how much the list's days swing beside the index's."""
    own = y.series.equity[a:b].pct_change().dropna() * 100
    ix = index.pct_change().reindex(own.index) * 100
    if own.empty:
        return {"day": None, "swing": None}
    d = own.idxmin()
    both = pd.concat([own, ix], axis=1).dropna()
    return {"day": [number(own[d]), number(ix.get(d)), iso(d)], "swing": number(both.iloc[:, 0].std(ddof=0) / both.iloc[:, 1].std(ddof=0)) if len(both) >= 20 else None}


OVER = (4, 20)      # trading days a lead is counted over; the first as on the Dashboard, whose falls are of four days (four_sessions_pct and four_days of market_figures.py)


def last_days(y: System, index: pd.Series, start: pd.Timestamp, n: int = 20) -> dict:
    """The last n live days: [day, the list, its index, points, points over the days of OVER], `over` itself, and how many live days it was ahead."""
    eq, ix = y.series.equity, index.reindex(y.series.equity.index).ffill()
    if index.index[-1] < y.as_of:
        ix[index.index[-1] + pd.Timedelta(days=1):] = np.nan
    live = eq[start:].index[1:]
    lead = lambda k: (eq.pct_change(k) - ix.pct_change(k, fill_method=None)) * 100  # noqa: E731
    one, near, far = lead(1), *(lead(k) for k in OVER)
    known = one[live].dropna()
    pos = {d: i for i, d in enumerate(eq.index)}
    at0 = pos[start] if start in pos else 0
    rows = [[iso(d), number(eq.pct_change()[d] * 100, 4), number(ix.pct_change(fill_method=None)[d] * 100, 4), number(one[d], 4),
             number(near[d], 4) if pos[d] - OVER[0] >= at0 else None, number(far[d], 4) if pos[d] - OVER[1] >= at0 else None] for d in live[-n:]]
    return {"rows": rows, "over": list(OVER), "ahead": int((known > 0).sum()), "of": len(known)}


# ── by month ──────────────────────────────────────────────────────────────────

def months(y: System, index: pd.Series, mom: pd.Series, n500: pd.Series) -> list[dict]:
    """Every month of the record, oldest first: {m, k, a the list, b its index, n the Nifty 500 (as recorded where the month is), o Momentum 50,
    from the first day it counts from}. A finished month the ledger does not hold yet reads the daily value and says so."""
    kept, eq, fill = y.ledger.get("months") or {}, y.series.equity, begun(y)
    this = y.as_of.to_period("M")
    live = {str(r["month"]): r for r in bf.months(y)}
    out = []
    for p in pd.period_range(fill.to_period("M"), this, freq="M"):
        row = kept.get(str(p)) or {}
        a = fill if p == fill.to_period("M") else month_end_before(eq.index, p.start_time)
        inside = eq[:min(p.end_time, y.as_of)]
        if a is None or inside.empty:
            continue
        b = pd.Timestamp(inside.index[-1])
        if a == b < y.as_of and not row:             # bought at the last close of a month: the record has no day in it, it begins with the next
            continue
        own = row.get("strategy")
        kind = OUT if row and row.get("origin") != "recorded" else LIVE if row else RUNNING if p == this and not bf.whole_month(y.as_of) else WAITING
        mine = float(own) * 100 if own is not None else live[str(p)]["list"] if str(p) in live else None
        out.append({"m": str(p), "k": kind, "a": mine, "b": grown(index, a, b), "n": float(row["benchmark"]) * 100 if row.get("benchmark") is not None else
                    grown(n500, a, b), "o": grown(mom, a, b), "from": a, "to": b, "on": row.get("finalized_on")})
    return out


def shown(rows: list[dict]) -> list[list]:
    """[month, kind, the list, its index, points, Nifty 500, points, Momentum 50], rounded once."""
    gap = lambda a, b: None if a is None or b is None else number(a - b)  # noqa: E731
    return [[r["m"], r["k"], number(r["a"]), number(r["b"]), gap(r["a"], r["b"]), number(r["n"]), gap(r["a"], r["n"]), number(r["o"])] for r in rows]


def quarters(rows: list[dict]) -> list[list]:
    """The same by quarter, never across the start of the live record: [year and quarter, kind, ...]. A quarter in progress is "so far"."""
    chain = lambda v: None if any(x is None for x in v) else (float(np.prod([1 + x / 100 for x in v])) - 1) * 100  # noqa: E731
    out = []
    for q, g in pd.Series(rows, index=pd.PeriodIndex([r["m"] for r in rows], freq="M")).groupby(lambda p: p.asfreq("Q")):
        kinds = {OUT if r["k"] == OUT else LIVE for r in g}
        for kind in (k for k in (OUT, LIVE) if k in kinds):
            part = [r for r in g if (r["k"] == OUT) == (kind == OUT)]
            out.append({"m": str(q), "k": kind, "a": chain([r["a"] for r in part]), "b": chain([r["b"] for r in part]), "n": chain([r["n"] for r in part]),
                        "o": chain([r["o"] for r in part]), "far": part[-1]["k"] == RUNNING or len(part) < 3 and part[-1] is rows[-1]})
    return [[*shown([r])[0], r["far"]] for r in out]


def starts(y: System, index: pd.Series, start: pd.Timestamp) -> list[list]:
    """[from the close of, the list, its index]: the live start and every month's end since, the last fifteen sessions left out."""
    eq = y.series.equity[start:]
    ends = [start, *(d for d in pd.Series(eq.index, index=eq.index).groupby(eq.index.to_period("M")).last() if d > start)]
    return [[iso(d), number((eq.iloc[-1] / eq[d] - 1) * 100), number(grown(index, d, y.as_of))] for d in ends if (eq.index > d).sum() >= 15]


# ── what each share brought ───────────────────────────────────────────────────

def frame(y: System, filled: bool = True) -> pd.DataFrame:
    """The closes of every share the record ever held, on the record's own days. `filled`: a day without a trade carries the close before it."""
    from src.loaders import former_members
    wanted = sorted(set(y.record["tradebook"]["Symbol"].astype(str)))
    px = y.series.marks if y.series.marks is not None else y.deep
    out = px[[s for s in wanted if s in px.columns]]
    for more in (y.deep, former_members.load(), y.prices):
        lack = [s for s in wanted if s not in out.columns and more is not None and s in more.columns]
        if lack:
            out = pd.concat([out, more[lack].reindex(px.index)], axis=1)
    return out.ffill() if filled else out


def costs(y: System) -> dict[pd.Timestamp, float]:
    """{the day a list was bought: what the trades cost, as a part of 1}. The record books what a later evening's trades cost (S390) with its month or its check: here
    each of them stands on its own day."""
    m, live = y.record.get("monthly"), y.record.get("live_meta") or {}
    out = {} if m is None else {pd.Timestamp(d): float(c) / 100 for d, c in zip(m["Period Start"], m["Cost Drag %"])}
    if live.get("fill_date") is not None and live.get("mtd_cost") is not None:
        out[bf.last_review(y)] = float(live["mtd_cost"])
    for r in y.record.get("waits") or []:
        for d in r["deals"]:
            out[pd.Timestamp(d["day"])] = float(d["cost"])
            whole = r["fill"] if r["fill"] in out else bf.last_review(y)        # on the last evening of a month its cost stands at the trades of that evening
            out[whole] = out.get(whole, 0.0) - float(d["cost"])
    return out


def brought(y: System, px: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp) -> tuple[pd.DataFrame, float] | None:
    """(points each share had added by each close from a to b, of the list's value at a; what the trades took in all). Before costs: a
    share's points are its part of the money at the list's purchase times its move since, on the value the list had grown to by then. None when one of
    its shares has no price here (the file of those that left the market's 750 is missing): what the others brought hangs on all of them."""
    held = bf.periods(y)
    before = [h for h in held if h[0] <= a]
    spans = [h for h in held if a < h[0] <= b]
    lack = sorted({s for _, w in before[-1:] + spans for s in w.index if s not in px.columns})
    if lack:
        logger.warning("New look: no price of %s (former_member_prices.parquet): what each share brought from %s to %s is not told.", ", ".join(lack), iso(a), iso(b))
        return None
    if before:
        day, w = before[-1]
        spans.insert(0, (a, bf.parts(y, day, w, bf._moves(px, w.index, day, a))))
    fees, level, taken, done, parts = costs(y), 1.0, 0.0, pd.Series(dtype=float), []
    for i, (d, w) in enumerate(spans):
        end = spans[i + 1][0] if i + 1 < len(spans) else b
        w = bf.parts(y, d, w)
        if d > a or not before or before[-1][0] == a:
            cost = level * fees.get(d, 0.0)
            level, taken = level - cost, taken + cost
        part = px.loc[d:end, w.index]
        got = level * w * (part / part.iloc[0] - 1).fillna(0.0)
        rows = got.add(done.reindex(got.columns).fillna(0.0), axis=1)
        for s in done.index.difference(rows.columns):
            rows[s] = done[s]
        parts.append(rows if i == len(spans) - 1 else rows.iloc[:-1])
        level += got.iloc[-1].sum()
        done = rows.iloc[-1]
    return pd.concat(parts).fillna(0.0) * 100, taken * 100


# ── its trades ────────────────────────────────────────────────────────────────

def because(reason: str) -> str:
    for key, find, words in RULES:
        if key in reason:
            m = re.search(find, reason)
            if key == "52" and m:       # the engine names the part of the high that is left: 80%
                return words % (100 - int(m[1]) if int(m[1]) >= 50 else int(m[1]))
            if m and m[1] == "200":        # the rules from January 2027 sell below both, and the engine names the longer one; told in the order the rule is used (S438): the 50-day one would have kept it
                return "below its 200-day average and not above its 50-day one"
            place = re.search(r"#(\d+)", reason)
            return (words.replace("%s", m[1]) if m else words.replace(" %s", "")) + (f", place {place[1]}" if place else "")
    return "left the companies it chooses from" if re.search(r"universe|index|member|list", reason, re.I) else reason


def trades(y: System, live: pd.Timestamp, sessions: pd.DatetimeIndex) -> list[list]:
    """[symbol, bought, sold or None, price paid, price sold or of today, change, trading days held, sold because, kind], the sold
    ones first, by the day they were sold."""
    t = y.series.history.get("trades")
    out = []
    for r in (t if t is not None else pd.DataFrame()).to_dict("records"):
        a, open_ = pd.to_datetime(r["Entry Date"], format="mixed", errors="coerce"), r["Status"] == "Open"
        b = None if open_ else pd.to_datetime(r["Exit Date"], format="mixed", errors="coerce")
        kind = "held" if open_ else OUT if b <= live else LIVE if a > live or a == live == begun(y) else "bought in a worked-out month, sold live"
        held = int(((sessions > a) & (sessions <= (y.as_of if open_ else b))).sum())
        out.append([r["Symbol"], iso(a), iso(b), number(r["Entry Price"], 2), number(r["Exit Price"], 2), number(r["Return %"] * 100), held,
                    "held" if open_ else because(str(r["Reason for Exit"])), kind])
    return sorted(out, key=lambda r: (r[2] or "9999", r[1], r[0]))


def lists(y: System, live: pd.Timestamp) -> list[list]:
    """[the day it was bought, kind, bought, sold, kept] of every list. A trade that had to wait for a later evening (S390) counts with its check."""
    t, out = y.record["tradebook"], []
    later = bf.later_evenings(y)
    for d, g in t[~t["Period Start"].isin(later)].groupby("Period Start", sort=True):
        said = g["Action"].astype(str)
        if later:
            after = t[(t["Review"] == d) & ~t["Action"].astype(str).str.contains("HOLD")]
            said = pd.concat([said[~g["Symbol"].isin(after["Symbol"])], after["Action"].astype(str)])
        out.append([iso(d), OUT if pd.Timestamp(d) <= live and live > begun(y) else LIVE, *(int(said.str.contains(k).sum()) for k in ("BUY", "SELL", "HOLD"))])
    return out


# ── how much money it could carry ─────────────────────────────────────────────

def one_day(weights: pd.Series, close: pd.DataFrame, volume: pd.DataFrame | None, day: pd.Timestamp, sessions: int) -> dict[str, float]:
    """₹ crore that all who follow the list could sell in one day with no more than a tenth of what is traded in each share on a usual day
    (the middle of its last `sessions`): {share: that sum if this share alone decided}."""
    if volume is None:
        return {}
    traded = bf.traded_a_day(list(weights.index), close[:day], volume[:day], sessions)
    return {s: .1 * t / (weights[s] / weights.sum()) for s, t in traded.items() if t is not None and weights[s] > 0}


def left_alone(y: System, px: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp) -> float | None:
    """What the list held at a would have made by b with nothing bought or sold, before costs: equal parts at its purchase."""
    day, w = min(bf.periods(y), key=lambda p: p[0])
    if any(s not in px.columns for s in w.index):
        return None
    value = lambda t: float((w / w.sum() * (px[:t].iloc[-1][w.index] / px[:day].iloc[-1][w.index])).sum())  # noqa: E731
    return (value(b) / value(a) - 1) * 100
