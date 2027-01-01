#!/usr/bin/env python3
"""Every announcement NSE's listed companies made since 2006, with its hour: R2 `events/nse_announcements` (S397)

    python scripts/collect_announcements.py --cache DIR --out announcements.parquet [--since 2006-01-01] [--until ...] [--minutes 200]

The exchange's list of announcements (www.nseindia.in, Corporate filings, Announcements) for five days at a time, two seconds apart, one request at a
time; the end at the first refusal that lasts. What came stays in the cache, one file a window, so a run goes on where the last one stopped.

Why: the hour at which a result became known. The exchange's list of filed results (data/reference/nse/results_filed.parquet) holds the hour of the
data file, which in 10 of 27 results looked at on 1 January 2027 came a session or more after the news. The rest of the list is kept with it, since
asking for it again would cost the same 1,500 requests (user, 1 Jan 2027: "save history so again we don't require to download it").
Columns: symbol (today's, as the exchange writes it), isin, at (sent), out (shown, from 2018 about), type, text (the first 300 letters), file.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PAGE, PATH = "/companies-listing/corporate-filings-announcements", "/api/corporate-announcements"
FIRST, DAYS, PAUSE, TEXT = date(2006, 1, 1), 5, 2.0, 300
COLUMNS = ["symbol", "isin", "at", "out", "type", "text", "file"]
TIMES = "%d-%b-%Y %H:%M:%S"


def windows(since: date, until: date, days: int = DAYS) -> list[tuple[date, date]]:
    """Windows of `days` from `since`; the last one ends on `until`."""
    out = []
    while since <= until:
        out.append((since, min(until, since + timedelta(days=days - 1))))
        since += timedelta(days=days)
    return out


def rows_of(answer: list[dict]) -> list[dict]:
    """The exchange's rows, each with the fields that are kept."""
    flat = lambda v: " ".join(str(v or "").split())  # noqa: E731
    return [{"symbol": flat(r.get("symbol")).upper(), "isin": flat(r.get("sm_isin")), "at": flat(r.get("an_dt")), "out": flat(r.get("exchdisstime")),
             "type": flat(r.get("desc")), "text": flat(r.get("attchmntText"))[:TEXT], "file": flat(r.get("attchmntFile")).rpartition("/")[2]}
            for r in answer]


def frame(rows: list[dict]) -> pd.DataFrame:
    """One row an announcement, oldest first; a row the exchange lists twice stands once."""
    d = pd.DataFrame(rows, columns=COLUMNS)
    for c in ("at", "out"):
        d[c] = pd.to_datetime(d[c], format=TIMES, errors="coerce")
    d = d[d["symbol"].ne("") & d["at"].notna()].drop_duplicates()
    return d.sort_values(["at", "symbol", "type"], kind="stable").reset_index(drop=True)


def read(s, a: date, b: date) -> list[dict]:
    """One window; a day on its own when the answer could be cut short (an exact thousand of rows)."""
    from scripts.collect_results_calendar import _get_json, _url
    ask = lambda x, y: _get_json(s, _url(s, PATH), {"index": "equities", "from_date": f"{x:%d-%m-%Y}", "to_date": f"{y:%d-%m-%Y}"})  # noqa: E731
    answer = ask(a, b)
    if not isinstance(answer, list):
        raise ValueError(f"{a}: not a list but {str(answer)[:120]}")
    if answer and len(answer) % 1000 == 0 and a < b:
        answer = []
        for i in range((b - a).days + 1):
            time.sleep(PAUSE)
            answer += ask(a + timedelta(days=i), a + timedelta(days=i))
    return rows_of(answer)


def session():
    """A session on the first address of the exchange that answers, with the headers of its announcements page."""
    from src.core import nse_web
    s, s_base = nse_web.session_for(PAGE)
    s.nse_base = s_base
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--since", type=date.fromisoformat, default=FIRST)
    ap.add_argument("--until", type=date.fromisoformat, default=None, help="yesterday when left out")
    ap.add_argument("--minutes", type=float, default=200)
    a = ap.parse_args()
    from src.core.market_time import ist_today
    a.cache.mkdir(parents=True, exist_ok=True)
    todo = windows(a.since, a.until or ist_today() - timedelta(days=1))
    end, s, why = time.monotonic() + 60 * a.minutes, session(), ""
    for n, (x, y) in enumerate(todo):
        kept = a.cache / f"{x}_{y}.json.gz"
        if kept.exists():
            continue
        if time.monotonic() > end:
            why = f"out of time at {x}"
            break
        try:
            rows = read(s, x, y)
        except (RuntimeError, ValueError) as exc:
            why = f"stopped at {x}: {exc}"
            break
        kept.write_bytes(gzip.compress(json.dumps(rows, ensure_ascii=False).encode("utf-8")))
        if n % 50 == 0:
            print(f"{x}: {len(rows)} announcements", flush=True)
        time.sleep(PAUSE)
    d = frame([r for p in sorted(a.cache.glob("*.json.gz")) for r in json.loads(gzip.decompress(p.read_bytes()))])
    d.to_parquet(a.out, index=False, compression="zstd", compression_level=12)
    by = d.groupby(d["at"].dt.year).size().to_dict() if len(d) else {}
    print(f"{len(d):,} announcements of {d['symbol'].nunique():,} companies, {a.out.stat().st_size / 1e6:.1f} MB; by year {by}")
    if why:
        print(f"::error::{why}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
