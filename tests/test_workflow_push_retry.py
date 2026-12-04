"""The data workflows' push-retry must keep THIS run's data on a rebase conflict."""
import pathlib
import re

# From the repository root, not the working directory: run from anywhere else the glob found nothing and the
# first test passed on no workflow at all (S264 T04-020).
ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))


# Since S264 K01-014 the workflows push through one script; its rebase is read here with theirs.
PUSHERS = WORKFLOWS + [ROOT / "scripts" / "commit_and_push.sh", ROOT / "scripts" / "resolve_rebase_conflict.sh"]


def test_rebase_conflicts_keep_the_replayed_commit():
    """In a rebase, --ours is origin/main. Taking it dropped the sync commit.

    Reproduced: the commit vanished, the next `git push` reported
    "Everything up-to-date" and the step printed "Pushed" with nothing pushed.
    A path named with --main keeps main's copy on purpose (K01-013); that is
    resolve_rebase_conflict.sh's `side=--ours`, never a bare checkout.
    """
    rebasing, offenders = [], []
    for path in PUSHERS:
        text = path.read_text(encoding="utf-8")
        if "git rebase" in text:
            rebasing.append(path.name)
            if re.search(r"git checkout --ours\b", text):
                offenders.append(path.name)
    assert "commit_and_push.sh" in rebasing, f"nothing rebases ({len(PUSHERS)} read from {ROOT})"
    assert offenders == []


def test_rebase_continue_never_waits_for_an_editor():
    seen = []
    for path in PUSHERS:
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.search(r"git rebase --(continue|skip)", line):
                seen.append(path.name)
                assert "GIT_EDITOR=true" in line, path.name
    # Without this, renaming the step (or the glob finding nothing) would pass.
    assert "commit_and_push.sh" in seen, "nothing runs `git rebase --continue`; is this test stale?"


def test_every_writer_of_the_screener_store_shares_one_queue():
    groups = set()
    for path in WORKFLOWS:
        text = path.read_text(encoding="utf-8")
        # A writer uploads the store; a workflow that only downloads it to
        # read (ss_sync.yml: curl ... screener_prices.parquet) is no writer.
        mentions = [ln for ln in text.splitlines() if "screener_prices.parquet" in ln
                    and not re.search(r"\bcurl\b|gh release download", ln)]
        if "gh release upload" in text and mentions:
            groups.add(re.search(r"concurrency:\s*\n(?:\s*#.*\n)*\s*group:\s*(\S+)", text).group(1))
    assert len(groups) == 1, groups
