#!/usr/bin/env python3
"""Build point-in-time index membership histories from committed NSE snapshots.

The daily sync commits data/indices/*.csv. This module turns those snapshots
into append-only baseline + change histories. It supports every tracked
research index while preserving the legacy NIFTY Total Market output used by
existing V1 consumers.

No current universe is inferred and no symbol alias is invented. DUMMY and
other non-tradeable placeholders are filtered through the same central
predicate used by the live index loader.

A snapshot that adds or removes more than MEMBERSHIP_CHANGE_LIMIT of the members
before it is refused (S264 C10-030): a cut-off index file would be recorded,
append-only, as hundreds of dated exits. --force records it once a person has
checked the change is real.
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts._git import git, show_spec  # noqa: E402
from src.core.market_time import ist_today  # noqa: E402
from src.core.tickers import is_tradeable_symbol  # noqa: E402
from src.engine.membership import (  # noqa: E402
    coverage,
    empty_history,
    load_history,
    members_on,
    record_snapshot,
    save_history,
)

ROOT = Path(__file__).resolve().parents[1]

# Decided by rule, owner to confirm (S264 C10-030, the finding's figure): the largest share of the members before
# it that one Total Market snapshot may add or remove. On file the largest real change is 59 of 750 (7.9%, 30 Mar
# 2026, data/membership_history.json); a file cut off at 120 of 750 rows removes 84%. Only the nightly Total
# Market record is held to it: a semi-annual review of a 50- or 250-stock index can rightly move more.
MEMBERSHIP_CHANGE_LIMIT = 0.15

TRACKED_INDEX_PATHS = {
    "nifty50": "data/indices/ind_nifty50list.csv",
    "nifty_next50": "data/indices/ind_niftynext50list.csv",
    "nifty_midcap150": "data/indices/ind_niftymidcap150list.csv",
    "nifty_smallcap250": "data/indices/ind_niftysmallcap250list.csv",
    "nifty_microcap250": "data/indices/ind_niftymicrocap250_list.csv",
    "nifty_total_market": "data/indices/ind_niftytotalmarket_list.csv",
}

# The five index universe histories requested for research/backtesting.
RESEARCH_INDEXES = tuple(
    name for name in TRACKED_INDEX_PATHS if name != "nifty_total_market"
)


def _git(*args: str) -> str:
    return git(*args, cwd=ROOT)


def _symbols_at(commit: str, path: str) -> list[str]:
    try:
        blob = _git("show", show_spec(commit, path, ROOT))
    except subprocess.CalledProcessError:
        return []
    rows = list(csv.DictReader(blob.splitlines()))
    if not rows:
        return []
    key = next(
        (k for k in rows[0] if k.strip().lower() == "symbol"), None
    )
    if key is None:
        return []
    return [row[key] for row in rows if row.get(key) and is_tradeable_symbol(row[key])]


def too_large(before: dict, after: dict, limit: float | None) -> str:
    """Why the change record_snapshot just appended moves too many members, or "" when it may stand."""
    if limit is None or not before.get("baseline") or len(after["changes"]) == len(before.get("changes") or []):
        return ""
    change = after["changes"][-1]
    previous = members_on(before, coverage(before)[1])
    share = max(len(change["added"]), len(change["removed"])) / max(len(previous), 1)
    if share <= limit:
        return ""
    return (f"{change['date']} adds {len(change['added'])} and removes {len(change['removed'])} of "
            f"{len(previous)} members ({share:.0%}, more than {limit:.0%})")


# Two writers date one change by India's date at their own step of the nightly run, which starts at 23:00 IST and
# often later, and a night only one of them records folds two nights into one entry in the other. So the two copies
# are judged by the members they give on each date, not by how their change entries are split or dated: members that
# differ for at most this many calendar days, and then agree again, are a warning.
SKEW_DAYS = 3


def _day(value) -> date:
    return date.fromisoformat(str(value)[:10])


def _names(names) -> str:
    names = sorted(names)
    return f"{len(names)} ({', '.join(names[:5])}{', ...' if len(names) > 5 else ''})"


def copies_differ(history: dict, key: str = "nifty_total_market", today: date | None = None
                  ) -> tuple[list[str], list[str]]:
    """(where the two copies of the Total Market timeline differ in substance, where they only differ for a while).

    Two writers keep it (S310 F18): this script the top-level baseline and changes, which the 750's record,
    Actions' sells and Portfolio read (systems.membership_for("750")); update_membership_history.py the copy
    under indices.<key>, which the S295 bound, membership_accepted.json, the freeze hash, validate_history and
    the NSE-list test guard. merge_into_history.py says they stay identical; nothing checked it, and a change
    one writer refuses and the other records (over 112 names, or a held-back change accepted) splits them.

    Each copy's members are taken on every date either copy holds (its baseline, each change date) and on
    `today` (India's date when not given). The members of either copy change only on those dates, so a split
    starts on one of them: members that differ from such a date and agree again within SKEW_DAYS of it are a
    change dated apart, split or merged (a warning); members that differ for longer, or still differ on the
    latest date, are a split (a problem). Measured from where the split starts, not from any change near it,
    so an unrelated change in between cannot stretch the allowance.
    """
    nested = (history.get("indices") or {}).get(key) or {}
    if not history.get("baseline") or not nested.get("baseline"):
        return [f"a copy is missing: top level {'present' if history.get('baseline') else 'missing'}, "
                f"indices.{key} {'present' if nested.get('baseline') else 'missing'}"], []
    every = {_day(history["baseline"]["date"]), _day(nested["baseline"]["date"])}
    every |= {_day(c["date"]) for c in (history.get("changes") or []) + (nested.get("changes") or [])}
    latest = max(every | {today or ist_today()})
    dates = sorted(every | {latest})

    def apart(day: date) -> str:
        top, under = members_on(history, day), members_on(nested, day)
        if top == under:
            return ""
        if top is None or under is None:
            return f"only {'indices.' + key if top is None else 'the top level'} covers it"
        return f"only the top level has {_names(top - under)}, only indices.{key} has {_names(under - top)}"

    problems: list[str] = []
    skews: list[str] = []
    start, first = None, ""
    for day in dates:
        why = apart(day)
        if why and start is None:
            start, first = day, why
        elif not why and start is not None:
            days = (day - start).days
            line = f"from {start} until {day} ({days} day{'s' if days > 1 else ''}): {first}"
            (skews if days <= SKEW_DAYS else problems).append(line)
            start = None
    if start is not None:
        problems.append(f"from {start} to {latest}, the latest date: {apart(latest)}")
    return problems, skews


def build_history(
    path: str,
    history_path: str | Path,
    *,
    index_name: str,
    include_working_tree: bool = True,
    write: bool = True,
    change_limit: float | None = None,
) -> dict:
    """Reconstruct/append one index's membership history from Git snapshots.

    With `change_limit`, a snapshot moving more than that share of the members before it is not recorded and
    is listed under "refused_snapshots"."""
    log = _git(
        "log",
        "--follow",
        "--reverse",
        "--date=short",
        "--format=%H %ad",
        "--",
        path,
    ).strip()
    if not log:
        raise RuntimeError(f"no commit history for {path}")

    history_file = Path(history_path)
    history = load_history(history_file) if history_file.exists() else empty_history()
    history["index"] = index_name

    added = 0
    skipped = 0
    refused: list[str] = []

    def take(day, symbols) -> None:
        nonlocal history, added, skipped
        try:
            after, changed = record_snapshot(history, day, symbols)
        except ValueError:
            skipped += 1
            return
        why = too_large(history, after, change_limit)
        if why:
            refused.append(why)
            return
        history = after
        if changed:
            added += 1

    for line in log.splitlines():
        commit, day = line.split(None, 1)
        symbols = _symbols_at(commit, path)
        if not symbols:
            continue
        take(day, symbols)

    if include_working_tree:
        tree = ROOT / path
        if tree.exists():
            with tree.open(encoding="utf-8-sig") as fh:
                rows = list(csv.DictReader(fh))
            key = next(
                (k for k in (rows[0].keys() if rows else []) if k.strip().lower() == "symbol"),
                None,
            )
            if key:
                day = ist_today()
                listed = [row[key] for row in rows if row.get(key) and is_tradeable_symbol(row[key])]
                changes = history.get("changes") or []
                if changes and _day(changes[-1]["date"]) == day:
                    # A second run on one India date: the day's last list stands, as update_membership_history.same_day
                    # has it for the copy under "indices". It was skipped as already recorded, so a stock missing from
                    # the first run's list only stayed out for the day (S311, audit U06-05).
                    before = {**history, "changes": changes[:-1]}
                    after, _ = record_snapshot(before, day, listed)
                    why = too_large(before, after, change_limit)
                    if why:
                        refused.append(why)
                    elif after["changes"] != changes:
                        history = after
                        added += 1
                else:
                    take(day, listed)

    first, last = coverage(history)
    if first is None:
        raise RuntimeError(f"no usable membership snapshots for {path}")

    if added and write:
        save_history(history, history_file)

    return {
        "index": history["index"],
        "path": path,
        "history_path": str(history_file),
        "first": first.isoformat(),
        "last": last.isoformat(),
        "snapshots_with_changes": len(history.get("changes") or []),
        "added_snapshots": added,
        "skipped_snapshots": skipped,
        "refused_snapshots": refused,
        "history": history,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--history", default="data/membership_history.json")
    ap.add_argument("--path", default=TRACKED_INDEX_PATHS["nifty_total_market"])
    ap.add_argument("--all-research-indices", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help=f"record a Total Market snapshot that moves more than {MEMBERSHIP_CHANGE_LIMIT * 100:.0f}%% of members")
    ap.add_argument("--check-copies", action="store_true",
                    help="write nothing: exit 1 when the top-level Total Market timeline and indices.nifty_total_market "
                         f"give different members (S310 F18); members that differ up to {SKEW_DAYS} days, then agree, are a warning")
    args = ap.parse_args(argv)

    if args.check_copies:
        found, skews = copies_differ(load_history(Path(args.history)))
        for line in skews:
            print(f"::warning::The two Total Market timelines in {args.history} differ for a while, then agree "
                  f"(a change dated apart, split or merged; up to {SKEW_DAYS} days is allowed): {line}")
        for line in found:
            print(f"::error::The two Total Market timelines in {args.history} differ: {line}")
        print(f"{'✗' if found else '✓'} the two Total Market timelines: {len(found)} difference(s), "
              f"{len(skews)} short-lived (up to {SKEW_DAYS} days)")
        return 1 if found else 0

    if args.all_research_indices:
        specs = [
            (name, TRACKED_INDEX_PATHS[name])
            for name in RESEARCH_INDEXES
        ]
    else:
        specs = [("nifty_total_market", args.path)]

    failed = 0
    for name, path in specs:
        target = (
            Path(args.history)
            if not args.all_research_indices
            else Path("data") / "membership" / f"{name}.json"
        )
        summary = build_history(
            path,
            target,
            index_name=name,
            include_working_tree=not args.dry_run,
            write=not args.dry_run,
            change_limit=None if args.force or name != "nifty_total_market" else MEMBERSHIP_CHANGE_LIMIT,
        )
        print(
            f"{name}: {summary['first']} -> {summary['last']} "
            f"changes={summary['snapshots_with_changes']} "
            f"added={summary['added_snapshots']} "
            f"skipped={summary['skipped_snapshots']} (on or before the last date recorded, or empty)"
        )
        for why in summary["refused_snapshots"]:
            print(f"::error::{name} membership snapshot not recorded: {why}; a cut-off index file? "
                  f"--force records it once the change is checked.")
            failed = 1

    if args.dry_run:
        print("dry run; no files written")
    return failed


if __name__ == "__main__":
    raise SystemExit(main())
