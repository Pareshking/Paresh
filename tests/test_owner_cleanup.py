"""The owner's one-tap clean-up deletes only what it was given, and only unchanged (15 Nov 2026)."""
import importlib.util
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("owner_cleanup", ROOT / "scripts" / "owner_cleanup.py")
oc = importlib.util.module_from_spec(_spec)
sys.modules["owner_cleanup"] = oc          # a dataclass looks its module up while it is built
_spec.loader.exec_module(oc)

A, B = "a" * 40, "b" * 40


def test_a_branch_is_deleted_only_when_unchanged_unprotected_and_without_an_open_pr():
    listed = [("fix/done", A), ("fix/moved", A), ("fix/open", A), ("fix/gone", A),
              ("main", A), ("agent/x", A), ("ci/stage4b-y", A)]
    tips = {"fix/done": A, "fix/moved": B, "fix/open": A, "main": A, "agent/x": A, "ci/stage4b-y": A}
    steps = {s.target: s for s in oc.plan_branches(listed, tips, open_heads={"fix/open"})}
    assert steps["fix/done"].action == "delete"
    assert steps["fix/moved"].action == "skip" and "moved" in steps["fix/moved"].why
    assert steps["fix/open"].action == "skip" and "pull request" in steps["fix/open"].why
    assert steps["fix/gone"].action == "gone"
    assert {steps[k].action for k in ("main", "agent/x", "ci/stage4b-y")} == {"skip"}


def _objs(n, size, prefix=oc.R2_PREFIX):
    return [{"Key": f"{prefix}f{i}", "Size": size} for i in range(n)]


def test_r2_is_deleted_only_when_it_is_exactly_what_was_recorded():
    per = oc.R2_BYTES // oc.R2_OBJECTS
    assert oc.plan_r2(_objs(23, per)).action == "delete"
    assert oc.plan_r2([]).action == "gone"
    assert oc.plan_r2(_objs(24, per)).action == "skip"                    # something was added
    assert oc.plan_r2(_objs(23, per * 2)).action == "skip"                # a different size
    stray = _objs(22, per) + [{"Key": "archive/prices/x", "Size": per}]
    assert oc.plan_r2(stray).action == "skip"                             # never outside the prefix


def test_an_asset_is_deleted_only_if_still_the_same_size_and_downloads():
    for want in oc.ASSETS:
        ok = {"name": want["name"], "size": want["size"], "download_count": want["downloads"]}
        assert oc.plan_asset([ok, {"name": "prices_full.parquet", "size": 1, "download_count": 9}], want).action == "delete"
        assert oc.plan_asset([{**ok, "download_count": want["downloads"] + 1}], want).action == "skip"
        assert oc.plan_asset([{**ok, "size": 5}], want).action == "skip"
        assert oc.plan_asset([], want).action == "gone"
    names = {a["name"] for a in oc.ASSETS}
    assert names == {"tmp_session_2026-10-03.zip", "history_backtests.zip", "prices_extra.parquet", "prices.parquet",
                     # S195 4.4 (owner, 22 Nov 2026): the three-source check's copies nothing downloads
                     *(f"reconcile_{f}" for f in ("drifts.csv", "filled.csv", "report.md", "rights.csv",
                                                  "summary.json", "votes.csv"))}
    # the reference set and every live asset stay (docs/PENDING_DELETIONS.md)
    assert not {n for n in names if n.startswith("ref_") or n == "prices_full.parquet"}


def test_the_branch_list_holds_no_protected_or_open_pr_branch():
    listed = oc.read_list()
    # What the list holds is the owner's batch (S212, 23 Nov 2026, PR #640), not pinned here: the
    # count and the named branches pinned until 2 Dec 2026 broke on every edit of the list (S264 T02-015).
    names = [n for n, _ in listed]
    assert len(set(names)) == len(names)
    assert all(re.fullmatch(r"[0-9a-f]{40}", sha) for _, sha in listed)
    assert not [n for n in names if oc.kept(n)]
    # The branches of sessions at work (HANDOVER, 24 Dec 2026) are never listed.
    assert not {"claude/amazing-hopper-kwcpmz", "claude/codebase-forensic-audit-mwytwp"} & set(names)


def test_a_delete_run_bundles_the_listed_branches_first():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "owner_cleanup.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["cleanup"]["steps"]
    names = [s.get("name", s.get("uses", "")) for s in steps]
    backup = names.index("Back up the listed branches")
    upload = next(i for i, s in enumerate(steps) if "upload-artifact" in s.get("uses", ""))
    clean = next(i for i, n in enumerate(names) if str(n).startswith("Clean up"))
    assert backup < upload < clean
    assert steps[upload]["with"]["retention-days"] == 90
    assert "git bundle create" in steps[backup]["run"] and "git bundle verify" in steps[backup]["run"]


def test_the_job_never_runs_by_itself_and_defaults_to_a_dry_run():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "owner_cleanup.yml").read_text(encoding="utf-8"))
    on = wf.get("on", wf.get(True))
    assert set(on) == {"workflow_dispatch"}
    assert on["workflow_dispatch"]["inputs"]["mode"]["default"] == "dry-run"
    step = wf["jobs"]["cleanup"]["steps"][-1]
    # The input reaches the shell through env, never spliced into the script (S264 K01-010).
    assert step["env"]["IN_MODE"] == "${{ inputs.mode }}" and "inputs." not in step["run"]
    assert '"$IN_MODE" = "delete" ]; then\n  python scripts/owner_cleanup.py --delete\n' in step["run"]


def _art(i, days, name="v1-production-qa", expired=False, size=1_000_000):
    return {"id": i, "name": name, "expired": expired, "size_in_bytes": size,
            "created_at": "2026-11-01T00:00:00Z",
            "expires_at": f"2026-{11 + (days // 30)}-{1 + days % 30:02d}T00:00:00Z" if days < 60
            else "2027-01-30T00:00:00Z"}


def test_only_the_90_day_qa_artifacts_are_deleted():
    # Owner, 17 Nov 2026: delete the QA evidence uploaded before retention-days: 14.
    arts = [_art(1, 90), _art(2, 90), _art(3, 14), _art(4, 90, name="v1-validation-artifacts"),
            _art(5, 90, expired=True)]
    step, ids = oc.plan_artifacts(arts)
    assert step.action == "delete" and ids == [1, 2]
    assert oc.plan_artifacts([_art(3, 14)])[0].action == "gone"
    many = [_art(i, 90) for i in range(oc.ARTIFACT_MAX + 1)]
    step, ids = oc.plan_artifacts(many)
    assert step.action == "skip" and ids == []


def test_the_job_may_delete_artifacts():
    src = (ROOT / ".github" / "workflows" / "owner_cleanup.yml").read_text(encoding="utf-8")
    assert "actions: write" in src


def test_an_old_history_branch_is_tagged_first_and_only_when_unchanged():
    listed = [("agent/old", A), ("agent/moved", A), ("agent/open", A), ("agent/done", A), ("agent/clash", A)]
    tips = {"agent/old": A, "agent/moved": B, "agent/open": A, "agent/clash": A}
    tags = {"archive/agent/done": A, "archive/agent/clash": B}
    steps = {s.target: s for s in oc.plan_archive(listed, tips, {"agent/open"}, tags)}
    assert steps["agent/old"].action == "delete" and "tag archive/agent/old" in steps["agent/old"].why
    assert steps["agent/moved"].action == "skip"
    assert steps["agent/open"].action == "skip"
    assert steps["agent/done"].action == "gone" and "tag kept" in steps["agent/done"].why
    assert steps["agent/clash"].action == "skip" and "tag" in steps["agent/clash"].why


def test_the_two_lists_are_disjoint_and_hold_no_live_branch():
    archive = dict(oc.read_list(oc.ARCHIVE_LIST))
    branches = dict(oc.read_list())
    assert all(len(sha) == 40 for sha in {**archive, **branches}.values())
    assert not set(archive) & set(branches)
    # A live branch is never on either list.
    for live in ("main", "claude/handover-session-setup-7bd5zk", "claude/codebase-forensic-audit-mwytwp",
                 "claude/amazing-hopper-kwcpmz"):
        assert live not in archive and live not in branches


def test_the_backup_bundles_both_lists():
    wf = (ROOT / ".github" / "workflows" / "owner_cleanup.yml").read_text(encoding="utf-8")
    assert "archive_tags.tsv" in wf and "branches.tsv" in wf
