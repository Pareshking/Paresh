"""S264 C12-015: a manifest names a release asset only when the caller says the release holds the same bytes.

Manifests used to record `release_tag` as given (default `data-latest`), `source_asset` as the local file's name
and `source_asset_sha256` as the revision's own sha256, though the publisher never uploads to or checks a release:
nse/closes_2y claimed `closes.parquet` on data-latest, whose asset is `nse_closes.parquet`, uploaded after the
R2 write. New manifests record `file_name`, and `release_tag` with `release_asset` only where the caller names
both (null otherwise). Manifests already in R2 keep their old fields, and re-publishing one of their revisions
still passes: these fields describe how the bytes got there, not what they are.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

from src.storage.r2 import R2ImmutableObjectExists
from tests import _r2_stub as stub
from tests._r2_stub import clean_counter  # noqa: F401  (an autouse fixture)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "archive/manifests/nse/closes_2y/2026-09-19/revisions/{sha}.json"
POINTER = "archive/manifests/nse/closes_2y/2026-09-19/current.json"


def _wire(monkeypatch, client: stub.Client) -> None:
    from src.storage import publish as storage_publish

    adapter = stub.archive(client)
    monkeypatch.setattr(storage_publish, "R2Archive", lambda _config: adapter)
    monkeypatch.setattr(storage_publish.R2Config, "from_env", classmethod(lambda cls: None))


def _closes(tmp_path) -> Path:
    path = tmp_path / "closes.parquet"
    pd.DataFrame({"Symbol": ["AAA"], "Close": [100.0]}, index=pd.to_datetime(["2026-09-19"])).to_parquet(path)
    return path


def _publish(path: Path, **kw) -> str:
    from src.storage.publish import publish

    return publish(path, dataset="nse/closes_2y", source="sync_nse_prices", key_root="archive/nse/closes_2y",
                   pipeline_version="test", **kw)


def _manifest(client: stub.Client, sha: str) -> dict:
    return json.loads(client.store[MANIFEST.format(sha=sha)])


def test_a_file_that_is_no_release_asset_records_its_name_and_no_release(monkeypatch, tmp_path):
    client = stub.Client()
    _wire(monkeypatch, client)
    sha = _publish(_closes(tmp_path))
    manifest = _manifest(client, sha)
    assert manifest["file_name"] == "closes.parquet"
    assert manifest["object_key"].endswith("/closes.parquet")
    assert manifest["release_tag"] is None and manifest["release_asset"] is None
    assert "source_asset" not in manifest and "source_asset_sha256" not in manifest


def test_a_named_release_asset_is_recorded_under_its_own_name(monkeypatch, tmp_path):
    client = stub.Client()
    _wire(monkeypatch, client)
    sha = _publish(_closes(tmp_path), release_tag="data-latest", release_asset="nse_closes.parquet")
    manifest = _manifest(client, sha)
    assert (manifest["file_name"], manifest["release_tag"], manifest["release_asset"]) == (
        "closes.parquet", "data-latest", "nse_closes.parquet")


@pytest.mark.parametrize("kw", [
    {"release_tag": "data-latest"},                       # the old default: a tag with no asset
    {"release_asset": "nse_closes.parquet"},
    {"release_tag": "", "release_asset": "nse_closes.parquet"},
    {"release_tag": "data-latest", "release_asset": "dir/nse_closes.parquet"},
])
def test_a_release_half_named_is_refused_before_any_r2_call(monkeypatch, tmp_path, kw):
    client = stub.Client()
    _wire(monkeypatch, client)
    with pytest.raises(ValueError, match="release_tag"):
        _publish(_closes(tmp_path), **kw)
    assert client.ops == []


def test_republishing_a_revision_whose_manifest_has_the_old_fields_keeps_it_and_passes(monkeypatch, tmp_path):
    """The case the finding held back: an as_of published before this change is published again."""
    client = stub.Client()
    _wire(monkeypatch, client)
    path = _closes(tmp_path)
    sha = _publish(path)
    key = MANIFEST.format(sha=sha)
    old = _manifest(client, sha)
    for field in ("file_name", "release_asset"):
        old.pop(field)
    old.update(release_tag="data-latest", source_asset="closes.parquet", source_asset_sha256=sha,
               pipeline_version="nse-closes-old")
    old_body = json.dumps(old, sort_keys=True, separators=(",", ":")).encode()
    client.store[key] = old_body
    del client.store[POINTER]

    assert _publish(path) == sha                        # no "Existing R2 manifest differs"
    assert client.store[key] == old_body                # the stored manifest is kept as first written
    pointer = json.loads(client.store[POINTER])
    assert pointer["revision_sha256"] == sha and pointer["pipeline_version"] == "nse-closes-old"


def test_republishing_with_a_release_named_this_time_keeps_the_first_manifest(monkeypatch, tmp_path):
    client = stub.Client()
    _wire(monkeypatch, client)
    path = _closes(tmp_path)
    sha = _publish(path)
    first = client.store[MANIFEST.format(sha=sha)]
    _publish(path, release_tag="data-latest", release_asset="nse_closes.parquet")
    assert client.store[MANIFEST.format(sha=sha)] == first


class _Existing:
    def __init__(self, existing):
        self.existing = existing

    def put_bytes(self, key, body, **_kw):
        raise R2ImmutableObjectExists(key)

    def get_bytes(self, key):
        return json.dumps(self.existing).encode()


def test_a_material_difference_is_still_refused_next_to_descriptive_ones():
    from src.storage.publish import DESCRIPTIVE_FIELDS, _publish_manifest

    existing = {"dataset": "x", "as_of": "2026-09-19", "sha256": "abc", "row_count": 1,
                "release_tag": "data-latest", "source_asset": "closes.parquet", "source_asset_sha256": "abc"}
    candidate = {"dataset": "x", "as_of": "2026-09-19", "sha256": "abc", "row_count": 2,
                 "file_name": "closes.parquet", "release_tag": None, "release_asset": None}
    with pytest.raises(RuntimeError, match="differs") as exc:
        _publish_manifest(_Existing(existing), candidate, "m.json")
    assert "row_count" in str(exc.value)
    assert not any(field in str(exc.value) for field in DESCRIPTIVE_FIELDS)
    # The identity fields never count as descriptive.
    assert not DESCRIPTIVE_FIELDS & {"dataset", "as_of", "sha256", "size_bytes", "object_key", "revision_sha256",
                                     "row_count", "symbol_count", "min_date", "max_date", "ranking_contract"}


def test_the_command_line_refuses_a_tag_without_its_asset(monkeypatch, tmp_path):
    from scripts import r2_publish

    monkeypatch.setattr(r2_publish, "publish", lambda *a, **k: pytest.fail("published"))
    monkeypatch.setattr(sys, "argv", ["r2_publish.py", "--path", str(tmp_path / "x.parquet"), "--dataset", "d/x",
                                      "--source", "s", "--key-root", "k", "--pipeline-version", "v",
                                      "--release-tag", "data-latest"])
    with pytest.raises(SystemExit) as exc:
        r2_publish.main()
    assert exc.value.code == 2


def test_the_command_line_passes_no_release_by_default(monkeypatch, tmp_path):
    from scripts import r2_publish

    seen = {}
    monkeypatch.setattr(r2_publish, "publish", lambda path, **kw: seen.update(kw))
    monkeypatch.setattr(sys, "argv", ["r2_publish.py", "--path", str(tmp_path / "x.parquet"), "--dataset", "d/x",
                                      "--source", "s", "--key-root", "k", "--pipeline-version", "v"])
    assert r2_publish.main() == 0
    assert seen["release_tag"] is None and seen["release_asset"] is None


# Each caller that names a release, with the asset the same job put on it (or took from it) before the R2 write.
NAMED = {
    ".github/workflows/nse_early_prices.yml": ['"$name.parquet"'],
    ".github/workflows/bse_daily.yml": ["bse_daily.parquet"],
    ".github/workflows/daily_sync.yml": ['"rankings_${SYS}.parquet"', "rankings.parquet"],
    ".github/workflows/nse_long_prices.yml": ['"nse_long_${kind}.parquet"'],
    ".github/workflows/screener_sync.yml": ["screener_prices.parquet"],
    ".github/workflows/r2_publish_release_asset.yml": ['"$ASSET"'],
}
NAMED[".github/workflows/nse_long_prices.yml"].append("own_test_tables.parquet")      # S395
NAMED[".github/workflows/nse_long_prices.yml"].append("own_test_opens.parquet")       # S425
NAMED[".github/workflows/own_test_tables.yml"] = ["own_test_tables.parquet"]
# Callers whose file is no release asset when the manifest is written.
UNNAMED = [
    ".github/workflows/nse_indices.yml", ".github/workflows/screener_earnings.yml",
    ".github/workflows/r2_observed_trading_sessions.yml", "scripts/publish_nse_closes.sh",
    "scripts/app_pack.py", "scripts/track_record_r2_copy.py", "src/engine/freeze_bundle.py",
    "scripts/import_nse_history.py", "scripts/nse_collect.py", "scripts/history_archive.py",
]


def test_every_caller_names_the_release_asset_or_no_release():
    for rel, assets in NAMED.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert re.findall(r'--release-asset ("[^"]*"|[^\s)]+)', text) == assets, rel
        assert text.count("--release-tag data-latest") == len(assets), rel
    for rel in UNNAMED:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert not re.search(r"--release-tag|release_tag=", text), rel
    # No other caller of the publisher is left unchecked.
    callers = {str(p.relative_to(ROOT)) for d in (".github/workflows", "scripts", "src")
               for p in (ROOT / d).rglob("*") if p.suffix in {".yml", ".sh", ".py"}
               and re.search(r"r2_publish\.py |storage\.publish import publish|r2_publish import publish",
                             p.read_text(encoding="utf-8", errors="ignore"))}
    assert callers == set(NAMED) | set(UNNAMED)
