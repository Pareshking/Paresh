"""S264 C10-038: the parity gate no longer switches Python warnings off. A warning raised on a checked path is
counted and printed under the report; the gate's pass or fail does not change because of it.

Run in a subprocess: the script sets up logging when imported, and pytest keeps its own warnings state."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STUBS = """
import sys, warnings
sys.path.insert(0, sys.argv[1])
import pandas as pd
from scripts import canonical_parity_check as c

c._download = lambda url, into, tries=4: into / url.rsplit("/", 1)[-1]
c.read_snapshot = lambda path: (pd.DataFrame({"Symbol": ["AAA"], "Rank": [1]}), {"universe": ["AAA"]})
c.pd.read_parquet = lambda path: pd.DataFrame()

def unusable_store(frame, warn):
    if warn:
        for _ in range(3):
            warnings.warn("a behaviour change is coming", FutureWarning)
        warnings.warn("Mean of empty slice", RuntimeWarning)
    return None
"""


def _run(code: str, tmp_path: Path) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    return subprocess.run([sys.executable, "-c", STUBS + code, str(ROOT), str(tmp_path)], capture_output=True,
                          text=True, cwd=ROOT, env=env, timeout=300)


def test_a_warning_on_a_checked_path_is_printed_with_its_count_and_the_verdict_is_unchanged(tmp_path):
    done = _run("""
sys.argv = ["canonical_parity_check.py", "--report", sys.argv[2] + "/report.json"]
rcs = []
for warn in (True, False):
    c.ps.from_screener = lambda frame, _w=warn: unusable_store(frame, _w)
    rcs.append(c.main())
print("RC", rcs)
""", tmp_path)
    assert done.returncode == 0, done.stderr[-2000:]
    out = done.stdout
    assert "RC [1, 1]" in out                                   # the same stop, with or without warnings
    assert "2 distinct Python warning(s)" in out
    assert "3x FutureWarning" in out and "a behaviour change is coming" in out
    assert "1x RuntimeWarning" in out and "Mean of empty slice" in out
    assert out.count("distinct Python warning(s)") == 1          # the quiet run prints none


def test_warnings_do_not_fail_a_passing_gate_and_are_written_to_the_report(tmp_path):
    done = _run("""
sys.argv = ["canonical_parity_check.py", "--report", sys.argv[2] + "/report.json"]
def checks_that_pass(checks):
    for _ in range(2):
        warnings.warn("a behaviour change is coming", FutureWarning)
    checks["book_parity"] = {"status": "pass"}
c._run_checks = checks_that_pass
print("RC", c.main())
""", tmp_path)
    assert done.returncode == 0, done.stderr[-2000:]
    assert "RC 0" in done.stdout and "all parity checks passed" in done.stdout
    report = json.loads((tmp_path / "report.json").read_text())
    assert report["python_warnings"]["count"] == 2
    assert report["python_warnings"]["lines"][0].startswith("2x FutureWarning")
    assert report["book_parity"]["status"] == "pass"
