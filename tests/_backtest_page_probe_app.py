"""AppTest probe: the whole Backtest page on a canned run (S264 T01-014).

The long price file, the run, the benchmark and the download are stubbed; everything the page draws
from them is its own code. tests/test_backtest_research_options.py reads every widget's form from this
run, and tests/test_backtest_derived_cache.py counts how often the figures are cut from the run.
"""
import pandas as pd
import streamlit as st

from src.ui.views import backtest_view as bv
from tests.test_backtest_page import _fake_run

res, bench = _fake_run()
days = res["equity_curve"].index
# The trade table and the rebalance log read these too (_fake_run serves the figures only).
res["closed_trades"] = res["closed_trades"].assign(**{
    "Entry Date": f"{days[50]:%d %b %Y}", "Entry Price": 100.0, "Exit Price": [110.0, 98.0, 105.0],
    "Reason for Exit": "Trend Breakdown"})
res["tradebook"] = pd.DataFrame({
    "Period": f"{days[50]:%d %b %Y} → {days[100]:%d %b %Y}", "Period Start": days[50], "Action": "🟢 BUY (Entry)",
    "Symbol": ["A", "B", "C"], "Price": 100.0, "Return %": 0.0, "Weight %": 5.0,
    "Reason / Signal": "New Momentum Leader (Rank #3)"})
MONTHS = list(pd.period_range("2010-01", "2013-04", freq="M"))
h = {"key": "nifty_500", "name": "Nifty 500", "close": pd.DataFrame({"A": 1.0}, index=days),
     "close_fingerprint": "probe", "membership": {}, "start": MONTHS[0], "end": MONTHS[-1], "months": len(MONTHS),
     "floor": 0.0, "traded_value": None, "traded_fingerprint": None, "moved": None, "sector_map": {},
     "unlabelled": 0, "priced": 1429, "to_latest": True, "first": MONTHS[0], "latest": MONTHS[-1]}

calls = st.session_state.setdefault("probe_calls", {"gather": 0, "history_spec": 0})
real = {name: getattr(bv, name) for name in ("_history_bounds", "_history_inputs", "fetch_benchmark_history",
                                             "is_default", "_run", "_store", "_export", "gather", "history_spec")}


def _counted(name):
    def call(*a, **k):
        calls[name] += 1
        return real[name](*a, **k)
    return call


bv._history_bounds = lambda: {"months": MONTHS}
bv._history_inputs = lambda rank_df, choice, bounds: h
bv.fetch_benchmark_history = lambda **_k: bench
bv.is_default = lambda *_a: False
bv._run = lambda *_a: res
bv._store = lambda: None
bv._export = lambda *_a: b"probe"
bv.gather = _counted("gather")
bv.history_spec = _counted("history_spec")
try:
    bv.render_backtest_view(pd.DataFrame(), 0.05, 0.40, (0.1, 0.3, 0.3, 0.2, 0.1))
finally:
    for name, fn in real.items():
        setattr(bv, name, fn)
