#!/usr/bin/env python3
"""When GitHub really starts each scheduled workflow, against its cron (S252, 1 Dec 2026).

    python scripts/schedule_delays.py --since 2026-11-01 --until 2026-12-01 [--repo Pareshking/Paresh]

Read-only: lists each workflow's `schedule` runs through `gh api` and maps them, in order, onto the slots its
cron lines (on main) give. GitHub keeps the order of a repository's scheduled runs, so each run belongs to the
earliest slot before it not yet taken, within 18 h. For each cron line it prints the slots, how many never started, the delay (median, 10th and 90th
percentile, worst) and the IST times the runs started. A cron more frequent than its delay (every 4 h, say) cannot
be mapped and is marked "~". Slots before GitHub registered the workflow are not counted; a cron changed in the
window is read as it is on main now.

Read by: whoever reschedules (S252's check a week after the change, docs/archive/S252_SCHEDULE_DELAYS_2026-12-01.md).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone, UTC

IST = timezone(timedelta(hours=5, minutes=30))


def expand(field: str, lo: int, hi: int) -> set[int]:
    """One cron field ("*", "5", "1-5", "*/4", "1,9,17") as the set of values it allows."""
    out: set[int] = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/")
            step = int(s)
        if part == "*":
            a, b = lo, hi
        elif "-" in part:
            a, b = (int(x) for x in part.split("-"))
        else:
            a = b = int(part)
        out.update(range(a, b + 1, step))
    return out


def fires(expr: str, start: datetime, end: datetime) -> list[datetime]:
    """Every time a five-field UTC cron fires in [start, end]. Day-of-month and day-of-week both restricted means
    either matches (cron's rule)."""
    mi, hr, dom, mon, dow = expr.split()
    minutes, hours = sorted(expand(mi, 0, 59)), sorted(expand(hr, 0, 23))
    days, months = expand(dom, 1, 31), expand(mon, 1, 12)
    weekdays = {d % 7 for d in expand(dow, 0, 7)}
    out = []
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    while day <= end:
        d_ok, w_ok = day.day in days, (day.weekday() + 1) % 7 in weekdays
        ok = (d_ok or w_ok) if (dom != "*" and dow != "*") else (d_ok and w_ok)
        if ok and day.month in months:
            out += [t for h in hours for m in minutes if start <= (t := day.replace(hour=h, minute=m)) <= end]
        day += timedelta(days=1)
    return out


MAX_LATE = timedelta(hours=18)   # November's worst start was 14.5 h; a slot older than this when a run came never ran


def assign(slots: list[tuple[datetime, str]], runs: list[datetime]) -> list[tuple[datetime, str, datetime | None]]:
    """Each run takes the earliest unclaimed slot before it, within MAX_LATE (GitHub keeps the order; without the
    window one dropped slot would be claimed by the next run and shift every match after it); unclaimed slots never
    ran."""
    free = sorted(slots)
    out = []
    for created in sorted(runs):
        before = [s for s in free if created - MAX_LATE <= s[0] <= created]
        if before:
            free.remove(before[0])
            out.append((before[0][0], before[0][1], created))
    return sorted(out + [(t, c, None) for t, c in free])


def _q(gaps: list[float], p: float) -> str:
    """The p-th quantile of sorted delays, in hours, or "-"."""
    return f"{gaps[min(len(gaps) - 1, int(p * len(gaps)))]:.1f}" if gaps else "-"


def _gh(path: str) -> dict:
    return json.loads(subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True, timeout=60).stdout)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="Pareshking/Paresh")
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", required=True)
    a = ap.parse_args()
    start = datetime.fromisoformat(a.since).replace(tzinfo=UTC)
    end = datetime.fromisoformat(a.until).replace(tzinfo=UTC)
    names = subprocess.run(["git", "ls-tree", "--name-only", "origin/main", ".github/workflows/"],
                           capture_output=True, text=True, check=True).stdout.split()
    print(f"{'workflow':32} {'cron (UTC)':18} {'IST':>5} {'slots':>5} {'never':>5} {'p10':>5} {'med':>5} {'p90':>5} "
          f"{'worst':>5}  started (IST)")
    for path in names:
        text = subprocess.run(["git", "show", f"origin/main:{path}"], capture_output=True, text=True).stdout
        # Quoted or not: an unquoted `- cron: 17 3 * * *` was skipped without a word (S264 C12-032).
        crons = [c.strip() for c in re.findall(r"""^\s*-\s*cron:\s*['"]?([^'"#\n]+?)['"]?\s*(?:#.*)?$""", text, re.M)]
        if not crons:
            continue
        name = path.rsplit("/", 1)[-1]
        runs, page = [], 1
        while True:
            got = _gh(f"repos/{a.repo}/actions/workflows/{name}/runs?event=schedule&per_page=100&page={page}"
                      f"&created={a.since}..{a.until}")["workflow_runs"]
            runs += [datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) for r in got]
            if len(got) < 100:
                break
            page += 1
        first = datetime.fromisoformat(_gh(f"repos/{a.repo}/actions/workflows/{name}")["created_at"].replace("Z", "+00:00"))
        slots = [(t, c) for c in crons for t in fires(c, max(start, first - timedelta(days=1)), end)]
        rows = [(t, c, r) for t, c, r in assign(slots, runs) if r is not None or t >= first]
        for c in crons:
            mine = [(t, r) for t, cc, r in rows if cc == c and t < end - timedelta(hours=12)]
            gaps = sorted((r - t).total_seconds() / 3600 for t, r in mine if r is not None)
            per_day = len(fires(c, start, start + timedelta(days=7))) / 7
            starts = sorted((r.astimezone(IST)).strftime("%H:%M") for t, r in mine if r is not None)
            m, h = c.split()[:2]
            ist = (datetime(2026, 1, 1, int(h.split(",")[0]), int(m)) + timedelta(hours=5, minutes=30)).strftime(
                "%H:%M") if m.isdigit() and h.split(",")[0].isdigit() else "-"
            flag = "~" if per_day > 2 else ""
            print(f"{name[:32]:32} {c:18} {ist:>5} {len(mine):>5} {sum(r is None for _, r in mine):>5} "
                  f"{_q(gaps, .1):>5} {_q(gaps, .5):>5} {_q(gaps, .9):>5} {(f'{gaps[-1]:.1f}' if gaps else '-'):>5}{flag:1} "
                  f"{(starts[0] + '-' + starts[-1]) if starts else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
