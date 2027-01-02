"""What is counted of a run only when a reader opens its fold (S434, items 5 to 9): each takes runs of its own, or is too much to send with every result.

    costs(p, test, level, end)       the same rules with every sale and its purchase at 0.3, 0.6 and 1.0% together
    ends(yours, other)               the cost at which a lead is gone
    trades(p, test, level, end)      every purchase with its sale, for the list and the file
    sectors(p, test, level, end)     in which sectors the money was, and how much lay in cash, month by month
    days(p, test, level, end)        the same rules on five buying days of the month

What a fold needs is counted for the reader's rules and for today's rule by the same function; src/newlook/own_test.py runs both and keeps the answer. How each
figure was checked a second time: docs/archive/S434_OWN_TEST_STATISTICS.md.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src.engine import early_history as eh
from src.engine.metrics import max_drawdown
from src.engine.owntest import account as ac
from src.engine.owntest.counts import sig
from src.engine.owntest.results import a_year, a_year_months, beside, monthly, pct

COSTS = (0.003, 0.006, 0.010)       # a sale and its purchase together
DAYS = (0, 3, 6, 9, 12)             # trading days before the month's last: the five the page averages its changes over
DEAREST = 0.05                      # the most a reader can set
JOIN = eh.JOIN.strftime("%Y-%m")      # from this month the cost a reader sets acts; before it those of the time do
LEVEL = 1e-4                        # a gap of less than a hundredth of a point a year is none
SHOWN = 5                           # the sectors with a strip of their own in the picture; the others share one
DAY_0 = pd.Timestamp("1990-01-01")  # the days of a list of trades are counted from here


# ── what each trade costs ─────────────────────────────────────────────────────

def costs(p, test, level: pd.Series, end=None, beat=None) -> dict:
    """{since: the first month counted or None for all of them, y: % a year at each of COSTS, ix: the index, g: the log growth a year behind each y and ix,
    sales: a year, moved: how many times a year the whole money was sold and bought again}.

    With the costs of the time before 2010 on, the cost a reader sets acts only from January 2010: then only those months count, and a run that holds fewer than
    twelve of them has no answer ({"none": True}). A fee a sale or a broker's part is put aside, for the cost named here takes its place."""
    r, y, g, x = test.rules, [], [], None
    for k, c in enumerate(COSTS):
        a = ac.run(p, replace(r, cost=c, fee=0.0), end=end, tax=False, beat=None if beat is None else lambda part, k=k: beat((k + part) / len(COSTS)))
        m = monthly(a.line)
        late = r.early_costs and str(m.index[0]) < JOIN
        if late:
            m = m[JOIN:]
        if len(m) < 12:
            return {"none": True}
        if x is None:
            ix = beside(level, a.line)
            x = monthly(ix)[m.index[0]:]
            sold = sum(t.sold is not None and (not late or p.dates[t.sold].strftime("%Y-%m") >= JOIN) for t in a.trades)
            out = dict(since=JOIN if late else None, ix=pct(a_year_months(x) if late else a_year(ix)), sales=pct(12 * sold / len(m), 1))
        y.append(pct(a_year_months(m) if late else a_year(a.line)))
        g.append(round(12 * float(m.mean()), 7))
    # what a dearer trade took, over how much dearer it was: this holds for the sales between two reviews as well, which no review counts
    return out | dict(y=y, g=[*g, round(12 * float(x.mean()), 7)], moved=None if r.thin else pct((g[0] - g[-1]) / (COSTS[-1] - COSTS[0]), 1))


def ends(yours: list[float], other: list[float]) -> list:
    """At which cost a lead changes hands: ["ends", %], ["starts", %], or ["ahead"], ["behind"], ["level"] when it does not up to DEAREST.

    `yours`, `other`: the log growth a year at each of COSTS. What a deal costs comes off as a part, so the gap between the two is all but straight in the cost: the line
    through the cheapest and the dearest run is right to a hundredth of a point a year up to DEAREST."""
    gap = np.subtract(yours, other)
    if np.abs(gap).max() < LEVEL:
        return ["level"]
    first = "level" if abs(gap[0]) < LEVEL else "ahead" if gap[0] > 0 else "behind"
    slope = (gap[-1] - gap[0]) / (COSTS[-1] - COSTS[0])
    turn = COSTS[0] - gap[0] / slope if gap[0] * slope < 0 else np.inf
    if first == "level" or turn > DEAREST:
        return [first]
    return ["ends" if first == "ahead" else "starts", pct(100 * turn, 2)]


# ── every trade ───────────────────────────────────────────────────────────────

def trades(p, test, level=None, end=None, beat=None) -> dict:
    """Every purchase of a run with its sale (`listed`). The tax touches no trade, so it is left out."""
    return listed(p, test.rules, ac.run(p, test.rules, end=end, tax=False, beat=beat))


def listed(p, r, a: ac.Account) -> dict:
    """The trades of a run, short, for 1,500 of them travel at once: {codes: the shares, why: the reasons for a sale (account.WHY), rule: the numbers those reasons name,
    rows: the newest purchase first, each [share, bought, sold, result %, place when bought, reason, place when sold, part of the account when bought %, price paid, price got,
    sessions the purchase waited, sessions the sale waited]}. share and reason are places in their lists, days are counted from DAY_0; of a share still held `sold` is 0, its
    result that of the last day and its price none. The results are those of results.single_sales: from price to price, before costs and tax."""
    lag, codes = p.lag(r), sorted({str(p.cols[x.share]) for x in a.trades})
    at, why = {c: i for i, c in enumerate(codes)}, [k for k in ac.WHY if any(x.why == k for x in a.trades if x.sold is not None)]
    when = lambda t: (p.dates[t] - DAY_0).days
    rows = []
    for x in sorted(a.trades, key=lambda x: (-x.bought, x.place)):
        over = x.sold is not None
        rows.append([at[str(p.cols[x.share])], when(x.bought), when(x.sold) if over else 0, pct(100 * x.result, 2), x.place, why.index(x.why) if over else 0, x.sold_place or 0, pct(100 * x.size, 2),
                     sig(x.paid, 6), sig(x.price, 6) if over else None, max(x.bought - x.asked - lag, 0), max(x.sold - x.sale_asked - lag, 0) if over else 0])
    return dict(codes=codes, why=why, rows=rows, rule=dict(place=r.place, far=pct(100 * r.keep_far, 1) if r.keep_far else None, average=r.keep_average))


# ── where the money was ───────────────────────────────────────────────────────

def sectors(p, test, level=None, end=None, beat=None) -> dict:
    """In which sectors the money of a run was (`lay`). The tax comes off the whole account, so it moves no part of it and is left out."""
    return lay(p, ac.run(p, test.rules, end=end, tax=False, beat=beat, books=True))


def lay(p, a: ac.Account) -> dict:
    """The money of a run by where it was, on an average trading day, in % of the account with its cash:
    {first: the first month counted, as in results.monthly, cash: [all days, the most in a month, that month, every month], rows: the same of each of the SHOWN largest sectors with its name before it,
    more: the other sectors without their months, rest: those together, every month, years: [year, cash, the largest sector, its part, its months]}.

    A share is in the sector that the limit for one sector counts it in (Panel.sector_map) on the day the book was made; those without one stand together as
    "Unlabelled". Between two books only the prices move."""
    days, first = a.cash.index, int(p.dates.searchsorted(a.cash.index[0]))
    ends, cols, w = [*(b[0] for b in a.books[1:]), first + len(days)], {}, np.zeros((len(days), 0))
    for (t, units, *_), end in zip(a.books, ends, strict=True):
        label = p.sector_map(p.dates[t])
        for j, part in units.items():
            k = cols.setdefault(label[str(p.cols[j])].split(" · ")[0], len(cols))
            if k == w.shape[1]:
                w = np.column_stack([w, np.zeros(len(days))])
            w[t - first:end - first, k] += part * p.ff[t:end, j]
    whole, cash = w.sum(axis=1), a.cash.to_numpy()
    w *= np.divide(1.0 - cash, whole, out=np.zeros(len(days)), where=whole > 0)[:, None]
    by = pd.DataFrame(100 * np.column_stack([cash, w]), index=days, columns=["", *cols])
    mean, month = by.mean(), by.groupby(days.strftime("%Y-%m")).mean().loc[monthly(a.line).index.astype(str)]
    inside = by[days.strftime("%Y-%m") >= month.index[0]]           # the day the run begins on is the end of a month that is not counted
    year = inside.groupby(inside.index.year).mean()
    told = lambda c: [pct(mean[c], 1), pct(month[c].max(), 0), str(month[c].idxmax())]
    whole_pct = lambda v: [round(float(x)) for x in v]
    large = sorted(cols, key=lambda c: (-mean[c], c))
    rows = []
    for y, v in year.iterrows():
        top = max(large, key=v.get, default=None)
        rows.append([int(y), pct(v[""], 1), *((top, pct(v[top], 1)) if top and v[top] > 0 else (None, 0.0))])
    return dict(first=str(month.index[0]), cash=[*told(""), whole_pct(month[""])], rows=[[c, *told(c), whole_pct(month[c])] for c in large[:SHOWN]], more=[[c, *told(c)] for c in large[SHOWN:]],
                rest=whole_pct(month[large[SHOWN:]].sum(axis=1)), years=rows)


# ── other buying days ─────────────────────────────────────────────────────────

def days(p, test, level: pd.Series, end=None, beat=None) -> dict:
    """{y: % a year on each of DAYS, fall: the deepest fall on each, ix: the index over the days of the first}.

    Five whole runs that differ in nothing but the day: one past five times, not five pasts. A day the reader set is put aside. Rules that look every few
    trading days have no day of the month, and under twelve months a yearly figure says nothing: {"none": "day" or "short"}."""
    r, y, fall, ix = test.rules, [], [], None
    if r.every_days:
        return {"none": "day"}
    for k, back in enumerate(DAYS):
        a = ac.run(p, replace(r, day_back=back, day_of_month=0), end=end, tax=False, beat=None if beat is None else lambda part, k=k: beat((k + part) / len(DAYS)))
        if len(monthly(a.line)) < 12:
            return {"none": "short"}
        ix = pct(a_year(beside(level, a.line))) if ix is None else ix
        y.append(pct(a_year(a.line)))
        fall.append(pct(100 * max_drawdown(a.line)))
    return dict(y=y, fall=fall, ix=ix)


# ── what stands between the two ───────────────────────────────────────────────

def between(want: str, yours: dict | None, live: dict) -> dict:
    """What a fold says of both runs together, and of today's rule in short where only the reader's run is drawn."""
    if want == "costs" and not live.get("none") and not (yours or {}).get("none"):
        mine = yours or live
        return {"end": {"live": ends(mine["g"][:-1], live["g"][:-1]) if yours else None, "ix": ends(mine["g"][:-1], [mine["g"][-1]] * len(COSTS))}}
    if want == "sectors" and yours:
        return {"live": dict(cash=live["cash"][:3], all={r[0]: r[1] for r in (*live["rows"], *live["more"])}, years=[r[:2] for r in live["years"]])}
    return {}
