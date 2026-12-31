#!/usr/bin/env python3
"""The days each company's results came, thirteen months back: data/results_days.csv (S389, rows 17 and 19; what it is and who reads it:
src/loaders/results_days.py).

    python scripts/collect_results_days.py             # in "Results calendar", after that job's own file is committed

The exchange is asked for the year before once, a month at a time (about 12 requests, on the first night, or again if the file was lost or has a hole);
after that the night's own calendar carries the file on and nothing is asked. Every month must answer, else nothing is written and the next night tries again.
"""
from __future__ import annotations

import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import collect_results_calendar as crc  # noqa: E402
from src.core.market_time import ist_today  # noqa: E402

OUT = ROOT / "data" / "results_days.csv"
BACK, STEP = 400, 30            # days kept, days asked for at once
LEAST_MONTH, LEAST_YEAR = 3, 6_000      # results meetings in the quietest month; in a year, about 2,300 companies report four times
HOLE = 45                       # the calendar holds 60 days: a file that ends longer ago than this has missed some


def held_days(d: pd.DataFrame) -> pd.DataFrame:
    d = d[(d["results"].astype(int) == 1) & (d["source"] == "held")]
    return d[["symbol", "date"]].drop_duplicates()


def year_back(today: date, get=None, wait: float = 3.0) -> pd.DataFrame | None:
    """Every results meeting of the last BACK days, a month at a time; None when a month did not answer or held next to nothing."""
    if get is None:
        s = crc.session()
        get = lambda a, b: crc._get_json(s, crc._url(s, crc.HELD_PATH), {"index": "equities", "from_date": f"{a:%d-%m-%Y}", "to_date": f"{b:%d-%m-%Y}"})  # noqa: E731
    parts, a = [], today - timedelta(days=BACK)
    while a <= today:
        b = min(a + timedelta(days=STEP - 1), today)
        try:
            got = held_days(crc.normalise([], get(a, b)))
        except crc.CalendarError as exc:
            print(f"::warning::results days: {a:%d %b %Y} to {b:%d %b %Y} did not answer ({exc}); asked for again tomorrow")
            return None
        got = got[got["date"].between(a.isoformat(), b.isoformat())]
        if len(got) < LEAST_MONTH and (b - a).days > 20:
            print(f"::warning::results days: only {len(got)} meetings from {a:%d %b %Y} to {b:%d %b %Y}; asked for again tomorrow")
            return None
        print(f"{a:%d %b %Y} to {b:%d %b %Y}: {len(got)} results meetings")
        parts.append(got)
        a = b + timedelta(days=1)
        time.sleep(wait)
    return pd.concat(parts, ignore_index=True).drop_duplicates()


def unpacked(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, keep_default_na=False)
    return d.assign(date=d["days"].str.split()).explode("date").dropna(subset=["date"])[["symbol", "date"]]


def packed(rows: pd.DataFrame, today: date) -> pd.DataFrame:
    rows = rows[rows["date"] >= (today - timedelta(days=BACK)).isoformat()].drop_duplicates().sort_values(["symbol", "date"])
    return rows.groupby("symbol")["date"].agg(" ".join).rename("days").reset_index()


def main() -> int:
    today = ist_today()
    tonight = held_days(pd.read_csv(crc.OUT, keep_default_na=False))
    try:
        rows = unpacked(OUT)
        whole = rows["date"].min() <= (today - timedelta(days=370)).isoformat() and rows["date"].max() >= (today - timedelta(days=HOLE)).isoformat()
    except (OSError, ValueError, KeyError):
        whole = False
    if not whole:
        rows = year_back(today)
        if rows is None:
            return 1
        if len(rows) < LEAST_YEAR:
            print(f"::error::only {len(rows)} results meetings in {BACK} days; nothing is written")
            return 1
    out = packed(pd.concat([rows, tonight]), today)
    out.to_csv(OUT, index=False, lineterminator="\n")
    print(f"results days of {len(out)} companies, {int(out['days'].str.split().str.len().sum())} meetings -> {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
