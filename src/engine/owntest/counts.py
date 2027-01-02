"""The counts of the Backtest page, each from the series themselves: months, falls, waits, starts, trades, what luck does (S388).

Used by scripts/build_backtest_page_figures.py, which runs the rules; nothing is run or read here. `facts` is called once for each set
of rules, so a figure of one can never be a leftover of the other. The definitions are the drawing's (docs/archive/S343_work/design_data
and the statistician's papers of 30 December 2026); a change of one changes a sentence of the page.
"""
from __future__ import annotations

import datetime as dt
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
import pandas as pd

from src.engine.metrics import drawdown

MONTH_DAYS = 30.44
NEAR_ITS_RECORD = -10.0         # the index counts as near its record while it stands less than 10% under its highest month end
BEFORE, SINCE = ("1999-07", "2009-12"), ("2010-01", "9999")


def r1(v: float, step: str = "0.1") -> float:
    """Halves away from nought, as a reader rounds."""
    return float(Decimal(repr(round(float(v), 6))).quantize(Decimal(step), ROUND_HALF_UP))


def four(v: float) -> float:
    """A figure as it is sent: the page rounds it once, when it shows it. Rounded here to the page's own one decimal, or to two, it would be
    rounded twice: -32.1465 goes out as -32.15 and is read as -32.2. One that ends in a five all the same (11.65003 goes out as 11.65) is sent
    a hair to its own side, a true half away from nought, so that every page and every browser rounds it as it would the whole figure."""
    v = float(v)
    r = round(v, 4) + 0.0
    at = len(repr(r).partition(".")[2])
    if at > 3 or not repr(r).endswith("5"):
        return r
    return round(r + 1e-6 * (1 if (v > r if abs(v - r) > 1e-9 else r > 0) else -1), 6)


def sig(v: float, n: int = 4) -> float:
    return float(f"{v:.{n}g}")


def as_day(s: str) -> dt.date:
    return dt.date.fromisoformat(s if len(s) > 7 else s + "-28")


def a_year(x: np.ndarray) -> float:
    """% a year of months given as parts of one."""
    return (np.prod(1 + x) ** (12 / len(x)) - 1) * 100


def whole(x: np.ndarray) -> float:
    return (np.prod(1 + x) - 1) * 100


def months_between(a: str, b: str) -> int:
    return round((as_day(b) - as_day(a)).days / MONTH_DAYS)


def falls(depth, line, weeks, last: str, exact=(), least: float = 20) -> list[list]:
    """Every fall of `least`% or more: [the week of the high, the lowest week, the week it was back or None, how deep, 0], by week ends.
    `exact`: falls whose three days are known from daily closes; they take the place of their weeks and end in 1."""
    out, i, n = [], 0, len(depth)
    seen = [r1(v) for v in depth]                       # what counts as a fall is decided on the figure as it is shown
    while i < n:
        if seen[i] >= 0:
            i += 1
            continue
        peak, k = max([100, *line[:i]]) if i else 100, i
        while k < n and line[k] < peak:
            k += 1
        part = depth[i:max(k, i + 1)]
        low = min(part)
        if r1(low) <= -least:
            out.append([weeks[i - 1] if i else weeks[0], weeks[i + part.index(low)], weeks[k] if k < n else None, four(low), 0])
        i = max(k, i + 1)
    for e in exact:
        for r in out:
            if r[1][:7] == e["low"][:7]:
                r[0], r[1], r[2], r[4] = e["peak"], e["low"], e["back"], 1
    for r in out:
        if r[2] and r[2] > last:
            r[2] = last
    return out


def waits(lead, weeks, least: float = 12) -> list[list]:
    """More than `least` months without a new best lead, by week ends: [from, to, months, the most of the lead that was gone %, when, still open]."""
    out, i, n = [], 0, len(lead)
    while i < n:
        j = i + 1
        while j < n and lead[j] <= lead[i]:
            j += 1
        e = min(j, n - 1)
        months = (dt.date.fromisoformat(weeks[e]) - dt.date.fromisoformat(weeks[i])).days / MONTH_DAYS
        if months > least:
            part = lead[i:e + 1]
            k = int(np.argmin(part))
            out.append([weeks[i], weeks[e], round(months), four(part[k] / lead[i] * 100 - 100), weeks[i + k], int(j >= n)])
        i = j
    return out


def gave_up(r: np.ndarray, x: np.ndarray, months: int = 12, cost: float = .003) -> dict:
    """Whoever left the rules for the index whenever they were behind over the last `months`, and came back when they were not."""
    holds, v = True, []
    for j in range(months, len(r)):
        now = np.prod(1 + r[j - months:j]) >= np.prod(1 + x[j - months:j])
        paid = cost if now != holds else 0
        holds = now
        v.append((1 + (r[j] if holds else x[j])) * (1 - paid) - 1)
    return dict(gave_up=four(a_year(np.array(v))), stayed=four(a_year(r[months:])), n=four(a_year(x[months:])))


def longest_losing_run(r: np.ndarray) -> tuple[int, int]:
    best, start = (0, 0), None
    for j, q in enumerate(np.append(r, 1)):
        if q < 0:
            start = j if start is None else start
        else:
            if start is not None and j - start > best[1] - best[0]:
                best = (start, j)
            start = None
    return best


def months_until_above(v: np.ndarray, i: int) -> int:
    """Months from `i` to the last month end that stands under it; 0 when none does."""
    return max([j - i for j in range(i + 1, len(v)) if v[j] < v[i] * (1 - 1e-7)] or [0])


def index_record(x: np.ndarray) -> tuple[list[float], list[bool]]:
    """(how far the index stood under its highest month end when each month began %, whether that is near)."""
    ends = np.r_[1, np.cumprod(1 + x)]
    d = drawdown(pd.Series(ends)).to_numpy()[:-1] * 100
    return [four(v) for v in d], [bool(v > NEAR_ITS_RECORD) for v in d]


def either(gap: np.ndarray | list[float]) -> int:
    """Points a year that three years leave open either way, 95 of 100: from the last 36 monthly leads over the index."""
    return int(round(1.96 * np.std(np.asarray(gap, dtype=float)[-36:], ddof=0) * 12 ** .5 / 3 ** .5))


def facts(months, rule, index, weeks, line, tax, depth, index_line, index_depth, near, exact, last: str, lately: int = 36) -> dict:
    """Every figure of one set of rules. `months` 'YYYY-MM'; `rule`, `index` % a month; `line`, `tax`, `index_line` a week, 100 at the
    start; `depth`, `index_depth` the lowest day of a week under the high, %."""
    r, x, m = np.array(rule, float) / 100, np.array(index, float) / 100, list(months)
    n, g = len(m), {}
    span = lambda a, b="9999": [i for i, q in enumerate(m) if a <= q <= b]
    pair = lambda a, b="9999": [four(a_year(r[span(a, b)])), four(a_year(x[span(a, b)]))]
    g["pairs"] = [pair(m[0]), pair("2000-01"), pair(m[-lately])]
    g["b10"], g["s10"] = pair("2000-01", "2009-12"), pair("2010-01")
    g["six"] = four(whole(r[span(m[0], "1999-12")]))
    g["lakh"] = [four(line[-1] / 100), four(tax[-1] / 100)]
    k = int(np.argmin(r))
    g["worst"] = [m[k], four(r[k] * 100)]
    a, b = longest_losing_run(r)
    g["run"] = [m[a], m[b - 1], b - a, four(whole(r[a:b]))]
    lead = (1 + r) / (1 + x)
    q = np.argsort(lead)
    g["times"] = [four(np.prod(lead)), four(np.prod(np.delete(lead, q[-30:]))), round(float(np.prod(np.delete(lead, q[:30]))))]
    g["gave"] = {"from": m[12], **gave_up(r, x)}
    g["ahead"] = [int((r > x).sum()), n, int((r[-36:] > x[-36:]).sum())]
    g["m12"] = [four(whole(r[-12:])), four(whole(x[-12:]))]
    g["bl"] = {name: pair(*s) for name, s in {"first half": (m[0], "2013-02"), "second half": ("2013-03",), "before 2010": (m[0], "2009-12"), "since 2010": ("2010-01",),
                                              "before 2020": (m[0], "2019-12"), "since 2020": ("2020-01",)}.items()}
    g["mk"] = [[four(r[c].mean() * 100), four(x[c].mean() * 100), int(c.sum())] for c in (x > .02, np.abs(x) <= .02, x < -.02)]
    of = np.array([int(v[5:]) for v in m])
    g["cal"] = [[c, int((of == c).sum()), four(r[of == c].mean() * 100), four(x[of == c].mean() * 100), int((r[of == c] > x[of == c]).sum())] for c in range(1, 13)]
    uneven = lambda y, w: sum(len(y[w == c]) * (y[w == c].mean() - y.mean()) ** 2 for c in range(1, 13))
    rng = np.random.default_rng(1)
    g["calp"] = round(float(np.mean([uneven(r, rng.permutation(of)) >= uneven(r, of) for _ in range(2000)])) * 100)
    swing, down = lambda y: y.std(ddof=0) * 12 ** .5, lambda y: np.sqrt((np.minimum(y, 0) ** 2).mean()) * 12 ** .5
    d, dx = np.array(depth), np.array(index_depth)
    g["meas"] = [[four(swing(r) * 100), four(swing(x) * 100)], [four(r.mean() * 12 / swing(r)), four(x.mean() * 12 / swing(x))], [four(r.mean() * 12 / down(r)), four(x.mean() * 12 / down(x))],
                 [four(np.cov(r, x)[0, 1] / x.var(ddof=1)), 1], [four(-np.median(d)), four(-np.median(dx))], [four(-d.mean()), four(-dx.mean())],
                 [round(100 * np.mean([r1(q) <= -20 for q in v])) for v in (d, dx)]]
    ends, ix = np.r_[1, np.cumprod(1 + r)], np.r_[1, np.cumprod(1 + x)]
    g |= _starts(m, ends, ix, lately)
    g["roll1"] = [four(ends[i] / ends[i - 12] * 100 - 100) for i in range(12, len(ends))]
    g["loss"], g["worsty"] = [], []
    for y in (1, 3, 5):
        s1, s2 = ([v[i + 12 * y] / v[i] for i in range(len(v) - 12 * y)] for v in (ends, ix))
        g["loss"].append([int(sum(v < 1 for v in s1)), int(sum(v < 1 for v in s2)), len(s1)])
        g["worsty"].append(four(min(s1) ** (1 / y) * 100 - 100))
    by: dict[str, list[float]] = {}
    for j in range(n - 11):
        by.setdefault(m[j][:4], []).append(a_year(r[j:]) - a_year(x[j:]))
    g["by_start"] = [[int(y), four(np.mean(v))] for y, v in by.items()]
    gap, close, late = (r - x) * 100, np.array([bool(v) for v in near]), np.array([v >= "2010-01" for v in m])
    se = lambda v: v.std(ddof=0) / (len(v) - 1) ** .5
    apart = lambda a, b: int(abs(a.mean() - b.mean()) > 1.96 * (se(a) ** 2 + se(b) ** 2) ** .5)
    g["gap"] = [four(v) for v in gap]
    g["near"] = [four(gap[close].mean()), four(gap[~close].mean()), int(close.sum()), int((~close).sum()), four(gap[close & late].mean()), four(gap[~close & late].mean()),
                 apart(gap[close & late], gap[~close & late]), apart(gap[close], gap[~close])]
    g["either"] = either(gap)
    g["own"], g["waits"], g["now"] = falls(depth, line, weeks, last, exact), waits([a / b for a, b in zip(line, index_line, strict=True)], weeks), four(depth[-1])
    g |= _named_falls(g["own"], last)
    return g


def _starts(m: list[str], ends: np.ndarray, ix: np.ndarray, lately: int) -> dict:
    """Whoever began at the end of any month: how long the sum stood under its beginning, and what five years made of it."""
    label, rel = ["1999-06" if m[0] == "1999-07" else _before(m[0]), *m], ends / ix
    known = label[-lately - 1]
    late_of = [[months_until_above(ends, i), months_until_above(ix, i)] for i in range(len(label) - 1)]
    k = [i for i, q in enumerate(label) if q <= known and i < len(late_of)]
    late, runs = [i for i in k if late_of[i][0] > 12], []
    for i in late:
        if runs and i - runs[-1][-1] <= 12:             # a new spell only after twelve months without a bad start
            runs[-1].append(i)
        else:
            runs.append([i])
    a, b = max(k, key=lambda i: late_of[i][0]), max(k, key=lambda i: late_of[i][1])
    five = [[four((v[i + 60] / v[i]) ** .2 * 100 - 100) if i + 60 < len(ends) else None for v in (ends, ix)] for i in range(len(label) - 1)]
    return dict(wait=[w for w, _ in late_of],
                st=dict(n=len(k), late=[len(late), sum(late_of[i][1] > 12 for i in k)], long=[late_of[a][0], late_of[b][1]], lw=[label[a], label[b]],
                        spells=[sum(len(v) > 1 for v in runs), sum(len(v) == 1 for v in runs)], behind=sum(months_until_above(rel, i) > 12 for i in k), known=label[k[-1]]),
                five=five, blocks=[[int(label[i][:4]), int(label[i + 60][:4]), *five[i]] for i in range(0, len(ends) - 60, 60)])


def _before(month: str) -> str:
    y, k = int(month[:4]), int(month[5:]) - 1
    return f"{y}-{k:02d}" if k else f"{y - 1}-12"


def _named_falls(own: list[list], last: str) -> dict:
    out = {}
    if own:
        d, la = min(own, key=lambda q: q[3]), own[-1]
        out["deep"] = dict(pct=-d[3], **{"from": d[0]}, low=d[1], whole=d[2], months=months_between(d[0], d[2]) if d[2] else None)
        out["lastfall"] = dict(pct=-la[3], **{"from": la[0]}, low=la[1], whole=la[2], months=months_between(la[0], la[2] or last))
        since = [q for q in own if q[0] >= "2010-01-01"]
        if since:
            s = min(since, key=lambda q: q[3])
            out["deep10"] = [-s[3], s[1]]
    return out


# ── what luck does ────────────────────────────────────────────────────────────

def pieces(n: int, many: int, rng, length: int = 12) -> np.ndarray:
    """`many` pasts of `n` months, each made of pieces of `length` months from anywhere, wrapped round."""
    s = rng.integers(0, n, (many, n // length + 1))
    return ((s[:, :, None] + np.arange(length)) % n).reshape(many, -1)[:, :n]


class Verdicts:
    """Whether a change was better by more than luck. Five review days, both costs, the two periods apart (docs/BACKTEST_RECORD.md).

    A change passes when it was ahead in 90 of 100 reshuffled pasts of both periods, stays ahead at twice the cost, and on four of the
    five days. It is worse when it was ahead in at most 10 of 100 in both; anything else cannot be told from luck."""

    def __init__(self, live: dict[tuple[int, float], dict[str, float]], days, many: int = 2000):
        """`live`: {(sessions earlier, times the cost): {month: log return}}."""
        self.live, self.days = live, tuple(days)
        months = sorted(live[self.days[0], 1.0])
        self.spans = [[q for q in months if a <= q <= b] for a, b in (BEFORE, SINCE)]
        rng = np.random.default_rng(1)
        self.draws = [pieces(len(s), many, rng) if s else None for s in self.spans]

    def judge(self, got: dict[tuple[int, float], dict[str, float]]) -> dict:
        out, good, ahead = {}, True, []
        for months, draw, name in zip(self.spans, self.draws, ("before", "since"), strict=True):
            gap = {k: np.array([got[k][q] - self.live[k][q] for q in months]) for k in got}
            once, twice = (np.mean([gap[d, t] for d in self.days], axis=0) for t in (1.0, 2.0))
            part = 100 * float((once[draw].mean(axis=1) > 0).mean())
            better_days = sum(gap[d, 1.0].mean() > 0 for d in self.days)
            out[f"lead_{name}"], out[f"ahead_{name}"] = four(1200 * once.mean()), round(part) + 0.0
            ahead.append(part)
            good &= part >= 90 and twice.mean() > 0 and better_days >= 4
        return out | {"verdict": "passes" if good else "worse" if max(ahead) <= 10 else "cannot tell"}


def random_runs(a_year_of: list[float], rule: float, start: float = 4, step: float = .5, stop: float = 36) -> dict:
    a = np.array(a_year_of)
    return dict(tries=len(a), worst=four(a.min()), middle=four(np.median(a)), best=four(a.max()), ahead_of_the_rules=int((a > rule).sum()), start=start, step=step,
                counts=np.histogram(a, np.arange(start, stop, step))[0].tolist())


def room_of_luck(rule, index, seed: int = 371, many: int = 20_000) -> list[int]:
    """[5th, 95th of 100 of the rules' years, the same of their lead]: whole pasts put together again from pieces of a year."""
    x = np.log1p(np.array([rule, index], float).T / 100)
    y = np.expm1(x[pieces(len(x), many, np.random.default_rng(seed))].mean(1) * 12) * 100
    return [round(float(v)) for w in (y[:, 0], y[:, 0] - y[:, 1]) for v in np.percentile(w, (5, 95))]


# ── the trades ────────────────────────────────────────────────────────────────

def group(rows: list[dict], key, least: int = 30) -> list[list]:
    """[group, purchases sold again, how many of 100 gained, the middle result %, the average without the largest one %, points given
    to the book], the largest group first; a group of fewer than `least` is left out."""
    by: dict[str, list[dict]] = {}
    for x in rows:
        by.setdefault(key(x), []).append(x)
    out = []
    for name, v in by.items():
        res = sorted(x["result"] for x in v)
        if len(res) >= least:
            out.append([name, len(res), round(100 * float(np.mean(np.array(res) > 0))), four(np.median(res)), four(np.mean(res[:-1])), four(sum(x["points"] for x in v))])
    return sorted(out, key=lambda z: -z[1])


def gap_by_month(rows: list[tuple[str, float, float, float]]) -> list[float]:
    """[the sold share, the shares bought instead, the index, the gap of the first two, its error at 19 of 20]: sales of one month move
    together, so the error counts months, not sales. A row: (month of the sale, the three moves %)."""
    by: dict[str, list[float]] = {}
    for m, sold, instead, _ in rows:
        by.setdefault(m, []).append(instead - sold)
    n, many = len(rows), len(by)
    mean = sum(map(sum, by.values())) / n
    error = np.sqrt(sum((np.array(v) - mean).sum() ** 2 for v in by.values()) * many / (many - 1)) / n
    return [*(four(np.mean([r[k] for r in rows])) for k in (1, 2, 3)), four(mean), four(1.96 * error)]


def worst_row_of_sales(sales: list[tuple[str, bool]], many: int = 50, tries: int = 2000) -> list:
    """[how many lost, of how many, from the month, to the month, what shuffled sales give in the middle]: whole months from any month
    until `many` sales are reached. `sales`: (day, lost)."""
    months = sorted({m[0][:7] for m in sales})
    every, y, k = [], int(months[0][:4]), int(months[0][5:])
    while (q := f"{y}-{k:02d}") <= months[-1]:
        every.append(q)
        y, k = (y, k + 1) if k < 12 else (y + 1, 1)
    count = {q: [0, 0] for q in every}
    for d, lost in sales:
        count[d[:7]][0] += 1
        count[d[:7]][1] += lost
    best = (0.0,)
    for i in range(len(every)):
        n = bad = 0
        for j in range(i, len(every)):
            n, bad = n + count[every[j]][0], bad + count[every[j]][1]
            if n >= many:
                best = max(best, (bad / n, bad, n, every[i], every[j]))
                break
    y1, rng, usual = np.array([lost for _, lost in sales], int), np.random.default_rng(1), []
    for _ in range(tries):
        u = np.r_[0, rng.permutation(y1).cumsum()]
        usual.append((u[many:] - u[:-many]).max())
    return [*best[1:], int(np.median(usual))]
