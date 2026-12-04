#!/usr/bin/env python3
"""Anchor check: today's index lists from two NSE publishing hosts against data/membership_history.json.

    python scripts/check_index_anchor.py            # fetch, compare, append to data/reference/nse/anchor_checks.jsonl
    python scripts/check_index_anchor.py --dry-run  # compare, write nothing

The history is rebuilt backward from today's NSE lists, so a wrong anchor would carry into every earlier date. This
compares the history's current members with the constituent files on www.niftyindices.com and on nsearchives.nseindia.com
and records the result with the date, one JSON line per index per run. Run daily (nse_reference_sync.yml) so the file
shows agreement on many separate days. A difference is recorded and printed as a warning (a notice effective today may
not be in the history yet); a failed fetch fails the run.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import time
from datetime import datetime, UTC
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "data" / "membership_history.json"
OUT = ROOT / "data" / "reference" / "nse" / "anchor_checks.jsonl"
HOSTS = {"niftyindices": "https://www.niftyindices.com/IndexConstituent/",
         "nsearchives": "https://nsearchives.nseindia.com/content/indices/"}
FILES = {"nifty_50": "ind_nifty50list.csv", "nifty_next_50": "ind_niftynext50list.csv",
         "nifty_midcap_150": "ind_niftymidcap150list.csv", "nifty_smallcap_250": "ind_niftysmallcap250list.csv",
         "nifty_microcap_250": "ind_niftymicrocap250_list.csv", "nifty_total_market": "ind_niftytotalmarket_list.csv",
         "nifty_500": "ind_nifty500list.csv", "nifty_1000": "ind_nifty1000_list.csv"}
# Indices one host does not publish (checked 22 Nov 2026: nsearchives answers 404 for the Nifty 1000 under every
# name NSE uses). They are compared with the hosts that do, and the record says which host was missing (S196).
NOT_ON = {"nifty_1000": ("nsearchives",)}
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/ (http_headers), however the script is started
from src.core.http_headers import GENERIC as UA  # noqa: E402
from src.core.tickers import is_tradeable_symbol  # noqa: E402
from src.engine.membership import coverage, members_on  # noqa: E402


class AnchorError(RuntimeError):
    pass


def current_members(history: dict, index: str) -> set[str]:
    """The history's latest members, replayed by `membership.members_on` (S264 C10-042).

    The raw record, as the daily sync diffs it (members_on's default), on the last date the
    history answers for, so every recorded change is applied, as before.
    """
    entry = history["indices"][index]
    state = members_on(entry, coverage(entry)[1])
    # The live loader's and the membership store's filter (src/core/tickers.py), not a DUMMY test of its own.
    return {s for s in state if is_tradeable_symbol(s)}


def parse_symbols(raw: bytes) -> set[str]:
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    out = {(r.get("Symbol") or "").strip() for r in rows}
    return {s for s in out if is_tradeable_symbol(s)}


def fetch(url: str, tries: int = 4, session=requests) -> bytes:
    last = None
    for attempt in range(1, tries + 1):
        try:
            r = session.get(url, headers=UA, timeout=60)
            if r.status_code == 200 and r.content:
                return r.content
            last = f"HTTP {r.status_code}, {len(r.content)} bytes"
        except requests.RequestException as exc:
            last = repr(exc)
        time.sleep(attempt * 3)
    raise AnchorError(f"{url}: {last}")


def compare(history: dict, index: str, lists: dict[str, set[str]]) -> dict:
    mine = current_members(history, index)
    rec = {"index": index, "history": len(mine)}
    for host, syms in lists.items():
        rec[host] = len(syms)
        rec[f"only_{host}"] = sorted(syms - mine)
        rec[f"only_history_vs_{host}"] = sorted(mine - syms)
    rec["agrees"] = all(not rec[f"only_{h}"] and not rec[f"only_history_vs_{h}"] for h in lists)
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    history = json.loads(HISTORY.read_text(encoding="utf-8"))
    today = datetime.now(UTC).date().isoformat()
    records = []
    try:
        for index, fname in FILES.items():
            if index not in history.get("indices", {}):
                continue                              # not recorded yet: nothing to anchor
            lists = {host: parse_symbols(fetch(base + fname)) for host, base in HOSTS.items()
                     if host not in NOT_ON.get(index, ())}
            rec = {"date_utc": today, **compare(history, index, lists)}
            if NOT_ON.get(index):
                rec["not_published_on"] = list(NOT_ON[index])
            records.append(rec)
    except AnchorError as exc:
        print(f"::error::Anchor check could not fetch a list: {exc}")
        return 1
    for rec in records:
        flag = "agrees" if rec["agrees"] else "DIFFERS"
        hosts = ", ".join(f"{h} {rec[h]}" for h in HOSTS if h in rec)
        missing = f" (not published on {', '.join(rec['not_published_on'])})" if rec.get("not_published_on") else ""
        print(f"{rec['index']}: history {rec['history']}, {hosts}{missing} -> {flag}")
        if not rec["agrees"]:
            print(f"::warning::{rec['index']} differs from NSE's published list on {today}: "
                  f"{json.dumps({k: v for k, v in rec.items() if k.startswith('only_')})[:300]}")
    if not args.dry_run:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("a", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
