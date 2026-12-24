"""The app pack (S172 (b), owner 26 Nov 2026: "Stop commit and save everything in R2")."""

import sys
from pathlib import Path

import pytest

from src.loaders import app_pack as ap
from src.loaders import app_source

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import app_pack as writer  # noqa: E402


class _Ref:
    def __init__(self, sha):
        self.revision_sha256 = sha


class FakeR2:
    """Just enough of R2DatasetReader: one dataset, a current revision or none."""

    def __init__(self, body=None):
        self.body = body

    def resolve_current(self, dataset):
        assert dataset == ap.DATASET
        if self.body is None:
            raise FileNotFoundError(dataset)
        return _Ref(ap.sha256(self.body))

    def read_bytes(self, ref):
        return self.body


@pytest.fixture(autouse=True)
def _fresh(monkeypatch, tmp_path):
    monkeypatch.setitem(ap.__dict__, "_STATE", {"dir": None, "revision": None, "checked": 0.0, "files": {}})
    monkeypatch.setenv("APP_PACK_DIR", str(tmp_path / "packdir"))
    monkeypatch.delenv(ap.OFF_ENV, raising=False)       # a job's switch (X00-014) must not reach these tests
    app_source.UNREACHED.discard(ap.LABEL)


def test_every_listed_file_is_committed_and_none_is_a_reference_table_or_ledger():
    # 36 since S296 (9 Dec 2026) took out data/screener_pending_history.json: no page reads it now.
    assert len(ap.FILES) == len(set(ap.FILES)) == 36
    for rel in ap.FILES:
        assert (ROOT / rel).is_file(), rel
        assert not rel.startswith("data/track_record"), rel
        assert rel == "data/reference/screener_earnings.csv" or not rel.startswith("data/reference/"), rel


def test_the_pack_is_deterministic_and_checked_file_by_file():
    body = ap.build(ROOT)
    assert body == ap.build(ROOT)
    files = ap.unpack(body)
    assert set(files) == set(ap.FILES)
    assert files["data/benchmarks.csv"] == (ROOT / "data/benchmarks.csv").read_bytes()


def test_a_pack_whose_bytes_differ_from_its_list_is_refused(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("date,x\n2026-11-25,1\n")
    import io
    import zipfile

    good = zipfile.ZipFile(io.BytesIO(ap.build(tmp_path, files=("data/benchmarks.csv",))))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:            # the same list, other bytes for the file
        z.writestr(ap.MANIFEST, good.read(ap.MANIFEST))
        z.writestr("data/benchmarks.csv", b"date,x\n2026-11-25,9\n")
    tampered = out.getvalue()
    with pytest.raises(ap.PackError):
        ap.unpack(tampered)


def test_resolve_serves_the_packs_copy_and_leaves_other_paths_alone(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("from the pack\n")
    body = ap.build(tmp_path, files=("data/benchmarks.csv",))
    assert ap.refresh(FakeR2(body), force=True) == ap.sha256(body)
    got = ap.resolve(str(ROOT / "data/benchmarks.csv"))
    assert isinstance(got, str) and Path(got).read_text() == "from the pack\n"
    got = ap.resolve(ROOT / "data/benchmarks.csv")
    assert isinstance(got, Path)
    # Not in the pack: the path as given.
    assert ap.resolve(ROOT / "data/benchmark_indices.csv") == ROOT / "data/benchmark_indices.csv"
    # Not a pack file at all (a ledger stays in git).
    assert ap.resolve(ROOT / "data/track_record.json") == ROOT / "data/track_record.json"
    assert ap.LABEL not in app_source.UNREACHED


def test_no_pack_yet_serves_the_committed_files_without_the_backup_note():
    assert ap.refresh(FakeR2(None), force=True) is None
    assert ap.resolve(ROOT / "data/benchmarks.csv") == ROOT / "data/benchmarks.csv"
    assert ap.LABEL not in app_source.UNREACHED


def test_a_broken_pack_serves_the_committed_files_with_the_backup_note():
    assert ap.refresh(FakeR2(b"not a zip"), force=True) is None
    assert ap.resolve(ROOT / "data/benchmarks.csv") == ROOT / "data/benchmarks.csv"
    assert ap.LABEL in app_source.UNREACHED


def test_without_r2_keys_nothing_is_asked(monkeypatch):
    monkeypatch.setattr(app_source, "r2_config", lambda: None)
    assert ap.resolve(ROOT / "data/benchmarks.csv") == ROOT / "data/benchmarks.csv"


def test_the_writer_publishes_only_a_changed_pack_and_checks_it_against_the_checkout():
    store = FakeR2(None)
    published = []

    def publish(path, **kw):
        published.append(kw)
        store.body = Path(path).read_bytes()

    assert writer.run(store, publish, root=ROOT, today="2026-11-26") == []
    assert len(published) == 1 and published[0]["dataset"] == ap.DATASET and published[0]["as_of"] == "2026-11-26"
    assert writer.run(store, publish, root=ROOT) == []          # unchanged: nothing written
    assert len(published) == 1


def test_the_writer_fails_when_r2_holds_other_bytes(tmp_path):
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("old\n")
    stale = FakeR2(ap.build(tmp_path, files=("data/benchmarks.csv",)))
    bad = writer.run(stale, lambda *a, **k: None, root=ROOT, check_only=True)
    assert "data/benchmarks.csv" in bad


def test_an_undated_publish_is_stamped_with_market_time_s_ist_today(monkeypatch):
    # S264 C10-008: the writer kept its own fixed +5:30 ist_today; it now imports market_time's.
    import ast
    from datetime import date

    from src.core import market_time

    tree = ast.parse((ROOT / "scripts/app_pack.py").read_text(encoding="utf-8"))
    assert "ist_today" not in {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    assert writer.ist_today is market_time.ist_today
    monkeypatch.setattr(writer, "ist_today", lambda: date(2026, 11, 27))
    store, published = FakeR2(None), []

    def publish(path, **kw):
        published.append(kw)
        store.body = Path(path).read_bytes()

    assert writer.run(store, publish, root=ROOT) == []
    assert published[0]["as_of"] == "2026-11-27"


def test_a_replaced_pack_is_reported_once_so_app_py_clears_the_cached_loaders(tmp_path):
    """S303 F2: only a held pack replaced by another one; not the first pack, not the same pack again."""
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("first\n")
    first = ap.build(tmp_path, files=("data/benchmarks.csv",))
    ap.refresh(FakeR2(first), force=True)
    assert ap.take_replaced() is False                  # the first pack a process holds clears nothing
    ap.refresh(FakeR2(first), force=True)
    assert ap.take_replaced() is False                  # the same pack again
    (tmp_path / "data/benchmarks.csv").write_text("second\n")
    second = ap.build(tmp_path, files=("data/benchmarks.csv",))
    ap.refresh(FakeR2(second), force=True)
    assert ap.take_replaced() is True
    assert ap.take_replaced() is False                  # once
    assert Path(ap.resolve(str(ROOT / "data/benchmarks.csv"))).read_text() == "second\n"


def test_app_py_drops_both_caches_on_a_replaced_pack():
    """The call sits at module level in app.py, after the revision-pull clear and guarded by it."""
    text = (ROOT / "app.py").read_text(encoding="utf-8")
    at = text.index("_app_pack_state.take_replaced()")
    assert "_drop_pack_caches([st.cache_data.clear, st.cache_resource.clear])" in text[at:at + 900]
    assert at > text.index("_drop_caches([st.cache_data.clear, st.cache_resource.clear])")
    # 15 Dec 2026: a due switch is made before the flag is read, so a pull's own drop covers it.
    assert text.index("_app_pack_state.refresh()") < at


def test_a_pull_that_meets_a_new_pack_drops_the_caches_once_not_twice(tmp_path):
    """15 Dec 2026: after the night's commit the first visitor waited 25.7 s (the pull's drop), then 17.3 s (a
    second drop for the pack). A pull imports this module afresh, which resets its check time but keeps the held
    pack, so the run's first read switched packs and the next run dropped every cache again."""
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("first\n")
    first = ap.build(tmp_path, files=("data/benchmarks.csv",))
    ap.refresh(FakeR2(first), force=True)
    (tmp_path / "data/benchmarks.csv").write_text("second\n")
    r2 = FakeR2(ap.build(tmp_path, files=("data/benchmarks.csv",)))

    def pull():
        ap._STATE["checked"] = 0.0                      # what the module's import does

    # Before: the flag was read first and the switch came at the run's first read.
    pull()
    assert ap.take_replaced() is False                  # the pull run: one drop, for the revision
    ap.refresh(r2)                                      # its first read switches the pack
    assert ap.take_replaced() is True                   # the next run: a second drop

    # Now: app.py refreshes, then reads the flag; the pull run's own drop covers the switch.
    ap._STATE.update({"dir": None, "revision": None, "checked": 0.0, "files": {}})
    ap.refresh(FakeR2(first), force=True)
    pull()
    ap.refresh(r2)
    assert ap.take_replaced() is True                   # consumed in the pull run, which drops once anyway
    ap.refresh(r2)                                      # the next run, within REFRESH_S
    assert ap.take_replaced() is False


# ── S311 (audit U07-05): the checkout's newer copy serves until the pack is rebuilt from it ──

class DatedR2(FakeR2):
    """A pack with its publish time, as R2's manifest carries it."""

    def __init__(self, body, made):
        super().__init__(body)
        self.made = made

    def resolve_current(self, dataset, **kw):
        from datetime import UTC, datetime
        from types import SimpleNamespace
        ref = super().resolve_current(dataset, **kw)
        return SimpleNamespace(revision_sha256=ref.revision_sha256, inner=ref,
                               manifest={"created_at": datetime.fromtimestamp(self.made, UTC).isoformat()})

    def read_bytes(self, ref):
        return super().read_bytes(ref.inner)


def _checkout(tmp_path, monkeypatch, text, when):
    """The app's checkout, with one of the pack's files written at `when`."""
    import os
    root = tmp_path / "checkout"
    (root / "data").mkdir(parents=True, exist_ok=True)
    f = root / "data/benchmarks.csv"
    f.write_text(text)
    os.utime(f, (when, when))
    monkeypatch.setattr(ap, "ROOT", root)
    return f


def _pack_of(tmp_path, text):
    src = tmp_path / "built"
    (src / "data").mkdir(parents=True, exist_ok=True)
    (src / "data/benchmarks.csv").write_text(text)
    return ap.build(src, files=("data/benchmarks.csv",))


def test_after_a_data_commit_the_pages_read_the_new_file_and_the_caches_drop_once(tmp_path, monkeypatch):
    """The writer's commit reaches the app minutes before app_pack.yml has rebuilt the pack from it: the pages read
    last night's lists beside tonight's prices, then every cache was dropped again when the pack caught up."""
    f = _checkout(tmp_path, monkeypatch, "last night\n", when=1_000)
    ap.refresh(DatedR2(_pack_of(tmp_path, "last night\n"), made=2_000), force=True)
    assert Path(ap.resolve(str(f))).read_text() == "last night\n" and ap.resolve(str(f)) != str(f)

    _checkout(tmp_path, monkeypatch, "tonight\n", when=3_000)                       # the pull
    ap.refresh(DatedR2(_pack_of(tmp_path, "last night\n"), made=2_000), force=True)  # the pack: still last night's
    assert ap.resolve(str(f)) == str(f), "the pages read the pack's older copy"
    assert ap.take_replaced() is False                                               # the pull's own drop covers it

    ap.refresh(DatedR2(_pack_of(tmp_path, "tonight\n"), made=4_000), force=True)     # the pack catches up
    assert ap.resolve(str(f)) != str(f) and Path(ap.resolve(str(f))).read_text() == "tonight\n"
    assert ap.take_replaced() is False, "the same bytes from another place drop no cache"


def test_a_checkout_behind_the_pack_reads_the_pack_and_the_switch_still_drops(tmp_path, monkeypatch):
    f = _checkout(tmp_path, monkeypatch, "last night\n", when=1_000)
    ap.refresh(DatedR2(_pack_of(tmp_path, "last night\n"), made=2_000), force=True)
    ap.refresh(DatedR2(_pack_of(tmp_path, "tonight\n"), made=3_000), force=True)     # no pull has come yet
    assert Path(ap.resolve(str(f))).read_text() == "tonight\n"
    assert ap.take_replaced() is True


def test_a_newer_checkout_is_read_while_r2_cannot_be_asked(tmp_path, monkeypatch):
    f = _checkout(tmp_path, monkeypatch, "last night\n", when=1_000)
    ap.refresh(DatedR2(_pack_of(tmp_path, "last night\n"), made=2_000), force=True)
    _checkout(tmp_path, monkeypatch, "tonight\n", when=3_000)

    class Down:
        def resolve_current(self, dataset, **kw):
            raise ConnectionError("R2")

    ap.refresh(Down(), force=True)
    assert ap.resolve(str(f)) == str(f)


def test_a_pack_without_its_publish_time_serves_as_before(tmp_path, monkeypatch):
    f = _checkout(tmp_path, monkeypatch, "the checkout\n", when=9_000)
    ap.refresh(FakeR2(_pack_of(tmp_path, "the pack\n")), force=True)
    assert Path(ap.resolve(str(f))).read_text() == "the pack\n"
