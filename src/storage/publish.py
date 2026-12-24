"""Publish a validated production artifact to the canonical R2 archive.

Same-date source data can legitimately change (for example when a vendor
restates corporate-action-adjusted history). Therefore the archive is
content-addressed: every distinct byte-level source snapshot is immutable and
preserved as a revision. A mutable current pointer identifies the latest
validated revision for each dataset/date.

The library half of scripts/r2_publish.py, moved here so that a library module
(src/engine/freeze_bundle.py, the monthly freeze) does not import a script
(S264 C12-016); the script keeps the command line.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow.parquet as pq

from src.storage.manifest import build_manifest, canonical_json, sha256_file as _sha256_file
from src.storage.r2 import R2Archive, R2Config, R2ImmutableObjectExists


def _ranking_contract(path: Path) -> dict[str, Any] | None:
    metadata = pq.read_schema(path).metadata or {}
    raw = metadata.get(b"umiya_ranking_contract")
    if not raw:
        return None
    try:
        value = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    return value if isinstance(value, dict) else None


def describe_parquet(path: Path) -> dict[str, Any]:
    frame = pd.read_parquet(path)
    row_count = int(len(frame))
    symbol_count: int | None = None

    if "Symbol" in frame.columns:
        symbol_count = int(frame["Symbol"].astype(str).str.strip().nunique())
    elif isinstance(frame.columns, pd.MultiIndex):
        symbol_count = int(
            pd.Index(frame.columns.get_level_values(0).astype(str)).nunique()
        )

    min_date = max_date = None
    if isinstance(frame.index, pd.DatetimeIndex) and len(frame.index):
        dates = pd.DatetimeIndex(frame.index).normalize()
        min_date = str(dates.min().date())
        max_date = str(dates.max().date())
    elif "date" in frame.columns:
        dates = pd.to_datetime(frame["date"], errors="coerce").dropna()
        if not dates.empty:
            min_date = str(dates.min().date())
            max_date = str(dates.max().date())
    elif "as_of" in frame.columns:
        dates = pd.to_datetime(frame["as_of"], errors="coerce").dropna()
        if not dates.empty:
            max_date = str(dates.max().date())

    contract = _ranking_contract(path)
    if contract:
        symbol_count = symbol_count or len(contract.get("universe", []))
        max_date = max_date or str(contract.get("price_as_of") or "") or None

    if not max_date:
        raise RuntimeError(f"Cannot establish archive as_of for {path}")

    return {
        "as_of": max_date,
        "row_count": row_count,
        "symbol_count": symbol_count,
        "min_date": min_date,
        "max_date": max_date,
        "ranking_contract": contract,
    }


# How a revision's bytes reached R2, not what they are. A re-publication of an existing revision may
# differ in these and is accepted, keeping the manifest as first written: the bytes are already
# pinned by sha256, size_bytes and object_key (whose last part is the file name). Manifests written
# before S264 C12-015 carry `source_asset` (the local file name, not a release asset) and
# `source_asset_sha256` (always the revision's own sha256), and a `release_tag` that nothing checked;
# newer ones carry `file_name`, and `release_tag` with `release_asset` only where the caller names
# the release asset holding the same bytes (null otherwise). Both shapes stay readable.
DESCRIPTIVE_FIELDS = frozenset({
    "pipeline_version",
    "file_name",
    "release_tag",
    "release_asset",
    "source_asset",
    "source_asset_sha256",
})


def _immutable_manifest_contract(manifest: dict[str, Any]) -> dict[str, Any]:
    """Return manifest metadata that must remain stable for a revision."""
    return {key: value for key, value in manifest.items() if key != "created_at"}


def _publish_manifest(
    archive: R2Archive,
    manifest: dict[str, Any],
    key: str,
) -> dict[str, Any]:
    body = canonical_json(manifest)
    try:
        archive.put_bytes(key, body, content_type="application/json", immutable=True)
        print(f"MANIFEST PUBLISHED {key}")
        return manifest
    except R2ImmutableObjectExists as exc:
        existing = json.loads(archive.get_bytes(key).decode("utf-8"))
        existing_contract = _immutable_manifest_contract(existing)
        candidate_contract = _immutable_manifest_contract(manifest)
        differing = sorted(
            field
            for field in set(existing_contract) | set(candidate_contract)
            if existing_contract.get(field) != candidate_contract.get(field)
        )
        material = [field for field in differing if field not in DESCRIPTIVE_FIELDS]
        if material:
            raise RuntimeError(
                f"Existing R2 manifest differs for {key}: {', '.join(material)}"
            ) from exc
        print(
            f"MANIFEST ALREADY PRESENT + VERIFIED {key}"
            + (f"; preserving immutable metadata: {', '.join(differing)}" if differing else "")
        )
        return existing


def _publish_current(
    archive: R2Archive,
    *,
    dataset: str,
    as_of: str,
    revision_sha256: str,
    object_key: str,
    manifest_key: str,
    source: str,
    pipeline_version: str,
) -> None:
    key = f"archive/manifests/{dataset}/{as_of}/current.json"
    pointer = {
        "dataset": dataset,
        "as_of": as_of,
        "source": source,
        "revision_sha256": revision_sha256,
        "object_key": object_key,
        "manifest_key": manifest_key,
        "pipeline_version": pipeline_version,
    }
    # This pointer is intentionally mutable. The immutable revision and its
    # manifest are the historical evidence; current.json is only convenience
    # metadata identifying the latest accepted revision.
    archive.put_bytes(
        key,
        canonical_json(pointer),
        content_type="application/json",
        immutable=False,
    )
    print(f"CURRENT POINTER UPDATED {key} -> {revision_sha256}")


def _verify_publication(
    archive: R2Archive,
    *,
    manifest: dict[str, Any],
    manifest_key: str,
    current_key: str,
) -> None:
    """Re-read the complete publication contract from R2 and verify it.

    The payload itself is read back and hashed once, by
    ``put_file(verify=True)`` (or by ``verify_file`` on the
    already-present branch) *before* the manifest and the current pointer are
    written, so a byte-wrong upload never gets a pointer. This function
    therefore checks the metadata contract only; it used to call
    ``verify_file`` on the same key a second time, which downloaded every
    payload back twice (docs/archive/CALL_AND_STORAGE_AUDIT.md, C4).
    """
    remote_manifest = json.loads(archive.get_bytes(manifest_key).decode("utf-8"))
    for field in (
        "dataset", "as_of", "source", "schema_version", "row_count",
        "symbol_count", "min_date", "max_date", "size_bytes", "sha256",
        "object_key", "file_name", "release_tag", "release_asset",
        "source_asset", "source_asset_sha256",
        "revision_sha256", "pipeline_version", "ranking_contract",
    ):
        if remote_manifest.get(field) != manifest.get(field):
            raise RuntimeError(
                f"R2 manifest verification failed for {manifest_key}: {field}"
            )

    object_key = str(remote_manifest["object_key"])

    current = json.loads(archive.get_bytes(current_key).decode("utf-8"))
    expected_pointer = {
        "dataset": manifest["dataset"],
        "as_of": manifest["as_of"],
        "source": manifest["source"],
        "revision_sha256": manifest["revision_sha256"],
        "object_key": manifest["object_key"],
        "manifest_key": manifest_key,
    }
    for field, expected in expected_pointer.items():
        if current.get(field) != expected:
            raise RuntimeError(
                f"R2 current pointer verification failed for {current_key}: {field}"
            )

    print(
        f"R2 PUBLICATION VERIFIED: object={object_key} "
        f"manifest={manifest_key} pointer={current_key}"
    )


def _already_published(
    archive: R2Archive,
    *,
    current_key: str,
    revision_sha256: str,
    object_key: str,
    manifest_key: str,
) -> bool:
    """True when this dataset/as_of already points at these exact bytes, and both
    the object and the revision manifest the pointer names are still in R2.

    Four cheap calls (three HEADs and a small GET) in place of the nine a
    publication costs. Jobs that fire on unchanged data pass
    ``--skip-if-published`` (it was written for the evidence bootstrap, retired
    4 Dec 2026: 3.5 runs x 17 datasets, ~425 R2 operations a day that stored
    nothing - docs/archive/CALL_AND_STORAGE_AUDIT.md, C1). A genuine re-run after a data fix changes
    the bytes, so the revision SHA changes and nothing is skipped.
    """
    if not archive.exists(current_key):
        return False
    pointer = json.loads(archive.get_bytes(current_key).decode("utf-8"))
    if not (
        pointer.get("revision_sha256") == revision_sha256
        and pointer.get("object_key") == object_key
    ):
        return False
    # The pointer alone is not the publication: retention or a manual clean can
    # take the object or its manifest and leave current.json naming them, and a
    # skip then never repaired it (S264 C12-017). A missing one is published again.
    return archive.exists(object_key) and archive.exists(manifest_key)


def publish(
    path: Path,
    *,
    dataset: str,
    source: str,
    key_root: str,
    pipeline_version: str,
    release_tag: str | None = None,
    release_asset: str | None = None,
    skip_if_published: bool = False,
    as_of: str | None = None,
) -> str:
    """Publish one immutable revision; returns its sha256.

    `as_of` names the archive date explicitly instead of reading it from a
    parquet's dates: a non-parquet artifact (the monthly freeze bundle, S185, a
    zip filed under its month "YYYY-MM") needs it. Unset, behaviour is unchanged.

    `release_tag` and `release_asset` go together: the GitHub release, and the
    asset name on it, that already hold these same bytes (the caller uploaded or
    downloaded them before this call). Nothing here uploads to or checks the
    release. Leave both unset when the file is not a release asset: the manifest
    then records them as null (S264 C12-015). `file_name` is the local file's
    name, also the last part of the object key.
    """
    if (release_tag is None) != (release_asset is None):
        raise ValueError(
            "release_tag and release_asset are given together, or neither: "
            f"release_tag={release_tag!r}, release_asset={release_asset!r}"
        )
    if release_asset is not None and (not release_tag or not release_asset or "/" in release_asset):
        raise ValueError(
            "release_tag must be a tag and release_asset an asset's file name: "
            f"release_tag={release_tag!r}, release_asset={release_asset!r}"
        )
    if not path.is_file():
        raise FileNotFoundError(path)

    if as_of is None:
        description = describe_parquet(path)
        as_of = description["as_of"]
    else:
        description = {"as_of": as_of, "row_count": None, "symbol_count": None,
                       "min_date": None, "max_date": None, "ranking_contract": None}
    revision_sha256 = _sha256_file(path)
    object_key = (
        f"{key_root}/{as_of}/revisions/{revision_sha256}/{path.name}"
    )
    manifest_key = (
        f"archive/manifests/{dataset}/{as_of}/revisions/{revision_sha256}.json"
    )

    archive = R2Archive(R2Config.from_env())
    current_key = f"archive/manifests/{dataset}/{as_of}/current.json"

    if skip_if_published and _already_published(
        archive,
        current_key=current_key,
        revision_sha256=revision_sha256,
        object_key=object_key,
        manifest_key=manifest_key,
    ):
        print(
            f"ALREADY PUBLISHED, NOTHING TO DO {dataset} as_of={as_of} "
            f"revision={revision_sha256}"
        )
        return revision_sha256

    try:
        archive.put_file(
            object_key,
            path,
            content_type="application/octet-stream",
            immutable=True,
            verify=True,
        )
        print(f"PUBLISHED {object_key}")
    except R2ImmutableObjectExists:
        archive.verify_file(object_key, path)
        print(f"REVISION ALREADY PRESENT + VERIFIED {object_key}")

    manifest = build_manifest(
        path,
        dataset=dataset,
        as_of=as_of,
        source=source,
        pipeline_version=pipeline_version,
        row_count=description["row_count"],
        symbol_count=description["symbol_count"],
        min_date=description["min_date"],
        max_date=description["max_date"],
        extra={
            "object_key": object_key,
            "file_name": path.name,
            "release_tag": release_tag,
            "release_asset": release_asset,
            "revision_sha256": revision_sha256,
        },
    )
    if description["ranking_contract"] is not None:
        manifest["ranking_contract"] = description["ranking_contract"]

    manifest = _publish_manifest(archive, manifest, manifest_key)
    _publish_current(
        archive,
        dataset=dataset,
        as_of=as_of,
        revision_sha256=revision_sha256,
        object_key=object_key,
        manifest_key=manifest_key,
        source=source,
        pipeline_version=manifest["pipeline_version"],
    )
    _verify_publication(
        archive,
        manifest=manifest,
        manifest_key=manifest_key,
        current_key=current_key,
    )
    return revision_sha256
