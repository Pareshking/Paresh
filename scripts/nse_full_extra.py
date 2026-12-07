#!/usr/bin/env python3
"""The stock-days NSE's full bhavcopy lists as traded that Pd left out, as data/nse_prices/full_extra.parquet (S276).

    python scripts/nse_full_extra.py --pack nse_raw_pack.parquet --cache full_zips      # every session in the pack
    python scripts/nse_full_extra.py --pack nse_raw_pack.parquet --dates 2025-03-28     # one day again

Pd<ddmmyy>.csv, the price file in NSE's daily bundle, is not the whole day: Pd280325.csv left out ATGL, BHEL, IRCTC,
NHPC and UNIONBANK, which traded that day. NSE's full CM bhavcopy (cm<DD><MON><YYYY>bhav.csv.zip to 5 Jul 2024,
UDiFF from 8 Jul 2024) lists every security that traded. For each session of the raw pack (the long file's rows,
read from R2's nse/prices_daily) this reads the full file and keeps the rows of a stock that traded and that Pd has
no row for in any equity series (nse_bundle.missing_from_pd); Pd's own closes are never replaced.

The long file (scripts/build_nse_long_prices.py) and the two-year closes (scripts/sync_nse_prices.py) read the
result through nse_bundle.with_full_extra. The nightly collector adds the rows to each new day itself
(scripts/nse_collect.py), so this is run for history, and for a day the collector could not read the full file
for (its log names it). Days already in the file are kept unless read again here.
"""
from __future__ import annotations

import argparse
import sys
import time
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.loaders import nse_bundle as nb  # noqa: E402


def cached_body(cache: Path | None, day: date) -> bytes | None:
    """The day's CSV from `cache`/<YYYY-MM-DD>.zip, or None when it is not there or unreadable."""
    if cache is None or not (cache / f"{day.isoformat()}.zip").exists():
        return None
    try:
        with zipfile.ZipFile(cache / f"{day.isoformat()}.zip") as zf:
            names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
            return zf.read(names[0]) if names else None
    except zipfile.BadZipFile:
        return None


def extras_for(pack: pd.DataFrame, days: list[date], read, log=print) -> tuple[pd.DataFrame, list[date]]:
    """(rows Pd left out on `days`, days whose full file could not be read). `read(day)` gives the CSV or None."""
    found, unread = [], []
    by_day = {d.date(): g for d, g in pack.groupby(pd.to_datetime(pack["date"]))}
    for day in days:
        try:
            body = read(day)
            full = nb.parse_full_bhavcopy(body, day) if body is not None else None
        except nb.NSEBlocked as exc:
            log(f"NSE refused at {day} ({exc}); stopping, the rest stays for the next run")
            unread.extend(d for d in days if d >= day)
            break
        except Exception as exc:  # noqa: BLE001  one bad file never stops the run
            log(f"{day}: {type(exc).__name__}: {exc}"[:200])
            full = None
        if full is None or full.empty:
            unread.append(day)
            continue
        add = nb.missing_from_pd(by_day.get(day, pack.iloc[0:0]), full)
        if len(add):
            found.append(add)
    rows = pd.concat(found, ignore_index=True) if found else pd.DataFrame(columns=nb.PRICE_COLUMNS)
    return rows, sorted(set(unread))


def merged(old: pd.DataFrame, new: pd.DataFrame, read_days: set[date]) -> pd.DataFrame:
    """The file's rows for days not read this run, plus this run's rows; sorted by date and symbol."""
    keep = old[~pd.to_datetime(old["date"]).dt.date.isin(read_days)] if len(old) else old
    parts = [f for f in (keep, new) if len(f)]
    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=nb.PRICE_COLUMNS)
    out["date"] = pd.to_datetime(out["date"])
    return out.sort_values(["date", "symbol", "series"]).reset_index(drop=True)[nb.PRICE_COLUMNS]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", type=Path, required=True, help="nse_raw_pack.parquet (release data-latest)")
    ap.add_argument("--cache", type=Path, default=None,
                    help="directory of full-bhavcopy zips named <YYYY-MM-DD>.zip; a day missing there is fetched "
                         "from NSE and saved to it")
    ap.add_argument("--since", type=date.fromisoformat, default=date(2008, 1, 1))
    ap.add_argument("--until", type=date.fromisoformat, default=date.today())
    ap.add_argument("--dates", default="", help="YYYY-MM-DD days to read again, space- or comma-separated")
    ap.add_argument("--offline", action="store_true", help="read the cache only; never ask NSE")
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--out", type=Path, default=nb.FULL_EXTRA)
    args = ap.parse_args(argv)

    pack = pd.read_parquet(args.pack, columns=["date", "mkt", "series", "symbol"])
    pack["date"] = pd.to_datetime(pack["date"])
    sessions = sorted(pack["date"].dt.date.unique())
    wanted = [date.fromisoformat(x) for x in args.dates.replace(",", " ").split()]
    days = wanted or [d for d in sessions if args.since <= d <= args.until]
    session = requests.Session()
    if args.cache is not None:
        args.cache.mkdir(parents=True, exist_ok=True)

    def read(day: date) -> bytes | None:
        body = cached_body(args.cache, day)
        if body is not None or args.offline:
            return body
        time.sleep(args.delay)
        raw = nb.fetch_full_bhavcopy(day, session=session)
        if raw is not None and args.cache is not None:
            import io
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(f"{day.isoformat()}.csv", raw)
            (args.cache / f"{day.isoformat()}.zip").write_bytes(buf.getvalue())
        return raw

    rows, unread = extras_for(pack, days, read)
    old = nb.read_full_extra(args.out)
    out = merged(old, rows, set(days) - set(unread))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(args.out, index=False, compression="zstd")
    print(f"NSE_FULL_EXTRA read {len(days) - len(unread)} of {len(days)} sessions: {len(rows):,} rows Pd left out "
          f"({rows['date'].nunique() if len(rows) else 0} sessions, {rows['symbol'].nunique() if len(rows) else 0} "
          f"symbols); file now {len(out):,} rows")
    if unread:
        print(f"  full file not read for {len(unread)}: " + ", ".join(map(str, unread[:20])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
