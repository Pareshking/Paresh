#!/usr/bin/env python3
"""Who owns each company, as it files it with NSE, every line of the filing: R2 `fundamentals/nse_owner_files` (S400)

    python scripts/collect_owner_files.py read --cache DIR [--minutes 150]
    python scripts/collect_owner_files.py join --cache DIR --out nse_owner_files.parquet

A company files its owners within 21 days of a quarter's end. The file says what kind each of its promoters is (people, the State, a company here or
abroad, a trust), by name with its part, and who stands behind a trust or a company. Our page knew the sum alone and wrote "the main owners".
User, 1 January 2027, to "download the NSE files to name each kind of owner?": "Yes for above".

Read: the exchange's list of filings since FROM (one request), then the newest filing of each company, of two versions the later. One request at a
time, 1.5 seconds apart, the end at the third refusal in a row. Columns as in collect_result_files.py; `quarter` is the day the count is of.
Tax numbers (PAN), masked in the filings as it is, are not kept.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import collect_result_files as files  # noqa: E402

PAGE, PATH = "/companies-listing/corporate-filings-shareholding-pattern", "/api/corporate-share-holdings-master"
FROM = "01-10-2026"


def wanted(listing: list[dict], who: list[str]) -> list[dict]:
    """The newest filing of each company of `who`, in that order."""
    d = pd.DataFrame([{"symbol": str(r.get("symbol")).strip(), "quarter": r.get("date"), "sent": r.get("broadcastDate") or r.get("submissionDate"), "url": r.get("xbrl")} for r in listing])
    d["quarter"] = pd.to_datetime(d["quarter"], format="%d-%b-%Y", errors="coerce")
    d["sent"] = pd.to_datetime(d["sent"], format="mixed", dayfirst=True, errors="coerce")
    d = d[d["symbol"].isin(who) & d["quarter"].notna() & d["url"].astype(str).str.endswith(".xml")]
    d = d.sort_values(["quarter", "sent"], na_position="first").drop_duplicates("symbol", keep="last").set_index("symbol")
    return [{"symbol": s, "quarter": f"{d.at[s, 'quarter']:%Y-%m-%d}", "group": False, "sent": "" if pd.isna(d.at[s, "sent"]) else f"{d.at[s, 'sent']:%Y-%m-%d %H:%M:%S}", "url": d.at[s, "url"]}
            for s in who if s in d.index]


def lines(xml: bytes) -> list[tuple[str, str, str, str, str]]:
    return [x for x in files.lines(xml) if "PermanentAccountNumber" not in x[0] and not x[0].startswith("PANOf")]


def read(cache: Path, minutes: float) -> int:
    from src.core import nse_web
    from src.core.market_time import ist_today
    cache.mkdir(parents=True, exist_ok=True)
    s, base = nse_web.session_for(PAGE)
    r = s.get(f"{base}{PATH}", params={"index": "equities", "from_date": FROM, "to_date": f"{ist_today():%d-%m-%Y}"}, timeout=90)
    listing = r.json() if r.status_code == 200 else None
    if not isinstance(listing, list):
        print(f"::error::no list of filings came back (HTTP {r.status_code})")
        return 2
    who = files.companies()
    todo = wanted(listing, who)
    there = {r["symbol"] for r in todo}
    print(f"{len(listing):,} filings since {FROM}; {len(todo):,} of {len(who):,} companies. None of: {[s for s in who if s not in there]}", flush=True)
    return files.fetch(s, todo, cache, minutes, lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("read", "join"))
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--minutes", type=float, default=150)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    return files.join([a.cache], a.out or ap.error("join needs --out")) if a.what == "join" else read(a.cache, a.minutes)


if __name__ == "__main__":
    raise SystemExit(main())
