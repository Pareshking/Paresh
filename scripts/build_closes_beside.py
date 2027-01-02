#!/usr/bin/env python3
"""The last closes of the shares NSE's long file here leaves out, and the highest close ever of every ranked share (S389, rows 15 and 16; S368).

    python scripts/build_closes_beside.py --pack data_cache/nse_long/nse_raw_pack.parquet --long data_cache/nse_long/nse_long_close.parquet [--bse bse/bse_daily.parquet]

In the job "NSE long price file", from the raw rows and the tables that build has just read; nothing is downloaded but the closes before 2010 (7 MB, once a
week). data/closes_beside.csv every night; data/highest_close.json when the one held is WEEK days old or was counted with other corrections (S426). What the two hold and who reads them:
src/loaders/closes_beside.py. No price of the site is touched, nor data/nse_all_time_highs.csv, which the pages fall back to without the weekly file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine import early_history as eh  # noqa: E402
from src.engine import highest_close as hc  # noqa: E402
from src.loaders import closes_beside as cb  # noqa: E402
from src.loaders.nse_adjusted import PRICE_SERIES  # noqa: E402

DAYS, WEEK = 8, 6
NSE = ROOT / "data" / "reference" / "nse" / "equity_l.csv"
MISSED = ROOT / "nse_index_rebuild" / "live_price_corrections.csv"
OTHER_HIGHS = ROOT / "data" / "nse_all_time_highs.csv"
# The highs this count does not reach, counted once to 31 December 2026 (S368): how and from what, in the docs/archive file named in S368's row of TODO.
KNOWN = ROOT / "nse_index_rebuild" / "highs_to_2026.csv"
CORRECTED = (ROOT / "data" / "nse_prices" / "notes.json", ROOT / "data" / "reference" / "known_demergers.csv", MISSED, KNOWN)      # a change in one of these is counted the same night
# NSE's own closes of November 1994 to July 1997 (nse_early_raw.parquet on the release, read once on 31 December 2026 for 256 shares) are higher than any since.
BEFORE = ("NOCIL",)
LEAST = {"lately": 800, "highest": 1_100}       # fewer shares than this is a fault in what was read, not news


def read_pack(path: Path, since=None) -> pd.DataFrame:
    """NSE's rows of ordinary shares: date, symbol, close; a share in two series on one day by the first of PRICE_SERIES."""
    when = [("date", ">=", pd.Timestamp(since))] if since is not None else None
    d = pd.read_parquet(path, columns=["date", "mkt", "series", "symbol", "close"], filters=when)
    d = d[d["mkt"].isin(("N", "G")) & d["series"].isin(PRICE_SERIES)]         # "G": shares under watch or in a call auction, whose closes the long file has too
    d["date"], d["at"] = pd.to_datetime(d["date"]), d["series"].map({s: i for i, s in enumerate(PRICE_SERIES)})
    return d.sort_values("at", kind="stable").drop_duplicates(["date", "symbol"])[["date", "symbol", "close"]]


def listed() -> pd.DataFrame:
    e = pd.read_csv(NSE, keep_default_na=False)
    e.columns = [c.strip() for c in e.columns]
    e = e.set_index(e["SYMBOL"].str.strip())
    return pd.DataFrame({"first": pd.to_datetime(e["DATE OF LISTING"], format="mixed", dayfirst=True), "isin": e["ISIN NUMBER"].str.strip()})


def lately(rows: pd.DataFrame, long: pd.DataFrame, codes: pd.Index) -> pd.DataFrame:
    """The last DAYS sessions' closes of the listed shares without a close in the long file on its last day; a share that did not trade then has a blank."""
    day = long.index[-1]
    days = long.index[-DAYS:]
    outside = codes.difference(long.columns[long.loc[day].notna()])
    return rows[rows["date"].isin(days) & rows["symbol"].isin(outside)].pivot(index="symbol", columns="date", values="close").reindex(columns=days).sort_index()


def first_on_bse(path: Path | None, isin: pd.Series) -> pd.Series:
    """The first day BSE's table (2008 on) has each share, found by today's ISIN; empty without the table."""
    if path is None or not path.exists():
        print("::warning::no BSE table: shares listed on NSE since 2008 are not known to be whole")
        return pd.Series(pd.Timestamp("2008-01-01"), index=isin.index)
    b = pd.read_parquet(path, columns=["date", "code", "isin"])
    code = b.dropna(subset=["isin"]).drop_duplicates("isin", keep="last").set_index("isin")["code"]
    return isin.map(code).map(pd.to_datetime(b.groupby("code")["date"].min()))


def highest(pack: Path, long: pd.DataFrame, bse: Path | None, early: pd.DataFrame) -> pd.DataFrame:
    from src.loaders.nse_identity import auto_renames
    close, apart = eh.join_close(early.astype("float64"), long.astype("float64"))
    for s in apart:                 # no session in both files to scale by: the long file alone
        close[s] = long[s].reindex(close.index)
    rows = read_pack(pack)
    new = {old: v["new_symbol"] for old, v in auto_renames(set(rows["symbol"].unique())).items()}
    rows = rows[rows["symbol"].isin({*long.columns, *new})]
    rows["symbol"] = rows["symbol"].map({s: new.get(s, s) for s in rows["symbol"].unique()})
    printed = rows.drop_duplicates(["date", "symbol"]).pivot(index="date", columns="symbol", values="close").astype("float64")
    e = listed()
    highs = pd.to_numeric(pd.read_csv(OTHER_HIGHS).set_index("Symbol")["ATH"], errors="coerce")
    found = hc.counted(close, printed, pd.read_csv(MISSED, parse_dates=["ex_date"]), e["first"][e.index.isin(long.columns)], first_on_bse(bse, e["isin"]), highs, BEFORE)
    known = pd.read_csv(KNOWN, index_col="symbol", parse_dates=["day", "since", "to"])
    return hc.with_known(found, known, close)


def corrections() -> str:
    """A short name for the corrections in force: a high counted before one of them is not last week's news but a wrong figure."""
    return hashlib.sha256(b"".join(f.read_bytes() for f in CORRECTED)).hexdigest()[:12]


def write_highest(table: pd.DataFrame, to: pd.Timestamp, path: Path, by: str = "") -> None:
    day = lambda d: f"{d:%Y-%m-%d}"     # noqa: E731
    lines = ",\n".join(f"{json.dumps(s)}:{json.dumps([r.high, day(r.day), day(r.since), int(r.whole), int(r.sure), r.last, *([day(r.to)] if pd.notna(getattr(r, "to", None)) else [])], separators=(',', ':'))}" for s, r in zip(table.index, table.itertuples()))
    path.write_text(f'{{"to":"{day(to)}","by":"{by}",\n"shares":{{\n{lines}\n}}}}\n', encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", type=Path, required=True)
    ap.add_argument("--long", type=Path, required=True)
    ap.add_argument("--bse", type=Path)
    ap.add_argument("--early", type=Path, help="nse_early_close.parquet (default: the app's loader, R2 then the release)")
    ap.add_argument("--out", type=Path, default=ROOT / "data")
    a = ap.parse_args(argv)
    t, long = time.monotonic(), pd.read_parquet(a.long)
    long.index, bad = pd.DatetimeIndex(long.index), 0
    to = long.index[-1]
    table = lately(read_pack(a.pack, long.index[-DAYS]), long, listed().index)
    if len(table) < LEAST["lately"] or table[to].notna().sum() < .9 * LEAST["lately"]:
        print(f"::error::only {len(table)} shares outside the long file have a close; the file of yesterday stays")
        bad = 1
    else:
        table.columns = [f"{d:%Y-%m-%d}" for d in table.columns]
        table.to_csv(a.out / cb.LATELY.name, lineterminator="\n", float_format="%.10g")
        print(f"closes of {len(table)} shares, {table.columns[0]} to {table.columns[-1]}")
    try:
        last = json.loads((a.out / cb.HIGHEST.name).read_text(encoding="utf-8"))
        held = pd.Timestamp(last["to"]) if last.get("by") == corrections() else None
    except (OSError, ValueError, KeyError):
        held = None
    if held is None or (to - held).days >= WEEK:
        if a.early:
            early = pd.read_parquet(a.early)
        else:
            from src.loaders import nse_early
            early = nse_early.close()
        if early is None:
            print("::error::the closes before 2010 could not be read; the highest closes of last week stay")
            return 1
        early.index = pd.DatetimeIndex(early.index)
        found = highest(a.pack, long, a.bse, early)
        if len(found) < LEAST["highest"]:
            print(f"::error::only {len(found)} shares have a highest close; the file of last week stays")
            return 1
        write_highest(found, to, a.out / cb.HIGHEST.name, corrections())
        print(f"highest close of {len(found)} shares to {to:%Y-%m-%d}: {int((found.whole & found.sure).sum())} certain, {int((~found.whole).sum())} begin later than the share, "
              f"{int((found.whole & ~found.sure).sum())} in doubt; {time.monotonic() - t:.0f} s")
    return bad


if __name__ == "__main__":
    raise SystemExit(main())
