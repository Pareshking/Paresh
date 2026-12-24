"""S327's tests on scripts/research/strategy_lab.py: better momentum rules, buying dips against chance, and what else a
long-only investor could hold beside momentum (user, 24 Dec 2026). Read-only research.

    python scripts/research/strategy_lab_runs.py DIR momentum nifty_500 [--share 0.04]
    python scripts/research/strategy_lab_runs.py DIR floors nifty_500     (buys only above a share of that day's market)
    python scripts/research/strategy_lab_runs.py DIR comebacks nifty_500  (stocks that left the top and came back)
    python scripts/research/strategy_lab_runs.py DIR dips nifty_500
    python scripts/research/strategy_lab_runs.py DIR others            (needs nse_raw_pack.parquet for gold)

DIR holds the release files nse_long_close.parquet and nse_long_value.parquet. Holdings and the keep rank are a share of
the list (user: "have a proportional test not like buying 20 stocks from Nifty 50"): 4% of the Nifty 500 is the record's 20.
Every rule runs on five review days, the site's own and 4, 8, 12 and 16 sessions before it, and the average is printed.
"""
from __future__ import annotations

import argparse
import logging
import sys
import warnings
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import strategy_lab as sl  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

LISTS = {"nifty_100": (100, "2010-01-01"), "nifty_midcap_150": (150, "2016-04-01"), "nifty_smallcap_250": (250, "2016-04-01"),
         "nifty_500": (500, "2010-01-01"), "nifty_total_market": (750, "2021-11-01")}
DAYS, END = (0, 4, 8, 12, 16), "2026-12-01"
MID = {3: 0.25, 6: 0.50, 9: 0.25}
L: sl.Lab
RULES: dict = {}


def pct(x, who):
    """Each row's percentile among that day's members."""
    return pd.DataFrame(np.where(who, x, np.nan)).rank(axis=1, pct=True).to_numpy()


def momentum_rules(share: float, size: int) -> dict:
    n = max(round(size * share), 3)
    small, calm = pct(L.med_value(60), L.member) <= 0.8, pct(L.vol(60), L.member) <= 0.8
    later = dict(n=n, keep=round(4.5 * n), exit_ema=200)
    k = {"today": dict(n=n, keep=2 * n), "sell later": later, "later, skip most traded": dict(**later, gate=lambda i: small[i]),
         "later, skip wildest": dict(**later, gate=lambda i: calm[i]), "later, skip both": dict(**later, gate=lambda i: (small & calm)[i]),
         "later, skip most traded, 3-6-9": dict(**later, gate=lambda i: small[i], weights=MID)}
    return {nm: (sl.momentum_rule(L, **v), dict(n=n, cap=max(0.15, 2.5 / n))) for nm, v in k.items()}


def floor_rules(size: int, share: float = 0.04) -> dict:
    """Buys only above a traded value set by that day's own market (user, 24 Dec 2026: "We cannot compare today's
    liquidity with past"): Rs 10 or 20 crore of today is scaled by the list's middle stock, then against now."""
    n, value = max(round(size * share), 3), L.med_value(60)
    place = pct(value, L.member)
    middle = pd.Series(np.nanmedian(np.where(L.member, value, np.nan), axis=1)).ffill().to_numpy()
    then = (middle / np.nanmean(middle[-20:]))[:, None]
    later = dict(n=n, keep=round(4.5 * n), exit_ema=200)
    out = {}
    for floor, ok in {"no floor": value >= 0, "Rs 10 cr of today": value >= 10 * then, "Rs 20 cr of today": value >= 20 * then,
                      "busier half": place > 0.5}.items():
        for nm, k, may in (("today", dict(n=n, keep=2 * n), ok), ("later", later, ok), ("later, skip", later, ok & (place <= 0.8))):
            out[f"{floor}: {nm}"] = (sl.momentum_rule(L, **k, gate=lambda i, may=may: may[i]), dict(n=n, cap=max(0.15, 2.5 / n)))
    return out


def lead(got: dict, a: str, b: str) -> str:
    """Rule a's monthly lead over rule b, the five days averaged: points a year and its t, whole and by half."""
    m = [pd.concat([got[nm, d][0].resample("ME").last().pct_change() for d in DAYS], axis=1).mean(axis=1) for nm in (a, b)]
    x = (m[0] - m[1]).dropna()
    parts = {"all": x, "to 2017": x[x.index < "2018"], "from 2018": x[x.index >= "2018"]}
    return "; ".join(f"{k} {v.mean() * 1200:+.1f} (t {v.mean() / v.std(ddof=0) * len(v) ** 0.5:.1f})" for k, v in parts.items() if len(v) > 24)


def comeback_flags(rows: list, top: int = 20, back: int = 12) -> list:
    """Each review's stocks by how they got there (user, 24 Dec 2026: "stocks from top momentum slips out and come back even
    more stronger"). comeback: in the top `top`, then past twice that rank or failing a filter, within `back` reviews;
    stronger: a comeback priced above its highest close up to the review it was last in the top; new: not in the top for `back`."""
    ema, high = L.ema(50), L.high(247)
    place = np.full((len(rows), len(L.cols)), np.inf)
    for k, i in enumerate(rows):
        s = L.momentum(i)
        ok = L.member[i] & np.isfinite(s) & (L.silent[i] <= 5) & (L.px[i] >= 0.8 * high[i]) & (L.px[i] > ema[i])
        order = np.argsort(-np.where(ok, s, -np.inf))[:ok.sum()]
        place[k, order] = np.arange(1, len(order) + 1)
    inside, away, px, out = place <= top, place > 2 * top, L.px[rows], []
    for k in range(len(rows)):
        first = max(k - back, 0)
        left, was = np.full(len(L.cols), -1), np.full(len(L.cols), -1)
        for b in range(first, k):
            left[away[b]] = b
        for b in range(first, k):
            was = np.where(inside[b] & (b < left), b, was)
        comeback = was >= 0
        best = np.array([np.nanmax(px[first:w + 1, j]) if w >= 0 else np.inf for j, w in enumerate(was)])
        out.append({"place": place[k], "comeback": comeback, "stronger": comeback & (px[k] > best),
                    "new": ~inside[first:k].any(0), "stayed": inside[k - 1] if k else np.zeros(len(L.cols), bool)})
    return out


def comeback_rules() -> dict:
    """What each kind returned afterwards is printed first; then "sell later" with comebacks (or new names) preferred, only and refused."""
    end, kinds, seen = int(L.dates.searchsorted(pd.Timestamp(END))), {}, []
    for d in DAYS:
        rows = [int(i) for i in sl.review_rows(L, d) if L.start - 1 <= i < end]
        flags = comeback_flags(rows)
        for i, f in zip(rows, flags, strict=True):
            kinds.setdefault(i, f)
        for k in range(12, len(rows) - 1):
            f = flags[k]
            for j in np.flatnonzero(f["place"] <= 20):
                kind = next((n for n in ("stayed", "comeback", "new") if f[n][j]), "wobbled")
                seen.append((kind, *[L.px[rows[k + h] + 1, j] / L.px[rows[k] + 1, j] - 1 if k + h < len(rows) else np.nan for h in (1, 3, 6, 12)]))
    x = pd.DataFrame(seen, columns=["kind", "1M", "3M", "6M", "12M"])
    print("average return after a review, %, by how the stock got into the top 20:")
    print((x.groupby("kind").mean() * 100).round(1).assign(share=x.kind.value_counts(normalize=True).round(2)).to_string(), "\n")
    later, o, none = dict(n=20, keep=90, exit_ema=200), dict(n=20, cap=0.15), np.zeros(len(L.cols), bool)

    def is_(kind, i):
        return kinds[i][kind] if i in kinds else none

    def first(kind, within=60):
        base = sl.momentum_rule(L, **later)

        def signal(i, held):
            kept, buys = base(i, held)
            head = [j for j in buys[:within] if is_(kind, i)[j]]
            return kept, head + [j for j in buys if j not in set(head)]
        return signal, o
    return {"today": (sl.momentum_rule(L, n=20, keep=40), o), "sell later": (sl.momentum_rule(L, **later), o),
            "comebacks first": first("comeback"), "stronger comebacks first": first("stronger"), "new names first": first("new"),
            "no comebacks": (sl.momentum_rule(L, **later, gate=lambda i: ~is_("comeback", i)), o),
            "only comebacks": (sl.momentum_rule(L, **later, gate=lambda i: is_("comeback", i)), o)}


def dip_rules(size: int, share: float = 0.05) -> dict:
    """Dips and chance from one pool: above the 200-day average, the calmer half, the stronger half, not the most traded."""
    from src.engine import backtest_page as bp
    n, who, shape = max(round(size * share), 4), L.member & (L.silent <= 2), L.px.shape
    up = L.px > L.sma(200)
    strong = pct(L.ago(21) / L.ago(252) - 1, who)
    calm = pct(L.vol(63), who)
    pool = up & (calm <= 0.5) & (strong >= 0.5) & (pct(L.med_value(60), who) <= 0.8)
    ind = bp.industry_map(L.cols, bp.index_file_industries())[0]
    codes = pd.Categorical([ind[c] for c in L.cols]).codes
    dip = np.where(who, L.ret(21), np.nan)
    rel = np.full(shape, np.nan)
    for c in np.unique(codes):
        at = codes == c
        enough = np.isfinite(dip[:, at]).sum(1) >= 4
        rel[:, at] = dip[:, at] - np.where(enough, np.nanmean(dip[:, at], 1), np.nanmean(dip, 1))[:, None]
    old = pct(L.ago(250) / L.ago(1000) - 1, who)

    def rule(score, may, stay=None, band=None):
        place = pct(score, who) if band else None

        def signal(i, held):
            ok = who[i] & np.isfinite(score[i]) & (True if may is None else may[i])
            keep = {j for j in held if (stay[i, j] if stay is not None else band is not None and place[i, j] <= band)}
            return keep, [int(j) for j in np.argsort(np.where(ok, score[i], np.inf))[:ok.sum()]]
        return signal, dict(n=n)

    any_order = [np.random.default_rng(k).random(shape) for k in range(4)]
    return {"plain losers, 1 month": rule(dip, None), "losers against their industry": rule(rel, None, band=0.5),
            "dips in the pool, 1 month": rule(rel, pool),
            **{f"chance {k}, 1 month": rule(a, pool) for k, a in enumerate(any_order)},
            "dips in the pool, held while low": rule(rel, pool, band=0.5),
            **{f"chance {k}, held while in the pool": rule(a, pool, stay=pool) for k, a in enumerate(any_order)},
            "strongest in the pool": rule(-strong, pool, stay=pool),
            "old losers back above 200D": rule(old, up & (calm <= 0.7), stay=up),
            "calmest": rule(L.vol(250), None, band=0.2)}


def one(job):
    nm, d = job
    signal, o = RULES[nm]
    end = int(L.dates.searchsorted(pd.Timestamp(END)))
    return nm, d, *L.run(signal, sl.review_rows(L, d), end=end, **o)


def table(rules: dict, workers: int) -> dict:
    RULES.update(rules)
    got = {}
    with get_context("fork").Pool(workers) as p:      # the workers read L and RULES as they stand here
        for nm, d, e, x in p.imap_unordered(one, [(n, d) for n in rules for d in DAYS]):
            got[nm, d] = e, x
    first = next(iter(rules))
    print("rule".ljust(36), "a year   vol  Sharpe  fall   10-17  18-26  20-26  turnover  days ahead of the first rule")
    for nm in rules:
        es = [got[nm, d][0] for d in DAYS]
        r = pd.concat([e.pct_change() for e in es], axis=1)
        part = [np.mean([sl.cagr(sl.cut(e, a, b)) for e in es]) * 100 if es[0].index[0] <= pd.Timestamp(a) else np.nan
                for a, b in (("2010-01-01", "2017-12-31"), ("2018-01-01", END), ("2020-01-01", END))]
        y, v = np.mean([sl.cagr(e) for e in es]), r.std(ddof=0).mean() * 252 ** 0.5
        ahead = sum(sl.cagr(got[nm, d][0]) > sl.cagr(got[first, d][0]) for d in DAYS)
        print(nm.ljust(36), f"{y * 100:5.1f} {v * 100:6.1f} {(y - sl.RF) / v:6.2f} {np.mean([drawdown(e).min() for e in es]) * 100:6.1f}  "
              + " ".join(f"{q:6.1f}" for q in part) + f" {np.mean([got[nm, d][1]['turn_yr'] for d in DAYS]):8.1f} {ahead:6d}")
    return got


def gold(folder: str) -> pd.Series:
    """GOLDBEES on NSE, its 100-for-1 split of 19 Dec 2019 taken out."""
    raw = pd.read_parquet(f"{folder}/nse_raw_pack.parquet", filters=[("symbol", "==", "GOLDBEES")], columns=["date", "close"])
    s = raw.set_index("date").close.sort_index()
    for d in s.index[s.pct_change() < -0.4]:
        s.loc[: d - pd.Timedelta(days=1)] /= round(s.shift(1)[d] / s[d])
    return s


def mix(parts: list[pd.Series], weights: list[float]) -> pd.Series:
    """Held together and brought back to `weights` at each year's first session."""
    r = pd.concat(parts, axis=1).ffill().dropna().pct_change().fillna(0)
    w, v = np.array(weights, float), [1.0]
    for i in range(1, len(r)):
        w = w * (1 + r.iloc[i].to_numpy()) if r.index[i].year == r.index[i - 1].year else np.array(weights) * (1 + r.iloc[i].to_numpy())
        v.append(v[-1] * w.sum())
        w = w / w.sum()
    return pd.Series(v, index=r.index)


def others(folder: str, workers: int) -> None:
    got = table({**momentum_rules(0.04, 500), **dip_rules(500)}, workers)

    def five(nm):
        return (1 + pd.concat([got[nm, d][0].pct_change() for d in DAYS], axis=1).mean(axis=1).fillna(0)).cumprod()
    new = five("later, skip most traded, 3-6-9")
    g = gold(folder).reindex(new.index).ffill()
    sides = {"dips": five("dips in the pool, held while low"), "old losers": five("old losers back above 200D"), "gold": g}
    month = pd.concat([new.rename("new"), *[s.rename(k) for k, s in sides.items()]], axis=1).resample("ME").last().pct_change().dropna()
    print("\nmonthly correlation with the new rule:", month.corr()["new"].round(2).to_dict())
    print("its 20 worst months, average %:", (month.nsmallest(20, "new").mean() * 100).round(1).to_dict())
    for k, s in sides.items():
        for w in (0.2, 0.3):
            e = mix([new, s], [1 - w, w])
            v = e.pct_change().std(ddof=0) * 252 ** 0.5
            print(f"{1 - w:.0%} new rule, {w:.0%} {k}: {sl.cagr(e):.1%} a year, volatility {v:.1%}, fall {drawdown(e).min():.1%}, Sharpe {(sl.cagr(e) - sl.RF) / v:.2f}")


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    a = argparse.ArgumentParser()
    a.add_argument("dir")
    a.add_argument("what", choices=("momentum", "floors", "comebacks", "dips", "others"))
    a.add_argument("key", nargs="?", default="nifty_500", choices=LISTS)
    a.add_argument("--share", type=float, default=0.04)
    a.add_argument("--workers", type=int, default=4)
    o = a.parse_args()
    count, since = LISTS[o.key]
    L = sl.Lab(f"{o.dir}/nse_long_close.parquet", f"{o.dir}/nse_long_value.parquet", o.key, since)
    if o.what == "momentum":
        table(momentum_rules(o.share, count), o.workers)
    elif o.what == "floors":
        runs = table(floor_rules(count, o.share), o.workers)
        for rule in [r for r in RULES if r.endswith(": later, skip")]:
            print(rule.ljust(36), "against sell later:", lead(runs, rule, rule.removesuffix(", skip")))
    elif o.what == "comebacks":
        runs = table(comeback_rules(), o.workers)
        for rule in list(RULES)[2:]:
            print(rule.ljust(36), "against sell later:", lead(runs, rule, "sell later"))
    elif o.what == "dips":
        table(dip_rules(count), o.workers)
    else:
        others(o.dir, o.workers)
