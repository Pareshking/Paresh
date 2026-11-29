"""The daily exit on a relative-strength flip, with cash earning 6.5% a year (S243 left this unchecked: the first
replay held the money from an exit at 0%, which flatters nothing but understates the exit).

Same replay as rs_daily_exit.py part 1, except that money sitting in cash after an exit (and the book's own small
cash) earns 6.5% a year, compounded daily over 252 sessions. Bar, as before and fixed first: at least +0.5 pts a
year against the same replay without exits, in the run and in both halves, max drawdown no deeper.

    python scripts/research/rs_daily_exit_cash.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rs_supertrend import run, stats, supertrend_bull  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402

COST = 0.003
CASH = 0.065
DAILY = (1 + CASH) ** (1 / 252) - 1


def replay(tb: pd.DataFrame, pf: pd.DataFrame, bull: pd.DataFrame | None) -> pd.Series:
    tb = tb[tb["Action"].str.contains("BUY|HOLD")].copy()
    tb["s"] = pd.to_datetime(tb["Period Start"])
    tb["e"] = pd.to_datetime(tb["Period"].str.split("→").str[1].str.strip(), format="%d %b %Y")
    dates = pf.index
    level, out = 1.0, []
    for (s, e), g in tb.groupby(["s", "e"], sort=True):
        i, j = dates.get_loc(s), dates.get_loc(e)
        syms = [x for x in g["Symbol"] if x in pf.columns]
        w = g.set_index("Symbol")["Weight %"].reindex(syms).to_numpy() / 100
        px = pf[syms].iloc[i:j + 1].to_numpy()
        n = len(px)
        grow = (1 + DAILY) ** np.arange(n)
        val = px / px[0] * w
        if bull is not None:
            b = bull[syms].iloc[i:j + 1].to_numpy()
            for k in range(len(syms)):
                flips = np.where(b[:-1, k] & ~b[1:, k])[0] + 1
                flips = flips[flips < n - 1]
                if len(flips):
                    t = flips[0] + 1
                    val[t:, k] = val[t, k] * (1 - COST) * grow[: n - t]
        cash = (1 - w.sum()) * grow
        path = (np.nansum(val, axis=1) + cash) * level
        out.append(pd.Series(path[1:], index=dates[i + 1:j + 1]))
        level = path[-1]
    return pd.concat(out)


def main(close_path: str) -> None:
    close = pd.read_parquet(close_path)
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    cols = sorted(iu.ever_members(iu.index_history("nifty_500")) & set(close.columns))
    pf = close.loc[:, cols].astype("float64").ffill()
    b = bench.reindex(pf.index).ffill()
    rs = pf.div(b, axis=0)
    tb = run(close, bench)["tradebook"]
    ps = stats(replay(tb, pf, None))
    print(f"replay without exits: {ps['a year %']:.2f}% a year, max drawdown {ps['worst fall %']:.1f}% (cash at 6.5%)")
    exits = {f"Supertrend({p},{m:g}) on RS": supertrend_bull(rs, p, m) for p, m in ((10, 3.0), (14, 3.0), (20, 3.0))}
    exits["RS below its 50D EMA"] = rs > rs.ewm(span=50, adjust=False, min_periods=30).mean()
    for name, bull in exits.items():
        x = stats(replay(tb, pf, bull))
        d = {k: x[k] - ps[k] for k in ("a year %", "2010-17 %", "2018-26 %")}
        ok = all(v >= 0.5 for v in d.values()) and x["worst fall %"] >= ps["worst fall %"]
        print(f"  {name:26s} run {d['a year %']:+.2f}  2010-17 {d['2010-17 %']:+.2f}  2018-26 {d['2018-26 %']:+.2f} pts;"
              f" max drawdown {x['worst fall %']:.1f}%  {'PASS' if ok else 'fail'}")


if __name__ == "__main__":
    main(sys.argv[1])
