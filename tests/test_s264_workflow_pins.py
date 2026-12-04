"""S264 K01-004, K01-015, C11-010: every package a workflow installs is pinned to the version the files pin.

Jobs that do not install requirements.txt named their own versions, and those drifted: `pandas==3.1.1 # the pins in
requirements.txt` while requirements.txt pinned 3.1.2, unpinned pyarrow (which resolves to the versions
requirements.in pins away from), playwright 1.63.0 in two jobs and whatever was newest in two others. The pins now come
from requirements.txt and requirements-ci.txt, and this test holds every workflow to them.
"""
from __future__ import annotations

import re
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github/workflows").glob("*.yml"))


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _pins() -> dict[str, str]:
    pins: dict[str, str] = {}
    for f in ("requirements.txt", "requirements-ci.txt"):
        for line in (ROOT / f).read_text().splitlines():
            m = re.match(r"^([A-Za-z0-9_.\-]+)==([^\s;#]+)", line)
            if m:
                pins[_norm(m.group(1))] = m.group(2)
    return pins


def _specs(text: str):
    """Each package spec a `pip install` line in `text` names; -r files, flags and `--upgrade pip` are skipped."""
    for line in text.splitlines():
        m = re.search(r"\bpip install (.*)$", line.split(" #")[0])
        if not m:
            continue
        words = shlex.split(m.group(1))
        skip = False
        for i, w in enumerate(words):
            if skip:
                skip = False
            elif w in ("-r", "--requirement", "-c"):
                skip = True
            elif w.startswith("-") or w.startswith(">"):
                continue
            elif w == "pip" and "--upgrade" in words[:i]:
                continue       # `python -m pip install --upgrade pip`
            else:
                yield w


def _unpinned(specs, pins: dict[str, str]) -> list[str]:
    bad = []
    for spec in specs:
        name, _, version = spec.partition("==")
        want = pins.get(_norm(name))
        if not version or want is None or version != want:
            bad.append(f"{spec} (files pin {want})")
    return bad


def test_every_installed_package_is_pinned_to_the_files_version():
    pins = _pins()
    bad = {wf.name: _unpinned(_specs(wf.read_text()), pins) for wf in WORKFLOWS}
    assert {k: v for k, v in bad.items() if v} == {}


def test_the_browser_driver_has_one_version():
    want = _pins()["playwright"]
    for wf in WORKFLOWS:
        for v in re.findall(r"\bplaywright@([0-9.]+)", wf.read_text()):
            assert v == want, wf.name


def test_every_job_runs_the_repositorys_python():
    # actions_minutes ran on 3.13 and the membership rebuild on 3.12, while everything else reads .python-version.
    for wf in WORKFLOWS:
        assert not re.search(r"^\s*python-version:", wf.read_text(), flags=re.M), wf.name


def test_the_check_flags_the_lines_the_audit_quoted():
    old = """
      - run: pip install requests==2.34.2 pandas==3.1.1   # the pins in requirements.txt
        run: pip install pandas==3.1.1 xlrd   # pandas pinned as in requirements.txt
      - run: pip install "boto3>=1.35.0,<2"   # the pin in requirements.txt
        run: pip install pandas pyarrow
          pip install requests playwright
      - run: pip install -r requirements.txt pytest pytest-xdist pyyaml
          python -m pip install --upgrade pip
"""
    flagged = [b.split(" (")[0] for b in _unpinned(_specs(old), _pins())]
    assert flagged == ["pandas==3.1.1", "pandas==3.1.1", "xlrd", "boto3>=1.35.0,<2", "pandas", "pyarrow", "requests",
                       "playwright", "pytest", "pytest-xdist", "pyyaml"]


def test_no_dispatch_input_is_pasted_into_a_script():
    # S264 K01-010: `--until "${{ inputs.until }}"` put free text into the shell; the rule (bse_daily.yml, audit 8 Nov
    # 2026) is that manual inputs reach the shell through env.
    import yaml

    pasted = []
    for wf in WORKFLOWS:
        for name, job in (yaml.safe_load(wf.read_text()).get("jobs") or {}).items():
            for step in job.get("steps") or []:
                if re.search(r"\$\{\{\s*(github\.event\.)?inputs\.", str(step.get("run", ""))):
                    pasted.append(f"{wf.name}:{name}:{step.get('name', '')}")
    assert pasted == []


def test_the_night_chains_take_the_dispatched_catch_up_night_too():
    # S264 K01-020: the evidence bootstrap accepted only a daily sync chained after the Screener night; the night
    # screener_catchup.yml dispatches (S221) carried the same data and was skipped. Both chains read one condition.
    import yaml

    def cond(name, job):
        return " ".join(yaml.safe_load((ROOT / ".github/workflows" / name).read_text())["jobs"][job]["if"].split())

    assert cond("r2-historical-evidence-bootstrap.yml", "bootstrap") == cond("nse_long_prices.yml", "build")
    assert "workflow_run.event == 'workflow_dispatch'" in cond("nse_long_prices.yml", "build")


def test_the_number_rules_read_every_page_the_glossary_reads():
    # S264 C11-020: the glossary audit read 17 pages, the number audit 11; six got the date check only.
    import yaml

    job = yaml.safe_load((ROOT / ".github/workflows/v1-full-validation.yml").read_text())["jobs"]
    run = "\n".join(str(s.get("run", "")) for j in job.values() for s in j.get("steps") or [])
    run = re.sub(r"\\\n\s*", " ", run)

    def urls(script):
        line = next(x for x in run.splitlines() if f"scripts/{script}" in x)
        return {u.strip('"') for u in re.findall(r'"?http://localhost:8501/\S*', line)}

    assert urls("glossary_audit.mjs") <= urls("number_format_audit.mjs")
