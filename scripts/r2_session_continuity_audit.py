"""R2 operational continuity checks for an observed session dataset.

The check is intentionally source-agnostic: it verifies the published dataset's
own ordered session evidence without inventing exchange holidays or calendar
sessions.

Continuity is read from the gaps between sessions (S264 C12-013: until 3 Dec
2026 it read none, and an empty dataset passed). A gap is the calendar days from
one session to the next; more than MAX_GAP_DAYS is a hole, not a holiday. A hole
within DAILY_WINDOW_DAYS of the last session fails. Older holes are counted and
reported, not failed: the release of 1 Dec 2026 (screener_prices.parquet) has 34,
all from 23 Sep 2016 to 7 Jun 2024, the longest 12 to 20 Jan 2024 (8 days). The
stretch since the last hole is reported as first_daily_date, as
r2_screener_history.describe_store does.

Not seen: a missing session inside a gap of 5 days or fewer. Screener's weekly
stretch (Oct 2024 to Sep 2025, docs/DATA_CATALOGUE.md) shows here as Monday and
Friday sessions, 3 and 4 days apart, and passes.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

# A long weekend plus a holiday (the same 5 days as r2_screener_history.describe_store).
MAX_GAP_DAYS = 5
# The last year of sessions must be daily: the 12-month momentum lookback reads all of it.
DAILY_WINDOW_DAYS = 365


def audit_sessions(path: Path) -> dict[str, object]:
    frame = pd.read_parquet(path)
    required = {"date", "market", "is_session"}
    missing = required - set(frame.columns)
    if missing:
        raise RuntimeError(f"missing required columns: {sorted(missing)}")
    dates = pd.to_datetime(frame["date"], errors="raise").dt.normalize()
    if dates.isna().any():
        raise RuntimeError("session dates contain null values")
    if not dates.is_unique:
        raise RuntimeError("session dates are duplicated")
    if not dates.is_monotonic_increasing:
        raise RuntimeError("session dates are not monotonic increasing")
    if not frame["is_session"].eq(True).all():
        raise RuntimeError("observed session dataset contains non-session rows")
    if not frame["market"].eq("NSE").all():
        raise RuntimeError("observed session dataset contains non-NSE rows")
    if frame.empty:
        raise RuntimeError("observed session dataset has no sessions")
    days = dates.diff().dt.days.iloc[1:].astype(int).to_numpy()
    holes = [(dates.iloc[i], dates.iloc[i + 1], int(d)) for i, d in enumerate(days) if d > MAX_GAP_DAYS]
    window_start = dates.iloc[-1] - pd.Timedelta(days=DAILY_WINDOW_DAYS)
    recent = [h for h in holes if h[1] >= window_start]
    if recent:
        listed = ", ".join(f"{a.date()} to {b.date()} ({d} days)" for a, b, d in recent[:5])
        raise RuntimeError(
            f"sessions have {len(recent)} gap(s) over {MAX_GAP_DAYS} days within {DAILY_WINDOW_DAYS} days of the "
            f"last session ({dates.iloc[-1].date()}): {listed}")
    first_daily = holes[-1][1] if holes else dates.iloc[0]
    longest = max(holes, key=lambda h: h[2]) if holes else None
    return {
        "status": "PASS",
        "rows": len(frame),
        "first_date": str(dates.iloc[0].date()),
        "last_date": str(dates.iloc[-1].date()),
        "unique_dates": int(dates.nunique()),
        "gaps_over_max": len(holes),
        "longest_gap": {"from": str(longest[0].date()), "to": str(longest[1].date()), "days": longest[2]}
        if longest else None,
        "first_daily_date": str(first_daily.date()),
        "daily_dates": int((dates >= first_daily).sum()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit_sessions(args.dataset)
    print(json.dumps(result, sort_keys=True) if args.json else
          f"R2_SESSION_CONTINUITY=PASS rows={result['rows']} "
          f"range={result['first_date']}..{result['last_date']} "
          f"daily_since={result['first_daily_date']} gaps_over_{MAX_GAP_DAYS}d={result['gaps_over_max']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
