#!/usr/bin/env python3
"""Replay a frozen month from its evidence bundle and check it (S185).

    python scripts/replay_frozen_month.py --system 750 --month 2026-11
    python scripts/replay_frozen_month.py --bundle freeze_750_2026-11.zip
    python scripts/replay_frozen_month.py --frozen-since <git ref>
    python scripts/replay_frozen_month.py --latest

`--latest` replays each record's latest month frozen with a bundle (the V1 validation runs it on a pull
request that changes the engine or the freeze, S185 phase 2: the freeze reads the book the month before
formed from that bundle's replay, so a change that breaks the replay is found before a freeze, not at one).

`--frozen-since` replays every month that gained a `freeze_revision` in any
data/track_record*.json since that commit (the monthly workflow passes the
commit it checked out, so each run checks exactly the months it froze).

Reads the month's bundle (R2's current revision of record/freezes/<system> for
that month, or a local file), re-runs run_backtest on the bundle's own inputs and
checks, against the frozen ledger row and data/record_books.json:

  1. the bundle's members match their sha256 (read() refuses otherwise);
  2. the bundle is the revision the ledger row names (freeze_revision);
  3. the replay's strategy and benchmark returns equal the bundle's to 1e-12,
     and the ledger's rounded values exactly;
  4. the replay's book equals the stored book, name for name.

A ledger row with no freeze_revision fails check 2, and a month with no entry in
data/record_books.json fails check 4 (the replay's book is still compared with
the bundle's own meta["book"], so the line says how far it differs). Both passed
on the bundle alone until 4 Dec 2026 (S264 C12-023).

The replay runs TODAY's code (src/engine/backtester.run_backtest) on those
inputs, not the code that froze the month. A bundle built since 4 Dec 2026
(S264 C04-046) also records run_backtest's default for every setting the freeze
did not pass, and the replay passes those; an older bundle replays on today's
defaults (fill_rule_from, for one, is passed by the record only since S264
D2-002). The bundle's `config` and `screener_store` members are kept as evidence
but not read here. So a PASS says today's code reproduces the month; a FAIL can
be a code change as well as a data change, and on a FAIL the script prints the
commit that froze the month against HEAD and each default that has changed since
(S264 C12-024).

Exits 0 when every check holds, 1 otherwise. Reads only; writes nothing.
`--system` takes the ledger's key: 750, nano, combined, 1000, 500, shadow, shadow_high90...
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts._git import git, git_show  # noqa: E402
from src.engine import freeze_bundle  # noqa: E402

TOL = 1e-12


def _ledger_path(system: str) -> Path:
    return ROOT / "data" / ("track_record.json" if system == "750" else f"track_record_{system}.json")


def check(data: bytes, *, ledger: dict | None, books: dict) -> list[str]:
    """The failed checks (empty: the month replays exactly)."""
    bundle = freeze_bundle.read(data)
    meta = bundle["meta"]
    system, month = meta["system"], meta["month"]
    failures = []
    revision = hashlib.sha256(data).hexdigest()
    row = (ledger or {}).get("months", {}).get(month)
    if row is None:
        failures.append(f"{system} {month}: no ledger row")
    elif row.get("freeze_revision") is None:
        failures.append(f"{system} {month}: the ledger row names no freeze_revision")
    elif row.get("freeze_revision") != revision:
        failures.append(f"{system} {month}: ledger names revision {row.get('freeze_revision')}, "
                        f"bundle is {revision}")
    got = freeze_bundle.replay(bundle)
    want = meta["results"]
    for name in ("strategy", "benchmark"):
        a, b = got[name], want[name]
        if (a is None) != (b is None) or (a is not None and abs(a - b) > TOL):
            failures.append(f"{system} {month}: {name} replays {a!r}, bundle holds {b!r}")
    if row is not None:
        for name in ("strategy", "benchmark", "alpha"):
            if got["ledger"][name] != row.get(name):
                failures.append(f"{system} {month}: ledger {name} {row.get(name)!r}, "
                                f"replay {got['ledger'][name]!r}")
    stored = books.get(system, {}).get(month, {}).get("book")
    if stored is None:
        failures.append(f"{system} {month}: no stored book in data/record_books.json")
    diff = freeze_bundle.book_differences(meta["book"] if stored is None else stored, got["book"])
    if diff:
        failures.append(f"{system} {month}: book differs {json.dumps(diff)}")
    return failures


def _frozen(ledger: dict | None) -> set[str]:
    return {m for m, row in (ledger or {}).get("months", {}).items() if row.get("freeze_revision")}


def frozen_since(ref: str, root: Path = ROOT) -> list[tuple[str, str]]:
    """(system, month) for each month frozen with a bundle in the working ledgers but not at `ref`."""
    try:
        git("cat-file", "-e", f"{ref}^{{commit}}", cwd=root)
    except subprocess.CalledProcessError:  # else every ledger would look new and every month replay
        raise SystemExit(f"Unknown commit {ref!r}: fetch it first.") from None
    out = []
    for path in sorted((root / "data").glob("track_record*.json")):
        now = json.loads(path.read_text(encoding="utf-8"))
        try:
            before = json.loads(git_show(ref, path, root))
        except subprocess.CalledProcessError:   # the ledger is new since `ref`
            before = None
        system = freeze_bundle.system_key(path)
        out += [(system, m) for m in sorted(_frozen(now) - _frozen(before))]
    return out


def latest_frozen(root: Path = ROOT) -> list[tuple[str, str]]:
    """(system, month) for each ledger's latest month frozen with a bundle."""
    out = []
    for path in sorted((root / "data").glob("track_record*.json")):
        months = sorted(_frozen(json.loads(path.read_text(encoding="utf-8"))))
        if months:
            out.append((freeze_bundle.system_key(path), months[-1]))
    return out


def _replay_all(months: list[tuple[str, str]], label: str) -> int:
    if not months:
        print(f"No month frozen {label}; nothing to replay.")
        return 0
    worst = 0
    for system, month in months:
        try:
            worst = max(worst, _report(freeze_bundle.fetch(system, month)))
        except Exception as exc:  # a missing or unreadable bundle is a failure, named
            print(f"FAIL  {system} {month}: bundle not read from R2 ({exc})")
            worst = 1
    print(f"Replayed {len(months)} month(s): {'all pass' if worst == 0 else 'FAILURES above'}")
    return worst


def _report(data: bytes) -> int:
    system = freeze_bundle.read(data)["meta"]["system"]
    path = _ledger_path(system)
    ledger = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    failures = check(data, ledger=ledger, books=freeze_bundle.load_books())
    for line in failures:
        print(f"FAIL  {line}")
    meta = freeze_bundle.read(data)["meta"]
    if failures:
        for line in code_changes(meta):
            print(f"      {line}")
        return 1
    print(f"PASS  {meta['system']} {meta['month']}: strategy {meta['results']['strategy']:+.6%}, "
          f"{book_sizes(meta['book'])} replay exactly from its bundle")
    # A rule added after the bundle was built is replayed as the code ran before it (S185 phase 2): say so.
    for line in freeze_bundle.default_changes(meta):
        if "replayed as the code ran before it" in line:
            print(f"      {line}")
    return 0


def _head(root: Path = ROOT) -> str:
    try:
        return git("rev-parse", "HEAD", cwd=root).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def code_changes(meta: dict, head: str | None = None) -> list[str]:
    """What has changed in the code since the month was frozen (S264 C12-024): printed under a FAIL, which can
    be a code change as well as a data change."""
    head = _head() if head is None else head
    frozen = str(meta.get("code_sha") or "unknown")
    same = "the same commit" if frozen == head else "a different commit"
    return [f"frozen by code {frozen[:12]}, replayed by HEAD {head[:12]} ({same})",
            *freeze_bundle.default_changes(meta)]


def book_sizes(book: list[dict]) -> str:
    """Each monthly book's size ("2 Oct book 20, 2 Nov book 20"): a bundle can hold more than one book, and one
    total read as a 40-stock book (2 Dec 2026, owner: "isn't my nifty 750 a 20 stocks portfolio")."""
    import pandas as pd
    parts = [f"{pd.Timestamp(start):%-d %b} book {len(syms)}" for start, syms in freeze_bundle.holdings(book).items()]
    return ", ".join(parts) or "no book"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", help="ledger key: 750, nano, combined, 1000, 500, shadow_<book>")
    ap.add_argument("--month", help="YYYY-MM")
    ap.add_argument("--bundle", type=Path, help="a local bundle instead of R2's")
    ap.add_argument("--frozen-since", metavar="REF",
                    help="replay every month frozen since this git commit")
    ap.add_argument("--latest", action="store_true", help="replay each record's latest frozen month")
    args = ap.parse_args()
    if args.frozen_since:
        return _replay_all(frozen_since(args.frozen_since), f"since {args.frozen_since}")
    if args.latest:
        return _replay_all(latest_frozen(), "with a bundle")
    if args.bundle:
        data = args.bundle.read_bytes()
    elif args.system and args.month:
        data = freeze_bundle.fetch(args.system, args.month)
    else:
        ap.error("give --bundle, --system and --month, --frozen-since or --latest")
    return _report(data)

if __name__ == "__main__":
    raise SystemExit(main())
