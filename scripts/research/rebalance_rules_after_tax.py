"""Four rebalancing rules, before and after an estimate of Indian capital-gains tax
(owner, 8 Nov 2026: "do research ... for all 4 cases using the backtest we already
have"; read-only research, TODO S111).

  1 monthly_reset   every holding back to 5% each month (the record until 30 Nov 2026)
  2 owner           winners run to 15%; each new buy is 5% of the account at the last
                    31 March, paid from cash (fewer shares when short); leftover cash
  3 annual_reset    as 2, and every holding back to 5% once a year (the March signal)
  4 semi_reset      as 2, and every holding back to 5% twice a year (March, September),
                    like NSE's momentum indices (semi-annual) and one Weekend Investing basket

The backtester runs each rule for the whole run on the record's other settings (same selection,
filters, buffer, 30 bps; _engine_run.record_kwargs, so the 52-week high is the record's: the last
252 sessions up to the 30 Nov 2026 signal, the rolling 365 days from it; S264 C14-003). The
share-lot replay that estimates tax, its rates and its simplifications are src/engine/after_tax.py
(S264 C10-018), the module the Backtest page's stored after-tax figure also reads; that figure is
built with the page's own settings, the rolling 365 days for every month.

    python scripts/research/rebalance_rules_after_tax.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _engine_run import hold_rule, record_kwargs  # noqa: E402
from src.engine.after_tax import (  # noqa: E402,F401  (re-exported for the research scripts)
    CAPITAL, LT_EXEMPT, LT_RATE, ST_RATE, Replay, cagr, fy)
from src.engine import after_tax  # noqa: E402
from src.engine.metrics import max_drawdown  # noqa: E402
from src.engine import metrics  # noqa: E402

# Each rule for the whole run, all four of its settings given, so the record's forward-dated rule (from the
# 30 Nov 2026 signal) cannot reach a rule tested throughout.
RULES = {
    "1 monthly_reset": hold_rule(),
    "2 owner": hold_rule(hold_cap=0.15, buy_size=0.05),
    "3 annual_reset": hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=(3,)),
    "4 semi_reset": hold_rule(**after_tax.LIVE_RULE),      # the record's own rule, from its config
}


def run(close, bench, key, start, rule, fill_rule_from=None, cost_bps=None):
    """after_tax.run for one of RULES by name, on the record's settings; `cost_bps` another round-trip
    cost than the record's."""
    settings = record_kwargs() if cost_bps is None else record_kwargs(cost_bps=cost_bps)
    return after_tax.run(close, bench, key, start, RULES[rule], fill_rule_from=fill_rule_from, settings=settings)


def main(path: str) -> None:
    close = pd.read_parquet(path)
    if "date" in close.columns:
        close = close.set_index("date")
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    rows = {}
    for label, key, start in (("history 2010-26 (Nifty 500)", "nifty_500", "2010-01-01"),
                              ("record 2026 (750)", "nifty_total_market", "2026-01-01")):
        for rule in RULES:
            res, (pre, post) = run(close, bench, key, start, rule)
            eq = pd.Series(res["equity_curve"]).dropna()
            eq.index = pd.DatetimeIndex(eq.index)
            yrs = metrics.calendar_years(eq.index[0], eq.index[-1])
            row = {
                "backtest a year %": cagr(eq.iloc[0], eq.iloc[-1], yrs),
                "replay pre-tax a year %": cagr(CAPITAL, pre["value"], yrs),
                "after tax paid a year %": cagr(CAPITAL, post["value"], yrs),
                "after tax if sold at end a year %": cagr(CAPITAL, post["after_liquidation"], yrs),
                "tax paid, Rs lakh": post["tax_paid"] / 1e5,
                "worst drawdown %": max_drawdown(eq) * 100,
                "volatility %": metrics.annual_volatility(eq.pct_change().dropna()) * 100,
            }
            rows[(label, rule)] = row
            print(label, rule, {k: round(v, 2) for k, v in row.items()}, flush=True)
    print("\n" + pd.DataFrame(rows).T.round(2).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
