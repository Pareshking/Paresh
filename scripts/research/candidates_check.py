"""Stage two of the 7 Dec 2026 search: robustness of the short-listed rule sets (owner: "Continue doing different
test till you find best 3 candidate for running strategy live"; read-only research).

For each candidate (a strategy_search label) and the record, all through the engine:
  universes   Nifty 500 (2010-, the search's own, in-sample), Nifty 100 (2010-), Midcap 150 and Smallcap 250
              (Apr 2016-), Nifty Total Market (Nov 2021-, the live universe). These lists share stocks with the
              Nifty 500, so this is a robustness check, not independent evidence
  costs       60 and 100 bps a round trip on the Nifty 500 (the search used 30)
  neighbours  every one-step change of holdings, keep rank, EMA and 52-week-high distance on the Nifty 500:
              a setting that only works at one exact value is a fluke of this history
Paired block bootstrap (63 sessions, 2,000 draws) of Sharpe minus the record's on each universe.

    python scripts/research/candidates_check.py <nse_long_close.parquet> --out DIR LABEL [LABEL ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import strategy_search as ss  # noqa: E402

UNIVERSES = {"nifty_500": "2010-01-01", "nifty_100": "2010-01-01", "nifty_midcap_150": "2016-04-01",
             "nifty_smallcap_250": "2016-04-01", "nifty_total_market": "2021-11-01"}
COSTS = (60.0, 100.0)


def parse(lab: str) -> tuple:
    w, n, k, e, h, r = lab.split("|")
    return (w, int(n), float(k.rstrip("x")), int(e.replace("EMA", "")), int(h.rstrip("%")) / 100, r)


def neighbours(c: tuple) -> list[tuple]:
    w, n, k, e, h, r = c
    out = []
    for dim, vals in ((1, ss.HOLDINGS), (2, ss.KEEP_X), (3, ss.EMA), (4, ss.HIGH)):
        i = vals.index(c[dim])
        for j in (i - 1, i + 1):
            if 0 <= j < len(vals):
                x = list(c)
                x[dim] = vals[j]
                out.append(tuple(x))
    return out


def _job(c, universe, start, cost, out_dir):
    from pyramid_record import engine
    name = f"{ss.label(c)}@{universe}@{cost:g}"
    f = Path(out_dir) / (name.replace("|", "_").replace("%", "pct").replace("@", "__") + ".parquet")
    if not f.exists():
        eq, _ = engine(ss._CLOSE, universe, start, {**ss.kwargs(c), "cost_bps": cost})
        eq.pct_change().dropna().rename(name).to_frame().to_parquet(f)
    return name, f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("labels", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "runs").mkdir(parents=True, exist_ok=True)
    rec = ss.NAMED["record"]
    cands = [parse(x) for x in a.labels]
    jobs = []
    for c in [rec] + cands:
        for u, s in UNIVERSES.items():
            jobs.append((c, u, s, 30.0))
        for cost in COSTS:
            jobs.append((c, "nifty_500", UNIVERSES["nifty_500"], cost))
    for c in cands:
        for nb in neighbours(c):
            jobs.append((nb, "nifty_500", UNIVERSES["nifty_500"], 30.0))
    jobs = list(dict.fromkeys(jobs))
    files = {}
    with ProcessPoolExecutor(a.workers, initializer=ss._init, initargs=(a.path,)) as ex:
        futs = [ex.submit(_job, *j, out / "runs") for j in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            name, path = f.result()
            files[name] = path
            if i % 10 == 0 or i == len(futs):
                print(f"{i}/{len(futs)}", flush=True)
    ret = {n: pd.read_parquet(p).iloc[:, 0] for n, p in files.items()}
    from lookback_sweep import paired_bootstrap

    def key(c, u="nifty_500", cost=30.0):
        return f"{ss.label(c)}@{u}@{cost:g}"

    res = {}
    for c in cands:
        row = {"universes": {}, "costs": {}, "neighbours": {}}
        for u in UNIVERSES:
            pair = pd.concat([ret[key(c, u)], ret[key(rec, u)]], axis=1).dropna()
            pair.columns = ["cand", "record"]
            pb = paired_bootstrap(pair, "record", ss.RF).loc["cand"]
            sc, sr = ss.stats(pair["cand"]), ss.stats(pair["record"])
            row["universes"][u] = {"a year %": round(sc["a year %"], 2), "record a year %": round(sr["a year %"], 2),
                                   "worst fall %": round(sc["worst fall %"], 1),
                                   "record worst fall %": round(sr["worst fall %"], 1),
                                   "Sharpe": round(sc["Sharpe"], 2), "record Sharpe": round(sr["Sharpe"], 2),
                                   "dSharpe 90% range": [round(pb["lo90"], 2), round(pb["hi90"], 2)],
                                   "share of draws better %": round(pb["p_better"] * 100, 0)}
        for cost in COSTS:
            sc, sr = ss.stats(ret[key(c, cost=cost)]), ss.stats(ret[key(rec, cost=cost)])
            row["costs"][f"{cost:g} bps"] = {"a year %": round(sc["a year %"], 2),
                                             "record a year %": round(sr["a year %"], 2)}
        base = ss.stats(ret[key(rec)])
        nb_stats = {ss.label(nb): ss.stats(ret[key(nb)]) for nb in neighbours(c)}
        row["neighbours"] = {k: {"a year %": round(v["a year %"], 2), "Sharpe": round(v["Sharpe"], 2),
                                 "worst fall %": round(v["worst fall %"], 1)} for k, v in nb_stats.items()}
        row["neighbours beating the record's Sharpe"] = f"{sum(v['Sharpe'] > base['Sharpe'] for v in nb_stats.values())}"\
                                                        f" of {len(nb_stats)}"
        res[ss.label(c)] = row
    text = json.dumps(res, indent=1, default=str)
    (out / "check.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
