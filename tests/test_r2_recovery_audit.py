from pathlib import Path

from scripts import r2_recovery_audit

ROOT = Path(__file__).resolve().parents[1]

def test_recovery_revalidates_every_current_pointer():
    class FakeArchive:
        def list_keys(self, prefix):
            return iter(["archive/manifests/prices/screener/2026-09-21/current.json"])

    class FakeReader:
        def __init__(self, archive):
            pass
        def resolve_current(self, dataset, as_of):
            class Ref:
                revision_sha256 = "a" * 64
            return Ref()
        def read_bytes(self, ref):
            return b"payload"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        result = r2_recovery_audit.audit_recovery(FakeArchive())
    finally:
        r2_recovery_audit.R2DatasetReader = old

    assert result["status"] == "PASS"
    assert result["current_pointers"] == 1
    assert result["verified"][0]["dataset"] == "prices/screener"
    assert result["verified"][0]["size_bytes"] == 7


def test_recovery_revalidates_every_immutable_revision():
    class FakeArchive:
        def list_keys(self, prefix):
            return iter([
                "archive/manifests/prices/screener/2026-09-21/revisions/" + "b" * 64 + ".json",
                "archive/manifests/prices/screener/2026-09-21/current.json",
            ])

    class FakeReader:
        def __init__(self, archive):
            pass
        def resolve_revision(self, dataset, as_of, revision_sha256):
            class Ref:
                pass
            ref = Ref()
            ref.revision_sha256 = revision_sha256
            return ref
        def resolve_current(self, dataset, as_of):
            class Ref:
                revision_sha256 = "b" * 64
            return Ref()
        def read_bytes(self, ref):
            return b"payload"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        result = r2_recovery_audit.audit_recovery(FakeArchive())
    finally:
        r2_recovery_audit.R2DatasetReader = old

    assert result["immutable_revisions"] == 1
    assert len(result["immutable_verified"]) == 1
    assert result["immutable_verified"][0]["revision_sha256"] == "b" * 64



def test_manifest_contract_excludes_only_creation_timestamp():
    from scripts.r2_publish import _immutable_manifest_contract
    manifest = {
        "dataset": "d",
        "pipeline_version": "v1",
        "ranking_contract": {"universe": ["A"]},
        "created_at": "2026-09-22T00:00:00+00:00",
    }
    contract = _immutable_manifest_contract(manifest)
    assert "created_at" not in contract
    assert contract["pipeline_version"] == "v1"
    assert contract["ranking_contract"] == {"universe": ["A"]}


def _run_with(reader_cls, keys):
    class FakeArchive:
        def list_keys(self, prefix):
            return iter(keys)

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = reader_cls
    try:
        return r2_recovery_audit.audit_recovery(FakeArchive())
    finally:
        r2_recovery_audit.R2DatasetReader = old


class _Ref:
    def __init__(self, sha):
        self.revision_sha256 = sha


def test_an_unreadable_revision_fails_the_audit_instead_of_passing():
    """The audit gates every retention delete; a payload that no longer reads
    (deleted, truncated, SHA mismatch) must stop it, never be reported PASS."""
    import pytest

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, sha):
            return _Ref(sha)

        def read_bytes(self, ref):
            raise FileNotFoundError("payload missing")

    key = "archive/manifests/prices/screener/2026-09-21/revisions/" + "c" * 64 + ".json"
    with pytest.raises(FileNotFoundError):
        _run_with(Reader, [key])


def test_a_malformed_revision_key_fails_the_audit():
    import pytest

    key = "archive/manifests/prices/screener/2026-09-21/revisions/short.json"
    with pytest.raises(RuntimeError, match="Invalid immutable manifest"):
        _run_with(lambda archive: None, [key])


def test_nested_dataset_names_are_resolved_whole():
    """prices/screener/bootstrap must not be read as prices/screener (or prices)."""
    seen = []

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, sha):
            seen.append((dataset, as_of))
            return _Ref(sha)

        def read_bytes(self, ref):
            return b"x"

    key = "archive/manifests/prices/screener/bootstrap/2026-09-21/revisions/" + "d" * 64 + ".json"
    result = _run_with(Reader, [key])
    assert seen == [("prices/screener/bootstrap", "2026-09-21")]
    assert result["status"] == "PASS"


def test_scope_keeps_only_the_named_datasets_not_their_nested_ones():
    k = "archive/manifests/{}/2026-09-25/current.json".format
    scope = ("prices/screener", "app/prices_extra")
    assert r2_recovery_audit._in_scope(k("prices/screener"), scope)
    assert r2_recovery_audit._in_scope(k("app/prices_extra"), scope)
    assert not r2_recovery_audit._in_scope(k("prices/screener/bootstrap"), scope)
    assert not r2_recovery_audit._in_scope(k("nse/prices_daily"), scope)
    assert r2_recovery_audit._in_scope(k("nse/prices_daily"), None)


# --- A3: the weekly run downloads only what can still change (owner, 15 Nov 2026) ---

from datetime import date as _date  # noqa: E402

_M = "archive/manifests/"


def _rev(ds, as_of, c):
    return f"{_M}{ds}/{as_of}/revisions/{c * 64}.json"


def test_the_full_read_set_is_the_last_days_and_each_datasets_newest_date():
    keys = [_rev("prices/nse", "2026-01-05", "a"), _rev("prices/nse", "2026-11-10", "b"),
            _rev("prices/nse", "2026-11-15", "c"), _rev("rankings/s750", "2026-03-31", "d"),
            f"{_M}prices/nse/2026-01-05/current.json"]
    got = r2_recovery_audit.full_read_set(keys, _date(2026, 11, 16), 14)
    assert got == {("prices/nse", "2026-11-10"), ("prices/nse", "2026-11-15"),
                   ("rankings/s750", "2026-03-31")}              # newest of a dataset, however old
    assert ("prices/nse", "2026-01-05") in r2_recovery_audit.full_read_set(keys, _date(2026, 11, 16), None)


def test_an_old_revision_is_resolved_and_size_checked_but_not_downloaded():
    keys = [_rev("prices/nse", "2026-01-05", "a"), _rev("prices/nse", "2026-11-15", "b")]
    downloaded = []

    class FakeArchive:
        def list_keys(self, prefix):
            return iter(keys)

    class FakeReader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, revision_sha256):
            ref = type("Ref", (), {})()
            ref.revision_sha256, ref.manifest = revision_sha256, {"size_bytes": 9}
            return ref

        def read_bytes(self, ref):
            downloaded.append(ref.revision_sha256)
            return b"payload!!"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        out = r2_recovery_audit.audit_recovery(FakeArchive(), full_days=14, today=_date(2026, 11, 16))
    finally:
        r2_recovery_audit.R2DatasetReader = old
    assert downloaded == ["b" * 64]                              # only the recent one
    assert out["immutable_revisions"] == 2 and out["downloaded_in_full"] == 1
    checked = {r["as_of"]: r["checked"] for r in out["immutable_verified"]}
    assert checked == {"2026-01-05": "manifest+size", "2026-11-15": "sha256"}


def test_the_weekly_run_is_bounded_and_a_full_run_can_still_be_asked_for():
    import yaml
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "r2_recovery_audit.yml").read_text(encoding="utf-8"))
    on = wf.get("on", wf.get(True))
    assert "full" in on["workflow_dispatch"]["inputs"]
    step = wf["jobs"]["recovery"]["steps"][-1]
    # The input reaches the shell through env, never spliced into the script (S264 K01-010).
    assert step["env"]["IN_FULL"] == "${{ inputs.full }}" and "inputs." not in step["run"]
    assert '"$IN_FULL" = "true" ]; then\n  python scripts/r2_recovery_audit.py --json --full\n' in step["run"]


def test_a_pointer_whose_revision_was_downloaded_is_not_downloaded_again():
    keys = [_rev("bse/daily", "2026-11-06", "a"), f"{_M}bse/daily/2026-11-06/current.json"]
    downloaded = []

    class FakeArchive:
        def list_keys(self, prefix):
            return iter(keys)

    class FakeReader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, revision_sha256):
            ref = type("Ref", (), {})()
            ref.revision_sha256, ref.manifest = revision_sha256, {"size_bytes": 9}
            return ref

        def resolve_current(self, dataset, as_of):
            return self.resolve_revision(dataset, as_of, "a" * 64)

        def read_bytes(self, ref):
            downloaded.append(ref.revision_sha256)
            return b"payload!!"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        out = r2_recovery_audit.audit_recovery(FakeArchive(), full_days=14, today=_date(2026, 11, 16))
    finally:
        r2_recovery_audit.R2DatasetReader = old
    assert downloaded == ["a" * 64]                              # once, not twice (334 MiB for bse/daily)
    assert out["verified"][0]["checked"] == "sha256 (as its revision)"
    assert out["current_pointers"] == 1 and out["immutable_revisions"] == 1


# --- S264 C12-018: the monthly record freezes are filed under a month as_of ---

import hashlib  # noqa: E402
import json  # noqa: E402

_FREEZE = "record/freezes/750"          # src.engine.freeze_bundle.dataset("750")


class _Bucket:
    """An R2 bucket in memory, read through the real R2DatasetReader."""

    def __init__(self):
        self.store: dict[str, bytes] = {}

    def add(self, dataset, as_of, body, created_at="2026-12-01T03:00:00+00:00"):
        sha = hashlib.sha256(body).hexdigest()
        obj = f"archive/{dataset}/{as_of}/revisions/{sha}/freeze.zip"
        manifest_key = f"{_M}{dataset}/{as_of}/revisions/{sha}.json"
        manifest = {"schema_version": 1, "dataset": dataset, "as_of": as_of, "sha256": sha,
                    "revision_sha256": sha, "size_bytes": len(body), "object_key": obj,
                    "created_at": created_at}
        self.store[obj] = body
        self.store[manifest_key] = json.dumps(manifest).encode()
        self.store[f"{_M}{dataset}/{as_of}/current.json"] = json.dumps(
            {"dataset": dataset, "as_of": as_of, "revision_sha256": sha,
             "manifest_key": manifest_key, "object_key": obj}).encode()
        return sha

    def list_keys(self, prefix):
        return iter(sorted(k for k in self.store if k.startswith(prefix)))

    def get_bytes(self, key):
        return self.store[key]

    def head(self, key):
        return {"ContentLength": len(self.store[key])}


def test_the_unscoped_audit_reads_a_month_freeze_with_the_real_reader():
    """It raised on the first freeze manifest: resolve_revision took only YYYY-MM-DD."""
    bucket = _Bucket()
    bucket.add("prices/nse", "2026-11-30", b"daily closes")
    body = b"the November book's evidence"
    sha = bucket.add(_FREEZE, "2026-11", body)
    out = r2_recovery_audit.audit_recovery(bucket, full_days=None)
    assert out["status"] == "PASS"
    assert out["immutable_revisions"] == 2 and out["current_pointers"] == 2
    freeze = [r for r in out["immutable_verified"] if r["dataset"] == _FREEZE]
    assert freeze == [{"dataset": _FREEZE, "as_of": "2026-11", "revision_sha256": sha,
                       "size_bytes": len(body), "checked": "sha256"}]


def test_the_complete_audit_downloads_the_freeze_bundles():
    """`--full` (full_days=None) never downloaded them: only 10-character dates counted as an as_of."""
    keys = [_rev(_FREEZE, "2026-10", "a"), _rev(_FREEZE, "2026-11", "b"),
            _rev("prices/nse", "2026-11-30", "c")]
    assert r2_recovery_audit._key_parts(keys[0]) == (_FREEZE, "2026-10")
    assert r2_recovery_audit.full_read_set(keys, _date(2026, 12, 2), None) == {
        (_FREEZE, "2026-10"), (_FREEZE, "2026-11"), ("prices/nse", "2026-11-30")}
    downloaded = []

    class FakeArchive:
        def list_keys(self, prefix):
            return iter(keys)

    class FakeReader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, revision_sha256):
            ref = type("Ref", (), {})()
            ref.revision_sha256, ref.manifest = revision_sha256, {"size_bytes": 1}
            return ref

        def read_bytes(self, ref):
            downloaded.append(ref.revision_sha256)
            return b"x"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        out = r2_recovery_audit.audit_recovery(FakeArchive(), full_days=None)
    finally:
        r2_recovery_audit.R2DatasetReader = old
    assert sorted(downloaded) == ["a" * 64, "b" * 64, "c" * 64]
    assert {r["checked"] for r in out["immutable_verified"]} == {"sha256"}


def test_a_month_is_as_recent_as_its_last_day_in_the_bounded_run():
    keys = [_rev(_FREEZE, "2026-09", "a"), _rev(_FREEZE, "2026-10", "b"), _rev(_FREEZE, "2026-11", "c")]
    # 35 days before 2 Dec is 28 Oct: October (to the 31st) is inside, September is not.
    got = r2_recovery_audit.full_read_set(keys, _date(2026, 12, 2), 35)
    assert got == {(_FREEZE, "2026-10"), (_FREEZE, "2026-11")}


def test_the_scope_takes_a_freeze_dataset_by_its_month():
    k = f"{_M}{_FREEZE}/2026-11/current.json"
    assert r2_recovery_audit._in_scope(k, (_FREEZE,))
    assert not r2_recovery_audit._in_scope(k, ("record/freezes",))   # a parent is not the dataset


# --- S264 C12-021: a payload no manifest names is reported, never deleted here ---

def _payload(root, as_of, c, name="data.parquet"):
    return f"{root}/{as_of}/revisions/{c * 64}/{name}"


def test_a_payload_whose_manifest_is_gone_is_reported_on_a_kept_date_too():
    """Retention found orphans only on the dates it drops; a superseded revision's payload on a kept date, left by a
    run stopped between its manifest and its payload, stayed unseen, and this audit read only archive/manifests/."""
    root = "archive/nse/daily"
    kept, newest = _payload(root, "2026-11-02", "a"), _payload(root, "2026-11-30", "c")
    orphan = _payload(root, "2026-11-02", "b")            # its manifest was deleted, the payload was not
    in_flight = _payload(root, "2026-12-01", "d")         # a publish writes its payload before its manifest
    named_elsewhere = _payload(root, "2026-11-03", "e")   # a manifest outside the audit's scope names it
    nested = _payload(root + "/bootstrap", "2026-11-02", "f")   # another dataset's root
    manifests = [_rev("nse/daily", "2026-11-02", "a"), _rev("nse/daily", "2026-11-30", "c"),
                 _rev("nse/other", "2026-11-03", "e")]
    payloads = [kept, orphan, newest, in_flight, named_elsewhere, nested]
    listed = []

    class FakeArchive:
        def list_keys(self, prefix):
            listed.append(prefix)
            return iter([k for k in manifests + payloads if k.startswith(prefix)])

    class FakeReader:
        def __init__(self, archive):
            pass

        def resolve_revision(self, dataset, as_of, sha):
            ref = _Ref(sha)
            ref.object_key, ref.manifest = _payload(root, as_of, sha[0]), {"size_bytes": 1}
            return ref

        def read_bytes(self, ref):
            return b"x"

    old = r2_recovery_audit.R2DatasetReader
    r2_recovery_audit.R2DatasetReader = FakeReader
    try:
        result = r2_recovery_audit.audit_recovery(FakeArchive(), ("nse/daily",))
    finally:
        r2_recovery_audit.R2DatasetReader = old
    assert result["orphan_payloads"] == [orphan]
    assert result["status"] == "PASS"                     # reported, not judged: nothing is deleted here
    assert f"{root}/" in listed


def test_the_orphans_are_warned_on_stderr_so_the_json_stays_one_document(capsys):
    r2_recovery_audit._warn_orphans([f"k{i}" for i in range(22)], shown=20)
    err = capsys.readouterr().err.splitlines()
    assert len(err) == 21 and err[0].startswith("::warning::") and "2 more" in err[-1]
