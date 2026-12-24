#!/usr/bin/env python3
"""Nifty Total Market's daily close from NSE's own archive, from its first session (Breadth, 21 Nov 2026).

    python scripts/collect_nse_total_market.py

NSE publishes every index's close for each session in
https://nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv; Nifty Total Market first appears
in late 2021. Breadth measures "ahead of the market over a year" against it (owner, 21 Nov 2026: "Yes" to Total
Market with the shorter history), which needs every session, not the weekly rows data/benchmark_indices.csv holds
before 2025.

Writes data/nse_total_market.csv (date, close), adding only sessions it does not have. It asks only for days NSE can
have traded (src/loaders/nse_calendar.py: not a weekend, a fixed holiday or one of NSE's published holidays; for the
years before NSE's list, 2021-2025, not a weekday that neither NSE's index history nor data/benchmarks.csv holds),
from the index's launch, and every day NSE's index history holds; before S264 C11-007 it asked again every night for
each weekday it had no row for since 1 Oct 2021, holidays and the nine sessions before the launch included (84
requests on 3 Dec 2026, 43 after round 21, none after round 30).

A day whose fetch fails (a timeout, a refused connection, a file that cannot be read) is a warning naming the day,
and the other days are still fetched and written; that day is asked for again on the next run. A missing file or
a short one is not a failure: the day was a holiday or is not published yet.

Exit codes: 0 when every day asked for was answered; 2 when some day failed (the rest written); 1 when it refuses
to write because a close disagrees with data/benchmark_indices.csv by more than 0.05% on a date both hold.

Each file's date is checked against the session it was asked for, with the rule of src/loaders/nse_indices.py
(S168): NSE printed the files for 6, 10 and 11 Apr 2023 month-first, and reading them day-first filed those closes
under 4 Jun, 4 Oct and 4 Nov 2023 (S181, found 21 Nov 2026).

    python scripts/collect_nse_total_market.py --refetch 2023-06-04 2023-10-04 2023-11-04

drops the named dates and fetches every missing session again.
"""
from __future__ import annotations

import io
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # src/ (http_headers), however the script is started
from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402

OUT = ROOT / "data" / "nse_total_market.csv"
URL = "https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv"
# The index's first session in NSE's files (its launch; data/nse_indices_history.parquet starts it the same day):
# the files before it do not list it.
FIRST = date(2021, 10, 14)
TOLERANCE = 0.0005
# NSE's own index history: its weekend rows are NSE's special sessions (Muhurat, budget-day Saturdays, the
# 2024 drills), which a weekday calendar never asks for (S163, 24 Nov 2026: 7 missing, 12 Nov 2023 to 8 Nov 2026).
HISTORY = ROOT / "data" / "nse_indices_history.parquet"
# The Nifty 500's closes from 1999, one row a session from NSE, SS, Kaggle or Screener (build_benchmarks.py).
BENCHMARKS = ROOT / "data" / "benchmarks.csv"


def _dates(read) -> set[pd.Timestamp]:
    try:
        return set(pd.to_datetime(read()["date"]).dt.normalize())
    except (OSError, ValueError, KeyError):
        return set()


def closed_by_record(first: date, last: date, held: set[pd.Timestamp],
                     benchmarks: Path = BENCHMARKS) -> set[pd.Timestamp]:
    """Weekdays NSE's holiday list cannot rule out, because data/reference/nse/holidays.csv does not cover their year
    (it lists 2026's only), that no record holds a session on: inside the span of NSE's index history (`held`),
    neither that history nor data/benchmarks.csv has the day. NSE's archive has no file for such a day, so asking
    again every night only cost a request: 43 a night on 4 Dec 2026, each a 2021-2025 holiday (Diwali, Holi,
    Good Friday, the 2024 election days). A day another source holds (a gap in NSE's history on a real session) is
    still asked for. Empty when either record cannot be read, so nothing is skipped on a guess."""
    from src.loaders.nse_calendar import covers
    bench = _dates(lambda: pd.read_csv(benchmarks, usecols=["date"]))
    if not held or not bench:
        return set()
    start, end = max(pd.Timestamp(first), min(held)), min(pd.Timestamp(last), max(held))
    return {d for d in pd.bdate_range(start, end) if not covers(d.year) and d not in held and d not in bench}


def sessions_to_try(first: date, last: date, history: Path = HISTORY,
                    benchmarks: Path = BENCHMARKS) -> list[pd.Timestamp]:
    """Every weekday from `first` to `last` that NSE can have traded (nse_calendar.not_a_session: not a fixed or a
    published holiday; for a year NSE's list does not cover, not a day no record holds, `closed_by_record`), and
    every day NSE's index history holds a session on, a holiday's Muhurat included."""
    from src.loaders.nse_calendar import not_a_session
    held = _dates(lambda: pd.read_parquet(history, columns=["date"]))
    closed = closed_by_record(first, last, held, benchmarks)
    days = {d for d in pd.bdate_range(first, last) if not not_a_session(d) and d not in closed}
    days |= {d for d in held if pd.Timestamp(first) <= d <= pd.Timestamp(last)}
    return sorted(days)


def parse(raw: bytes, session: pd.Timestamp) -> tuple[pd.Timestamp, float] | None:
    """Nifty Total Market's close from one session's file; None when the file does not list it or is dated
    another day (a stale file served under a new name)."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import nse_indices as ni
    f = pd.read_csv(io.BytesIO(raw))
    f.columns = [c.strip() for c in f.columns]
    row = f[f["Index Name"].astype(str).str.strip().str.lower() == "nifty total market"]
    if row.empty:
        return None
    try:
        d = ni._session_dates(row["Index Date"].astype(str), session).iloc[0]
    except ni.NotAnIndexFile:
        return None
    return d, float(row["Closing Index Value"].iloc[0])


def check(frame: pd.DataFrame) -> list[str]:
    """Dates where our Screener-built file and NSE's archive disagree."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import benchmark_indices as bi
    ours = bi.series(bi.TOTAL_MARKET).dropna()
    nse = frame.set_index("date")["close"]
    both = pd.concat([ours.rename("ours"), nse.rename("nse")], axis=1, join="inner").dropna()
    bad = both[(both["ours"] / both["nse"] - 1).abs() > TOLERANCE]
    return [f"{d:%d %b %Y}: ours {r.ours:,.2f}, NSE {r.nse:,.2f}" for d, r in bad.iterrows()]


def main(argv: list[str] | None = None) -> int:
    import argparse

    import requests
    ap = argparse.ArgumentParser()
    ap.add_argument("--refetch", nargs="*", default=[], help="dates (YYYY-MM-DD) to drop and fetch again")
    args = ap.parse_args(argv)
    kept = pd.read_csv(OUT, parse_dates=["date"]) if OUT.exists() else pd.DataFrame(columns=["date", "close"])
    drop = set(pd.to_datetime(args.refetch))
    if drop:
        kept = kept[~pd.to_datetime(kept["date"]).isin(drop)]
        print(f"Dropped {len(drop)} date(s) to fetch again: {', '.join(f'{d:%d %b %Y}' for d in sorted(drop))}")
    have = set(pd.to_datetime(kept["date"]).dt.date)
    rows, failed = [], []
    for d in sessions_to_try(FIRST, date.today()):
        if d.date() in have:
            continue
        try:
            r = nse_web.archive_get(URL.format(d=d), requests.get, nse_web.has_header(b"Index Name"),
                                    headers=NSE_HEADERS, timeout=30)
            time.sleep(0.3)
            if r.status_code != 200 or len(r.content) < 1000:
                continue                               # a holiday or not yet published
            got = parse(r.content, d)
        except (requests.RequestException, ValueError, KeyError) as exc:
            # One day's failure does not cost the others (S264 C11-007); it is asked for again next run.
            failed.append(d)
            print(f"::warning::Nifty Total Market: {d:%d %b %Y} not fetched ({type(exc).__name__}: {exc}); "
                  "the other days are still fetched.")
            continue
        if got:
            rows.append({"date": got[0], "close": got[1]})
    # Exit 2 only when days failed and nothing was written: the workflow then says "NOT updated", which is true.
    # A run that wrote the other days exits 0; each failed day is its own ::warning:: above, asked for again next run.
    done = 2 if failed and not rows else 0
    if failed:
        print(f"{len(failed)} day(s) failed: {', '.join(f'{d:%d %b %Y}' for d in failed)}.")
    if not rows and not drop:
        print("No new session; nothing written.")
        return done
    frame = (pd.concat([kept, pd.DataFrame(rows)]).assign(date=lambda f: pd.to_datetime(f["date"]))
             .drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True))
    bad = check(frame)
    if bad:
        print("::error::Nifty Total Market disagrees with benchmark_indices.csv; nothing written:\n  " + "\n  ".join(bad[:10]))
        return 1
    frame.assign(date=frame["date"].dt.strftime("%Y-%m-%d")).to_csv(OUT, index=False)
    print(f"Wrote {OUT.name}: {len(frame)} sessions, {frame['date'].min():%d %b %Y} to {frame['date'].max():%d %b %Y}")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
