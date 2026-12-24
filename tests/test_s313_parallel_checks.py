"""S313: the browser checks of v1-full-validation run three at a time, and none is lost or hidden by it."""
from __future__ import annotations

import importlib.util
import re
import shlex
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(f"s313_{name}", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rc = _load("run_checks")
PY = shlex.quote(sys.executable)


def test_a_failure_does_not_stop_the_others_and_fails_the_call(capsys):
    code = rc.main(["--jobs", "2"], f"{PY} -c 'import sys; print(\"bad\"); sys.exit(3)'\n# a note\n\n"
                                    f"{PY} -c 'print(\"second ran\")'\nno-such-program-s313\n")
    out = capsys.readouterr().out
    assert code == 1 and "second ran" in out and "FAILED (exit 3)" in out and "FAILED (exit 127)" in out
    assert "1 of 3 checks passed" in out


def test_all_passing_is_zero_and_an_empty_list_is_an_error():
    assert rc.main([], f"{PY} -c pass") == 0
    assert rc.main([], "# only a note\n") == 2


def test_commands_overlap():
    began = time.monotonic()
    assert rc.main(["--jobs", "3"], "sleep 1\nsleep 1\nsleep 1\n") == 0
    assert time.monotonic() - began < 2.5


def test_the_workflow_warms_the_app_first_and_reads_the_glossary_and_links_after():
    run = _load("rehearse_ci").page_step()
    before, rest = run.split("python scripts/run_checks.py --jobs 3 <<CHECKS\n")
    inside, after = re.split(r"^CHECKS$", rest, maxsplit=1, flags=re.M)
    assert before.count("node scripts/") == 1 and "layout_audit.mjs http://localhost:8501/ 412" in before
    assert 'WL="' in before                                         # the here-document expands it
    commands = rc.parse(inside)
    assert len(commands) == 22 and all(c[0] == "node" for c in commands)
    assert "glossary_audit" not in " ".join(c[1] for c in commands)  # it reads what the number audit saves
    assert "`" not in inside                                        # an unquoted here-document would run it
    assert after.index("glossary_audit.mjs") < after.index("link_crawl.mjs")
