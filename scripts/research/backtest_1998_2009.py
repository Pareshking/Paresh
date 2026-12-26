"""The four books on September 1998 to December 2009, by the plan fixed before the run (S331): docs/archive/S331_TEST_PLAN_2026-12-26.md.
Read-only research: nothing on the site imports it.

    python nse_index_rebuild/pre2010/build_prices.py RAW                       # writes nse_long_1997_2009.parquet beside RAW
    python scripts/research/backtest_1998_2009.py PRICES check                 # this account against full_test.py's: prints gaps only
    python scripts/research/backtest_1998_2009.py PRICES run OUT [full]        # every run of the plan, then its tables and verdicts;
                                                                               # `full`: a share that stops is sold at its full last price

What this account does that full_test.py's does not: whole shares, costs by date, a share that did not trade that day is neither bought nor
sold, a floor on traded value, and sectors by date. With those off the two give the same line (`check`).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import warnings
from dataclasses import dataclass, replace
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import full_report as fr  # noqa: E402
import full_test as ft  # noqa: E402
import strategy_lab as sl  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402
import strategy_lab_search as search  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FIRST, SECOND = "1998-09-01", "2000-02-01"      # the first fill of question 1, and of question 2 (the Next 50 list starts in January 2000)
COSTS = (("1998-01-01", 0.015), ("2001-01-01", 0.006), ("2004-10-01", 0.005))      # a side
LIMITS = (0.05, 0.08, 0.10, 0.16, 0.20, 0.25)
BOOKS = {"Today": dict(ema=50, keep=40, large=True, skip=0), "Sell later": dict(ema=200, keep=90, large=True, skip=0),
         "Sell later, no N100": dict(ema=200, keep=90, large=False, skip=0), "Best mix": dict(ema=200, keep=90, large=False, skip=5)}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Early:
    """The price file as the arrays the rules read, a row a session and a column a company."""

    def __init__(self, path: str, start: str):
        pre = ROOT / "nse_index_rebuild" / "pre2010"
        bp, build = _load("s331_bp", pre / "build_prices.py"), _load("s331_build", pre / "build.py")
        p = pd.read_parquet(path)
        wide = lambda c: p.pivot(index="date", columns="company", values=c)   # noqa: E731
        lab = self.lab = object.__new__(sl.Lab)
        c = lab.close = wide("adj_close").astype("float64")
        lab.dates, lab.cols, lab._memo = pd.DatetimeIndex(c.index), c.columns, {}
        lab.start = int(lab.dates.searchsorted(pd.Timestamp(start)))
        lab.px, lab.fresh = c.ffill().to_numpy(), c.notna().to_numpy()
        row = pd.DataFrame(np.where(lab.fresh, np.arange(len(c))[:, None], np.nan)).ffill().fillna(-1).to_numpy()
        lab.silent = np.arange(len(c))[:, None] - row
        lab.logret = np.log(pd.DataFrame(lab.px)).diff().to_numpy()
        lab.value = wide("value").reindex(columns=c.columns).astype("float64")
        per = lab.dates.to_period("M")
        lab.month_last = np.flatnonzero(np.r_[per[1:] != per[:-1], True])
        self.raw = wide("close").ffill().to_numpy()
        self.end = len(lab.dates)
        key, names, lists = bp.chains(), build.names(), build.timeline(build.events())
        col = {x: i for i, x in enumerate(lab.cols)}

        def fill(dated: dict[str, set[str]]) -> np.ndarray:
            out, days = np.zeros(lab.px.shape, bool), sorted(dated)
            at = np.searchsorted(np.array(days, "datetime64[D]"), lab.dates.to_numpy().astype("datetime64[D]"), side="right") - 1
            for i, k in enumerate(at):
                if k >= 0:
                    out[i, [col[x] for x in dated[days[k]] if x in col]] = True
            return out
        lab.member = fill({d: {key[t] for n in m for t in names[n]["nse_tickers"].split()} for d, m in lists.items()})
        ix = _load("s331_ix", ROOT / "nse_index_rebuild" / "main_indices" / "indices.py").timelines()
        both = [fill({d: {key[t] for ts in m.values() for t in ts.split() if t in key} for d, m in ix[i].items()}) for i in ("nifty_50", "nifty_next_50")]
        self.large = both[0] | both[1]
        gap = wide("gap_days").reindex(columns=c.columns).to_numpy()
        far = pd.Series(np.arange(len(c)), index=lab.dates)
        last = pd.DataFrame(np.where(gap > 30, far.to_numpy()[:, None], np.nan)).ffill().to_numpy()
        day = (lab.dates - lab.dates[0]).days.to_numpy()
        ended = np.where(np.isfinite(last), day[np.nan_to_num(last).astype(int)], -10 ** 6)
        self.gapped = day[:, None] - ended <= 365
        self.share = wide("market_share").reindex(columns=c.columns).fillna(0).rolling(60, min_periods=50).median().to_numpy()
        sec = wide("sector").reindex(columns=c.columns).ffill().bfill().fillna("Other")
        self.groups, codes = np.unique(sec.to_numpy().astype(str), return_inverse=True)
        self.sector = codes.reshape(sec.shape)
        search.WINDOWS = {k: search.WINDOWS[k] for k in ("live 1-3-6-9-12",)}
        search.SPACE = {**search.SPACE, "vol power": [1.0], "skip": [0, 5]}
        search.SCORES.clear()
        search.scores(lab)
        self.score = {k: search.SCORES["live 1-3-6-9-12", 1.0, k] for k in (0, 5)}
        self.fall, self.over = 1 - lab.px / lab.high(247), {n: lab.px > lab.ema(n) for n in (50, 100, 200)}
        moved = np.where(lab.member, lab.px / lab.ago(1) - 1, np.nan)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)     # the days before the first list have no member
            line = pd.Series(np.nancumsum(np.log1p(np.nan_to_num(np.nanmean(moved, axis=1)))))
        self.market = line > line.ewm(span=200, adjust=False).mean()
        self.day, self.months = day, lab.dates.month.to_numpy()
        self.cost = np.zeros(len(c))
        for d, x in COSTS:
            self.cost[lab.dates >= d] = x
        self.march = {t for t in range(lab.start, self.end - 1) if self.months[t] == 3 and self.months[t + 1] == 4}
        # Doubtful data (plan, section 6): shares barred for good, and for a year after a fall nobody explains
        bad = np.zeros(lab.px.shape, bool)
        a = pd.read_csv(pre / "actions.csv", keep_default_na=False)
        loose = {"CONCOR", "HINDSYNTEX", "HINDALLOYS", "HINDZINC", "LLOYDMETAL", "NEPCMICON", "PRAKASH", "PRIMESEC", "STERLINHOL"}
        self.unmatched = sorted(t for t in loose if t not in key)
        for t in {*a.loc[a["note"] == "inferred", "ticker"], *loose}:
            if key.get(t) in col:
                bad[:, col[key[t]]] = True
        f = pd.read_csv(pre / "falls_to_explain.csv", parse_dates=["date"])
        for r in f[f["status"] == "within_limit"].itertuples():
            if key.get(r.ticker) in col:
                at = int(lab.dates.searchsorted(r.date))
                bad[at:int(lab.dates.searchsorted(r.date + pd.Timedelta(days=365))), col[key[r.ticker]]] = True
        self.doubt = bad


E: Early


@dataclass(frozen=True)
class Run:
    """One account. The defaults are the plan's; the rest is what it asks to see beside them."""
    book: str = "Today"
    k: int = 0
    start: str = FIRST
    floor: float = 10.0
    money: float | None = 100_000.0     # None: parts of a share allowed
    flat: float | None = None           # one cost a side for all dates
    dearer: float = 1.0
    tax: bool = True
    gone: float = 0.5
    delay: int = 1
    slots: int = 8
    limits: bool = False
    doubt: bool = False                 # leave the doubtful shares out
    stale: bool = False                 # trade at an old price, as full_test.py does (check only)
    idle: float = 0.05
    drop: tuple = ()                    # (stock, first row, last row): not bought between them


def simulate(r: Run, log: list | None = None, facts: dict | None = None) -> pd.Series:
    b, lab, px, end, d = BOOKS[r.book], E.lab, E.lab.px, E.end, r.delay
    n = b.get("n", 20)
    slots, cap = (int(0.4 * n + 1e-9) if r.slots == 8 else r.slots), max(0.15, 2.5 / n)
    score, over = E.score[b["skip"]], E.over[b["ema"]]
    cost = (np.full(end, r.flat) if r.flat is not None else E.cost) * r.dearer
    whole = r.money is not None
    start = int(lab.dates.searchsorted(pd.Timestamp(r.start)))
    review = lab.month_last - 1 - runs.DAYS[r.k]
    review = set(review[(review + d >= start) & (review + d < end)].tolist())
    shut = np.zeros(px.shape[1], int)
    cash = r.money or 1.0
    U, B, P, T0 = {}, {}, {}, {}                    # adjusted units, tax basis, entry price with cost, fill row
    waiting: set[int] = set()                       # to be sold on the next day they trade
    st = lt = carry_st = carry_lt = 0.0
    eq = np.full(end, np.nan)
    eq[start - 1] = cash
    barred: dict[int, list] = {}
    for j, x, y in r.drop:
        barred.setdefault(j, []).append((x, y))

    def can(t, j):
        return r.stale or lab.fresh[t, j]

    def held(t):
        return sum(u * px[t, j] for j, u in U.items())

    def count(gain, t, j):
        nonlocal st, lt
        if E.day[t] - E.day[T0[j]] > 365:
            lt += gain
        else:
            st += gain

    def sell(j, t, off=0.0):
        nonlocal cash
        p = px[t, j] * (1 - off)
        got = U[j] * p * (1 - cost[t])
        cash += got
        count(got - B[j], t, j)
        if log is not None:
            log.append((j, T0[j], t, got / U[j] / P[j] - 1, off > 0))
        for x in (U, B, P, T0):
            del x[j]
        waiting.discard(j)

    def trim(j, t, rupees):
        """Sell about `rupees` of a holding; the gain is taxed like a sale's."""
        nonlocal cash
        ratio = E.raw[t, j] / px[t, j]              # raw shares are units over this
        u = rupees / px[t, j]
        if whole:
            u = np.floor(u / ratio + 1e-9) * ratio
        if u <= 0:
            return
        got = u * px[t, j] * (1 - cost[t])
        part = u / U[j]
        cash += got
        count(got - B[j] * part, t, j)
        U[j] -= u
        B[j] *= 1 - part

    def buy(j, t, rupees):
        """Spend up to `rupees`, before cost, on a new or a held share. Returns whether anything was bought."""
        nonlocal cash
        ratio = px[t, j] / E.raw[t, j]
        u = rupees / px[t, j]
        if whole:
            u = np.floor(min(rupees, cash / (1 + cost[t])) / E.raw[t, j] + 1e-9) / ratio
        if u <= 0:
            return False
        paid = u * px[t, j] * (1 + cost[t])
        if j not in U:
            U[j], B[j], P[j], T0[j] = 0.0, 0.0, px[t, j] * (1 + cost[t]), t
        U[j] += u
        B[j] += paid
        cash -= paid
        return True

    for t in range(start, end):
        if cash > 0:
            cash *= 1 + r.idle * (E.day[t] - E.day[t - 1]) / 365
        for j in [j for j in U if lab.silent[t, j] >= 20]:
            sell(j, t, r.gone)
        for j in [j for j in waiting if can(t, j)]:
            sell(j, t)
        i = t - d
        if i in review:
            s = score[i]
            base = lab.member[i] & np.isfinite(s) & (lab.silent[i] <= 5)
            ok = base & (E.fall[i] <= b.get("within", 0.20)) & E.over[b.get("buy", 50)][i]
            if b.get("market") and not E.market[i]:
                ok &= False
            if not r.stale:
                ok &= ~E.gapped[i]
            if r.floor:
                ok &= E.share[i] >= r.floor
            if not b["large"]:
                ok &= ~E.large[i]
            if r.doubt:
                ok &= ~E.doubt[i]
            stay = base & (E.fall[i] <= b.get("low", 0.20)) & over[i]
            mine = np.zeros(len(s), bool)
            mine[list(U)] = True
            able = ok | (stay & mine)
            order = np.argsort(-np.where(able, s, -np.inf), kind="stable")[:able.sum()]
            used, kept = shut.copy(), set()
            for j in order[:b["keep"]]:
                g = E.sector[i, j]
                if mine[j] and used[g] < slots:
                    used[g] += 1
                    kept.add(int(j))
            gone_now = {j for j in U if j not in kept}
            for j in list(gone_now):
                low = r.limits and _limit(px[t, j] / px[t - 1, j] - 1, -1)
                if can(t, j) and not low:
                    sell(j, t)
                else:
                    waiting.add(j)
            waiting -= kept
            now = cash + held(t)
            if E.months[i] in (3, 9):
                for j in [j for j in U if j not in waiting and can(t, j)]:
                    trim(j, t, max(U[j] * px[t, j] - now / n, 0))
                for j in [j for j in U if j not in waiting and can(t, j)]:
                    short = now / n - U[j] * px[t, j]
                    if short > 0:
                        buy(j, t, short)
            else:
                for j in [j for j in U if j not in waiting and can(t, j)]:
                    if U[j] * px[t, j] > cap * now:
                        trim(j, t, U[j] * px[t, j] - cap * now)
            room = n - len(U)
            if facts is not None:
                facts.setdefault("could be bought", []).append(int(ok.sum()))
            if room > 0:
                used = shut.copy()
                for j in U:
                    used[E.sector[i, j]] += 1
                now, picks = cash + held(t), []
                for j in order:
                    j = int(j)
                    g = E.sector[i, j]
                    if not ok[j] or j in U or j in gone_now or lab.silent[t, j] or used[g] >= slots:
                        continue
                    if (whole and E.raw[t, j] > now / n) or any(x <= t <= y for x, y in barred.get(j, ())):
                        continue
                    if r.limits and _limit(px[t, j] / px[t - 1, j] - 1, 1):
                        continue
                    used[g] += 1
                    picks.append(j)
                    if len(picks) == room:
                        break
                if picks:
                    each = now / n
                    spend = each * (1 + cost[t]) * len(picks)
                    if spend > cash:                # what there is goes to as many as can have a quarter of a place each
                        picks = picks[:int(min(len(picks), 4 * max(cash, 0) / (each * (1 + cost[t])) + 1e-9))]
                        each *= min(max(cash, 0) / max(each * (1 + cost[t]) * len(picks), 1e-12), 1)
                    for j in picks:
                        buy(j, t, each)
        if r.tax and t in E.march:
            carry_st, carry_lt, st, lt = carry_st + st, carry_lt + lt, 0.0, 0.0
            if carry_st < 0 < carry_lt:
                x = min(-carry_st, carry_lt)
                carry_st, carry_lt = carry_st + x, carry_lt - x
            bill = ft.SHORT_TAX * max(carry_st, 0) + ft.LONG_TAX * max(carry_lt, 0)
            carry_st, carry_lt = min(carry_st, 0), min(carry_lt, 0)
            short, gross = max(bill - max(cash, 0), 0), held(t)
            if short and gross:
                part = min(short / (1 - cost[t]) / gross, 1)
                for j in list(U):
                    u = U[j] * part
                    got = u * px[t, j] * (1 - cost[t])
                    cash += got
                    count(got - B[j] * part, t, j)
                    U[j] -= u
                    B[j] *= 1 - part
            cash -= bill
        eq[t] = cash + held(t)
    if facts is not None:
        facts["open"] = [(j, T0[j], end - 1, px[end - 1, j] / P[j] - 1, False) for j in U]
        facts["cash"] = cash / eq[end - 1]
    return pd.Series(eq, index=lab.dates).dropna()


def _limit(move: float, side: int) -> bool:
    return any(abs(move * side - x) < 0.0015 for x in LIMITS)


# ── the same account as full_test.py's, when the period's own rules are off ───

def check() -> None:
    """Prints the largest gap between the two accounts' lines and nothing about their returns."""
    f = object.__new__(ft.Field)
    lab = f.lab = E.lab
    ft.F, f.size, f.key, f.end = f, 500, "nifty_500", E.end
    f.px, f.fall, f.over, f.large = lab.px, E.fall, E.over, E.large
    f.sector, f.groups = E.sector[-1], list(E.groups)
    E.sector = np.broadcast_to(E.sector[-1], E.sector.shape)
    f.relative = {("live 1-3-6-9-12", 1.0, k): None for k in ()} | {(("live 1-3-6-9-12", 1.0, k), 0.0): v for k, v in E.score.items()}
    f.march, f.months, f.day, f.years = np.array(sorted(E.march)), E.months, E.day, E.day / 365
    f.market = f.year_up = f.month_up = np.ones(len(lab.px), bool)
    for name, b in BOOKS.items():
        s = {**ft.LIVE, "sell below average": b["ema"], "keep": b["keep"] / 20, "no Nifty 100": not b["large"], "skip": b["skip"]}
        for k in (0, 3):
            for tax in (False, True):
                old = ft.simulate(s, k, tax=tax, idle=0.0)
                new = simulate(Run(name, k, floor=0, money=None, flat=0.0015, tax=tax, stale=True, idle=0.0))
                gap = np.log(new) - np.log(old.reindex(new.index))
                step = gap.diff().abs()
                print(f"{name:22} day {k} tax {tax!s:5} largest gap {gap.abs().max():.1e}, at the end {abs(gap.iloc[-1]):.1e}; days it moves by over 0.0005: "
                      + ", ".join(f"{d:%d %b %Y} {x:.4f}" for d, x in step[step > 5e-4].items()), flush=True)



# ── the plan's runs, tables and verdicts ─────────────────────────────────────

ASKED = {   # what is run beside the main account: the plan's sections 2 to 6
    "main": {}, "before tax": {"tax": False}, "filter off": {"floor": 0.0}, "filter 40": {"floor": 40.0}, "cost 0.3%": {"flat": 0.0015},
    "costs half as high again": {"dearer": 1.5}, "Rs 50,000": {"money": 50_000.0}, "Rs 3 lakh": {"money": 300_000.0}, "any size": {"money": None},
    "stopped share at its full last price": {"gone": 0.0}, "filled a day late": {"delay": 2}, "no trade at a price limit": {"limits": True},
    "no cost, no tax (added after the first look)": {"flat": 0.0, "tax": False}, "no sector limit": {"slots": 20}, "doubtful data left out": {"doubt": True}}
SETS = [(b, FIRST) for b in ("Today", "Sell later")] + [(b, SECOND) for b in BOOKS]


def job(r: tuple[str, Run]):
    log, facts = [], {}
    return r[0], r[1], simulate(r[1], log, facts), log, facts


def yearly(e: pd.Series) -> float:
    return 100 * ((e.iloc[-1] / e.iloc[0]) ** (365.25 / (e.index[-1] - e.index[0]).days) - 1)


def equal(start: str, floor: float) -> pd.Series:
    """The members of each month end held equally for the next month, before costs. A share that stops keeps its last price."""
    ends = E.lab.month_last
    ends = ends[E.lab.dates[ends] >= pd.Timestamp(start) - pd.Timedelta(days=5)]
    out = []
    for a, b in zip(ends[:-1], ends[1:]):
        who = E.lab.member[a] & (E.lab.silent[a] <= 5) & (E.share[a] >= floor)
        out.append(np.mean(E.lab.px[b, who] / E.lab.px[a, who]))
    return pd.Series(np.log(out), index=E.lab.dates[ends[1:]]).resample("ME").last()


def run(out: Path, gone: float) -> None:
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(nm, Run(b, k, st, **{"gone": gone, **kw})) for nm, kw in ASKED.items() for b, st in SETS for k in range(5)]
    with get_context("fork").Pool(4) as p:
        got = {(nm, r.book, r.start, r.k): (r, e, log, f) for nm, r, e, log, f in p.imap_unordered(job, jobs, chunksize=4)}
        again = []
        for b, st in SETS:
            for k in range(5):
                r, _, log, f = got["main", b, st, k]
                best = sorted(log + f["open"], key=lambda x: -x[3])[:10]
                again.append(("without its ten best trades", replace(r, drop=tuple((j, x, y) for j, x, y, *_ in best))))
        for nm, r, e, log, f in p.imap_unordered(job, again, chunksize=4):
            got[nm, r.book, r.start, r.k] = (r, e, log, f)
    pd.to_pickle({k: v[1:] for k, v in got.items()}, out / "runs.pkl")
    report(out)


def report(out: Path) -> None:
    got = pd.read_pickle(out / "runs.pkl")
    names = [*ASKED, "without its ten best trades"]
    pd.set_option("display.width", 220)
    show = lambda title, d: print(f"\n## {title}\n{pd.DataFrame(d).round(1).to_string()}", flush=True)   # noqa: E731
    lines = lambda nm, b, st: [got[nm, b, st, k][0] for k in range(5)]   # noqa: E731
    month = lambda nm, b, st: pd.concat([np.log(e).resample("ME").last() for e in lines(nm, b, st)], axis=1).mean(axis=1).diff().fillna(0)   # noqa: E731
    fallen = lambda e: 100 * drawdown(e).min()   # noqa: E731
    lab, verdicts, key = E.lab, {}, _load("s331_bp", ROOT / "nse_index_rebuild" / "pre2010" / "build_prices.py").chains()
    for st, books in ((FIRST, ["Today", "Sell later"]), (SECOND, list(BOOKS))):
        print(f"\n# From {st}")
        show("% a year after tax, five review days averaged (one line: before tax)", {b: {nm: np.mean([yearly(e) for e in lines(nm, b, st)]) for nm in names} for b in books})
        head = {}
        for b in books:
            es, logs = lines("main", b, st), [got["main", b, st, k][1] for k in range(5)]
            x = pd.DataFrame([t for log in logs for t in log], columns=["j", "buy", "sell", "ret", "gone"])
            facts, span = [got["main", b, st, k][2] for k in range(5)], (es[0].index[-1] - es[0].index[0]).days / 365.25
            head[b] = {"lowest review day": min(map(yearly, es)), "highest": max(map(yearly, es)), "deepest fall": np.mean([fallen(e) for e in es]),
                       "longest below an old high, days": np.mean([fr.spells(e) for e in es]),
                       "worst month": np.mean([100 * e.resample("ME").last().pct_change().min() for e in es]), "worst quarter": np.mean([100 * e.resample("QE").last().pct_change().min() for e in es]),
                       "trades a year": len(x) / 5 / span, "won %": 100 * (x.ret > 0).mean(), "average gain": 100 * x.ret[x.ret > 0].mean(), "average loss": 100 * x.ret[x.ret <= 0].mean(),
                       "sold at half price, a run": x.gone.sum() / 5, "Mar 2000 to Sep 2001": np.mean([100 * (e[:"2001-09"].iloc[-1] / e[:"2000-02"].iloc[-1] - 1) for e in es]),
                       "Jan 2008 to Mar 2009": np.mean([100 * (e[:"2009-03"].iloc[-1] / e[:"2007"].iloc[-1] - 1) for e in es]),
                       "rankings with under 20 to buy, %": 100 * np.mean([np.mean(np.array(f["could be bought"]) < 20) for f in facts]), "end of the account, Rs": np.mean([e.iloc[-1] for e in es])}
        show("Return, pain and trades (the main account)", head)
        ms = {b: month("main", b, st) for b in books}
        ms |= {"all members equally": equal(st, 0), "all that pass the filter": equal(st, 10)}
        ms = pd.DataFrame(ms)
        show("Each year, % after tax (the equal lists without cost or tax)", 100 * (np.exp(ms.groupby(ms.index.year).sum()) - 1))
        show("% a year, whole period", pd.Series({c: 100 * (np.exp(ms[c].mean() * 12) - 1) for c in ms}))
        pairs = [("Sell later", "Today")] if st == FIRST else [("Best mix", "Sell later"), ("Sell later, no N100", "Sell later"), ("Best mix", "Sell later, no N100"), ("Sell later", "Today")]
        for new, old in pairs:
            gap = ms[new] - ms[old]
            draw = gap.to_numpy()[fr.resamples(len(gap))].mean(1) * 1200
            lead = {nm: float(np.mean([yearly(a) - yearly(b) for a, b in zip(lines(nm, new, st), lines(nm, old, st))])) for nm in names}
            days = [yearly(a) - yearly(b) for a, b in zip(lines("main", new, st), lines("main", old, st))]
            half = 1200 * gap[:"2003"].mean(), 1200 * gap["2004":].mean()
            ahead = 100 * (draw > 0).mean()
            deeper = head[old]["deepest fall"] - head[new]["deepest fall"]
            tests = {"1 ahead in 90% of histories": ahead >= 90, "2 ahead in both halves": min(half) > 0, "3 ahead on 4 of 5 days": sum(x > 0 for x in days) >= 4,
                     "4 filter off and at 40": min(lead["filter off"], lead["filter 40"]) > 0, "5 at 0.3%": lead["cost 0.3%"] > 0,
                     "6 without ten best trades": lead["without its ten best trades"] > 0, "7 fall no more than 3 deeper": deeper <= 3, "8 doubtful data out": lead["doubtful data left out"] > 0}
            verdict = "SUPPORTED" if all(tests.values()) else "AGAINST" if ahead <= 10 and max(half) < 0 else "CANNOT TELL"
            print(f"\n## {new} against {old}: {verdict}\nlead {lead['main']:.1f} a year, t {1200 * gap.mean() / draw.std(ddof=0):.1f}, ahead in {ahead:.0f}% of histories; halves {half[0]:.1f} and {half[1]:.1f}; "
                  f"days {[round(float(x), 1) for x in days]}; fall {deeper:.1f} deeper\nleads {json.dumps({k: round(v, 1) for k, v in lead.items()})}\ntests {({k: bool(v) for k, v in tests.items()})}")
            verdicts[f"{new} / {old} / {st}"] = verdict
    print("\n## Ten best trades of the first review day, against NSE's own closes")
    act = pd.read_csv(ROOT / "nse_index_rebuild" / "pre2010" / "actions.csv", parse_dates=["date"])
    for b, st in SETS[:2] + SETS[-1:]:
        _, log, f = got["main", b, st, 0]
        for j, x, y, ret, _ in sorted(log + f["open"], key=lambda v: -v[3])[:10]:
            c = lab.cols[j]
            within = act[(act.ticker.map(key) == c) & (act.date > lab.dates[x]) & (act.date <= lab.dates[y])]
            print(f"{b:12} {c:12} {lab.dates[x]:%d %b %Y} {E.raw[x, j]:>9.2f} -> {lab.dates[y]:%d %b %Y} {E.raw[y, j]:>9.2f}  {100 * ret:6.0f}%  actions within: " + ("; ".join(f"{a.date:%d %b %Y} {a.factor:g}" for a in within.itertuples()) or "none"))
    print("\n", verdicts)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    E = Early(sys.argv[1], FIRST)
    if E.unmatched:
        print("not matched:", E.unmatched)
    if sys.argv[2] == "check":
        check()
    elif sys.argv[2] == "run":
        run(Path(sys.argv[3]), 0.0 if sys.argv[4:] == ["full"] else 0.5)
    elif sys.argv[2] == "report":
        report(Path(sys.argv[3]))
