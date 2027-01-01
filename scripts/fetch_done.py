#!/usr/bin/env python3
"""Is there anything left for this run to fetch? (S316; owner, 23 Dec 2026: "But if we already have latest data, why it does download again?")

The catch-up looks before it fetches (scripts/screener_catchup.py); GitHub's own slots did not. Since the outside clock
(S307) every weeknight fetched Screener twice, about 55 minutes each, and ran the daily sync two or three times. The job
`look` of screener_sync.yml and daily_sync.yml asks this first, and the fetch is skipped only on a clear "no".

  screener  nothing is left when the published store holds the newest settled session, the walk behind it was not cut
            short, a Screener sync has succeeded since that session settled, and every stock of a ranked list has recent
            closes in it. A newcomer that is only in the wide price band waits for the next night's walk: nothing ranks it
            (new names came on 4 of 6 clock nights in December, on a ranked list on 3 nights in six weeks).
  daily     nothing is left when the store holds that session, a daily sync that started after the store and NSE's closes
            were published has succeeded, and no dated file it writes is behind (scripts/data_catchup.check). NSE's closes
            count because the ranking is made on them too: the month's lock publishes them anew after the night's ranking,
            and the app then refuses that ranking and works it out for every first visitor (1 Jan 2027: 26 to 40 s, S419).

It always runs: a run a person, the catch-up or the clock started, or started again; the Screener sync's Saturday and Sunday
slots (they repair what a weeknight left behind, S316's note); when the newest session is one of the last MONTH_END of its
month (the repeats of 29 and 30 Dec 2026 still brought changes to the lists the month-end ranks on); and when anything here
cannot be told. The weekly deep check needs no look: the night's first walk makes it when it is due.

A run that stops says so, with the session it found, in its summary. It ends green, so what chains on it is started as
before and looks for itself. Who reads such a run: the catch-up takes it as a success, which it is (it stops only after one);
the watchdog as a slot that fired; the alert scan reads past it (alert_green_scan.stopped), as it has no warning to judge by.

Usage:
  fetch_done.py --job screener|daily --repo OWNER/NAME --published FOLDER [--event schedule] [--attempt 1]
Prints the reason, and "run=yes" or "run=no" (to $GITHUB_OUTPUT too). It starts nothing and writes no data file.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.loaders.nse_calendar import sessions_left  # noqa: E402

WORKFLOW = {"screener": "screener_sync.yml", "daily": "daily_sync.yml"}
LOOKS = ("schedule", "workflow_run")     # the runs nobody asked for; any other event is somebody's wish
STORE = "screener_prices.parquet"        # the published store, by its name on the release
RANKED_ON = (STORE, "nse_closes.parquet")   # what the stored ranking is made on: published anew, it is made again (S419)
SLOT = time(13, 7)                       # screener_sync.yml's cron, UTC: which day's slot a late run belongs to
MONTH_END = 3
RANKED = ("ind_niftytotalmarket_list.csv", "ind_nifty1000_list.csv", "ind_nanocap_list.csv")
RECENT = 5                               # sessions: a ranked stock without a close for longer has to be fetched


def slot_day(now: datetime) -> date:
    """The day whose slot a run that starts now belongs to: GitHub starts Friday's as late as Saturday morning."""
    at = now.astimezone(UTC)
    return at.date() if at.time() >= SLOT else at.date() - timedelta(days=1)


def _always(target: date | None) -> str:
    if target is None:
        return "cannot tell which session is due"
    left = sessions_left(target)
    return f"{target} is one of the last {MONTH_END} sessions of its month: the lists may still change" if left < MONTH_END else ""


def screener_left(now: datetime, target: date | None, store_last: date | None, cut_short: date | None,
                  success: datetime | None, missing: list[str], ranked: int = 0,
                  early: datetime | None = None) -> tuple[bool, str]:
    """(fetch?, why). `success`: when the newest successful Screener sync started. `missing`: ranked stocks to fetch, of
    the `ranked` on the lists. `early`: when the store's session was settled before 22:30 IST, if it was (S413)."""
    from screener_catchup import settled_at
    if always := _always(target):
        return True, always
    if slot_day(now).weekday() >= 5:
        return True, f"the weekend pass (the slot of {slot_day(now):%a %d %b}): it repairs what a weeknight left behind"
    if store_last is None or store_last < target:
        return True, f"the store ends {store_last or 'nowhere'}; {target} is due"
    if cut_short == target:
        return True, f"Screener stopped the walk for {target} partway (S311)"
    if success is None or success < settled_at(target, early):
        return True, f"no Screener sync that started after {target} settled has succeeded"
    if missing:
        return True, f"{len(missing)} stock(s) of a ranked list without recent closes: {', '.join(missing[:8])}"
    return False, (f"session {target} is in the published store, {ranked:,} of {ranked:,} ranked stocks have recent closes, and "
                   f"the walk of {success:%d %b %H:%M} UTC was complete: nothing to fetch again")


def daily_left(target: date | None, store_last: date | None, published: datetime | None, success: datetime | None,
               behind: list[str], files: int = 0) -> tuple[bool, str]:
    """(run?, why). `published`: when the store was; `success`: when the newest successful daily sync started. `behind`:
    its files that are, of the `files` with a date."""
    if always := _always(target):
        return True, always
    if store_last is None or store_last < target:
        return True, f"the store ends {store_last or 'nowhere'}; this run works from NSE's closes"
    if published is None or success is None or success < published:
        return True, "no daily sync has succeeded since the store was published, or NSE's closes were (S419)"
    if behind:
        return True, f"behind: {', '.join(behind)}"
    return False, (f"session {target} is in the store, the daily sync of {success:%d %b %H:%M} UTC ranked it, and none of its "
                   f"{files} dated files is behind: nothing to do again")


def ranked_missing(store: Path, lists: Path) -> tuple[list[str], int]:
    """(the stocks of a ranked list that the store lacks, or has no close for in its last RECENT sessions; how many stocks
    those lists hold)."""
    import pandas as pd
    import pyarrow.parquet as pq
    want: set[str] = set()
    for name in RANKED:
        want |= {str(s).strip().upper() for s in pd.read_csv(lists / name)["Symbol"].dropna()}
    want = {s for s in want if s and not s.startswith("DUMMY")}     # as sync_screener._tradable_universe_symbols
    # The file names a column by its pair, "('ITC', 'Close')"; only the wanted closes are read.
    close = {ast.literal_eval(n)[0]: n for n in pq.read_schema(store).names if n.endswith("'Close')")}
    table = pq.read_table(store, columns=[close[s] for s in want if s in close])
    rows = table.slice(max(0, table.num_rows - RECENT))
    fresh = {s for s in want if s in close and any(v is not None and v == v for v in rows[close[s]].to_pylist())}
    return sorted(want - fresh), len(want)


# --- GitHub (read only) ----------------------------------------------------------------------------------------

def _read(path: str) -> dict:
    from alert_green_scan import _gh
    return json.loads(_gh("api", path))


def last_success(repo: str, workflow: str) -> datetime | None:
    """When the newest successful run of `workflow` started. A run that was skipped counts: it was skipped because one
    before it had done the work, so the work is at least as new as its own rule asked."""
    from src.core.market_time import parse_instant
    rows = _read(f"repos/{repo}/actions/workflows/{workflow}/runs?status=success&per_page=1").get("workflow_runs", [])
    return parse_instant(rows[0].get("run_started_at") or rows[0].get("created_at")) if rows else None


def published_at(repo: str) -> datetime | None:
    """When the newer of the two files the ranking is made on was published; None when the store is not there."""
    from src.core.market_time import parse_instant
    when = {a["name"]: parse_instant(a["updated_at"])
            for a in _read(f"repos/{repo}/releases/tags/data-latest").get("assets", []) if a["name"] in RANKED_ON}
    return max((t for t in when.values() if t), default=None) if when.get(STORE) else None


def look(job: str, repo: str, store: Path, root: Path = ROOT, now: datetime | None = None) -> tuple[bool, str]:
    from screener_catchup import store_last_session, target_session

    from src.core.market_time import ist_now
    from src.loaders.screener_walk import cut_short_session, settled_early
    now, early = now or ist_now(), settled_early(str(store))
    target = target_session(now, weekdays_if_unknown=True, early=early)
    last, success = store_last_session(str(store)), last_success(repo, WORKFLOW[job])
    if job == "screener":
        missing = ranked_missing(store, root / "data" / "indices") if last else ([], 0)
        return screener_left(now, target, last, cut_short_session(str(store)), success, *missing, early=early)
    import data_catchup as dc

    from src.core import datasets as ds
    found = [f for d in ds.DATASETS if d.writer == WORKFLOW[job] and (f := dc.check(d, root, target, now.date())) is not None]
    return daily_left(target, last, published_at(repo), success, [f.dataset.file for f in found if f.behind], len(found))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--job", required=True, choices=sorted(WORKFLOW))
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    ap.add_argument("--published", type=Path, required=True, help="the folder the published store was downloaded to")
    ap.add_argument("--event", default="schedule")
    ap.add_argument("--attempt", type=int, default=1)
    a = ap.parse_args(argv)
    if a.event not in LOOKS or a.attempt > 1:
        run, why = True, "somebody asked for this run"
    else:
        try:
            run, why = look(a.job, a.repo, a.published / STORE)
        except Exception as exc:  # noqa: BLE001  (a look that fails must never cost a night its fetch)
            run, why = True, f"could not tell ({type(exc).__name__}: {exc})"
    said = f"{'Runs' if run else 'Stopped'}: {why}"
    print(f"::notice::{said}")
    for name, text in (("GITHUB_OUTPUT", f"run={'yes' if run else 'no'}\n"), ("GITHUB_STEP_SUMMARY", said + "\n")):
        if path := os.environ.get(name):
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(text)
    print(f"run={'yes' if run else 'no'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
