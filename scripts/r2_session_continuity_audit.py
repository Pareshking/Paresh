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

The gaps alone do not see a missing session inside a gap of 5 days or fewer, so
the last year is also read session by session against NSE's calendar
(`calendar_sessions`, S289 item 59; owner, 7 Dec 2026: "standard practice"):
zipline-style data checks hold a dataset to its exchange's calendar, every
session listed, none on a day the exchange was shut. A year NSE's holiday list
does not cover is checked only for days NSE cannot have traded (weekends, fixed
holidays) and named in the output: the list on file holds 2025 (NSE's circular of
13 Dec 2024, added 11 Dec 2026, S293) and 2026. The release
of 4 Dec 2026 holds all 229 sessions NSE's list gives from 1 Jan to 4 Dec 2026,
no day NSE was shut, and 4 to 31 Dec 2025 passes on weekends and fixed holidays.
Screener's weekly stretch (Oct 2024 to Sep 2025, docs/DATA_CATALOGUE.md) is older
than the year, as is every hole the gaps report.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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


def calendar_sessions(path: Path, calendar=None) -> dict[str, object]:
    """Hold the last DAILY_WINDOW_DAYS of sessions (from the first held date at the earliest) to NSE's calendar:
    every session it lists is held, and no held day is one NSE cannot have traded. `calendar` is
    src.loaders.nse_calendar or a stand-in with the same `covers`, `sessions` and `not_a_session`."""
    if calendar is None:
        from src.loaders import nse_calendar as calendar
    dates = pd.DatetimeIndex(pd.to_datetime(pd.read_parquet(path)["date"], errors="raise")).normalize()
    if dates.empty:
        raise RuntimeError("observed session dataset has no sessions")
    last = dates.max()
    start = max(dates.min(), last - pd.Timedelta(days=DAILY_WINDOW_DAYS))
    held = set(dates[dates >= start])
    unlisted = [y for y in range(start.year, last.year + 1) if not calendar.covers(y)]
    expected = [pd.Timestamp(d).normalize() for d in calendar.sessions(start, last)]
    expected = [d for d in expected if d.year not in unlisted]
    missing = sorted(set(expected) - held)
    shut = sorted((d, calendar.not_a_session(d)) for d in held if calendar.not_a_session(d))
    problems = []
    if missing:
        problems.append(f"{len(missing)} session(s) NSE's calendar lists are not held: "
                        + ", ".join(str(d.date()) for d in missing[:10]))
    if shut:
        problems.append(f"{len(shut)} held day(s) NSE cannot have traded: "
                        + ", ".join(f"{d.date()} ({why})" for d, why in shut[:10]))
    if problems:
        raise RuntimeError(f"sessions from {start.date()} to {last.date()} against NSE's calendar: "
                           + "; ".join(problems))
    return {"calendar_from": str(start.date()), "calendar_sessions": len(expected),
            "calendar_years_unlisted": unlisted}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit_sessions(args.dataset)
    result |= calendar_sessions(args.dataset)
    print(json.dumps(result, sort_keys=True) if args.json else
          f"R2_SESSION_CONTINUITY=PASS rows={result['rows']} "
          f"range={result['first_date']}..{result['last_date']} "
          f"daily_since={result['first_daily_date']} gaps_over_{MAX_GAP_DAYS}d={result['gaps_over_max']} "
          f"calendar_from={result['calendar_from']} calendar_sessions={result['calendar_sessions']} "
          f"years_without_nse_list={','.join(map(str, result['calendar_years_unlisted'])) or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
