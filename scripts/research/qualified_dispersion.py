"""Share qualified and return dispersion, each month-end from 2010, against the
next month's momentum spread (TODO S110, item 2; research, read-only).

Qualified: the strategy's own price gates (backtester.py: close above its
50-day EMA, pandas ewm span 50, and at least 80% of its 52-week high, the last
365 days rolling) among the Nifty 500's point-in-time members. Dispersion: the cross-sectional
standard deviation of the members' returns over the month, the measure of
Stivers and Sun (JFQA 45(4), 2010), who found it negatively related to the
next momentum premium.

    python scripts/research/qualified_dispersion.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.engine import index_universe as iu  # noqa: E402
from src.engine.backtester import _rolling_high_at  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.engine.track_record import TRACK_RECORD_CONFIG  # noqa: E402


def gate(close: pd.DataFrame, ema: pd.DataFrame, pos: int, cols) -> tuple[pd.Series, pd.Series]:
    """(priced, qualified) for `cols` on row `pos`: the engine's own buy gates, read from the engine, not
    retyped. The EMA span and the 52-week-high fraction are the record's (TRACK_RECORD_CONFIG, as
    backtester.run_backtest takes them); `> 0` is the engine's third condition. The 52-week high is
    backtester._rolling_high_at's: the last 365 days, rolling, with config.HIGH_52W_MIN_OBSERVATIONS
    prints (owner, 24 Nov 2026), as the Backtest page and the Screener read it for every month. This
    script typed the last 252 rows (S264 C14-024; not re-run since); the record keeps them only to replay its months
    signalled before TRACK_RECORD_CONFIG["high_rule_from"] (30 Nov 2026), so these readings are the
    Backtest page's, not the record's replay. The backtester's EMA warm-up (30 closes) never binds here:
    a name without 30 closes has no 52-week high (126 closes)."""
    cfg = TRACK_RECORD_CONFIG
    p, e = close.iloc[pos][cols], ema.iloc[pos][cols]
    high = _rolling_high_at(close, pos)[cols]
    ok = p.notna() & e.notna() & high.notna()
    return ok, ((p > e) & (p >= cfg["high_pct"] * high) & (p > 0))[ok]


def monthly_readings(close: pd.DataFrame) -> pd.DataFrame:
    hist = iu.index_history("nifty_500")
    ema = close.ewm(span=TRACK_RECORD_CONFIG["ema_period"]).mean()
    ends = close.groupby(close.index.to_period("M")).apply(lambda s: s.index[-1])
    rows = []
    prev = None
    for t in ends:
        if t < pd.Timestamp("2010-01-01"):
            prev = t
            continue
        mem = [s for s in members_on(hist, t) if s in close.columns]
        ok, q = gate(close, ema, close.index.get_loc(t), mem)
        disp = np.nan
        if prev is not None:
            r = (close.loc[t, mem] / close.loc[prev, mem] - 1).dropna()
            r = r[(r > -0.9) & (r < 3)]
            disp = float(r.std(ddof=0))
        rows.append({"date": t, "members": int(ok.sum()), "qualified_share": float(q.mean()), "dispersion": disp})
        prev = t
    return pd.DataFrame(rows)


def main(path: str) -> None:
    close = pd.read_parquet(path)
    if "date" in close.columns:
        close = close.set_index("date")
    close.index = pd.DatetimeIndex(close.index)
    d = monthly_readings(close)
    sp = pd.read_csv(Path(__file__).resolve().parents[2] / "data" / "momentum_health.csv", parse_dates=["date"])
    d["month"] = d["date"].dt.to_period("M")
    sp["month"] = sp["date"].dt.to_period("M")
    m = d.merge(sp[["month", "spread"]], on="month")
    print(f"months {len(m)}, {m['date'].iloc[0]:%b %Y} to {m['date'].iloc[-1]:%b %Y}")
    print(m[["qualified_share", "dispersion"]].describe().round(3).to_string())
    for col in ("qualified_share", "dispersion"):
        rho = m[col].rank().corr(m["spread"].rank())  # Spearman = Pearson on ranks (no scipy)
        m["q"] = pd.qcut(m[col], 4, labels=["lowest", "2", "3", "highest"])
        g = m.groupby("q", observed=True)["spread"]
        print(f"\n{col}: Spearman with next month's spread {rho:+.2f}")
        print(pd.DataFrame({"months": g.size(), "mean": g.mean().round(2), "share<0": g.apply(lambda s: (s < 0).mean()).round(2),
                            "worst": g.min().round(1)}).to_string())
    print("\nlatest:", m.iloc[-1][["date", "members", "qualified_share", "dispersion"]].to_dict())
    m.drop(columns=["q"]).to_csv(Path(path).with_name("qualified_dispersion.csv"), index=False)


if __name__ == "__main__":
    main(sys.argv[1])
