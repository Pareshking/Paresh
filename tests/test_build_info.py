"""Deploy correspondence: which commit is actually serving the app.

Production QA fires on push and can connect before Streamlit has swapped
builds, testing the PREVIOUS commit and reporting the new one red -- which is
what happened to c151597, whose QA started two seconds after its push. The
probe compares the revision the app publishes against the commit that
triggered the run, so a deploy lag is named rather than blamed on the code.
"""
import subprocess


from src.core.build_info import deployed_revision


def _git(repo, *args: str) -> str:
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
           "PATH": __import__("os").environ.get("PATH", "")}
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True, env=env).stdout.strip()


def test_revision_matches_git(tmp_path):
    """Against a repository git itself wrote, not this checkout (S264 T01-019: a tarball, a shallow or
    detached clone made this test about the machine, and a failed `git` call compared against "")."""
    _git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "f.txt").write_text("one")
    _git(tmp_path, "add", "f.txt")
    _git(tmp_path, "commit", "-q", "-m", "one")
    assert deployed_revision(str(tmp_path)) == _git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / "f.txt").write_text("two")
    _git(tmp_path, "commit", "-q", "-am", "two")
    _git(tmp_path, "pack-refs", "--all")          # as a fresh clone stores them
    assert deployed_revision(str(tmp_path)) == _git(tmp_path, "rev-parse", "HEAD")
    _git(tmp_path, "checkout", "-q", "--detach", "HEAD~1")
    assert deployed_revision(str(tmp_path)) == _git(tmp_path, "rev-parse", "HEAD")


def test_detached_head_sha_is_read_directly(tmp_path):
    git = tmp_path / ".git"
    git.mkdir()
    (git / "HEAD").write_text("a" * 40)
    assert deployed_revision(str(tmp_path)) == "a" * 40


def test_symbolic_ref_is_resolved(tmp_path):
    git = tmp_path / ".git"
    (git / "refs" / "heads").mkdir(parents=True)
    (git / "HEAD").write_text("ref: refs/heads/main\n")
    (git / "refs" / "heads" / "main").write_text("b" * 40 + "\n")
    assert deployed_revision(str(tmp_path)) == "b" * 40


def test_packed_refs_are_consulted_when_no_loose_ref(tmp_path):
    """A fresh clone -- which is what Streamlit Cloud makes -- often packs refs."""
    git = tmp_path / ".git"
    git.mkdir()
    (git / "HEAD").write_text("ref: refs/heads/main\n")
    (git / "packed-refs").write_text(
        "# pack-refs with: peeled fully-peeled sorted\n"
        f"{'c' * 40} refs/heads/main\n"
        f"{'d' * 40} refs/heads/other\n"
    )
    assert deployed_revision(str(tmp_path)) == "c" * 40


def test_gitdir_pointer_file_is_followed(tmp_path):
    real = tmp_path / "realgit"
    (real / "refs" / "heads").mkdir(parents=True)
    (real / "HEAD").write_text("ref: refs/heads/main\n")
    (real / "refs" / "heads" / "main").write_text("e" * 40)
    work = tmp_path / "work"
    work.mkdir()
    (work / ".git").write_text(f"gitdir: {real}\n")
    assert deployed_revision(str(work)) == "e" * 40


def test_absent_git_metadata_returns_none_rather_than_guessing(tmp_path):
    """None is safer than a wrong SHA: the probe would trust a false mismatch."""
    assert deployed_revision(str(tmp_path)) is None


def test_revision_is_published_in_startup_telemetry():
    from src.core import build_info
    from src.core import startup_metrics as metrics

    # The module's own function, as the telemetry calls it (the suite reads it once per run, S291).
    assert metrics.snapshot()["revision"] == build_info.deployed_revision()


def test_a_linked_worktree_resolves_its_revision_through_commondir(tmp_path):
    """A worktree keeps its own HEAD but its branch refs live in the commondir.

    Without following `commondir` every lookup missed and the function
    returned None for an ordinary checkout, which the footer reads as
    "revision unknown". Three agents reported the resulting test failure as
    "known, not mine" before anyone asked why (11 Nov 2026).
    """
    from src.core.build_info import deployed_revision

    sha = "c" * 40
    # The common directory: where branch refs actually live.
    common = tmp_path / "main.git"
    (common / "refs" / "heads").mkdir(parents=True)
    (common / "refs" / "heads" / "a-branch").write_text(sha + "\n")

    # The worktree's own gitdir: its own HEAD, a commondir pointer, no refs.
    wt_git = tmp_path / "main.git" / "worktrees" / "wt"
    wt_git.mkdir(parents=True)
    (wt_git / "HEAD").write_text("ref: refs/heads/a-branch\n")
    (wt_git / "commondir").write_text("../..\n")

    # The checkout itself: a .git FILE pointing at that gitdir.
    checkout = tmp_path / "wt"
    checkout.mkdir()
    (checkout / ".git").write_text(f"gitdir: {wt_git}\n")

    assert deployed_revision(str(checkout)) == sha


def test_a_worktree_whose_ref_is_only_in_the_commondirs_packed_refs(tmp_path):
    """The same, when the ref is packed rather than loose."""
    from src.core.build_info import deployed_revision

    sha = "d" * 40
    common = tmp_path / "main.git"
    common.mkdir(parents=True)
    (common / "packed-refs").write_text(
        "# pack-refs with: peeled fully-peeled sorted\n"
        f"{sha} refs/heads/packed-branch\n"
    )
    wt_git = common / "worktrees" / "wt"
    wt_git.mkdir(parents=True)
    (wt_git / "HEAD").write_text("ref: refs/heads/packed-branch\n")
    (wt_git / "commondir").write_text("../..\n")
    checkout = tmp_path / "wt"
    checkout.mkdir()
    (checkout / ".git").write_text(f"gitdir: {wt_git}\n")

    assert deployed_revision(str(checkout)) == sha
