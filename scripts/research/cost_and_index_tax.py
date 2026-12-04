"""Costs and tax against the alternative (audit 11 Nov 2026, TODO S123 and S124;
read-only research, owner: "I will go with your recommendation").

S123  The History backtest at 30, 50 and 75 bps a round trip, for the record's
      rules (six-monthly reset, the 15% hold cap, 5% buys). The pre-tax figure
      comes from the backtest itself; nothing else changes between the runs.
S124  The strategy after tax (src/engine/after_tax.py's share-lot replay,
      sold at the end) beside a Nifty 500 index position bought at the start and
      sold at the end, taxed once: long-term 12.5% + 4% cess = 13% above Rs 1.25
      lakh. Both price-only (no dividends either side; see S125). Today's rates
      for every year, as in the S111 script. The index position pays no costs
      and no expense ratio, which flatters it slightly.

    python scripts/research/cost_and_index_tax.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import rebalance_rules_after_tax as rr  # noqa: E402
from src.engine.after_tax import index_after_tax  # noqa: E402,F401  (S264 C10-018: one copy of the rates)
from src.engine import metrics  # noqa: E402

RULE = "4 semi_reset"     # the record's rule from the 30 Nov 2026 signal
WINDOWS = (("Nifty 500 2010-26", "nifty_500", "2010-01-01"),
           ("750 2026", "nifty_total_market", "2026-01-01"))
COSTS = (30.0, 50.0, 75.0)
# The only index here: data/benchmarks.csv holds no Nifty Total Market series, so the 750 window's book is
# set against the Nifty 500 too, and the columns say so (S264 C14-011).
BENCH = "Nifty 500"


def rate(v0: float, v1: float, years: float) -> tuple[float, str]:
    """A year compounded, or the plain total under a year: the site does not scale a part year
    up (src/engine/backtest_page.a_year), and eleven months of 2026 were annualised here (S264 C14-011)."""
    if years < 1:
        return (v1 / v0 - 1) * 100, "% (under a year, not annualised)"
    return rr.cagr(v0, v1, years), "%/yr"


def main(path: str) -> None:
    close = pd.read_parquet(path)
    if "date" in close.columns:
        close = close.set_index("date")
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    for label, key, start in WINDOWS:
        for bps in COSTS:
            res, (pre, post) = rr.run(close, bench, key, start, RULE, cost_bps=bps)
            eq = pd.Series(res["equity_curve"]).dropna()
            eq.index = pd.DatetimeIndex(eq.index)
            yrs = metrics.calendar_years(eq.index[0], eq.index[-1])
            v, v_tax, iyrs = index_after_tax(bench, eq.index[0], eq.index[-1])
            pre_s, unit = rate(eq.iloc[0], eq.iloc[-1], yrs)
            post_s, _ = rate(rr.CAPITAL, post["after_liquidation"], yrs)
            pre_i, _ = rate(rr.CAPITAL, v, iyrs)
            post_i, _ = rate(rr.CAPITAL, v_tax, iyrs)
            pts = "pts/yr" if unit == "%/yr" else "pts"
            row = {
                "window": label, "cost bps": bps, "index": BENCH,
                "from": f"{eq.index[0]:%Y-%m-%d}", "to": f"{eq.index[-1]:%Y-%m-%d}",
                f"strategy pre-tax {unit}": round(pre_s, 2),
                f"strategy after tax, sold at end {unit}": round(post_s, 2),
                f"{BENCH} pre-tax {unit}": round(pre_i, 2),
                f"{BENCH} after tax, sold at end {unit}": round(post_i, 2),
                f"lead pre-tax {pts}": round(pre_s - pre_i, 2),
                f"lead after tax {pts}": round(post_s - post_i, 2),
            }
            print(row, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
