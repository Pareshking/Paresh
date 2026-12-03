"""Tests for the manifest-pinned R2 dataset reader."""

import json

import pytest

from src.storage.manifest import sha256_bytes
from src.storage.reader import R2DatasetIntegrityError, R2DatasetReader


class FakeArchive:
    def __init__(self, objects):
        self.objects = dict(objects)

    def get_bytes(self, key):
        return self.objects[key]

    def head(self, key):
        return {"ContentLength": len(self.objects[key])}

    def list_keys(self, prefix=""):
        return iter(sorted(k for k in self.objects if k.startswith(prefix)))


def _archive_for_current(body=b"parquet-bytes"):
    sha = sha256_bytes(body)
    dataset = "trading_sessions/observed"
    as_of = "2026-09-21"
    object_key = (
        "archive/trading_days/observed/2026-09-21/revisions/"
        f"{sha}/trading_sessions_observed.parquet"
    )
    manifest_key = (
        "archive/manifests/trading_sessions/observed/2026-09-21/revisions/"
        f"{sha}.json"
    )
    pointer_key = "archive/manifests/trading_sessions/observed/2026-09-21/current.json"
    manifest = {
        "dataset": dataset,
        "as_of": as_of,
        "schema_version": 1,
        "sha256": sha,
        "revision_sha256": sha,
        "size_bytes": len(body),
        "object_key": object_key,
        "created_at": "2026-09-21T00:00:00Z",
    }
    pointer = {
        "dataset": dataset,
        "as_of": as_of,
        "revision_sha256": sha,
        "object_key": object_key,
        "manifest_key": manifest_key,
    }
    return FakeArchive(
        {
            pointer_key: json.dumps(pointer).encode(),
            manifest_key: json.dumps(manifest).encode(),
            object_key: body,
        }
    ), dataset, as_of, sha


def test_reader_resolves_current_pointer_and_validates_head_and_sha():
    archive, dataset, as_of, sha = _archive_for_current()
    reader = R2DatasetReader(archive)

    ref = reader.resolve_current(dataset, as_of=as_of)

    assert ref.revision_sha256 == sha
    assert ref.as_of == as_of
    assert ref.manifest["object_key"] == ref.object_key
    assert reader.read_bytes(ref) == b"parquet-bytes"


def test_reader_resolves_current_without_explicit_as_of():
    archive, dataset, as_of, _ = _archive_for_current()
    reader = R2DatasetReader(archive)

    ref = reader.resolve_current(dataset)

    assert ref.as_of == as_of


def test_reader_rejects_object_hash_mismatch():
    archive, dataset, as_of, _ = _archive_for_current(body=b"correct")
    pointer = next(k for k in archive.objects if k.endswith("/current.json"))
    payload = json.loads(archive.objects[pointer])
    archive.objects[payload["object_key"]] = b"wrong!!"

    reader = R2DatasetReader(archive)
    ref = reader.resolve_current(dataset, as_of=as_of)

    with pytest.raises(R2DatasetIntegrityError, match="SHA mismatch"):
        reader.read_bytes(ref)


def test_reader_rejects_manifest_revision_mismatch():
    archive, dataset, as_of, _ = _archive_for_current()
    manifest_key = next(k for k in archive.objects if "/revisions/" in k and k.endswith(".json"))
    manifest = json.loads(archive.objects[manifest_key])
    manifest["revision_sha256"] = "0" * 64
    archive.objects[manifest_key] = json.dumps(manifest).encode()

    reader = R2DatasetReader(archive)
    with pytest.raises(R2DatasetIntegrityError, match="manifest .*SHA"):
        reader.resolve_current(dataset, as_of=as_of)


def test_reader_rejects_invalid_manifest_as_of():
    archive, dataset, as_of, _ = _archive_for_current()
    manifest_key = next(k for k in archive.objects if "/revisions/" in k and k.endswith(".json"))
    manifest = json.loads(archive.objects[manifest_key])
    manifest["as_of"] = "2026-09-21T00:00:00"
    archive.objects[manifest_key] = json.dumps(manifest).encode()
    with pytest.raises(R2DatasetIntegrityError, match="invalid as_of"):
        R2DatasetReader(archive).resolve_current(dataset, as_of=as_of)


def test_reader_rejects_missing_manifest_created_at():
    archive, dataset, as_of, _ = _archive_for_current()
    manifest_key = next(k for k in archive.objects if "/revisions/" in k and k.endswith(".json"))
    manifest = json.loads(archive.objects[manifest_key])
    manifest.pop("created_at", None)
    archive.objects[manifest_key] = json.dumps(manifest).encode()
    with pytest.raises(R2DatasetIntegrityError, match="created_at"):
        R2DatasetReader(archive).resolve_current(dataset, as_of=as_of)


def _objects_for(dataset, as_of, body):
    sha = sha256_bytes(body)
    object_key = f"archive/{dataset}/{as_of}/revisions/{sha}/data.parquet"
    manifest_key = f"archive/manifests/{dataset}/{as_of}/revisions/{sha}.json"
    manifest = {
        "dataset": dataset, "as_of": as_of, "schema_version": 1,
        "sha256": sha, "revision_sha256": sha, "size_bytes": len(body),
        "object_key": object_key, "created_at": f"{as_of}T00:00:00Z",
    }
    pointer = {
        "dataset": dataset, "as_of": as_of, "revision_sha256": sha,
        "object_key": object_key, "manifest_key": manifest_key,
    }
    return {
        f"archive/manifests/{dataset}/{as_of}/current.json": json.dumps(pointer).encode(),
        manifest_key: json.dumps(manifest).encode(),
        object_key: body,
    }


def test_reader_ignores_a_nested_datasets_pointers():
    """prices/screener must not resolve to a pointer of prices/screener/bootstrap.

    The manifest listing is a prefix match and a nested name sorts after every
    date, so the nested dataset's pointer used to win and fail the dataset
    check. Found on prices/yahoo and prices/yahoo/raw (retired 2 Oct 2026); the
    live nested pair is the one used here (S264 T03-003).
    """
    objects = {}
    objects.update(_objects_for("prices/screener", "2026-09-24", b"adjusted"))
    objects.update(_objects_for("prices/screener/bootstrap", "2026-09-21", b"raw"))
    reader = R2DatasetReader(FakeArchive(objects))

    parent = reader.resolve_current("prices/screener")
    assert (parent.dataset, parent.as_of) == ("prices/screener", "2026-09-24")
    assert reader.read_bytes(parent) == b"adjusted"

    nested = reader.resolve_current("prices/screener/bootstrap")
    assert (nested.dataset, nested.as_of) == ("prices/screener/bootstrap", "2026-09-21")


def test_reader_rejects_a_pointer_that_disagrees_with_its_manifest():
    objects = _objects_for("prices/screener", "2026-09-24", b"adjusted")
    key = "archive/manifests/prices/screener/2026-09-24/current.json"
    pointer = json.loads(objects[key])
    pointer["object_key"] = "archive/somewhere/else.parquet"
    objects[key] = json.dumps(pointer).encode()
    objects["archive/somewhere/else.parquet"] = b"adjusted"
    with pytest.raises(R2DatasetIntegrityError, match="object_key mismatch"):
        R2DatasetReader(FakeArchive(objects)).resolve_current("prices/screener")


def _month_archive(as_of: str, body=b"zip-bytes"):
    # The monthly record freezes are filed by month (freeze_bundle.publish passes
    # as_of=month): archive/manifests/record/freezes/<system>/<YYYY-MM>/...
    sha = sha256_bytes(body)
    dataset = "record/freezes/750"
    object_key = f"archive/record/freezes/750/{as_of}/revisions/{sha}/freeze_750_{as_of}.zip"
    manifest_key = f"archive/manifests/{dataset}/{as_of}/revisions/{sha}.json"
    manifest = {"dataset": dataset, "as_of": as_of, "schema_version": 1, "sha256": sha,
                "revision_sha256": sha, "size_bytes": len(body), "object_key": object_key,
                "created_at": "2026-12-01T17:58:30Z"}
    pointer = {"dataset": dataset, "as_of": as_of, "revision_sha256": sha,
               "object_key": object_key, "manifest_key": manifest_key}
    return FakeArchive({f"archive/manifests/{dataset}/{as_of}/current.json": json.dumps(pointer).encode(),
                        manifest_key: json.dumps(manifest).encode(), object_key: body}), dataset


def test_reader_reads_a_month_filed_freeze_bundle():
    # 1 Dec 2026: the replay step's first run failed "manifest has invalid as_of" on
    # every November bundle, because the reader accepted only a day.
    archive, dataset = _month_archive("2026-11")
    reader = R2DatasetReader(archive)
    assert reader.read_bytes(reader.resolve_current(dataset, as_of="2026-11")) == b"zip-bytes"


@pytest.mark.parametrize("bad", ["2026-13", "2026-1", "202611", "2026-W4"])
def test_reader_still_rejects_a_malformed_month(bad):
    archive, dataset = _month_archive(bad)
    with pytest.raises(R2DatasetIntegrityError, match="invalid as_of"):
        R2DatasetReader(archive).resolve_current(dataset, as_of=bad)
