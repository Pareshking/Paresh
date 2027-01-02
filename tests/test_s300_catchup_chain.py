"""S300 (10 Dec 2026): a writer the catch-up started starts what chains on it.

GitHub starts no workflow_run for a run its own token started, so nothing chained on a writer follows when
screener_catchup.yml dispatches it (10 Dec: the Screener sync, NSE indices and FII/DII runs it started were green;
no daily sync and no app pack followed, and the Sectors page lost its index sections). Each writer's last step
starts them itself; these tests keep its list equal to the workflow_run triggers that name the writer."""

from pathlib import Path

import yaml

from src.core import datasets as ds

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"
STEP = "Start what chains on this run, after a run the catch-up started (S300)"
# The failure alert watches every workflow for its own reasons and has its own path for runs the bot started
# (alert_green_scan); it is not part of a writer's chain. The adjusted daily bars (S338) leave the price job's file as it is: they
# look again on a clock of their own each morning (test_a_file_left_out_of_the_chain_has_a_clock_of_its_own).
NOT_A_SUCCESSOR = {"scheduled_failure_alert.yml", "nse_long_ohlcv.yml"}


def _on(d):
    return d.get(True) or d.get("on") or {}


def _workflows():
    return {p.name: yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(WF.glob("*.yml"))}


def _chains():
    """{writer file: {successor file, ...}} from the workflow_run triggers."""
    wfs = _workflows()
    by_name = {d["name"]: f for f, d in wfs.items()}
    out: dict[str, set[str]] = {}
    for f, d in wfs.items():
        if f in NOT_A_SUCCESSOR:
            continue
        wr = _on(d).get("workflow_run") if isinstance(_on(d), dict) else None
        for up in (wr or {}).get("workflows", []):
            out.setdefault(by_name[up], set()).add(f)
    return wfs, out


# A step that only fails the run for a change the night refused (S264 C02-026) may follow the chain's step: the
# chain has then already been started.
FAIL_AFTER = {"Fail when a change to a stored or frozen figure was refused"}


def _jobs(d):
    """The jobs that do the work; `look` only asks whether there is any (S316)."""
    return [j for name, j in d["jobs"].items() if name != "look"]


def _step(d):
    steps = _jobs(d)[0]["steps"]
    return [s for s in steps if s.get("name") not in FAIL_AFTER][-1]


def test_every_writer_starts_exactly_what_chains_on_it():
    wfs, chains = _chains()
    assert {"screener_sync.yml", "daily_sync.yml", "nse_indices.yml", "fii_dii.yml"} <= set(chains)
    for writer, succ in chains.items():
        d = wfs[writer]
        assert len(_jobs(d)) == 1, writer
        assert d["permissions"]["actions"] == "write", writer
        last = _step(d)
        assert last["name"] == STEP, writer
        cond = last["if"]
        # The chain's own condition (success), and only for a run GitHub's token started: a scheduled run or one a
        # person started still chains through workflow_run, so this never starts a second run.
        assert cond.startswith("success()"), writer
        assert "github.event_name == 'workflow_dispatch'" in cond, writer
        assert "github.triggering_actor == 'github-actions[bot]'" in cond, writer
        assert last["env"]["GH_TOKEN"] == "${{ github.token }}", writer
        cmd = last["run"].split()
        assert cmd[:2] == ["bash", "scripts/start_successors.sh"], writer
        specs = cmd[2:]
        assert {s.split(":")[0] for s in specs} == succ, writer
        for s in specs:
            f, _, kv = s.partition(":")
            want = ",".join(f"{k}={v}" for k, v in (ds.WRITERS[f].inputs if f in ds.WRITERS else ()))
            assert kv == want, (writer, s)   # the long file starts only as a nightly build (S247 (e))
            on = _on(wfs[f])
            assert "workflow_dispatch" in on, (writer, f)


def test_a_file_left_out_of_the_chain_has_a_clock_of_its_own():
    """A price job the catch-up started is followed by no workflow_run: what is not named in its last step must look by itself."""
    for f in NOT_A_SUCCESSOR:
        on = _on(_workflows()[f])
        assert on["workflow_run"]["types"] == ["completed"] and on["schedule"][0]["cron"], f


def test_no_other_workflow_has_the_step():
    wfs, chains = _chains()
    for f in wfs:
        if f not in chains:
            assert STEP not in (WF / f).read_text(encoding="utf-8"), f


def test_the_starter_dispatches_on_main_with_inputs():
    sh = (ROOT / "scripts" / "start_successors.sh").read_text(encoding="utf-8")
    assert "actions/workflows/$wf/dispatches" in sh and "-f ref=main" in sh
    assert 'inputs[${kv%%=*}]=${kv#*=}' in sh
    assert 'exit "$failed"' in sh
    catchup = (WF / "screener_catchup.yml").read_text(encoding="utf-8")
    assert "GH_TOKEN: ${{ github.token }}" in catchup and "gh workflow run screener_sync.yml" in catchup
