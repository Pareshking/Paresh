"""S311 (audit of 23 Dec 2026, U03_record-10): the January rehearsal meets the two freeze nights its complete files hid.

`rehearse_january.py freeze-faults` runs the real freeze on a benchmark a session short (L1) and two freeze runs created
on one commit (L2). Here the freeze is a stand-in, so the harness itself is what is tested: that it passes on the code as
it is and fails on the code as it was. The git and commit steps are the workflow's own.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("rj_s311", ROOT / "scripts" / "rehearse_january.py")
rj = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rj)

STAGED = ("data/book_exposure.csv", "data/former_member_prices.parquet", "data/former_member_prices.json",
          "data/nse_prices/actions.parquet", "data/nse_prices/notes.json")
CHECKOUT_REF = "          ref: ${{ github.ref_name }}\n"


@pytest.fixture
def sandbox(tmp_path):
    root = tmp_path / "sandbox"
    for name in ("scripts/commit_and_push.sh", "scripts/resolve_rebase_conflict.sh", str(rj.FREEZE_WORKFLOW)):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, root / name)
    for name in STAGED:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x\n")
    (root / "data" / "track_record.json").write_text(json.dumps({"months": ["2026-11"]}))
    (root / "data" / "record_books.json").write_text("{}")
    (root / "data" / "benchmarks.csv").write_text("date,nifty500\n2026-12-30,1\n2026-12-31,2\n2027-01-01,3\n")
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


def _freeze(root, env, archive, log):
    """December, when the benchmark reaches January and the ledger lacks it (update_track_record in small)."""
    bench = (root / "data" / "benchmarks.csv").read_text().splitlines()[-1].split(",")[0]
    if bench < "2027-01-01":
        log.write_text(f"✗ the benchmark ends {bench}, behind the prices\n")
        return 1
    path = root / "data" / "track_record.json"
    ledger = json.loads(path.read_text())
    if "2026-12" not in ledger["months"]:
        ledger["months"].append("2026-12")
        path.write_text(json.dumps(ledger))
    log.write_text("done\n")
    return 0


def _env():
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def test_a_freeze_that_refuses_a_short_benchmark_passes_and_the_file_is_put_back(sandbox, tmp_path):
    whole = (sandbox / "data" / "benchmarks.csv").read_bytes()
    assert rj.lagging_benchmark(sandbox, _env(), tmp_path, freeze=_freeze) == []
    assert (sandbox / "data" / "benchmarks.csv").read_bytes() == whole


def test_the_benchmark_is_short_of_the_new_month_on_a_second_night_too(sandbox, tmp_path):
    """A freeze a day late: cut by one session only, the benchmark still held the month, the freeze rightly saved it and the
    rehearsal called that a fault (S458)."""
    with (sandbox / "data" / "benchmarks.csv").open("a", encoding="utf-8") as fh:
        fh.write("2027-01-04,4\n")
    assert rj.lagging_benchmark(sandbox, _env(), tmp_path, freeze=_freeze) == []


def test_a_green_freeze_on_a_short_benchmark_is_named_and_the_ledger_put_back(sandbox, tmp_path):
    before = (sandbox / "data" / "track_record.json").read_bytes()

    def silent(root, env, archive, log):       # before L1: "no new closed months", exit 0; or a month struck short
        (root / "data" / "track_record.json").write_text("{}")
        log.write_text("→ no new closed months\n")
        return 0

    faults = rj.lagging_benchmark(sandbox, _env(), tmp_path, freeze=silent)
    assert "ended green with the benchmark at 2026-12-31" in faults[0] and "track_record.json" in faults[1]
    assert (sandbox / "data" / "track_record.json").read_bytes() == before


def test_a_freeze_that_fails_for_another_reason_is_not_taken_for_the_guard(sandbox, tmp_path):
    def broken(root, env, archive, log):
        log.write_text("✗ no Screener closes for this universe\n")
        return 1

    assert "another reason" in rj.lagging_benchmark(sandbox, _env(), tmp_path, freeze=broken)[0]


def test_the_guards_own_words_are_the_freezes():
    # What `lagging_benchmark` reads in the log is what update_track_record prints.
    assert '"✗ the benchmark ends' in (ROOT / "scripts" / "update_track_record.py").read_text(encoding="utf-8")


def test_a_queued_run_on_the_workflow_as_it_is_writes_nothing(sandbox, tmp_path):
    assert rj.queued_freeze(sandbox, _env(), tmp_path, freeze=_freeze) == []


def test_a_queued_run_on_its_trigger_commit_is_caught_writing_the_month_twice(sandbox, tmp_path):
    workflow = sandbox / rj.FREEZE_WORKFLOW
    text = workflow.read_text(encoding="utf-8")
    assert text.count(CHECKOUT_REF) == 1
    workflow.write_text(text.replace(CHECKOUT_REF, ""), encoding="utf-8")      # as it was before S309
    faults = rj.queued_freeze(sandbox, _env(), tmp_path, freeze=_freeze)
    assert len(faults) == 1 and "froze a frozen month again (track_record.json" in faults[0]


def test_a_sandbox_with_nothing_to_freeze_is_not_a_pass(sandbox, tmp_path):
    def nothing(root, env, archive, log):
        log.write_text("→ no new closed months\n")
        return 0

    assert "froze nothing" in rj.queued_freeze(sandbox, _env(), tmp_path, freeze=nothing)[0]
