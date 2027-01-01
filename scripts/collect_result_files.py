#!/usr/bin/env python3
"""The figures companies send NSE with their quarterly results, every line of them: R2 `fundamentals/nse_result_files` (S398)

    python scripts/collect_result_files.py read --cache DIR --part 1/2 [--minutes 330]     # fetch; what came stays in the cache
    python scripts/collect_result_files.py join --cache DIR [--cache DIR2] --out nse_result_files.parquet

Since the quarter to March 2025 every listed company files its results as data (the "integrated filing", XML). Each line stands on its own there:
other income, one-offs, sold businesses, part-held companies, regulators' entries, tax, what belongs to the owners. Our quarters come from a page that
adds five of them up under "other income" (docs/archive/S387_ONE_PROFIT/filings_1_jan.md, 1 January 2027: 182 of 198 quarters match that sum).

Read: the exchange's list of all filings (seven requests), then one file for each company and quarter, the group's where there is one, the company's
own where not; of two versions the later. The companies are those of data/reference/screener_companies.csv, the 750 first. One request at a time,
PAUSE seconds apart, the end at the third refusal in a row.
Columns: symbol, quarter, group (True: the group's figures), sent, file, line (the element's name), start, end (a balance has no start), part (the
member of a breakdown, empty for a total), value (as filed: rupees, text up to 4,000 letters), as_of (the day of the read).
Tax numbers are not kept (S407): the filings mask them, but three insurers' of September 2026 had them in full beside their dealings with others.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PAGE, PATH = "/companies-listing/corporate-filings-financial-results", "/api/integrated-filing-results"
KIND, SIZE, PAUSE, TEXT = "Integrated Filing- Financials", 5000, 1.5, 4000
NUMBERED = re.compile("PAN|PermanentAccountNumber|Passport")            # a line whose name holds one of these is a person's or a company's number
PAN = r"[A-Z]{5}\d{4}[A-Z]"
ANY = re.compile(PAN, re.I)
IN_A_TEXT = re.compile(rf"[\s,:(-]{{0,9}}(?:\bPAN\b(?:\s?no\b)?)?[\s.:(-]{{0,9}}(?<![A-Z\d]){PAN}(?![A-Z\d])\)?", re.I)      # with the word and the marks before it
IN_A_NUMBER = re.compile(rf"(?:\d\d)?{PAN}(?:[A-Z\d]{{3}}(?![A-Za-z\d]))?")                                     # a GST number is one with two figures before and three signs after
COLUMNS = ["symbol", "quarter", "group", "sent", "file", "line", "start", "end", "part", "value", "as_of"]


def companies() -> list[str]:
    """Every company with figures on our pages, those of the Nifty Total Market first."""
    all_ = pd.read_csv(ROOT / "data" / "reference" / "screener_companies.csv", usecols=["symbol"])["symbol"].unique().tolist()
    from src.core.market_time import ist_today
    from src.engine import index_universe as iu
    top = iu.members_on(iu.index_history("nifty_total_market"), pd.Timestamp(ist_today())) or set()
    return sorted(all_, key=lambda s: (s not in top, s))


def wanted(listing: list[dict], who: list[str]) -> list[dict]:
    """One filing for each company and quarter: the group's before the company's own, of two versions the later. In the order of `who`."""
    d = pd.DataFrame([{"symbol": r.get("symbol"), "quarter": r.get("qe_Date"), "group": str(r.get("consolidated")).lower() == "consolidated",
                       "sent": r.get("broadcast_Date") or r.get("creation_Date"), "url": r.get("xbrl")} for r in listing if str(r.get("type")) == KIND])
    d["quarter"] = pd.to_datetime(d["quarter"], format="%d-%b-%Y", errors="coerce")
    d["sent"] = pd.to_datetime(d["sent"], format="%d-%b-%Y %H:%M:%S", errors="coerce")
    d = d[d["symbol"].isin(who) & d["quarter"].notna() & d["url"].astype(str).str.endswith(".xml")]
    d = d.sort_values(["group", "sent"], na_position="first").drop_duplicates(["symbol", "quarter"], keep="last")
    d["at"] = d["symbol"].map({s: i for i, s in enumerate(who)})
    d = d.sort_values(["at", "quarter"]).drop(columns="at")
    return [{**r, "quarter": f"{r['quarter']:%Y-%m-%d}", "sent": "" if pd.isna(r["sent"]) else f"{r['sent']:%Y-%m-%d %H:%M:%S}"} for r in d.to_dict("records")]


def without_tax_numbers(found: list) -> list[tuple[str, str, str, str, str]]:
    """The lines without those that are a tax number; out of a longer text the number goes and the text stays."""
    clean = lambda v: IN_A_NUMBER.sub("", IN_A_TEXT.sub("", v)) if ANY.search(v) else v  # noqa: E731
    out = [(*x[:3], clean(x[3]), clean(x[4])) for x in found if not NUMBERED.search(x[0])]
    return [x for x in out if x[4].strip()]


def lines(xml: bytes) -> list[tuple[str, str, str, str, str]]:
    """Every line of one file: (element, start, end, member of a breakdown, value)."""
    root, when = ET.fromstring(xml), {}
    name = lambda e: e.tag.rpartition("}")[2]  # noqa: E731
    for c in root:
        if name(c) != "context":
            continue
        t = {name(x): (x.text or "").strip() for x in c.iter()}
        member = [(x.text or "").strip().rpartition(":")[2] for x in c.iter() if name(x) in ("explicitMember", "typedMember")]
        if member and not member[0]:
            member = [(x.text or "").strip() for m in c.iter() if name(m) == "typedMember" for x in m]
        when[c.get("id")] = (t.get("startDate", ""), t.get("endDate") or t.get("instant", ""), " ".join(m for m in member if m))
    out = []
    for e in root:
        if (at := when.get(e.get("contextRef"))) and (e.text or "").strip():
            out.append((name(e), *at, e.text.strip()))
    return [(*x[:4], x[4][:TEXT]) for x in without_tax_numbers(out)]


def listing(s, pages: int | None = None) -> list[dict]:
    """The exchange's list of filings, the newest first; `pages`: only so many of SIZE rows (one holds the last quarter and more)."""
    from scripts.collect_results_calendar import _get_json, _url
    out, page, total = [], 1, 0
    while True:
        got = _get_json(s, _url(s, PATH), {"index": "equities", "period_ended": "all", "type": KIND, "page": page, "size": SIZE})
        out, total = out + got["data"], max(total, got["totalCount"])      # a later page can come with a nought for the total
        print(f"list, page {page}: {len(out):,} of {total:,}", flush=True)
        if len(got["data"]) < SIZE or len(out) >= total or page == pages:
            return out
        page += 1
        time.sleep(3)


def read(cache: Path, part: str, minutes: float) -> int:
    from src.core import nse_web
    cache.mkdir(parents=True, exist_ok=True)
    k, n = (int(x) for x in part.split("/"))
    s, s.nse_base = nse_web.session_for(PAGE)
    todo = wanted(listing(s), companies())
    size = -(-len(todo) // n)
    return fetch(s, todo[(k - 1) * size:k * size], cache, minutes)


def fetch(s, todo: list[dict], cache: Path, minutes: float, lines=lines) -> int:
    """Each filing of `todo` (symbol, quarter, group, sent, url) as lines into the cache; what is there is not asked for again."""
    end = time.monotonic() + 60 * minutes
    refused, missing = 0, []
    for i, r in enumerate(todo):
        file = r["url"].rpartition("/")[2]
        kept = cache / f"{file}.json.gz"
        if kept.exists():
            continue
        if time.monotonic() > end:
            print(f"::error::out of time at {r['symbol']}, {i:,} of {len(todo):,}")
            return 2
        time.sleep(PAUSE)
        try:
            a = s.get(r["url"], timeout=90)
            got = lines(a.content) if a.status_code == 200 else None
        except (OSError, ET.ParseError) as exc:       # requests' own errors are OSErrors
            print(f"{r['symbol']} {r['quarter']}: {type(exc).__name__}", flush=True)
            got = None
        if not got:
            refused += 1
            missing.append(f"{r['symbol']} {r['quarter']}")
            if refused == 3:
                print(f"::error::three in a row did not come, the last {missing[-3:]}: stopped at {i:,} of {len(todo):,}")
                return 2
            time.sleep(20)
            continue
        refused = 0
        kept.write_bytes(gzip.compress(json.dumps({**{x: r[x] for x in ("symbol", "quarter", "group", "sent")}, "file": file, "lines": got}, ensure_ascii=False).encode("utf-8")))
        if i % 200 == 0:
            print(f"{i:,} of {len(todo):,}: {r['symbol']} {r['quarter']}, {len(got)} lines", flush=True)
    print(f"{len(todo):,} filings asked for, {len(missing)} did not come: {missing[:20]}")
    return 0


def join(caches: list[Path], out: Path) -> int:
    import pyarrow as pa
    import pyarrow.parquet as pq
    files = sorted((p for c in caches for p in c.rglob("*.json.gz")), key=lambda p: p.name)
    if not files:
        print("nothing to keep")
        return 1
    schema = pa.schema([(c, pa.bool_() if c == "group" else pa.string()) for c in COLUMNS])
    from src.core.market_time import ist_today
    seen, rows, who, count, today = set(), [], set(), 0, f"{ist_today():%Y-%m-%d}"          # the day of the read: what R2 files it under
    with pq.ParquetWriter(out, schema, compression="zstd", compression_level=12) as w:
        for i, p in enumerate(files):
            if p.name not in seen:
                seen.add(p.name)
                d = json.loads(gzip.decompress(p.read_bytes()))
                who.add(d["symbol"])
                kept = without_tax_numbers(d["lines"])          # a cache can be older than the rule
                count += len(kept)
                rows += [(d["symbol"], d["quarter"], d["group"], d["sent"], d["file"], *x, today) for x in kept]
            if rows and (len(rows) > 300_000 or i == len(files) - 1):
                w.write_table(pa.Table.from_arrays([pa.array(c, t.type) for c, t in zip(zip(*rows), schema)], schema=schema))
                rows = []
    print(f"{len(seen):,} filings of {len(who):,} companies, {count:,} lines, {out.stat().st_size / 1e6:.1f} MB")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("read", "join"))
    ap.add_argument("--cache", type=Path, action="append", required=True)
    ap.add_argument("--part", default="1/1")
    ap.add_argument("--minutes", type=float, default=330)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.what == "join":
        return join(a.cache, a.out or ap.error("join needs --out"))
    return read(a.cache[0], a.part, a.minutes)


if __name__ == "__main__":
    raise SystemExit(main())
