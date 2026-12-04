"""S264 batch B (owner's approval, 4 Dec 2026): seven workflow and job findings.

K01-019 R2 follows the Screener release; C12-010, T04-018, C14-013 retire a job each; C12-022 takes
a step out of the observed-session job; K01-003 stops a manual long-price build on a failed
Screener step check unless a reason is given; C10-043 compares all four published long files
before they are replaced. Each test failed on 97722ce, the commit before the batch.
"""
from __future__ import annotations

import importlib.util
import os
import re
import shutil
import stat
import subprocess
from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts import check_long_publish as clp

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
_STATUS = re.compile(r"\b(always|success|failure|cancelled)\(\)")


def _evaluate():
    spec = importlib.util.spec_from_file_location("_gha_expr", Path(__file__).with_name("_gha_expr.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.evaluate


def _doc(name: str) -> dict:
    return yaml.safe_load((WF / name).read_text(encoding="utf-8"))


def _on(doc: dict) -> dict:
    return doc.get("on", doc.get(True)) or {}          # YAML 1.1 reads a bare `on:` as true


def _steps(name: str, job: str | None = None) -> dict:
    jobs = _doc(name)["jobs"]
    return {s.get("name"): s for j, body in jobs.items() if job in (None, j) for s in body["steps"]}


def _runs(cond: str | None, values: dict, *, job_failed: bool) -> bool:
    """Whether GitHub runs a step: with no status function in its `if`, GitHub adds `success()`,
    so after an earlier step failed the step is skipped whatever the rest of the condition says."""
    cond = str(cond or "")
    funcs = {"success": not job_failed, "failure": job_failed}
    if not cond.strip():
        return not job_failed
    if not _STATUS.search(cond):
        return not job_failed and _evaluate()(cond, values, funcs)
    return _evaluate()(cond, values, funcs)


def _workflow_names() -> set[str]:
    return {str(_doc(p.name).get("name", "")) for p in WF.glob("*.yml")}


def _watched() -> set[str]:
    """Every workflow another one names under `workflow_run: workflows:`."""
    out = set()
    for p in WF.glob("*.yml"):
        on = _on(_doc(p.name))
        run = on.get("workflow_run") if isinstance(on, dict) else None
        out |= set((run or {}).get("workflows") or [])
    return out


# ── K01-019: on a failed Screener sync, R2 follows the release ────────────────────────────────────

def test_r2_prices_screener_follows_the_release_on_a_failed_sync_night():
    steps = _steps("screener_sync.yml")
    release, r2 = steps["Publish screener history"], steps["Publish validated Screener dataset to R2"]
    assert release.get("id") == "publish_release"
    # The release step runs after a failed sync (its `always()`): that was the night R2 was skipped.
    assert _runs(release["if"], {}, job_failed=True)
    published = {"steps.publish_release.outcome": "success"}
    assert _runs(r2.get("if"), published, job_failed=True), "a failed sync whose store was released"
    assert _runs(r2.get("if"), published, job_failed=False)
    for outcome in ("failure", "skipped"):
        for failed in (True, False):
            assert not _runs(r2.get("if"), {"steps.publish_release.outcome": outcome}, job_failed=failed), \
                f"R2 must not be written when the release step was {outcome}"


# ── C12-010: the evidence bootstrap is retired, with the freshness check's read of its datasets ───

def test_the_evidence_bootstrap_job_and_its_freshness_entries_are_gone():
    from scripts import r2_inventory

    assert not (WF / "r2-historical-evidence-bootstrap.yml").exists()
    assert "R2 historical evidence bootstrap" not in _workflow_names() | _watched()
    for retired in ("universes/point_in_time", "indices/membership/nifty_total_market"):
        assert retired not in r2_inventory.DAILY_DATASETS, retired
    for p in WF.glob("*.yml"):
        assert "python scripts/r2_historical_evidence_bootstrap.py" not in p.read_text(encoding="utf-8"), p.name
    # Kept for a hand run (and the dual-publication test imports its interval builder).
    assert (ROOT / "scripts" / "r2_historical_evidence_bootstrap.py").exists()


# ── T04-018: weekly_full_sync is retired ──────────────────────────────────────────────────────────

def test_the_weekly_full_sync_is_gone_and_nothing_waits_on_it():
    assert not (WF / "weekly_full_sync.yml").exists()
    assert not (ROOT / "tests" / "test_weekly_full_sync_publishes.py").exists()
    assert "Weekly Full Sync (Friday night)" not in _workflow_names() | _watched()


# ── C12-022: the Screener-history survey leaves the observed-session job; the script stays ────────

def test_the_observed_session_job_no_longer_surveys_the_screener_history():
    doc = _doc("r2_observed_trading_sessions.yml")
    runs = "\n".join(str(s.get("run", "")) for job in doc["jobs"].values() for s in job["steps"])
    assert "r2_screener_history.py" not in runs
    paths = [p for event in _on(doc).values() if isinstance(event, dict) for p in event.get("paths") or []]
    assert "scripts/r2_screener_history.py" not in paths
    assert (ROOT / "scripts" / "r2_screener_history.py").exists()


# ── C14-013: the decile study is retired ──────────────────────────────────────────────────────────

def test_the_decile_study_and_its_workflow_are_gone():
    assert not (ROOT / "scripts" / "research" / "decile_split.py").exists()
    assert not (WF / "decile_research.yml").exists()
    for p in WF.glob("*.yml"):
        assert "decile_split" not in p.read_text(encoding="utf-8"), p.name
    # The split it studied is built into the momentum-health job.
    from src.engine import momentum_health

    assert {"top50", "d2"} <= {col for col, _, _ in momentum_health.SPLIT_ROWS}


# ── K01-003: a manual build stops on a failed step check unless a reason is given ────────────────

def _override_step():
    return _steps("nse_long_prices.yml", "build")["Override a failed Screener step check"]


def test_the_override_is_an_input_whose_reason_goes_through_env():
    inputs = _on(_doc("nse_long_prices.yml"))["workflow_dispatch"]["inputs"]
    assert inputs["steps_override"].get("default", "") == ""
    step = _override_step()
    assert step["id"] == "steps_override"
    assert step["env"]["REASON"] == "${{ inputs.steps_override }}"
    assert "inputs." not in step["run"]
    names = list(_steps("nse_long_prices.yml", "build"))
    assert names.index("Override a failed Screener step check") < names.index("Publish to the data-latest release")


def test_a_manual_stepped_build_publishes_only_with_the_overrides_output():
    evaluate = _evaluate()
    publish = _steps("nse_long_prices.yml", "build")["Publish to the data-latest release"]["if"]
    manual = {"github.event_name": "workflow_dispatch", "env.NIGHTLY": "no", "steps.limits.outcome": "success",
              "steps.size.outcome": "success", "steps.steps_check.outcome": "failure"}
    assert not evaluate(publish, manual)
    assert evaluate(publish, {**manual, "steps.steps_override.outputs.override": "yes"})


def _run_override(tmp_path: Path, reason: str) -> tuple[str, str, str]:
    out, summary = tmp_path / "out", tmp_path / "summary"
    out.write_text(""), summary.write_text("")
    env = {**os.environ, "REASON": reason, "GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(summary),
           "GITHUB_ACTOR": "someone"}
    done = subprocess.run(["bash", "-e", "-c", _override_step()["run"]], env=env, capture_output=True, text=True,
                          check=True)
    return out.read_text(), summary.read_text(), done.stdout


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_the_override_step_records_the_reason_and_passes_only_with_one(tmp_path):
    out, summary, said = _run_override(tmp_path, "  \n ")
    assert out == "" and summary == "" and "steps_override" in said
    out, summary, _ = _run_override(tmp_path, "Screener missed the 2:1 split\nof XYZ")
    assert out.strip() == "override=yes"
    assert "Published past a failed Screener step check" in summary
    assert "by someone: Screener missed the 2:1 split of XYZ" in summary      # one line, newline flattened


# ── C10-043: the size step compares all four published files ─────────────────────────────────────

def _four(folder: Path, sessions: int = 30, action_rows: int = 8, value: bool = True) -> Path:
    folder.mkdir(parents=True)
    idx = pd.bdate_range("2008-01-01", periods=sessions, name="date")
    frame = pd.DataFrame(1.0, index=idx, columns=["A", "B"])
    frame.to_parquet(folder / clp.CLOSE)
    if value:
        frame.to_parquet(folder / clp.VALUE)
    pd.DataFrame({"date": list(idx), "close": 1.0}).to_parquet(folder / clp.PACK)
    pd.DataFrame({"r2_day": idx[:1].repeat(action_rows), "symbol": "A"}).to_parquet(folder / clp.ACTIONS)
    return folder


def _run_size_step(tmp_path: Path, release: Path, packs_from_this_run: bool) -> int:
    """The workflow's own size step, with a `gh` that serves files from `release`."""
    work = tmp_path / "work"
    work.mkdir(parents=True)
    (work / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)
    _four(work / "data_cache" / "nse_long", sessions=31, action_rows=8)
    if packs_from_this_run:                      # the pack step downloaded them at the top of the run
        (work / "pack").mkdir()
        for name in (clp.PACK, clp.ACTIONS):
            if (release / name).exists():
                shutil.copy(release / name, work / "pack" / name)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text('#!/usr/bin/env bash\n'
                  'while [ $# -gt 0 ]; do case "$1" in --dir) d="$2"; shift;; --pattern) p="$2"; shift;; esac; shift; done\n'
                  '[ -f "$FAKE_RELEASE/$p" ] && cp "$FAKE_RELEASE/$p" "$d/"\n')
    gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "FAKE_RELEASE": str(release),
           "IN_SINCE": "2008-01-01", "GITHUB_REPOSITORY": "owner/repo", "PYTHONPATH": str(ROOT)}
    run = _steps("nse_long_prices.yml", "build")["Check the new file is no smaller than the published one"]["run"]
    return subprocess.run(["bash", "-e", "-o", "pipefail", "-c", run], cwd=work, env=env,
                          capture_output=True, text=True).returncode


def test_the_size_step_names_all_four_files():
    run = _steps("nse_long_prices.yml", "build")["Check the new file is no smaller than the published one"]["run"]
    assert set(clp.REQUIRED_OLD) == {clp.CLOSE, clp.VALUE, clp.PACK, clp.ACTIONS}
    for name in clp.REQUIRED_OLD:
        assert name in run, name


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
@pytest.mark.parametrize("packs_from_this_run", [True, False])
def test_the_size_step_stops_on_a_value_file_or_actions_pack_it_could_not_compare(tmp_path, packs_from_this_run):
    same = _four(tmp_path / "same", sessions=30, action_rows=8)
    assert _run_size_step(tmp_path / "a", same, packs_from_this_run) == 0
    no_value = _four(tmp_path / "no_value", sessions=30, action_rows=8, value=False)
    assert _run_size_step(tmp_path / "b", no_value, packs_from_this_run) == 1
    bigger_actions = _four(tmp_path / "bigger", sessions=30, action_rows=20)
    assert _run_size_step(tmp_path / "c", bigger_actions, packs_from_this_run) == 1
