#!/usr/bin/env python3
"""own_test_tables.parquet: which shares stood at a price limit, the prices as printed, and all of a day's trading (S388).

    python scripts/build_own_test_tables.py --early-close nse_early_close.parquet --early-full nse_early_full.parquet --early-raw nse_early_raw.parquet \\
        --long DIR --bse bse_daily.parquet --out DIR [--old DIR] [--site nse_long_close.parquet]

(or nse_before_2010_close and _full: those of the one price file, when the site reads that one; src/loaders/price_history.py)

Run by nse_long_prices.yml after its two price files are out, and by own_test_tables.yml alone. `--long` is that build's folder: the closes, the rows as NSE printed them (the raw
pack), the closes taken from BSE and the report with the renames. The three of the years before 2008 are the release's, which no night changes;
nothing is fetched here. What each table is and how a lock is read: src/loaders/own_test_tables.py.

The closes are the two files joined as the Backtest joins them (early_history.join_close), so a lock is read on the very prices a test trades on.
Before 2008 the bars are the early file's, after it NSE's own (BSE's on a day taken from BSE); a company that ended before 2010 keeps the early
file's to its end.

It stops, and the last file stays, when the early closes and the early bars are of two makings (`other_making`) or when it would replace a
published file by one that tells less (`faults`, with --old). Made alone it also stops when the closes it was made from are not the ones the
site reads (`other_closes`, with --site).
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
from src.engine import early_history as eh  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_long, nse_value  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402
from src.loaders import own_test_tables as ot  # noqa: E402

LONG_FROM = pd.Timestamp("2008-01-01")
RAW_PACK, FILL_CELLS = "nse_raw_pack.parquet", "bse_fill_cells.csv"      # as scripts/build_nse_long_prices.py writes them
TURNS = 50                      # days on which the closes may move otherwise than the early file's own; 0 when both are of one making, 8,397 when not
FEWER = .01                     # the part of the published locks a new file may lack (a price mended since)


def other_making(close: pd.DataFrame, early: pd.DataFrame) -> int:
    """On how many days before 2008 the closes moved otherwise than the early file's: a share's prices then come from two lines, and a lock would be
    read off the wrong one (July to December 2001, when most shares had two: S342)."""
    old = early[early["date"] < LONG_FROM].pivot(index="date", columns="company", values="adj_close")
    old.columns = old.columns.astype(str)
    both = [c for c in close.columns if c in old.columns]
    old = old.reindex(index=close.index[close.index < LONG_FROM])[both].to_numpy("float64")
    r = np.log(close.loc[close.index < LONG_FROM, both].to_numpy("float64") / old)
    return sum(int((np.abs(np.diff(x[np.isfinite(x)])) > ot.STEP).sum()) for x in r.T)


def other_closes(close: pd.DataFrame, site: pd.DataFrame) -> int:
    """How many closes of the file the site reads are another in this build, or not there; days and shares it has beside them are no fault."""
    a, b = site.to_numpy("float64"), close.reindex(index=pd.DatetimeIndex(site.index).as_unit("ns"), columns=site.columns).to_numpy("float64")
    return int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())


def faults(new: ot.Tables, last: pd.Timestamp, old: ot.Tables | None = None) -> list[str]:
    """Why `new` may not go out: `last` is the closes' last day, `old` the published file."""
    out = [] if new.through >= last else [f"it ends on {new.through:%d %b %Y}, the closes on {last:%d %b %Y}"]
    if old is not None:
        a, b = (int((t.of("lock")["date"] <= old.through).sum()) for t in (new, old))
        if a < b * (1 - FEWER):
            out.append(f"{a:,} days at a limit to {old.through:%d %b %Y}, the published file has {b:,}")
        if new.through < old.through:
            out.append(f"it ends on {new.through:%d %b %Y}, the published file on {old.through:%d %b %Y}")
    return out


def repeats(close: pd.DataFrame, held: set[str]) -> dict[str, str]:
    """A column of the closes with no bars of its own -> the one it repeats (a company kept under its old ticker as well)."""
    late = close.loc[close.index >= eh.JOIN]

    def key(c):
        return pd.util.hash_array(late[c].to_numpy("float64")).tobytes()

    by, blank = {}, late.isna().all()
    for c in close.columns:
        if c in held and not blank[c]:
            by.setdefault(key(c), c)
    out = {}
    for c in close.columns[~blank].difference(list(held)):
        to = by.get(key(c))
        if to is not None:
            out[c] = to
    return out


def nse_bars(pack: pd.DataFrame, landed: dict[str, str], columns: pd.Index) -> pd.DataFrame:
    """symbol, date, high, low, raw_close from NSE's own rows (date, series, symbol, close, high, low ...), under the tickers the long file carries:
    the same row a day (nse_adjusted.wide) and the same renames (`landed`, from its report) as the closes were built with."""
    wide = na.wide(pack[pack["symbol"].isin(set(columns) | set(landed))])
    f = {name: npx.join_landed(wide[name], landed).stack() for name in ("high", "low", "close")}
    d = pd.DataFrame(f).rename(columns={"close": "raw_close"}).rename_axis(["date", "symbol"]).reset_index()
    return d[d["symbol"].isin(set(columns))]


def bse_bars(cells: pd.DataFrame, bse: pd.DataFrame, landed: dict[str, str]) -> pd.DataFrame:
    """The same for the days whose close came from BSE. `cells`: symbol, date, bse_code, bse_close; `bse`: date, code, high, low."""
    d = cells.merge(bse.rename(columns={"code": "bse_code"}).drop_duplicates(["bse_code", "date"]), on=["bse_code", "date"])
    return d.assign(symbol=[npx.landed_in(landed, s) if s in landed else s for s in d["symbol"]], raw_close=d["bse_close"])[["symbol", "date", "high", "low", "raw_close"]]


def bars(close: pd.DataFrame, early: pd.DataFrame, late: pd.DataFrame) -> pd.DataFrame:
    """symbol, date, high, low, raw_close as printed, and close on the basis of `close`; only days with a high and a low. `late`: the same from 2008 on."""
    old = early.rename(columns={"close": "raw_close"})
    old["symbol"] = old["company"].astype(str)
    old = old[(old["date"] < LONG_FROM) | ~old["symbol"].isin(set(late["symbol"]))]
    d = pd.concat([old[["symbol", "date", "high", "low", "raw_close"]], late], ignore_index=True)
    d = d[(d["high"] > 0) & (d["low"] > 0) & (d["raw_close"] > 0)]
    again = repeats(close, set(late["symbol"]))
    d = pd.concat([d, *(d[d["symbol"] == new].assign(symbol=old) for old, new in again.items())], ignore_index=True).drop_duplicates(["symbol", "date"])
    r, c = close.index.get_indexer(d["date"]), close.columns.get_indexer(d["symbol"])
    d = d[(r >= 0) & (c >= 0)]
    r, c = r[(r >= 0) & (c >= 0)], c[(r >= 0) & (c >= 0)]
    d["close"] = close.to_numpy("float64")[r, c]
    d = d[d["close"] > 0]
    factor = d["close"] / d["raw_close"]
    return d.assign(high=d["high"] * factor, low=d["low"] * factor)


def turnover(pack: pd.DataFrame, early: pd.DataFrame) -> pd.DataFrame:
    """Rs crore of every share dealt on NSE, a day; the mirror's scaled days (nse_value) put right. `early`: value a day before."""
    ratio = (pack["value"] / (pack["close"] * pack["volume"])).replace([np.inf, -np.inf], np.nan)
    scaled = nse_value.is_scaled(ratio.groupby(pack["date"]).median())
    total = pack.groupby("date")["value"].sum()
    late = total.where(~scaled, total / nse_value.MIRROR_SCALE) / CRORE
    old = early.groupby("date")["value"].sum() / CRORE
    t = pd.concat([old[old.index < late.index.min()], late])
    return pd.DataFrame({"symbol": ot.ALL, "date": t.index, "value": t.to_numpy()})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--early-close", required=True)
    ap.add_argument("--early-full", required=True)
    ap.add_argument("--early-raw")
    ap.add_argument("--long", required=True, type=Path)
    ap.add_argument("--bse")
    ap.add_argument("--out", required=True)
    ap.add_argument("--old")
    ap.add_argument("--site")
    a = ap.parse_args()
    before, late = pd.read_parquet(a.early_close), pd.read_parquet(a.long / nse_long.CLOSE_FILE)
    for frame in (before, late):
        frame.index = pd.DatetimeIndex(frame.index).as_unit("ns")
    if a.site and (n := other_closes(late, pd.read_parquet(a.site))):
        raise SystemExit(f"{n:,} closes of the published file are others in this build. Nothing written: the table belongs to the closes the site reads.")
    close = eh.join_close(before, late)[0]
    landed = json.loads((a.long / nse_long.REPORT_FILE).read_text(encoding="utf-8"))["renames_landed"]
    early = pd.read_parquet(a.early_full, columns=["company", "date", "high", "low", "close", "value", "adj_close"])
    early["date"] = pd.DatetimeIndex(early["date"]).as_unit("ns")
    if (turns := other_making(close, early)) > TURNS:
        raise SystemExit(f"The closes and the early file are of two makings: {turns:,} days before 2008 moved otherwise. Nothing written.")
    early = early.drop(columns="adj_close")
    pack = pd.read_parquet(a.long / RAW_PACK)
    pack["date"] = pd.DatetimeIndex(pack["date"]).as_unit("ns")
    days = nse_bars(pack, landed, late.columns)
    cells = pd.read_csv(a.long / FILL_CELLS, parse_dates=["date"])
    if a.bse and len(cells):
        bse = pd.read_parquet(a.bse, columns=["date", "code", "high", "low"], filters=[("code", "in", sorted({int(c) for c in cells["bse_code"]}))])
        bse["date"] = pd.DatetimeIndex(bse["date"]).as_unit("ns")
        days = pd.concat([days, bse_bars(cells, bse, landed)], ignore_index=True)
    d = bars(close, early, days)
    held = close.notna().to_numpy().sum()
    print(f"{len(d):,} bars of {d['symbol'].nunique():,} shares: {100 * len(d) / held:.1f}% of the {held:,} closes")
    lock = ot.locks(d)
    y = lock["date"].dt.year
    print(pd.DataFrame({n: (lock["value"].isin(v)).groupby(y).sum() for n, v in (("low", (-1, -2)), ("low all day", (-2,)), ("high", (1, 2)), ("high all day", (2,)))}).T.to_string())
    full = pd.read_parquet(a.early_raw, columns=["date", "value", "series"]) if a.early_raw else early
    full["date"] = pd.DatetimeIndex(full["date"]).as_unit("ns")
    if "series" in full:
        full = full[full["series"].isin(na.PRICE_SERIES) | (full["series"] == "AE")]
    price = d.pivot(index="date", columns="symbol", values="raw_close")
    prices = ot.stretches(price, close.reindex(index=price.index))
    trade = turnover(pack[pack["series"].isin(na.PRICE_SERIES)], full)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    out = Path(a.out) / ot.FILE
    out.unlink(missing_ok=True)
    n = ot.write(out, d["date"].max(), lock=lock, price=prices, turnover=trade)
    print(f"{out}: {n:,} rows, {out.stat().st_size / 1e6:.2f} MB; locks {len(lock):,}, prices {len(prices):,}, days of trading {len(trade):,}, through {d['date'].max():%d %b %Y}")
    held = Path(a.old or ".") / ot.FILE
    wrong = faults(ot.Tables.read(out), close.index[-1], ot.Tables.read(held) if a.old and held.exists() else None)
    if wrong:
        out.unlink()
        raise SystemExit("Not written: " + "; ".join(wrong))
    return 0


if __name__ == "__main__":
    sys.exit(main())
