"""S310 F12, U08-05 and F32 (audit 23 Dec 2026): what the alerts and Production QA say.

F12 (U08-04): warning issues never closed (#704: 17 comments in four weeks, a new "DID NOT RUN" the 17th), and the
watchdog's 12 h grace was below December's 17-22 h queue delays. U08-05: nothing named a merge whose message skipped
CI. F32 (U13-04): QA read a "Data from:" line the owner had removed, so the live site on its backup copy passed.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = "Daily NSE Momentum Data Sync"


def _scan():
    spec = importlib.util.spec_from_file_location("alert_green_scan_s310", ROOT / "scripts/alert_green_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run(i, conclusion="success", at="2026-12-23T20:00:00Z"):
    return {"id": i, "name": NAME, "event": "schedule", "head_branch": "main", "status": "completed",
            "conclusion": conclusion, "created_at": at, "run_started_at": at, "updated_at": at,
            "html_url": f"https://github.com/o/r/actions/runs/{i}", "head_sha": "abcdef1234"}


# ── F12: warning issues ────────────────────────────────────────────────────────────────────────────────────────────

def test_a_warning_the_issue_has_not_held_is_marked_new_and_listed_first():
    scan = _scan()
    seen = "- ETF check: 3 of 40 DISAGREE (gap 1.2%)\n- Benchmark 2 sessions behind"
    lines = scan.new_first(["Benchmark 3 sessions behind", "Corporate-actions check DID NOT RUN (exit 2)",
                            "ETF check: 5 of 41 DISAGREE (gap 0.9%)"], seen)
    assert lines == ["- **(new)** Corporate-actions check DID NOT RUN (exit 2)",
                     "- Benchmark 3 sessions behind", "- ETF check: 5 of 41 DISAGREE (gap 0.9%)"]


def _main(monkeypatch, scan, runs, warns, warning_issue=704, unread=False):
    calls = []
    monkeypatch.setenv("GH_REPO", "o/r")
    monkeypatch.setattr(scan, "watched_names", lambda: [NAME])
    monkeypatch.setattr(scan, "_runs", lambda repo, names: runs)
    monkeypatch.setattr(scan, "_open_issue",
                        lambda repo, title: warning_issue if title.startswith("Scheduled workflow warning") else None)
    monkeypatch.setattr(scan, "_issue_text", lambda repo, number: "earlier comments")

    def warnings(repo, run_id):
        if unread:
            scan._UNREAD.add(int(run_id))
        return warns.get(run_id, [])

    monkeypatch.setattr(scan, "_warnings", warnings)
    monkeypatch.setattr(scan, "_held", lambda repo, name: False)
    monkeypatch.setattr(scan, "_gh", lambda *a, **k: calls.append(a) or "")
    assert scan.main() == 0
    return [c[:3] for c in calls if c[0] == "issue" and c[1] != "list"]      # what it wrote, not what it read


def _ago(hours: int) -> str:
    return (dt.datetime.now(dt.UTC) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_the_warning_issue_closes_when_the_latest_run_is_green_with_none(monkeypatch):
    wrote = _main(monkeypatch, _scan(), [_run(1, at=_ago(3)), _run(2, at=_ago(1))], {1: ["ETF 3 DISAGREE"]})
    # The earlier run's warning gets an issue of its own (S311), and the workflow's closes on the latest run's word.
    assert wrote == [("issue", "create", "--repo"), ("issue", "comment", "704"), ("issue", "close", "704")]


def test_the_warning_issue_stays_open_while_the_latest_run_warns_or_cannot_be_read(monkeypatch):
    capped = _scan()
    monkeypatch.setattr(capped, "MAX_NEW_ISSUES", 0)      # the kind has no issue of its own, so the workflow's holds it
    assert ("issue", "close", "704") not in _main(monkeypatch, capped, [_run(2)], {2: ["ETF 3 DISAGREE"]})
    assert _main(monkeypatch, _scan(), [_run(2)], {}, unread=True) == []
    assert ("issue", "close", "704") not in _main(monkeypatch, _scan(), [_run(2, conclusion="failure")], {})
    assert _main(monkeypatch, _scan(), [_run(2)], {}, warning_issue=None) == []          # nothing open, nothing done


def test_the_watchdog_waits_a_day_before_calling_a_schedule_not_firing():
    wd = yaml.safe_load((ROOT / ".github/workflows/schedule_watchdog.yml").read_text(encoding="utf-8"))
    run = next(s["run"] for s in wd["jobs"]["watch"]["steps"] if s.get("id") == "scan")
    space = {"__name__": "schedule_watchdog"}
    exec(compile(run.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0], "watchdog", "exec"), space)  # noqa: S102
    assert space["GRACE"] == dt.timedelta(hours=24)
    report = next(s["run"] for s in wd["jobs"]["watch"]["steps"] if s.get("name") == "Report the schedules that have not fired")
    assert "24h of grace" in report


# ── U08-05: a merge on main that skipped CI ────────────────────────────────────────────────────────────────────────

def _guard():
    spec = importlib.util.spec_from_file_location("skip_ci_guard_s310", ROOT / "scripts/skip_ci_guard.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _entry(sha, author, subject, body):
    g = _guard()
    return f"{sha}{g.FIELD}{author}{g.FIELD}{subject}{g.FIELD}{subject}\n\n{body}{g.SEP}\n"


MARK = "[" + "skip ci" + "]"     # not typed whole: a copy of this file's text in a message must not skip CI


def test_a_person_s_commit_whose_body_skips_ci_is_named():
    g = _guard()
    log = (_entry("a" * 40, "owner", "S303 fix round (#836)", f"* round 1 {MARK}\n* round 2")
           + _entry("b" * 40, g.BOT, "chore(data): results calendar", MARK)
           + _entry("c" * 40, "owner", "S309 PR 4 (#863)", "no marker here")
           + _entry("d" * 40, "owner", "x (#1)", "[Skip Actions] by hand"))
    hits = g.flagged(log)
    assert [h[0][:1] for h in hits] == ["a", "d"]
    assert hits[0][2] == MARK


def test_the_guard_reads_main_and_only_warns(tmp_path, monkeypatch, capsys):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "owner")
    git("commit", "-q", "--allow-empty", "-m", f"S1 (#2)\n\n* a branch commit {MARK}")
    git("-c", "user.name=github-actions[bot]", "commit", "-q", "--allow-empty", "-m", f"chore(data): x {MARK}")
    monkeypatch.chdir(tmp_path)
    g = _guard()
    assert g.main(["--hours", "48"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1 and out[0].startswith("::warning::") and "S1 (#2)" in out[0]
    wd = yaml.safe_load((ROOT / ".github/workflows/schedule_watchdog.yml").read_text(encoding="utf-8"))
    steps = [s.get("run", "") for s in wd["jobs"]["watch"]["steps"]]
    guard = next(i for i, s in enumerate(steps) if "skip_ci_guard.py" in s)
    scan = next(i for i, s in enumerate(steps) if s.strip() == "python scripts/alert_green_scan.py")
    assert guard < scan
    assert "Schedule watchdog (daily)" in (ROOT / ".github/workflows/scheduled_failure_alert.yml").read_text(
        encoding="utf-8"), "the watchdog's warnings reach the warning issue"


# ── F32: where the live site's files came from ─────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def qa():
    spec = importlib.util.spec_from_file_location("production_qa_s310", ROOT / "scripts/production_qa.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_qa_reads_the_sources_from_the_telemetry(qa):
    live = {"r2_rankings": "ok", "r2_rankings_as_of": "2026-12-23", "r2_rankings_s": 0.4,
            "source_rankings": "r2", "source_rankings_nano": "r2", "source_app_pack": "r2", "source_nse_closes": "r2"}
    line, failures = qa.judge_data_source(live)
    assert line == "R2 (4 files)" and failures == []
    assert qa.judge_data_source({})[1] == []


def test_the_backup_copy_on_the_live_site_is_named_not_failed_yet(qa):
    """Report-only until a week of runs shows the live values (a file served from the release by design would
    otherwise turn every launch-week run red)."""
    facts = {"r2_screener_store": "ConnectTimeout", "source_screener_store": "release", "source_rankings": "r2"}
    line, failures = qa.judge_data_source(facts)
    assert line == "the backup copy for screener_store (R2 screener_store: ConnectTimeout), R2 for 1"
    assert failures == []


def test_qa_no_longer_waits_for_the_removed_footer_line():
    text = (ROOT / "scripts/production_qa.py").read_text(encoding="utf-8")
    assert "def read_data_source" not in text and "Data from:\\s" not in text
    assert "judge_data_source(" in text and 'print(f"data loaded from      : {report[\'data_source\']}"' in text
