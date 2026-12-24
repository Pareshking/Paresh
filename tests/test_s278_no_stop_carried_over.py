"""A stopped Screener walk in one test is not carried into the next (S278 rehearsal 2, 24 Dec 2026).

The fact "the site asked us to stop" lives for the process (src/core/startup_metrics). test_s311_screener_walk ends with a
stopped walk; run after it in the same process, every test_screener_universe_churn test that calls sync_screener.run()
read a stopped walk and failed. CI's `-n 4 --dist worksteal` hands out tests by timing, so it failed only on some runs (in
rehearsal 2: every run at a faked 2 Jan clock, none at the others). The order is fixed here, in a process of its own."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_the_churn_tests_pass_after_a_stopped_walk():
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_XDIST")}
    got = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:xdist", "-p", "no:cacheprovider",
         "tests/test_s311_screener_walk.py", "tests/test_screener_universe_churn.py"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    assert got.returncode == 0, got.stdout[-3000:]
