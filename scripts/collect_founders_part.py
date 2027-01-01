#!/usr/bin/env python3
"""The part of each company its founders hold, as companies filed it at the exchange since the hand-made list ended (S389).

    python scripts/collect_founders_part.py            # asks for the filings of the last days, one request

A company files its owners within 21 days of a quarter's end, and between quarters after a large change. The founders' part is the one figure of a
filing the site needs to count an index: an index counts only the shares its founders do not hold. The rest of a filing is not kept.
Rides in nse_reference_sync.yml, which commits data/reference/nse/. A row only where the part changed, as in the hand-made list.

Read by: src/loaders/founders.py (Sectors: who lifted the market).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import nse_web  # noqa: E402
from src.core.market_time import ist_today  # noqa: E402
from src.loaders import founders  # noqa: E402

PAGE = "/companies-listing/corporate-filings-shareholding-pattern"
CALL = "/api/corporate-share-holdings-master"
DAYS = 10                                                   # asked again each night: a filing can be corrected a few days later


def read(filings: list[dict]) -> pd.DataFrame:
    """ticker, date, promoter_pct, filed: one row a company and day, the last filing of it."""
    out = []
    for f in filings:
        try:
            day, filed = (pd.to_datetime(f[k], format="%d-%b-%Y") for k in ("date", "submissionDate"))
            part = float(f["pr_and_prgrp"])
        except (KeyError, TypeError, ValueError):
            continue
        if f.get("symbol") and 0 <= part <= 100 and day <= filed:
            out.append((f["symbol"].strip(), day, part, filed, pd.to_numeric(f.get("recordId"), errors="coerce")))
    d = pd.DataFrame(out, columns=[*founders.COLUMNS, "record"]).sort_values(["ticker", "date", "filed", "record"])
    return d.drop_duplicates(["ticker", "date"], keep="last")[founders.COLUMNS]


def changed(new: pd.DataFrame, held: pd.DataFrame) -> pd.DataFrame:
    """The rows that say something the list does not say yet for their day."""
    at = {t: list(zip(g["date"], g["promoter_pct"], strict=True)) for t, g in held.sort_values("date").groupby("ticker")}
    keep = []
    for r in new.itertuples(index=False):
        was = [p for d, p in at.get(r.ticker, ()) if d <= r.date]
        if not was or abs(was[-1] - r.promoter_pct) >= .005:
            keep.append(r)
            at.setdefault(r.ticker, []).append((r.date, r.promoter_pct))
            at[r.ticker].sort()
    return pd.DataFrame(keep, columns=founders.COLUMNS)


def main(argv: list[str] | None = None, get=nse_web.get, today=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=founders.RECENT)
    ap.add_argument("--by-hand", type=Path, default=founders.BY_HAND)
    a = ap.parse_args(argv)
    today = pd.Timestamp(today or ist_today())
    held = founders.rows(a.by_hand, a.out)
    if held.empty:
        print("::warning::founders' parts: the hand-made list could not be read; nothing was asked")
        return 1
    since = min(held["filed"].max(), today) - pd.Timedelta(days=DAYS)          # after nights without an answer: from the last one that had one
    try:
        r, _ = get(CALL, page=PAGE, params={"index": "equities", "from_date": f"{since:%d-%m-%Y}", "to_date": f"{today:%d-%m-%Y}"})
        filings = r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError) as exc:
        print(f"::warning::founders' parts: {type(exc).__name__}")
        return 1
    if not isinstance(filings, list):
        print(f"::warning::founders' parts: no list of filings came back (HTTP {r.status_code})")
        return 1
    new = read(filings)
    if len(filings) >= 5 and len(new) < len(filings) / 2:
        print(f"::warning::founders' parts: only {len(new)} of {len(filings)} filings could be read; none is written")
        return 1
    rows = changed(new, held)
    print(f"founders' parts: {len(filings)} filings since {since:%d %b %Y}, {len(rows)} changed")
    if len(rows):
        old = founders.rows(None, a.out)
        out = pd.concat([x for x in (old, rows) if len(x)], ignore_index=True).drop_duplicates(["ticker", "date"], keep="last").sort_values(["filed", "ticker", "date"])
        out.to_csv(a.out, index=False, lineterminator="\n", date_format="%Y-%m-%d")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
