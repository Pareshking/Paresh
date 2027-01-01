"""The arrays scripts/research/monte_carlo_rules.py reads (S337): the live Backtest's prices, lists, gate and scores at every review.

    python scripts/research/monte_carlo_prep.py EARLY_CLOSE LONG_CLOSE OUT [PART PARTS]

Offsets are review days moved that many sessions earlier (0 is the site's own day). One file an offset, `day<k>.npz`; `base.npz` holds
what does not depend on the day. Scores come from the engine's own functions, among the members of the day. Read-only research.
"""
from __future__ import annotations

import logging
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]
FIVE = (0, 3, 6, 9, 12)          # the days every variant is run on
SPANS = (20, 50, 100, 150, 200, 250)


def main(early: str, long: str, out: Path, part: int = 0, parts: int = 1) -> None:
    logging.disable(logging.WARNING)
    warnings.filterwarnings("ignore")
    from src.engine import backtest_page as bp
    from src.engine import early_history as eh
    from src.engine import index_universe as iu
    from src.engine import rebalance_calendar as rc
    from src.engine.backtester import _calendar_period_sharpe, _rolling_high_at, anchor_frame, daily_log_returns, winsorised_z
    from src.engine.membership import members_on

    e, lng = pd.read_parquet(early), pd.read_parquet(long)
    e.index, lng.index = pd.DatetimeIndex(e.index), pd.DatetimeIndex(lng.index)
    lists = eh.lists()
    joined = eh.join_membership("nifty_500", iu.index_history("nifty_500"), lists)
    big = eh.join_membership("nifty_100", iu.index_history("nifty_100"), lists)
    ever = set(iu.ever_members(joined))
    px, _ = eh.join_close(e[[c for c in e if c in ever]].astype("float32"), lng[[c for c in lng if c in ever]].astype("float32"))
    # as the engine: a company taken over is worth its whole last price, not half (28 Dec 2026; without the lists 27.9% a year read 28.6)
    px, gate, _ = eh.period_rules(px[sorted(px)], stop_value=0.5, paid=lists["paid"], nothing=lists["nothing"])
    px = px.loc[:"2026-12-01"].dropna(axis=1, how="all")
    gate = gate.reindex(index=px.index, columns=px.columns)
    sec, _ = bp.industry_map(sorted(px), bp.index_file_industries())
    sec = eh.sectors(lists, px.columns, sec)
    dates = px.index
    ff = px.ffill()
    sig = np.array([i for i in rc.signal_positions(dates, 0, rc.THROUGHOUT)
                    if pd.Period("1999-07", "M") <= rc.book_month(dates[i]) <= pd.Period("2026-11", "M")])
    end = int(dates.searchsorted(pd.Timestamp("2026-11-30"), side="right")) - 1
    out.mkdir(parents=True, exist_ok=True)
    if part == 0:
        bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
        level = bench.reindex(dates).ffill()
        up = (level > level.ewm(span=200, min_periods=100).mean()) | level.ewm(span=200, min_periods=100).mean().isna()
        np.savez(out / "base.npz", ff=ff.to_numpy("float64"), raw=px.to_numpy("float32"), dates=dates.to_numpy(), cols=np.array(px.columns, str),
                 sec=pd.factorize(np.array([sec.get(c, "Other") for c in px.columns]))[0], sig=sig, end=end, bench=level.to_numpy(), up=up.to_numpy())
    want = [k for i, k in enumerate(range(16)) if i % parts == part]
    if not want:
        return
    log_ret, anchor = daily_log_returns(px), anchor_frame(px)
    ema = {n: px.ewm(span=n).mean() for n in SPANS}
    vol = log_ret.rolling(126, min_periods=60).std(ddof=0)
    for k in want:
        at = sig - k
        mem, large = [], []
        for i, j in zip(sig, at):
            day = (rc.member_day(dates[i], rc.THROUGHOUT) if k == 0 else dates[j]).date()
            mem.append(px.columns.isin(members_on(joined, day, canonical=True)))
            m = members_on(big, day, canonical=True)
            large.append(px.columns.isin(m) if m else np.zeros(px.shape[1], bool))
        mem = np.array(mem)

        def zs(shift: int, metric: str, at=at, mem=mem) -> np.ndarray:
            z = np.full((5, len(at), px.shape[1]), np.nan, "float32")
            for q, j in enumerate(at - shift):
                w = np.flatnonzero(mem[q])
                p, r, a = px.iloc[:, w], log_ret.iloc[:, w], anchor.iloc[:, w]
                for n, months in enumerate((1, 3, 6, 9, 12)):
                    z[n, q, w] = winsorised_z(_calendar_period_sharpe(p, r, int(j), months, prices_anchor=a, metric=metric)[0]).to_numpy()
            return z
        got = {"z": zs(0, "sharpe")}
        if k in FIVE:
            got |= {"z5": zs(5, "sharpe"), "z21": zs(21, "sharpe"), "zr": zs(0, "return")}
        month = {n: (ff.iloc[at].to_numpy() / ff.iloc[np.maximum(at - n, 0)].to_numpy() - 1).astype("float32") for n in (21, 252)}
        np.savez(out / f"day{k}.npz", at=at, mem=mem, large=np.array(large), gate=gate.iloc[at].to_numpy(), p=px.iloc[at].to_numpy("float64"),
                 high=np.array([_rolling_high_at(px, int(j)).to_numpy() for j in at]), vol=vol.iloc[at].to_numpy("float32"), r21=month[21], r252=month[252],
                 **{f"ema{n}": v.iloc[at].to_numpy("float64") for n, v in ema.items()}, **got)
        print("day", k, len(at), px.shape, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), *map(int, sys.argv[4:6]))
