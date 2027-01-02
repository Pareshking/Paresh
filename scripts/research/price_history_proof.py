"""The one price file against today's two, run through the Backtest page's own functions (S342 A).

    python scripts/research/price_history_proof.py runs LONG EARLY HISTORY OUT.csv [part/of]    # every run both ways: trades and equity
    python scripts/research/price_history_proof.py cost LONG EARLY HISTORY old|new 2010|1999|load  # seconds and peak memory, one fresh process

LONG, EARLY and HISTORY are folders with nse_long_*, nse_early_* and nse_history_* parquet files. Nothing is downloaded or published.
"""
from __future__ import annotations

import csv
import json
import logging
import os
import resource
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
logging.disable(logging.ERROR)
warnings.filterwarnings("ignore")

import pandas as pd  # noqa: E402

from src.core import config  # noqa: E402
from src.engine import backtest_page as bp  # noqa: E402
from src.engine import early_history as eh  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine.metrics import max_drawdown  # noqa: E402
from src.loaders import nse_long  # noqa: E402
from src.ui.views import backtest_view as bv  # noqa: E402

CACHED = ("_long_file", "_long_value", "_early_close", "_early_value", "_fingerprint_once")


def files(*folders: str) -> None:
    """Every price file is read from these folders."""
    def fetch(name, *_a, **_k):
        return next((Path(f) / name for f in folders if (Path(f) / name).exists()), None)

    nse_long._fetch = fetch
    nse_long._from_r2 = lambda name, *_a, **_k: (fetch(name), None)


def way(new: bool) -> None:
    config.ONE_PRICE_FILE = new
    for name in CACHED:
        getattr(bv, name).clear()


def settings(**change) -> tuple[dict, dict]:
    """(the page's settings as its form gives them for the default run, with `change`; the window's choice)."""
    d = bp.DEFAULT_CONFIG
    s = {"top_n": d["top_n"], "rebal_freq": d["rebal_freq"], "weight_method": d["weight_method"], "buffer_n": d["buffer_n"],
         "cost_bps": d["cost_bps"], "ema_period": d["ema_period"], "high_pct": d["high_pct"], "ath_pct": None,
         "exit_ema_period": d.get("exit_ema_period"), "exit_high_pct": d.get("exit_high_pct"), "exit_ath_pct": None, "ath_min_years": 3.0,
         "score_method": "sharpe", "weights": tuple(d["config_weights"]), "rule": bp.DEFAULT_RULE, "score_skip": int(d.get("score_skip") or 0),
         "no_buy_index": d.get("no_buy_index"), "hold_cap": d["hold_cap"]}
    choice = {"index": iu.DEFAULT_INDEX, "start": bp.DEFAULT_START, "end": None, "floor": 0.0, "early_stop": 50.0, "early_floor": 0.0, "early_costs": True}
    for k, v in change.items():
        (choice if k in choice else s)[k] = pd.Period(v, "M") if k in ("start", "end") else v
    return s, choice


def run(s: dict, choice: dict) -> tuple[dict, dict]:
    bounds = bv._history_bounds()
    choice = {**choice, "end": choice["end"] or bounds["months"][-1]}
    d = bp.DEFAULT_CONFIG
    with bv.early_turn(choice):
        h = bv._history_inputs(pd.DataFrame(), choice, bounds)
        bench = pd.read_csv("data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
        return bv._run(s, h, bench, d["stock_cap"], d["sector_cap"]), h


FIRST = "1999-07"
VARIED = [
    dict(top_n=10, buffer_n=20, start="2010-01"), dict(top_n=30, buffer_n=60, start=FIRST), dict(top_n=50, buffer_n=50, start="2003-07"),
    dict(top_n=20, buffer_n=20, start="2000-01"), dict(top_n=20, buffer_n=150, start="2006-03"), dict(start="2008-06"), dict(start="2009-07"),
    dict(start="2010-06"), dict(start="2012-04", top_n=15, buffer_n=40), dict(floor=1.0, start="2010-01"), dict(floor=5.0, start="2010-01"),
    dict(floor=25.0, start="2010-01", top_n=10, buffer_n=30), dict(floor=1.0, start=FIRST), dict(early_floor=10.0, start=FIRST),
    dict(early_floor=50.0, floor=5.0, start="2004-01"), dict(early_stop=0.0, start=FIRST), dict(early_stop=100.0, start="2001-04", weights=(0.0, 0.0, 0.0, 0.0, 1.0)),
    dict(weights=(0.2, 0.2, 0.2, 0.2, 0.2), start="2010-01"), dict(weights=(0.0, 0.0, 1.0, 0.0, 0.0), start=FIRST, score_method="return"),
    dict(weights=(0.0, 0.5, 0.5, 0.0, 0.0), start="2010-01", weight_method="Inverse Volatility"), dict(ath_pct=0.8, start="2010-01"),
    dict(ath_pct=0.8, start=FIRST), dict(index="nifty_50", start=FIRST, top_n=5, buffer_n=10, early_costs=False),
    dict(index="nifty_100", start="2005-01", rebal_freq=63), dict(no_buy_index="nifty_100", start="2001-07", score_skip=5),
    dict(rule=next(r for r in bv.REBALANCE_RULES if r != bp.DEFAULT_RULE), start="2010-01", cost_bps=0.0),
]


def every_run() -> list[tuple[str, dict]]:
    out = [(f"default {k} from 2010", dict(index=k)) for k in iu.INDICES]
    out += [(f"default {k} from its first month", dict(index=k, start=FIRST if eh.has(k, eh.lists()) else "2009-02")) for k in iu.INDICES]
    return out + [(f"varied {i + 1}", v) for i, v in enumerate(VARIED)]


def trades(res: dict) -> pd.DataFrame:
    return pd.DataFrame(res["closed_trades"]).reset_index(drop=True)


# A trade is the same when these are; the three that give its rank are compared apart ("ranks_moved").
RANKS = {"Entry Rank", "Exit Rank", "Reason for Exit"}


def compare(a: dict, b: dict) -> dict:
    x, y = (pd.Series(r["equity_curve"]).dropna() for r in (a, b))
    ta, tb = trades(a), trades(b)
    text = [c for c in ta.columns if not pd.api.types.is_float_dtype(ta[c]) and c not in RANKS]
    ka, kb = ({tuple(map(str, r)) for r in t[text].itertuples(index=False)} for t in (ta, tb))
    said = [c for c in ta.columns if c in RANKS]
    moved = [] if ka != kb else [f"{r[0]} {r[1]}: {list(p)} -> {list(q)}" for r, p, q in zip(
        ta[text].astype(str).itertuples(index=False), ta[said].astype(str).itertuples(index=False), tb[said].astype(str).itertuples(index=False), strict=True) if tuple(p) != tuple(q)]
    same = x.index.equals(y.index)
    gap = (y / x - 1).abs() if same else None
    apart = None if gap is None or not (gap > 1e-6).any() else gap.index[gap > 1e-6][0]
    years = (x.index[-1] - x.index[0]).days / 365.25
    return {"trades": len(ta), "trades_new": len(tb), "only_old": len(ka - kb), "only_new": len(kb - ka), "ranks_moved": len(moved),
            "equity_gap": None if gap is None else float(gap.max()), "apart_from": None if apart is None else str(apart.date()),
            "a_year_old": round(100 * ((x.iloc[-1] / x.iloc[0]) ** (1 / years) - 1), 4), "a_year_new": round(100 * ((y.iloc[-1] / y.iloc[0]) ** (1 / years) - 1), 4),
            "worst_old": round(100 * max_drawdown(x), 3), "worst_new": round(100 * max_drawdown(y), 3),
            "first_different": json.dumps(sorted(ka ^ kb, key=lambda r: [v for v in r if v[:2] in ("19", "20")])[:4] or moved[:6])}


def runs(out: Path, part: str = "0/1") -> None:
    i, n = map(int, part.split("/"))
    todo = every_run()[i::n]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = None
        for name, change in todo:
            got = []
            for new in (False, True):
                way(new)
                res, h = run(*settings(**change))
                got.append(res)
            row = {"run": name, "settings": json.dumps(change), "from": str(h["start"]), **compare(*got)}
            w = w or csv.DictWriter(f, row)
            if f.tell() == 0:
                w.writeheader()
            w.writerow(row)
            f.flush()
            print(name, {k: row[k] for k in ("from", "trades", "only_old", "only_new", "ranks_moved", "equity_gap", "apart_from", "a_year_old", "a_year_new")}, flush=True)


def cost(new: bool, what: str) -> None:
    way(new)
    base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    t = time.perf_counter()
    if what == "load":
        bv._history_bounds()
    else:
        run(*settings(start="2010-01" if what == "2010" else FIRST))
    print(json.dumps({"way": "new" if new else "old", "what": what, "seconds": round(time.perf_counter() - t, 2),
                      "peak_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), "before_mb": round(base / 1024, 1)}))


if __name__ == "__main__":
    kind, folders, rest = sys.argv[1], sys.argv[2:5], sys.argv[5:]
    files(*folders)
    if kind == "runs":
        runs(Path(rest[0]), *rest[1:])
    else:
        cost(rest[0] == "new", rest[1])
