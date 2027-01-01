"""h.py TREE PRICES ONE(0/1) OUT.pkl RUN [RUN...]   RUN = index:start[:end]   Runs the Backtest page's own functions of one code copy."""
import sys, os, time, json, pickle, logging, warnings
tree, prices, one, out, runs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
os.chdir(tree); sys.path.insert(0, tree)
os.environ["UMIYA_ONE_PRICE_FILE"] = one
logging.disable(logging.ERROR); warnings.filterwarnings("ignore")
import pandas as pd
from pathlib import Path
from src.engine import backtest_page as bp, early_history as eh, index_universe as iu
from src.engine.metrics import max_drawdown
from src.loaders import nse_long, benchmark_store, nse_indices as ni
from src.ui.views import backtest_view as bv
def fetch(name, *_a, **_k):
    p = Path(prices) / name
    return p if p.exists() else None
nse_long._fetch = fetch
nse_long._from_r2 = lambda name, *_a, **_k: (fetch(name), None)
from src.loaders import nse_early
CUT = os.environ.get("CUT")      # last session kept on both sides
if CUT:
    _l = nse_long.load
    def load(*a, **k):
        g = _l(*a, **k); c, v, r = g
        return (c.loc[:CUT], None if v is None else v.loc[:CUT], {**r, "last_session": CUT})
    nse_long.load = load
    if one == "1":
        from src.loaders import price_history as ph
        _p = ph.load
        def pload(*a, **k):
            c, v, r = _p(*a, **k)
            return (c.loc[:CUT], v, {**r, "last_session": CUT})
        ph.load = pload
def settings(**ch):
    d = bp.DEFAULT_CONFIG
    s = {"top_n": d["top_n"], "rebal_freq": d["rebal_freq"], "weight_method": d["weight_method"], "buffer_n": d["buffer_n"],
         "cost_bps": d["cost_bps"], "ema_period": d["ema_period"], "high_pct": d["high_pct"], "ath_pct": None,
         "exit_ema_period": d.get("exit_ema_period"), "exit_high_pct": d.get("exit_high_pct"), "exit_ath_pct": None, "ath_min_years": 3.0,
         "score_method": "sharpe", "weights": tuple(d["config_weights"]), "rule": bp.DEFAULT_RULE, "score_skip": int(d.get("score_skip") or 0),
         "no_buy_index": d.get("no_buy_index"), "hold_cap": d["hold_cap"]}
    choice = {"index": iu.DEFAULT_INDEX, "start": bp.DEFAULT_START, "end": None, "floor": 0.0, "early_stop": 50.0, "early_floor": 0.0, "early_costs": True}
    choice.update(ch)
    V = os.environ["VARIANT"]
    if V in ("ever", "none"):
        s["high_pct"], s["exit_high_pct"] = 1e-9, None
    if V == "ever":
        s["ath_pct"], s["ath_min_years"] = .80, 0.0
    print(V, {k: s[k] for k in ("ema_period", "exit_ema_period", "high_pct", "exit_high_pct", "ath_pct", "exit_ath_pct", "ath_min_years", "buffer_n", "top_n")}, flush=True)
    return s, choice
n500 = benchmark_store.history(period="max", symbol="^CRSLDX") if False else pd.read_csv("data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
store = ni.read_compact()
res_all = {}
for r in runs:
    key, start, *end = r.split(":")
    t = time.time()
    s, choice = settings(index=key, start=pd.Period(start, "M"))
    bounds = bv._history_bounds()
    choice["end"] = pd.Period(end[0], "M") if end else bounds["months"][-1]
    with bv.early_turn(choice):
        h = bv._history_inputs(pd.DataFrame(), choice, bounds)
        d = bp.DEFAULT_CONFIG
        res = bv._run(s, h, n500, d["stock_cap"], d["sector_cap"])
    eq = pd.Series(res["equity_curve"]).dropna(); eq.index = pd.DatetimeIndex(eq.index)
    sm = bp.summary(eq, n500)
    f = bv.gather(res, s, h, n500, False)
    sm2 = f["summary"]
    tr = pd.DataFrame(res["closed_trades"])
    ix = None
    rec = {"run": r, "from": eq.index[0], "to": eq.index[-1], "a_year": sm.a_year, "total": sm.total, "worst": max_drawdown(eq),
           "falls": [str(x) for x in bp.falls(eq, 1)],
           "months": sm.months, "trades": len(tr), "n500_a_year": sm.bench_a_year, "own_index": f["bm_name"], "own_a_year": sm2.bench_a_year,
           "own_worst": [repr(x) for x in bp.falls(bp.on_calendar(n500, eq.index).dropna(), 1)],
           "equity": eq, "closed": tr, "start": str(h["start"]), "years": f.get("years"), "close_fp": h["close_fingerprint"]}
    res_all[r] = rec
    print(r, rec["start"], f"{rec['from']:%Y-%m-%d} {rec['to']:%Y-%m-%d}", f"a year {100*rec['a_year']:.3f} worst {100*rec['worst']:.2f} trades {rec['trades']} months {rec['months']} n500 {100*rec['n500_a_year']:.2f} {rec['own_index']} {100*(rec['own_a_year'] or 0):.2f}", rec["falls"], f"{time.time()-t:.0f}s", flush=True)
    pickle.dump(res_all, open(out, "wb"))
