"""S310 P1 (audit 23 Dec 2026, §6.1): cache drops the site does not need.

U04-07: a second daily sync the same night committed only the index sync metadata's times, a new revision for the app.
U04-08: the shared price frames' disk copy kept the newest two of all systems, so three systems never hit; a failed
write left its .part file. U07-03: unpacked app packs were never removed from the temp folder.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

import pytest

from scripts import drop_stamp_only_meta as dsm
from src.core import disk_memo
from src.loaders import app_pack as ap
from src.loaders import shared_prices

ROOT = Path(__file__).resolve().parents[1]


# ── U04-07: a night with nothing new makes no commit ───────────────────────────────────────────────────────────────

def _meta(at: str, *, count: int = 50, errors: dict | None = None, ok: bool = True) -> dict:
    """The sync metadata's shape (indices_loader.sync_official_nse_indices), every time at `at`."""
    return {
        "last_synced": "23 Dec 2026, 20:30", "timestamp": at, "total_stocks": 751,
        "indices": {"NIFTY 50": {"count": count, "status": "Updated", "time": at}},
        "last_attempt": "23 Dec 2026, 20:30", "last_attempt_timestamp": at, "last_attempt_fetched": 5,
        "last_attempt_errors": errors or {}, "last_attempt_ok": ok,
        "local_csv_fetched": {"NIFTY 50": at, "NIFTY TOTAL MARKET": at},
        "last_attempt_recorded_errors": {},
    }


FIRST, SECOND, NEXT_NIGHT = "2026-12-23T20:30:00+00:00", "2026-12-23T22:01:51+00:00", "2026-12-24T20:30:00+00:00"


def test_times_alone_an_hour_or_two_after_the_last_commit_are_not_committed():
    drop, why = dsm.stamps_only(_meta(FIRST), _meta(SECOND))
    assert drop and "only the times changed" in why


@pytest.mark.parametrize("new", [
    _meta(SECOND, count=51),                              # a list changed size
    _meta(SECOND, errors={"NIFTY 50": "refused"}),        # an attempt failed
    _meta(SECOND, ok=False),
    {**_meta(SECOND), "local_csv_fetched": {"NIFTY 50": SECOND}},   # an index's stamp went
])
def test_any_other_change_is_committed(new):
    assert dsm.stamps_only(_meta(FIRST), new)[0] is False


def test_the_first_run_of_a_night_is_committed_so_the_times_stay_fresh():
    assert dsm.stamps_only(_meta(FIRST), _meta(NEXT_NIGHT))[0] is False
    assert dsm.stamps_only(_meta(SECOND), _meta(FIRST))[0] is False                  # an older run: doubt
    assert dsm.stamps_only({**_meta(FIRST), "last_attempt_timestamp": "?"}, _meta(SECOND))[0] is False


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.name", "t")
    _git(tmp_path, "config", "user.email", "t@example.invalid")
    (tmp_path / "data").mkdir()
    (tmp_path / dsm.META).write_text(json.dumps(_meta(FIRST), indent=2))
    (tmp_path / "data" / "benchmarks.csv").write_text("date,x\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "first")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_the_commit_step_finds_nothing_to_commit_after_a_night_with_nothing_new(repo, capsys):
    (repo / dsm.META).write_text(json.dumps(_meta(SECOND), indent=2))
    _git(repo, "add", "-A", "data/")
    assert dsm.main() == 0
    assert _git(repo, "diff", "--cached", "--name-only") == ""
    assert _git(repo, "status", "--porcelain") == ""                 # main's copy is back
    assert "no commit" in capsys.readouterr().out


def test_a_night_with_another_file_changed_commits_the_times_too(repo):
    (repo / dsm.META).write_text(json.dumps(_meta(SECOND), indent=2))
    (repo / "data" / "benchmarks.csv").write_text("date,x\n2026-12-23,1\n")
    _git(repo, "add", "-A", "data/")
    dsm.main()
    assert sorted(_git(repo, "diff", "--cached", "--name-only").split()) == ["data/benchmarks.csv", dsm.META]


def test_the_daily_sync_runs_it_before_its_commit():
    wf = (ROOT / ".github/workflows/daily_sync.yml").read_text(encoding="utf-8")
    step = wf[wf.index("- name: Commit and Push Updated Index & Classification Files"):]
    assert step.index("git add -A data/") < step.index("python scripts/drop_stamp_only_meta.py") \
        < step.index("bash scripts/commit_and_push.sh")
    # The keys it treats as times are the ones the sync writes as times.
    loader = (ROOT / "src/loaders/indices_loader.py").read_text(encoding="utf-8")
    for key in dsm.TOP_STAMPS:
        assert f'"{key}"' in loader, key
    assert f'LOCAL_FETCH_KEY = "{dsm.STAMP_MAPS[0]}"' in loader


# ── U04-08: one disk copy per system ───────────────────────────────────────────────────────────────────────────────

def test_cycling_four_systems_between_drops_keeps_each_ones_copy(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    builds = []

    def visit(system: str, data_state: str):
        return disk_memo.get(shared_prices.NAME, disk_memo.digest(system, data_state),
                             lambda: builds.append(system) or system, slot=system)

    systems = ["750", "nano", "1000", "combined"]
    for s in systems:                 # visits after one cache drop
        visit(s, "night 1")
    for s in systems:                 # and after the next, with no price input changed
        visit(s, "night 1")
    assert builds == systems, "each system is built once, then read from disk"
    for s in systems:                 # a new data state: each system's older copy goes, the others stay
        visit(s, "night 2")
    left = sorted((tmp_path / shared_prices.NAME).glob("*.pkl"))
    assert len(left) == disk_memo.SLOTS == 4


def test_slots_past_the_limit_drop_the_oldest(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    for i in range(disk_memo.SLOTS + 2):
        disk_memo.get("t", disk_memo.digest(i), lambda i=i: i, slot=f"slot{i}")
        os.utime(next((tmp_path / "t").glob(f"{disk_memo._slot_tag(f'slot{i}')}-*.pkl")), (i + 1, i + 1))
    left = {p.name.split("-")[0] for p in (tmp_path / "t").glob("*.pkl")}
    assert left == {disk_memo._slot_tag(f"slot{i}") for i in range(2, disk_memo.SLOTS + 2)}
    # Without a slot the name keeps its newest two, as before.
    for i in range(4):
        disk_memo.get("plain", disk_memo.digest(i), lambda i=i: i)
    assert len(list((tmp_path / "plain").glob("*.pkl"))) == disk_memo.KEEP


def test_the_shared_price_frames_name_their_system(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(shared_prices.disk_memo, "get", lambda name, key, build, keep=None, slot=None:
                        seen.update(name=name, slot=slot) or build())
    monkeypatch.setattr(shared_prices, "disk_key", lambda rev, syms: "k")
    monkeypatch.setattr(shared_prices, "build", lambda store, symbols: "frames")
    assert shared_prices.resolved("rev", "symbols-of-the-750", None, []) == "frames"
    assert seen == {"name": shared_prices.NAME, "slot": "symbols-of-the-750"}


def test_a_failed_write_leaves_no_part_file_and_old_leftovers_go(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    d = tmp_path / "t"
    d.mkdir()
    stale, fresh = d / "old.1.2.part", d / "busy.3.4.part"
    stale.write_bytes(b"x")
    fresh.write_bytes(b"x")
    now = time.time()                  # both on Python's clock: the disk stamps the machine's (S311, U15-05)
    os.utime(stale, (now - 2 * disk_memo.PART_STALE_S,) * 2)
    os.utime(fresh, (now, now))

    def boom(*_a, **_k):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(disk_memo.pickle, "dump", boom)
    assert disk_memo.get("t", disk_memo.digest("k"), lambda: 1) == 1
    assert sorted(p.name for p in d.glob("*.part")) == [fresh.name, stale.name], "this write left nothing"
    monkeypatch.undo()
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    disk_memo.clear("t")
    assert [p.name for p in d.glob("*.part")] == [fresh.name], "a leftover over an hour old is removed, a live one kept"


# ── U07-03: unpacked app packs ─────────────────────────────────────────────────────────────────────────────────────

class _Ref:
    def __init__(self, sha):
        self.revision_sha256 = sha


class _Reader:
    def __init__(self, body):
        self.body = body

    def resolve_current(self, dataset):
        return _Ref(ap.sha256(self.body))

    def read_bytes(self, ref):
        return self.body


def test_a_switch_removes_older_unpacked_packs_but_keeps_the_one_replaced(monkeypatch, tmp_path):
    monkeypatch.setitem(ap.__dict__, "_STATE", {"dir": None, "revision": None, "checked": 0.0, "files": {}})
    monkeypatch.setenv("APP_PACK_DIR", str(tmp_path / "packs"))
    monkeypatch.delenv(ap.OFF_ENV, raising=False)
    (tmp_path / "src" / "data").mkdir(parents=True)
    other = tmp_path / "packs" / "not-a-pack"          # anything else in the folder is left alone
    other.mkdir(parents=True)
    dirs = []
    for i in range(3):
        (tmp_path / "src" / "data" / "benchmarks.csv").write_text(f"date,x\n2026-12-2{i},{i}\n")
        body = ap.build(tmp_path / "src", files=("data/benchmarks.csv",))
        assert ap.refresh(_Reader(body), force=True) == ap.sha256(body)
        dirs.append(Path(ap._STATE["dir"]))
    assert not dirs[0].exists(), "two packs back: removed"
    assert dirs[1].is_dir() and dirs[2].is_dir(), "the pack in use and the one it replaced stay"
    assert other.is_dir()
    assert ap.resolve(ROOT / "data/benchmarks.csv") == dirs[2] / "data/benchmarks.csv"
