"""S310 F22 (audit 23 Dec 2026, U05a-03): the nightly long-file build fails closed on its two guards.

(a) A failed download of BSE's table was a warning: the build filled no NSE-only gap, and the nightly, which runs
no audit, published the thinner file. check_long_publish.py --require-bse (the nightly's size step) now refuses a
build whose report does not say it read the table. (b) The hold check read any failed `gh release download` as
"no hold", so an API error let a nightly publish over a Saturday hold; now only a release that answers without the
hold file is "no hold".
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
from pathlib import Path

import pandas as pd
import yaml

from scripts import check_long_publish as clp

WF = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "nse_long_prices.yml"


def _steps() -> dict:
    doc = yaml.safe_load(WF.read_text(encoding="utf-8"))
    return {s.get("name"): s for s in doc["jobs"]["build"]["steps"]}


def _build(folder: Path, status: str | None) -> Path:
    folder.mkdir()
    idx = pd.bdate_range("2008-01-01", periods=20, name="date")
    frame = pd.DataFrame(1.0, index=idx, columns=["S0", "S1"])
    for name in (clp.CLOSE, clp.VALUE):
        frame.to_parquet(folder / name)
    pd.DataFrame({"date": idx, "close": 1.0}).to_parquet(folder / clp.PACK)
    pd.DataFrame({"r2_day": idx[:3], "symbol": "S0"}).to_parquet(folder / clp.ACTIONS)
    if status is not None:
        (folder / clp.REPORT).write_text(json.dumps({"bse_fill": {"status": status, "cells_filled": 0}}))
    return folder


def test_a_build_that_did_not_read_bses_table_is_refused_when_required(tmp_path):
    old = _build(tmp_path / "old", clp.BSE_READ)
    read = _build(tmp_path / "read", clp.BSE_READ)
    unread = _build(tmp_path / "unread", "no BSE table given: nothing filled")   # build_nse_long_prices.build
    no_report = _build(tmp_path / "no_report", None)
    assert clp.problems(read, old, require_bse=True) == []
    assert any("did not read BSE's table" in p for p in clp.problems(unread, old, require_bse=True))
    assert any("could not be read" in p for p in clp.problems(no_report, old, require_bse=True))
    assert clp.main(["--new", str(unread), "--old", str(old), "--require-bse"]) == 1
    # Not asked for (Saturday's build and a manual one, which run the audits): unchanged.
    assert clp.problems(unread, old) == []


def test_the_nightly_size_step_requires_bse_and_only_the_nightly():
    run = _steps()["Check the new file is no smaller than the published one"]["run"]
    nightly, other = run.split('if [ "$NIGHTLY" = "yes" ]; then', 1)[1].split("else", 1)
    assert "check_long_publish.py --new data_cache/nse_long --old published --require-bse" in nightly
    assert "--require-bse" not in other.split("fi", 1)[0]


def _fake_gh(bin_dir: Path) -> None:
    gh = bin_dir / "gh"
    gh.write_text("""#!/bin/bash
if [ "$1" = api ]; then
  [ "$GH_MODE" = fail ] && { echo "HTTP 502: Bad Gateway (https://api.github.com/...)" >&2; exit 1; }
  case "$*" in
    *"/assets"*) printf '%s\\n' $GH_ASSETS ;;
    *) echo 372581849 ;;
  esac
elif [ "$1" = release ]; then
  echo '{"run_id": "1", "reason": "audit limits"}' > hold.json
fi
""")
    gh.chmod(gh.stat().st_mode | stat.S_IEXEC)


def _hold_step(tmp_path: Path, mode: str, assets: str) -> tuple[str, str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    _fake_gh(bin_dir)
    out = tmp_path / f"out_{mode}_{len(assets)}"
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "GITHUB_OUTPUT": str(out),
           "GITHUB_REPOSITORY": "owner/repo", "GH_MODE": mode, "GH_ASSETS": assets}
    run = _steps()["Is the file held back?"]["run"]
    done = subprocess.run(["bash", "-e", "-c", run], cwd=tmp_path, env=env, capture_output=True, text=True,
                          check=True, timeout=30)
    return out.read_text(), done.stdout


def test_an_api_error_holds_the_night_and_says_why(tmp_path):
    output, log = _hold_step(tmp_path, "fail", "")
    assert output.strip() == "held=yes"
    assert "could not be read to check for a hold" in log and "502" in log


def test_no_hold_only_when_the_release_answers_without_the_hold_file(tmp_path):
    output, _ = _hold_step(tmp_path, "ok", "nse_long_close.parquet nse_long_report.json")
    assert output.strip() == "held=no"
    output, log = _hold_step(tmp_path, "ok", "nse_long_close.parquet nse_long_hold.json")
    assert output.strip() == "held=yes" and "held back since a Saturday audit breach" in log
