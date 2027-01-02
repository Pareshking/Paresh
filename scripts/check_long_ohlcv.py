#!/usr/bin/env python3
"""The last look before nse_long_ohlcv.parquet goes out (S338): exit 1 and say why when it may not replace the one on the release.

    python scripts/check_long_ohlcv.py --new data_cache/nse_ohlcv --site fresh --last last

It reads the file as it was written, not what the build held in memory, and compares it with the closes as they stand on the release at this
minute (`--site`, downloaded again after the build). It refuses on:
  one close of nse_long_close.parquet, old tickers included, that is another in the file to the last bit, or not in it, or one too many;
  columns other than the promised ones, two rows of one stock and day, or rows out of order;
  a year with an open on fewer than OPEN_SHARE of its rows, a factor or a raw close that is not above zero;
  more than MISPRINTS rows with a high under the low, or one on the last session. A few stand as the exchange printed them, named in the report;
  a file smaller than the last one by more than SLACK (`--last`: the folder of nse_long_ohlcv_report.json; absent before the first file);
  a report that is not this file's.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import src.engine.pipeline  # noqa: E402,F401  (import order: avoids a circular import)
from scripts.build_nse_long_ohlcv import sha256  # noqa: E402
from src.loaders.nse_ohlcv import COLUMNS, OHLCV_FILE, REPORT_FILE  # noqa: E402

CLOSE_FILE = "nse_long_close.parquet"
OPEN_SHARE = 0.99
MISPRINTS = 10               # none among the 4.5 million rows to 1 January 2027: many would be a fault of ours
SLACK = 0.01                 # a few tickers may leave when a rename is joined


def other_closes(bars: pd.DataFrame, closes: pd.DataFrame, repeats: dict[str, str]) -> list[str]:
    """What of the published closes is not in the bars as it stands there, name by name; `repeats`: an old ticker -> the one its rows are under."""
    days = pd.DatetimeIndex(closes.index).as_unit("ns")
    i = days.get_indexer(pd.DatetimeIndex(bars["date"]).as_unit("ns"))
    if (i < 0).any():
        return [f"{len(set(bars['date'][i < 0]))} sessions of the file are not among the published closes"]
    ticker = bars["ticker"].astype("category")
    names = list(ticker.cat.categories)
    grid = np.full((len(days), len(names)), np.nan, dtype="float32")
    grid[i, ticker.cat.codes.to_numpy()] = bars["close"].to_numpy()
    place, out, used = {n: k for k, n in enumerate(names)}, [], set()
    blank = np.full(len(days), np.nan, dtype="float32")
    for name in closes.columns:
        k = place.get(repeats.get(name, name))
        used.add(k)
        want, got = closes[name].to_numpy(dtype="float32"), blank if k is None else grid[:, k]
        bad = np.flatnonzero(~((want == got) | (np.isnan(want) & np.isnan(got))))
        if len(bad):
            out.append(f"{name}: {len(bad)} closes, the first {days[bad[0]].date()}: {got[bad[0]]} in the file, {want[bad[0]]} published")
    if extra := [n for n in names if place[n] not in used]:
        out.append(f"stocks the published closes do not have: {', '.join(extra[:5])}")
    return out


def problems(new: Path, site: Path, last: Path | None = None) -> list[str]:
    """Why the file in `new` may not go out."""
    path = new / OHLCV_FILE
    if not path.exists() or not (new / REPORT_FILE).exists():
        return [f"no {OHLCV_FILE} with its report was made"]
    if not (site / CLOSE_FILE).exists():
        return [f"{CLOSE_FILE} could not be downloaded again, so nothing was compared"]
    report = json.loads((new / REPORT_FILE).read_text(encoding="utf-8"))
    if list(pq.ParquetFile(path).schema_arrow.names) != COLUMNS:
        return [f"the columns are {pq.ParquetFile(path).schema_arrow.names}"]
    bars, closes = pd.read_parquet(path), pd.read_parquet(site / CLOSE_FILE)
    out = []
    found = other_closes(bars, closes, report["repeats"])
    if found:
        out.append(f"the closes are not the published ones in {len(found)} names: " + "; ".join(found[:5]))
    code, day = bars["ticker"].cat.codes.to_numpy(), bars["date"].to_numpy().astype("int64")
    names = list(bars["ticker"].cat.categories)
    if names != sorted(names) or not ((np.diff(code) > 0) | ((np.diff(code) == 0) & (np.diff(day) > 0))).all():
        out.append("the rows are not one a stock and day, by ticker and then by date")
    opens = bars["open"].notna().groupby(bars["date"].dt.year).mean()
    if len(short := opens[opens < OPEN_SHARE]):
        out.append(f"{len(short)} years have too few opens, the first {short.index[0]} with {short.iloc[0]:.1%} of its rows: start it with opens=yes")
    wrong = bars.loc[bars["high"] < bars["low"], ["ticker", "date"]]
    if len(wrong) > MISPRINTS or wrong["date"].eq(bars["date"].max()).any():
        out.append(f"{len(wrong)} rows have a high under the low, the newest {wrong['ticker'][wrong['date'].idxmax()]} {wrong['date'].max().date()}")
    if n := int((~(bars[["price_factor", "share_factor", "raw_close"]] > 0)).any(axis=1).sum()):
        out.append(f"{n} rows have a factor or a raw close that is not above zero")
    if (report["sha256"], report["rows"], report["last_session"]) != (sha256(path), len(bars), str(bars["date"].max().date())):
        out.append("the report is not this file's")
    before = (last / REPORT_FILE) if last is not None else None
    if before is not None and before.exists():
        o = json.loads(before.read_text(encoding="utf-8"))
        if report["last_session"] < o["last_session"] or report["sessions"] < o["sessions"]:
            out.append(f"{report['sessions']} sessions to {report['last_session']}, the last file {o['sessions']} to {o['last_session']}")
        if report["rows"] < o["rows"] * (1 - SLACK) or report["tickers"] < o["tickers"] * (1 - SLACK):
            out.append(f"{report['rows']:,} rows of {report['tickers']} stocks, the last file {o['rows']:,} of {o['tickers']}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--new", type=Path, required=True, help="the folder of the file just made and its report")
    ap.add_argument("--site", type=Path, required=True, help="the folder of nse_long_close.parquet, downloaded after the build")
    ap.add_argument("--last", type=Path, default=None, help="the folder of the last file's report, if there is one")
    args = ap.parse_args(argv)
    found = problems(args.new, args.site, args.last)
    for p in found:
        print(f"::error::{p}; not published, the file before stays")
    if not found:
        r = json.loads((args.new / REPORT_FILE).read_text(encoding="utf-8"))
        print(f"Every published close stands in the file, to the last bit: {r['rows']:,} rows, {r['tickers']:,} stocks, {r['sessions']:,} sessions "
              f"to {r['last_session']}.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
