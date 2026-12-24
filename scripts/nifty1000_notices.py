#!/usr/bin/env python3
"""Every NSE Indices notice since the Nifty 1000's launch, read for what it says about the Nifty 1000 (S196).

    python scripts/nifty1000_notices.py            # fetch new notices, update the ledger, check the history
    python scripts/nifty1000_notices.py --check    # check the committed ledger against the history only

The other indices' history rests on NSE's notices (docs/MEMBERSHIP_FROM_NOTICES.md); the Nifty 1000 is tracked the
same way from its launch (ind_prs12112026.pdf, 12 Nov 2026). Each notice issued since then is downloaded once and
recorded in data/reference/nse/nifty1000_notices.json with its SHA-256 and what it says about the Nifty 1000:

- a replacement notice's own "Nifty 1000" table of inclusions and exclusions (parse_index_notices.sections), or
- a single-company notice ("Exclusion of X from Nifty Indices") whose table of indices names the Nifty 1000,
- or nothing ("mentions": false), so a notice read and found silent is told apart from one never read.

The check compares the ledger with data/membership_history.json: a change the history records after the first list
(nifty1000_backfill.FIRST_RECORDED) with no notice behind it, or a notice whose change is due and not recorded, is
printed as a warning (a notice effective today may not be in the history yet). A notice covers a change of the same
symbol, the same way, dated within GRACE_DAYS of its effective date, and a due notice is held against the history
as it stood GRACE_DAYS after that date (or today); a notice that once named a symbol covered every later change of
it, and a due notice was held against today's list, so an inclusion later undone read as missing (S264 C11-026).
A failed fetch fails the run, and so does a press-release page from which no notice can be read (its markup
changed: the run went green with "0 new").

A ledger read by an older parser (its "parser" below PARSER) is read again whole from each notice's URL, so a parser
fix reaches the notices already recorded (S309 L0: ind_prs11122026.pdf letters its sections "a) ... g) Nifty 1000"
and was recorded as silent). A notice whose SHA-256 has changed since it was first read is named, then recorded as
it now reads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src.core.http_headers import NIFTY_INDICES as NIFTY_INDICES_HEADERS  # noqa: E402

import parse_index_notices as pin  # noqa: E402

LEDGER = ROOT / "data" / "reference" / "nse" / "nifty1000_notices.json"
HISTORY = ROOT / "data" / "membership_history.json"
LISTING = "https://www.niftyindices.com/press-release"
PDF = "https://www.niftyindices.com/Press_Release/{}"
LAUNCH = date(2026, 11, 12)
UA = NIFTY_INDICES_HEADERS
NAME = "Nifty 1000"
# The parser's version: 2 reads lettered section headings (parse_index_notices._HEADING, S309 L0); 3 takes the
# notice's own effective date, not the first one its text quotes (effective, S311).
PARSER = 3
# How far a recorded change may sit from its notice's effective date: the daily sync records the list it sees,
# which can be a session or two after the date NSE names.
GRACE_DAYS = 7
_ITEM = re.compile(r'data-date="([A-Z][a-z]{2} \d{2}, \d{4})"[^>]*>\s*<p>[^<]*</p>\s*'
                   r"<a href='/Press_Release/(ind_prs[\w]+\.pdf)'[^>]*>([^<]+)</a>")
# A row of a single-company notice's index table: "   1      Nifty 1000" (and not "Nifty1000 Equal Weight").
_INDEX_ROW = re.compile(r"^\s*\d{1,3}\s+Nifty 1000\s*$", re.M)
_HEADING = re.compile(r"(Exclusion|Inclusion)s? of (.+?) (?:from|in) Nifty", re.I)


def listing(html: str, since: date = LAUNCH) -> list[dict]:
    """[{issued, notice, title}] for every notice on the press-release page issued on or after `since`."""
    out = []
    for when, notice, title in _ITEM.findall(html):
        d = datetime.strptime(when, "%b %d, %Y").date()
        if d >= since:
            out.append({"issued": d.isoformat(), "notice": notice, "title": title.replace("&amp;", "&").strip()})
    return sorted(out, key=lambda n: (n["issued"], n["notice"]))


def effective(text: str, title: str = "") -> date | None:
    """The date the notice itself takes effect (S311, audit U06-06): its title's when the text names it too, else the
    first in the text on or after the day it was issued, else its title's, else the first in the text.

    The first date in the text can be an earlier notice's: "Exclusion of HEG Ltd. ... w.e.f. December 07, 2026" opens
    with the inclusion of 3 Sep, "effective from September 07, 2026", and was recorded as effective then."""
    named, titled, issued = pin.effective_dates(text), pin.effective_dates(title), pin.issued_on(text)
    order = [d for d in titled if d in named] + [d for d in named if issued is None or d >= issued] + titled + named
    return order[0] if order else None


def read(text: str, title: str = "") -> dict:
    """What a notice's text says about the Nifty 1000."""
    eff = effective(text, title)
    out = {"effective": eff.isoformat() if eff else None, "mentions": False, "included": [], "excluded": []}
    sec = pin.sections(text, NAME)
    if sec:
        out.update(mentions=True, kind="table", included=sorted(sec.get("included", [])),
                   excluded=sorted(sec.get("excluded", [])))
    elif _INDEX_ROW.search(text):
        # The company is the heading's ("Exclusion of Ennature Bio Pharma Ltd. from Nifty Indices"); its symbol
        # is the one in brackets after its name. The first bracket in the text can be another company's.
        h = _HEADING.search(text)
        sym = None
        if h:
            m = re.search(re.escape(h.group(2).strip()) + r"\s*\(([A-Z0-9&\-]{2,20})\)", text)
            sym = m.group(1) if m else None
        word = "excluded" if h and h.group(1).lower().startswith("exclu") else "included"
        out.update(mentions=True, kind="index list", **{word: [sym] if sym else []})
        if not sym:
            out["unread"] = "company symbol not found after its name"
    return out


def _text(pdf: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as fh:
        fh.write(pdf)
        fh.flush()
        return subprocess.run(["pdftotext", "-layout", fh.name, "-"], capture_output=True, text=True,
                              check=True).stdout


def _get(url: str, session=requests) -> bytes:
    r = session.get(url, headers=UA, timeout=60)
    if r.status_code != 200 or not r.content:
        raise RuntimeError(f"{url}: HTTP {r.status_code}, {len(r.content)} bytes")
    return r.content


def reread(ledger: dict, session=requests) -> int:
    """Read every recorded notice again from its URL when the ledger was read by an older parser; the count read."""
    if ledger.get("parser", 1) >= PARSER:
        return 0
    for n in ledger["notices"]:
        pdf = _get(n["url"], session)
        sha = hashlib.sha256(pdf).hexdigest()
        if sha != n["sha256"]:
            print(f"::warning::{n['notice']} has changed since it was first read (SHA-256 {n['sha256'][:12]}... "
                  f"now {sha[:12]}...); recorded as it now reads")
        keep = {k: n[k] for k in ("issued", "notice", "title", "url")}
        n.clear()
        n.update(keep, sha256=sha, **read(_text(pdf), keep.get("title", "")))
    ledger["parser"] = PARSER
    return len(ledger["notices"])


def update(ledger: dict, session=requests) -> int:
    """Add every notice issued since the launch that the ledger lacks; the count added."""
    reread(ledger, session)
    have = {n["notice"] for n in ledger["notices"]}
    added = 0
    html = _get(LISTING, session).decode("utf-8", errors="replace")
    if not _ITEM.findall(html):
        raise RuntimeError(f"{LISTING}: no notice could be read from the page ({len(html):,} characters); "
                           "its markup may have changed")
    for item in listing(html):
        if item["notice"] in have:
            continue
        pdf = _get(PDF.format(item["notice"]), session)
        ledger["notices"].append({**item, "url": PDF.format(item["notice"]),
                                  "sha256": hashlib.sha256(pdf).hexdigest(), **read(_text(pdf), item["title"])})
        added += 1
    ledger["notices"].sort(key=lambda n: (n["issued"], n["notice"]))
    return added


def check(ledger: dict, history: dict, today: str | None = None) -> list[str]:
    """Warnings: recorded changes with no notice, and due notices not recorded."""
    from src.engine.nifty1000_backfill import FIRST_RECORDED, members_at

    entry = (history.get("indices") or {}).get("nifty_1000")
    if not entry:
        return []
    today = today or date.today().isoformat()
    said = [n for n in ledger["notices"] if n.get("mentions")]
    told: dict[tuple[str, str], list[date]] = {}
    for n in said:
        if not n.get("effective"):
            continue
        eff = date.fromisoformat(n["effective"])
        for how, key in (("added", "included"), ("removed", "excluded")):
            for s in n[key]:
                told.setdefault((s, how), []).append(eff)
    grace = timedelta(days=GRACE_DAYS)

    def covered(s: str, how: str, day: str) -> bool:
        d = date.fromisoformat(day)
        return any(abs(d - eff) <= grace for eff in told.get((s, how), []))

    out = []
    for c in entry.get("changes", []):
        if c["date"] <= FIRST_RECORDED:
            continue
        for how in ("added", "removed"):
            for s in c.get(how, []):
                if not covered(s, how, c["date"]):
                    out.append(f"{c['date']}: {s} {how} in the history, no NSE notice names it for the Nifty 1000")
    held: dict[str, set[str]] = {}
    for n in said:
        if not n["effective"] or n["effective"] > today:
            continue
        on = min((date.fromisoformat(n["effective"]) + grace).isoformat(), today)
        if on not in held:
            held[on] = members_at(entry, on)
        then = held[on]
        out += [f"{n['notice']} includes {s} from {n['effective']}; the history does not hold it"
                for s in n["included"] if s not in then]
        out += [f"{n['notice']} excludes {s} from {n['effective']}; the history still holds it"
                for s in n["excluded"] if s in then]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the committed ledger only; fetch nothing")
    args = ap.parse_args(argv)
    ledger = (json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else
              {"index": NAME, "source": LISTING, "since": LAUNCH.isoformat(), "parser": PARSER, "notices": []})
    if not args.check:
        try:
            n = update(ledger)
        except (requests.RequestException, RuntimeError, subprocess.CalledProcessError) as exc:
            print(f"::error::Nifty 1000 notices could not be read: {exc}")
            return 1
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Nifty 1000 notices: {n} new, {len(ledger['notices'])} read since {LAUNCH}, "
              f"{sum(1 for x in ledger['notices'] if x.get('mentions'))} name the index")
    warnings = check(ledger, json.loads(HISTORY.read_text(encoding="utf-8")))
    for w in warnings:
        print(f"::warning::{w}")
    if not warnings:
        print("Nifty 1000 history agrees with every notice read")
    return 0


if __name__ == "__main__":
    sys.exit(main())
