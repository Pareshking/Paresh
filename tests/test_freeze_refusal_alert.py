"""A live record that does not freeze fails the monthly run at its end (owner, 18 Dec 2026: "Alert at the end").

The steps are run as GitHub runs them (bash -eo pipefail), with a stand-in `python` that refuses for the
systems named in FAIL, so what is tested is the workflow's own shell, not a copy of it.
"""
import os
import pathlib
import stat
import subprocess

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "monthly_track_record.yml"
SYSTEMS_STEP = "Freeze Nano Cap, Combined, Nifty 1000 and Nifty 500"
LAST_STEP = "Fail the run if Nano Cap, Combined, the Nifty 1000 or the Nifty 500 did not freeze"


def _steps():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["freeze"]["steps"]


def _step(name):
    return next(s for s in _steps() if s.get("name") == name)


def _run(script, tmp_path, fail=""):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    fake = bin_dir / "python"
    # Logs each system it is asked for, and refuses those in FAIL as update_track_record does (exit 1).
    fake.write_text('#!/usr/bin/env bash\necho "$3" >> "$RUNNER_TEMP/asked.txt"\n'
                    'case " $FAIL " in *" $3 "*) echo "refused $3"; exit 1;; esac\n')
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    runner_temp = tmp_path / "runner_temp"
    runner_temp.mkdir(exist_ok=True)
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
           "RUNNER_TEMP": str(runner_temp), "FAIL": fail}
    return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
                          env=env, capture_output=True, text=True, cwd=tmp_path)


def test_every_system_is_tried_and_the_last_step_names_those_not_frozen(tmp_path):
    systems, last = _step(SYSTEMS_STEP)["run"], _step(LAST_STEP)["run"]
    # A refusal does not stop the loop: all four are asked, the newest last (S446), and the step itself stays green.
    got = _run(systems, tmp_path, fail="nano 1000 500")
    assert got.returncode == 0, got.stderr
    assert (tmp_path / "runner_temp" / "asked.txt").read_text().split() == ["nano", "combined", "1000", "500"]
    assert "::warning::nano record freeze failed" in got.stdout
    assert "::warning::1000 record freeze failed" in got.stdout
    end = _run(last, tmp_path)
    assert end.returncode == 1
    assert "::error::Not frozen: nano,1000,500." in end.stdout


def test_a_night_where_all_four_freeze_or_have_nothing_new_stays_green(tmp_path):
    # update_track_record exits 0 for "no new closed months; file untouched" (6 Dec's log), so a quiet day is green.
    assert _run(_step(SYSTEMS_STEP)["run"], tmp_path).returncode == 0
    end = _run(_step(LAST_STEP)["run"], tmp_path)
    assert end.returncode == 0 and "::error::" not in end.stdout


def test_the_alert_comes_after_the_commit_and_before_the_chain():
    steps = _steps()
    names = [s.get("name") for s in steps]
    # On the default success() condition, after the 750's freeze, the ledger commit and the replay (a 750 refusal
    # already fails the job earlier, so this step is then skipped).
    assert "if" not in _step(LAST_STEP)
    for before in ("Freeze newly closed months", SYSTEMS_STEP, "Commit the ledger",
                   "Replay the months frozen in this run from their bundles"):
        assert names.index(before) < names.index(LAST_STEP)
    # The S300 step stays last (tests/test_s300_catchup_chain.py) and runs on success(), so after a refusal a run
    # the catch-up started starts no canonical parity, as GitHub's own chain after a scheduled run does not.
    assert names[-2:] == [LAST_STEP, "Start what chains on this run, after a run the catch-up started (S300)"]
    assert steps[-1]["if"].startswith("success()")
    # The 750's own refusal still stops the run where it happens (no || echo), as before.
    assert "||" not in _step("Freeze newly closed months")["run"]


def test_only_the_live_records_are_named_the_shadow_records_stay_warnings():
    writers = [s.get("name") for s in _steps() if "not_frozen.txt" in (s.get("run") or "")]
    assert writers == [SYSTEMS_STEP, LAST_STEP]
