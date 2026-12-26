"""Entry, exit and number of stocks, by the plan fixed first (S333): docs/archive/S333_STRATEGY_PLAN_2026-12-26.md. Read-only research.

    python scripts/research/strategy_design.py sets A PRICES OUT       # 400 random rule sets on 1998-2009; PRICES is nse_long_1997_2009.parquet
    python scripts/research/strategy_design.py sets B FOLDER OUT       # the same sets on 2010-2026; FOLDER holds nse_long_close/value.parquet
    python scripts/research/strategy_design.py effects OUT             # each level's effect in both periods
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


def line_a(s: dict, k: int, **more) -> pd.Series:
    name = str(tuple(s.values()))
    early.BOOKS[name] = dict(ema=s["sell below average"], keep=round(s["keep"] * s["stocks"]), large=not s["no Nifty 100"], skip=s["skip"], n=s["stocks"],
                             within=s["buy within"], buy=s["buy above"], low=s["sell below high"], market=s["market"] != "always")
    return early.simulate(early.Run(name, k, **{"gone": 0.0, "money": None, **more}))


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


def main(argv: list[str]) -> int:
    if argv[0] == "effects":
        t = effects(Path(argv[1]))
        t.to_csv(Path(argv[1]) / "effects.csv", index=False)
        print(t.round(2).to_string(index=False))
        return 0
    era, path, out = argv[1], argv[2], Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    load(era, path)
    jobs = [(era, i, s, k) for i, s in enumerate(draws()) for k in range(5)]
    with get_context("fork").Pool() as pool:
        rows = pool.map(_one, jobs, chunksize=10)
    pd.DataFrame(rows, columns=["era", "set", "day", "ret", "fall"]).to_csv(out / f"sets_{era}.csv", index=False)
    print(len(rows), "runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
