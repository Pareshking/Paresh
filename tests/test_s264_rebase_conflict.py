"""S264 K01-002 and K01-013: a rebase conflict in generated data is resolved per file, never with markers.

The workflows ran `git checkout --theirs -- data/ 2>/dev/null || true` then `git add -A data/`. On a modify/delete
conflict git refuses the whole checkout, the error was hidden, and `git add` staged every conflicted file WITH its
conflict markers, which the push landed on main. scripts/resolve_rebase_conflict.sh resolves each path.

S275 (4 Dec 2026): the resolver read the conflicted paths while `git diff` was still running. git diff prints them
and only then takes index.lock to refresh a stat-dirty index, so the first `git checkout` could fail on the lock,
its error hidden, and the resolver took the failure for a deleted side and removed this run's copy (main's V1 Full
Validation 47441658366 lost data/both.json).
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/resolve_rebase_conflict.sh"


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check)


def _conflicted_rebase(tmp_path: Path) -> Path:
    """main and this run both touched data/: a both-modified file, a file this run deleted while main changed it, a
    file main deleted while this run changed it, and a former-member file both rebuilt. Left mid-rebase."""
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.email", "t@example.invalid")
    _git(repo, "config", "user.name", "t")
    (repo / "data").mkdir()
    for name in ("both.json", "run_deleted.json", "main_deleted.json", "former_member_prices.json", "other.txt"):
        (repo / "data" / name).write_text("base\n")
    (repo / "notes.md").write_text("base\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    _git(repo, "checkout", "-qb", "run")
    (repo / "data/both.json").write_text("run\n")
    (repo / "data/run_deleted.json").unlink()
    (repo / "data/main_deleted.json").write_text("run\n")
    (repo / "data/former_member_prices.json").write_text("run\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "run")
    _git(repo, "checkout", "-q", "main")
    (repo / "data/both.json").write_text("main\n")
    (repo / "data/run_deleted.json").write_text("main\n")
    (repo / "data/main_deleted.json").unlink()
    (repo / "data/former_member_prices.json").write_text("freeze\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "main")
    _git(repo, "checkout", "-q", "run")
    assert _git(repo, "rebase", "main", check=False).returncode != 0
    return repo


def _resolve(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=repo, capture_output=True, text=True, env=env)


# git diff's own order, traced on 4 Dec 2026 (git 2.43, a stat-dirty index): write the paths to stdout, take
# index.lock, rename it over the index, exit. This stand-in keeps the lock until a checkout has failed on it (or a
# second has passed), and that checkout returns only once the lock is gone, so the next command finds the index
# free: the order the CI run met by chance, every time.
_SLOW_GIT = """#!/usr/bin/env bash
real={real}
dir=$("$real" rev-parse --git-dir 2>/dev/null)
if [ "$1" = diff ] && [ "$2" = --name-only ]; then
  "$real" "$@"
  : > "$dir/index.lock"
  for _ in $(seq 20); do [ -e "$dir/tried" ] && break; sleep 0.05; done
  rm -f "$dir/index.lock"
  exit 0
fi
if [ "$1" = checkout ]; then
  "$real" "$@"; rc=$?
  if [ $rc -ne 0 ]; then
    : > "$dir/tried"
    for _ in $(seq 40); do [ -e "$dir/index.lock" ] || break; sleep 0.05; done
  fi
  exit $rc
fi
exec "$real" "$@"
"""


def _slow_git_env(tmp_path: Path) -> dict:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    shim = bin_dir / "git"
    shim.write_text(_SLOW_GIT.format(real=shutil.which("git")))
    shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
    return {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}


def test_the_old_resolution_lands_conflict_markers(tmp_path):
    repo = _conflicted_rebase(tmp_path)
    assert _git(repo, "checkout", "--theirs", "--", "data/", check=False).returncode != 0   # refused, then hidden
    _git(repo, "add", "-A", "data/")
    assert "<<<<<<<" in _git(repo, "diff", "--cached").stdout


def test_each_path_takes_this_runs_copy_or_its_deletion(tmp_path):
    repo = _conflicted_rebase(tmp_path)
    out = _resolve(repo, "data/")
    assert out.returncode == 0, out.stdout + out.stderr
    assert _git(repo, "diff", "--name-only", "--diff-filter=U").stdout == ""
    assert (repo / "data/both.json").read_text() == "run\n"
    assert not (repo / "data/run_deleted.json").exists()
    assert (repo / "data/main_deleted.json").read_text() == "run\n"
    assert "<<<<<<<" not in _git(repo, "diff", "--cached").stdout
    assert _git(repo, "-c", "core.editor=true", "rebase", "--continue", check=False).returncode == 0
    assert "<<<<<<<" not in _git(repo, "show", "HEAD").stdout


def test_a_git_diff_still_holding_the_index_lock_never_costs_this_runs_copy(tmp_path):
    """S275: the paths are read to the end before the first checkout, so git diff's lock is gone by then."""
    repo = _conflicted_rebase(tmp_path)
    out = _resolve(repo, "data/", env=_slow_git_env(tmp_path))
    assert out.returncode == 0, out.stdout + out.stderr
    assert (repo / "data/both.json").read_text() == "run\n"
    assert (repo / "data/main_deleted.json").read_text() == "run\n"
    assert not (repo / "data/run_deleted.json").exists()
    assert _git(repo, "diff", "--name-only", "--diff-filter=U").stdout == ""


def test_a_failed_checkout_is_an_error_and_removes_nothing(tmp_path):
    """S275: a deletion is read from the index's stages; a checkout refused for any other reason (here another git
    process holds the index) stops the resolver, and the caller aborts the rebase with every file still there."""
    repo = _conflicted_rebase(tmp_path)
    (repo / ".git/index.lock").write_text("")
    out = _resolve(repo, "data/")
    assert out.returncode == 1
    assert "::error::Rebase conflict on data/both.json: could not take this run's copy" in out.stdout
    for name in ("both.json", "main_deleted.json", "run_deleted.json", "former_member_prices.json"):
        assert (repo / "data" / name).exists(), name
    (repo / ".git/index.lock").unlink()
    assert _git(repo, "rebase", "--abort", check=False).returncode == 0   # back on this run's own commit, whole
    assert (repo / "data/both.json").read_text() == "run\n"
    assert _git(repo, "status", "--porcelain").stdout == ""


def test_a_main_path_keeps_main_copy(tmp_path):
    # K01-013: the daily sync keeps main's former-member file, which may be the one a frozen month was priced on.
    repo = _conflicted_rebase(tmp_path)
    out = _resolve(repo, "--main", "data/former_member_prices.json", "data/")
    assert out.returncode == 0, out.stdout + out.stderr
    assert (repo / "data/former_member_prices.json").read_text() == "freeze\n"
    assert (repo / "data/both.json").read_text() == "run\n"


def test_a_conflict_outside_the_steps_files_is_left_for_the_caller_to_abort(tmp_path):
    repo = _conflicted_rebase(tmp_path)
    out = _resolve(repo, "data/both.json", "data/former_member_prices.json")
    assert out.returncode == 1
    assert "data/run_deleted.json, which this step does not write" in out.stdout
    assert (repo / "data/both.json").read_text() == "run\n"


def test_a_glob_names_files(tmp_path):
    repo = _conflicted_rebase(tmp_path)
    out = _resolve(repo, "data/*.json")
    assert out.returncode == 0, out.stdout + out.stderr


def test_no_workflow_hides_a_failed_checkout_of_this_runs_copy():
    # The workflows push through scripts/commit_and_push.sh (S264 K01-014), which resolves through this script.
    for f in [*sorted((ROOT / ".github/workflows").glob("*.yml")), ROOT / "scripts/commit_and_push.sh"]:
        text = f.read_text()
        assert not re.search(r"git checkout --theirs", text), f.name
        if "git rebase --continue" in text:
            assert "scripts/resolve_rebase_conflict.sh" in text, f.name
    assert "git rebase --continue" in (ROOT / "scripts/commit_and_push.sh").read_text()


def test_the_daily_sync_keeps_mains_former_member_file():
    text = (ROOT / ".github/workflows/daily_sync.yml").read_text()
    call = text[text.index("bash scripts/commit_and_push.sh"):]
    call = call[:call.index("\n\n")]
    assert "--main data/former_member_prices.parquet --main data/former_member_prices.json" in call
    assert call.rstrip().endswith("data/")
