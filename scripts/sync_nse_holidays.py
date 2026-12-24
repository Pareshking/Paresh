#!/usr/bin/env python3
"""Keep data/reference/nse/holidays.csv in step with NSE's own holiday list.

    python scripts/sync_nse_holidays.py            # fetch, check, merge, write
    python scripts/sync_nse_holidays.py --dry-run  # fetch and report, write nothing
    python scripts/sync_nse_holidays.py --circular CMTR78111   # take a year from NSE's own circular (needs pdftotext)

Owner, 15 Nov 2026: "We don't know NSE calendar for even 2027, is our code capable
to automatically get it?" It was not: the file was fetched by hand on 3 Oct 2026
and covered 2026 only. NSE publishes next year's list in December (on 15 Nov 2026
its holiday-master API still returned 2026 alone), so this runs every night in
`nse_reference_sync.yml` and picks the new year up the night NSE posts it.

Source: nseindia.com/api/holiday-master?type=trading, the "CM" (cash market) list.
NSE marks a holiday that has a Muhurat evening session with a trailing "*"
("Diwali Laxmi Pujan*"); that becomes special_session = "muhurat", the same
mapping the 3 Oct file used.

NSE announces the year in a circular before its API carries it: 2027's was dated 22 Dec 2026 (NSE/CMTR/78111, found by
the owner on 24 Dec) while the API still returned 2026 alone. `--circular` reads that PDF, the cash market's, checks it
(its heading, every weekday against its date, the serial numbers unbroken) and merges it by the same rules. The nightly
run then leaves those rows alone until the API carries the year, and takes NSE's list over from there.

Safe by construction:
- A past date is never removed or changed: the file is the evidence of what NSE
  said, and the price audits read it.
- A future date NSE no longer lists (a holiday it cancelled) is removed only when
  NSE's list for that year still has at least MIN_PER_YEAR days, so a half-empty
  reply cannot strip a year.
- An empty or unreadable reply changes nothing and fails the step (the workflow
  makes that a warning, not a red sync).

It also warns, on every run, when the list does not cover the current year, or,
from 15 December, the next one: the site then says "cannot tell" instead of
guessing (src/core/market_time.last_due_session), and somebody should know.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from datetime import date, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/ (nse_web), however the script is started
from src.core.market_time import ist_today  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "reference" / "nse" / "holidays.csv"
# On www.nseindia.in, with .com as a fallback (src/core/nse_web.py, 18 Nov 2026).
HOME_PATH = "/resources/exchange-communication-holidays"
API_PATH = "/api/holiday-master"
HOME = "https://www.nseindia.in" + HOME_PATH
API = "https://www.nseindia.in" + API_PATH
COLUMNS = ["date", "description", "special_session", "source"]
MIN_PER_YEAR = 10            # NSE lists 14-20 trading holidays a year
NEXT_YEAR_FROM = (12, 15)    # from this day on, next year's list is expected


def parse(payload: dict, fetched_on: date) -> list[dict]:
    """NSE's CM holidays as rows of COLUMNS."""
    rows = []
    for item in (payload or {}).get("CM") or []:
        raw = str(item.get("tradingDate") or "").strip()
        desc = " ".join(str(item.get("description") or "").split())
        try:
            day = datetime.strptime(raw, "%d-%b-%Y").date()
        except ValueError:
            continue
        muhurat = desc.endswith("*") or bool(item.get("evening_session"))
        rows.append({"date": day.isoformat(), "description": desc.rstrip("*").strip(),
                     "special_session": "muhurat" if muhurat else "",
                     "source": f"nseindia.com/api/holiday-master?type=trading (CM), fetched {fetched_on.isoformat()}"})
    return sorted({r["date"]: r for r in rows}.values(), key=lambda r: r["date"])


CIRCULAR = "https://nsearchives.nseindia.com/content/circulars/{}.pdf"
_LINE = re.compile(r"^\s*(\d{1,2})\s+([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})\s+([A-Z][a-z]+day)\s+(\S.*?)\s*$", re.M)


def parse_circular(text: str) -> list[dict]:
    """The holidays of NSE's yearly cash-market circular (`pdftotext -layout`) as rows of COLUMNS.

    Raises ValueError for any other circular (the F&O segment's has the same table), a weekday that is not its date's, or
    a table with a line missing: a misread day would be a closed market the site calls open.
    """
    flat = " ".join(text.split())
    year = re.search(r"Trading holidays for the calendar year (\d{4})", flat)
    ref = re.search(r"Download Ref No: *(NSE/CMTR/\d+) +Date: *([A-Z][a-z]+ \d{1,2}, \d{4})", flat)
    if not year or not ref or "CAPITAL MARKET SEGMENT" not in flat:
        raise ValueError("not NSE's cash-market circular of a year's trading holidays")
    rows, runs, expected = [], 0, 1
    for no, month, day, yr, weekday, desc in _LINE.findall(text):
        d = datetime.strptime(f"{month} {day} {yr}", "%B %d %Y").date()
        if d.strftime("%A") != weekday or yr != year[1]:
            raise ValueError(f"the circular calls {d.isoformat()} a {weekday} of {year[1]}")
        if int(no) == 1:
            runs, expected = runs + 1, 1
        if int(no) != expected:
            raise ValueError(f"line {expected} of the circular's table {runs} was not read")
        expected += 1
        desc = " ".join(desc.split())
        rows.append({"date": d.isoformat(), "description": desc.rstrip("*").strip(),
                     "special_session": "muhurat" if desc.endswith("*") else "",
                     "source": f"NSE circular {ref[1]}, {ref[2]}"})
    if runs != 2 or len({r["date"] for r in rows}) != len(rows) or len(rows) < MIN_PER_YEAR:
        raise ValueError(f"{len(rows)} days in {runs} table(s): NSE lists a weekday table and a weekend one")
    return sorted(rows, key=lambda r: r["date"])


def fetch_circular(ref: str) -> str:
    """The text of circular `ref` ("CMTR78111", or NSE's own "NSE/CMTR/78111")."""
    import subprocess
    import tempfile

    import requests

    from src.core import nse_web

    name = ref.upper().removeprefix("NSE/").replace("/", "")
    if not re.fullmatch(r"CMTR\d+", name):
        raise ValueError(f"{ref!r} is not a cash-market circular (CMTR and its number)")
    r = nse_web.archive_get(CIRCULAR.format(name), requests.get, lambda body: body.startswith(b"%PDF"),
                            headers=nse_web.headers("https://www.nseindia.com", HOME_PATH), timeout=60)
    r.raise_for_status()
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(r.content)
        f.flush()
        return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, check=True).stdout


def merge(old: list[dict], new: list[dict], today: date) -> tuple[list[dict], list[str]]:
    """The file after taking NSE's list in, and a line per change."""
    if not new:
        raise ValueError("NSE returned no holidays")
    by_old = {r["date"]: r for r in old}
    by_new = {r["date"]: r for r in new}
    per_year: dict[int, int] = {}
    for d in by_new:
        per_year[int(d[:4])] = per_year.get(int(d[:4]), 0) + 1
    out, changes = dict(by_old), []
    for d, r in by_new.items():
        if date.fromisoformat(d) < today and d in by_old:
            continue                                   # the past is evidence: never rewritten
        before = by_old.get(d)
        if before is None:
            changes.append(f"added {d} {r['description']}" + (" (Muhurat session)" if r["special_session"] else ""))
            out[d] = r
        elif (before["description"], before["special_session"]) != (r["description"], r["special_session"]):
            changes.append(f"changed {d}: {before['description']!r} -> {r['description']!r}")
            out[d] = r
    for d, r in by_old.items():
        year = int(d[:4])
        if d not in by_new and date.fromisoformat(d) >= today and per_year.get(year, 0) >= MIN_PER_YEAR:
            changes.append(f"removed {d} {r['description']} (no longer on NSE's {year} list)")
            del out[d]
    return sorted(out.values(), key=lambda r: r["date"]), changes


def coverage_warnings(rows: list[dict], today: date) -> list[str]:
    """Years the site needs that the list does not cover."""
    years = {int(r["date"][:4]) for r in rows}
    out = []
    if today.year not in years:
        out.append(f"NSE's holiday list does not cover {today.year}")
    if (today.month, today.day) >= NEXT_YEAR_FROM and today.year + 1 not in years:
        out.append(f"NSE's holiday list does not cover {today.year + 1} yet (NSE usually posts it in December)")
    return out


def read(path: Path = OUT) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return [{k: (r.get(k) or "") for k in COLUMNS} for r in csv.DictReader(f)]


def write(rows: list[dict], path: Path = OUT) -> None:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")


def fetch() -> dict:
    from src.core import nse_web

    r, _ = nse_web.get(API_PATH, page=HOME_PATH, params={"type": "trading"})
    r.raise_for_status()
    return r.json()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--circular", metavar="REF", help="NSE's yearly circular, such as CMTR78111, in place of its API")
    args = ap.parse_args(argv)
    today = ist_today()
    new = parse_circular(fetch_circular(args.circular)) if args.circular else parse(fetch(), today)
    rows, changes = merge(read(), new, today)
    years = sorted({r["date"][:4] for r in new})
    print(f"NSE holiday list: {len(new)} days for {', '.join(years)}; {len(changes)} change(s)")
    for c in changes:
        print(f"  {c}")
    if changes and not args.dry_run:
        write(rows)
        print(f"-> {OUT}")
    for w in coverage_warnings(rows, today):
        print(f"::warning::{w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
