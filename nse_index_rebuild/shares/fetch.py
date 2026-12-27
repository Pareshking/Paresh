"""Download the raw share-count files (S335) into WORK/src; run by hand, about 4 hours, resumes where it stopped.

    python nse_index_rebuild/shares/fetch.py WORK lists|filings IDS.txt|month_files|yearly NAMES.json

lists        NSE shareholding filings filed in each month from Jan 2016 (record number, promoter and public %)
filings      the summary table of each record number in IDS.txt: promoter, public, total shares
month_files  NSE's PR zip of each month's last session: MCAP (Feb 2024 on), Ix (Jan to Oct 2010)
yearly       the yearly capital table of each {ticker: [page names]} in NAMES.json
NSE's all-company market cap workbooks (31 Jan 2019 to 28 Mar 2024) are saved by hand from
nseindia.com, Regulations, NSE Market Capitalisation All Companies, into WORK/src/nse.
Stops at a refusal (403/429) instead of working round it.
"""
from __future__ import annotations

import calendar
import html
import io
import json
import re
import sys
import time
import zipfile
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.core.http_headers import NSE  # noqa: E402

BASE = "https://www.nseindia.in"
PAGE = BASE + "/companies-listing/corporate-filings-shareholding-pattern"
PR = "https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR{:%d%m%y}.zip"
YEARLY = "https://www.goodreturns.in/company/{}/capital-structure.html"
YEAR_ROW = r"(\d{4}) - (\d{4})\|([^|]*)" + r"\|([\d,.]*)" * 5


def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({**NSE, "Referer": PAGE})
    s.get(PAGE, timeout=30)
    return s


def get(s: requests.Session, url: str, **kw):
    for wait in (5, 20, 60, None):
        r = s.get(url, timeout=90, **kw)
        if r.status_code in (403, 429) and wait is None:
            raise SystemExit(f"refused: {url}")
        if r.status_code not in (403, 429, 500, 502, 503):
            return r
        time.sleep(wait or 0)
    return r


def lists(out: Path) -> None:
    s, today = session(), date.today()
    for y in range(2016, today.year + 1):
        for m in range(1, 13):
            f = out / "shp" / f"{y}{m:02d}.json"
            if (y, m) > (today.year, today.month) or f.exists():
                continue
            r = get(s, BASE + "/api/corporate-share-holdings-master", params={
                "index": "equities", "from_date": f"01-{m:02d}-{y}",
                "to_date": f"{calendar.monthrange(y, m)[1]}-{m:02d}-{y}"})
            f.write_text(json.dumps(r.json()))
            time.sleep(3)


def filings(out: Path, ids: str) -> None:
    s = session()
    for i in Path(ids).read_text().split():
        f = out / "det" / f"{i}.json"
        if not f.exists():
            r = get(s, BASE + "/api/corporate-share-holdings-equities", params={"ndsId": i, "index": "summary"})
            f.write_text(json.dumps(r.json()))
            time.sleep(.8)


def month_files(out: Path) -> None:
    s, today = session(), date.today()
    months = [(2010, m) for m in range(1, 11)] + [(y, m) for y in range(2024, today.year + 1) for m in range(1, 13)]
    for y, m in months:
        want, sub = ("ix", "ix") if y == 2010 else ("mcap", "pr")
        day = date(y, m, calendar.monthrange(y, m)[1])
        for back in range(28):
            d = day - timedelta(back)
            f = out / sub / PR.rsplit("/", 1)[1].format(d)
            if f.exists():
                break
            if d >= today or d.weekday() > 4:
                continue
            r = get(s, PR.format(d))
            time.sleep(1)
            if r.content[:2] == b"PK" and any(n.lower().split("/")[-1].startswith(want)
                                             for n in zipfile.ZipFile(io.BytesIO(r.content)).namelist()):
                f.write_bytes(r.content)
                break


def yearly(out: Path, names: str) -> None:
    s = requests.Session()
    s.headers["User-Agent"] = NSE["User-Agent"]
    f = out / "gr" / "cap.jsonl"
    done = {json.loads(x)["c"] for x in f.read_text().splitlines()} if f.exists() else set()
    with f.open("a") as o:
        for ticker, pages in json.loads(Path(names).read_text()).items():
            if ticker in done:
                continue
            rec = {"c": ticker, "s": None, "rows": []}
            for p in pages:
                r = get(s, YEARLY.format(p))
                time.sleep(.5)
                x = re.sub(r"<(script|style).*?</\1>", " ", r.text, flags=re.S)
                rows = re.findall(YEAR_ROW, re.sub(r"[\s|]*\|[\s|]*", "|", html.unescape(re.sub(r"<[^>]+>", "|", x))))
                if r.status_code == 200 and rows:
                    rec.update(s=p, rows=rows)
                    break
            o.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    src = Path(sys.argv[1]) / "src"
    for d in ("shp", "det", "pr", "ix", "gr", "nse"):
        (src / d).mkdir(parents=True, exist_ok=True)
    {"lists": lists, "filings": filings, "month_files": month_files, "yearly": yearly}[sys.argv[2]](src, *sys.argv[3:])
