"""A Monte Carlo search of the record's rule space on the Nifty 500, 2010 to date (owner, 7 Dec 2026: "perform
monte carlo ... find out best results back test on nifty 500 first"; read-only research).

This repeats, on today's engine, the 12 Oct 2026 grid (docs/archive/REGIME_SETTINGS_2026-10-12.md: 1,728
combinations, PBO 37%, "30 holdings, keep 3x, 200-day EMA" the one finding that travelled), which ran before the
365-day high, the members-only score, the fill-day rules and the six-monthly drift rule. The pyramid is left out:
14 forms tested on 7 Dec never beat their own no-pyramid twin on the Nifty 500 (pyramid_*.py).

Fixed before running:
  space (1,296):  score windows   live 10/30/30/20/10, 3M alone, 6M alone, mid 0/25/50/25/0,
                                  long 0/0/30/30/40, 3M+6M 0/50/50/0/0
                  holdings        15, 20, 25, 30
                  keep rank       1.5x, 2x, 3x the holdings
                  close above EMA 50, 100, 200 sessions
                  within the 52-week high by 10%, 20%, 30%
                  holding rule    monthly reset to equal weight; the record's drift to 15% with a March and
                                  September reset (new buys at 1/holdings)
  sample:         400 drawn at random (seed 20261207), plus the record and the October shadow (live weights,
                  30, keep 90, 200-day EMA, within 20%); stock cap 5% or 1/holdings if larger; 40% industry cap;
                  30 bps a round trip; Nifty 500 members as they stood, Jan 2010 to the long file's end.
  what is reported, not the top row alone:
    - each setting's main effect (the mean over every run with that value; sturdier than any one run)
    - return per risk: Calmar (a year / worst fall) and Sharpe over 6.5%
    - the probability of backtest overfitting (CSCV, 16 blocks) and the deflated Sharpe of the best
    - halves: pick on 2010-17, see the rank on 2018-26, and the reverse; Spearman rho of the halves
    - walk-forward: each year from 2014, hold the run with the best Sharpe on all earlier years
    - paired block bootstrap (63 sessions, 2,000 draws) of the top runs against the record
  A run is called better than the record only if it is ahead in both halves and its paired-bootstrap 90% range
  of Sharpe minus the record's is above zero.

    python scripts/research/strategy_search.py run <nse_long_close.parquet> --out DIR [--workers 4]
    python scripts/research/strategy_search.py report --out DIR
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

WEIGHTS = {"live": [0.10, 0.30, 0.30, 0.20, 0.10], "3M": [0, 1, 0, 0, 0], "6M": [0, 0, 1, 0, 0],
           "mid": [0, 0.25, 0.50, 0.25, 0], "long": [0, 0, 0.30, 0.30, 0.40], "3M+6M": [0, 0.5, 0.5, 0, 0]}
HOLDINGS = (15, 20, 25, 30)
KEEP_X = (1.5, 2.0, 3.0)
EMA = (50, 100, 200)
HIGH = (0.10, 0.20, 0.30)
RULE = ("monthly", "drift")
SAMPLE, SEED, START = 400, 20261207, "2010-01-01"
RF = 0.065
NAMED = {"record": ("live", 20, 2.0, 50, 0.20, "drift"), "october shadow": ("live", 30, 3.0, 200, 0.20, "monthly")}

_CLOSE = None


def space() -> list[tuple]:
    return list(itertools.product(WEIGHTS, HOLDINGS, KEEP_X, EMA, HIGH, RULE))


def label(c: tuple) -> str:
    w, n, k, e, h, r = c
    return f"{w}|{n}|{k:g}x|EMA{e}|{int(h * 100)}%|{r}"


def kwargs(c: tuple) -> dict:
    from _engine_run import hold_rule
    w, n, k, e, h, r = c
    rule = hold_rule() if r == "monthly" else hold_rule(hold_cap=0.15, buy_size=1 / n, weight_reset_months=[3, 9])
    return {**rule, "config_weights": WEIGHTS[w], "top_n": n, "buffer_n": int(round(n * k)), "ema_period": e,
            "high_pct": 1 - h, "stock_cap": max(0.05, 1 / n)}


def _init(path):
    global _CLOSE
    import logging
    logging.disable(logging.WARNING)
    _CLOSE = pd.read_parquet(path)


def _one(c, out_dir):
    from pyramid_record import engine
    f = Path(out_dir) / "runs" / (label(c).replace("|", "_").replace("%", "pct") + ".parquet")
    if f.exists():
        return label(c), "cached"
    eq, _ = engine(_CLOSE, "nifty_500", START, kwargs(c))
    eq.pct_change().dropna().rename(label(c)).to_frame().to_parquet(f)
    return label(c), "ok"


def run(path, out, workers):
    random.seed(SEED)
    picks = random.sample(space(), SAMPLE)
    for c in NAMED.values():
        if c not in picks:
            picks.append(c)
    (Path(out) / "runs").mkdir(parents=True, exist_ok=True)
    (Path(out) / "plan.json").write_text(json.dumps([label(c) for c in picks]))
    done = 0
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(path,)) as ex:
        futs = [ex.submit(_one, c, out) for c in picks]
        for f in as_completed(futs):
            done += 1
            name, how = f.result()
            if done % 20 == 0 or done == len(futs):
                print(f"{done}/{len(futs)} {name} {how}", flush=True)


def stats(r: pd.Series) -> dict:
    from pyramid_top25 import a_year, max_dd
    from rs_supertrend import halves
    c = (1 + r).cumprod()
    c = pd.concat([pd.Series([1.0], index=[r.index[0] - pd.Timedelta(days=1)]), c])
    yr, dd = a_year(c), max_dd(c)
    vol = float(r.std(ddof=0) * np.sqrt(252))
    out = {"a year %": yr * 100, "worst fall %": dd * 100, "Sharpe": (yr - RF) / vol, "Calmar": yr / -dd}
    h1, h2 = halves(c)   # the second from the last close of 2017: the move into 2018 was in neither (S311, C14-005)
    if len(h1) > 252 and len(h2) > 252:   # halves only where the history has both (not Total Market, Nov 2021-)
        out |= {"2010-17 %": a_year(h1) * 100, "2018-26 %": a_year(h2) * 100,
                "Sharpe 2010-17": (a_year(h1) - RF) / float(r.loc[:"2017"].std(ddof=0) * np.sqrt(252)),
                "Sharpe 2018-26": (a_year(h2) - RF) / float(r.loc["2018":].std(ddof=0) * np.sqrt(252))}
    return out


def report(out):
    from lookback_sweep import deflated_sharpe, paired_bootstrap, pbo_cscv, walk_forward
    runs = Path(out) / "runs"
    r = pd.concat([pd.read_parquet(f).iloc[:, 0] for f in sorted(runs.glob("*.parquet"))], axis=1).dropna()
    rec, octo = label(NAMED["record"]), label(NAMED["october shadow"])
    tab = pd.DataFrame({c: stats(r[c]) for c in r}).T
    parts = tab.index.to_series().str.split("|", expand=True)
    parts.columns = ["weights", "holdings", "keep", "EMA", "52W high", "rule"]
    tab = tab.join(parts)
    res = {"runs": len(tab), "sessions": len(r), "from": str(r.index[0].date()), "to": str(r.index[-1].date())}
    res["record"] = tab.loc[rec, ["a year %", "worst fall %", "Sharpe", "Calmar", "2010-17 %", "2018-26 %"]].round(
        3).to_dict()
    res["october shadow"] = tab.loc[octo, ["a year %", "worst fall %", "Sharpe", "Calmar", "2010-17 %",
                                           "2018-26 %"]].round(3).to_dict()
    res["record rank of runs (Sharpe / Calmar)"] = [int((tab.Sharpe > tab.at[rec, "Sharpe"]).sum() + 1),
                                                    int((tab.Calmar > tab.at[rec, "Calmar"]).sum() + 1)]
    res["main effects (mean over runs with the value)"] = {
        k: tab.groupby(k)[["a year %", "worst fall %", "Sharpe", "Calmar", "Sharpe 2010-17", "Sharpe 2018-26"]]
        .mean().round(3).to_dict(orient="index") for k in parts.columns}
    cols = ["a year %", "worst fall %", "Sharpe", "Calmar", "2010-17 %", "2018-26 %"]
    res["top 10 by Calmar"] = tab.sort_values("Calmar", ascending=False)[cols].head(10).round(2).to_dict("index")
    res["top 10 by Sharpe"] = tab.sort_values("Sharpe", ascending=False)[cols].head(10).round(2).to_dict("index")
    pbo, _ = pbo_cscv(r, RF)
    best = tab.Sharpe.idxmax()
    res["probability of backtest overfitting %"] = round(pbo * 100, 1)
    res["deflated Sharpe of the best"] = {k: round(float(v), 4) for k, v in deflated_sharpe(r, best).items()}
    rho = tab["Sharpe 2010-17"].rank().corr(tab["Sharpe 2018-26"].rank())
    b1, b2 = tab["Sharpe 2010-17"].idxmax(), tab["Sharpe 2018-26"].idxmax()
    res["halves"] = {"Spearman rho of Sharpe, 2010-17 vs 2018-26": round(float(rho), 3),
                     "best of 2010-17": b1, "its rank in 2018-26": int(tab["Sharpe 2018-26"].rank(
                         ascending=False)[b1]),
                     "best of 2018-26": b2, "its rank in 2010-17": int(tab["Sharpe 2010-17"].rank(
                         ascending=False)[b2]), "of": len(tab)}
    rows, chained = walk_forward(r, rec, RF, 2014)
    res["walk-forward from 2014 (re-pick the best Sharpe each year)"] = {
        "picks": rows.to_dict("records") if hasattr(rows, "to_dict") else rows,
        **{k: round(v, 3) for k, v in stats(chained).items() if k in ("a year %", "worst fall %", "Sharpe")},
        "record, same years": {k: round(v, 3) for k, v in stats(r[rec].loc["2014":]).items()
                               if k in ("a year %", "worst fall %", "Sharpe")}}
    top = list(dict.fromkeys(list(tab.sort_values("Calmar", ascending=False).index[:5])
                             + list(tab.sort_values("Sharpe", ascending=False).index[:5]) + [octo]))
    pb = paired_bootstrap(r[top + [rec]], rec, RF)
    both = (tab.loc[top, "2010-17 %"] > tab.at[rec, "2010-17 %"]) & (tab.loc[top, "2018-26 %"] > tab.at[rec, "2018-26 %"])
    pb["ahead in both halves"] = both.reindex(pb.index).fillna(False)
    pb["better than the record"] = (pb["lo90"] > 0) & pb["ahead in both halves"]
    res["paired bootstrap vs the record (Sharpe)"] = pb.round(3).to_dict("index")
    tab.round(3).to_csv(Path(out) / "results.csv")
    text = json.dumps(res, indent=1, default=str)
    (Path(out) / "report.json").write_text(text)
    print(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report"])
    ap.add_argument("path", nargs="?")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    run(a.path, a.out, a.workers) if a.cmd == "run" else report(a.out)


if __name__ == "__main__":
    main()
