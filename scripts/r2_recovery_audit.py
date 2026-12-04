"""Read-only R2 recovery audit: re-resolve and fully read every current pointer."""

from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, UTC
from typing import Any

from src.storage.r2 import R2Archive, R2Config
from src.storage.reader import AS_OF, R2DatasetReader


def _in_scope(key: str, datasets: tuple[str, ...] | None) -> bool:
    """Whether a manifest key belongs DIRECTLY to one of the datasets.

    prices/yahoo is a prefix of prices/yahoo/raw, a separate dataset, so the
    next path part after the dataset must be the as_of: a day, or a month for
    the record freezes (src.storage.reader.AS_OF).
    """
    if datasets is None:
        return True
    rest = key.removeprefix("archive/manifests/")
    for ds in datasets:
        if rest.startswith(ds + "/"):
            nxt = rest[len(ds) + 1:].split("/", 1)[0]
            if AS_OF.fullmatch(nxt):
                return True
    return False


# A3, owner 15 Nov 2026: bound what a scheduled run downloads. 35 days since the
# run went monthly (S141, 17 Nov 2026), so every revision is downloaded in full by
# at least one scheduled run; older ones are resolved and HEAD-checked.
FULL_READ_DAYS = 35


def _key_parts(key: str) -> tuple[str, str] | None:
    """(dataset, as_of) of a manifest key, or None. The as_of is a day, or a month
    for the monthly record freezes (record/freezes/<system>/2026-11/...), which
    were left out of every full read while only the day form was recognised."""
    rest = key.removeprefix("archive/manifests/").split("/")
    for i, part in enumerate(rest):
        if AS_OF.fullmatch(part):
            return "/".join(rest[:i]), part
    return None


def _last_day(as_of: str) -> str:
    """The last day an as_of covers: the day itself, or a month's last day (a
    month's freeze is written once the month has closed)."""
    if len(as_of) == 10:
        return as_of
    year, month = int(as_of[:4]), int(as_of[5:7])
    return f"{as_of}-{calendar.monthrange(year, month)[1]:02d}"


def full_read_set(keys: list[str], today: date, days: int | None) -> set[tuple[str, str]]:
    """The (dataset, as_of) pairs to download in full: the last `days` days and each
    dataset's newest date. None means every pair (the complete audit)."""
    pairs = {p for p in (_key_parts(k) for k in keys) if p}
    if days is None:
        return pairs
    cutoff = (today - timedelta(days=days)).isoformat()
    newest: dict[str, str] = {}
    for ds, as_of in pairs:
        newest[ds] = max(newest.get(ds, as_of), as_of, key=_last_day)
    return {(ds, a) for ds, a in pairs if _last_day(a) >= cutoff or newest[ds] == a}


# A payload as src.storage.publish writes it: <key root>/<as_of>/revisions/<revision sha>/<file name>.
_PAYLOAD = re.compile(rf"(?P<root>.+)/(?P<as_of>{AS_OF.pattern})/revisions/(?P<sha>[0-9a-f]{{64}})/[^/]+")
_REVISION = re.compile(rf"/(?P<as_of>{AS_OF.pattern})/revisions/(?P<sha>[0-9a-f]{{64}})\.json$")


def orphan_payloads(archive: R2Archive, named: set[str], manifest_keys: list[str]) -> list[str]:
    """Payloads that no manifest names, under the key roots the audited manifests name (S264 C12-021).

    Retention deletes pointers, then manifests, then payloads, and finds payloads only through
    manifests, so a run stopped after a manifest went and before its payload did leaves a payload
    nothing reads and no later plan sees; r2_retention.orphan_payloads takes such payloads only on
    the dates a plan drops, so one on a kept date (a superseded revision's) stays. This finds them
    all. It only reports: nothing is deleted here.

    Left out: a payload on its root's newest date or later (a publish writes its payload before its
    manifest), and one whose revision still has a manifest anywhere in the bucket (that manifest
    names another key, or belongs to a dataset outside this audit's scope: not ours to judge).
    """
    revisions = {(m["as_of"], m["sha"]) for k in manifest_keys if (m := _REVISION.search(k))}
    newest: dict[str, str] = {}
    for key in named:
        m = _PAYLOAD.fullmatch(key)
        if m:
            newest[m["root"]] = max(newest.get(m["root"], m["as_of"]), m["as_of"], key=_last_day)
    out = []
    for root, last in sorted(newest.items()):
        for key in archive.list_keys(f"{root}/"):
            m = _PAYLOAD.fullmatch(key)
            if not m or m["root"] != root or key in named:
                continue                      # not a payload of this root (a nested root's), or named
            if _last_day(m["as_of"]) >= _last_day(last) or (m["as_of"], m["sha"]) in revisions:
                continue
            out.append(key)
    return sorted(out)


def audit_recovery(archive: R2Archive,
                   datasets: tuple[str, ...] | None = None,
                   workers: int = 10,
                   full_days: int | None = None,
                   today: date | None = None) -> dict[str, Any]:
    """Every pointer and revision, or only those of `datasets` when given.

    The retention job passes the datasets it may delete from: the whole
    bucket (the NSE archive holds thousands of days) outgrew its time limit.

    Every revision and pointer is resolved: its manifest is read and
    validated, and the object's size is checked by HEAD. With `full_days`,
    only the last `full_days` days and each dataset's newest date are also
    downloaded and checked against their SHA-256; older ones are immutable
    and were downloaded in full when they were recent (A3: 7 min on 28 Sep,
    43 on 9 Nov, 34 on 16 Nov after the storage was cut by a third, because
    the cost is the number of objects, not their size). `full_days=None`
    downloads everything, as before.
    """
    reader = R2DatasetReader(archive)
    every_key = list(archive.list_keys("archive/manifests/"))
    keys = [k for k in every_key if _in_scope(k, datasets)]
    named: set[str] = set()   # the payload keys the audited manifests and pointers name
    full = full_read_set(keys, today or datetime.now(UTC).date(), full_days)
    manifest_keys = sorted(
        key for key in keys
        if "/revisions/" in key and key.endswith(".json")
    )
    pointers = sorted(key for key in keys if key.endswith("/current.json"))
    def check_revision(key: str) -> dict[str, Any] | None:
        parts = key.split("/")
        if len(parts) < 7:
            return None
        dataset = "/".join(parts[2:-3])
        as_of = parts[-3]
        revision_sha256 = parts[-1][:-5]
        if len(revision_sha256) != 64:
            raise RuntimeError(f"Invalid immutable manifest revision key: {key}")
        ref = reader.resolve_revision(dataset, as_of, revision_sha256)
        named.add(str(getattr(ref, "object_key", "") or ""))
        if (dataset, as_of) not in full:
            return {"dataset": dataset, "as_of": as_of, "revision_sha256": ref.revision_sha256,
                    "size_bytes": int(ref.manifest.get("size_bytes", -1)), "checked": "manifest+size"}
        body = reader.read_bytes(ref)
        downloaded.add(ref.revision_sha256)
        return {"dataset": dataset, "as_of": as_of, "revision_sha256": ref.revision_sha256,
                "size_bytes": len(body), "checked": "sha256"}

    # A pointer names one of the revisions above. Its object was downloaded and
    # checked there, so it is not downloaded a second time: every dataset's newest
    # object was read twice per run (S141, 16 Nov 2026: 1,409.5 MiB downloaded,
    # bse/daily alone 2 x 334 MiB). The pointer is still resolved in full.
    downloaded: set[str] = set()

    def check_pointer(key: str) -> dict[str, Any] | None:
        parts = key.split("/")
        if len(parts) < 5 or parts[-1] != "current.json":
            return None
        dataset = "/".join(parts[2:-2])
        as_of = parts[-2]
        ref = reader.resolve_current(dataset, as_of=as_of)
        named.add(str(getattr(ref, "object_key", "") or ""))
        if (dataset, as_of) not in full:
            return {"dataset": dataset, "as_of": as_of, "revision_sha256": ref.revision_sha256,
                    "size_bytes": int(getattr(ref, "manifest", {}).get("size_bytes", -1)),
                    "checked": "manifest+size"}
        if ref.revision_sha256 in downloaded:
            return {"dataset": dataset, "as_of": as_of, "revision_sha256": ref.revision_sha256,
                    "size_bytes": int(getattr(ref, "manifest", {}).get("size_bytes", -1)),
                    "checked": "sha256 (as its revision)"}
        body = reader.read_bytes(ref)
        return {"dataset": dataset, "as_of": as_of, "revision_sha256": ref.revision_sha256,
                "size_bytes": len(body), "checked": "sha256"}

    # Many small reads, each a network round trip: in parallel (10, the size
    # of the boto3 client's connection pool), so the whole
    # bucket (the NSE archive adds thousands of days) fits the job's time
    # limit (2026-09-27: one at a time, it ran out at 15 minutes). The first
    # failure still raises, as before.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        immutable_verified = [r for r in pool.map(check_revision, manifest_keys) if r]
        verified = [r for r in pool.map(check_pointer, pointers) if r]
    orphans = orphan_payloads(archive, named - {""}, every_key)
    return {
        "status": "PASS",
        "orphan_payloads": orphans,
        "current_pointers": len(pointers),
        "immutable_revisions": len(manifest_keys),
        "verified": verified,
        "immutable_verified": immutable_verified,
        "full_read_days": full_days,
        "downloaded_in_full": sum(r.get("checked") == "sha256" for r in verified + immutable_verified),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--dataset", action="append",
                        help="limit to this dataset (repeatable); default: all")
    parser.add_argument("--full", action="store_true",
                        help="download every revision (the complete audit); default: the last "
                             f"{FULL_READ_DAYS} days and each dataset's newest date")
    parser.add_argument("--retention-scope", action="store_true",
                        help="limit to the datasets scripts/r2_retention.py deletes from")
    args = parser.parse_args()
    datasets = tuple(args.dataset) if args.dataset else None
    if args.retention_scope:
        from scripts.r2_retention import deleted_from
        datasets = deleted_from() + (datasets or ())
    result = audit_recovery(R2Archive(R2Config.from_env()), datasets,
                            full_days=None if args.full else FULL_READ_DAYS)
    _warn_orphans(result["orphan_payloads"])
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("R2_RECOVERY_AUDIT={}".format(result["status"]))
        print("CURRENT_POINTERS={}".format(result["current_pointers"]))
        print("VERIFIED_OBJECTS={}".format(len(result["verified"])))
        print("IMMUTABLE_REVISIONS={}".format(result["immutable_revisions"]))
        print("IMMUTABLE_VERIFIED={}".format(len(result["immutable_verified"])))
        print("DOWNLOADED_IN_FULL={}".format(result["downloaded_in_full"]))
        print("ORPHAN_PAYLOADS={}".format(len(result["orphan_payloads"])))
    return 0


def _warn_orphans(orphans: list[str], shown: int = 20) -> None:
    """A GitHub warning per orphan payload (the first `shown`), on stderr so --json stays one document."""
    for key in orphans[:shown]:
        print(f"::warning::R2 payload with no manifest (S264 C12-021): {key}", file=sys.stderr)
    if len(orphans) > shown:
        print(f"::warning::{len(orphans) - shown} more R2 payloads with no manifest", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
