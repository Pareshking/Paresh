"""Download NSE's classic daily bhavcopy (cmDDMONYYYYbhav.csv) for days before 2010.

    python scripts/fetch_nse_bhavcopy.py --since 2008-01-01 --until 2009-12-31 --out bhav_pre2010

NSE's daily bundles (nse_collect) begin on 4 Jan 2010. A ranking on 1 Jan 2010
needs a year of history before it (owner, 2026-10-02), and NSE's archive
still serves the classic bhavcopy for those years: one zip per session, prices
for every security. One request per weekday, --delay seconds apart; a
weekday with no file (404) is a holiday. A refusal is 401, 403, 429, or a 200
answer that is not a zip (an HTML block page; it was counted as a holiday,
S264 C11-016). Three refusals in a row stop the run, and a stopped run exits 1.
The holidays NSE's own list (data/reference/nse/holidays.csv) does not name
are printed, for a reader to check.
The files are then published like the mirror's: import_nse_history.py --prices
--mirror <out>.
"""

from __future__ import annotations

import argparse
import io
import sys
import time
import zipfile
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402
from src.loaders.nse_backfill import CM_URL  # noqa: E402

# The archive ignores the Referer: .com, .in and none all served cm31DEC2009 (18 Nov 2026).
HEADERS = NSE_HEADERS


def url(day: date) -> str:
    return CM_URL.format(yyyy=day.year, MON=day.strftime("%b").upper(),
                         DDMONYYYY=day.strftime("%d%b%Y").upper())


def fetch(day: date, session: requests.Session) -> bytes | None:
    """The day's CSV, None when NSE has no file (a holiday). Raises on a refusal."""
    r = nse_web.archive_get(url(day), session.get, nse_web.is_zip, headers=HEADERS, timeout=60)
    if r.status_code == 404:
        return None
    if r.status_code in (401, 403, 429):
        raise PermissionError(f"HTTP {r.status_code}")
    if r.status_code == 200 and r.content[:2] != b"PK":
        raise PermissionError(f"HTTP 200 but not a zip ({len(r.content)} bytes: {r.content[:40]!r})")
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        return z.read(z.namelist()[0])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", type=date.fromisoformat, required=True)
    ap.add_argument("--until", type=date.fromisoformat, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--delay", type=float, default=2.0)
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    got, holidays, refused, stopped = 0, [], 0, False
    # Weekdays, and the weekend sessions NSE announced (Muhurat, Budget days):
    # data/reference/nse/special_sessions.csv (17 Oct 2009, a Muhurat Saturday).
    from src.loaders import nse_calendar

    special = set(nse_calendar.announced_sessions())
    day = args.since
    while day <= args.until:
        if day.weekday() < 5 or day in special:
            target = args.out / f"cm{day.strftime('%d%b%Y').upper()}bhav.csv"
            if not target.exists():
                try:
                    body = fetch(day, session)
                    refused = 0
                except PermissionError as exc:
                    refused += 1
                    print(f"  {day}: refused ({exc})")
                    if refused >= 3:
                        print("::error::NSE refused three times in a row; stopping")
                        stopped = True
                        break
                    time.sleep(30)
                    continue
                if body is None:
                    holidays.append(day)
                else:
                    target.write_bytes(body)
                    got += 1
                time.sleep(args.delay)
        day += timedelta(days=1)
    print(f"BHAVCOPY fetched={got} holidays={len(holidays)} "
          f"files={len(list(args.out.glob('cm*bhav.csv')))} last={day - timedelta(days=1)}")
    unnamed = [d for d in holidays if not nse_calendar.not_a_session(d)]
    if unnamed:
        covered = [y for y in sorted({d.year for d in unnamed}) if nse_calendar.covers(y)]
        print(f"{len(unnamed)} day(s) with no file that NSE's holiday list does not name (the list covers "
              f"{', '.join(map(str, covered)) or 'none of these years'}): "
              + ", ".join(str(d) for d in unnamed[:20]) + (" ..." if len(unnamed) > 20 else ""))
    # A run that stopped on refusals did not reach --until, whatever it fetched before (S264 C11-016).
    return 1 if stopped or (refused and not got) else 0


if __name__ == "__main__":
    sys.exit(main())
