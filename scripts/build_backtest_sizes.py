#!/usr/bin/env python3
"""Two small tables the Backtest's size settings read (S343): actual closes, and all of NSE's trading a day.

    python scripts/build_backtest_sizes.py --pack nse_raw_pack.parquet --long nse_long_close.parquet \\
        --report nse_long_report.json --early-full nse_early_full.parquet

The price files are adjusted: every later split divides them. A market cap, or a number of whole shares, needs the price
that was paid. The actual price over the adjusted one is flat between two actions, so one actual close at the start of
each flat stretch gives every other day (src/loaders/backtest_sizes.py). An actual close never changes, so a later split
does not spoil this table; it only needs a new row, which the next run of this script writes.

data/reference/actual_closes.parquet   symbol, date, close: Rs, as printed that day; `through` in its last column
data/reference/nse_turnover.parquet    date, crore: every share dealt on NSE that day
The inputs are the release's own files (nse_long_prices.yml, nse_early_prices.yml). Nothing is fetched here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.config import CRORE  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402
from src.loaders import nse_value  # noqa: E402

OUT = ROOT / "data" / "reference"
STEP = 5e-4          # a change of the ratio over this is an action; the smallest one on file is some 1%


def stretches(actual: pd.DataFrame, adjusted: pd.DataFrame) -> pd.DataFrame:
    """symbol, date, close at the first session of every flat stretch of actual over adjusted."""
    rows = []
    for s in adjusted.columns.intersection(actual.columns):
        a, b = actual[s].reindex(adjusted.index).to_numpy(float), adjusted[s].to_numpy(float)
        at = np.flatnonzero(np.isfinite(a) & np.isfinite(b) & (b > 0) & (a > 0))
        if len(at):
            r = np.log(a[at] / b[at])
            new = np.r_[True, np.abs(np.diff(r)) > STEP]
            rows.append(pd.DataFrame({"symbol": s, "date": adjusted.index[at[new]], "close": a[at[new]]}))
    return pd.concat(rows, ignore_index=True)


def turnover(pack: pd.DataFrame) -> pd.Series:
    """Rs crore of every share dealt on NSE, a day; the mirror's scaled days (nse_value) put right."""
    ratio = (pack["value"] / (pack["close"] * pack["volume"])).replace([np.inf, -np.inf], np.nan)
    scaled = nse_value.is_scaled(ratio.groupby(pack["date"]).median())
    total = pack.groupby("date")["value"].sum()
    return total.where(~scaled, total / nse_value.MIRROR_SCALE) / CRORE


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("--pack", "--long", "--report", "--early-full"):
        ap.add_argument(name, required=True)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    pack = pd.read_parquet(a.pack, columns=["date", "mkt", "series", "symbol", "close", "prev_close", "high", "low", "volume", "value"])
    long = pd.read_parquet(a.long)
    long.index = pd.DatetimeIndex(long.index)
    landed = json.loads(Path(a.report).read_text(encoding="utf-8"))["renames_landed"]
    raw = na.wide(pack)["close"]
    raw.index = pd.DatetimeIndex(raw.index)
    raw = npx.join_landed(raw, landed)
    for s in long.columns.difference(raw.columns):      # an old name the long file keeps beside its successor
        to = npx.landed_in(landed, s)
        if to in raw:
            raw[s] = raw[to]
    after = stretches(raw, long)
    full = pd.read_parquet(a.early_full, columns=["company", "date", "close", "adj_close"])
    before = stretches(full.pivot(index="date", columns="company", values="close"), full.pivot(index="date", columns="company", values="adj_close"))
    out = pd.concat([before, after]).drop_duplicates(["symbol", "date"]).sort_values(["symbol", "date"], ignore_index=True)
    out["close"] = out["close"].astype("float32")
    out["symbol"] = out["symbol"].astype(str)
    day = f"{long.index[-1]:%Y-%m-%d}"
    out.attrs = {}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    out.assign(through=day).astype({"through": "category"}).to_parquet(Path(a.out) / "actual_closes.parquet", index=False, compression="zstd")
    t = turnover(pack[pack["series"].isin(na.PRICE_SERIES)]).rename("crore").astype("float32").rename_axis("date").reset_index()
    t.to_parquet(Path(a.out) / "nse_turnover.parquet", index=False, compression="zstd")
    print(f"{len(out):,} actual closes of {out['symbol'].nunique():,} shares through {day}; no actual close for "
          f"{len(long.columns.difference(after['symbol']))}; {len(t):,} days of trading, {t['date'].min():%d %b %Y} to {t['date'].max():%d %b %Y}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
