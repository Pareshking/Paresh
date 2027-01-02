#!/usr/bin/env python3
"""own_test_opens.parquet held against NSE's second file of the day, on days drawn by chance (S425).

    python scripts/check_own_test_opens.py --opens own_test_opens.parquet --report nse_long_report.json [--days 200] [--seed 425] [--cache DIR]

The opens come from the price file in NSE's daily bundle; NSE also prints the whole day in its CM bhavcopy (nse_bundle.full_bhavcopy_url). Of each
drawn session since 2008 that file's open over its close must be the one in ours, share by share. So a wrong column, a shifted day or another company's
row shows, and what NSE itself printed wrongly in both files does not.

Run by nse_long_prices.yml before the first file goes out, and by hand. One request in two seconds; it stops at a refusal, and after three days in a
row without a file (a page in place of the file is a refusal too: NSE answers so outside India). Exit 1: too few days read, or too many shares apart.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.build_own_test_opens import LONG_FROM, nse_parts  # noqa: E402
from scripts.nse_full_extra import cached_body  # noqa: E402
from src.loaders import nse_bundle as nb  # noqa: E402

PAUSE_S = 2.0
EQUAL = .001            # of the price
LEAST_EQUAL = .99       # of the shares
LEAST_READ = .75        # of the days: three from four
NEAR = 10               # sessions: a share ours has an open of so near to the day is looked for
SILENT = 3              # days in a row without a file: NSE does not serve this machine


def drawn(days: pd.DatetimeIndex, many: int, seed: int) -> list[date]:
    late = days[days >= LONG_FROM]
    return [late[k].date() for k in sorted(np.random.default_rng(seed).choice(len(late), min(many, len(late)), replace=False))]


def apart(ours: pd.DataFrame, theirs: pd.DataFrame, day: date, landed: dict[str, str]) -> pd.DataFrame:
    """symbol, ours, theirs of one day, as parts of the close; `theirs`: that day's rows of NSE's second file."""
    day = pd.Timestamp(day)
    k = ours.index.get_loc(day)
    dealt = ours.columns[ours.iloc[max(k - NEAR, 0):k + NEAR + 1].notna().any()]          # the early file's companies end with it, NSE's list goes on
    got = pd.DataFrame({"ours": ours.loc[day, dealt], "theirs": nse_parts(theirs, landed, dealt).iloc[0]}).dropna(how="all")
    return got.rename_axis("symbol").reset_index().assign(date=day)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--opens", required=True, type=Path)
    ap.add_argument("--report", required=True, type=Path, help="nse_long_report.json of the same build: today's tickers")
    ap.add_argument("--days", type=int, default=200)
    ap.add_argument("--seed", type=int, default=425)
    ap.add_argument("--cache", type=Path, help="a folder of day files, <YYYY-MM-DD>.zip: read before NSE is asked")
    a = ap.parse_args()
    ours = pd.read_parquet(a.opens)
    ours.index = pd.DatetimeIndex(ours.index).as_unit("ns")
    landed = json.loads(a.report.read_text(encoding="utf-8"))["renames_landed"]
    days, found, silent, session = drawn(ours.index, a.days, a.seed), [], 0, requests.Session()
    for day in days:
        body = cached_body(a.cache, day)
        if body is None:
            time.sleep(PAUSE_S)
            try:
                body = nb.fetch_full_bhavcopy(day, session)
            except nb.NSEBlocked as no:
                print(f"NSE refused: {no}")
                break
            except requests.RequestException as no:
                print(f"{day}: no answer ({type(no).__name__})")
        silent = 0 if body is not None else silent + 1
        if silent == SILENT:
            print(f"No file on {SILENT} days in a row, up to {day}: NSE does not serve this machine")
            break
        if body is not None:
            found.append(apart(ours, nb.parse_full_bhavcopy(body, day), day, landed))
    if not found:
        print("::error::not one day could be read: nothing was checked")
        return 1
    x = pd.concat(found)
    both = x.dropna()
    gap = (both["ours"] / both["theirs"] - 1).abs()
    equal = float((gap <= EQUAL).mean())
    print(f"{len(found)} of {len(days)} days read, {both['date'].min():%d %b %Y} to {both['date'].max():%d %b %Y}: {len(both):,} opens in both files, {100 * equal:.2f}% within {EQUAL:.1%}; "
          f"{int(x['theirs'].isna().sum()):,} only in ours (a ticker kept twice, a day of BSE's), {int(x['ours'].isna().sum()):,} only in NSE's second file")
    for r in both.assign(gap=gap)[gap > EQUAL].nlargest(15, "gap").itertuples():
        print(f"  {r.date:%d %b %Y} {r.symbol}: {r.ours:.4f} of the close in ours, {r.theirs:.4f} in NSE's second file")
    if len(found) < LEAST_READ * len(days) or equal < LEAST_EQUAL:
        print("::error::the opens were not confirmed: too few days read, or too many shares apart")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
