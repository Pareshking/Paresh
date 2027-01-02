"""R2 retention: which dated copies each dataset keeps. Dry run unless told otherwise.

The policy as it stands (2 Dec 2026), one table below for each row:

  kept dates                          datasets                        table
  last KEEP_DAILY (7) + month-ends    prices/screener                 RETAINED_DATASETS
  newest 2, no month-ends             prices/nse_long_close, _value,  KEEP_LATEST_ONLY
                                      _report; snapshots/daily_history
  newest 3 (protected, thinned)       bse/daily                       PROTECTED_KEEP_NEWEST
  every date, superseded revisions    snapshots/rankings,             PROTECTED_SUPERSEDED_ONLY
  within a date dropped               _nano, _combined, _1000
  none: deleted whole                 the Yahoo datasets (owner,      RETIRED_DATASETS
                                      2 Oct 2026), snapshots/
                                      application, and the copies
                                      nothing reads (S195, S224 (d))
  every date, never touched           everything else, and by name    PROTECTED_DATASETS
                                      the reference histories and
                                      NSE's own files

prices/screener's rule is the owner's of 25 Sep 2026, first written for
prices/yahoo too (retired with the rest of Yahoo on 2 Oct 2026). For a retired
dataset every pointer, manifest and payload goes; a manifest naming a payload
outside the dataset's own root refuses the run.

What goes, for each as_of date that is not kept:
    archive/manifests/<dataset>/<as_of>/current.json        (the pointer)
    archive/manifests/<dataset>/<as_of>/revisions/<sha>.json (each manifest)
    the object each manifest names                           (the payload)

And within each KEPT date (owner, 2026-09-25: "keep only the newest revision
per kept date"): every revision except the one current.json names and the one
resolve_latest_revision() picks (newest created_at). Those two are nearly
always the same revision; keeping both means no reader changes its answer. A
kept date whose pointer or created_at values cannot be read is left whole and
reported as SKIPPED.

Safety, in order:
- Only keys DIRECTLY under the dataset are considered. `prices/yahoo` is a
  prefix of `prices/yahoo/raw` and `prices/yahoo/bootstrap`, which are separate
  datasets and must never match (the same trap src/storage/reader.py documents).
- A payload is deleted only if its key sits under the dataset's own
  `<root>/<as_of>/revisions/` path, and no kept manifest names the same key.
- The newest as_of is always kept, so every reader that resolves "current"
  finds exactly what it found before.
- Nothing is deleted without --apply AND --expect-deletes N, where N is the
  count a dry run printed. If the archive changed in between, the counts
  differ and nothing happens. By hand, N is the count a person read. The
  weekly scheduled run passes its own plan's count from a step earlier, so
  there it catches only a publish between the two steps; what bounds a
  scheduled run is --max-deletes SCHEDULED_MAX_DELETES (250): a larger plan
  stops and waits for a person to dispatch it with the count.
- Pointer first, then manifests, then payloads: a reader can never resolve a
  date whose payload is already gone.

    python scripts/r2_retention.py                                   # dry run
    python scripts/r2_retention.py --apply --expect-deletes 57       # delete
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.storage.r2 import R2Archive, R2Config
from src.storage.r2 import megabytes as _mb

KEEP_DAILY = 7

# dataset -> the key root its payloads are published under (screener_sync.yml:
# `--key-root archive/prices/screener`; nse_long_prices.yml:
# `--key-root archive/prices/nse_long_<kind>`). Each nightly Screener store is
# the whole history (~5 MB), so older copies add nothing the newest does not
# hold. prices/screener/bootstrap is a separate dataset and, like every nested
# one, is never matched here.
RETAINED_DATASETS: dict[str, str] = {
    "prices/screener": "archive/prices/screener",
    # The 2010+ backtest's long NSE file (nse_long_prices.yml, Saturdays), each
    # copy the whole history from 2008 (~18 + 24 MB): the newest two are kept
    # (KEEP_LATEST_ONLY), one to read and one to fall back to.
    "prices/nse_long_close": "archive/prices/nse_long_close",
    "prices/nse_long_value": "archive/prices/nse_long_value",
    "prices/nse_long_report": "archive/prices/nse_long_report",
    # The one price file, 1997 to date (S342), written by the same build, each copy the whole history (~26 + 35 MB).
    "prices/nse_history_close": "archive/prices/nse_history_close",
    "prices/nse_history_value": "archive/prices/nse_history_value",
    # The Sectors and Market pages' daily history (S304 B, 13 Dec 2026), ~11 MB a night: the app reads
    # the newest only, and a copy is rebuilt from the price data, so the newest two are kept.
    "snapshots/daily_history": "snapshots/daily_history",
    # The days at a price limit for a reader's own test (S395), written by the long file's build, the whole history in 0.5 MB.
    "prices/own_test_tables": "archive/prices/own_test_tables",
}

# Retained datasets that keep fewer daily copies than KEEP_DAILY (month-ends are
# still kept). None now: prices/ss was here, then in KEEP_LATEST_ONLY, and is
# retired (RETIRED_DATASETS, 24 Nov 2026).
RETAINED_KEEP_DAILY: dict[str, int] = {}

# Datasets that keep only their newest N dates, no month-ends: the long NSE
# file's three parts (see RETAINED_DATASETS). prices/ss kept its newest three
# here (owner, 15 and 17 Nov 2026, S141) until it was retired on 24 Nov 2026.
KEEP_LATEST_ONLY: dict[str, int] = {
    "prices/nse_long_close": 2,
    "prices/nse_long_value": 2,
    "prices/nse_long_report": 2,
    "prices/nse_history_close": 2,
    "prices/nse_history_value": 2,
    "snapshots/daily_history": 2,
    "prices/own_test_tables": 2,
}

# dataset -> key root, deleted whole. Neither root is a prefix of another
# dataset's (the trailing "/" is part of every match below).
RETIRED_DATASETS: dict[str, str] = {
    "snapshots/application": "snapshots/application",
    "prices/yahoo/bootstrap": "archive/prices/yahoo/bootstrap",
    # Owner, 2 Oct 2026: "delete all Yahoo data from R2". Nothing publishes or
    # reads any of these on R2 since Yahoo was retired that day.
    "prices/yahoo": "archive/prices/yahoo",
    "prices/yahoo/raw": "archive/prices/yahoo/raw",
    "app/prices_snapshot": "snapshots/app_prices",
    "app/prices_extra": "snapshots/app_prices_extra",
    # Owner, 22 Nov 2026 (S195 4.1, 4.6: "go with your recommendations"). Nothing reads either:
    # calculations/rankings was a byte copy of snapshots/rankings, its writer retired 16 Nov (S141);
    # indices/prices/research lost its job and reader on 22 Nov (S168 (c)); indices/nse_close_all
    # replaces it. Each was unprotected for this (PROTECTED_DATASETS below).
    "calculations/rankings": "archive/calculations/rankings",
    "indices/prices/research": "archive/indices/prices/research",
    # Owner, 24 Nov 2026 (S224 (d), "Yes"): R2 copies nothing reads (DATA_AUDIT_2026-11-24 b4, b6, b7). Their writers
    # stop in the same change. market_caps/nse_history was rebuilt from data/nse_market_caps.csv's git history;
    # market_caps/nse_snapshot was a one-off bootstrap of the same file; prices/ss repeats the release's ss_* files;
    # nse/source_checks were diagnostic flags, re-made by `nse_collect.py --check`.
    "market_caps/nse_history": "archive/market_caps/nse_history",
    "market_caps/nse_snapshot": "archive/market_caps/nse_snapshot",
    "prices/ss": "archive/prices/ss",
    "nse/source_checks": "archive/nse/source_checks",
}

# Retired datasets that sit under a protected prefix ("market_caps/", "nse/"): the owner's yes, by name, lifts
# the protection for exactly these (24 Nov 2026, S224 (d)); everything else under the prefix stays protected.
RETIRED_BY_OWNER: frozenset[str] = frozenset({"market_caps/nse_history", "market_caps/nse_snapshot",
                                              "nse/source_checks"})

# Never pruned, never retired (owner, 2026-10-03: the reference histories the
# long price file is checked against must not be lost to a clean-up). A
# dataset here, or under a prefix ending in "/", may not appear in either
# table above, and no retired dataset's key root may hold one: make_plan
# refuses the run otherwise.
# Owner, 2026-10-07: the NSE history and everything built from it must not be
# lost either. They were safe only because no table above named them; now a
# mistaken entry is refused. "*" ends a prefix that is not a folder.
PROTECTED_DATASETS: tuple[str, ...] = (
    "bse/daily",                        # BSE's bhavcopy table: fills NSE-only gaps (bse_daily.yml, S38)
    "reference/",                       # Yahoo, eod2, source B, MarketLens, TejHQ, SS ...
    "prices/screener/max_history",      # Screener's full history, weekly before the latest year
    "nse/",                             # NSE's bhavcopy since 2008, corporate actions, closed days
    "prices/nse_early_*",               # NSE before 2010, as printed and adjusted (nse_early_prices.yml, S334)
    # Narrowed from "indices/" (owner, 22 Nov 2026, S195 4.6): indices/prices/research is retired.
    "indices/constituents/",            # each index's constituent snapshots
    "indices/membership/",              # point-in-time membership histories
    "indices/nse_close_all",            # every NSE index from 2012 (S170)
    "universes/",                       # point-in-time universes
    "trading_sessions/",
    "corporate_actions/",
    "market_caps/",
    "classifications/",
    "snapshots/rankings*",              # rankings, rankings_nano, rankings_combined, rankings_1000, rankings_500
    "record/freezes/",                  # each frozen month's evidence bundle (S185): every revision kept
    "record/ledger/",                   # the track-record ledger's nightly copy of git (S174 "1 a" D2)
    "backup/",                          # the repository's own copies, thinned by repository_backup.py (S332)
)

# Protected datasets the owner allowed to be thinned to their newest copies,
# never retired and never below MIN_PROTECTED_COPIES. Each bse/daily copy is
# the whole table (2008 to that day, ~330 MB, one a month), so an older copy
# only repeats the newest (owner, 13 Oct 2026, TODO S52: "keep the newest two";
# 17 Nov 2026, S141: one -- the table is rebuilt from BSE's own bhavcopies by
# scripts/bse_bhavcopy.py, so a bad newest copy is re-made, not restored; 28 Dec
# 2026: three -- "Yes, keep three BSE copies with safety check, none for NSE":
# making it again asks BSE for every session since 2008).
# market_caps/nse_history, once thinned here too, is retired (RETIRED_BY_OWNER); its
# builder went on 2 Dec 2026 (S264 C10-027).
PROTECTED_KEEP_NEWEST: dict[str, tuple[str, int]] = {
    "bse/daily": ("archive/bse/daily", 3),
}
MIN_PROTECTED_COPIES = 1

# Dates kept whatever the rule says: a revision something still re-proves.
# None now. market_caps/nse_history 2026-09-18 was kept for r2_final_acceptance.yml
# until 17 Nov 2026, when that check moved to the newest revision (owner: "it must
# go and use latest one"). Nothing else reads the dataset from R2.
PINNED_DATES: dict[str, frozenset[str]] = {}

# Protected datasets that keep EVERY date but drop the superseded revisions
# within a date (the same rule as a kept date above: the pointer's revision and
# the newest created_at stay). A ranking date is re-published when the nightly
# job re-runs; the app reads the newest revision only (src/loaders/app_source.py)
# and nothing pins an older one (owner, 17 Nov 2026, S141: "newest per date").
PROTECTED_SUPERSEDED_ONLY: dict[str, str] = {
    "snapshots/rankings": "snapshots/rankings",
    "snapshots/rankings_nano": "snapshots/rankings_nano",
    "snapshots/rankings_combined": "snapshots/rankings_combined",
    "snapshots/rankings_1000": "snapshots/rankings_1000",
    "snapshots/rankings_500": "snapshots/rankings_500",
}

# A scheduled run deletes at most this many keys; a larger plan waits for a
# person to dispatch it with the count (owner, 2026-10-07). The weekly prune
# deletes a handful (2 on 4 Oct). Raised to 100 (owner, 2 Dec 2026, S263 B4): weekly churn reached 68 and 74 keys
# (22 and 29 Nov), so every Sunday run stopped and waited for a hand dispatch. Raised to 250 (owner, 6 Dec 2026,
# S287): 6 Dec's plan was 146 (four dates out of the long files' window, and older copies from days synced 2-3
# times), so most five-session weeks would stop at 100 too.
SCHEDULED_MAX_DELETES = 250


def _protected(dataset: str) -> bool:
    if dataset in RETIRED_BY_OWNER:
        return False
    return any(dataset == p or (p.endswith("/") and dataset.startswith(p))
               or (p.endswith("*") and dataset.startswith(p[:-1]))
               for p in PROTECTED_DATASETS)


def check_protected(datasets: dict[str, str], retired: dict[str, str],
                    thinned: dict[str, tuple[str, int]] | None = None) -> None:
    """Raise if a retention or retirement entry would reach a protected dataset.

    `thinned` (PROTECTED_KEEP_NEWEST) is the one way a protected dataset loses
    copies: its newest N, N at least MIN_PROTECTED_COPIES, are always kept.
    """
    for ds, (_root, n) in (thinned or {}).items():
        if not _protected(ds):
            raise ValueError(f"{ds} is not protected; thin it with KEEP_LATEST_ONLY instead")
        if n < MIN_PROTECTED_COPIES:
            raise ValueError(f"{ds} would keep {n} copies; a protected dataset keeps at least "
                             f"{MIN_PROTECTED_COPIES}")
        if ds in retired or ds in datasets:
            raise ValueError(f"{ds} is thinned (PROTECTED_KEEP_NEWEST) and may not also be pruned or retired")
    for ds in {**datasets, **retired}:
        if _protected(ds):
            raise ValueError(f"{ds} is protected (PROTECTED_DATASETS) and may not be pruned or retired")
    # Pruning deletes only what a dataset's own manifests name; a retired
    # dataset goes whole, so its key root must not hold a protected one.
    for ds, root in retired.items():
        for p in PROTECTED_DATASETS:
            stem = p.rstrip("/*")
            for under in (f"archive/{stem}/", f"{stem}/"):
                if under.startswith(root.rstrip("/") + "/"):
                    raise ValueError(f"{ds}'s key root {root} would reach protected {p}")


_ENTRY = re.compile(
    r"^(?P<as_of>\d{4}-\d{2}-\d{2})/"
    r"(?:current\.json|revisions/(?P<sha>[0-9a-f]{64})\.json)$"
)
# The first publisher (2026-09-21, before revisions) wrote one flat manifest
# per date, archive/manifests/<dataset>/<as_of>.json, naming the payload at
# <root>/<as_of>/<file>. Only a retired dataset looks for these.
_LEGACY = re.compile(r"^(?P<as_of>\d{4}-\d{2}-\d{2})\.json$")


@dataclass
class DatasetPlan:
    dataset: str
    as_of_dates: list[str]
    keep: list[str]
    drop: list[str]
    delete_keys: list[str] = field(default_factory=list)  # in deletion order
    delete_bytes: int = 0
    kept_bytes: int = 0
    refused: list[str] = field(default_factory=list)
    superseded: list[str] = field(default_factory=list)  # manifests pruned on kept dates
    skipped: list[str] = field(default_factory=list)     # kept dates left whole, and why
    orphans: list[str] = field(default_factory=list)     # payloads no manifest names (S264 C12-021)


def keep_dates(as_of_dates: list[str], keep_daily: int = KEEP_DAILY,
               month_ends: bool = True) -> set[str]:
    """The last `keep_daily` dates plus the last date of every calendar month."""
    ordered = sorted(set(as_of_dates))
    keep = set(ordered[-keep_daily:]) if keep_daily > 0 else set()
    if month_ends:
        month_end: dict[str, str] = {}
        for d in ordered:
            month_end[d[:7]] = d  # sorted, so the last one per month wins
        keep.update(month_end.values())
    if ordered:
        keep.add(ordered[-1])
    return keep


def plan_dataset(archive: R2Archive, dataset: str, root: str,
                 sizes: dict[str, int], keep_latest: int | None = None,
                 keep_all: bool = False) -> DatasetPlan:
    prefix = f"archive/manifests/{dataset}/"
    pointers: dict[str, str] = {}
    manifests: dict[str, list[str]] = {}
    for key in archive.list_keys(prefix):
        m = _ENTRY.fullmatch(key[len(prefix):])
        if not m:
            continue  # a nested dataset (e.g. prices/yahoo/raw) or noise
        as_of = m["as_of"]
        if m["sha"]:
            manifests.setdefault(as_of, []).append(key)
        else:
            pointers[as_of] = key

    dates = sorted(set(pointers) | set(manifests))

    def rule(of: list[str]) -> set[str]:
        if keep_latest is not None:
            return keep_dates(of, keep_latest, month_ends=False)
        if dataset in KEEP_LATEST_ONLY:
            return keep_dates(of, KEEP_LATEST_ONLY[dataset], month_ends=False)
        return keep_dates(of, RETAINED_KEEP_DAILY.get(dataset, KEEP_DAILY))

    # The rule over every date, and over the dates a reader can resolve (a date with no current.json is passed over by
    # resolve_current): two publishes stopped before their pointer were the newest two dates, so both were kept and
    # every date with a pointer went (S311, audit U07-06). A date being published now has no pointer yet and stays.
    keep = set(dates) if keep_all else rule(dates) | rule(sorted(pointers))
    keep |= PINNED_DATES.get(dataset, frozenset()) & set(dates)
    drop = [d for d in dates if d not in keep]
    plan = DatasetPlan(dataset, dates, sorted(keep), drop)

    def load(key: str) -> dict[str, Any]:
        body = json.loads(archive.get_bytes(key).decode("utf-8"))
        return body if isinstance(body, dict) else {}

    bodies = {mk: load(mk) for d in dates for mk in manifests.get(d, [])}

    def object_of(manifest_key: str) -> str:
        return str(bodies[manifest_key].get("object_key", ""))

    # Manifests that stay: every one on a kept date, minus the superseded.
    kept_manifests: set[str] = set()
    for d in keep:
        mks = manifests.get(d, [])
        survivors = _survivors(archive, pointers.get(d), mks, bodies)
        if isinstance(survivors, str):
            if len(mks) > 1:
                plan.skipped.append(f"{d}: {survivors}")
            kept_manifests.update(mks)
            continue
        kept_manifests.update(survivors)
        plan.superseded.extend(sorted(set(mks) - survivors))

    kept_objects = {object_of(k) for k in kept_manifests}
    plan.kept_bytes = sum(sizes.get(k, 0) for k in kept_objects)

    pointer_keys, manifest_keys, object_keys = [], [], []
    by_date = {mk: d for d in dates for mk in manifests.get(d, [])}
    doomed = [mk for d in drop for mk in sorted(manifests.get(d, []))] + plan.superseded
    for d in drop:
        if d in pointers:
            pointer_keys.append(pointers[d])
    for mk in doomed:
        d = by_date[mk]
        obj = object_of(mk)
        if not obj.startswith(f"{root}/{d}/revisions/"):
            plan.refused.append(f"{mk}: object_key {obj!r} is outside {root}/{d}/")
            continue
        manifest_keys.append(mk)
        if obj in kept_objects or obj in object_keys:
            continue  # the same payload is still named by a kept revision
        object_keys.append(obj)
    plan.orphans = orphan_payloads(root, prefix, sizes, set(dates), set(keep),
                                   {object_of(mk) for mk in bodies} | set(object_keys), set(bodies))
    plan.delete_keys = pointer_keys + manifest_keys + object_keys + plan.orphans
    plan.delete_bytes = sum(sizes.get(k, 0) for k in plan.delete_keys)
    return plan


def orphan_payloads(root: str, prefix: str, sizes: dict[str, int], dates: set[str], keep: set[str],
                    named: set[str], manifest_keys: set[str]) -> list[str]:
    """Payloads under `root` that no manifest names any more.

    The apply deletes pointers, then manifests, then payloads, and payloads are found only
    through manifests, so a run stopped between a manifest and its payload left the payload
    where no later plan saw it (S264 C12-021). Taken only on a date this plan does not keep and
    older than the dataset's newest date: a publish writes the payload before its manifest,
    and a publish runs for the newest date or a new one.
    """
    if not dates:
        return []
    newest = max(dates)
    pat = re.compile(rf"{re.escape(root)}/(?P<as_of>\d{{4}}-\d{{2}}-\d{{2}})/revisions/(?P<sha>[0-9a-f]{{64}})/")
    out = []
    for key in sorted(k for k in sizes if k.startswith(f"{root}/")):
        m = pat.match(key)
        if not m or key in named or m["as_of"] in keep or m["as_of"] >= newest:
            continue
        if f"{prefix}{m['as_of']}/revisions/{m['sha']}.json" in manifest_keys:
            continue  # its manifest is still there (it names another key): not ours to judge
        out.append(key)
    return out


def _created_at(body: dict[str, Any]) -> datetime | None:
    value = body.get("created_at")
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _survivors(archive: R2Archive, pointer_key: str | None, mks: list[str],
               bodies: dict[str, dict[str, Any]]) -> set[str] | str:
    """The manifests of a kept date that must stay, or why the date is left whole.

    Two readers pick a revision: resolve_current() follows current.json, and
    resolve_latest_revision() takes the newest created_at (sha breaks ties),
    exactly as src/storage/reader.py orders them.
    """
    if len(mks) <= 1:
        return set(mks)
    if pointer_key is None:
        return "no current.json"
    try:
        pointed = json.loads(archive.get_bytes(pointer_key).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return "current.json is not valid JSON"
    if not isinstance(pointed, dict):
        return "current.json is not a JSON object"
    named = str(pointed.get("manifest_key") or "")
    if not named and pointed.get("revision_sha256"):
        named = f"{pointer_key.rsplit('/', 1)[0]}/revisions/{pointed['revision_sha256']}.json"
    if named not in mks:
        return f"current.json names {named!r}, not one of this date's manifests"
    stamped = []
    for mk in mks:
        when = _created_at(bodies[mk])
        if when is None:
            return f"{mk} has no usable created_at"
        stamped.append((when, mk.rsplit("/", 1)[-1], mk))
    newest = max(stamped)[2]
    return {named, newest}


def plan_retired(archive: R2Archive, dataset: str, root: str,
                 sizes: dict[str, int],
                 retired: dict[str, str] | None = None) -> DatasetPlan:
    """Everything a retired dataset holds, pointers first, payloads last."""
    prefix = f"archive/manifests/{dataset}/"
    pointer_keys, manifest_keys = [], []
    dates: set[str] = set()
    for key in archive.list_keys(prefix):
        rest = key[len(prefix):]
        m = _ENTRY.fullmatch(rest)
        legacy = None if m else _LEGACY.fullmatch(rest)
        if not (m or legacy):
            continue  # a nested dataset's manifest, never this one's
        dates.add((m or legacy)["as_of"])
        (pointer_keys if m and not m["sha"] else manifest_keys).append(key)
    plan = DatasetPlan(dataset, sorted(dates), [], sorted(dates))
    for mk in manifest_keys:
        body = json.loads(archive.get_bytes(mk).decode("utf-8"))
        obj = str(body.get("object_key", "")) if isinstance(body, dict) else ""
        if not obj.startswith(f"{root}/"):
            plan.refused.append(f"{mk}: object_key {obj!r} is outside {root}/")
    # prices/yahoo's root holds nested datasets' payloads; each is planned
    # under its own entry, so they are not counted twice here.
    nested = tuple(f"{r}/" for r in (retired or {}).values() if r.startswith(f"{root}/"))
    payloads = [k for k in archive.list_keys(f"{root}/") if not k.startswith(nested)]
    plan.delete_keys = sorted(pointer_keys) + sorted(manifest_keys) + sorted(payloads)
    plan.delete_bytes = sum(sizes.get(k, 0) for k in plan.delete_keys)
    return plan


def deleted_from() -> tuple[str, ...]:
    """Every dataset that keeps some of its keys after a run: what the audit re-reads."""
    return tuple(RETAINED_DATASETS) + tuple(PROTECTED_KEEP_NEWEST) + tuple(PROTECTED_SUPERSEDED_ONLY)


def make_plan(archive: R2Archive,
              datasets: dict[str, str] = RETAINED_DATASETS,
              retired: dict[str, str] = RETIRED_DATASETS,
              thinned: dict[str, tuple[str, int]] | None = None,
              superseded_only: dict[str, str] | None = None) -> list[DatasetPlan]:
    thinned = PROTECTED_KEEP_NEWEST if thinned is None else thinned
    superseded_only = PROTECTED_SUPERSEDED_ONLY if superseded_only is None else superseded_only
    check_protected(datasets, retired, thinned)
    for ds in superseded_only:
        if not _protected(ds) or ds in thinned or ds in datasets or ds in retired:
            raise ValueError(f"{ds}: PROTECTED_SUPERSEDED_ONLY is for protected datasets in no other table")
    sizes = dict(archive.list_objects(""))
    return ([plan_dataset(archive, ds, root, sizes) for ds, root in datasets.items()]
            + [plan_dataset(archive, ds, root, sizes, keep_latest=n) for ds, (root, n) in thinned.items()]
            + [plan_dataset(archive, ds, root, sizes, keep_all=True) for ds, root in superseded_only.items()]
            + [plan_retired(archive, ds, root, sizes, retired) for ds, root in retired.items()])


def apply_plan(archive: R2Archive, plans: list[DatasetPlan]) -> int:
    deleted = 0
    for plan in plans:
        for key in plan.delete_keys:
            archive.delete(key)
            deleted += 1
    return deleted


def report(plans: list[DatasetPlan]) -> dict[str, Any]:
    return {
        "keep_daily": KEEP_DAILY,
        "delete_count": sum(len(p.delete_keys) for p in plans),
        "delete_bytes": sum(p.delete_bytes for p in plans),
        "datasets": {
            p.dataset: {
                "as_of_dates": len(p.as_of_dates),
                "keep": p.keep,
                "drop": p.drop,
                "delete_count": len(p.delete_keys),
                "delete_bytes": p.delete_bytes,
                "kept_payload_bytes": p.kept_bytes,
                "refused": p.refused,
                "superseded_revisions": len(p.superseded),
                "orphan_payloads": len(p.orphans),
                "skipped": p.skipped,
            }
            for p in plans
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--expect-deletes", type=int, default=None,
                    help="the delete count the dry run printed; required with --apply")
    ap.add_argument("--list", action="store_true", help="print every key to delete")
    ap.add_argument("--max-deletes", type=int, default=None,
                    help="refuse to apply a plan larger than this (the scheduled run passes "
                         f"{SCHEDULED_MAX_DELETES})")
    args = ap.parse_args()

    archive = R2Archive(R2Config.from_env())
    plans = make_plan(archive)
    rep = report(plans)
    for ds, row in rep["datasets"].items():
        if ds in RETIRED_DATASETS:
            print(f"RETIRE={ds} DATES={row['as_of_dates']} "
                  f"DELETE_KEYS={row['delete_count']} FREES={_mb(row['delete_bytes'])}")
            for why in row["refused"]:
                print(f"  REFUSED {why}")
            continue
        print(f"RETENTION={ds} DATES={row['as_of_dates']} KEEP={len(row['keep'])} "
              f"DROP={len(row['drop'])} DELETE_KEYS={row['delete_count']} "
              f"SUPERSEDED={row['superseded_revisions']} ORPHANS={row['orphan_payloads']} "
              f"FREES={_mb(row['delete_bytes'])} KEEPS={_mb(row['kept_payload_bytes'])}")
        print(f"  keep: {', '.join(row['keep'])}")
        if row["drop"]:
            print(f"  drop: {', '.join(row['drop'])}")
        for why in row["refused"]:
            print(f"  REFUSED {why}")
        for why in row["skipped"]:
            print(f"  SKIPPED {why}")
    if args.list:
        for p in plans:
            for key in p.delete_keys:
                print(f"  DELETE {key}")
    print(f"RETENTION_DELETE_COUNT={rep['delete_count']} "
          f"RETENTION_FREES={_mb(rep['delete_bytes'])}")

    if any(p.refused for p in plans):
        print("::error::some manifests point outside their dataset; nothing deleted")
        return 1
    if not args.apply:
        print("DRY RUN: nothing deleted. To apply: "
              f"--apply --expect-deletes {rep['delete_count']}")
        return 0
    if args.expect_deletes != rep["delete_count"]:
        print(f"::error::expected {args.expect_deletes} deletes, plan has "
              f"{rep['delete_count']}; the archive changed since the dry run. "
              "Nothing deleted.")
        return 1
    if args.max_deletes is not None and rep["delete_count"] > args.max_deletes:
        print(f"::error::the plan deletes {rep['delete_count']} keys, more than the "
              f"{args.max_deletes} a scheduled run may; nothing deleted. Read the plan, then "
              "dispatch the workflow with apply and that count.")
        return 1
    n = apply_plan(archive, plans)
    print(f"RETENTION_APPLIED deleted={n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
