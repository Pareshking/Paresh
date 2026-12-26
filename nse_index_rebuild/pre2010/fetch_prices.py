"""NSE's daily price files from its first day (3 Nov 1994) to the end of 2007, one zip a session (S331).

    python nse_index_rebuild/pre2010/fetch_prices.py --out data_cache/nse_1994_2007

About ten minutes for 3,290 files; run again to fill what failed. A day with no file is a weekend or holiday (404). The prices are
as traded: no split or bonus is taken out, and NSE's own action list is nearly empty before mid-2005 (falls_to_explain.csv).
6 Sep 1995 is an empty file on NSE's server. From 2008 the raw pack on the release holds the same rows.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.core.http_headers import NSE  # noqa: E402

URL = "https://nsearchives.nseindia.com/content/historical/EQUITIES/{y}/{m}/cm{d:02d}{m}{y}bhav.csv.zip"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def url(day: date) -> str:
    return URL.format(y=day.year, m=MONTHS[day.month - 1], d=day.day)


def fetch(day: date, out: Path, tries: int = 4) -> str:
    done, none, tmp = out / f"{day:%Y%m%d}.zip", out / f"{day:%Y%m%d}.404", out / f"{day:%Y%m%d}.tmp"
    if done.exists() or none.exists():
        return "held"
    headers = [a for k, v in NSE.items() for a in ("-H", f"{k}: {v}")]
    for n in range(tries):
        r = subprocess.run(["curl", "-s", "-m", "60", *headers, "-o", str(tmp), "-w", "%{http_code}", url(day)],
                           capture_output=True, text=True)
        if r.stdout == "200" and zipfile.is_zipfile(tmp):
            tmp.rename(done)
            return "fetched"
        if r.stdout == "404":
            tmp.unlink(missing_ok=True)
            none.touch()
            return "no session"
        time.sleep(3 * (n + 1))
    print("failed", day, r.stdout, flush=True)
    return "failed"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--start", type=date.fromisoformat, default=date(1994, 11, 3))
    ap.add_argument("--end", type=date.fromisoformat, default=date(2007, 12, 31))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    days = [a.start + timedelta(i) for i in range((a.end - a.start).days + 1)]
    with ThreadPoolExecutor(4) as ex:
        print(dict(Counter(ex.map(lambda d: fetch(d, a.out), days))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
