"""S264 K01-014: one commit-and-push for every data workflow (scripts/commit_and_push.sh).

Fifteen workflows each carried their own loop: commit, push, on a rejection fetch and rebase, retry five times. Four
conflict policies (abort; keep this run's copy; `git pull --rebase`; keep this run's copy and merge the actions log),
two back-offs and the K01-002 fault in seven. Each case below runs the script against a real bare remote that another
clone pushes to between this run's checkout and its push, as a sync landing on main does."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ("commit_and_push.sh", "resolve_rebase_conflict.sh", "merge_actions_log.py")
WORKFLOWS = ROOT / ".github" / "workflows"
CALLERS = ["backtest_reference", "daily_sync", "fii_dii", "momentum_health", "monthly_track_record", "nsdl_fpi",
           "nse_classification", "nse_closes_restore", "nse_indices", "nse_long_prices", "nse_prices_backfill",
           "nse_reference_sync", "results_calendar", "screener_earnings", "screener_missing", "screener_sync"]   # weekly_full_sync retired 4 Dec 2026 (T04-018)


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check)


def _clone(remote: Path, to: Path) -> Path:
    subprocess.run(["git", "clone", "-q", str(remote), str(to)], check=True, capture_output=True)
    _git(to, "config", "user.email", "t@example.invalid")
    _git(to, "config", "user.name", "t")
    return to


def _log(*keys: str) -> str:
    return json.dumps({"events": {k: {"first_seen": "2026-12-01"} for k in keys}}, indent=2) + "\n"


def _world(tmp_path: Path) -> tuple[Path, Path, Path]:
    """(remote, this run's checkout, another job's checkout), both cloned from the same main."""
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    seed = _clone(remote, tmp_path / "seed")
    (seed / "scripts").mkdir()
    for name in SCRIPTS:
        shutil.copy(ROOT / "scripts" / name, seed / "scripts" / name)
    (seed / "data").mkdir()
    for name in ("calendar.csv", "meta.json", "former_member_prices.json", "elsewhere.csv"):
        (seed / "data" / name).write_text("base\n")
    (seed / "data" / "corporate_actions_log.json").write_text(_log("2026-11-30:AAA"))
    _git(seed, "add", "-A")
    _git(seed, "commit", "-qm", "base")
    _git(seed, "push", "-q", "-u", "origin", "main")
    return remote, _clone(remote, tmp_path / "run"), _clone(remote, tmp_path / "other")


def _land(repo: Path, files: dict[str, str], message: str = "another job") -> None:
    for name, text in files.items():
        (repo / name).write_text(text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", message)
    _git(repo, "push", "-q")


def _stage(repo: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (repo / name).write_text(text)
    _git(repo, "add", *files)


def _push(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "scripts/commit_and_push.sh", *args], cwd=repo, capture_output=True, text=True,
                          env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(repo.parent),
                               "PUSH_BACKOFF_SECONDS": "0"})


def _on_main(remote: Path, path: str) -> str:
    return _git(remote, "show", f"main:{path}").stdout


def _subjects(remote: Path) -> list[str]:
    return _git(remote, "log", "--format=%s", "main").stdout.split("\n")[:-1]


ARGS = ("-m", "chore(data): results calendar [skip ci]", "--what", "the results calendar",
        "data/calendar.csv", "data/meta.json")


def test_nothing_staged_commits_nothing(tmp_path):
    remote, run, _ = _world(tmp_path)
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Nothing to commit: the results calendar unchanged." in out.stdout
    assert _subjects(remote) == ["base"]


def test_a_clean_push_lands_on_the_first_attempt(tmp_path):
    remote, run, _ = _world(tmp_path)
    _stage(run, {"data/calendar.csv": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Pushed the results calendar on attempt 1." in out.stdout
    assert _subjects(remote) == ["chore(data): results calendar [skip ci]", "base"]


def test_main_moved_elsewhere_rebase_and_push(tmp_path):
    remote, run, other = _world(tmp_path)
    _land(other, {"data/elsewhere.csv": "other\n"})
    _stage(run, {"data/calendar.csv": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Push rejected on attempt 1" in out.stdout and "Pushed the results calendar on attempt 2." in out.stdout
    assert _on_main(remote, "data/calendar.csv") == "run\n" and _on_main(remote, "data/elsewhere.csv") == "other\n"


def test_a_changed_file_left_unstaged_does_not_stop_the_rebase(tmp_path):
    # fii_dii stages data/nse_dii.csv only when its step succeeded; a rebase refuses to start over unstaged changes.
    remote, run, other = _world(tmp_path)
    _land(other, {"data/elsewhere.csv": "other\n"})
    _stage(run, {"data/calendar.csv": "run\n"})
    (run / "data/meta.json").write_text("half written\n")
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert _on_main(remote, "data/calendar.csv") == "run\n" and _on_main(remote, "data/meta.json") == "base\n"
    assert (run / "data/meta.json").read_text() == "half written\n"


def test_a_conflict_in_this_steps_file_keeps_this_runs_copy_with_a_warning(tmp_path):
    remote, run, other = _world(tmp_path)
    _land(other, {"data/calendar.csv": "other\n"})
    _stage(run, {"data/calendar.csv": "run\n", "data/meta.json": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "::warning::Rebase conflict on data/calendar.csv: kept this run's copy." in out.stdout
    assert _on_main(remote, "data/calendar.csv") == "run\n"
    assert "<<<<<<<" not in _on_main(remote, "data/calendar.csv")
    assert _subjects(remote)[:2] == ["chore(data): results calendar [skip ci]", "another job"]


def test_a_conflict_outside_this_steps_files_stops_at_once_and_leaves_main_alone(tmp_path):
    remote, run, other = _world(tmp_path)
    _land(other, {"data/elsewhere.csv": "other\n"})
    _stage(run, {"data/calendar.csv": "run\n", "data/elsewhere.csv": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 1
    assert "data/elsewhere.csv, which this step does not write" in out.stdout
    assert "::error::Could not push the results calendar: a rebase conflict on a file this step does not write" \
        in out.stdout
    assert out.stdout.count("Push rejected") == 1                      # retrying cannot clear a conflict
    assert _subjects(remote) == ["another job", "base"]
    assert not (run / ".git" / "rebase-merge").exists() and not (run / ".git" / "rebase-apply").exists()


def test_a_main_path_keeps_mains_copy_and_pushes_the_rest(tmp_path):
    # K01-013: the daily sync keeps the former-member file the freeze priced its months on.
    remote, run, other = _world(tmp_path)
    _land(other, {"data/former_member_prices.json": "freeze\n"}, "freeze")
    _stage(run, {"data/former_member_prices.json": "nightly\n", "data/calendar.csv": "run\n"})
    out = _push(run, "-m", "chore(data): sync [skip ci]", "--main", "data/former_member_prices.json", "data/")
    assert out.returncode == 0, out.stdout + out.stderr
    assert _on_main(remote, "data/former_member_prices.json") == "freeze\n"
    assert _on_main(remote, "data/calendar.csv") == "run\n"


def test_nothing_left_after_keeping_mains_copy_is_not_a_failure(tmp_path):
    remote, run, other = _world(tmp_path)
    _land(other, {"data/former_member_prices.json": "freeze\n"}, "freeze")
    _stage(run, {"data/former_member_prices.json": "nightly\n"})
    out = _push(run, "-m", "chore(data): sync [skip ci]", "--what", "the data sync",
                "--main", "data/former_member_prices.json", "data/")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Main already holds the data sync; nothing left to push." in out.stdout
    assert _subjects(remote) == ["freeze", "base"]


def test_the_actions_log_keeps_every_event_from_both_sides(tmp_path):
    remote, run, other = _world(tmp_path)
    _land(other, {"data/corporate_actions_log.json": _log("2026-11-30:AAA", "2026-12-02:MAIN")})
    _stage(run, {"data/corporate_actions_log.json": _log("2026-11-30:AAA", "2026-12-03:RUN")})
    out = _push(run, "-m", "chore(data): sync [skip ci]", "--merge-actions-log", "data/")
    assert out.returncode == 0, out.stdout + out.stderr
    events = json.loads(_on_main(remote, "data/corporate_actions_log.json"))["events"]
    assert sorted(events) == ["2026-11-30:AAA", "2026-12-02:MAIN", "2026-12-03:RUN"]


def test_a_dispatch_on_a_branch_rebases_onto_that_branch_not_main(tmp_path):
    remote, run, other = _world(tmp_path)
    _git(other, "checkout", "-qb", "try")
    _git(other, "push", "-q", "-u", "origin", "try")
    _land(other, {"data/elsewhere.csv": "branch only\n"}, "a commit main lacks")
    _git(run, "fetch", "-q")
    _git(run, "checkout", "-q", "-b", "try", "--track", "origin/try")
    _land(other, {"data/meta.json": "moved\n"}, "the branch moved")
    _stage(run, {"data/calendar.csv": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "rebasing onto origin/try" in out.stdout
    assert _git(remote, "log", "--format=%s", "try").stdout.split("\n")[:3] == [
        "chore(data): results calendar [skip ci]", "the branch moved", "a commit main lacks"]
    assert _subjects(remote) == ["base"]


def test_a_remote_that_refuses_every_push_fails_after_five_attempts(tmp_path):
    remote, run, _ = _world(tmp_path)
    hook = remote / "hooks" / "pre-receive"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    _stage(run, {"data/calendar.csv": "run\n"})
    out = _push(run, *ARGS)
    assert out.returncode == 1
    assert out.stdout.count("Push rejected on attempt") == 4
    assert "::error::Could not push the results calendar after 5 attempts." in out.stdout


def test_bad_arguments_are_refused():
    out = subprocess.run(["bash", str(ROOT / "scripts/commit_and_push.sh"), "-m", "x"], capture_output=True, text=True)
    assert out.returncode == 2 and "give -m MESSAGE and the paths this step writes" in out.stdout


# ---- the workflows -------------------------------------------------------------------------------------------------
def _steps_calling(text: str) -> list[str]:
    """Each `run: |` block that calls the script."""
    blocks = re.split(r"\n\s*- (?:name|uses):", text)
    return [b for b in blocks if "scripts/commit_and_push.sh" in b]


def test_every_data_workflow_pushes_through_the_one_script():
    pushing = sorted(p.stem for p in WORKFLOWS.glob("*.yml") if "scripts/commit_and_push.sh" in p.read_text())
    assert pushing == sorted(CALLERS)
    for wf in WORKFLOWS.glob("*.yml"):
        text = wf.read_text()
        # No loop of its own: no push, rebase, pull, or identity lines outside the script.
        for pattern in (r"\bgit push\b", r"\bgit rebase\b", r"\bgit pull\b", r"git config --global user"):
            assert not re.search(pattern, text), (wf.name, pattern)


def test_each_call_stages_first_and_names_what_it_pushes():
    for name in CALLERS:
        text = (WORKFLOWS / f"{name}.yml").read_text()
        steps = _steps_calling(text)
        # S389: its files have a step of their own, which may fail. S359: the earnings files are in before the read of every company
        # begins, so that it cannot hold them back. S397: the hour each result became known, a third file of the results calendar's job. S398: the parts of each profit, a fourth.
        two = ("backtest_reference", "momentum_health", "nse_indices", "nse_long_prices", "screener_earnings")
        assert len(steps) == (4 if name == "results_calendar" else 2 if name in two else 1), name
        for step in steps:
            call = step[step.index("scripts/commit_and_push.sh"):]
            assert "git add" in step[:step.index("scripts/commit_and_push.sh")], name
            assert re.search(r'-m "chore\([a-z-]+\): [^"]+\[skip ci\]"', call), name
            assert re.search(r'--what "[^"]+"', call), name


def test_the_two_writers_of_the_actions_log_merge_it_and_the_daily_sync_keeps_mains_former_member_file():
    daily = (WORKFLOWS / "daily_sync.yml").read_text()
    assert "--main data/former_member_prices.parquet --main data/former_member_prices.json" in daily
    for name in ("daily_sync", "screener_sync"):
        assert "--merge-actions-log" in (WORKFLOWS / f"{name}.yml").read_text(), name
    for name in set(CALLERS) - {"daily_sync", "screener_sync"}:
        assert "--merge-actions-log" not in (WORKFLOWS / f"{name}.yml").read_text(), name
