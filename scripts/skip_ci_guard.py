#!/usr/bin/env python3
"""Name a merge on main whose message told GitHub to skip CI (S310, audit U08-05).

GitHub runs no push workflow for a head commit whose message holds a skip marker (skip ci, ci skip, no ci, skip
actions or actions skip, in square brackets; MARKER): V1 Full Validation and Production QA do not run on it, and only
the scheduled runs, hours late, test main. The data jobs mark their commits so on purpose. A squash merge whose body
copied a branch commit's message did it by accident twice (#770 on 3 Dec, #836 on 11 Dec 2026); CLAUDE.md's rule is
procedural only.

The daily schedule watchdog runs this on its full checkout. Each commit on main in the last HOURS not made by the
data jobs (BOT, by author name) whose message holds one of the markers is printed as a `::warning::` naming it; the
green scan then reports the watchdog's warnings on its warning issue. Exit 0 always: a warning, not a failure.

    python scripts/skip_ci_guard.py [--hours 48] [--ref origin/main]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

BOT = "github-actions[bot]"
# GitHub's markers (docs: "Skipping workflow runs"), in any case.
MARKER = re.compile(r"\[(?:skip ci|ci skip|no ci|skip actions|actions skip)\]", re.IGNORECASE)
SEP = "\x1e"     # between commits
FIELD = "\x1f"   # between a commit's fields


def flagged(log: str) -> list[tuple[str, str, str]]:
    """(sha, subject, marker) of each commit in `log` (git log --format=%H%x1f%an%x1f%s%x1f%B%x1e) that is not the
    data jobs' and whose message holds a marker."""
    out = []
    for entry in log.split(SEP):
        parts = entry.strip("\n").split(FIELD)
        if len(parts) < 4:
            continue
        sha, author, subject, body = parts[0].strip(), parts[1], parts[2], FIELD.join(parts[3:])
        if not sha or author == BOT:
            continue
        hit = MARKER.search(body)
        if hit:
            out.append((sha, subject, hit.group(0)))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--hours", type=int, default=48, help="how far back to look (the watchdog runs daily)")
    ap.add_argument("--ref", default="HEAD", help="the branch to read (the watchdog's checkout is main)")
    a = ap.parse_args(argv)
    try:
        log = subprocess.run(["git", "log", a.ref, f"--since={a.hours} hours ago",
                              f"--format=%H{FIELD}%an{FIELD}%s{FIELD}%B{SEP}"],
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"::warning::The skip-CI check could not read main's history: {exc}")
        return 0
    hits = flagged(log)
    for sha, subject, marker in hits:
        print(f"::warning::{sha[:12]} on main ({subject[:80]}) holds {marker} in its message, so GitHub ran no push "
              "check on it (Full Validation, Production QA): run them by hand, and keep the marker out of merge "
              "messages (CLAUDE.md)")
    if not hits:
        print(f"No commit on main in the last {a.hours} h, other than the data jobs', skips CI.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
