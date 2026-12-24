"""A search over the momentum rules that is read by average effects, not by its best run (S329; user, 24 Dec 2026: "run different
strategies etc ... and find out best mix"). Read-only research on strategy_lab.py.

    python scripts/research/strategy_lab_search.py DIR run nifty_500 OUT [--sets 1200] [--workers 3]
    python scripts/research/strategy_lab_search.py DIR read OUT

Written down before the first run, 24 Dec 2026:
  * SPACE below is the whole space. The same SETS random rule sets (seed 329) run on every list, five offsets each, after
    30 bps a round trip and today's capital gains tax. Holdings are in proportion to the list.
  * A level of a rule is preferred only on its AVERAGE over all sets that carry it (the other rules drawn at random), so one
    lucky combination cannot carry it. It must be at least as good as the live record's level in 4 of 5 samples: Nifty 500
    2010-17, Nifty 500 2018-26, Total Market 2021-26, Midcap 150 and Smallcap 250 2016-26.
  * The search's own luck is measured: how the sets ranked in one half do in the other, and the chance that the best of one
    half is below the middle in the other (Bailey and others, PBO, 16 blocks of time).
  * The mix the levels give is then run once and set beside today's rules, selling later and the best mix of S327.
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

from src.engine.metrics import drawdown  # noqa: E402

WINDOWS = {"live 1-3-6-9-12": sl.WEIGHTS, "3-6-9": runs.MID, "3-6": {3: .5, 6: .5}, "6-12": {6: .5, 12: .5},
           "6-9-12": {6: 1 / 3, 9: 1 / 3, 12: 1 / 3}}
SPACE = {
    "windows": list(WINDOWS), "vol power": [1.0, 0.5], "skip": [0, 5, 21],
    "buy within": [0.10, 0.20, 0.30], "buy above": [50, 200],
    "sell below high": [0.20, 0.25, 0.30, 1.0], "sell below average": [50, 100, 200, 0],
    "keep": [2.0, 3.0, 4.5, 6.0], "no most traded": [0.0, 0.10, 0.20, 0.30], "no wildest": [0.0, 0.10, 0.20],
    "stocks": [15, 20, 25, 30], "when": ["monthly", "2 weeks", "weekly", "monthly + any day", "weekly + any day"],
}
LIVE = {"windows": "live 1-3-6-9-12", "vol power": 1.0, "skip": 0, "buy within": 0.20, "buy above": 50, "sell below high": 0.20,
        "sell below average": 50, "keep": 2.0, "no most traded": 0.0, "no wildest": 0.0, "stocks": 20, "when": "monthly"}
KNOWN = {"today": LIVE, "sell later": {**LIVE, "sell below average": 200, "keep": 4.5},
         "best mix (S327)": {**LIVE, "sell below average": 200, "keep": 4.5, "windows": "3-6-9", "no most traded": 0.20}}
SAMPLES = {"N500 10-17": ("nifty_500", "2010-01-01", "2017-12-31"), "N500 18-26": ("nifty_500", "2018-01-01", runs.END),
           "TM 21-26": ("nifty_total_market", "2021-11-01", runs.END), "Mid 16-26": ("nifty_midcap_150", "2016-04-01", runs.END),
           "Small 16-26": ("nifty_smallcap_250", "2016-04-01", runs.END)}
L: sl.Lab
SCORES: dict = {}
SIZE = 500


def draws(n: int) -> list[dict]:
    rng = np.random.default_rng(329)
    seen, out = set(), []
    while len(out) < n:
        s = {k: v[int(rng.integers(len(v)))] for k, v in SPACE.items()}
        key = tuple(s.values())
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def scores(lab: sl.Lab) -> None:
    """Every composite at every close, once; the workers share them. Lab.momentum's figures (test: `check`), from running sums."""
    g = np.nan_to_num(lab.logret)
    zero = np.zeros((1, g.shape[1]))
    s1, s2 = np.r_[zero, g.cumsum(0)], np.r_[zero, (g ** 2).cumsum(0)]
    n = np.r_[zero, np.isfinite(lab.logret).cumsum(0)]
    rows, months = np.arange(lab.start - 1, len(lab.dates)), sorted({m for w in WINDOWS.values() for m in w})
    opens = {m: np.array([lab.opens(i, m) for i in range(len(lab.dates))]) for m in months}
    for k in SPACE["skip"]:
        end, z = rows - k, {}
        for m in months:
            a = opens[m][end]
            c = n[end + 1] - n[a + 1]
            with np.errstate(all="ignore"):
                mean = (s1[end + 1] - s1[a + 1]) / c
                sd = np.sqrt(np.maximum((s2[end + 1] - s2[a + 1]) / c - mean ** 2, 0))
                r = np.log(lab.px[end] / lab.px[a])
                good = (lab.silent[a] <= 5) & (sd > 1e-9)
                for p in SPACE["vol power"]:
                    x = np.where(good & lab.member[rows], r / sd ** p, np.nan)
                    x[~np.isfinite(x)] = np.nan
                    z[m, p] = ((x - np.nanmean(x, 1, keepdims=True)) / np.nanstd(x, 1, keepdims=True, ddof=0)).astype("float32")
        for (w, months_of), p in itertools.product(WINDOWS.items(), SPACE["vol power"]):
            full = np.full(lab.px.shape, np.nan, "float32")
            full[rows] = sum(v * z[m, p] for m, v in months_of.items())
            SCORES[w, p, k] = full


def rest(lab: sl.Lab) -> None:
    lab.pct_value, lab.pct_vol = runs.pct(lab.med_value(60), lab.member), runs.pct(lab.vol(60), lab.member)
    for n in (50, 100, 200):
        lab.ema(n)
    lab.high(247)


def held_to(s: dict, size: int):
    """A rule set as (signal, review rows of offset k, account settings), on the list of `size` stocks."""
    lab, n = L, max(round(s["stocks"] * size / 500), 5)
    score, top = SCORES[s["windows"], s["vol power"], s["skip"]], lab.high(247)
    keep = round(s["keep"] * n)
    base = lab.member & np.isfinite(score) & (lab.silent <= 5)
    buy = base & (lab.px >= (1 - s["buy within"]) * top) & (lab.px > lab.ema(s["buy above"]))
    if s["no most traded"]:
        buy &= lab.pct_value <= 1 - s["no most traded"]
    if s["no wildest"]:
        buy &= lab.pct_vol <= 1 - s["no wildest"]
    whole = lab.px >= (1 - s["sell below high"]) * top
    if s["sell below average"]:
        whole &= lab.px > lab.ema(s["sell below average"])
    stay = base & whole
    anyday, step = s["when"].endswith("any day"), {"2 weeks": 10, "weekly": 5, "weekly + any day": 5}.get(s["when"])

    def full_rows(k):
        if step is None:
            return sl.review_rows(lab, runs.DAYS[k])
        r = np.arange(lab.start - 1, len(lab.dates), step) + k * step // 5
        return r[r < len(lab.dates)]

    def make(k):
        full = full_rows(k)
        review = set(full.tolist())

        def signal(i, held):
            mine = np.zeros(score.shape[1], bool)
            mine[list(held)] = True
            if i not in review:
                left = {j for j in held if whole[i, j]}
                if len(left) == len(held) and len(held) >= n:
                    return left, []
                ok = buy[i]
            else:
                left, ok = None, buy[i] | (stay[i] & mine)
            order = np.argsort(-np.where(ok, score[i], -np.inf))[:ok.sum()]
            if left is None:
                left = {int(j) for j in order[:keep] if mine[j]}
            return left, [int(j) for j in order if buy[i, j]]
        rows = np.arange(lab.start - 1, len(lab.dates)) if anyday else full
        return signal, rows
    return make, dict(n=n, cap=max(0.15, 2.5 / n))


def one(job):
    nm, s, k, tax = job
    make, o = held_to(s, SIZE)
    signal, rows = make(k)
    e, x = L.run(signal, rows, end=int(L.dates.searchsorted(pd.Timestamp(runs.END))), tax=tax, **o)
    return nm, k, tax, np.log(e).resample("ME").last(), float(drawdown_of(e)), x["turn_yr"]


def drawdown_of(e: pd.Series) -> float:
    return drawdown(e).min()


def search(folder: str, key: str, out: Path, sets: int, workers: int) -> None:
    global L, SIZE
    t0 = time.time()
    runs.L = L = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet", key, runs.LISTS[key][1])
    SIZE = runs.LISTS[key][0]
    scores(L)
    rest(L)
    print(f"{key}: scores in {time.time() - t0:.0f} s", flush=True)
    todo = [(nm, s) for nm, s in KNOWN.items()] + [(str(i), s) for i, s in enumerate(draws(sets))]
    jobs = [(nm, s, k, True) for nm, s in todo for k in range(5)]
    got, info = {}, {}
    with get_context("fork").Pool(workers) as p:
        for c, (nm, k, _, m, dd, turn) in enumerate(p.imap_unordered(one, jobs, chunksize=5)):
            got[nm, k], info[nm, k] = m, (dd, turn)
            if c % 500 == 499:
                print(f"{c + 1} of {len(jobs)} runs, {time.time() - t0:.0f} s", flush=True)
                save(out, key, got, info)
    save(out, key, got, info)
    print("done", f"{time.time() - t0:.0f} s", flush=True)


def save(out: Path, key: str, got: dict, info: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(got).to_pickle(out / f"curves_{key}.pkl")
    pd.DataFrame(info, index=["fall", "turnover"]).T.to_pickle(out / f"info_{key}.pkl")


def yearly(curves: pd.DataFrame, a: str, b: str) -> pd.Series:
    """Each rule set's % a year between two dates, the mean of its five offsets."""
    x = curves.loc[pd.Timestamp(a) - pd.Timedelta(days=32):b]
    months = len(x) - 1
    y = np.exp((x.iloc[-1] - x.iloc[0]) * 12 / months) - 1
    return 100 * y.groupby(level=0).mean()


def pbo(curves: pd.DataFrame, blocks: int = 16) -> tuple[float, float]:
    """Combinatorially symmetric cross-validation: how often the best set of half the blocks is below the middle in the rest."""
    r = curves.diff().dropna(how="all").T.groupby(level=0).mean().T
    parts = np.array_split(np.arange(len(r)), blocks)
    sums = np.array([r.to_numpy()[p].sum(0) for p in parts])
    below, corr = [], []
    for pick in itertools.combinations(range(blocks), blocks // 2):
        inside = sums[list(pick)].sum(0)
        outside = sums.sum(0) - inside
        below.append((outside < outside[inside.argmax()]).mean() < 0.5)
        corr.append(np.corrcoef(inside, outside)[0, 1])
    return float(np.mean(below)), float(np.mean(corr))


def read(out: Path) -> None:
    table, luck = {}, {}
    for nm, (key, a, b) in SAMPLES.items():
        f = out / f"curves_{key}.pkl"
        if f.exists():
            c = pd.read_pickle(f)
            table[nm] = yearly(c, a, b)
            if key not in luck:
                luck[key] = pbo(c[[x for x in c.columns if x[0].isdigit()]])
    y = pd.DataFrame(table)
    known, y = y.loc[[k for k in KNOWN if k in y.index]], y[y.index.str.isdigit()].dropna()
    s = pd.DataFrame(draws(max(int(i) for i in y.index) + 1))
    s.index = s.index.astype(str)
    s = s.loc[y.index]
    print(len(y), "rule sets. % a year after costs and tax\n")
    print("spread of the sets\n", y.quantile([.05, .5, .95]).round(1).to_string(), "\n\nknown rules, and the share of the sets they beat")
    print(known.round(1).to_string(), "\n", known.apply(lambda c: (c.to_numpy()[:, None] > y[c.name].to_numpy()).mean(1) * 100).round(0).to_string())
    print("\nluck: chance that the best set of one half is below the middle in the other, and how the halves agree (correlation)")
    print({k: (round(v[0], 2), round(v[1], 2)) for k, v in luck.items()})
    print("\nsamples against each other\n", y.corr(method="pearson").round(2).to_string())
    X = pd.get_dummies(s.astype(str), dtype=float)
    X = X.drop(columns=[f"{k}_{v}" for k, v in LIVE.items()])
    A = np.c_[np.ones(len(X)), X.to_numpy()]
    beta, *_ = np.linalg.lstsq(A, y.to_numpy(), rcond=None)
    res = y.to_numpy() - A @ beta
    se = np.sqrt(np.outer(np.diag(np.linalg.pinv(A.T @ A)), (res ** 2).sum(0) / (len(A) - A.shape[1])))
    eff = pd.DataFrame(beta[1:], X.columns, y.columns).round(2)
    eff["mean"], eff["better in"] = eff.mean(axis=1).round(2), (eff[y.columns] >= 0).sum(axis=1)
    eff["noise"] = se[1:].mean(1).round(2)
    print("\nwhat each level adds over the live record's level, the other rules at random (points a year)\n", eff.to_string())


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("what", choices=["run", "read"])
    ap.add_argument("rest", nargs="+")
    ap.add_argument("--sets", type=int, default=1200)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.what == "run":
        search(a.folder, a.rest[0], Path(a.rest[1]), a.sets, a.workers)
    else:
        read(Path(a.rest[0]))
