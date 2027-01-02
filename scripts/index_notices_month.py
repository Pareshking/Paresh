#!/usr/bin/env python3
"""Once a month: NSE's notices of the month against what we recorded for each of the eight index lists (S197 (b)).

    python scripts/index_notices_month.py                        # the month to today, from the ledgers on file
    python scripts/index_notices_month.py --again                # every notice of the month read from NSE once more
    python scripts/index_notices_month.py --since 2026-11-25 --today 2026-12-25

User, 22 Nov 2026: "no pdf read is required", "we can have it at 25 of every month": the lists come from NSE's daily files, and
the notices are the check. Since S309 and S330 (1 Jan 2027) the notices for the Nifty Total Market and the Nifty 1000 also decide
what is ranked on a signal night, so their two readers run every morning and evening and stay. What was missing is this: the six
lists the Total Market is made of were compared with no notice at all. This reads nothing new by itself: both ledgers hold every
notice and what each does to every list (`parts`). Nothing is written.

For each list, its changes recorded since the 25th of the month before:
  named        a notice names the company for that list, within GRACE_DAYS of the day we recorded
  new code     NSE changed the company's ticker: one share out and the same one in
  new listing  a company NSE listed in those days (a demerger's share takes its placeholder's seat without a notice)
  no notice    none of these: a person looks. A warning
and the other way: a change a notice names, due by today, that the list's record never took in. A warning while the list stands
against the notice today; a line when it does not (NSE's Nifty 500 file never showed HEGRAPHITE, which a notice of 3 Dec took out).

With --again each notice of the month is fetched again and read again: a file NSE has changed since, or one this code now reads
another way than the ledger says, is a warning. Exit 1 only when NSE's notices cannot be fetched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import nifty1000_notices as nn  # noqa: E402
import total_market_notices as tm  # noqa: E402

from src.engine import index_notices  # noqa: E402

LISTS = {index_notices.TOTAL_MARKET: "Nifty Total Market", "nifty_1000": "Nifty 1000", **tm.PARTS}
HOW = (("added", "included"), ("removed", "excluded"))
READ = ("effective", "mentions", "included", "excluded", "parts", "hold", "placeholders")      # what a reading says, without its stamps


def month_before(day: date) -> date:
    """The 25th of the month before `day`: the day the last check ended at."""
    return (day.replace(day=1) - timedelta(days=1)).replace(day=25)


def boxes(notices: list[dict], key: str) -> list[tuple[dict, dict]]:
    """(notice, what it puts into and takes out of the list `key`) for each of the ledger's usable notices that moves it."""
    out = []
    for n in notices:
        box = n if key in (index_notices.TOTAL_MARKET, "nifty_1000") else (n.get("parts") or {}).get(key) or {}
        if n.get("effective") and not n.get("hold") and (box.get("included") or box.get("excluded")):
            out.append((n, box))
    return out


def compare(history: dict, ledgers: dict[str, list[dict]], since: date, today: date, changes, listings: dict) -> dict[str, dict[str, list[str]]]:
    """{list: {"named", "new code", "new listing", "no notice", "never taken in", "against a notice"}}, each a list of lines. `ledgers`:
    the notices by list key; `changes`: nse_identity.symbol_changes; `listings`: {company: the day NSE listed it}."""
    from src.engine.membership import members_on

    grace, codes = timedelta(days=nn.GRACE_DAYS), index_notices._rows(changes)
    out = {}
    for key, name in LISTS.items():
        entry = (history.get("indices") or {}).get(key)
        said = boxes(ledgers[key], key)
        got = out[name] = {k: [] for k in ("named", "new code", "new listing", "no notice", "never taken in", "against a notice")}
        if not entry:
            got["no notice"].append("no record of this list")
            continue
        told = [(s, how, date.fromisoformat(n["effective"]), n) for n, box in said for how, b in HOW for s in box.get(b) or []]
        recorded = [(s, how, date.fromisoformat(c["date"])) for c in entry.get("changes", []) for how, _ in HOW for s in c.get(how, [])]
        for s, how, on in recorded:
            if not since < on <= today:
                continue
            line = f"{on}: {s} {how}"
            notice = next((n for t, h, eff, n in told if t == s and h == how and abs(on - eff) <= grace), None)
            pair = next(((a, b) for a, b, d in codes if s in (a, b) and abs(on - d) <= 2 * grace
                         and (b if s == a else a, "added" if how == "removed" else "removed", on) in recorded), None)
            listed = listings.get(s)
            if notice:
                got["named"].append(f"{line} ({notice['notice']}, effective {notice['effective']})")
            elif pair:
                got["new code"].append(f"{line} ({pair[0]} is now {pair[1]})")
            elif how == "added" and listed is not None and abs(on - pd.Timestamp(listed).date()) <= grace:
                got["new listing"].append(f"{line} (listed {pd.Timestamp(listed).date()})")
            else:
                got["no notice"].append(line)
        now = members_on(entry, today) or set()
        for s, how, eff, n in told:
            if not since < eff <= today or any(t == s and h == how and abs(on - eff) <= grace for t, h, on in recorded):
                continue
            same = index_notices.in_codes_of(now, n | {"included": [s] if how == "added" else [], "excluded": [s] if how == "removed" else []}, codes)
            there = (same["included"] or same["excluded"])[0] in now
            line = f"{n['notice']}, effective {eff}: {s} {how}"
            got["never taken in" if there == (how == "added") else "against a notice"].append(line)
    return out


def read_again(since: date, session=requests) -> tuple[int, list[str]]:
    """(notices read, what differs) of every notice in either ledger issued since GRACE_DAYS and a month before `since`, fetched from
    NSE again; and every one on NSE's page that a ledger lacks."""
    out, count, start = [], 0, since - timedelta(days=31)
    html = nn._get(nn.LISTING, session).decode("utf-8", errors="replace")
    page = {n["notice"]: n for n in nn.listing(html, start)}
    if not page:
        raise RuntimeError(f"{nn.LISTING}: no notice could be read from the page; its markup may have changed")
    for label, path, read in (("Nifty Total Market", tm.LEDGER, tm.read), ("Nifty 1000", nn.LEDGER, nn.read)):
        held = {n["notice"]: n for n in json.loads(Path(path).read_text(encoding="utf-8"))["notices"]}
        begun = date.fromisoformat(min((n["issued"] for n in held.values()), default=start.isoformat()))
        out += [f"{n} is on NSE's page and not in the {label} ledger" for n, p in page.items()
                if n not in held and date.fromisoformat(p["issued"]) >= begun]
        for name, n in held.items():
            if date.fromisoformat(n["issued"]) < start:
                continue
            pdf = nn._get(n["url"], session)
            count += 1
            if hashlib.sha256(pdf).hexdigest() != n["sha256"]:
                out.append(f"{name}: NSE has changed the file since it was read for the {label} ledger")
            now = read(nn._text(pdf), n.get("title", ""))
            differs = [k for k in READ if (now.get(k) or None) != (n.get(k) or None)]
            if differs:
                out.append(f"{name}: read again for the {label}, {', '.join(differs)} differ from the ledger")
    return count, out


def main(argv: list[str] | None = None) -> int:
    from src.loaders.nse_identity import recent_listings, symbol_changes

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--today", default=None, help="the day the month ends at (default: India's today)")
    ap.add_argument("--since", default=None, help="the day before the month begins (default: the 25th before)")
    ap.add_argument("--again", action="store_true", help="fetch every notice of the month from NSE and read it again")
    args = ap.parse_args(argv)
    from src.core.market_time import ist_now
    today = date.fromisoformat(args.today) if args.today else ist_now().date()
    since = date.fromisoformat(args.since) if args.since else month_before(today)
    total, thousand = (index_notices.last_word([{**n, "effective": n.get("effective") or ""} for n in
                       json.loads(Path(p).read_text(encoding="utf-8"))["notices"]]) for p in (tm.LEDGER, nn.LEDGER))
    ledgers = {k: thousand if k == "nifty_1000" else total for k in LISTS}
    history = json.loads(tm.HISTORY.read_text(encoding="utf-8"))
    print(f"NSE's notices against our lists, {since} (not included) to {today}:")
    wrong = 0
    for name, got in compare(history, ledgers, since, today, symbol_changes(), recent_listings(pd.Timestamp(since - timedelta(days=31)))).items():
        print(f"{name}: " + (", ".join(f"{len(v)} {k}" for k, v in got.items() if v) or "no change recorded, none named"))
        for k, lines in got.items():
            bad = k in ("no notice", "against a notice")
            wrong += len(lines) if bad else 0
            for line in lines:
                print(f"::warning::{name}: {line}: {k}" if bad else f"  {line}: {k}")
    for label, notices in (("Nifty Total Market", total), ("Nifty 1000", thousand)):
        for n in notices:
            if n.get("hold") and since.isoformat() < n["issued"] <= today.isoformat():
                wrong += 1
                print(f"::warning::{n['notice']} is not used for the {label}: {n['hold']}")
    if args.again:
        try:
            count, differs = read_again(since)
        except tm.FETCH_FAULTS as exc:
            print(f"::error::NSE's notices could not be read again: {exc}")
            return 1
        wrong += len(differs)
        for line in differs:
            print(f"::warning::{line}")
        print(f"Read again from NSE: {count} readings, {len(differs)} differ")
    print("Every change of the month is accounted for" if not wrong else f"{wrong} to look at")
    return 0


if __name__ == "__main__":
    sys.exit(main())
