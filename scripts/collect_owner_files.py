#!/usr/bin/env python3
"""Who owns each company, as it files it with NSE, every line of the filing: R2 `fundamentals/nse_owner_files` (S400)

    python scripts/collect_owner_files.py read --cache DIR [--minutes 150]
    python scripts/collect_owner_files.py read-bse --cache DIR [--only ABBOTINDIA,BAYERCROP]      # those NSE has no filing of
    python scripts/collect_owner_files.py join --cache DIR --out nse_owner_files.parquet

A company files its owners within 21 days of a quarter's end. The file says what kind each of its promoters is (people, the State, a company here or
abroad, a trust), by name with its part, and who stands behind a trust or a company. Our page knew the sum alone and wrote "the main owners".
User, 1 January 2027, to "download the NSE files to name each kind of owner?": "Yes for above".

Read: the exchange's list of filings since FROM (one request), then the newest filing of each company, of two versions the later. One request at a
time, 1.5 seconds apart, the end at the third refusal in a row. Columns as in collect_result_files.py; `quarter` is the day the count is of.
Tax numbers (PAN) are not kept: most filings mask them, and a few write one into a name or a note.

`read-bse`: a company listed on both exchanges may file with one of them alone, and some of ours are listed on BSE only (84 of 1,538 on 1 January
2027). BSE has the same file in the same form: its list of codes (one request), then for each company its list of filings and the newest file.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import collect_result_files as files  # noqa: E402

PAGE, PATH = "/companies-listing/corporate-filings-shareholding-pattern", "/api/corporate-share-holdings-master"
FROM = "01-10-2026"
BSE_LIST, BSE_FILE = "SHPQNewFormat/w", "https://www.bseindia.com/XBRLFILES/SHPXBRLDataXML/"
PAN = re.compile(r"(?<![A-Z\d])[A-Z]{5}\d{4}[A-Z](?![A-Z\d])", re.I)
IN_A_NAME = re.compile(rf"[\s,:(-]*(?:\bPAN\b(?:\s*no\b)?)?[\s.:(-]*{PAN.pattern}\)?", re.I)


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
    """Every line of the filing but its tax numbers; one inside a longer text (a few companies write theirs into a name or a note) is taken out, and
    the name stays."""
    return [(*x[:3], *(IN_A_NAME.sub("", v) for v in x[3:])) for x in files.lines(xml)
            if "PermanentAccountNumber" not in x[0] and not x[0].startswith("PANOf") and "Passport" not in x[0] and not PAN.fullmatch(x[4])]


def bse_codes(listed: list[dict], who: list[str], isin: dict[str, str]) -> dict[str, str]:
    """{our code: BSE's number}: by the share's own number (ISIN), else by the code BSE gives it."""
    by, name = ({str(r.get(k) or "").strip(): r["SCRIP_CD"] for r in listed} for k in ("ISIN_NUMBER", "scrip_id"))
    by.pop("", None)                # five companies there stand without a number
    got = {s: by.get(isin.get(s, "")) or name.get(s) for s in who}
    return {s: str(c) for s, c in got.items() if c}


def bse_newest(symbol: str, answer: dict) -> dict | None:
    """The newest filing of BSE's list of one company: the last count, of two versions the later. A count is of a quarter ("September 2026") or, after
    new shares, of a day ("23 Dec 2026")."""
    had = []
    for r in answer.get("Table") or []:
        text = str(r.get("qtr")).strip()
        day = pd.to_datetime(text, format="%d %b %Y", errors="coerce") if text[:1].isdigit() else pd.to_datetime(text, format="%B %Y", errors="coerce") + pd.offsets.MonthEnd(0)
        if pd.notna(day) and str(r.get("XbrlFile")).endswith(".xml"):
            had.append((day, str(r.get("revised_date_time") or r.get("filing_date_time"))[:19].replace("T", " "), r["XbrlFile"]))
    if not had:
        return None
    day, sent, file = max(had)
    return {"symbol": symbol, "quarter": f"{day:%Y-%m-%d}", "group": False, "sent": sent, "url": BSE_FILE + file}


def read_bse(cache: Path, who: list[str], minutes: float, have: dict[str, str] | None = None, most: int | None = None) -> int:
    """have: {code: the day of the count we hold}, a count no newer is not opened; most: so many companies are asked, of those BSE lists today."""
    import requests

    from scripts.bse_api import API, BSE_API, STOP
    cache.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update(BSE_API)
    eq = pd.read_csv(ROOT / "data" / "reference" / "nse" / "equity_l.csv", skipinitialspace=True)
    r = s.get(API + "ListofScripData/w", params={"Group": "", "Scripcode": "", "industry": "", "segment": "Equity", "status": "Active"}, timeout=90)
    if r.status_code != 200:
        print(f"::error::BSE's list of codes did not come (HTTP {r.status_code})")
        return 2
    codes = bse_codes(r.json(), who, dict(zip(eq["SYMBOL"], eq["ISIN NUMBER"], strict=True)))
    todo, end = [], time.monotonic() + 30 * minutes
    for x in list(codes)[:most]:
        time.sleep(random.uniform(2, 3))
        r = s.get(API + BSE_LIST, params={"scripcode": codes[x], "qtrid": ""}, timeout=90)
        if r.status_code in STOP or time.monotonic() > end:
            print(f"::warning::BSE: stopped at {x} (HTTP {r.status_code})")
            break
        if r.status_code == 200 and (one := bse_newest(x, r.json())) and one["quarter"] > (have or {}).get(x, ""):
            todo.append(one)
    there = {r["symbol"] for r in todo}
    print(f"BSE has a {'newer ' if have else ''}filing of {len(there)} of {len(who)} companies; not listed there now: {[x for x in who if x not in codes]}; listed, no filing: {[x for x in codes if x not in there]}", flush=True)
    return files.fetch(s, todo, cache, minutes / 2, lines)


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
    ap.add_argument("what", choices=("read", "read-bse", "join"))
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--minutes", type=float, default=150)
    ap.add_argument("--only", help="codes, a comma between two")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.what == "read-bse":
        return read_bse(a.cache, (a.only or ap.error("read-bse needs --only")).split(","), a.minutes)
    return files.join([a.cache], a.out or ap.error("join needs --out")) if a.what == "join" else read(a.cache, a.minutes)


if __name__ == "__main__":
    raise SystemExit(main())
