"""One count of "price in times of a year's profit" for every page (S387; docs/archive/S387_ONE_PROFIT/README.md).

In one breath: the price of one share, over what that share earned for its owners in the last four quarters filed by the day,
in today's shares. Without other income: the same, after taking out those quarters' other income less its tax; a bank, a
lender, an insurer or a holding company as filed. A loss is "loss". Where a second fair way of counting differs by 1.5 times or
more: "not clear", and why. Where the company's own filing is held as data (S398, lib/profits.py) its lines are counted: one-offs and sold
businesses go too, companies held in part and regulators' entries stay, and who bore a large one-off is read from the outside owners' part.

    table(symbols, inputs)      one row per company: filed, without, why_filed, why_without, price, business_a_share, ...
    middle(rows)                the middle one of a list: a loss is the dearest, an unclear one keeps its first count
    site_inputs(day, prices)    what the site's own files give

The numbers of shares on past days are src/loaders/share_counts.py's (S389); a company it does not know is counted from NSE's market
value of today and each quarter's own profit a share. The site holds no file of the hour a result was filed: a quarter counts from the
last lawful day of filing, or the day we read it if that is earlier. Without the numbers of shares the middle of the Total Market list
stood at 92 times on 24 December 2026 against 93 by the full count, and the middle of the 750 at the same 38.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.loaders import results_restated
from src.newlook.lib import changes, profits

ROOT = Path(__file__).resolve().parents[3]
FAR = 1.5           # a second way this many times away: not clear
USUAL = 0.25        # the usual tax on a company's profit
BASE = pd.Timestamp("2026-09-30")   # the results file gives a profit a share in the shares of this day or later
TOP = 35            # nobody pays more than 35 in 100 on other income: a higher rate comes from losses without relief or a one-off
CUSTOMERS = 1 / 3   # more of its income than this from customers: no holding company, whatever its name
LARGE = 0.1         # a one-off over this part of the quarter's profit without it is large
SPLIT = 0.9         # less than this was left after a part was split off: the year's profit is not this company's
OUTSIDE = "outside owners: whose the other income is, the file does not say"
WHOSE_ONCE = "outside owners: who bore the one-offs, the file does not say"
ODD_TAX = "an odd tax or a one-off: the file does not say which"
MANY = "many new shares within the year"
UNREAD = "the newest splits are not here yet"         # said for MANY while the nightly check of announced splits is missing: it may be one of them
ANEW = "the company has counted an earlier quarter anew, and the new figure is not here"
HOLDS = ("Holding Company", "Investment Company")                # NSE's own words for a company that holds others
NO_TRADE = "whether other income is its trade is not known just now"       # without the file of trades: an insurer, or a company that lives on one-offs?
WHY = {"owners": OUTSIDE, "owners_half": OUTSIDE, "once_least": WHOSE_ONCE, "once_most": WHOSE_ONCE, "tax_low": ODD_TAX, "tax_high": ODD_TAX, "usual_tax": ODD_TAX, "shares": MANY}


@dataclass
class Inputs:
    day: pd.Timestamp
    quarters: pd.DataFrame                      # profits.read()
    price: pd.Series                            # the close of `day`, in today's shares
    shares_now: pd.Series                       # in crore
    sector: pd.DataFrame                        # index symbol: Sector, Industry, Basic_Industry
    listed: dict = field(default_factory=dict)  # symbol: the first day it could be bought (`first_days`)
    steps: dict = field(default_factory=dict)   # symbol: [(ex-date, how many shares one became)], oldest first
    parted: dict = field(default_factory=dict)  # symbol: [(day a part was split off, the part of the price that was left)]
    counts: dict = field(default_factory=dict)  # symbol: [(from, shares in crore)], in the shares of that day
    filed_at: dict = field(default_factory=dict)  # (symbol, quarter end): when the exchange had the result
    unknown: str | None = None                  # why nothing can be counted for any company
    unread: bool = False                        # the splits of the last days may be missing
    sorted: bool = True                         # False: the file that says which company is an insurer or a holding company is not here

    def __post_init__(self):
        self.kinds = {r.Index: r for r in self.sector.itertuples()}


def _due(end: pd.Timestamp) -> pd.Timestamp:
    return end + pd.Timedelta(days=60 if end.month == 3 else 45)


def _two_ways(r) -> tuple[float, float, str | None, float]:
    """A quarter's business in two ways: other income taken out of the profit after its tax; or the business before tax less
    the usual tax. Then whether the quarter's tax is odd (a credit, or more than 35 in 100), and the tax on the other income."""
    if _filed(r):
        t = r.w_rate if r.w_before > 0 and 0 <= r.w_rate <= TOP / 100 else USUAL
        if r.w_before > 0 and r.w_rate > TOP / 100 and _good(out := _outside(r)) and out < 0:
            t = 0.0         # a part that loses money brings no tax back, and pays none on its own interest (Greaves's electric arm)
        odd = "credit" if r.w_rate < 0 or (r.w_before <= 0 and r.w_rate > TOP / 100) else "high" if r.w_rate > TOP / 100 else None
        return r.net_profit - r.w_once - r.w_other * (1 - t), r.w_usual, odd, t
    rate = r.tax_pct if r.tax_pct == r.tax_pct else 25.0
    joint = r.net_profit - (r.pbt - rate / 100 * abs(r.pbt))        # its share in companies it does not control
    joint = joint if abs(joint) > 0.02 * abs(r.pbt) + 1.5 and abs(r.pbt) > 1 else 0.0
    odd = "credit" if (r.pbt > 0 and rate < 0) or (r.pbt <= 0 and rate < -TOP) else \
        "high" if rate > TOP or (r.pbt <= 0 and rate > 0) else None
    t = rate / 100 if r.pbt > 0 and 0 <= rate <= TOP else USUAL
    return r.net_profit - r.other_income * (1 - t), (1 - USUAL) * (r.pbt - r.other_income) + joint, odd, t


def _filed(r) -> bool:
    """Whether the quarter is counted from the company's own filing."""
    return getattr(r, "w_before", None) is not None and r.w_before == r.w_before


def _tax(r) -> tuple[float, float]:
    """(the profit before tax, its tax in %, a credit negative): without the one-offs where the filing tells them."""
    return (r.w_before, r.w_rate * (100 if r.w_before > 0 else -100)) if _filed(r) else (r.pbt, r.tax_pct)


def _outside(r) -> float:
    """The outside owners' part of a quarter's profit as filed; nan where it is not known (owners_part)."""
    return r.f_net - r.f_owners if _filed(r) else np.nan


def _borne(z: list, everything: list, g: float) -> tuple[list[float], list[float], list[float]]:
    """The owners' part of each quarter's one-offs, which no filing prints, and the least and the most it can be. Of a large one it is read from the
    outside owners' profit: as far as that stood off its usual amount, they bore it (Grasim's own mill: all the owners'; Greaves's electric arm:
    half). Of a small one, and where the filings do not say: the part `g`, or all of it."""
    outside = {r.quarter_end: v for r in everything if _good(v := _outside(r))}
    large = {r.quarter_end for r in everything if _filed(r) and abs(r.w_once) > LARGE * abs(r.net_profit - r.w_once)}
    calm = [v for d, v in outside.items() if d not in large]
    rows = []
    for r in z:
        once = r.w_once if _filed(r) else 0.0
        if r.quarter_end in large and r.quarter_end in outside and len(calm) >= 3:
            low, high = sorted((0.0, once))
            each = [once - min(max(outside[r.quarter_end] - usual, low), high) for usual in (_median(calm), min(calm), max(calm))]
            rows.append((each[0], min(each), max(each)))
        else:
            rows.append((once * g, min(once * g, once), max(once * g, once)))
    return tuple([list(v) for v in zip(*rows)])


def of_one_share(rows: list, core: list[float]) -> list[float | None]:
    """What one share earned without other income in each quarter of `rows`, `core` being the whole group's, by the count of this file; None where the
    filing does not tell the owners' part (there no outside owner holds one, or there is no filing)."""
    told = [r for r in rows if _good(_outside(r))]
    own, whole = sum(r.f_owners for r in told), sum(r.f_net for r in told)
    g = min(1.0, max(own / whole, 0.5)) if whole > 0 and own > 0 else 0.75
    if sum(abs(r.f_net - r.f_owners) for r in told) <= 0.005 * sum(abs(r.f_net) for r in told):
        g = 1.0         # nobody else holds a part, also where the quarters together made a loss (Symphony, a one-off of 209 crore in March 2026)
    many = [r.f_owners / r.eps for r in told if abs(r.eps) >= 1]
    out: list[float | None] = []
    for r, x, borne in zip(rows, core, _borne(rows, rows, g)[0] if told else [0.0] * len(rows), strict=True):
        n = None if not _good(_outside(r)) else r.f_owners / r.eps if abs(r.eps) >= 1 or not many and r.eps else _median(many) if many else None
        out.append(r.eps - ((r.f_net - x - r.w_once) * g + borne) / n if n else None)
    return out


def _far(a: float, b: float) -> bool:
    return not (a > 0 and b > 0) or max(a / b, b / a) >= FAR


def lives_on(rows) -> str | None:
    """What a company that NSE calls a holding company earns its income with, by the filings of its last quarters: "a holding company", what it owns of
    other companies (Bajaj Holdings 100 in 100, Jio Financial 82); "a lender", interest on loans (Bajaj Finserv); "customers", fees, premiums, goods
    (Choice and Religare nearly all, JM Financial 45, Edelweiss 38). None where no filing says so."""
    told = [r for r in rows if _filed(r)]
    of = lambda c: sum(v for r in told if _good(v := getattr(r, c)))  # noqa: E731
    all_ = of("f_sales") + of("f_assoc")
    if not told or all_ <= 0:
        return None
    if (of("f_sales") - of("f_lent") - of("f_held")) / all_ < CUSTOMERS:
        return "a holding company"
    return "a lender" if of("f_lent") >= .5 * all_ else "customers"


def own_business(label: str, kind, rows=()) -> str | None:
    """Other income is the business of banks, lenders, insurers and holding companies; not of brokers, funds, exchanges. `rows`: its last quarters."""
    if str(label).lower().startswith("revenue"):
        return "a lender"
    if kind is None or kind.Sector != "Financial Services":
        return None
    if kind.Industry == "Insurance":
        return "an insurer"
    if kind.Basic_Industry not in HOLDS:
        return None
    lives = lives_on(rows) or "a holding company"
    return None if lives == "customers" else lives


def _median(v: list[float]) -> float:
    """np.median of a few numbers, which takes thirty times as long to say the same."""
    if not v or any(n != n for n in v):
        return float("nan")
    s, k = sorted(map(float, v)), len(v) // 2
    return s[k] if len(s) % 2 else (s[k - 1] + s[k]) / 2


def _good(v) -> bool:
    return v is not None and v == v


def _steps(x: Inputs, s: str, since) -> list[float]:
    return [k for d, k in x.steps.get(s, ()) if since < d <= x.day]


def _count_on(x: Inputs, s: str, day) -> float:
    """How many shares there were on a day, in today's shares; nan where no numbers are held."""
    held = [n for d, n in x.counts.get(s, ()) if d <= day]
    if not held:
        return np.nan
    steps = _steps(x, s, day)
    return held[-1] * (float(np.prod(steps)) if steps else 1.0)


@lru_cache(maxsize=256)
def _before(end: pd.Timestamp) -> pd.Timestamp:
    return end - pd.offsets.QuarterEnd(1)


def _count_of(x: Inputs, s: str, end: pd.Timestamp, now: float) -> float:
    """The shares a quarter's profit was earned on: the middle of its first and its last day."""
    at, before = _count_on(x, s, end), _count_on(x, s, _before(end))
    return (at + before) / 2 if _good(at) and _good(before) else at if _good(at) else now


def _now(x: Inputs, s: str) -> float:
    return _count_on(x, s, x.day) if x.counts.get(s) else float(x.shares_now.get(s, np.nan))


def _file_factor(x: Inputs, s: str, z: list, now: float) -> float:
    """One share of the results file is how many of today's: the file gives the profit a share as it was on the day it
    was read; profit over profit a share is the count it used. The step that brings it to today's is taken, or none."""
    e = [(d, k) for d, k in x.steps.get(s, ()) if BASE < d <= x.day]
    if not e:
        return 1.0
    ok = [r.net_profit / r.eps for r in z if abs(r.net_profit) >= 5 and _good(r.eps) and r.eps * r.net_profit > 0]
    if not ok or not now > 0:
        return float(np.prod([k for d, k in e if d > z[-1].fetched] or [1.0]))
    m, tried = now / _median(ok), [1.0]
    for _, k in reversed(e):
        tried.append(tried[-1] * k)
    return min(tried, key=lambda k: abs(np.log(m / k)))


def owners_part(q: pd.DataFrame, x: Inputs) -> pd.Series:
    """The owners' part of each quarter's profit, nan where it is not known. One filing in ten leaves that line empty and one in fifty has another figure in
    it: the outside owners' part (Kirloskar Brothers, June 2025), the profit with what is in no profit and loss account (PI Industries), the wrong sign. The
    profit a share times the number of shares says which: where the line is off by more than 5 in 100 and the whole profit is not, the product stands.
    Else the line stays if it is near the product, or the whole profit: in the year of a listing the shares of the day say little."""
    out = []
    near = lambda a, b, by, room: abs(a - b) <= max(by * abs(b), room)  # noqa: E731
    by: dict[str, list] = {}            # a table for each of 1,200 companies, all of its columns in it, took longer than the count
    for r in q[[c for c in ("symbol", "quarter_end", "net_profit", "eps", "fetched", "f_owners", "f_net") if c in q]].itertuples():
        if r.symbol == r.symbol:
            by.setdefault(r.symbol, []).append(r)
    for s, z in by.items():
        now = _now(x, s)
        factor = _file_factor(x, s, z[-4:], now)
        for r in z:
            own, net, n = r.f_owners, r.f_net, _count_of(x, s, r.quarter_end, now) / factor
            by_share, room = r.eps * n, .006 * n                  # two decimals of a rupee
            if not _good(net) or not _good(by_share):
                v = own if _good(net) and own else np.nan
            elif _good(own) and own and near(own, by_share, .05, room):
                v = own
            elif near(net, by_share, .05, room):
                v = net if near(net, by_share, .02, room) else by_share
            else:
                v = own if _good(own) and own and (near(own, by_share, .15, room) or near(own, net, .03, 0)) else np.nan
            out.append((r.Index, v))
    return pd.Series(dict(out), dtype=float).reindex(q.index)


class _One:
    """The count of one company; `out` is its answer. Plain numbers, no tables: a page counts 1,200 companies in a second."""

    def __init__(self, symbol: str, rows: list | None, x: Inputs, last_due: pd.Timestamp):
        self.s, self.x, self.last_due = symbol, x, last_due
        self.out = dict(symbol=symbol, filed=None, without=None, why_filed=None, why_without=None, lender=None, price=None,
                        profit_a_share=None, business_a_share=None, last=None, quarter=None)
        why = self._count(rows)
        if why:
            self.out["why_filed"] = self.out["why_without"] = why

    def _count(self, rows) -> str | None:       # noqa: C901, PLR0911, PLR0912, PLR0915 - one recipe, read from top to bottom
        o, x, s, day = self.out, self.x, self.s, self.x.day
        if x.unknown:
            return x.unknown
        if not rows:
            return "no results in our file"
        shut = day + pd.Timedelta(hours=15, minutes=30)     # results after the close of the day do not count
        everything = [r for r in rows if (x.filed_at.get((s, r.quarter_end)) or (min(_due(r.quarter_end), r.fetched) if _good(r.fetched)
                                                                                else _due(r.quarter_end))) <= shut]
        if len(everything) < 4:
            return "fewer than four quarters"
        z = everything[-4:]
        if (z[-1].quarter_end - z[0].quarter_end).days > 280:
            return "a quarter is missing"
        if z[-1].quarter_end < self.last_due:
            return "the last results are missing"
        if len({r.basis for r in z}) > 1:
            return "whole group in some quarters, company alone in others"
        anew = [r for r in z if _good(getattr(r, "anew", np.nan)) and r.anew <= day]
        if len(anew) == 1:          # the two of them together are known, not which of them made how much
            return f"not clear: {ANEW}"
        price = x.price.get(s, np.nan)
        if not price > 0:
            return "no price"
        o["price"] = float(price)
        o["quarter"] = str(z[-1].quarter_end.date())
        since = z[0].quarter_end - pd.Timedelta(days=61)
        if min([k for d, k in x.parted.get(s, ()) if since < d <= day], default=1.0) < SPLIT:
            return "a part of the company was split off"
        # each quarter: profit a share in today's shares, and the shares it was earned on
        counted = bool(x.counts.get(s))     # its numbers of shares on past days are held
        now = _now(x, s)
        factor, profit = _file_factor(x, s, z, now), [float(r.net_profit) for r in z]
        e = [r.eps / factor for r in z]
        used = [p / k for p, k in zip(profit, e) if _good(k) and k != 0 and p * k > 0]      # the count each profit a share came from
        if counted:
            n = [_count_of(x, s, r.quarter_end, now) for r in z]
        else:       # the owners' part of the last quarter says how today's count stands to the profit; the quarters before by it
            n = [now * (p / k) / used[-1] if used and now > 0 and _good(k) and p * k > 0 and p / k < 0.9 * used[-1] else now
                 for p, k in zip(profit, e)]
        net, before = sum(profit), x.listed.get(s)
        if not all(map(_good, n)):      # no count of shares: the one its own profit a share was worked out on
            if not used:
                return "no count of shares"
            n = [v if _good(v) else _median(used) for v in n]

        def part(count) -> float:
            return sum(k * c for k, c in zip(e, count)) / net if net > 0 else np.nan

        if all(map(_good, e)) and _good(part(n)) and abs(part([now] * 4) - 1) < 0.1 and \
                abs(np.log(max(part([now] * 4), 1e-9))) < abs(np.log(max(part(n), 1e-9))):
            n = [now] * 4
        have = [(k, c) for k, c in zip(e, n) if _good(k)]
        f = sum(k * c for k, c in have) / net if net > 0 else np.nan
        alone = sum(abs(k * c - p) for k, c, p in zip(e, n, profit) if _good(k)) <= 0.04 * sum(map(abs, profit)) + 2
        some = not alone and not 0.97 <= f <= 1.05                  # outside owners hold a part of its companies
        for i, r in enumerate(z):
            mine = profit[i] / e[i] if _good(e[i]) and e[i] else np.nan
            if not _good(e[i]) or (before is not None and before > r.quarter_end and _good(now) and 0 < mine < 0.9 * now and not some):
                if not _good(now):
                    return "a quarter without a profit a share"
                e[i], n[i] = profit[i] / now, now
        filed = sum(e)
        o["profit_a_share"] = filed
        kind = own_business(z[-1].sales_label, x.kinds.get(s), z)
        o["lender"] = kind
        core, low, high, level = self._business(z, everything)
        g = 1.0 if not some else max(f, 0.5) if net > 0 and 0 < f < 1 else 0.75

        once = [r.w_once if _filed(r) else 0.0 for r in z]
        borne, least, most = _borne(z, everything, g) if some else (once, once, once)

        def gone(c, g=g, borne=borne) -> list[float]:       # the owners' part of what is taken out of each quarter's profit
            return [(p - v - w) * g + b for p, v, w, b in zip(profit, c, once, borne)]

        def per(c, g=g, borne=borne) -> float:
            return sum(k - v / q for k, v, q in zip(e, gone(c, g, borne), n))

        o["last"] = dict(filed=e[-1], without=e[-1] if kind else e[-1] - gone(core)[-1] / n[-1], group=profit[-1], factor=factor)
        earned = sum(k * q for k, q in zip(e, n))
        if filed <= 0:
            o["why_filed"] = "loss"
        elif _good(now) and _far(earned / now, filed):
            o["why_filed"] = f"not clear: {UNREAD if x.unread else MANY}"
        else:
            o["filed"] = o["price"] / filed
        if kind:
            o["without"], o["why_without"] = o["filed"], o["why_filed"]
            o["business_a_share"] = filed
            return None
        if filed > 0 and o["filed"] is None:
            o["why_without"] = o["why_filed"]
            return None
        c = per(core)
        o["business_a_share"] = c
        o["each"] = {f"{r.quarter_end:%Y-%m-%d}": (k - v / q, w) for r, k, v, q, w in zip(z, e, gone(core), n, core)}      # what `c` adds up, and the whole group's: the stock page tells by it why its charts come to another figure
        ways = dict(owners=per(core, 1.0), owners_half=per(core, 0.5) if some and not (net > 0 and 0 < f < 1) else c,
                    once_least=per(core, g, least), once_most=per(core, g, most), tax_low=per(low), tax_high=per(high), usual_tax=per(level),
                    shares=(earned - sum(gone(core))) / now if _good(now) else c)
        why = WHY | {"shares": UNREAD} if x.unread else WHY
        if not x.sorted and filed > 0 and c < .5 * filed:
            o["why_without"], o["business_a_share"] = f"not clear: {NO_TRADE}", None
            return None
        whole = any(p.is_integer() and float(r.other_income).is_integer() for p, r in zip(profit, z))
        slack = (4 * 0.5 * (1 - USUAL) if whole else 0.03) * g / (sum(n) / 4)
        if c <= 0:
            o["why_without"] = "loss without other income" if filed > 0 else "loss"
            if c > -slack:
                o["why_without"] = "not clear: hardly any profit or loss"
            elif filed > 0 and max(ways.values()) > 0.1 * filed:
                o["why_without"] = "not clear: " + why[max(ways, key=ways.get)]
            return None
        if c < max(3 * slack, 0.1 * filed):
            o["why_without"] = "not clear: hardly any profit is left"
        elif _far(min(c, *ways.values()), max(c, *ways.values())):
            o["why_without"] = "not clear: " + why[max(ways, key=lambda k: abs(np.log(max(ways[k], 1e-9) / c)))]
        else:
            o["without"] = o["price"] / c
        return None

    @staticmethod
    def _business(z: list, everything: list) -> tuple[list[float], ...]:
        """Each quarter's profit without other income by the one rule of every page (profits.without_other_income: 25 of 100 where its tax was under 0 or over
        60), for an odd tax its second way when that one is as near, and the usual-tax way. Until 2 Jan 2027 such a tax counted here as it was: Madhya
        Bharat stood at 50 times above a chart that made 62, NTPC at 10.9 by a tax credit of March (S459; the user: "You decide logically")."""
        ways = {r.quarter_end: _two_ways(r) for r in everything}
        taxed = [_tax(r) for r in everything]
        rate = [v for b, v in taxed if b > 0]
        always = len(rate) >= 6 and sum(v > TOP for v in rate) / len(rate) > 0.6       # losing parts that bring no tax back: no accident
        calm = [a for a, _, odd, _ in ways.values() if not odd]
        usual = _median(calm) if len(calm) >= 3 else None
        four = [(b, v) for b, v in taxed[-4:] if _good(b)]
        total = sum(b for b, _ in four)
        year = sum((v if _good(v) else 25) / 100 * abs(b) for b, v in four) / total * 100 if total > 0 else None
        even = year is not None and 0 <= year <= TOP                # odd quarters that even out over the year
        rows = []
        for r in z:
            a, b, odd, _ = ways[r.quarter_end]
            core = other = a
            if odd and _good(r.core):
                core, other = r.core, a if abs(a - r.core) >= abs(b - r.core) else b
                y = ways.get(profits.year_before(r.quarter_end))
                y = y[0] if y and not y[2] else None                # the same quarter a year before, for a seasonal business
                if usual is not None and abs(other - usual) >= 2 * abs(core - usual) and (y is None or abs(core - y) <= abs(other - y)):
                    other = core
            rows.append((core, min(core, other), max(core, other), b if even and not always else core))
        return tuple([float(v) for v in c] for c in zip(*rows))


COLUMNS = ("filed", "without", "why_filed", "why_without", "lender", "price", "profit_a_share", "business_a_share", "last", "quarter")     # of _One.out


def table(symbols, x: Inputs) -> pd.DataFrame:
    """The count for each symbol, as a table indexed by symbol."""
    want = list(dict.fromkeys(symbols))
    by: dict[str, list] = {}
    rows = results_restated.of_the_year(x.quarters[x.quarters["symbol"].isin(want)], x.day)
    rows = rows.assign(core=profits.without_other_income(rows)) if len(rows) else rows
    if "f_net" in rows:
        rows = rows.join(profits.filing_lines(rows).add_prefix("w_")).assign(f_owners=owners_part(rows, x))
    for r in rows.itertuples(index=False):
        by.setdefault(r.symbol, []).append(r)
    last_due = max(d for d in pd.date_range(x.day - pd.Timedelta(days=240), x.day, freq="QE") if _due(d) < x.day)
    rows = [_One(s, by.get(s), x, last_due).out for s in want]
    return pd.DataFrame(rows, columns=None if rows else ["symbol", *COLUMNS]).set_index("symbol")


def growth_a_share(symbols, x: Inputs) -> dict[str, float]:
    """The last quarter's profit of one share without other income beside the same quarter a year before, in percent, for the few
    companies whose owners and whose whole group did not both earn or both lose (Greaves Cotton, September 2026: the group lost
    \u20b930 crore, a share earned 21 paise). None where a year ago there was no profit to compare with is left out."""
    q = x.quarters[x.quarters["symbol"].isin(list(symbols)) & (x.quarters["net_profit"] * x.quarters["eps"] < 0)]
    if q.empty:
        return {}
    now = table(q["symbol"].unique(), x)
    ends = {s: pd.Timestamp(e) for s, e in now["quarter"].dropna().items()}
    apart = {s for s, e in ends.items() if ((q["symbol"] == s) & q["quarter_end"].isin([e, profits.year_before(e)])).any()}
    then = table(sorted(apart), replace(x, day=x.day - pd.DateOffset(years=1))) if apart else pd.DataFrame()
    out = {}
    for s in apart:
        a, b = now.at[s, "last"], then.at[s, "last"]
        if a and b and then.at[s, "quarter"] == str(profits.year_before(ends[s]).date()):
            was = b["without"] * b["factor"] / a["factor"]
            if was > 0:
                out[s] = (a["without"] / was - 1) * 100
    return out


# ── the profit of the business for one share ──────────────────────────────────

def shares_on(s: str, day: pd.Timestamp, x: Inputs | None) -> float | None:
    """The number of its shares on a day, in crore of today's shares; None where no file has it."""
    held = [(d, n) for d, n in x.counts.get(s, ()) if d <= day] if x else []
    return held[-1][1] * float(np.prod([k for d, k in x.steps.get(s, ()) if held[-1][0] < d <= x.day] or [1.0])) if held else None


def spread_over(s: str, x: Inputs | None, ends: list, net: list, eps: list) -> list[float | None]:
    """Over how many shares (crore, today's) the whole group's profit of each quarter or year is spread: its profit over its profit a share, more than the
    number of shares where outside owners hold a part of its companies. A profit near nought, or one of which they got more than all, gives no such
    number: then it is the middle one of the five nearest, and no less than the shares there were. None where no file has those either."""
    own = [p / e if _good(p) and _good(e) and p * e > 0 else None for p, e in zip(net, eps, strict=True)]
    sure = [i for i, n in enumerate(own) if n is not None and (abs(net[i]) >= 5 or float(net[i]) % 1)]      # of a few whole crores it is a guess
    now = (shares_on(s, x.day, x) or float(x.shares_now.get(s, np.nan))) if x else np.nan
    out: list[float | None] = []
    for i, n in enumerate(own):
        near = [own[k] for k in sorted((k for k in sure if k != i), key=lambda k, i=i: abs(k - i))[:5]]
        usual = max(_median(near), shares_on(s, ends[i], x) or 0) if near else None
        others = [v for v in (usual, now) if v and v > 0]
        beside = [own[k] for k in (i - 1, i + 1) if k in sure]      # two in a row with the same number: then it is one, whatever it was in other years
        out.append(n if n is not None and (not others or any(not _far(n, v) for v in (*others, *beside))) else others[0] if others else None)
    return out


def business_a_share(eps: float | None, net: float, x: float, over: float | None) -> float | None:
    """What one share earned without other income, where the whole profit was `net` crore, `x` without other income, and `eps` rupees a share: the same
    part of both while the business is a part of the profit. Where it is more than that, or the profit and the profit a share have two signs, such a part
    is blown up or turned round (Adani Green, December 2025: \u22120.25 rupees a share, 5 crore in all, the business \u2212257: 12.86): there what is taken out
    goes by the number of shares it is spread over. None where nobody knows that number."""
    if eps is None or not _good(net) or not _good(x):
        return None
    if x == net:
        return eps
    if eps * net > 0 and abs(x) <= abs(net):
        return eps * x / net
    if eps == 0 and over and abs(net) / over >= .5:
        return x / over                 # 0.00 beside 44 crore is a gap in the file, no profit a share (Sigachi, the year to March 2023)
    return eps - (net - x) / over if over else None


LAST = 13           # the quarters a share's own are counted from: three years and the one before them


def each_quarters_share(s: str, rows: list, x: Inputs | None, factor: float = 1.0, unsplit: bool = False) -> list[tuple[float | None, float | None]]:
    """What the business earned for one share in each quarter of `rows`, in today's shares: (by our own file alone, by the company's filing or None where there is
    none). The one count of it: the stock page draws it, the Screener's growth of a share is worked out from it (`growth_of`). `rows`: the last LAST quarters
    of a company as `with_parts` gives them. The filing says what of the profit was the owners'; what is taken out of it is theirs by their usual part. Info Edge,
    September 2026: outside owners had 26 of each 100 of the profit, after 9; by the whole profit over the profit a share they would count as new shares."""
    over = spread_over(s, x, [r.quarter_end for r in rows], [r.net_profit for r in rows], [r.eps / factor for r in rows])
    own, out = of_one_share(rows, [r.core for r in rows]), []
    for r, n, v in zip(rows, over, own, strict=True):
        net, eps = r.f_net if r.told else r.net_profit, None if not _good(r.eps) or unsplit else r.eps / factor
        ours = business_a_share(eps, net, r.ours, n)
        out.append((ours, None if not r.told else v / factor if v is not None and not unsplit else business_a_share(eps, net, r.core, n)))
    return out


def with_parts(q: pd.DataFrame, x: Inputs) -> pd.DataFrame:
    """`q` (profits.read) with what `each_quarters_share` reads of each quarter: the profit without other income in both ways, the lines of its filing, the owners' part."""
    q = q.join(profits.counted(q)) if "told" not in q else q
    return q.join(profits.filing_lines(q).add_prefix("w_")).assign(f_owners=owners_part(q, x)) if q["told"].any() else q


def growth_of(pairs: dict[pd.Timestamp, tuple], now: pd.Timestamp, was: pd.Timestamp) -> tuple[float, float] | None:
    """(a share's business in the quarter to `was`, in the one to `now`) by one way of counting: by the filings where both have one, else by our file."""
    a, b = pairs.get(was), pairs.get(now)
    if a is None or b is None:
        return None
    k = 1 if a[1] is not None and b[1] is not None else 0
    return None if a[k] is None or b[k] is None else (a[k], b[k])


def first_count(rows: pd.DataFrame) -> pd.Series:
    """For the middle of a list: a loss is the dearest (infinite); one that is not clear keeps its first count."""
    why = rows["why_without"].astype(str)
    business = pd.to_numeric(rows["business_a_share"], errors="coerce")
    out = pd.to_numeric(rows["without"], errors="coerce")
    out = out.where(~why.str.startswith("not clear"), pd.to_numeric(rows["price"], errors="coerce") / business.where(business > 0))
    return out.where(~why.str.startswith("loss"), np.inf)


def middle(rows: pd.DataFrame) -> float | None:
    v = first_count(rows).dropna()
    return float(v.median()) if len(v) else None


def _held(read, what: str, costs: str, without):
    """What `read` gives of a file the night writes; `without` when it is not here or cannot be read, and a line in the log that says what it costs."""
    try:
        return read()
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("New look: %s could not be read (%s): %s.", what, type(exc).__name__, costs)
        return without


def _rows(table: pd.DataFrame) -> pd.DataFrame:
    """The table itself; one without a row is a file that is not here, not one that says "none"."""
    if table.empty:
        raise ValueError("no row in it")
    return table


def _actions(root: Path) -> pd.DataFrame:
    acts = _rows(pd.read_parquet(root / "data" / "nse_prices" / "actions.parquet", columns=["symbol", "kind", "ex_date", "price_factor"]))
    return acts.assign(ex_date=pd.to_datetime(acts["ex_date"]))


def split_steps(day: pd.Timestamp, root: Path = ROOT) -> dict:
    """Splits, free shares and consolidations as NSE announced them: {symbol: [(ex-date, how many shares one became)]}."""
    out: dict[str, dict] = {}
    acts = _actions(root)
    acts = acts[acts["kind"].isin(["split", "bonus", "consolidation"]) & acts["price_factor"].notna()]
    acts = acts.sort_values(["symbol", "kind", "ex_date"], kind="stable").drop_duplicates(["symbol", "ex_date", "kind"])
    by = acts.groupby(["symbol", "kind"])       # one split that two of the exchange's lists date a few days apart is one (AJMERA, 14 and 15 January 2026)
    again = by["ex_date"].diff().dt.days.lt(6) & by["price_factor"].diff().abs().lt(1e-6)
    for (s, d), g in acts[~again].groupby(["symbol", "ex_date"]):
        out.setdefault(s, {})[d] = float(1 / g["price_factor"].prod())
    for r in changes.rows_of(day, root):        # a close after the day is one of the new shares, whether our older ones are mended or not
        d = pd.Timestamp(r["ex_date"])
        if set(r["kinds"]) <= {"split", "bonus", "consolidation"} and (r.get("status") == "ok" or r.get("by") == "exchange") and r.get("factor") and \
                not any(abs((d - k).days) < 6 for k in out.get(r["symbol"], ())):
            out.setdefault(r["symbol"], {})[d] = 1 / r["factor"]
    return {s: sorted((d, k) for d, k in v.items() if d <= day) for s, v in out.items()}


def parted_off(day: pd.Timestamp, closes: pd.DataFrame | None, root: Path = ROOT) -> dict:
    """Parts split off within the last 14 months: NSE names the day; how much of the price was left is the step between the
    adjusted closes (`closes`) and NSE's printed ones. {symbol: [(day, part left)]}; 0 where it cannot be read."""
    from pyarrow import parquet

    from src.loaders import nse_prices

    acts = _actions(root)
    acts = acts[(acts["kind"] == "demerger") & (acts["ex_date"] > day - pd.Timedelta(days=430)) & (acts["ex_date"] <= day)]
    path, out = nse_prices.closes_path(), {}
    have = [] if closes is None or path is None else [s for s in acts["symbol"].unique() if s in closes.columns]
    there = set(parquet.read_schema(path).names) if have else set()
    printed = pd.read_parquet(path, columns=[s for s in have if s in there]) if have else pd.DataFrame()       # ten of its 3,000 columns
    for s, d in acts[["symbol", "ex_date"]].drop_duplicates().itertuples(index=False):
        k = (closes[s] / printed[s]).dropna() if s in have and s in printed.columns else None
        a, b = (None, None) if k is None else (k[:d - pd.Timedelta(days=1)], k[d:])
        out.setdefault(s, []).append((d, float(a.iloc[-1] / b.iloc[0]) if k is not None and len(a) and len(b) else 0.0))
    return out


def _shares_of(caps: pd.DataFrame, prices: pd.Series, closes: pd.DataFrame | None, day: pd.Timestamp) -> pd.Series:
    """How many shares each company has: its value over the close of the same day. A value of a week ago over today's close gave a share that fell by 15%
    "18% more shares in a year". Without a close of that day: not known."""
    c = caps.reindex(prices.index)
    on = pd.to_datetime(c["AsOf"], errors="coerce") if "AsOf" in c else pd.Series(pd.NaT, index=c.index)
    close = prices.astype(float).copy()
    for d, g in on[on < day].groupby(on):
        then = closes[:d].tail(1) if closes is not None else pd.DataFrame()
        close[g.index] = then.iloc[0].reindex(g.index) if len(then) else np.nan
    return pd.to_numeric(c["MarketCap"], errors="coerce") / close


def first_days(listed: dict, day: pd.Timestamp, closes: pd.DataFrame | None) -> dict:
    """{symbol: the first day it could be bought}: NSE's day of listing, or an earlier close. A company that came from NSE's platform for small companies or
    from BSE is no new one: what it earned before that day was earned on the shares of that time, as with any other company. Swaraj Suiting, on the main
    board since 13 August 2026, on the small one since March 2022, read as 18.1 times its filed profit; it is 15.8. Only the last 14 months matter here."""
    out = {s: d for s, d in listed.items() if d == d}
    young = [s for s, d in out.items() if day - pd.Timedelta(days=430) < d <= day and closes is not None and s in closes.columns]
    return out | {s: min(out[s], first) for s in young if (first := closes[s].first_valid_index()) is not None}


def site_inputs(day, prices: pd.Series, closes: pd.DataFrame | None = None, root: Path = ROOT) -> Inputs:
    """The count's inputs from the files the site holds. `prices`: each share's close of `day`, in today's shares;
    `closes`: the adjusted daily closes, for parts split off. A file the night did not bring costs its own part: without the market values a company whose
    number of shares no file has is counted by its profit a share; without the days of listing a young company as an old one; without the list of splits
    nobody knows which profit a share is of another number of shares, so no price is set against a profit (`unknown`)."""
    from src.core.config import CRORE, REPO_MCAP_FILE
    from src.loaders import app_pack, share_counts

    day = pd.Timestamp(day)
    caps = _held(lambda: _rows(pd.read_csv(app_pack.resolve(REPO_MCAP_FILE))).drop_duplicates("Symbol").set_index("Symbol"), "nse_market_caps.csv",
                 "a company whose number of shares is not held is counted by its profit a share", pd.DataFrame(columns=["MarketCap", "AsOf"]))
    kinds = _held(lambda: _rows(pd.read_csv(root / "data" / "reference" / "nse_classification.csv")).drop_duplicates("Symbol").set_index("Symbol"), "nse_classification.csv",
                  "an insurer or a holding company is not told from a company that lives on other income", pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]))
    eq = _held(lambda: _rows(pd.read_csv(root / "data" / "reference" / "nse" / "equity_l.csv", skipinitialspace=True))[["SYMBOL", "DATE OF LISTING"]], "equity_l.csv",
               "no company's day of listing is known", pd.DataFrame(columns=["SYMBOL", "DATE OF LISTING"]))
    listed = dict(zip(eq["SYMBOL"], pd.to_datetime(eq["DATE OF LISTING"], format="%d-%b-%Y", errors="coerce")))
    steps, parted = _held(lambda: (split_steps(day, root), parted_off(day, closes, root)), "nse_prices/actions.parquet", "no price is set against a profit", (None, None))
    prices = pd.to_numeric(prices, errors="coerce")
    counts = share_counts.by_company(prices.index, day, by_hand=root / "nse_index_rebuild" / "shares" / "counts.csv", changes=root / "data" / "share_changes.csv",
                                     filed=root / "data" / "reference" / "nse" / "shares_filed.csv")
    return Inputs(day=day, unknown=None if steps is not None else "not clear: the list of splits is not here", 
                  unread=(changes.known_to(day, root) or pd.Timestamp(0)) < day, sorted=len(kinds) > 0, quarters=profits.read(root / "data" / "reference" / "screener_quarters.csv"),
                  price=prices, shares_now=_shares_of(caps, prices, closes, day) / CRORE, sector=kinds,
                  listed=first_days(listed, day, closes), steps=steps or {}, parted=parted or {},
                  counts={s: share_counts.from_listing(h, listed.get(s)) for s, h in counts.items()})
