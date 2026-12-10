"""S300 (10 Dec 2026): a Screener sync the catch-up started starts the daily sync itself.

GitHub starts no workflow_run for a run its own token started, so daily_sync.yml's chain on the Screener sync never
fires after screener_catchup.yml dispatches it (10 Dec: green at 06:04 IST, no daily sync followed)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


def _load(name):
    return yaml.safe_load((WF / name).read_text(encoding="utf-8"))


def test_a_run_the_catch_up_started_starts_the_daily_sync_last():
    wf = _load("screener_sync.yml")
    assert wf["permissions"]["actions"] == "write"
    steps = wf["jobs"]["screener"]["steps"]
    last = steps[-1]
    assert last["name"] == "Start the daily sync after a run the catch-up started"
    cond = last["if"]
    # The chain's own condition (success) and only for a run GitHub's token started: a scheduled run or one a
    # person started still chains through workflow_run, so this never starts a second daily sync.
    assert cond.startswith("success()")
    assert "github.event_name == 'workflow_dispatch'" in cond
    assert "github.triggering_actor == 'github-actions[bot]'" in cond
    assert "gh workflow run daily_sync.yml" in last["run"] and "--ref main" in last["run"]
    assert last["env"]["GH_TOKEN"] == "${{ github.token }}"


def test_the_daily_sync_still_chains_and_can_be_dispatched():
    on = (lambda d: d.get(True) or d["on"])(_load("daily_sync.yml"))
    assert on["workflow_run"]["workflows"] == ["Screener daily price sync (overnight)"]
    assert "workflow_dispatch" in on
    catchup = (WF / "screener_catchup.yml").read_text(encoding="utf-8")
    assert "GH_TOKEN: ${{ github.token }}" in catchup and "gh workflow run screener_sync.yml" in catchup
