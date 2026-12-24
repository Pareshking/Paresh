#!/usr/bin/env python3
"""Refuse to publish a long NSE price file that is smaller than the one it replaces.

    python scripts/check_long_publish.py --new data_cache/nse_long --old published/

Owner, 2026-10-07: the data built over weeks must not be lost to a bad run.
`nse_long_prices.yml` uploads with --clobber, so a build that read fewer
sessions (an R2 read failing, a dispatch with a later `since`) would replace
the full file. Run before the upload; exit 1 refuses it.

All four files the publish replaces must be in --old (the close and value
files, the raw and actions packs), unless --first-build says there is nothing
published yet. The workflow fills --old with `gh release download ... || echo`,
so a failed download used to leave --old without the file, and the check on it
passed; the value file and the actions pack were not downloaded at all
(S264 C10-043; owner, 4 Dec 2026: the size step downloads them too).

Checks, new against old:
  the close file starts on the same first session or earlier, and ends no earlier;
  it holds at least as many sessions, and symbols to within SYMBOL_SLACK;
  the raw pack holds at least as many rows and sessions;
  the value file holds as many sessions and symbols, the actions pack as many rows.

With --require-bse (the nightly build, S310 F22), the build's report must also say it read BSE's
table: the gaps NSE's files leave are filled from it (src/loaders/bse_fill.py), and a failed
download left them empty in a file of the same shape, which the nightly, running no audit,
published. The night keeps the published file instead.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

CLOSE, PACK = "nse_long_close.parquet", "nse_raw_pack.parquet"
VALUE, ACTIONS = "nse_long_value.parquet", "nse_actions_pack.parquet"
REQUIRED_OLD = (CLOSE, PACK, VALUE, ACTIONS)
SYMBOL_SLACK = 0.01          # a few symbols may leave when a rename is joined
REPORT = "nse_long_report.json"
BSE_READ = "BSE table read"  # bse_fill.summary's status when the build read BSE's table


def bse_problem(new: Path) -> str | None:
    """Why the build in `new` did not fill NSE's gaps from BSE's table, or None when it did."""
    try:
        status = (json.loads((new / REPORT).read_text(encoding="utf-8")).get("bse_fill") or {}).get("status")
    except (OSError, ValueError, AttributeError) as exc:
        return (f"the build report {new / REPORT} could not be read ({type(exc).__name__}), so whether BSE's "
                "table filled NSE's gaps is unknown")
    if status != BSE_READ:
        return (f"the build did not read BSE's table (report: {status!r}): the NSE-only gaps it fills would be "
                "empty, so yesterday's long file stays live")
    return None


def close_shape(path: Path) -> dict:
    c = pd.read_parquet(path)
    return {"first": c.index.min(), "last": c.index.max(), "sessions": len(c), "symbols": c.shape[1]}


def pack_shape(path: Path) -> dict:
    rows = pq.ParquetFile(path).metadata.num_rows
    dates = pd.read_parquet(path, columns=["date"])["date"]
    return {"rows": rows, "sessions": int(pd.to_datetime(dates).nunique())}


def problems(new: Path, old: Path, first_build: bool = False, require_bse: bool = False) -> list[str]:
    out = []
    if require_bse and (why := bse_problem(new)):
        out.append(why)
    if not first_build:
        for name in REQUIRED_OLD:
            if not (old / name).exists():
                out.append(f"{name} is not in {old}, so nothing was compared; a failed download is not "
                           "a first build (--first-build says there is nothing published)")
    if (old / CLOSE).exists():
        n, o = close_shape(new / CLOSE), close_shape(old / CLOSE)
        if n["first"] > o["first"]:
            out.append(f"close file starts {n['first'].date()}, the published one {o['first'].date()}")
        if n["last"] < o["last"]:
            out.append(f"close file ends {n['last'].date()}, the published one {o['last'].date()}")
        if n["sessions"] < o["sessions"]:
            out.append(f"close file has {n['sessions']} sessions, the published one {o['sessions']}")
        if n["symbols"] < o["symbols"] * (1 - SYMBOL_SLACK):
            out.append(f"close file has {n['symbols']} symbols, the published one {o['symbols']}")
    if (old / PACK).exists():
        n, o = pack_shape(new / PACK), pack_shape(old / PACK)
        if n["rows"] < o["rows"] or n["sessions"] < o["sessions"]:
            out.append(f"raw pack has {n['rows']:,} rows / {n['sessions']} sessions, "
                       f"the published one {o['rows']:,} / {o['sessions']}")
    # Uploaded with the close file and replaced with it, so held to the same rule.
    if (old / VALUE).exists():
        if not (new / VALUE).exists():
            out.append(f"no {VALUE} was built, and one is published")
        else:
            n, o = close_shape(new / VALUE), close_shape(old / VALUE)
            if n["sessions"] < o["sessions"] or n["symbols"] < o["symbols"] * (1 - SYMBOL_SLACK):
                out.append(f"value file has {n['sessions']} sessions / {n['symbols']} symbols, "
                           f"the published one {o['sessions']} / {o['symbols']}")
    if (old / ACTIONS).exists():
        if not (new / ACTIONS).exists():
            out.append(f"no {ACTIONS} was built, and one is published")
        else:
            n_rows, o_rows = (pq.ParquetFile(p).metadata.num_rows for p in (new / ACTIONS, old / ACTIONS))
            if n_rows < o_rows:
                out.append(f"actions pack has {n_rows:,} rows, the published one {o_rows:,}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--old", type=Path, required=True)
    ap.add_argument("--first-build", action="store_true",
                    help="nothing is published yet, so a file missing from --old is expected")
    ap.add_argument("--require-bse", action="store_true",
                    help="refuse a build whose report says it did not read BSE's table (the nightly build)")
    args = ap.parse_args(argv)
    found = problems(args.new, args.old, first_build=args.first_build, require_bse=args.require_bse)
    for p in found:
        print(f"::error::{p}; not published")
    if not found:
        print("The new long file is no smaller than the published one.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
