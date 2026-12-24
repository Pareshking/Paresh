"""S311, audit U04-09: a failed release or R2 upload fails the daily sync after its data is committed, not before."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
STEPS = yaml.safe_load((ROOT / ".github/workflows/daily_sync.yml").read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]


def _index(name: str) -> int:
    return next(i for i, s in enumerate(STEPS) if s["name"] == name)


def test_the_uploads_do_not_stop_the_commit():
    release, r2 = _index("Publish rankings to the release"), _index("Publish validated datasets to R2")
    commit = _index("Commit and Push Updated Index & Classification Files")
    assert release < r2 < commit < _index("Fail when a ranking was not precomputed")
    assert STEPS[release]["continue-on-error"] is True and STEPS[r2]["continue-on-error"] is True
    # R2 follows the release (S264 K01-019), and a failed sync still commits nothing.
    assert STEPS[r2]["if"] == "steps.publish_release.outcome == 'success'"
    assert "if" not in STEPS[commit] and "continue-on-error" not in STEPS[_index("Run Automated Daily Market Sync")]


@pytest.mark.parametrize("failed, code", [("", 0), ("the release", 1), ("R2", 1)])
def test_the_last_step_fails_the_run_on_a_failed_upload(tmp_path, failed, code):
    step = STEPS[_index("Fail when a ranking was not precomputed")]
    assert "steps.publish_release.outcome == 'failure'" in step["env"]["UPLOAD_FAILED"]
    assert "steps.publish_r2.outcome == 'failure'" in step["env"]["UPLOAD_FAILED"]
    script = step["run"].replace("${{ github.workspace }}", str(tmp_path))
    got = subprocess.run(["bash", "-e", "-c", script], capture_output=True, text=True,
                         env={"PATH": "/usr/bin:/bin", "UPLOAD_FAILED": failed})
    assert got.returncode == code
    assert ("Every ranking was precomputed." in got.stdout) is (code == 0)
    assert (f"were not uploaded to {failed};" in got.stdout) is (code == 1)
