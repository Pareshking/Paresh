"""The 20/50 EMA cross as entry and exit on the monthly book (owner, 1 Dec 2026: "How about we use legendry 20
and 50 EMA cross for entry and exit for our back test ? Let's test it"; read-only research, S256).

Bull = the stock's 20-day EMA above its 50-day EMA (adjust=False, the charting-site form; min_periods = the slow
span), on adjusted closes. Two ways to use it, both fixed before any result was read:
  A. at the month-end signal close (the engine's gate): entry = a name is BOUGHT only if bull; exit = a held name
     is SOLD at the rebalance if it is not bull; both = entry and exit. Same run as rs_supertrend.py's baseline
     (the record's rules, Nifty 500 as it stood, Jan 2010 to date, 30 bps).
  B. a daily exit: inside each month, a holding is sold at the close after the first bearish cross (fast falls
     below slow) and the money earns 6.5% a year until the next rebalance; 30 bps on the sale. Same replay as
     rs_daily_exit_cash.py.
Neighbours: (10,30) (20,100) (30,60) (50,200) beside (20,50).
Pass rule (S243's): at least +0.5 pts a year against the baseline in the whole run AND in both halves (2010-17,
2018-26), worst fall no deeper, AND the neighbours do the same.

    python scripts/research/ema_cross.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rs_daily_exit_cash import replay  # noqa: E402
from rs_supertrend import run, stats  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402

PAIRS = ((20, 50), (10, 30), (20, 100), (30, 60), (50, 200))


def bull(px: pd.DataFrame, fast: int, slow: int) -> pd.DataFrame:
    f = px.ewm(span=fast, adjust=False, min_periods=slow).mean()
    s = px.ewm(span=slow, adjust=False, min_periods=slow).mean()
    return f > s


def verdict(x: dict, base: dict) -> str:
    d = {k: x[k] - base[k] for k in ("a year %", "2010-17 %", "2018-26 %")}
    ok = all(v >= 0.5 for v in d.values()) and x["worst fall %"] >= base["worst fall %"]
    return (f"run {d['a year %']:+.2f}  2010-17 {d['2010-17 %']:+.2f}  2018-26 {d['2018-26 %']:+.2f} pts;"
            f" worst fall {x['worst fall %']:.1f}% (base {base['worst fall %']:.1f}%)  {'PASS' if ok else 'fail'}")


def main(close_path: str) -> None:
    close = pd.read_parquet(close_path)
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    cols = sorted(iu.ever_members(iu.index_history("nifty_500")) & set(close.columns))
    pf = close.loc[:, cols].astype("float64").ffill()
    res = run(close, bench)
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    base = stats(eq)
    print("baseline", {k: round(v, 2) for k, v in base.items()}, flush=True)
    print("\nA. at the month-end signal close:")
    for fast, slow in PAIRS:
        g = bull(pf, fast, slow)
        for mode in ("entry", "exit", "both"):
            e = pd.Series(run(close, bench, g, mode)["equity_curve"]).dropna()
            e.index = pd.DatetimeIndex(e.index)
            print(f"  EMA {fast}/{slow} {mode:5s}  a year {stats(e)['a year %']:.2f}%  {verdict(stats(e), base)}", flush=True)
    tb = res["tradebook"]
    rbase = stats(replay(tb, pf, None))
    print(f"\nB. daily exit on the bearish cross (replay without exits: {rbase['a year %']:.2f}% a year, cash at 6.5%):")
    for fast, slow in PAIRS:
        x = stats(replay(tb, pf, bull(pf, fast, slow)))
        print(f"  EMA {fast}/{slow} daily exit  a year {x['a year %']:.2f}%  {verdict(x, rbase)}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
