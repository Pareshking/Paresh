#!/usr/bin/env python3
"""own_test_opens.parquet: each day's first price as a part of its close, for a reader's own test at the next day's open (S425).

    python scripts/build_own_test_opens.py --early-full nse_early_full.parquet --long DIR --bse bse_daily.parquet --out DIR [--old DIR]

Run by nse_long_prices.yml after its price files are out. `--long` is that build's folder: the closes, the rows as NSE printed them (the raw
pack, with the open since S425), the closes taken from BSE and the report with the renames. Nothing is fetched here. Why the file holds a part
and not a price: src/loaders/own_test_tables.py.

A share's day is read from the very row its close came from: NSE's own of the best series (nse_adjusted.wide), under the ticker of today, with
NSE's full file for the days Pd left out; BSE's on a day whose close is BSE's; and before 2008 the early file's. Blank, and then a test deals
at the close: a day without a trade, an open of 0 or none, an open outside the day's own low and high, and one further from the close before than
any price limit of its time let a price go (`near`): Adani Enterprises' first price on 3 June 2015 still had in it what was split off that day, five
times the close. So are the days before 2008 on which only BSE dealt in the share (5% of them): BSE's table on the release begins in 2008.

A pack written before S425 has no opens. Then nothing is written and the run says so, for every night until a build has read every session
again: Saturday's does, or one started by hand with full=yes. It stops, and the last file stays, when it would replace a published file by one
that tells less (`faults`, with --old).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.build_own_test_tables import FILL_CELLS, LONG_FROM, RAW_PACK, repeats  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_long  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402
from src.loaders import own_test_tables as ot  # noqa: E402
from src.loaders.nse_bundle import with_full_extra  # noqa: E402

LEAST = {"2008 on": .99, "before": .85}         # the part of a year's closes that must have an open; 2003 is the lowest before 2008: 86%
FEWER = .01                                     # the part of the published opens a new file may lack (a day mended since)
BEYOND = .02                                    # past the widest price limit of the time, for a tick of a low price
ROUND = 1e-6                                    # of a price, for prices that were kept in 32 bits


def part(d: pd.DataFrame) -> pd.Series:
    """The open over the close, as printed: blank without an open, and for one outside the day's own low and high."""
    o, c = d["open"].astype("float64"), d["close"].astype("float64")
    return (o / c).where((o > 0) & (c > 0) & ~(o > d["high"] * (1 + ROUND)) & ~(o < d["low"] * (1 - ROUND)))


def near(parts_: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """`parts_` without the first prices beyond the widest price limit of their time, counted from the corrected close before, however old that is."""
    widest = pd.Series(np.nan, index=close.index)
    for since, until, widths in ot.BANDS:
        widest[(close.index >= since) & (close.index < until)] = max(widths) / 100 + BEYOND
    move = (parts_ * close / close.ffill().shift(1) - 1).abs()
    return parts_.where(~move.gt(widest, axis=0))


def nse_parts(pack: pd.DataFrame, landed: dict[str, str], columns: pd.Index) -> pd.DataFrame:
    """Day by ticker of today, from NSE's rows (date, series, symbol, open, high, low, close)."""
    p = pack[pack["symbol"].isin(set(columns) | set(landed)) & pack["series"].isin(na.PRICE_SERIES)]
    p = p.assign(rank=p["series"].map(na.SERIES_RANK)).sort_values(["date", "symbol", "rank"]).drop_duplicates(["date", "symbol"])      # the row nse_adjusted.wide reads the close from
    # 0 for a close without an open, so that the joining of two tickers takes the open where it took the close
    wide = p.assign(part=part(p).fillna(0.0).where(p["close"].notna())).pivot(index="date", columns="symbol", values="part").sort_index()
    wide = npx.join_landed(wide, landed)
    return wide.where(wide > 0).reindex(columns=columns)


def bse_parts(cells: pd.DataFrame, bse: pd.DataFrame, landed: dict[str, str]) -> pd.DataFrame:
    """symbol, date, part for the days whose close came from BSE. `cells`: symbol, date, bse_code, bse_close; `bse`: date, code, open, high, low."""
    d = cells.merge(bse.rename(columns={"code": "bse_code"}).drop_duplicates(["bse_code", "date"]), on=["bse_code", "date"])
    d = d.assign(close=d["bse_close"], symbol=[npx.landed_in(landed, s) for s in d["symbol"]])
    return d.assign(part=part(d))[["symbol", "date", "part"]].dropna()


def parts(close: pd.DataFrame, early: pd.DataFrame, pack: pd.DataFrame, cells: pd.DataFrame, bse: pd.DataFrame | None, landed: dict[str, str]) -> pd.DataFrame:
    """The whole table. `close`: the long file's closes; `early`: company, date, open, high, low, close, adj_close of the years before 2010."""
    late = nse_parts(pack, landed, close.columns).reindex(close.index)
    if bse is not None and len(cells):
        b = bse_parts(cells, bse, landed)
        r, c = late.index.get_indexer(b["date"]), late.columns.get_indexer(b["symbol"])
        x, k = late.to_numpy(copy=True), (r >= 0) & (c >= 0)
        r, c, v = r[k], c[k], b["part"].to_numpy()[k]
        free = np.isnan(x[r, c])
        x[r[free], c[free]] = v[free]
        late = pd.DataFrame(x, index=late.index, columns=late.columns)
    late = near(late, close)
    held = set(late.columns[late.notna().any()])
    again = repeats(close, held)                            # a company kept under its old ticker as well
    late = late.assign(**{old: late[new] for old, new in again.items()})
    old = early.assign(part=part(early), symbol=early["company"].astype(str)).drop_duplicates(["symbol", "date"]).pivot(index="date", columns="symbol", values=["part", "adj_close"])
    before = near(old["part"], old["adj_close"])
    before = before.where((before.index.to_numpy() < np.datetime64(LONG_FROM))[:, None] | ~before.columns.isin(held))
    return before.combine_first(late).dropna(how="all").dropna(how="all", axis=1).sort_index(axis=1)


def coverage(part_of: pd.DataFrame, close: pd.DataFrame, early: pd.DataFrame) -> pd.Series:
    """Of each year's closes, the part with an open."""
    x = part_of.reindex(index=close.index, columns=close.columns)
    a = (x.notna() & close.notna()).sum(axis=1).groupby(close.index.year).sum() / close.notna().sum(axis=1).groupby(close.index.year).sum()
    e = early[early["date"] < LONG_FROM]
    r, c = part_of.index.get_indexer(e["date"]), part_of.columns.get_indexer(e["company"].astype(str))
    b = pd.Series((r >= 0) & (c >= 0) & ~np.isnan(part_of.to_numpy()[r, c]), index=e.index).groupby(e["date"].dt.year).mean()
    return pd.concat([b, a])


def faults(new: Path, last: pd.Timestamp, by_year: pd.Series, old: Path | None = None) -> list[str]:
    """Why `new` may not go out: `last` is the closes' last day, `old` the published file."""
    short = by_year[by_year < [LEAST["2008 on" if y >= LONG_FROM.year else "before"] for y in by_year.index]]
    out = [f"{100 * short.min():.1f}% of the closes of {short.idxmin()} have an open ({len(short)} years are short)"] if len(short) else []
    a = told(new)
    if a["last"] < last:
        out.append(f"it ends on {a['last']:%d %b %Y}, the closes on {last:%d %b %Y}")
    if old is not None and old.exists():
        b = told(old)
        if a["last"] < b["last"] or a["days"] < b["days"]:
            out.append(f"{a['days']:,} days to {a['last']:%d %b %Y}, the published file has {b['days']:,} to {b['last']:%d %b %Y}")
        if a["opens"] < b["opens"] * (1 - FEWER):
            out.append(f"{a['opens']:,} opens, the published file has {b['opens']:,}")
    return out


def told(path: Path) -> dict:
    """Its days, its last one and how many opens it holds, from its own footer: no column of prices is read."""
    with pq.ParquetFile(path) as f:
        days = pd.DatetimeIndex(f.read(columns=[], use_pandas_metadata=True).to_pandas().index)
        groups = [f.metadata.row_group(k) for k in range(f.metadata.num_row_groups)]
        opens = sum(g.num_rows - c.statistics.null_count for g in groups for c in map(g.column, range(g.num_columns)) if c.physical_type == "FLOAT")
    return {"days": len(days), "last": days[-1], "opens": opens}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--early-full", required=True)
    ap.add_argument("--long", required=True, type=Path)
    ap.add_argument("--bse")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--old", type=Path)
    a = ap.parse_args()
    out = a.out / ot.OPENS_FILE
    out.unlink(missing_ok=True)
    close = pd.read_parquet(a.long / nse_long.CLOSE_FILE)
    close.index = pd.DatetimeIndex(close.index).as_unit("ns")
    names = set(pq.read_schema(a.long / RAW_PACK).names)
    pack = pd.read_parquet(a.long / RAW_PACK, columns=[c for c in ("date", "mkt", "series", "symbol", "open", "high", "low", "close", "volume") if c in names])
    pack["date"] = pd.DatetimeIndex(pack["date"]).as_unit("ns")
    have = (pd.to_numeric(pack["open"]) if "open" in pack else pack["close"] * 0).gt(0).groupby(pack["date"]).any().reindex(close.index, fill_value=False)    # the closes' days: NSE's file of a holiday repeats the day before
    if have.mean() < LEAST["2008 on"]:
        print(f"::warning::{int((~have).sum()):,} of {len(have):,} days have no opening prices in the raw pack: {ot.OPENS_FILE} is not written. "
              "A build that reads every session again fills them (Saturday's, or full=yes).")
        return 0
    pack = with_full_extra(pack)[0]
    landed = json.loads((a.long / nse_long.REPORT_FILE).read_text(encoding="utf-8"))["renames_landed"]
    early = pd.read_parquet(a.early_full, columns=["company", "date", "open", "high", "low", "close", "adj_close"])
    early["date"] = pd.DatetimeIndex(early["date"]).as_unit("ns")
    cells, bse = pd.read_csv(a.long / FILL_CELLS, parse_dates=["date"]), None
    if a.bse and len(cells):
        bse = pd.read_parquet(a.bse, columns=["date", "code", "open", "high", "low"], filters=[("code", "in", sorted({int(c) for c in cells["bse_code"]}))])
        bse["date"] = pd.DatetimeIndex(bse["date"]).as_unit("ns")
    table = parts(close, early, pack, cells, bse, landed)
    by_year = coverage(table, close, early)
    print("opens, % of the closes: " + ", ".join(f"{y} {100 * v:.1f}" for y, v in by_year.items()))
    a.out.mkdir(parents=True, exist_ok=True)
    ot.write_opens(out, table)
    print(f"{out}: {table.shape[1]:,} shares, {len(table):,} days to {table.index[-1]:%d %b %Y}, {int(table.notna().to_numpy().sum()):,} opens, {out.stat().st_size / 1e6:.1f} MB")
    if wrong := faults(out, close.index[-1], by_year, a.old / ot.OPENS_FILE if a.old else None):
        out.unlink()
        raise SystemExit("Not written: " + "; ".join(wrong))
    return 0


if __name__ == "__main__":
    sys.exit(main())
