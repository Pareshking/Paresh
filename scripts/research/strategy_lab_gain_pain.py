"""Gain against pain for every entry and exit rule (S329; user, 24 Dec 2026: "We need to have gain vs pain analysis for all entries and
exit rules based on back test"). Read-only research on strategy_lab.py, with the rule sets of strategy_lab_search.py.

    python scripts/research/strategy_lab_gain_pain.py DIR rules nifty_500      one rule changed at a time, from two books
    python scripts/research/strategy_lab_gain_pain.py DIR entries nifty_500    the best mix's trades by what the stock looked like when bought

Per trade, after 30 bps: gain/pain = all gains over all losses, each trade counted once; `worst seen` and `best seen` are the lowest and
highest close while held against the purchase; `given back` is the fall from the best close to the sale. Per account: months' gain/pain =
the sum of all months over the sum of the losing ones, before tax; return/fall = a year over the deepest fall. Five review days pooled.
"""
from __future__ import annotations

import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import strategy_lab as sl  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402
import strategy_lab_search as search  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

BASES = {"best mix": search.KNOWN["best mix (S327)"], "today": search.LIVE}
ENTRY = {"buy within": [0.05, 0.10, 0.15, 0.20, 0.30, 0.50], "buy above": [50, 100, 200], "no most traded": [0.0, 0.10, 0.20, 0.30, 0.50],
         "no wildest": [0.0, 0.10, 0.20, 0.30], "windows": list(search.WINDOWS), "vol power": [1.0, 0.5], "skip": [0, 5, 21], "stocks": [10, 15, 20, 25, 30, 40]}
EXIT = {"sell below high": [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 1.0], "sell below average": [50, 100, 200, 0], "keep": [1.5, 2.0, 3.0, 4.5, 6.0, 10.0, 1e6],
        "when": search.SPACE["when"]}


def trades(s: dict) -> tuple[pd.DataFrame, list[pd.Series]]:
    lab = search.L
    make, o = search.held_to(s, search.SIZE)
    end, rows, curves = int(lab.dates.searchsorted(pd.Timestamp(runs.END))), [], []
    for k in range(5):
        signal, review = make(k)
        curves.append(lab.run(signal, review, end=end, **o)[0])
        for j, b, t, r in lab.log:
            path = lab.px[b:t + 1, j]
            rows.append((k, j, b, t, r, path.min() / path[0] - 1, path.max() / path[0] - 1, 1 - path[-1] / path.max()))
    return pd.DataFrame(rows, columns=["k", "j", "buy", "sell", "ret", "low", "high", "back"]), curves


def account(x: pd.DataFrame, curves: list[pd.Series]) -> dict:
    y = np.mean([sl.cagr(e) for e in curves])
    fall = np.mean([drawdown(e).min() for e in curves])
    pain = []
    for e in curves:
        m = e.resample("ME").last().pct_change().dropna()
        pain.append(m.sum() / -m[m < 0].sum())
    return {**per_trade(x), "a year": 100 * y, "deepest fall": 100 * fall, "return/fall": y / -fall, "months gain/pain": np.mean(pain)}


def per_trade(x: pd.DataFrame) -> dict:
    up, down = x.ret[x.ret > 0], x.ret[x.ret <= 0]
    return {"trades": len(x) / max(x.k.nunique(), 1), "won %": 100 * len(up) / len(x), "avg gain": 100 * up.mean(), "avg loss": 100 * down.mean(),
            "avg trade": 100 * x.ret.mean(), "gain/pain": up.sum() / -down.sum(), "lost over 20%": 100 * (x.ret < -0.2).mean(),
            "worst seen": 100 * x.low.mean(), "best seen": 100 * x.high.mean(), "given back": 100 * x.back.mean(), "days": (x.sell - x.buy).mean()}


def rules(base: dict) -> pd.DataFrame:
    x, c = trades(base)
    out = {("", "as it is"): account(x, c)}
    for side, grid in (("entry", ENTRY), ("exit", EXIT)):
        for rule, levels in grid.items():
            for v in levels:
                if v != base[rule]:
                    out[side, f"{rule} {'none' if v == 1e6 or (rule == 'sell below high' and v == 1.0) else v}"] = account(*trades({**base, rule: v}))
    return pd.DataFrame(out).T


def entries(base: dict) -> pd.DataFrame:
    """The base book's trades in fifths of what each stock looked like at the signal, one close before the purchase."""
    lab = search.L
    x, _ = trades(base)
    i, j = x.buy.to_numpy() - 1, x.j.to_numpy()
    score = search.SCORES[base["windows"], base["vol power"], base["skip"]]
    order = pd.DataFrame(np.where(lab.member, score, np.nan)).rank(axis=1, ascending=False).to_numpy()
    looks = {"rank when bought": order[i, j], "% below the high": 100 * (1 - lab.px / lab.high(247))[i, j], "% over the 50-day average": 100 * (lab.px / lab.ema(50) - 1)[i, j],
             "% over the 200-day average": 100 * (lab.px / lab.ema(200) - 1)[i, j], "RSI 14": lab.rsi(14)[i, j], "1-month return %": 100 * lab.ret(21)[i, j],
             "6-month return %": 100 * lab.ret(126)[i, j], "12-month return %": 100 * lab.ret(250)[i, j], "volatility % a year": 100 * 252 ** .5 * lab.vol(60)[i, j],
             "traded value, percentile": 100 * lab.pct_value[i, j], "market above its 200-day average, % of members": 100 * breadth(lab)[i]}
    rows = {}
    first = lab.dates[x.buy.to_numpy()] < pd.Timestamp("2018-01-01")
    for name, v in looks.items():
        fifth = pd.qcut(pd.Series(v), 5, duplicates="drop")
        for band, g in x.groupby(fifth.to_numpy(), observed=True):
            halves = [per_trade(x.loc[g.index[f]])["gain/pain"] if f.sum() > 20 else np.nan for f in (first[g.index], ~first[g.index])]
            rows[name, f"{band.left:.0f} to {band.right:.0f}"] = {**per_trade(g), "gain/pain to 2017": halves[0], "from 2018": halves[1]}
    return pd.DataFrame(rows).T


def breadth(lab: sl.Lab) -> np.ndarray:
    ok = lab.member & np.isfinite(lab.ema(200))
    return (ok & (lab.px > lab.ema(200))).sum(1) / np.maximum(ok.sum(1), 1)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    folder, what, key = sys.argv[1:4]
    runs.L = search.L = lab_ = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet", key, runs.LISTS[key][1])
    search.SIZE = runs.LISTS[key][0]
    search.scores(lab_)
    search.rest(lab_)
    for nm, b in BASES.items():
        print(f"{key}, {nm}\n", (rules(b) if what == "rules" else entries(b)).round(2).to_string(), "\n", flush=True)
