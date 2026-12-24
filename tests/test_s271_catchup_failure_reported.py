"""S271: a red run the catch-up dispatched reaches its failure issue at the next green scan.

GitHub starts no workflow_run event for a run made with a workflow's own token, so the `alert` job of
scheduled_failure_alert.yml never ran for the catch-up's dispatches (3 Dec 2026: fii_dii 47199061122 and
results_calendar 47199065547, 20:43 UTC, triggering actor github-actions[bot], on neither #772 nor #773). The
daily schedule watchdog was the first to report them, up to a day later. The green scan runs three times a day
and now reports them itself, once per run, in the alert job's words.
"""
import datetime as dt
import importlib.util
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
BOT = {"login": "github-actions[bot]", "type": "Bot"}
OWNER = {"login": "Pareshking", "type": "User"}
NAME = "FII and DII flows (daily)"


def _scan():
    spec = importlib.util.spec_from_file_location("alert_green_scan_s271", ROOT / "scripts/alert_green_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run(i, conclusion="failure", event="workflow_dispatch", by=BOT, at="2026-12-03T20:43:56Z", took=120):
    start = dt.datetime.fromisoformat(at.replace("Z", "+00:00"))
    end = (start + dt.timedelta(seconds=took)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": i, "name": NAME, "event": event, "head_branch": "main", "status": "completed",
            "conclusion": conclusion, "created_at": at, "run_started_at": at, "updated_at": end,
            "triggering_actor": by, "html_url": f"https://github.com/o/r/actions/runs/{i}", "head_sha": "48d9b04aaaa"}


def test_only_a_red_catch_up_run_is_reported_here():
    scan = _scan()
    assert scan.unreported_failure(_run(1)) == "failure"
    assert scan.unreported_failure(_run(2, conclusion="timed_out")) == "timed_out"
    assert scan.unreported_failure(_run(3, conclusion="success")) is None
    # The alert job reports these itself; the scan stays out of it.
    assert scan.unreported_failure(_run(4, event="schedule", by=OWNER)) is None
    assert scan.unreported_failure(_run(5, event="workflow_run", by=OWNER)) is None
    # A dispatch by hand has a person watching it.
    assert scan.unreported_failure(_run(6, by=OWNER)) is None


def test_a_cancelled_catch_up_run_is_reported_only_when_it_ran():
    scan = _scan()
    # A queued run replaced by a newer one never ran: the alert job's gate is 5 minutes.
    assert scan.unreported_failure(_run(1, conclusion="cancelled", took=120)) is None
    assert scan.unreported_failure(_run(2, conclusion="cancelled", took=600)) == \
        "cancelled after 600s (likely its timeout)"
    no_start = dict(_run(3, conclusion="cancelled"), run_started_at=None)
    assert scan.unreported_failure(no_start) == "cancelled"
    # The gate is the alert job's: `if [ "${ran}" -lt 300 ]`.
    text = (ROOT / ".github/workflows/scheduled_failure_alert.yml").read_text(encoding="utf-8")
    assert f'-lt {scan.CANCELLED_RAN_S} ]' in text


def _main(monkeypatch, scan, runs, issue=None, mentioned=False):
    calls = []
    monkeypatch.setenv("GH_REPO", "o/r")
    monkeypatch.setattr(scan, "watched_names", lambda: [NAME])
    monkeypatch.setattr(scan, "_runs", lambda repo, names: runs)
    monkeypatch.setattr(scan, "_open_issue", lambda repo, title: issue if title.startswith("Scheduled workflow failing") else None)
    monkeypatch.setattr(scan, "_mentions", lambda repo, number, url: mentioned)
    monkeypatch.setattr(scan, "_warnings", lambda repo, run_id: [])
    monkeypatch.setattr(scan, "_held", lambda repo, name: False)
    monkeypatch.setattr(scan, "_gh", lambda *a, **k: calls.append(a) or "")
    assert scan.main() == 0
    return [c for c in calls if c[0] == "issue" and c[1] != "list"]


def test_the_scan_comments_on_the_open_issue_once_per_run(monkeypatch):
    scan = _scan()
    older_green = _run(1, conclusion="success", event="schedule", by=OWNER, at="2026-12-03T14:47:00Z")
    red = _run(47199061122)
    wrote = _main(monkeypatch, scan, [older_green, red], issue=772)
    assert len(wrote) == 1 and wrote[0][:3] == ("issue", "comment", "772")
    body = wrote[0][wrote[0].index("--body") + 1]
    assert body.startswith(f"**{NAME}** failure on `48d9b04`: https://github.com/o/r/actions/runs/47199061122")
    # Already named on the issue: nothing more is written, so three scans a day make one comment.
    assert _main(monkeypatch, scan, [older_green, red], issue=772, mentioned=True) == []


def test_the_scan_opens_the_issue_when_none_is_open(monkeypatch):
    scan = _scan()
    wrote = _main(monkeypatch, scan, [_run(9)], issue=None)
    assert len(wrote) == 1 and wrote[0][:2] == ("issue", "create")
    args = wrote[0]
    assert args[args.index("--title") + 1] == f"Scheduled workflow failing: {NAME}"
    assert args[args.index("--label") + 1] == "scheduled-failure"
    assert "Close this issue once the workflow is green again." in args[args.index("--body") + 1]


def test_a_red_scheduled_run_is_still_left_to_the_alert_job(monkeypatch):
    scan = _scan()
    assert _main(monkeypatch, scan, [_run(5, event="schedule", by=OWNER)], issue=772) == []
    # A catch-up failure followed by a green catch-up run closes the issue, as before.
    wrote = _main(monkeypatch, scan, [_run(6), _run(7, conclusion="success", at="2026-12-03T21:30:00Z")], issue=772)
    assert [c[:3] for c in wrote] == [("issue", "comment", "772"), ("issue", "close", "772")]


def test_the_issue_title_is_the_one_the_alert_job_and_the_watchdog_use():
    alert = (ROOT / ".github/workflows/scheduled_failure_alert.yml").read_text(encoding="utf-8")
    watchdog = (ROOT / ".github/workflows/schedule_watchdog.yml").read_text(encoding="utf-8")
    assert 'title="Scheduled workflow failing: ${WORKFLOW}"' in alert
    assert 'title = f"Scheduled workflow failing: {name}"' in watchdog
    assert 'title = f"Scheduled workflow failing: {name}"' in (ROOT / "scripts/alert_green_scan.py").read_text(encoding="utf-8")
    # And the scan runs where the S271 report is needed: three times a day, and from the watchdog.
    wf = yaml.safe_load(alert)
    assert "python scripts/alert_green_scan.py" in str(wf["jobs"]["green"]["steps"])
    assert "python scripts/alert_green_scan.py" in watchdog


def test_a_run_that_never_ran_does_not_hide_the_run_before_it(monkeypatch):
    """3 Dec 2026: the skipped chained run 47180485462 of "NSE long price file" (19:02 UTC, 1 s) was taken as the
    latest, so the scan printed "latest unattended run skipped" and read past its green run 47153102444."""
    scan = _scan()
    green = _run(47153102444, conclusion="success", event="workflow_run", by=OWNER, at="2026-12-03T16:39:06Z", took=197)
    skipped = _run(47180485462, conclusion="skipped", event="workflow_run", by=OWNER, at="2026-12-03T19:02:01Z", took=1)
    queued = _run(3, conclusion="cancelled", event="schedule", by=OWNER, at="2026-12-03T19:30:00Z", took=4)
    assert scan.latest_unattended([green, skipped, queued], [NAME])[NAME]["id"] == 47153102444
    # A green run behind a skipped one still closes the issue.
    wrote = _main(monkeypatch, scan, [green, skipped], issue=780)
    assert [c[:3] for c in wrote] == [("issue", "comment", "780"), ("issue", "close", "780")]
    # A red catch-up run behind a skipped one is still reported (S271).
    red = _run(47199061122, at="2026-12-03T20:43:56Z")
    later_skip = _run(5, conclusion="skipped", event="workflow_run", by=OWNER, at="2026-12-03T21:00:00Z", took=1)
    wrote = _main(monkeypatch, scan, [green, red, later_skip], issue=772)
    assert [c[:3] for c in wrote] == [("issue", "comment", "772")]
    # A cancelled run that ran (its timeout) is still the latest one.
    timed_out = _run(6, conclusion="cancelled", event="schedule", by=OWNER, at="2026-12-03T22:00:00Z", took=3600)
    assert scan.latest_unattended([green, timed_out], [NAME])[NAME]["id"] == 6


def test_the_scan_and_the_watchdog_agree_on_which_runs_ran(monkeypatch):
    wf = ROOT / ".github/workflows/schedule_watchdog.yml"
    code = next(s["run"] for s in yaml.safe_load(wf.read_text(encoding="utf-8"))["jobs"]["watch"]["steps"]
                if s.get("id") == "scan").split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
    monkeypatch.setenv("GITHUB_WORKSPACE", str(ROOT))
    namespace = {"__name__": "schedule_watchdog"}
    exec(compile(code, str(wf), "exec"), namespace)  # noqa: S102
    watchdog_ran = namespace["ran"]
    scan = _scan()
    cases = [_run(1), _run(2, conclusion="success"), _run(3, conclusion="skipped", took=1),
             _run(4, conclusion="cancelled", took=4), _run(5, conclusion="cancelled", took=299),
             _run(6, conclusion="cancelled", took=300), _run(7, conclusion="cancelled", took=7200),
             dict(_run(8, conclusion="cancelled"), run_started_at=None), _run(9, conclusion="timed_out")]
    assert [scan.ran(r) for r in cases] == [watchdog_ran(r) for r in cases]
    assert [scan.ran(r) for r in cases] == [True, True, False, False, False, True, True, True, True]
