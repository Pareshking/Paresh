#!/usr/bin/env python3
"""Every figure the Backtest page shows without a reader's own test, in one file (S388).

    python scripts/run_backtest_page_studies.py changes studies/changes.jsonl     # about 17 minutes
    python scripts/run_backtest_page_studies.py luck studies/luck.jsonl           # about 18 minutes
    python scripts/build_backtest_page_figures.py --studies studies --out data/backtest_page.json [--to 2026-11-30]

All of it comes from the engine of a reader's own test (src/engine/owntest), on the prices that test reads: no figure is typed here. What the
page tells that this engine cannot run stands under `left_out` with the reason, and its place in the file is null.

Keys (the drawing's own, so its scripts read this file as it stands): w, line, tax, depth, years, months, me, ixme, near, starts, roll,
lead, leadb, nine (growth and falls); ord, groups, places, sell, buys, lists, case, names (trades); chg, steps, sets, costs, locked, luck
(tries); F (the index and what is the same under both sets of rules), R (one set of rules: jan, old), J (the January rules alone).
Beside them: about (when, by which state of the code, on which prices; `inputs` tells the next count which of them are others by then), own (what a reader's own test stands next to), sizes, on_past_prices (the fall of another list, which the Guide and the Dashboard tell), expect, left_out.
"""
from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.engine.owntest import files  # noqa: E402
from scripts.backtest_page_month import counted_with  # noqa: E402
from scripts.backtest_page_names import names as company_names  # noqa: E402
from scripts.run_backtest_page_studies import DAYS  # noqa: E402
from src.engine.owntest import account as ac  # noqa: E402
from src.engine.owntest import changes as ch  # noqa: E402
from src.engine.owntest import counts as ct  # noqa: E402
from src.engine.owntest import results as rs  # noqa: E402
from src.engine.owntest import settings as st  # noqa: E402
from src.engine.owntest.settings import FIRST_BOOK  # noqa: E402
from src.loaders import index_total_return  # noqa: E402

BOTH = {"jan": "live", "old": "december"}
# Each from the index's own high to its own low, by the closes of data/benchmarks.csv (tests/test_s415_second_look.py counts them again).
FALLS = (("Tech crash", "2000-02-21", "2001-09-21"), ("May and June 2006", "2006-05-10", "2006-06-14"), ("World crisis", "2008-01-04", "2009-03-09"),
         ("2011", "2010-11-09", "2011-12-20"), ("2015 to 2016", "2015-03-03", "2016-02-25"), ("2018", "2018-08-31", "2018-10-26"),
         ("Covid", "2020-01-17", "2020-03-23"), ("2022", "2021-10-18", "2022-06-20"), ("2024 to 2025", "2024-09-26", "2025-02-28"))
SOLD_BY = {"place": "below 90th place", "high": "20% below high", "both": "both", "average": "below 200-day", "list": "left the list"}
OTHER = "another reason"
SHOWN = ["", *SOLD_BY.values(), OTHER]
COSTS = (0.1, 0.3, 0.5, 1.0)
LOCKED = (("any", "trade anyway"), ("close", "wait, locked at the close"), ("day", "wait, locked all day"))
SIZES = (50_000, 100_000, 500_000)
TEN_FROM = "6"                          # the end of December 1999, six months after the first book
CRORE_ORDER = 0.05                      # one purchase of twenty, of an account of a crore
PAGE_BEFORE = 24.6                      # what the page said until December 2026 for the rules since the end of 2009 (its own stored run)
M30 = ("nifty200_momentum_30", "2020-08-25")    # NSE's index of thirty strong shares, and the day it was launched
# docs/archive/S386_ODDS: written on 31 December 2026 and never changed; the next forecast stands under it with its own date.
EXPECT = {"made": "2026-12-31", "list": "nifty_500", "after_tax": True, "years": [1, 3, 5, 10],
          "jan": [[60, 60], [61, 65], [65, 69], [68, 75]], "none_left": [50, 46, 44, 40], "all_stays": [72, 86, 92, 98],
          "old": [[57, 59], [58, 62], [59, 64], [60, 68]], "jan_ahead_of_old": [55, 63, 67, 72], "middle_year": [[12, 13], [9, 10]],
          "loses_in_ten": 3, "ten_behind_in_ten": 2, "down_40_within_ten_years": [[6, 7], [5, 6]], "source": "docs/archive/S386_ODDS/page_text.md"}
LEFT_OUT = {
    "J.div": "the rules with dividends: no file the site reads holds every dividend since 2010 (the exchange's daily packs miss most of 2011 to 2018)",
    "F.fund": "an index fund beside the rules: no job keeps a fund's daily value",
    "R.old.wider": "the older rules on the 750 shares beside lists drawn by chance: the Portfolio page counts that on its record's own days",
    "J.vote.t5": "the best of the 2,003 sets of rules of 24 December by luck alone: those sets were not run in this engine",
}
r1, four = ct.r1, ct.four              # r1: the figure as the page shows it, where a count asks which side of a line it stands; four: as it is sent


class Runs:
    """The runs, each made once."""

    def __init__(self, p, to: int, end):
        self.p, self.to, self.end, self.kept = p, to, end, {}

    def rules(self, preset: str = "live", **changes) -> st.Rules:
        return st.make({**({"to": str(self.to)} if self.end is None else {}), **changes}, preset).rules

    def go(self, preset: str = "live", panel=None, **changes) -> ac.Account:
        key = (preset, *sorted(changes.items()))
        if panel is not None:
            return ac.run(panel, self.rules(preset, **changes), end=self.end, tax=False)
        if key not in self.kept:
            self.kept[key] = ac.run(self.p, self.rules(preset, **changes), end=self.end, books=preset == "live" and not changes)
        return self.kept[key]


def weekly(line: pd.Series) -> pd.Series:
    return (100 * line / line.iloc[0]).resample("W-FRI").last().dropna()


def weekly_depth(line: pd.Series) -> list[float]:
    return [four(v) for v in rs.below(line).resample("W-FRI").min().dropna()]


def move(line: pd.Series, a: str, b: str) -> float:
    return four(100 * (line.asof(pd.Timestamp(b)) / line.asof(pd.Timestamp(a)) - 1))


# ── growth, falls, years ──────────────────────────────────────────────────────

def growth(runs: Runs, level: pd.Series, broad: pd.Series) -> tuple[dict, dict, dict]:
    """(the page's series, F, R)."""
    o, f = {}, {}
    a = {k: runs.go(s) for k, s in BOTH.items()}
    line = {k: v.line for k, v in a.items()}
    ix = rs.beside(level, line["jan"])
    last = rs.day(ix.index[-1])
    w = {**{k: weekly(v) for k, v in line.items()}, "ix": weekly(ix)}
    weeks = [min(rs.day(d), last) for d in w["ix"].index]
    tax = {k: weekly(v.taxed) for k, v in a.items()}
    m = {**{k: 100 * (np.exp(rs.monthly(v)) - 1) for k, v in line.items()}, "ix": 100 * (np.exp(rs.monthly(ix)) - 1)}
    names = [str(q) for q in m["ix"].index]
    depth = {k: weekly_depth(v) for k, v in {**line, "ix": ix}.items()}
    six = lambda v: [ct.sig(q, 6) for q in v]
    o["w"], o["line"] = weeks, [six(w[k]) for k in ("jan", "old", "ix")]
    o["tax"] = [six(tax["jan"]), six(tax["old"]), six(100 * rs.index_after_tax(w["ix"].to_numpy() / 100))]
    o["depth"] = [depth[k] for k in ("jan", "old", "ix")]
    ends = {k: 100 * np.r_[1, np.cumprod(1 + v.to_numpy() / 100)] for k, v in m.items()}
    o["years"] = []
    for y in sorted({q[:4] for q in names}):
        i = [k for k, q in enumerate(names) if q[:4] == y]
        gain = {k: 100 * (v[i[-1] + 1] / v[i[0]] - 1) for k, v in ends.items()}
        before = broad[:f"{int(y) - 1}-12-31"]
        o["years"].append([int(y), len(i), four(gain["jan"]), four(gain["old"]), four(gain["ix"]), int(gain["jan"] < gain["ix"]), four(gain["jan"] - gain["ix"]),
                           four(100 * (broad[:min(f"{y}-12-31", last)].iloc[-1] / before.iloc[-1] - 1)) if len(before) else None, four(gain["old"] - gain["ix"])])
    o["months"] = [[q, *(four(m[k].iloc[i]) for k in ("jan", "old", "ix"))] for i, q in enumerate(names)]
    o["me"], o["ixme"] = [rs.day(ix.index[0]), *names], six(ends["ix"])
    record, near = ct.index_record(m["ix"].to_numpy() / 100)
    o["near"] = [[q, d, int(n)] for q, d, n in zip(names, record, near, strict=True)]
    tens = {k: runs.go(s, **{"from": "126"}) for k, s in BOTH.items()}
    r = {k: ct.facts(names, m[k], m["ix"], weeks, o["line"][i], o["tax"][i], depth[k], o["line"][2], depth["ix"], near, [rs.fall(line[k]), rs.fall(tens[k].line)], last)
         for i, k in enumerate(BOTH)}
    five = np.array(ends["ix"])
    o["starts"] = [[q, ct.months_until_above(five, i), r["jan"]["five"][i][1]] for i, q in enumerate(["1999-06", *names[:-1]])]
    o["roll"] = {"ends": names[11:], "n500": [four(100 * (five[i] / five[i - 12] - 1)) for i in range(12, len(five))]}
    lead = {k: w[k].to_numpy() / w["ix"].to_numpy() * 100 for k in BOTH}
    o["lead"] = [six(lead[k]) for k in BOTH]
    o["leadb"] = [[four(v) for v in rs.below(pd.Series(lead[k]))] for k in BOTH]
    o["nine"] = [[n, a_, b_, move(line["jan"], a_, b_), move(ix, a_, b_)] for n, a_, b_ in FALLS]
    for k in BOTH:
        r[k]["pairs"][0] = [four(rs.a_year(line[k])), four(rs.a_year(ix))]          # by its days, as a reader's own test counts it: one figure in both places
        r[k]["tax"], r[k]["tax10"] = four(rs.a_year(a[k].taxed)), four(rs.a_year(tens[k].taxed))
        r[k]["deeptax"] = -rs.fall(a[k].taxed)["pct"]
        r[k]["orders"] = 2 * round(sum(t.sold is not None for t in a[k].trades) / _years(line[k]))
    ten = rs.beside(level, tens["jan"].line)
    f["last"], f["ix30"] = last, four(np.prod(np.sort(1 + m["ix"].to_numpy() / 100)[:-30]))
    own = rs.fall(ix)
    f["ixfall"] = {"pct": -own["pct"], "own": [q[:4] for q in ct.falls(depth["ix"], o["line"][2], weeks, last)]}
    since = rs.fall(ix["2010-01-01":])
    f["ix10"] = [-since["pct"], since["low"]]
    f["ixlakh"] = [four(o["line"][2][-1] / 100), four(o["tax"][2][-1] / 100)]
    f["ixtax"] = [four(100 * (float(rs.index_after_tax(s.iloc[-1] / s.iloc[0])) ** (1 / _years(s)) - 1)) for s in (ix, ten)]
    f["ix"] = {"a_year": [four(rs.a_year(ix)), four(rs.a_year(ten))], "with_dividends": _with_dividends(ix, ten), "fall": own}
    return o, f, {"r": r, "a": a, "tens": tens, "line": line, "months": m, "names": names, "level": level}


def _years(s: pd.Series) -> float:
    return (s.index[-1] - s.index[0]).days / 365.25


def _with_dividends(*lines) -> list:
    out = []
    for s in lines:
        x = index_total_return.over("nifty_500", s.index[0], s.index[-1])
        out.append(None if x is None else four(rs.a_year(rs.beside(x, s))))
    return out


# ── the trades ────────────────────────────────────────────────────────────────

def points(p, a: ac.Account) -> dict[int, float]:
    """What each purchase added to the whole book, in points of its log growth: {its number in a.trades: points}."""
    last, stops = int(p.dates.searchsorted(a.line.index[-1])), {}
    for i, b in enumerate(a.books):
        stops[b[0]] = i                 # two entries of one day: the later one stands
    order = sorted(stops)
    by: dict[int, list[tuple[int, int, int]]] = {}
    for n, x in enumerate(a.trades):
        by.setdefault(x.share, []).append((x.bought, last + 1 if x.sold is None else x.sold, n))
    out = dict.fromkeys(range(len(a.trades)), 0.0)
    for t, e in zip(order, [*order[1:], last], strict=True):
        _, units, cash, _, _ = a.books[stops[t]]
        if not units or e <= t:
            continue
        js = np.fromiter(units, int, len(units))
        value = p.ff[t:e + 1][:, js] * np.array([units[j] for j in js])
        got = (np.diff(value, axis=0) / (cash + value[:-1].sum(1))[:, None]).sum(0)
        for j, x in zip(js, got, strict=True):
            n = next(n for b, s, n in reversed(by[int(j)]) if b <= t < s)
            out[n] += 100 * float(x)
    return out


def _a_month_later(p, x: ac.Trade, last: int) -> float | None:
    """The share's price a month after its sale, by the rule of results.moves_after: None when that day is not here yet, or the share no longer trades."""
    if x.sold is None or rs.moves_after(p, last, x.sold, (x.share,), rs.AFTER[0], trades=True) is None:
        return None
    return float(p.ff[x.sold + rs.AFTER[0], x.share])


def trades(p, r: st.Rules, a: ac.Account, level: pd.Series, end=None) -> tuple[dict, dict]:
    """(the page's tables of the trades, what J tells of them)."""
    give, last = points(p, a), int(p.dates.searchsorted(a.line.index[-1]))
    at, _, days = p.days(r, end)
    row_of = {int(i): k for k, i in enumerate(at)}
    caps = np.where(p.members(at, days), p.company_value(at), np.nan)       # its place among the list's own companies that day
    sales = {(s["share"], s["sold"]): s for s in rs.after_sales(p, a, level)}
    rows = []
    for n, x in enumerate(a.trades):
        value = caps[row_of[x.asked]]
        own = 1 + int((value > value[x.share]).sum()) if np.isfinite(value[x.share]) else None
        rows.append(dict(n=n, share=str(p.cols[x.share]), sector=p.sector_map(p.dates[x.asked]).get(p.cols[x.share], "Other"), size=_size(own),
                         bought=rs.day(p.dates[x.bought]), sold=None if x.sold is None else rs.day(p.dates[x.sold]), result=100 * x.result, place=x.place, below=100 * x.below_high,
                         rule="" if x.sold is None else SOLD_BY.get(x.why, OTHER), weight=100 * x.size, points=give[n], days=(p.dates[last if x.sold is None else x.sold] - p.dates[x.bought]).days,
                         late=(max(x.bought - x.asked - 1, 0), 0 if x.sold is None else max(x.sold - x.sale_asked - 1, 0)), waited_for=x.waited_for, instead=[str(p.cols[j]) for j in x.instead],
                         row=x.sold, asked=rs.day(p.dates[x.asked]), paid=x.paid, price=None if x.sold is None else x.price, later=_a_month_later(p, x, last)))
    sold = [x for x in rows if x["sold"]]
    o = {"groups": {
        "size": ct.group([x for x in sold if x["size"]], lambda x: x["size"]), "sector": ct.group(sold, lambda x: x["sector"]),
        "distance_from_52_week_high": ct.group(sold, lambda x: next((f"{b} to {b + 5}% below" for b in (0, 5, 10) if x["below"] > -b - 5), "15 to 20% below")),
        "place": ct.group(sold, lambda x: "1 to 5" if x["place"] <= 5 else "6 to 10" if x["place"] <= 10 else "11 and below"), "rule_that_sold": ct.group(sold, lambda x: x["rule"])}}
    o["places"] = [[k, sum(x["place"] == k for x in sold), sum(x["place"] == k and x["result"] >= 100 for x in sold)] for k in range(1, 25)]
    paired = [(x["sold"][:7], *(sales[x["share"], x["sold"]][k][2] for k in ("after", "instead", "index"))) for x in sold]
    paired = [q for q in paired if q[1] is not None and q[2] is not None]
    middle = "2013-03"
    o["sell"] = []
    for name, part in (("July 1999 to February 2013", [q for q in paired if q[0] < middle]), (f"March 2013 to {pd.Timestamp(a.line.index[-1]):%B %Y}", [q for q in paired if q[0] >= middle])):
        o["sell"].append([name, len(part), *ct.gap_by_month(part)])
    held = _month_ends(p, a)
    codes = sorted({x["share"] for x in rows} | {c for h in held for c, _ in h[2]} | {c for x in rows for c in x["instead"]})
    number = {c: i for i, c in enumerate(codes)}
    seen = [(x["share"], x["sold"] or held[-1][0]) for x in rows] + [(c, x["sold"]) for x in sold for c in x["instead"]] + [(c, h[0]) for h in held for c, _ in h[2]]
    names = company_names(dict(sorted(seen, key=lambda q: q[1])))          # the last day of each stands
    o["names"] = [names.get(c, c) for c in codes]
    o["codes"] = codes
    month = lambda x, k: None if not x["sold"] else (lambda v: None if v is None else four(v))(sales[x["share"], x["sold"]][k][0])     # one month after, as the page says
    o["buys"] = [[number[x["share"]], x["bought"], x["sold"] or "", four(x["result"]), x["place"], SHOWN.index(x["rule"]), four(x["weight"]), four(x["points"]), x["days"],
                  month(x, "after"), month(x, "instead"), [number[c] for c in x["instead"]], x["sector"], x["size"],
                  x["asked"], *(None if v is None else four(v) for v in (x["paid"], x["price"], x["later"]))] for x in sorted(rows, key=lambda x: x["result"])]
    o["lists"] = [[d, four(cash), [[number[c], four(w)] for c, w in who]] for d, cash, who in held]
    late = sorted([("sale", x, x["late"][1]) for x in sold if x["late"][1]] + [("purchase", x, x["late"][0]) for x in rows if x["waited_for"] == "limit"], key=lambda z: -z[2])
    o["case"] = [[k, names.get(x["share"], x["share"]), x["bought"], x["sold"], n, four(x["result"])] for kind, many in (("sale", 5), ("purchase", 3)) for k, x, n in [z for z in late if z[0] == kind][:many]]
    o["ord"] = _orders(rows, a, level)
    return o, _of_trades(p, a, rows, sold, late, held, o["ord"])


def _size(rank: int | None) -> str:
    return "" if rank is None else "largest 100" if rank <= 100 else "next 150" if rank <= 250 else "rest"


def _month_ends(p, a: ac.Account) -> list[tuple[str, float, list]]:
    """What the test held at each month end: (day, money %, [(share, % of the account)], the largest first)."""
    last, rows = int(p.dates.searchsorted(a.line.index[-1])), np.array([b[0] for b in a.books])
    ends = pd.Series(np.arange(len(p.dates)), p.dates).groupby(p.dates.to_period("M")).last()
    out = []
    for t in (int(v) for v in ends):
        i = int(np.searchsorted(rows, t, "right")) - 1
        if i < 0 or t > last:
            continue
        _, units, cash, _, _ = a.books[i]
        worth = {str(p.cols[j]): u * p.ff[t, j] for j, u in units.items()}
        total = cash + sum(worth.values())
        out.append((rs.day(p.dates[t]), 100 * cash / total, [(c, 100 * v / total) for c, v in sorted(worth.items(), key=lambda z: -z[1])]))
    return out


def _orders(rows: list[dict], a: ac.Account, level: pd.Series) -> list[list]:
    """[month, orders, purchases, sales, the rules %, the index %]: by the month they were filled in."""
    m, x = (100 * (np.exp(rs.monthly(s)) - 1) for s in (a.line, rs.beside(level, a.line)))
    names = [str(a.line.index[0])[:7], *map(str, m.index)]
    out = []
    for i, q in enumerate(names):
        b, s = sum(r["bought"][:7] == q for r in rows), sum(bool(r["sold"]) and r["sold"][:7] == q for r in rows)
        out.append([q, b + s, b, s, *((None, None) if not i else (four(m.iloc[i - 1]), four(x.iloc[i - 1])))])
    return out


def _of_trades(p, a: ac.Account, rows, sold, late, held, orders) -> dict:
    j: dict = {}
    res = np.array([x["result"] for x in sold])
    pts = np.sort([x["points"] for x in rows])[::-1]
    j["buys"] = {"n": len(sold), "held": len(rows) - len(sold), "won": int((res > 0).sum()), "mid": four(np.median(res)), "dbl": int((res >= 100).sum()), "lost20": int((res <= -20).sum()),
                 "win": four(res[res > 0].mean()), "loss": four(res[res <= 0].mean()), "days": int(np.median([x["days"] for x in sold])), "tenth": round(100 * pts[:len(pts) // 10].sum() / pts.sum())}
    by = {k: sum(x["rule"] == v for x in sold) for k, v in SOLD_BY.items()}
    j["by"] = {"place alone": by["place"], "20% below the high": by["high"], "both": by["both"], "200-day average": by["average"], "left the index": by["list"], "all": len(sold)}
    kept = [len({c for c, _ in x[2]} & {c for c, _ in y[2]}) for x, y in zip(held, held[1:]) if y[0][5:7] in ("03", "09")]
    j["even"] = round(sum(kept) / ((len(held) - 1) / 12))
    depth = []
    for x in sold:
        if x["rule"] in (SOLD_BY["high"], SOLD_BY["both"]):
            c = p.px[:x["row"] + 1, p.cols.get_loc(x["share"])]
            c = c[np.isfinite(c)][-252:]
            depth.append(100 * (1 - c[-1] / c.max()))
    j["usual"] = four(np.median(depth))
    od = [r for r in orders if r[4] is not None]
    busy = [r for r in od if r[1] >= 20]
    top = max((r for r in od if r[0] >= "2013-03"), key=lambda r: (r[1], r[0]))
    many = len(rows) + len(sold)
    j["ord"] = {"year": round(many / _years(a.line)), "mid": round(float(np.median([r[1] for r in od]))), "busy": len(busy), "lost": sum(r[4] < 0 for r in busy),
                "avg": [four(np.mean([r[k] for r in busy])) for k in (4, 5)], "late": sum(r[0] >= "2013-03" for r in busy), "all": many,
                "wait": [sum(z[0] == k for z in late) for k in ("purchase", "sale")], "money": sum(w[0] == "money" for w in a.waits), "top": [top[0], top[1], top[4]],
                "stair": [[lo, hi, four(np.mean([r[4] for r in od if lo <= r[1] <= hi])), sum(lo <= r[1] <= hi for r in od)] for lo, hi in ((0, 4), (5, 8), (9, 12), (13, 19), (20, 99))]}
    return j


def flat(p, a: ac.Account, which: list[int]):
    """The panel as if those purchases had made nothing: each share's price stands still while it was held; the ranking is not touched."""
    q = copy.copy(p)
    q.ff = p.ff.copy()
    last = int(p.dates.searchsorted(a.line.index[-1]))
    for n in which:
        x = a.trades[n]
        e = last if x.sold is None else x.sold
        s = q.ff[x.bought, x.share] / q.ff[e, x.share]
        q.ff[x.bought:e + 1, x.share] = q.ff[x.bought, x.share]
        q.ff[e + 1:, x.share] *= s
    return q


def cash_told(names, m, held, falls_) -> dict:
    """The months with a fifth or more in cash: what was lost by then, what it spared and what it missed."""
    jan, ix = (np.array(v, float) for v in m)
    ends, ends_ix = (np.r_[1, np.cumprod(1 + v / 100)] for v in (jan, ix))
    hi, runs = [k for k, x in enumerate(held) if r1(x[1]) >= 20], []
    for k in hi:
        if runs and k == runs[-1][-1] + 1:
            runs[-1].append(k)
        else:
            runs.append([k])
    nxt = [[names[k], round(held[k][1]), four(jan[k]), four(ix[k])] for k in hi if k < len(names)]
    d = lambda k: held[k][0]
    out = {"runs": [[d(q[0]), four((ends[q[0]] / ends[:q[0] + 1].max() - 1) * 100), int(any(f[0] <= d(q[0]) <= (f[2] or "9") and f[1] <= d(q[0]) for f in falls_))] for q in runs],
           "spared": [x for x in sorted(nxt, key=lambda x: x[3] - x[2])[:1] if x[2] - x[3] > 3],
           "missed": [x for x in (max((y for y in nxt if y[0] in [names[k] for k in q if k < len(names)]), key=lambda y: y[3] - y[2], default=None) for q in runs) if x and x[3] - x[2] > 3]}
    if runs:
        k = max(runs, key=len)[0]
        e = next((j for j, x in enumerate(held) if x[0][:7] == f"{int(d(k)[:4]) + 1}-12"), len(held) - 1)
        out["level"] = [d(k), d(e), four((ends[e] / ends[k] - 1) * 100), four((ends_ix[e] / ends_ix[k] - 1) * 100)]
    return out


# ── the tries ─────────────────────────────────────────────────────────────────

def read_lines(path: Path) -> dict[tuple, dict]:
    return {tuple(x["key"]): x for x in map(json.loads, path.read_text().splitlines())}


def months_of(x: dict) -> pd.Series:
    """One long run's months. A review some days earlier fills its first orders earlier, so its first month can be one more."""
    return pd.Series(x["months"], pd.period_range(x["first"], periods=len(x["months"]), freq="M"))


def tries(got: dict[tuple, dict]) -> tuple[dict, dict, dict, list[dict]]:
    """(chg and steps, J's part, {set: its verdict and five days}, the changes in full)."""
    by = lambda name: {(k, t): {str(q): v for q, v in months_of(got[name, k, t]).items()} for k in DAYS for t in (1.0, 2.0)}
    judge = ct.Verdicts(by("live"), DAYS)
    years = _span(got["live", 0, 1.0])
    mean = lambda name, k: float(np.mean([got[name, d, 1.0][k] for d in DAYS]))
    full = []
    for name in [*ch.CHANGES, *(f"set {s}" for s in st.PRESETS if s != "live")]:
        full.append(dict(name=name, a_year=four(mean(name, "a_year")), site_day=four(got[name, 0, 1.0]["a_year"]), fall=four(mean(name, "fall")), cash=round(100 * mean(name, "cash")),
                         trades=round(got[name, 0, 1.0]["trades"] / years), **judge.judge(by(name))))
    one = [x for x in full if not x["name"].startswith("set ")]
    ahead = np.argsort([-x["lead_before"] for x in one], kind="stable")
    best, worst = {int(i) for i in ahead[:10]}, {int(i) for i in ahead[-20:]}
    o = {"chg": [[x["name"], x["lead_before"], x["lead_since"], x["verdict"], int(i in best), int(i in worst), x["site_day"], x["ahead_before"], x["ahead_since"], x["fall"], float(x["trades"]), x["a_year"]]
                 for i, x in enumerate(one)]}
    step = lambda head: [[x["name"][len(head):], x["a_year"], x["site_day"], x["fall"], float(x["trades"]), x["lead_before"], x["ahead_before"], x["lead_since"], x["ahead_since"], x["verdict"]]
                         for x in one if x["name"].startswith(head)]
    o["steps"] = {"shares": step("stocks: "), "place": step("keep to place: "), "months": step("months: ")}
    c = [[*x[:1], r1(x[1]), r1(x[2]), *x[3:]] for x in o["chg"]]            # ahead is what the page shows as ahead: 0.0 is not
    low = {x[0] for x in sorted(c, key=lambda x: x[2])[:-(-len(c) // 4)]}
    market = ("index below", "below 200-day market", "out below 200-day")
    j = {"mean5": four(mean("live", "a_year")), "fall5": four(-mean("live", "fall")),
         "ch": {"n": len(c), "two": sum(len(ch.settings(x[0])) > 1 for x in c), "worse": sum(x[3] == "worse" for x in c), "cannot": sum(x[3] == "cannot tell" for x in c),
                "pass": sum(x[3] == "passes" for x in c), "ten": sum(bool(x[4]) and x[2] > 0 for x in c), "rest": [sum(not x[4] and x[2] > 0 for x in c), sum(not x[4] for x in c)],
                "low": [sum(bool(x[5]) and x[0] in low for x in c), sum(x[5] for x in c)], "market": sum(bool(x[4]) and any(k in x[0] for k in market) for x in c),
                "trail": sum(x[1] < 0 and x[2] < 0 for x in c), "both": sum(x[1] > 0 and x[2] > 0 for x in c)}}
    return o, j, {x["name"][4:]: x for x in full if x["name"].startswith("set ")}, full


def _span(x: dict) -> float:
    return len(x["months"]) / 12


def luck(got: dict[tuple, dict], rule: float, old: float) -> dict:
    names = {"filters": "random shares through the same filters", "none": "random shares of the list", "sales": "the same number of sales, chosen at random"}
    out = {}
    for k, name in names.items():
        v = [x["a_year"] for key, x in got.items() if key[0] == k]
        out[k] = {"name": name, **ct.random_runs(v, rule)}
        if k == "sales":
            out[k]["ahead_of_the_old"] = int(sum(q > old for q in v))
    return out


def ready_sets(runs: Runs, judged: dict[str, dict], names: list[str], m30) -> tuple[list, list]:
    """(the page's twelve, what a reader's own test shows of them)."""
    page, own = [], []
    for s, name in st.PRESET_NAMES.items():
        a = runs.go(s)
        m = rs.monthly(a.line)
        me = 100 * np.r_[1, np.exp(m.cumsum().to_numpy())]
        years: dict[str, list[float]] = {}
        for i, q in enumerate(names, 1):
            years.setdefault(q[:4], [me[i - 1], 0])[1] = me[i]
        q, taxed = judged.get(s, {}), rs.monthly(a.taxed)
        lead = dict(lb=q.get("lead_before"), ob=q.get("ahead_before"), ls=q.get("lead_since"), os=q.get("ahead_since"), v=q.get("verdict", "live"))
        trades_ = float(round(sum(t.sold is not None for t in a.trades) / _years(a.line)))
        fall = rs.fall(a.line)
        before, since = (four(rs.a_year_months(m[x:y])) for x, y in ((None, "2009-12"), ("2010-01", None)))
        own.append(dict(n=name, y=four(rs.a_year(a.line)), t=four(rs.a_year(a.taxed)), fall=fall["pct"], low=fall["low"], b=before, s=since, ts=four(rs.a_year_months(taxed["2010-01":])), tr=trades_, **lead,
                        me=[ct.sig(v, 7) for v in me]))
        if s == "bestmix":              # practice, picked from these same years: the page names it and shows no past result
            page.append({"name": name})
            continue
        row = dict(name=name, y=own[-1]["y"], fall=fall["pct"], buys=trades_, **lead, yb=before, me=own[-1]["me"], years=[four((e / b - 1) * 100) for b, e in years.values()])
        if q:
            row["y5"] = q["a_year"]
        if s == "likeindex" and m30:
            g = names.index(m30[1][:7]) + 1
            row["since"] = [m30[2], four(((me[-1] / me[g]) ** (12 / (len(me) - 1 - g)) - 1) * 100)]
        page.append(row)
    return page, own


# ── the list held equally, the five days, the other list's fall ────────────

def equally(p, runs: Runs, first: int = 0) -> pd.Series:
    """Every share of the list held in equal parts, set back every month, after costs."""
    r = runs.rules(**({"from": str(first)} if first else {}))
    at, last, days = p.days(r, runs.end)
    who, cost, v, held = p.members(at, days), ac.costs(p, r), 1.0, np.zeros(len(p.cols))
    out = np.full(len(p.dates), np.nan)
    for m, i in enumerate(at):
        t, e = i + 1, min(at[m + 1] + 1 if m + 1 < len(at) else last, last)
        if t >= last:
            break
        js = np.flatnonzero(who[m] & np.isfinite(p.ff[t]) & np.isfinite(p.px[i]))
        w = np.zeros(len(p.cols))
        w[js] = 1 / len(js)
        v *= 1 - np.abs(w - held).sum() / 2 * cost[t]
        x = p.ff[t:e + 1][:, js] / p.ff[t, js]
        out[t:e + 1] = v * np.nanmean(x, 1)
        v, held = out[e], np.zeros(len(p.cols))
        held[js] = x[-1] / np.nansum(x[-1])
    return pd.Series(out, p.dates).dropna()


def five_days(runs: Runs, got: dict[tuple, dict], level: pd.Series, equal_months: pd.Series) -> dict[str, dict]:
    """What the last three years look like on five buying days, and where the alarm of 24 December stands."""
    out = {}
    begin = str(runs.to - 36)
    index = []
    for k, name in (("jan", "live"), ("old", "set december")):
        x = pd.concat([months_of(got[name, d, 1.0]).loc[equal_months.index[0]:] for d in DAYS], axis=1).sort_index().mean(axis=1)
        fresh = []
        for d in DAYS:
            a = runs.go(BOTH[k], **{"from": begin}, **({"day": str(d)} if d else {}))
            fresh.append(rs.a_year(a.taxed))
            if k == "jan":
                q = rs.beside(level, a.line)
                index.append(100 * (float(rs.index_after_tax(q.iloc[-1] / q.iloc[0])) ** (1 / _years(q)) - 1))
        out[k] = {"three5": four(np.expm1(12 * x[-36:].mean()) * 100), "fresh3": [round(min(fresh)), round(max(fresh))], "alarm": _alarm((x - equal_months)["2010":])}
    out["index"] = [round(min(index)), round(max(index))]
    return out


def three_years_taxed(runs: Runs, level: pd.Series) -> dict:
    """The last three years begun afresh, week by week: what is left of 100 if everything is sold on that day and the tax is paid. Each week is a
    run of its own that ends there, so the last point is the run's own figure and no line drops on its last day by the tax kept back till then.
    The first point is the month's end at which it begins, a Friday or not: the page draws no line that begins elsewhere."""
    begin = {"from": str(runs.to - 36)}
    whole = {k: runs.go(s, **begin) for k, s in BOTH.items()}
    ix = rs.beside(level, whole["jan"].line)
    last = ix.index[-1]
    days = [ix.index[0], *(q.index[-1] for _, q in ix[1:].groupby(pd.Grouper(freq="W-FRI")) if len(q))]
    sold = {k: [1.0 if d == ix.index[0] else float((whole[k] if d == last else ac.run(runs.p, runs.rules(s, **begin), end=d)).taxed.iloc[-1] / whole[k].taxed.iloc[0]) for d in days]
            for k, s in BOTH.items()}
    sold["ix"] = [1.0 if d == ix.index[0] else float(rs.index_after_tax(ix[d] / ix.iloc[0])) for d in days]
    span = (last - ix.index[0]).days / 365.25
    return {"w": [rs.day(d) for d in days], **{k: [ct.sig(100 * q, 6) for q in v] for k, v in sold.items()},
            "pa": [four(100 * (v[-1] ** (1 / span) - 1)) for v in (sold["jan"], sold["old"], sold["ix"])]}


def ten_years_taxed(runs: Runs, level: pd.Series) -> dict[str, list[float]]:
    """{rules: [theirs, the index's]}: 2000 to 2009 begun afresh, all sold at the end and the tax paid, % a year: beside what the page tells of those years before tax."""
    out = {}
    for k, s in BOTH.items():
        a = ac.run(runs.p, runs.rules(s, **{"from": TEN_FROM}), end=pd.Timestamp("2009-12-31"))
        ix = rs.beside(level, a.line)
        out[k] = [four(rs.a_year(a.taxed)), four(100 * (float(rs.index_after_tax(ix.iloc[-1] / ix.iloc[0])) ** (1 / _years(ix)) - 1))]
    return out


def _alarm(gap: pd.Series) -> dict:
    """The lead of 36 months over all shares held equally, on five buying days: its limit is the lowest twentieth of what 36 months of
    the years since 2010 give when reshuffled; `false`: how often a rule that kept its lead would ring it within eight years."""
    a = gap.to_numpy()
    many = 20_000
    limit = np.quantile(1200 * a[ct.pieces(len(a), many, np.random.default_rng(7))[:, :36]].mean(1), .05)
    now = 1200 * gap.rolling(36).mean().dropna()
    runs: list[list[str]] = []
    for t in now.index[now < limit]:
        if runs and (t - pd.Period(runs[-1][1], "M")).n == 1:
            runs[-1][1] = str(t)
        else:
            runs.append([str(t), str(t)])
    past = np.concatenate([ct.pieces(len(a), many, np.random.default_rng(s)) for s in (11, 12)], 1)[:, :96]
    c = np.c_[np.zeros(many), a[past].cumsum(1)]
    lead = (c[:, 36:] - c[:, :-36]) * 1200 / 36
    return {"limit": four(limit), "now": four(now.iloc[-1]), "runs": runs, "false": round(float(100 * (lead[:, 1:61] < limit).any(1).mean()))}


def order_against_trade(p, a: ac.Account) -> dict:
    """In how many of 100 orders one purchase was more than a tenth of the share's middle day of trade: an account of a crore all the
    time, and one of ten lakh that grew with the rules."""
    value = p._worth()
    rows = []
    for x in a.trades:
        for t in (x.bought, x.sold):
            if t is not None:
                v = value[max(t - 19, 0):t + 1, x.share]
                grown = float(a.line.iloc[max(int(a.line.index.searchsorted(p.dates[t], side="right")) - 1, 0)])
                rows.append((rs.day(p.dates[t]), float(np.median(np.nan_to_num(v))) if np.isfinite(v).any() else np.nan, grown))
    part = lambda lo, hi, of: round(100 * np.mean([of(v) * CRORE_ORDER > .1 * v[1] for v in rows if lo <= v[0] < hi and np.isfinite(v[1])]))
    return {"crore": [part("1999", "2010", lambda v: 1), part("2020", "2099", lambda v: 1)], "grown": part("2020", "2099", lambda v: .1 * v[2]),
            "without_a_value": sum(not np.isfinite(v[1]) for v in rows)}


def waited_in_the_fall(p, r: st.Rules, a: ac.Account) -> dict | None:
    """Why the fall is deeper than when every sale is made at once: the review inside the deepest fall whose waiting sales lost most. {due: the day the
    sales were due, last: the day the last was made, n, less: [least, most] % under the price of that day}; None when none waited."""
    deep, by = rs.fall(a.line), {}
    for kind, _, asked, t, move, part in a.waits:
        if kind == "sale" and deep["peak"] <= rs.day(p.dates[asked]) < deep["low"]:
            by.setdefault(asked, []).append((t, move, part))
    if not by:
        return None
    asked, v = min(by.items(), key=lambda q: sum(move * part for _, move, part in q[1]))
    return {"due": rs.day(p.dates[asked + p.lag(r)]), "last": rs.day(p.dates[max(t for t, _, _ in v)]), "n": len(v),
            "less": [four(-100 * max(m for _, m, _ in v)), four(-100 * min(m for _, m, _ in v))]}


def dealt_in_besides(p, r: st.Rules, a: ac.Account) -> list[int]:
    """[n, of]: of the orders that waited at a price limit and were made, those whose share had also been dealt in at other prices on the first day."""
    first = [abs(int(p.lock[asked + p.lag(r), j])) for kind, j, asked, *_ in a.waits if kind in ("sale", "purchase")]
    return [sum(x == 1 for x in first), len(first)]


def lead_since(line: pd.Series, index: pd.Series) -> dict[str, float]:
    """The lead over the index, points a year before tax, from the last close of 2021 and of June 2024 to the last day (S386's two spans)."""
    out = {}
    for name, day in (("2022", "2021-12-31"), ("2024-07", "2024-06-28")):
        x = line[day:]
        out[name] = four(rs.a_year(x) - rs.a_year(rs.beside(index, x)))
    return out


def on_past_prices(q, end, to: int) -> dict:
    """How far the rules of January 2027 fell on the Nifty Total Market since its list is published, October 2021: the fall the Guide and the
    Dashboard tell (theirs is counted on Sundays: src/engine/rule_past.py), named on this page beside its own."""
    a = ac.run(q, st.make({"list": "n750", "shares": "20", **({"to": str(to)} if end is None else {})}).rules, end=end, tax=False)
    return {"list": "nifty_total_market", "from": rs.day(a.line.index[0]), "to": rs.day(a.line.index[-1]), "fall": rs.fall(a.line)}


# ── the file ──────────────────────────────────────────────────────────────────

def strong_thirty(level: pd.Series, last: str) -> tuple | None:
    """NSE's index of thirty strong shares and the Nifty 500 since the day it was launched, and over the last three years, % a year."""
    x = files.level(M30[0])
    if x is None or x.index[0] > pd.Timestamp(M30[1]):
        return None
    span = lambda s, a: rs.a_year(pd.Series([s.asof(pd.Timestamp(a)), s.asof(pd.Timestamp(last))], index=pd.DatetimeIndex([a, last])))
    three = rs.day(pd.Period(last, "M").asfreq("M").to_timestamp() - pd.DateOffset(years=3) + pd.offsets.MonthEnd(0))
    month_end = rs.day(pd.Timestamp(M30[1]) + pd.offsets.MonthEnd(0))
    return ([[four(span(s, M30[1])) for s in (x, level)], [four(span(s, three)) for s in (x, level)]], M30[1], four(span(x, month_end)))


def build(p, wide, got: dict, picks: dict, to: int, end, broad: pd.Series, say=print) -> dict:
    level, runs, clock = files.level("nifty_500"), Runs(p, to, end), {}
    t0 = time.time()

    def step(name: str) -> None:
        nonlocal t0
        clock[name], t0 = round(time.time() - t0, 1), time.time()
        say(f"{name}: {clock[name]} s", flush=True)

    o, f, x = growth(runs, level, broad)
    r, a = x["r"], x["a"]["jan"]
    step("growth and falls")
    rows, j = trades(p, runs.rules(), a, level, end)
    o |= rows
    give = points(p, a)
    worst_first = sorted(give, key=give.get)
    j["buys"]["wo"] = [four(rs.a_year(runs.go(panel=flat(p, a, w)).line)) for w in (worst_first[-10:], worst_first[:10])]
    step("trades")
    rule, old = rs.a_year(a.line), rs.a_year(x["a"]["old"].line)
    more, told, judged, full = tries(got)
    o |= more
    j |= told
    o["luck"] = luck(picks, rule, old)
    m30 = strong_thirty(level, f["last"])
    o["sets"], own_sets = ready_sets(runs, judged, x["names"], m30)
    step("twelve sets")
    days = [[k, four(rs.a_year(q.line)), four(rs.a_year(q.taxed)), rs.fall(q.line)["pct"], four(rs.a_year_months(rs.monthly(q.line)["2010-01":]))] for k in range(16) for q in [runs.go(**({"day": str(k)} if k else {}))]]
    j["ruler"], j["days"] = [min(d[1] for d in days), max(d[1] for d in days)], [-max(d[3] for d in days), -min(d[3] for d in days)]
    step("sixteen buying days")
    o["costs"] = [{"cost_from_2010_pct": c, "a_year": four(rs.a_year(q.line)), "after_tax": four(rs.a_year(q.taxed)), "since_2010": four(rs.a_year_months(rs.monthly(q.line)["2010-01":]))}
                  for c in COSTS for q in [runs.go(**({"cost": f"{c:g}"} if c != 0.3 else {}))]]
    o["locked"] = [{"setting": name, "a_year": four(rs.a_year(q.line)), "after_tax": four(rs.a_year(q.taxed)), "worst_fall": rs.fall(q.line)["pct"]} for k, name in LOCKED
                   for q in [runs.go(**({"locked": k} if k != "close" else {}))]]
    j["stuck"] = waited_in_the_fall(p, runs.rules(), a)
    j["dealt"], j["since"] = dealt_in_besides(p, runs.rules(), a), lead_since(a.line, level)
    j["costs"] = [o["costs"][1]["since_2010"], o["costs"][3]["since_2010"]]
    j["fresh"], j["own10"] = [PAGE_BEFORE, four(rs.a_year(x["tens"]["jan"].line))], [o["sets"][0]["yb"], own_sets[0]["s"]]
    equal = equally(p, runs)
    month = rs.monthly(equal)
    f["eq"] = [four(rs.a_year(equal)), four(rs.a_year(equally(p, runs, 126)))]
    f["all10"] = four(rs.a_year_months(month["2000-01":"2009-12"]))
    step("costs, waits, the whole list")
    five = five_days(runs, got, level, month)
    f["ixfresh"] = five.pop("index")
    for k, v in five.items():
        r[k] |= v
    f["taxed3"], f["taxed10"] = three_years_taxed(runs, level), ten_years_taxed(runs, level)
    step("the last three years after tax, week by week")
    f["tries"], f["fund"], f["m30"], f["diff"] = 10_000, None, m30[0] if m30 else None, len({t.share for t in a.trades})
    j["div"] = None
    held = [(d, c, None) for d, c, _ in o["lists"]]
    j["cash"] = cash_told(x["names"], (x["months"]["jan"], x["months"]["ix"]), held, r["jan"]["own"])
    j["room"] = ct.room_of_luck(x["months"]["jan"], x["months"]["ix"])
    ahead = lambda k: (lambda d: [round(100 * float((d[lo:hi].to_numpy()[ct.pieces(len(d[lo:hi]), 20_000, np.random.default_rng(5))].mean(1) > 0).mean())) for lo, hi in ((None, "2009-12"), ("2010-01", None))])(
        rs.monthly(x["line"][k]) - month)
    sold = sorted((q[2], q[3] <= 0) for q in o["buys"] if q[2])
    j["vote"] = {"t1": order_against_trade(p, a), "t2": ct.worst_row_of_sales(sold), "t3": ahead("jan"), "t3_old": ahead("old"), "t5": None}
    step("five buying days, the voted lines")
    r["old"]["wider"] = None
    past = on_past_prices(wide, end, to)
    step("the other list's fall")
    sizes = []
    for n in SIZES:
        for name, start in (("1999", {}), ("2010", {"from": "126"}), ("last five years", {"from": str(to - 60)})):
            q = rs.own_run(p, st.make({**({"to": str(to)} if end is None else {}), **start, "amount": str(n)}), level, end=end, rows=False)
            plain = runs.go(**start)
            sizes.append(dict(amount=n, since=name, first=q["first"], a_year=q["a_year"], after_tax=q["after_tax"], in_parts=[four(rs.a_year(plain.line)), four(rs.a_year(plain.taxed))], cash=q["cash"],
                              too_dear=q["amount"]["too_dear"], bought=q["bought"], end=q["amount"]["end"], end_after_tax=q["amount"]["end_after_tax"]))
    step("small sums")
    o |= {"F": f, "J": j, "R": r}
    ix = f["ix"]
    own = dict(sets=own_sets, tries={q["name"]: [q[k] for k in ("a_year", "site_day", "fall", "cash", "trades", "lead_before", "ahead_before", "lead_since", "ahead_since", "verdict")] for q in full
                                     if not q["name"].startswith("set ")},
               costs=o["costs"], locked=o["locked"], days=days, base5=j["mean5"], fall5=four(-j["fall5"]), both=j["ch"]["both"], n=j["ch"]["n"], passes=j["ch"]["pass"],
               luck={k: [v["middle"], v["best"], v["tries"]] for k, v in o["luck"].items()},
               ix=dict(y=ix["a_year"][0], fall=ix["fall"]["pct"], rs=round(o["line"][2][-1]), t=f["ixtax"][0], ts=f["ixtax"][1]))
    return o | {"own": own, "sizes": sizes, "on_past_prices": past, "expect": EXPECT, "left_out": LEFT_OUT, "seconds": clock}


def commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=12", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--studies", required=True, help="the folder with changes.jsonl and luck.jsonl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--to", default=None, help="the last month YYYY-MM; the last whole month on file when it is left out")
    ap.add_argument("--end", default=None, help="count to this day in the middle of a month instead (the long runs must be of the same day)")
    a = ap.parse_args()
    t0 = time.time()
    p = files.panel()
    wide = files.panel("nifty_total_market")
    to = (pd.Period((a.end or a.to)[:7], "M") - FIRST_BOOK).n + 1 if a.end or a.to else p.last_book() + 1
    broad = files.level("nifty_total_market")
    folder = Path(a.studies)
    got = build(p, wide, read_lines(folder / "changes.jsonl"), read_lines(folder / "luck.jsonl"), to, a.end, broad)
    got = {"about": {"made": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"), "commit": commit(), "prices_to": got["F"]["last"], "prices_revision": p.revision,
                     "engine": "src/engine/owntest", "tax_count": ac.NET, "seconds": round(time.time() - t0),
                     "inputs": counted_with(p, got["F"]["last"])}, **got}
    text = json.dumps(got, ensure_ascii=False, separators=(",", ":"), allow_nan=False, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    out = Path(a.out)
    out.write_text(text, encoding="utf-8")
    print(f"{out}: {len(text) / 1024:.0f} KB, {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
