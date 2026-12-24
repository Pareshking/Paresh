#!/usr/bin/env python3
"""Keep a night with nothing new from becoming a data commit (S310 P1, audit U04-07).

The daily sync runs twice most nights (the run chained after the Screener sync, then the 23:00 IST slot) and the
second finds nothing new, but `sync_official_nse_indices` rewrites `data/indices_sync_meta.json`'s times. That made
a commit holding only those times: 10 of 19 daily-sync commits from 15 to 22 Dec 2026 (e.g. 0667d53). Each commit is
a new revision for the app, which drops every cache, and a new app pack, which drops them again (S304).

Run after `git add -A data/` in the commit step. When the only staged file is the sync metadata, and it differs from
main's copy only in its times, and main's copy was written by a run less than MAX_GAP ago, the file is put back to
main's copy, so the commit step finds nothing to commit. Any other change (a list, a count, an error, a failed
attempt) is committed as before, and so is the first run of a night: the times stay at most MAX_GAP old.

What it gives up: the stamps say when the earlier run fetched, so the committed lists' 24-hour freshness for the
app's readers (indices_loader.INDICES_LOCAL_MAX_AGE_S) counts from that run, up to MAX_GAP sooner; past it a reader
downloads the list again, as it does on any night without a sync. Never fails the step: any doubt commits.

    python scripts/drop_stamp_only_meta.py
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from datetime import datetime, timedelta

META = "data/indices_sync_meta.json"
# Every second daily-sync commit since 15 Dec came 1-3 h after the one before it (git log, 23 Dec 2026).
MAX_GAP = timedelta(hours=6)
# The fields that only say when something ran or was fetched (indices_loader.sync_official_nse_indices).
TOP_STAMPS = ("last_synced", "timestamp", "last_attempt", "last_attempt_timestamp")
NESTED_TIME = ("indices", "recorded")          # {index: {"count", "status", "time"}}: the "time" of each
STAMP_MAPS = ("local_csv_fetched",)            # {index: time}: each value


def without_stamps(meta: dict) -> dict:
    """`meta` with every time field set to None; the keys stay, so a new or lost index still differs."""
    out = copy.deepcopy(meta)
    for key in TOP_STAMPS:
        if key in out:
            out[key] = None
    for key in NESTED_TIME:
        for row in (out.get(key) or {}).values():
            if isinstance(row, dict) and "time" in row:
                row["time"] = None
    for key in STAMP_MAPS:
        if isinstance(out.get(key), dict):
            out[key] = {k: None for k in out[key]}
    return out


def _when(meta: dict) -> datetime | None:
    try:
        return datetime.fromisoformat(str(meta.get("last_attempt_timestamp")))
    except ValueError:
        return None


def stamps_only(main: dict, new: dict, max_gap: timedelta = MAX_GAP) -> tuple[bool, str]:
    """(True, why) when `new` differs from `main` in its times alone and `main` was written less than max_gap before."""
    if without_stamps(main) != without_stamps(new):
        return False, "the sync metadata changed beyond its times"
    before, after = _when(main), _when(new)
    if before is None or after is None or before.tzinfo is None or after.tzinfo is None:
        return False, "the last attempt's time cannot be read"
    gap = after - before
    if gap < timedelta(0) or gap >= max_gap:
        return False, f"main's copy is {gap} older than this run's, not under {max_gap}"
    return True, f"only the times changed, and main's copy was written {gap} before this run"


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def main() -> int:
    try:
        staged = [p for p in _git("diff", "--cached", "--name-only").splitlines() if p]
        if staged != [META]:
            return 0
        main_copy = json.loads(_git("show", f"HEAD:{META}"))
        with open(META, encoding="utf-8") as fh:
            new_copy = json.load(fh)
        drop, why = stamps_only(main_copy, new_copy)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Sync metadata kept for the commit (could not compare it: {exc}).")
        return 0
    if not drop:
        print(f"Sync metadata committed: {why}.")
        return 0
    try:
        _git("reset", "-q", "--", META)
        _git("checkout", "--", META)
    except subprocess.CalledProcessError as exc:
        print(f"Sync metadata kept for the commit (could not put main's copy back: {exc}).")
        return 0
    print(f"Nothing new tonight: {why}; no commit, so the site keeps its caches (S310 P1).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
