#!/usr/bin/env python3
"""data/strong_by_size.csv: did the strongest shares inside each size lead too? (S389, row 14)

A row a month since January 2016 and a column a size: what the strongest fifth of that index's shares made in the month, less what all its shares
made on average, in points and before costs. The ranking, the months and a share's month are data/momentum_health.csv's (rank_history.snapshots,
momentum_health.month_ends and held_return), with each month's members of that index. The micro companies begin with their list, in 2021. Last column:
of the 100 strongest shares of the Nifty 500, how many were not among them a month before. Once a month, in
"Momentum health", after that job's own files. Read by the new Market page (figures/market.py, "Do the 100 strongest shares still lead?").

    python scripts/build_strong_by_size.py [--long nse_long_close.parquet] [--out data/strong_by_size.csv]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.membership import members_on  # noqa: E402

OUT = ROOT / "data" / "strong_by_size.csv"
SIZES = ("nifty_50", "nifty_next_50", "nifty_midcap_150", "nifty_smallcap_250", "nifty_microcap_250")
BROAD, NEW = "nifty_500", "new_of_100"
FIRST = pd.Period("2016-01", "M")
ENOUGH = .9         # of an index's shares that must be ranked in a month; a month with fewer is left blank


def build(close: pd.DataFrame) -> pd.DataFrame:
    """Months by size: the strongest fifth less the average share, in points."""
    from src.engine import index_universe as iu
    from src.engine import momentum_health as mh
    from src.engine.rank_history import snapshots
    out = {}
    for key in (*SIZES, BROAD):
        members = iu.index_history(key)
        px = close[sorted(iu.ever_members(members) & set(close.columns))].astype("float64")
        first = max(FIRST - 1, iu.first_month(members))             # ranked at a month's end, held through the next month
        ends = [d for d in mh.month_ends(px) if pd.Period(d, freq="M") >= first]
        ends = ends if mh._complete(ends[-1]) else ends[:-1]
        snap, filled, rows = snapshots(px, ends[:-1], membership=members), px.ffill(), {}
        new, before = {}, set()
        for a, b in zip(ends[:-1], ends[1:], strict=True):
            day = snap[(snap["date"] == a) & snap["in_index"]].dropna(subset=["score"])
            score = pd.Series(day["score"].to_numpy(), index=day["symbol"].to_numpy())
            score = score[px.loc[a].reindex(score.index).notna()].sort_values(ascending=False)
            if len(score) < ENOUGH * len(members_on(members, a)):
                continue
            best = set(score.index[:int(len(score) * mh.TOP_FRACTION)])
            if key == BROAD:
                if before and best:
                    new[pd.Period(b, freq="M")] = 100 * len(best - before) / len(best)
                before = best
            made = mh.held_return(px.loc[a], filled.loc[b], score.index) * 100
            rows[pd.Period(b, freq="M")] = float(made.iloc[:int(len(score) * mh.TOP_FRACTION)].mean() - made.mean())
        out[key] = pd.Series(rows)
        if key == BROAD:            # not what they made: how many of the strongest were new in the month
            out[NEW] = pd.Series(new)
            del out[key]
            continue
        print(f"{key}: {len(rows)} of {len(ends) - 1} months, led in {(out[key] > 0).sum()}", flush=True)
    return pd.DataFrame(out).sort_index()


def problems(table: pd.DataFrame, today: pd.Timestamp) -> list[str]:
    bad = [f"{k}: fewer than 24 months" for k in table if table[k].notna().sum() < 24]
    if (pd.Period(today, freq="M") - table.index[-1]).n > 2:
        bad.append(f"the newest month is {table.index[-1]}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--long")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    if a.long:
        close = pd.read_parquet(a.long)
        close.index = pd.DatetimeIndex(close.index)
    else:
        from src.loaders import nse_long
        held = nse_long.load(with_value=False)
        if held is None:
            raise SystemExit("::error::NSE's long file could not be read; the stored file is kept")
        close = held[0]
    table = build(close)
    bad = problems(table, pd.Timestamp.today())
    if bad:
        raise SystemExit("::error::not written: " + "; ".join(bad))
    table.round(4).rename_axis("month").to_csv(a.out)
    print(f"{len(table)} months -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
