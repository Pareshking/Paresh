"""S199: a Markdown-only PR runs the Markdown-reading tests, not the full validation.

Owner, 22-23 Nov 2026: docs-only PRs must not skip every check, because tests read
the docs; they run those tests (seconds) instead of the ~14-min suite and app checks.
A page requirements doc is read row by row against the running app, so a PR touching
one keeps the full run.
"""
from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows" / "v1-full-validation.yml"
GATE = "needs.scope.outputs.light != 'true'"


def _jobs():
    import yaml  # pinned in requirements.txt; a skip would hide its loss
    return yaml.safe_load(WF.read_text(encoding="utf-8"))["jobs"]


def _steps(job="tests"):
    return _jobs()[job]["steps"]


def _docs_step(steps):
    return next(s for s in steps if s.get("name", "").startswith("Markdown-reading tests"))


def test_every_heavy_step_is_skipped_on_a_markdown_only_pr():
    steps = _steps()
    names = [s.get("name") or s.get("uses") or s.get("run") for s in steps]
    first = names.index(_docs_step(steps)["name"])
    for step in steps[first + 1:]:
        assert GATE in str(step.get("if", "")), step.get("name") or step.get("uses")
    # The jobs that open the app are left out whole (S315).
    jobs = _jobs()
    assert set(jobs) == {"scope", "tests", "app", "validate"} and GATE in jobs["app"]["if"]


def test_the_scope_keeps_requirements_docs_and_code_on_the_full_run():
    scope = next(s for s in _steps("scope") if s.get("id") == "scope")["run"]
    assert "pull_request" in scope            # pushes, schedules, dispatches run everything
    assert r"'\.md$'" in scope                # any non-Markdown file -> full run
    assert r"_REQUIREMENTS\.md$" in scope     # a page requirements doc -> full run


# Tests that read a Markdown file through a script, which no pattern over the test's own text can see (S309, U08-03:
# on 6 Dec a 40-second Markdown-only run closed a red validation of this test as "Recovered").
INDIRECT = {"tests/test_data_dictionary_writers.py": "scripts/data_dictionary.listed_files reads docs/DATA_DICTIONARY.md"}


def test_every_test_that_reads_markdown_runs_on_a_markdown_only_pr():
    listed = set(re.findall(r"tests/\S+\.py", _docs_step(_steps())["run"]))
    readers = set(INDIRECT)
    # A path into docs/, a Markdown suffix set, or any repository file named *.md (`CLOCK / "README.md"`, read by
    # test_outside_clock; S309, U08-03); a file a test writes in its own temporary folder is not one.
    pattern = re.compile(r'/ "docs" /|"\.md"\}|suffix in \{[^}]*"\.md"|(?<!tmp_path )(?<!repo )/ "[^"\n]*\.md"')
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        if path.name != Path(__file__).name and pattern.search(path.read_text(encoding="utf-8")):
            readers.add(f"tests/{path.name}")
    assert readers <= listed, f"add to the Markdown-only step: {sorted(readers - listed)}"
    for name in listed:
        assert (ROOT / name).exists(), name
