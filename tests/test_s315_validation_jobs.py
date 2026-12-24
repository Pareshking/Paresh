"""S315: V1 Full Validation's jobs run side by side, and nothing passes that did not run."""
from __future__ import annotations

import itertools
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _jobs():
    return yaml.safe_load((ROOT / ".github/workflows/v1-full-validation.yml").read_text(encoding="utf-8"))["jobs"]


def _gate(scope, tests, app, light):
    step = _jobs()["validate"]["steps"][0]
    assert step["env"] == {"RESULTS": "${{ needs.scope.result }} ${{ needs.tests.result }} ${{ needs.app.result }}",
                           "LIGHT": "${{ needs.scope.outputs.light }}"}
    return subprocess.run(["bash", "-e", "-c", step["run"]], capture_output=True, text=True,
                          env={"RESULTS": f"{scope} {tests} {app}", "LIGHT": light, "PATH": "/usr/bin:/bin"}).returncode


def test_validate_passes_on_a_full_pass_and_on_a_light_run_only():
    results = ("success", "failure", "cancelled", "skipped")
    passed = {(*r, light) for r in itertools.product(results, repeat=3) for light in ("true", "false", "")
              if _gate(*r, light) == 0}
    assert passed == {("success", "success", "success", "false"), ("success", "success", "skipped", "true")}


def test_validate_waits_for_every_job_and_always_answers():
    jobs = _jobs()
    assert set(jobs["validate"]["needs"]) == set(jobs) - {"validate"}
    assert "always()" in jobs["validate"]["if"]          # a job skipped after a failed one would count as passed
    assert not any(job.get("continue-on-error") for job in jobs.values())
    assert jobs["app"]["strategy"]["fail-fast"] is False


def test_each_part_runs_its_own_checks_and_the_two_miss_none():
    """The step's own shell, with every program it calls replaced by one that prints its arguments."""
    step = next(s for s in _jobs()["app"]["steps"] if "--server.port 8501" in s.get("run", ""))
    assert step["env"]["PART"] == "${{ matrix.part }}"
    fakes = ("node() { echo \"RAN $*\"; }; streamlit() { :; }; npm() { :; }; npx() { :; }; curl() { :; }; mkdir() { :; }\n"
             "python() { if [ \"$1\" = scripts/run_checks.py ]; then sed 's/^node /RAN /'; fi; }\n")
    run = (step["run"].replace("${{ github.event_name }}", "pull_request").replace("> artifacts/layout_app.log 2>&1 ", ""))
    ran = {}
    for part in ("pages", "links"):
        out = subprocess.run(["bash", "-e", "-c", fakes + run], capture_output=True, text=True, check=True,
                             env={"PART": part, "RUNNER_TEMP": "/tmp/x", "PATH": "/usr/bin:/bin"}).stdout
        ran[part] = re.findall(r"^RAN scripts/(\w+)\.mjs", out, flags=re.M)
    assert ran["links"] == ["layout_audit", "link_crawl"]
    assert ran["pages"][0] == "layout_audit" and ran["pages"][-1] == "glossary_audit" and "link_crawl" not in ran["pages"]
    listed = len(re.findall(r"^\s*node scripts/", step["run"], flags=re.M))
    assert len(ran["pages"]) + 1 == listed               # the crawl is the one command the pages part leaves out
    smoke = next(s for s in _jobs()["app"]["steps"] if "headless_smoke.py" in s.get("run", ""))
    assert smoke["if"] == "${{ matrix.part == 'pages' }}"
