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
    V, EARLY, DIST = NOW
    if V in ("ever", "none"):
        s["high_pct"], s["exit_high_pct"] = 1e-9, None
    if V == "ever":
        s["ath_pct"], s["ath_min_years"] = DIST, 0.0
    if V == "year": s["high_pct"] = DIST
    0 and print(V, {k: s[k] for k in ("ema_period", "exit_ema_period", "high_pct", "exit_high_pct", "ath_pct", "exit_ath_pct", "ath_min_years", "buffer_n", "top_n")}, flush=True)
    return s, choice
n500 = benchmark_store.history(period="max", symbol="^CRSLDX") if False else pd.read_csv("data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
store = ni.read_compact()

from src.engine import after_tax as at, backtest_rules as br
import src.engine.backtester as bt
fn = bt.run_backtest
while hasattr(fn, "__wrapped__"): fn = fn.__wrapped__
bv.run_backtest = fn                        # no cache: the replay must see every fill
out_all = {}
for r in runs:
    key, start = r.split(":"); bounds = bv._history_bounds()
    for NOW in [(v, e, .80) for v in ("year", "ever") for e in (0, 4, 8, 12, 16)] + [(v, 0, d) for v in ("year", "ever") for d in (.75, .85)]:
        t = time.time(); s, choice = settings(index=key, start=pd.Period(start, "M")); choice["end"] = bounds["months"][-1]
        with bv.early_turn(choice):
            h = bv._history_inputs(pd.DataFrame(), choice, bounds); d = bp.DEFAULT_CONFIG
            cost = at.one_way_cost(s["cost_bps"]); t0 = h["start"].start_time
            reps = [at.Replay(pd.Timestamp(t0), taxed=x, cost=cost) for x in (False, True)]
            o1, o2 = bt._drift_holdings, bt._step_portfolio_allocation
            bt._drift_holdings, bt._step_portfolio_allocation = at.fill_hooks(o1, o2, lambda q, px, w: [z.rebalance(q, px, w) for z in reps])
            try:
                with br.review_day(NOW[1]): res = bv._run(s, h, n500, d["stock_cap"], d["sector_cap"])
            finally: bt._drift_holdings, bt._step_portfolio_allocation = o1, o2
        eq = pd.Series(res["equity_curve"]).dropna(); eq.index = pd.DatetimeIndex(eq.index); f = h["close"].astype("float64").ffill()
        end = at.valuation_day(f, res, reps); pre, post = (z.finish(end, f.loc[end]) for z in reps); y = (eq.index[-1] - eq.index[0]).days / 365.25
        g = [at.cagr(at.CAPITAL, v, y) for v in (pre["value"], post["after_liquidation"])]
        out_all[(r, *NOW)] = {"equity": eq, "pre": g[0], "post": g[1], "trades": len(res["closed_trades"])}
        print(r, *NOW, f"a year {100*bp.a_year(eq):.2f} replay {g[0]:.2f} after tax {g[1]:.2f} worst {100*max_drawdown(eq):.1f} trades {len(res['closed_trades'])} {time.time()-t:.0f}s", flush=True)
        pickle.dump(out_all, open(out, "wb"))
