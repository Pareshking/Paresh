"""Do small edges add up, and which indicator levels suit momentum stocks? (S327 section 9; user, 24 Dec 2026: "many such small
small point return can only make a stronger framework"; "any filters we are using are tweaked for momentum rather following text
book examples"). Read-only research on scripts/research/strategy_lab.py.

    python scripts/research/strategy_lab_mixes.py DIR mixes nifty_500    every on/off mix of six extras on "sell later"
    python scripts/research/strategy_lab_mixes.py DIR levels nifty_500   one filter at a time, several levels each
    python scripts/research/strategy_lab_mixes.py DIR tune nifty_500     each indicator's best range learned on one half, read on the other

DIR as in strategy_lab_runs.py. Five review days throughout; `tune` uses the 60 best-ranked stocks that pass the buy rules.
"""
from __future__ import annotations

import itertools
import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import strategy_lab as sl  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402

LATER = dict(n=20, keep=90, exit_ema=200)
EXTRAS = ("skip most traded", "3-6-9", "skip 5 days", "monthly RSI in the score", "monthly RSI > 55", "not above the upper band")
CUT = "2018-01-01"


def indicators(lab: sl.Lab) -> dict:
    """Close and traded-value indicators, each (day, stock). RSI(294) is 14 months of 21 sessions."""
    px = pd.DataFrame(lab.px)
    lp, value = np.log(px), lab.value.reset_index(drop=True).set_axis(range(px.shape[1]), axis=1)
    mean, sd = px.rolling(20).mean(), px.rolling(20).std(ddof=0)
    ema = {n: px.ewm(span=n, adjust=False).mean() for n in (12, 20, 26, 50, 200)}
    macd = ema[12] - ema[26]
    traded = {n: value.rolling(n, min_periods=n // 2).mean() for n in (10, 60, 250)}
    high6 = px / px.rolling(126, min_periods=60).max()
    rng = np.random.default_rng(1)
    out = {**{f"RSI {n}": lab.rsi(n) for n in (14, 28, 63, 294)},
           "Bollinger %B": (px - (mean - 2 * sd)) / (4 * sd), "Bollinger width": 4 * sd / mean,
           "MACD histogram": (macd - macd.ewm(span=9, adjust=False).mean()) / px, "MACD": macd / px,
           "over 20D EMA": px / ema[20], "over 50D EMA": px / ema[50], "50D over 200D EMA": ema[50] / ema[200],
           "from 12M high": lab.px / lab.high(250), "5-day return": lab.ret(5), "1-month return": lab.ret(21),
           "straight 6M path": (lp - lp.shift(126)).abs() / lp.diff().abs().rolling(126, min_periods=100).sum(),
           "up days, 6M": (lp.diff() > 0).astype(float).rolling(126, min_periods=100).mean(),
           "volatility 60D": lab.vol(60), "volatility 20D/120D": lab.vol(20) / lab.vol(120),
           "worst fall, 6M": high6.rolling(126, min_periods=60).min(), "traded value": lab.med_value(60),
           "traded 10D/60D": traded[10] / traded[60], "traded 60D/250D": traded[60] / traded[250],
           "chance 1": rng.random(lab.px.shape), "chance 2": rng.random(lab.px.shape), "chance 3": rng.random(lab.px.shape)}
    return {k: np.asarray(v, float) for k, v in out.items()}


def mixes(lab: sl.Lab) -> dict:
    small, ind = runs.pct(lab.med_value(60), lab.member) <= 0.8, indicators(lab)
    monthly, calm = lab.rsi(294), ind["Bollinger %B"] <= 1

    def add(i):
        return np.nan_to_num(lab.z(monthly[i], lab.member[i]))
    out = {}
    for pick in itertools.product((False, True), repeat=len(EXTRAS)):
        on = dict(zip(EXTRAS, pick, strict=True))
        may = np.ones(lab.px.shape, bool)
        for name, ok in (("skip most traded", small), ("monthly RSI > 55", monthly > 55), ("not above the upper band", calm)):
            may &= ok if on[name] else True
        out[" + ".join(k for k in EXTRAS if on[k]) or "sell later"] = (sl.momentum_rule(
            lab, **LATER, weights=runs.MID if on["3-6-9"] else None, skip=5 if on["skip 5 days"] else 0,
            extra=add if on["monthly RSI in the score"] else None, gate=lambda i, may=may: may[i]), dict(n=20, cap=0.15))
    return out


def levels(lab: sl.Lab) -> dict:
    ind = indicators(lab)
    need = {("RSI 14", v) for v in (55, 60, 65, 70, 75)} | {("RSI 28", v) for v in (55, 60, 65)} | {("RSI 63", v) for v in (52, 55, 58, 62)}
    need |= {("RSI 294", v) for v in (52, 55, 58)} | {("Bollinger %B", v) for v in (0.5, 0.8, 1.0)} | {("50D over 200D EMA", v) for v in (1.05, 1.1, 1.2)}
    need |= {("over 50D EMA", v) for v in (1.05, 1.1)} | {("traded 60D/250D", v) for v in (1.0, 1.25, 1.5)}
    out = {"sell later": (sl.momentum_rule(lab, **LATER), dict(n=20, cap=0.15))}
    for name, v in sorted(need):
        out[f"need {name} > {v}"] = (sl.momentum_rule(lab, **LATER, gate=lambda i, a=ind[name] > v: a[i]), dict(n=20, cap=0.15))
    for seed in range(6):
        may = np.random.default_rng(seed).random(lab.px.shape) < (0.6 if seed < 3 else 0.35)
        out[f"chance filter {seed}"] = (sl.momentum_rule(lab, **LATER, gate=lambda i, may=may: may[i]), dict(n=20, cap=0.15))
    return out


def tune(lab: sl.Lab) -> pd.DataFrame:
    """Next month's return over the other momentum stocks, by fifth of each indicator (1 the lowest values)."""
    ind, ema, high = indicators(lab), lab.ema(50), lab.high(247)
    end, rows = int(lab.dates.searchsorted(pd.Timestamp(runs.END))), []
    for d in runs.DAYS:
        at = [int(i) for i in sl.review_rows(lab, d) if lab.start - 1 <= i < end]
        for i, later in itertools.pairwise(at):
            s = lab.momentum(i)
            ok = lab.member[i] & np.isfinite(s) & (lab.silent[i] <= 5) & (lab.px[i] >= 0.8 * high[i]) & (lab.px[i] > ema[i])
            who = np.argsort(-np.where(ok, s, -np.inf))[:min(60, ok.sum())]
            if len(who) < 20:
                continue
            gain = lab.px[later + 1, who] / lab.px[i + 1, who] - 1
            gain -= gain.mean()
            for name, a in ind.items():
                fifth = np.minimum((pd.Series(a[i, who]).rank(pct=True).to_numpy() * 5 - 1e-9) // 1, 4)
                rows += [(lab.dates[i], name, b + 1, gain[fifth == b].mean()) for b in range(5) if (fifth == b).any()]
    x = pd.DataFrame(rows, columns=["date", "indicator", "fifth", "gain"])
    half = {k: g.groupby(["indicator", "fifth"]).gain.mean().unstack() * 100
            for k, g in (("to 2017", x[x.date < CUT]), ("from 2018", x[x.date >= CUT])) if len(g)}
    out = {}
    for a, b in (("to 2017", "from 2018"), ("from 2018", "to 2017")):
        if a in half and b in half:
            for name in half[a].index:
                best = half[a].loc[name].nlargest(2).index
                out[name, f"best fifths {a}"] = str(tuple(int(v) for v in sorted(best)))
                out[name, f"then {b}"] = round(half[b].loc[name, best].mean(), 2)
    return pd.Series(out).unstack() if out else half["from 2018"].round(2)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    folder, what, key = sys.argv[1:4]
    runs.L = the_lab = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet", key, runs.LISTS[key][1])
    if what == "tune":
        print("extra % a month over the other momentum stocks, the two best fifths of each indicator\n", tune(the_lab).to_string())
    else:
        runs.table(mixes(the_lab) if what == "mixes" else levels(the_lab), 1)
