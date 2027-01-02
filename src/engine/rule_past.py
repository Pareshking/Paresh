"""What the rule did on past prices, counted from the engine's own runs (S389, rows 10 to 13).

scripts/build_rule_past.py runs the engine once a week and hands its curves and trade books in here; the new pages read the counts. Nothing
here picks a share or prices a trade: every list, weight and close is the engine's. A test on past prices, never the record.

Pure functions: no files, no Streamlit.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence

import numpy as np
import pandas as pd

from src.engine.metrics import drawdown
from src.engine.peer_index import on_or_before

SIDES = 2                       # a round trip is a purchase and a sale
GAIN = (2.0, 4.0)               # % a month: the months of which the best three shares are read
WIDE = 5.0                      # points a month between the rule and the index that count as a wide gap
LISTS = 2000                    # random lists beside the rule
DEEP, HELD_THEN = 10.0, 300     # % the index fell before it came back; of its 500 shares that must have a close
SEED = 11
BEFORE = (1, 2, 3, 5, 10)       # evenings before a check an early plan is read
LINE = 5                        # shares in line that are followed
ROOMS = ((0.0, 5.0), (5.0, 10.0), (10.0, float("inf")))      # % a share can fall before the nearer price line


def r1(v, digits: int = 4) -> float | None:
    return None if v is None or not np.isfinite(float(v)) else round(float(v), digits)


def day(v) -> str:
    return f"{pd.Timestamp(v):%Y-%m-%d}"


def month_ends(s: pd.Series) -> pd.Series:
    """The last value of each month, by month."""
    return s.groupby(s.index.to_period("M")).last()


def on_days(s: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """The last value on or before each day."""
    s = s.dropna().sort_index()
    return s.reindex(s.index.union(days)).ffill().reindex(days)


# ── the way down and back ─────────────────────────────────────────────────────

def deepest(eq: pd.Series, index: pd.Series) -> dict:
    """The deepest fall of a curve: its high, its lowest day, when it was back (None: not yet), and the index over the same days."""
    down = drawdown(eq)
    low = down.idxmin()
    high = eq[:low].idxmax()
    back = eq[low:][eq[low:] >= eq[high]].index
    beside = on_days(index, eq.index)
    return {"pct": r1(down.min() * 100), "from": day(high), "low": day(low), "back": day(back[0]) if len(back) else None,
            "short_now_pct": r1(-down.iloc[-1] * 100), "index_pct": r1((beside[low] / beside[high] - 1) * 100)}


def over(eq: pd.Series, index: pd.Series, spans: Iterable[tuple]) -> list[list]:
    """[from, to, what the curve made between the two closes, what the index did, in %] of each span."""
    made = lambda s, a, b: r1((float(s[:b].iloc[-1]) / float(s[:a].iloc[-1]) - 1) * 100)       # noqa: E731
    beside = on_days(index, eq.index)
    return [[day(a), day(b), made(eq, a, b), made(beside, a, b)] for a, b in spans]


def by_weeks(eq: pd.Series, since: str) -> list[list]:
    """How far the curve stood below its high at each week's last session, in %."""
    down = drawdown(eq) * 100
    last = pd.Series(down.index, index=down.index).groupby(down.index.to_period("W-FRI")).last()
    return [[day(d), r1(down[d])] for d in last if d >= pd.Timestamp(since)]


def waits(eq: pd.Series, index: pd.Series) -> dict:
    """Months the curve stood behind its best lead over the index, counted at month ends: {rows: [month, % behind], longest: [{months, from, to
    (None: still), pct}], by_day: [%, day]}."""
    lead = eq / on_days(index, eq.index)
    ends = month_ends(lead)
    behind = drawdown(ends) * 100
    runs, start = [], None
    for m, v in behind.items():
        if v < -1e-9 and start is None:
            start = m
        elif v >= -1e-9 and start is not None:
            runs.append((start, m, behind[start:m - 1]))
            start = None
    if start is not None:
        runs.append((start, None, behind[start:]))
    longest = sorted(runs, key=lambda r: -len(r[2]))[:3]
    daily = drawdown(lead) * 100
    return {"rows": [[str(m), r1(v)] for m, v in behind.items()],
            "longest": [{"months": len(g), "from": str(a), "to": None if b is None else str(b), "pct": r1(g.min())} for a, b, g in longest],
            "by_day": [r1(daily.min()), day(daily.idxmin())]}


def longest_by_weeks(eq: pd.Series, index: pd.Series, n: int = 2) -> list[dict]:
    """The longest waits behind the best lead over the index, by each week's last close: {months, from, to (None: still), pct}. A wait runs from the
    week of the best lead to the week in which it is passed; its months are calendar time."""
    lead = eq / on_days(index, eq.index)
    lead = lead.groupby(lead.index.to_period("W-FRI")).apply(lambda s: s.iloc[-1:]).droplevel(0)
    best, runs = lead.cummax(), []
    for top, g in lead.groupby(best):
        a, later = g.index[0], lead.index[lead.index > g.index[-1]]
        end = later[0] if len(later) else g.index[-1]
        runs.append({"months": int(round((end - a).days / 30.4375)), "from": day(a), "to": day(later[0]) if len(later) else None, "pct": r1((g.min() / top - 1) * 100)})
    return sorted(runs, key=lambda r: -r["months"])[:n]


def monthly_lead(eq: pd.Series, index: pd.Series) -> pd.Series:
    """The curve's month less the index's, in points."""
    own, beside = (month_ends(s).pct_change().dropna() * 100 for s in (eq, on_days(index, eq.index)))
    return own - beside


def months_to_tell(lead: pd.Series) -> dict:
    """How many months tell skill from luck if the lead stays as large: (2 x swing / lead) squared; None when the rule did not lead."""
    mean, swing = float(lead.mean()), float(lead.std(ddof=0))
    return {"needed": int(round((2 * swing / mean) ** 2)) if mean > 0 else None, "lead": r1(mean), "swing": r1(swing), "months": len(lead),
            "wide_gaps": int((lead.abs() >= WIDE).sum())}


def books(run: dict) -> dict[pd.Timestamp, pd.DataFrame]:
    """What a run held after each purchase, from its own trades and from the changes that wait for a finished month: {the day it was bought:
    rows by share with `weight` (part of 1) and `new`}, and in `attrs["sold"]` what left that day.
    The first list is bought whole, every share the same part; the trades name its shares at the first change."""
    t = run["tradebook"].assign(on=lambda x: pd.to_datetime(x["Period Start"]))
    later = [(pd.Timestamp(c["fill_date"]), c["changes"]) for c in run.get("pending_changes") or []]
    out = {}
    for d, g in [*t.groupby("on"), *later]:
        said = g["Action"].astype(str)
        gone, held = said.str.contains("SELL|SOLD"), g[~said.str.contains("SELL|SOLD")]
        b = pd.DataFrame({"weight": pd.to_numeric(held["Weight %"]).to_numpy(float) / 100, "new": said[~gone].str.contains("BUY|BOUGHT").to_numpy()},
                         index=held["Symbol"].astype(str).to_numpy())
        b.attrs["sold"] = g.loc[gone, "Symbol"].astype(str).tolist()
        out[d] = b
    start, first = pd.Timestamp(run["monthly"]["Period Start"].min()), min(out)
    if start < first:
        names = [*out[first].index[~out[first]["new"]], *out[first].attrs["sold"]]
        out[start] = pd.DataFrame({"weight": 1 / len(names), "new": True}, index=names)
        out[start].attrs["sold"] = []
    return dict(sorted(out.items()))


def best_three(held: dict[pd.Timestamp, pd.DataFrame], close: pd.DataFrame) -> dict | None:
    """Of the months in which the list gained 2 to 4%: which part of the gain its best three shares made, in the middle month."""
    px, days, seen = close.ffill(), sorted(held), []
    for a, b in zip(days, days[1:]):
        w = held[a]["weight"].groupby(level=0).sum()
        made = (w * (px.loc[b].reindex(w.index) / px.loc[a].reindex(w.index) - 1) * 100).dropna().sort_values(ascending=False)
        if GAIN[0] <= made.sum() <= GAIN[1]:
            seen.append(made.iloc[:3].sum() / made.sum() * 100)
    return {"months": len(seen), "best_three_pct": r1(np.median(seen))} if seen else None


def changes(held: dict[pd.Timestamp, pd.DataFrame]) -> dict:
    """How many shares each check changed: the middle, the middle half, and each one. The first list is bought whole and is no change."""
    days = sorted(held)[1:]
    n = pd.Series([int(held[d]["new"].sum()) for d in days], index=days)
    return {"usual": r1(n.median(), 1), "half": [r1(n.quantile(q), 1) for q in (.25, .75)], "mean": r1(n.mean(), 1), "checks": len(n), "from": day(days[0]),
            "to": day(days[-1]), "each": [[day(d), int(v)] for d, v in n.items()]}


# ── a recovered index and its shares ─────────────────────────────────────────

def recovered(index: pd.Series, close: pd.DataFrame, members: Callable[[pd.Timestamp], Iterable[str]]) -> dict | None:
    """Each time the index had fallen DEEP % or more and was back at its old high: how many of 100 of the shares it held at that high were back at
    their own close of that day, and what the middle one had made. A share that is gone stands at its last price. `rows`: [day of the high, % it fell,
    the day it was back, of 100, % of the middle share]; `usual`: the middle of them; `most`: 8 times in 10."""
    index, px, rows = index.dropna(), close.ffill(), []
    top = index.cummax()
    for high, g in index.groupby(top):
        low = float(g.min() / high - 1) * 100
        later = index.index[index.index > g.index[-1]]
        if low > -DEEP or not len(later):
            continue                        # a small fall, or one the index has not come back from
        a, b = g.index[0], later[0]
        days = [on_or_before(px.index, d) for d in (a, b)]
        if days[0] is None:
            continue                        # the fall began before the prices do (row -1 was their last day)
        who = [s for s in members(a) if s in px.columns]
        moved = (px.loc[days[1], who] / px.loc[days[0], who] - 1).dropna() * 100
        if len(moved) >= HELD_THEN:
            rows.append([day(a), r1(low), day(b), r1((moved >= 0).mean() * 100), r1(moved.median())])
    if len(rows) < 10:
        return None
    back = [r[3] for r in rows]
    return {"rows": rows, "usual": r1(np.median(back)), "most": [r1(np.percentile(back, q)) for q in (10, 90)]}


# ── the years before the record ───────────────────────────────────────────────

def years_before(eq: pd.Series, index: pd.Series, broad: pd.Series, last: str) -> dict:
    """The curve to the end of the year `last`: months, whole years and all whole years together, beside the index; its deepest fall may end later."""
    eq = pd.concat([pd.Series([eq.iloc[0]], [index[index.index < eq.index[0].to_period("M").start_time].index[-1]]), eq]) if eq.index[0].day < 8 else eq
    beside, wide = on_days(index, eq.index), on_days(broad, eq.index)               # bought in a month's first days: that month counts whole
    upto = eq[:f"{last}-12-31"]
    own, i = (month_ends(s).pct_change().dropna() * 100 for s in (upto, beside[upto.index]))
    year = lambda s: s.groupby(s.index.year).last().pct_change().dropna() * 100     # noqa: E731
    y, yi = year(upto), year(beside[upto.index])
    whole = [t for t in y.index if t > eq.index[0].year]
    start = eq[:f"{whole[0] - 1}-12-31"].index[-1]
    all_ = lambda s: r1((s[upto.index[-1]] / s[start] - 1) * 100)                    # noqa: E731
    daily = upto.pct_change().std(ddof=0) / beside[upto.index].pct_change().std(ddof=0)
    fall = deepest(eq, index)
    return {"months": [[str(m), r1(own[m]), r1(i[m]), r1(own[m] - i[m])] for m in own.index],
            "years": [[str(t), r1(y[t]), r1(yi[t])] for t in whole], "four_years": [all_(eq), all_(beside), all_(wide)],
            "fall": {"a": fall["pct"], "b": fall["index_pct"], "from": fall["from"], "low": fall["low"], "back": fall["back"], "days": None}, "swing": r1(daily)}


def left_alone(held: dict[pd.Timestamp, pd.DataFrame], eq: pd.Series, close: pd.DataFrame, last: str) -> dict:
    """Each list bought and then left alone for a year, every share the same part and without costs, against the rule over the same year.
    januaries: the list of each January to the end of `last`; stretches: [years in which the rule was ahead, all of them]."""
    px, rows = close.ffill(), []
    for d in sorted(held):
        end = d + pd.DateOffset(years=1)
        if end > eq.index[-1]:
            break
        to = on_or_before(px.index, end)
        names = [s for s in held[d].index if s in px.columns]
        rows.append((d, float((px.loc[to, names] / px.loc[d, names]).mean() - 1) * 100, float(on_days(eq, pd.DatetimeIndex([to])).iloc[0] / on_days(eq, pd.DatetimeIndex([d])).iloc[0] - 1) * 100))
    january = [(d, a, b) for d, a, b in rows if d.month == 1 and d.day <= 7 and d.year <= int(last)]
    return {"januaries": [[d.year, r1(a), r1(b)] for d, a, b in january], "stretches": [sum(b > a for _, a, b in rows), len(rows)]}


def random_lists(fills: Sequence[pd.Timestamp], ends: Sequence[pd.Timestamp], new: Sequence[int], pools: Sequence[Sequence[str]], close: pd.DataFrame,
                 cost_bps: float, size: int = 20, lists: int = LISTS, seed: int = SEED) -> np.ndarray:
    """What `lists` lists drawn by chance made from each purchase to the next, a row a list: drawn from the shares that passed the same filters
    that evening, with as many changes as the rule made and its cost; a kept share must still pass."""
    rng, px = np.random.default_rng(seed), close.ffill()
    side, made, own, prev = cost_bps / 1e4 / SIDES, np.zeros((lists, len(fills))), None, []
    for k, (a, b) in enumerate(zip(fills, ends, strict=True)):
        names = [s for s in pools[k] if s in px.columns and px.at[a, s] > 0]
        at = px.columns.get_indexer(names)
        moved = np.nan_to_num(px.loc[b].to_numpy()[at] / px.loc[a].to_numpy()[at] - 1)
        n, order = len(names), rng.random((lists, len(names)))
        if own is None:
            kept = np.zeros((lists, n), bool)
            fresh = min(size, n)
        else:
            still = pd.Index(prev).get_indexer(names)       # where each of today's names stood in the lists of the check before
            was = np.where(still >= 0, own[:, np.maximum(still, 0)], False)
            keep = max(0, min(size, n) - int(new[k]))
            kept = was & (np.where(was, order, 2.0).argsort(1).argsort(1) < keep)
            fresh = None
        free = np.where(kept, 2.0, rng.random((lists, n))).argsort(1).argsort(1)
        need = (min(size, n) - kept.sum(1))[:, None]
        added = ~kept & (free < need)
        own, prev = kept | added, names
        bought = np.full(lists, fresh) if fresh is not None else added.sum(1)
        made[:, k] = (own * moved).sum(1) / size - side * (1 if fresh is not None else SIDES) * bought / size
    return made


def strip(name: str, kind: str, made: np.ndarray, rule_pct: float) -> tuple[list, list]:
    """([name, kind, the rule, 5, 25, 50, 75, 95 of 100 lists, lists below the rule of 100], the 1st to 99th of 100 lists), all in %."""
    total = (np.prod(1 + made, axis=1) - 1) * 100
    return ([name, kind, r1(rule_pct), *(r1(v) for v in np.percentile(total, [5, 25, 50, 75, 95])), r1((total < rule_pct).mean() * 100, 2)],
            [r1(v, 2) for v in np.percentile(total, range(1, 100))])


# ── the plan of an early evening, a missed check, a late one ──────────────────

def ranked_on(px: pd.DataFrame, snap: pd.DataFrame, industry: pd.Series, day: pd.Timestamp, high_pct: float) -> pd.DataFrame:
    """The ranking of a past close, with the columns the plan reads."""
    from src.engine.exit_watch import with_exit_average
    at = snap[snap["date"] == day].dropna(subset=["score"])
    close = px.loc[:day]
    out = pd.DataFrame({"Symbol": at["symbol"].astype(str), "Rank": at["score"].rank(ascending=False, method="first").astype(int)})
    out["CMP"] = close.ffill(limit=5).iloc[-1].reindex(out["Symbol"]).to_numpy()
    out["Above 50 EMA"], out["Near 52W High"] = at["above_ema"].to_numpy(), (at["pct_of_high"] >= high_pct).to_numpy()
    out["Industry"] = industry.reindex(out["Symbol"]).to_numpy()
    out["TV_Sector"] = out["Industry"]
    return with_exit_average(out.reset_index(drop=True), close)


def of_100(n: int, of: int) -> int | None:
    return None if not of else int(round(100 * n / of))


def how_plans_held(plans: Iterable[dict], final: dict) -> list[dict]:
    """`plans`: {check, before, out, in, line}; `final`: {check: (the shares that left, the ones that came in)}. A row for each number of evenings:
    of the shares shown leaving and coming in how many did, how often the whole plan was the final one, and who of the first in line came in."""
    p, rows = pd.DataFrame(list(plans)), []
    for before, g in p.groupby("before"):
        out, came = [(set(r.out), set(final[r.check][0])) for r in g.itertuples()], [(set(r.come), set(final[r.check][1])) for r in g.itertuples()]
        shown, did = sum(len(a) for a, _ in out), sum(len(a & b) for a, b in out)
        in_, in_did, left = sum(len(a) for a, _ in came), sum(len(a & b) for a, b in came), sum(len(b) for _, b in out)
        line = [(s in final[r.check][1]) for r in g.itertuples() for s in r.line]
        rows.append({"before": int(before), "checks": len(g), "whole": sum(a == b and c == d for (a, b), (c, d) in zip(out, came, strict=True)),
                     "out": [did, shown, of_100(did, shown)], "in": [in_did, in_, of_100(in_did, in_)], "unseen": of_100(left - did, left),
                     "line": [sum(line), len(line), of_100(sum(line), len(line))]})
    return rows


def what_room_meant(seen: pd.DataFrame) -> list[dict]:
    """`seen`: a row a held share and evening: before, room (% it can fall before the nearer price line; below 0: past one), past (past any
    line), left. How many of 100 left at the check, by room, and how many of the ones already past a line."""
    rows = []
    for before, g in seen.groupby("before"):
        inside = g[~g["past"]]
        room = [inside[(inside["room"] >= a) & (inside["room"] < b)]["left"] for a, b in ROOMS]
        past = g[g["past"]]["left"]
        rows.append({"before": int(before), "room": [[int(x.sum()), len(x), of_100(int(x.sum()), len(x))] for x in room],
                     "past": [int(past.sum()), len(past), of_100(int(past.sum()), len(past))]})
    return rows


def _turnover(new: pd.Series, old: pd.Series) -> float:
    return float(new.sub(old, fill_value=0.0).abs().sum())


def _grown(weight: pd.Series, a: pd.Series, b: pd.Series) -> tuple[pd.Series, float]:
    """(the parts after the move from the closes `a` to `b`, the whole after it): what is not in shares lies in cash."""
    up = weight * (b.reindex(weight.index) / a.reindex(weight.index)).fillna(1.0)
    whole = float(up.sum() + 1 - weight.sum())
    return up / whole, whole


def one_missed(held: dict[pd.Timestamp, pd.DataFrame], close: pd.DataFrame, last: pd.Timestamp, cost_bps: float) -> dict:
    """Each check left out once and taken up again at the next: the list of before held a month longer, against the one the rule bought. Both pay
    their trades at both checks. Lists and parts are the engine's."""
    px, side, days, gap = close.ffill(), cost_bps / 1e4 / SIDES, sorted(held), []
    parts = {d: held[d]["weight"].groupby(level=0).sum() for d in days}
    for before, a, b in zip(days, days[1:], days[2:]):
        if b > last:
            break
        old, _ = _grown(parts[before], px.loc[before], px.loc[a])
        kept, made_old = _grown(old, px.loc[a], px.loc[b])
        grown, made_new = _grown(parts[a], px.loc[a], px.loc[b])
        missed = made_old * (1 - side * _turnover(parts[b], kept))
        acted = (1 - side * _turnover(parts[a], old)) * made_new * (1 - side * _turnover(parts[b], grown))
        gap.append((missed / acted - 1) * 100)
    g = np.array(gap)
    return {"checks": len(g), "worse": int((g < 0).sum()), "mean_pct": r1(g.mean()), "error": r1(g.std(ddof=0) / len(g) ** .5), "nine_in_ten": [r1(v) for v in np.percentile(g, [5, 95])]}


def _by_day(px: pd.DataFrame, buys: Sequence[tuple[int, pd.Series]], end: int, side: float) -> pd.Series:
    """What the lists were worth day by day, each bought at the close of its row in `px`, after the cost of its trades."""
    value, old, rows = 1.0, pd.Series(dtype=float), []
    for (i, w), j in zip(buys, [*(i for i, _ in buys[1:]), end], strict=True):
        value *= 1 - side * _turnover(w, old)
        at = px.iloc[i:j + 1].reindex(columns=w.index)
        up = (at / at.iloc[0]).fillna(1.0)
        line = up @ w + 1 - w.sum()
        rows.append(value * line.iloc[:-1] if j < end else value * line)
        old = up.iloc[-1] * w / line.iloc[-1]
        value *= float(line.iloc[-1])
    return pd.concat(rows)


def always_late(held: dict[pd.Timestamp, pd.DataFrame], close: pd.DataFrame, last: pd.Timestamp, cost_bps: float, late: Sequence[int] = (1, 5, 10)) -> dict:
    """The engine's lists and parts bought so many sessions later at every check: points a year against buying on the day, and the range that
    chance alone leaves (90 of 100), from the difference of each month."""
    px, side = close.ffill(), cost_bps / 1e4 / SIDES
    end = px.index.get_loc(last)
    buys = [(px.index.get_loc(d), held[d]["weight"].groupby(level=0).sum()) for d in sorted(held) if d < last]
    line = {n: _by_day(px, [(i + n, w) for i, w in buys if i + n < end], end, side) for n in (0, *late)}
    start = px.index[buys[0][0] + max(late)]
    years = (last - start).days / 365.25
    a_year = lambda s: ((s.iloc[-1] / s[start]) ** (1 / years) - 1) * 100       # noqa: E731
    out = {}
    for n in late:
        gap = np.log(line[n][start:]).diff() - np.log(line[0][start:]).diff()
        g = gap.dropna().groupby(gap.dropna().index.to_period("M")).sum()
        err = 1.645 * g.std(ddof=0) / len(g) ** .5
        out[str(n)] = {"points": r1(a_year(line[n]) - a_year(line[0])), "range": [r1(1200 * (g.mean() + s * err)) for s in (-1, 1)], "months_behind": int((g < 0).sum()), "months": len(g)}
    return {"on_the_day_a_year_pct": r1(a_year(line[0])), "from": day(start), "late": out}
