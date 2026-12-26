"""The full backtest of docs/archive/S329_TEST_PLAN_2026-12-24.md: one account that knows sectors, the market's state, position size,
the reset and tax, fast enough for thousands of rule sets (S329). Read-only research: nothing on the site imports it.

    python scripts/research/full_test.py DIR check nifty_500                 against strategy_lab's account, and the site's engine
    python scripts/research/full_test.py DIR run nifty_500 OUT [--sets 2000] the plan's random rule sets, after costs and tax

It steps from event to event (a review, a broken holding, a dead stock, the year's tax) instead of day by day, which is what makes it
quick; between events the account is units times prices. Trades at the close after the signal, 0.15% a side.
"""
from __future__ import annotations

import argparse
import itertools
import logging
import sys
import time
import warnings
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import strategy_lab as sl  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402
import strategy_lab_search as search  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

LISTS = {**runs.LISTS, "nifty_microcap_250": (250, "2021-11-01")}
SHORT_TAX, LONG_TAX = 0.208, 0.13          # with the 4% cess, as src/engine/after_tax.py
IDLE = 0.05                      # a year on cash, a liquid fund's rate
WINDOWS = {k: search.WINDOWS[k] for k in ("live 1-3-6-9-12", "3-6-9", "6-12")}
# The space of the plan's second version. The first level of each rule is the live record's.
SPACE: dict[str, list] = {
    "windows": ["live 1-3-6-9-12", "3-6-9", "6-12"], "vol power": [1.0, 0.5], "skip": [0, 5], "against sector": [0.0, 0.5, 1.0],
    "buy within": [0.20, 0.10, 0.30], "not at high": [0.0, 0.01], "buy above": [50, 200], "no big month": [False, True],
    "no most traded": [0.0, 0.10, 0.20, 0.30], "no wildest": [0.0, 0.10, 0.20], "sector strength": [0.0, 1 / 3, 1 / 2], "sector cap": [0.40, 0.25, 1.0],
    "sell below high": [0.20, 0.25, 0.30, 1.0], "sell below average": [50, 100, 200, 0], "keep": [2.0, 3.0, 4.5, 6.0],
    "when": ["monthly", "weekly", "monthly + any day", "weekly + any day", "monthly + any day, wait"],
    "stocks": [20, 15, 30], "size": ["equal", "calm more"], "market": ["always", "no new below 200D", "half in a bear market"],
}
LIVE = {k: v[0] for k, v in SPACE.items()}
LATER = {**LIVE, "sell below average": 200, "keep": 4.5}
MIX = {**LATER, "windows": "3-6-9", "no most traded": 0.20}
KNOWN = {"today": LIVE, "sell later": LATER, "best mix (S327)": MIX}


class Field:
    """Everything the rules read, worked out once for a list and shared by the workers."""

    def __init__(self, folder: str, name: str):
        """`name` is a list, or one half of its stocks: "nifty_500:2B" is the second half of split 2."""
        from src.engine import backtest_page as bp
        from src.engine import index_universe as iu
        from src.engine.backtester import _index_mask
        key, _, half = name.partition(":")
        size, start = LISTS[key]
        if key == "nifty_total_market":
            size = 500                                            # 20 of the 750, as the live book holds; elsewhere in proportion to the list
        self.size, self.key = size, key
        lab = self.lab = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet", key, start)
        names, _ = bp.industry_map(list(lab.cols), bp.index_file_industries())
        if half:
            size //= 2
            self.size = size
            lab.member &= split(lab, names, int(half[:-1]), half[-1])
        search.WINDOWS = WINDOWS
        search.SPACE = {**search.SPACE, "vol power": SPACE["vol power"], "skip": SPACE["skip"]}
        search.SCORES.clear()
        search.scores(lab)
        search.rest(lab)
        self.end = int(lab.dates.searchsorted(pd.Timestamp(runs.END)))
        self.px, self.fall = lab.px, 1 - lab.px / lab.high(247)
        self.over = {n: lab.px > lab.ema(n) for n in (50, 100, 200)}
        self.month_pct = runs.pct(lab.ret(21), lab.member)
        self.groups = sorted({names.get(c, "Other") for c in lab.cols})
        self.sector = np.array([self.groups.index(names.get(c, "Other")) for c in lab.cols])
        one = np.eye(len(self.groups), dtype="float64")[self.sector]                     # stocks x sectors
        self.sector_mean = lambda x: ((np.where(lab.member & np.isfinite(x), x, 0) @ one)
                                      / np.maximum((lab.member & np.isfinite(x)).astype(float) @ one, 1))
        many = (lab.member.astype(float) @ one) >= 5
        six = np.where(many, self.sector_mean(np.log(lab.px / lab.ago(126))), np.nan)
        rank = pd.DataFrame(six).rank(axis=1, pct=True).fillna(0.5).to_numpy()           # a sector of under five stocks is neither strong nor weak
        self.sector_rank = rank[:, self.sector]
        self.large = np.zeros(lab.px.shape, bool)                                        # in the Nifty 100 that day (no rule of the plan: the reviewers')
        hist, memo = iu.index_history("nifty_100"), {}
        for i in range(max(lab.start - 5, 0), len(lab.px)):
            m = _index_mask(hist, lab.cols, lab.dates[i], memo)
            if m is not None:
                self.large[i] = m.to_numpy(bool)
        self.sector_spread = np.nanstd(np.where(many, six, np.nan), axis=1, ddof=0)
        self.relative = {(k, b): (s - b * self.sector_mean(s)[:, self.sector]).astype("float32") if b else s
                         for k, s in search.SCORES.items() for b in SPACE["against sector"]}
        ok = lab.member & np.isfinite(lab.ema(200))
        self.breadth = (ok & self.over[200]).sum(1) / np.maximum(ok.sum(1), 1)
        day = np.where(lab.member, lab.px / lab.ago(1) - 1, np.nan)
        self.equal = np.nancumsum(np.log1p(np.nan_to_num(np.nanmean(day, axis=1))))             # the list's equal-weight line, in logs
        line = pd.Series(self.equal)
        self.market = self.equal > line.ewm(span=200, adjust=False).mean().to_numpy()
        self.year_up, self.month_up = (line.diff(250) >= 0).to_numpy(), (line.diff(21) >= 0).to_numpy()
        self.calm = 1 / np.maximum(lab.vol(60), 1e-4)
        self.march = np.array([t for t in range(lab.start, self.end) if lab.dates[t].month == 3 and (t + 1 >= len(lab.dates) or lab.dates[t + 1].month == 4)])
        self.months = lab.dates.month.to_numpy()
        self.day = (lab.dates - lab.dates[0]).days.to_numpy()
        self.years = self.day / 365


F: Field


def split(lab: sl.Lab, names: dict, seed: int, side: str) -> np.ndarray:
    """Half the stocks, the same for all time: drawn within each sector and third by traded value, so the halves are alike."""
    size = pd.Series(np.nanmean(np.where(lab.member, runs.pct(lab.med_value(60), lab.member), np.nan), axis=0)).fillna(0.5)
    third = (size.rank(pct=True) * 3 - 1e-9).astype(int)
    group = pd.Series([names.get(c, "Other") for c in lab.cols]) + third.astype(str)
    draw = pd.Series(np.random.default_rng(1000 + seed).random(len(group)))
    first = (draw.groupby(group).rank(method="first") % 2 == (seed % 2)).to_numpy()
    return first if side == "A" else ~first


def rows_for(when: str, k: int) -> np.ndarray:
    lab, step = F.lab, {"2 weeks": 10, "weekly": 5, "weekly + any day": 5}.get(when)
    if step is None:
        return sl.review_rows(lab, runs.DAYS[k])
    r = np.arange(lab.start - 1, len(lab.dates), step) + k * step // 5
    return r[r < len(lab.dates)]


def score_of(s: dict) -> np.ndarray:
    return F.relative[(s["windows"], s["vol power"], s["skip"]), s["against sector"]]


def may_buy(s: dict, i, score: np.ndarray) -> np.ndarray:
    """Which stocks may be bought at row i (or rows i): read only where it is needed, which is most of the speed."""
    lab, fall = F.lab, F.fall[i]
    ok = lab.member[i] & np.isfinite(score[i]) & (lab.silent[i] <= 5) & (fall <= s["buy within"]) & F.over[s["buy above"]][i]
    if s["not at high"]:
        ok &= fall >= s["not at high"]
    if s["no big month"]:
        ok &= F.month_pct[i] <= 0.9
    if s["no most traded"]:
        ok &= lab.pct_value[i] <= 1 - s["no most traded"]
    if s.get("no Nifty 100"):
        ok &= ~F.large[i]
    if s["no wildest"]:
        ok &= lab.pct_vol[i] <= 1 - s["no wildest"]
    if s["sector strength"]:
        ok &= F.sector_rank[i] > s["sector strength"] - 1e-9
    return ok


def simulate(s: dict, k: int, *, tax: bool = True, cost: float = 0.0015, delay: int = 1, idle: float = IDLE, gone: float = 0.5,
             cap: float = 0.15, log: list | None = None, drop: frozenset = frozenset(), gate: np.ndarray | None = None,
             by_value: tuple | None = None, limits: bool = False, end: int | None = None,
             tilt: np.ndarray | None = None, close_out: bool = False) -> pd.Series:
    """One rule set from the k-th review day: the account's close for every session. `log` collects closed trades as
    (stock, fill row, sale row, return); `drop` leaves out purchases by (stock, fill row), for "without the ten best trades".
    `gate`: a further (row, stock) condition for buying. `by_value`: the cost a side for the least, middle and most traded third, in
    place of `cost`. `tilt`: a (row, stock) amount added to the score once the score is in standard deviations. `limits`: no purchase at a close at an upper price limit, and a sale at a lower one waits for the next close.
    `close_out`: everything is sold and taxed at the end, as the site's after-tax figure is."""
    lab, px, end = F.lab, F.px, end or F.end
    thirds = np.array(by_value) if by_value else None

    def rate(j, at):
        return cost if thirds is None else thirds[np.clip(np.nan_to_num(lab.pct_value[at, j], nan=0.0) * 3 - 1e-9, 0, 2).astype(int)]
    n = max(round(s["stocks"] * F.size / 500), 5)
    cap = max(cap, 2.5 / n)
    score = score_of(s) if tilt is None else in_deviations(score_of(s)) + tilt
    average = F.over[s["sell below average"]] if s["sell below average"] else None

    def buys(i):
        ok = may_buy(s, i, score)
        return ok if gate is None else ok & gate[i]

    def whole(i, j):
        """Whether stocks j break no selling rule at rows i."""
        ok = F.fall[i, j] <= s["sell below high"]
        return ok & average[i, j] if average is not None else ok
    keep, slots = round(s["keep"] * n), max(int(s["sector cap"] * n + 1e-9), 1)
    anyday, wait = "any day" in s["when"], s["when"].endswith("wait")
    mode, state = s["market"], F.market if "200D" in s["market"] else F.year_up | F.month_up
    review = rows_for(s["when"], k)
    review = review[(review + delay >= lab.start) & (review + delay < end)]
    is_review = np.zeros(len(px), bool)
    is_review[review] = True
    march = set(F.march.tolist())
    J, U, B, E, T0 = (np.empty(0, int), np.empty(0), np.empty(0), np.empty(0), np.empty(0, int))    # stock, units, tax basis, entry price, fill row
    cash, eq, lever = 1.0, np.full(end, np.nan), 1.0
    st = lt = carry_st = carry_lt = 0.0
    t = lab.start - 1
    eq[t] = 1.0
    nexts = iter([*review.tolist(), 10 ** 9])
    due = next(nexts)
    taxes = iter([*F.march.tolist(), 10 ** 9])
    taxday = next(taxes)

    def sell(which, at, off=0.0):
        nonlocal cash, J, U, B, E, T0, st, lt
        p, c = px[at, J[which]] * (1 - off), rate(J[which], at)
        if limits and at + 1 < end:
            p = np.where(at_limit(px[at, J[which]] / px[at - 1, J[which]] - 1, -1), px[at + 1, J[which]], p)
        got = U[which] * p
        cash += (got * (1 - c)).sum()
        gain = got * (1 - c) - B[which]
        old = F.day[at] - F.day[T0[which]] > 365
        lt += gain[old].sum()
        st += gain[~old].sum()
        if log is not None:
            log.extend(zip(J[which].tolist(), T0[which].tolist(), [at] * int(which.sum()), (p * (1 - c) / (E[which] * (1 + c)) - 1).tolist(), strict=True))
        J, U, B, E, T0 = (x[~which] for x in (J, U, B, E, T0))

    def trim(part, at):
        """Sell the share `part` of each holding, and count its gain: a part-sale is taxed like a sale."""
        nonlocal cash, U, B, st, lt
        p = U * px[at, J] * part
        net = p * (1 - rate(J, at))
        gain, old = net - B * part, F.day[at] - F.day[T0] > 365
        cash += net.sum()
        lt += gain[old].sum()
        st += gain[~old].sum()
        U, B = U * (1 - part), B * (1 - part)

    def add(rupees, at):
        nonlocal cash, U, B
        c = rate(J, at)
        cash -= (rupees * (1 + c)).sum()
        U, B = U + rupees / px[at, J], B + rupees * (1 + c)

    while t < end - 1:
        stop = min(due + delay, taxday, end - 1)
        if len(J):
            seg = np.arange(t + 1, stop + 1)
            dead = (lab.silent[seg][:, J] >= 20).any(1)
            if dead.any():
                stop = int(seg[dead.argmax()])
        if anyday:                                        # the first close with a broken holding, or with an empty place and a stock for it
            look = np.arange(max(t - delay + 1, lab.start - 1), stop - delay + 1)
            if len(look):
                bad = (~whole(look[:, None], J[None, :]) & (look[:, None] >= T0[None, :])).any(1) if len(J) else np.zeros(len(look), bool)
                if len(J) < n and not wait:
                    free = np.ones(px.shape[1], bool)
                    free[J] = False
                    bad |= (buys(look) & free).any(1)
                if bad.any():
                    stop = min(stop, int(look[bad.argmax()]) + delay)
        seg = np.arange(t + 1, stop + 1)
        grow = 1 + idle * (F.years[seg] - F.years[t]) if cash > 0 else np.ones(len(seg))
        eq[seg] = cash * grow + (px[seg][:, J] @ U if len(J) else 0)
        cash *= grow[-1]
        t = stop
        i = t - delay
        if len(J):
            dead = lab.silent[t, J] >= 20
            if dead.any():
                sell(dead, t, gone)
        full = i >= 0 and is_review[i]
        if full:
            due = next(nexts)
        broken = np.zeros(len(J), bool)
        if anyday and len(J) and i >= 0:
            broken = ~whole(i, J) & (i >= T0)
        vacant = anyday and not wait and len(J) < n and i >= lab.start - 1
        if full or broken.any() or vacant:
            ok = buys(i)
            if full:
                mine = np.zeros(px.shape[1], bool)
                mine[J] = True
                able = ok.copy()
                able[J] |= lab.member[i, J] & np.isfinite(score[i, J]) & (lab.silent[i, J] <= 5) & whole(i, J)
                order = np.argsort(-np.where(able, score[i], -np.inf), kind="stable")[:able.sum()]
                used: dict[int, int] = {}
                kept = set()
                for j in order[:keep]:
                    if mine[j]:
                        g = F.sector[j]
                        if used.get(g, 0) < slots:
                            used[g] = used.get(g, 0) + 1
                            kept.add(int(j))
                out = np.array([j not in kept for j in J], bool)
            else:
                out = broken
                order = np.argsort(-np.where(ok, score[i], -np.inf), kind="stable")[:ok.sum()]
            gone_now = set(J[out].tolist())
            if out.any():
                sell(out, t)
            now = cash + (px[t, J] @ U if len(J) else 0)
            if full:
                want = 0.5 if mode.startswith("half") and not state[i] else 1.0
                if want != lever and len(J):
                    trim(np.full(len(J), 1 - want / lever), t) if want < lever else add(U * px[t, J] * (want / lever - 1), t)
                lever = want
                if s.get("reset", True) and F.months[i] in (3, 9) and len(J):
                    weight = weights(s["size"], score, i, J, n) * now * lever
                    held = U * px[t, J]
                    trim(np.maximum(1 - weight / held, 0), t)
                    add(np.maximum(weight - held, 0), t)
                elif len(J):
                    w = U * px[t, J] / now
                    over = w > cap
                    if over.any():
                        trim(np.where(over, 1 - cap / w, 0), t)
            blocked = mode.startswith("no new") and not state[i]
            room = n - len(J)
            if room > 0 and not blocked and (full or not wait):
                used = {}
                for g in F.sector[J]:
                    used[g] = used.get(g, 0) + 1
                have, picks = set(J.tolist()), []
                for j in order:
                    j = int(j)
                    if not ok[j] or j in have or j in gone_now or lab.silent[t, j] or used.get(F.sector[j], 0) >= slots or (j, t) in drop \
                            or (limits and at_limit(px[t, j] / px[t - 1, j] - 1, 1)):
                        continue
                    used[F.sector[j]] = used.get(F.sector[j], 0) + 1
                    picks.append(j)
                    if len(picks) == room:
                        break
                if picks:
                    picks = np.array(picks)
                    now = cash + (px[t, J] @ U if len(J) else 0)
                    each = weights(s["size"], score, i, picks, n) * now * lever
                    c = rate(picks, t)
                    spend = (each * (1 + c)).sum()
                    if spend > cash:                         # what there is goes to as many as can have a quarter of a place each
                        some = int(min(len(picks), 4 * max(cash, 0) / (spend / len(picks)) + 1e-9))
                        picks, each, c = picks[:some], each[:some], c if thirds is None else c[:some]
                        each = each * min(max(cash, 0) / max((each * (1 + c)).sum(), 1e-12), 1)
                    J, U, B, E, T0 = (np.concatenate(x) for x in ((J, picks), (U, each / px[t, picks]), (B, each * (1 + c)), (E, px[t, picks]), (T0, np.full(len(picks), t))))
                    cash -= (each * (1 + c)).sum()
        if t == taxday:
            taxday = next(taxes)
            if tax and t in march:
                carry_st, carry_lt = carry_st + st, carry_lt + lt
                st = lt = 0.0
                if carry_st < 0 < carry_lt:
                    x = min(-carry_st, carry_lt)
                    carry_st, carry_lt = carry_st + x, carry_lt - x
                bill = SHORT_TAX * max(carry_st, 0) + LONG_TAX * max(carry_lt, 0)
                carry_st, carry_lt = min(carry_st, 0), min(carry_lt, 0)
                gross = px[t, J] @ U if len(J) else 0.0
                short = max(bill - max(cash, 0), 0)
                if short and gross:                          # its own gain falls into the next tax year
                    trim(np.full(len(J), min(short / (1 - cost) / gross, 1)), t)
                cash -= bill
        eq[t] = cash + (px[t, J] @ U if len(J) else 0)
    if close_out and tax:
        sell(np.ones(len(J), bool), end - 1)
        short, long = st + carry_st, lt + carry_lt
        if short < 0 < long:
            short, long = min(short + long, 0), max(short + long, 0)
        eq[end - 1] = cash - SHORT_TAX * max(short, 0) - LONG_TAX * max(long, 0)
    return pd.Series(eq, index=lab.dates[:end]).dropna()


def in_deviations(x: np.ndarray) -> np.ndarray:
    """Each session's values across the list's members, less their mean, over their spread, held within three."""
    v = np.where(F.lab.member & np.isfinite(x), x, np.nan)
    return np.where(np.isfinite(x), np.clip((x - np.nanmean(v, axis=1, keepdims=True)) / np.nanstd(v, axis=1, keepdims=True, ddof=0), -3, 3), np.nan)


def at_limit(move, side: int):
    """A close-to-close move at one of NSE's price limits (5, 10, 20%); only closes are held for the whole history, so a stock that merely
    closed there counts too."""
    return np.any([np.abs(np.asarray(move) * side - x) < 0.0015 for x in (0.05, 0.10, 0.20)], axis=0)


def weights(kind: str, score, i: int, who: np.ndarray, n: int) -> np.ndarray:
    """Each stock's share of the account when bought or reset, about 1/n on average, never under half or over 1.75 times it."""
    if kind == "equal" or len(who) == 0:
        return np.full(len(who), 1 / n)
    x = F.calm[i, who]
    x = np.where(np.isfinite(x), x, np.nanmean(x) if np.isfinite(x).any() else 1.0)
    return np.clip(x / x.mean(), 0.5, 1.75) / n


def draws(count: int, seed: int = 330) -> list[dict]:
    rng, seen, out = np.random.default_rng(seed), set(), []
    while len(out) < count:
        s = {k: v[int(rng.integers(len(v)))] for k, v in SPACE.items()}
        if tuple(s.values()) not in seen:
            seen.add(tuple(s.values()))
            out.append(s)
    return out


def one(job):
    nm, s, k = job
    e = simulate(s, k)
    return nm, k, np.log(e).resample("ME").last(), float(drawdown(e).min())


def run(folder: str, key: str, out: Path, sets: int, workers: int) -> None:
    global F
    t0 = time.time()
    F = Field(folder, key)
    print(f"{key}: ready in {time.time() - t0:.0f} s", flush=True)
    todo = [*KNOWN.items(), *((str(i), s) for i, s in enumerate(draws(sets)))]
    jobs = [(nm, s, k) for nm, s in todo for k in range(5)]
    got, fall = {}, {}
    out.mkdir(parents=True, exist_ok=True)
    with get_context("fork").Pool(workers) as p:
        for c, (nm, k, m, f) in enumerate(p.imap_unordered(one, jobs, chunksize=10), 1):
            got[nm, k], fall[nm, k] = m, f
            if c % 1000 == 0 or c == len(jobs):
                print(f"{c} of {len(jobs)} runs, {time.time() - t0:.0f} s", flush=True)
    name = key.replace(":", "_")
    pd.DataFrame(got).to_pickle(out / f"curves_{name}.pkl")
    pd.Series(fall).to_pickle(out / f"fall_{name}.pkl")
    print("done", flush=True)


def check(folder: str, key: str) -> None:
    """The new account against strategy_lab's day-by-day one where both can do the same thing: no sector cap, no reset, idle cash at 0."""
    global F
    F = Field(folder, key)
    runs.L = search.L = F.lab
    search.SIZE = F.size
    plain = {"sector cap": 1.0, "reset": False}
    for nm, s in {**{k: {**v, **plain} for k, v in KNOWN.items()}, "mix, weekly": {**MIX, **plain, "when": "weekly"},
                  "mix, monthly + any day": {**MIX, **plain, "when": "monthly + any day"}}.items():
        make, o = search.held_to(s, F.size)
        for k, tax in itertools.product((0, 2), (False,)):               # before tax only: strategy_lab does not tax part-sales
            t0 = time.time()
            new = simulate(s, k, tax=tax, idle=0.0)
            t1 = time.time()
            old = F.lab.run(*make(k), end=F.end, tax=tax, **o)[0]
            gap = float((np.log(new) - np.log(old.reindex(new.index))).abs().max())
            print(f"{nm:26} day {k} tax {tax!s:5} new {sl.cagr(new) * 100:6.2f} old {sl.cagr(old) * 100:6.2f}  largest gap {gap:.1e}  {t1 - t0:.2f} s against {time.time() - t1:.2f} s", flush=True)
    for nm, s in KNOWN.items():
        print(nm, "with the sector cap and the reset, before tax, five days:", " ".join(f"{sl.cagr(simulate(s, k, tax=False, idle=0.0)) * 100:.1f}" for k in range(5)))


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("what", choices=["check", "run"])
    ap.add_argument("key")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--sets", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.what == "check":
        check(a.folder, a.key)
    else:
        run(a.folder, a.key, Path(a.out), a.sets, a.workers)
