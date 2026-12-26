"""Entry, exit and number of stocks, by the plan fixed first (S333): docs/archive/S333_STRATEGY_PLAN_2026-12-26.md. Read-only research.

    python scripts/research/strategy_design.py sets A PRICES OUT       # 400 random rule sets on 1998-2009; PRICES is nse_long_1997_2009.parquet
    python scripts/research/strategy_design.py sets B FOLDER OUT       # the same sets on 2010-2026; FOLDER holds nse_long_close/value.parquet
    python scripts/research/strategy_design.py effects OUT             # each level's effect in both periods
    python scripts/research/strategy_design.py book A|B|C PATH OUT     # the book of the levels taken, once, against "sell later" and today's rules
"""
from __future__ import annotations

import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import backtest_1998_2009 as early  # noqa: E402
import full_test as ft  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

SPACE: dict[str, list] = {                    # the first level is "sell later"
    "buy above": [50, 200], "buy within": [0.20, 0.10, 0.30], "sell below average": [200, 100, 50], "keep": [4.5, 6.0, 3.0, 2.0],
    "sell below high": [0.20, 0.30], "stocks": [20, 15, 25, 30], "no Nifty 100": [False, True], "skip": [0, 5], "market": ["always", "no new below 200D"],
}
BASE = {k: v[0] for k, v in SPACE.items()}
TODAY = {**BASE, "sell below average": 50, "keep": 2.0}
SETS, SEED = 400, 333


def draws() -> list[dict]:
    rng, seen = np.random.default_rng(SEED), {}
    while len(seen) < SETS:
        s = {k: v[int(rng.integers(len(v)))] for k, v in SPACE.items()}
        seen.setdefault(tuple(s.values()), s)
    return list(seen.values())


def line_a(s: dict, k: int, log: list | None = None, **more) -> pd.Series:
    name = str(tuple(s.values()))
    early.BOOKS[name] = dict(ema=s["sell below average"], keep=round(s["keep"] * s["stocks"]), large=not s["no Nifty 100"], skip=s["skip"], n=s["stocks"],
                             within=s["buy within"], buy=s["buy above"], low=s["sell below high"], market=s["market"] != "always")
    return early.simulate(early.Run(name, k, **{"gone": 0.0, "money": None, **more}), log)


def line_b(s: dict, k: int, **more) -> pd.Series:
    eq = ft.simulate({**ft.LIVE, **s}, k, **more)
    return (eq if isinstance(eq, pd.Series) else pd.Series(eq, index=ft.F.lab.dates[:len(eq)])).dropna()


def facts(eq: pd.Series) -> tuple[float, float]:
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    return ((eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1) * 100, float(drawdown(eq).min()) * 100


def _one(job):
    era, i, s, k = job
    return (era, i, k, *facts((line_a if era == "A" else line_b)(s, k)))


def load(era: str, path: str, key: str = "nifty_500") -> None:
    if era == "A":
        early.E = early.Early(path, early.FIRST)
    else:
        ft.F = ft.Field(path, key)


def effects(out: Path) -> pd.DataFrame:
    sets, rows = draws(), []
    x = pd.concat([pd.Series([float(s[k] == lv) for s in sets], name=(k, lv)) for k, v in SPACE.items() for lv in v[1:]], axis=1)
    X = np.c_[np.ones(len(x)), x.to_numpy()]
    fit = {}
    for era in "AB":
        d = pd.read_csv(out / f"sets_{era}.csv").groupby("set")[["ret", "fall"]].mean().sort_index()
        for col in ("ret", "fall"):
            y = d[col].to_numpy()
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            s2 = ((y - X @ b) ** 2).sum() / (len(y) - X.shape[1])
            fit[era, col] = b, np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * s2)
    for i, (rule, level) in enumerate(x.columns, 1):
        a, b = (fit[e, "ret"][0][i] for e in "AB")
        both = np.hypot(fit["A", "ret"][1][i], fit["B", "ret"][1][i])
        rows.append((rule, level, a, b, (a + b) / both, fit["A", "fall"][0][i], fit["B", "fall"][0][i]))
    t = pd.DataFrame(rows, columns=["rule", "level", "return A", "return B", "t both", "fall A", "fall B"])
    t["taken"] = (t["return A"] > 0) & (t["return B"] > 0) & (t["t both"] >= 2)
    risk = t["rule"].isin(["stocks", "market"]) & (t["fall A"] >= 3) & (t["fall B"] >= 3) & (t["return A"] > -0.5) & (t["return B"] > -0.5)
    return t.assign(taken=t["taken"] | risk)


DESIGN = {**BASE, "buy above": 200, "stocks": 30}      # the levels `effects` took (26 Dec 2026)
BOOKS = {"today": TODAY, "sell later": BASE, "design": DESIGN, "design, 20 stocks": {**DESIGN, "stocks": 20}, "sell later, 30 stocks": {**BASE, "stocks": 30}}


def _book(job):
    era, name, k, more = job
    log: list = []
    eq = (line_a if era == "A" else line_b)(BOOKS[name], k, log=log, **more)
    return name, k, tuple(more.items()), eq, [x[3] for x in log]


def ahead(a: pd.Series, b: pd.Series, n: int = 4000, block: int = 12) -> tuple[float, float]:
    """(lead of a over b in points a year, share of histories resampled in 12-month blocks where a leads)."""
    m = pd.DataFrame({"a": a, "b": b}).resample("ME").last().pct_change().dropna().to_numpy()
    rng = np.random.default_rng(SEED)
    at = (rng.integers(len(m), size=(n, len(m) // block + 1))[:, :, None] + np.arange(block)).reshape(n, -1)[:, :len(m)] % len(m)
    grow = np.log1p(m)[at].sum(axis=1)
    year = lambda x: float(np.expm1(np.log1p(x).mean() * 12) * 100)   # noqa: E731
    return year(m[:, 0]) - year(m[:, 1]), float((grow[:, 0] > grow[:, 1]).mean() * 100)


def book(era: str, out: Path) -> None:
    asked = {"main": {}, "dearer": {"cost": 0.003} if era != "A" else {"dearer": 1.5}, "a day late": {"delay": 2}, "before tax": {"tax": False}}
    with get_context("fork").Pool() as pool:
        got = pool.map(_book, [(era, b, k, m) for m in asked.values() for b in BOOKS for k in range(5)])
    lines = {(b, k, more): eq for b, k, more, eq, _ in got}
    rows, mean = [], {}
    for what, m in asked.items():
        for b in BOOKS:
            es = [lines[b, k, tuple(m.items())] for k in range(5)]
            f = [facts(e) for e in es]
            row = {"run": what, "book": b, "return": np.mean([x[0] for x in f]), "lowest day": min(x[0] for x in f), "highest day": max(x[0] for x in f), "deepest fall": np.mean([x[1] for x in f])}
            if what == "main":
                half = es[0].index[len(es[0]) // 2]
                row |= {"first half": np.mean([facts(e[:half])[0] for e in es]), "second half": np.mean([facts(e[half:])[0] for e in es])}
                trades = [t for n, _k, more, _e, t in got if n == b and not more]
                every = np.concatenate([np.asarray(t, float) for t in trades])
                years = (es[0].index[-1] - es[0].index[0]).days / 365.25
                row |= {"trades a year": np.mean([len(t) for t in trades]) / years, "won %": (every > 0).mean() * 100}
                mean[b] = pd.concat([e / e.iloc[0] for e in es], axis=1).mean(axis=1)
            rows.append(row)
    t = pd.DataFrame(rows).round(1)
    t.to_csv(out / f"book_{era}.csv", index=False)
    print(t.to_string(index=False, na_rep=""))
    for x, y in (("design", "sell later"), ("design", "today"), ("sell later", "today"), ("design, 20 stocks", "sell later"), ("sell later, 30 stocks", "sell later")):
        print(f"{x} against {y}: %.1f a year, ahead in %.0f%% of histories" % ahead(mean[x], mean[y]))
    year = pd.DataFrame({b: e.resample("YE").last().pct_change().mul(100).round(0) for b, e in mean.items()})
    print(year.dropna().astype(int).to_string())


def main(argv: list[str]) -> int:
    if argv[0] == "effects":
        t = effects(Path(argv[1]))
        t.to_csv(Path(argv[1]) / "effects.csv", index=False)
        print(t.round(2).to_string(index=False))
        return 0
    era, path, out = argv[1], argv[2], Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    if argv[0] == "book":
        load(era, path, "nifty_total_market" if era == "C" else "nifty_500")
        book(era, out)
        return 0
    load(era, path)
    jobs = [(era, i, s, k) for i, s in enumerate(draws()) for k in range(5)]
    with get_context("fork").Pool() as pool:
        rows = pool.map(_one, jobs, chunksize=10)
    pd.DataFrame(rows, columns=["era", "set", "day", "ret", "fall"]).to_csv(out / f"sets_{era}.csv", index=False)
    print(len(rows), "runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
