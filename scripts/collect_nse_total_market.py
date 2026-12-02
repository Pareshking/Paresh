#!/usr/bin/env python3
"""Nifty Total Market's daily close from NSE's own archive, from its first session (Breadth, 21 Nov 2026).

    python scripts/collect_nse_total_market.py

NSE publishes every index's close for each session in
https://nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv; Nifty Total Market first appears
in late 2021. Breadth measures "ahead of the market over a year" against it (owner, 21 Nov 2026: "Yes" to Total
Market with the shorter history), which needs every session, not the weekly rows data/benchmark_indices.csv holds
before 2025.

Writes data/nse_total_market.csv (date, close), adding only sessions it does not have. Refuses to write (exit 1)
when a close disagrees with data/benchmark_indices.csv by more than 0.05% on a date both hold.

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
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402

OUT = ROOT / "data" / "nse_total_market.csv"
URL = "https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv"
FIRST = date(2021, 10, 1)
TOLERANCE = 0.0005
# NSE's own index history: its weekend rows are NSE's special sessions (Muhurat, budget-day Saturdays, the
# 2024 drills), which a weekday calendar never asks for (S163, 24 Nov 2026: 7 missing, 12 Nov 2023 to 8 Nov 2026).
HISTORY = ROOT / "data" / "nse_indices_history.parquet"


def sessions_to_try(first: date, last: date, history: Path = HISTORY) -> list[pd.Timestamp]:
    """Every weekday from `first` to `last`, and every weekend day NSE's index history holds a session on."""
    days = set(pd.bdate_range(first, last))
    try:
        held = pd.to_datetime(pd.read_parquet(history, columns=["date"])["date"]).dt.normalize()
    except (OSError, ValueError, KeyError):
        held = pd.Series([], dtype="datetime64[ns]")
    days |= {d for d in held.unique() if d.day_of_week >= 5 and pd.Timestamp(first) <= d <= pd.Timestamp(last)}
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
    rows = []
    for d in sessions_to_try(FIRST, date.today()):
        if d.date() in have:
            continue
        r = requests.get(URL.format(d=d), headers=NSE_HEADERS, timeout=30)
        time.sleep(0.3)
        if r.status_code != 200 or len(r.content) < 1000:
            continue                                   # a holiday or not yet published
        got = parse(r.content, d)
        if got:
            rows.append({"date": got[0], "close": got[1]})
    if not rows and not drop:
        print("No new session; nothing written.")
        return 0
    frame = (pd.concat([kept, pd.DataFrame(rows)]).assign(date=lambda f: pd.to_datetime(f["date"]))
             .drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True))
    bad = check(frame)
    if bad:
        print("::error::Nifty Total Market disagrees with benchmark_indices.csv; nothing written:\n  " + "\n  ".join(bad[:10]))
        return 1
    frame.assign(date=frame["date"].dt.strftime("%Y-%m-%d")).to_csv(OUT, index=False)
    print(f"Wrote {OUT.name}: {len(frame)} sessions, {frame['date'].min():%d %b %Y} to {frame['date'].max():%d %b %Y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
