"""The alert board must be able to tell the truth (TODO S116).

Three things no other test held:

(f) The alert matches a workflow by its DISPLAY NAME, so renaming a workflow
    drops it from the watch list silently. All 26 scheduled workflows matched
    on 10 Nov 2026 -- this asserts it stays that way, and fails on a rename.
(b)+(a) A green run must be able to close a failure issue and to report a
    `::warning::` annotation. Both paths used to sit behind a failure gate.
(c)+(e) The schedule watchdog's cron arithmetic, which decides whether a
    workflow that produced no run at all is overdue. momentum_health.yml's
    cron matched 2-6 November, before the file was written on 8 November; it
    must not be called overdue until its first real fire, 2 Dec 2026.
"""
import datetime as dt
import pathlib

import pytest

# Imported, not importorskip: PyYAML is pinned in requirements.txt (pyyaml==6.0.4), so a skip would only
# hide a missing dependency (S264 T04-020).
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github/workflows").glob("*.yml"))
ALERT = ROOT / ".github/workflows/scheduled_failure_alert.yml"
WATCHDOG = ROOT / ".github/workflows/schedule_watchdog.yml"
UTC = dt.UTC


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _on(wf):
    # PyYAML reads a bare `on:` key as the boolean True.
    return wf.get(True) or wf.get("on")


def _scheduled():
    out = {}
    for path in WORKFLOWS:
        wf = _load(path)
        on = _on(wf)
        if isinstance(on, dict) and "schedule" in on:
            out[path.name] = wf["name"]
    return out


def test_every_scheduled_workflow_is_in_the_alert_watch_list():
    watched = set(_on(_load(ALERT))["workflow_run"]["workflows"])
    missing = {
        f"{file} ({name})"
        for file, name in _scheduled().items()
        # The alert's own scan schedule is watched from outside, by the watchdog.
        if name not in watched and file != ALERT.name
    }
    assert missing == set(), (
        "these scheduled workflows are not watched by the failure alert; a "
        "rename must be mirrored in scheduled_failure_alert.yml"
    )


def test_the_watch_list_names_no_workflow_that_does_not_exist():
    """The other half of a rename: the old name left behind watches nothing."""
    watched = set(_on(_load(ALERT))["workflow_run"]["workflows"])
    names = {_load(p).get("name") for p in WORKFLOWS}
    assert watched - names == set()


def test_a_green_run_can_close_the_issue_and_report_its_warnings():
    jobs = _load(ALERT)["jobs"]
    assert "green" in jobs, "no green path: a recovery can never close an issue"
    green = jobs["green"]
    # Since 17 Nov 2026 (S141) the green path is a scan, not a job per run.
    assert "'schedule'" in green["if"]
    runs = "\n".join(step.get("run", "") for step in green["steps"])
    assert "scripts/alert_green_scan.py" in runs
    scan = (ROOT / "scripts/alert_green_scan.py").read_text(encoding="utf-8")
    assert "/annotations" in scan, "a warning on a green run must be read back"
    assert 'annotation_level") in ("warning", "failure")' in scan      # a failed step that may fail as well (S430)
    assert '"issue", "close"' in scan, "a recovered workflow must close its issue"
    # The failure path stays immediate and reachable only on a failure.
    assert "'failure'" in jobs["alert"]["if"]
    assert "github.event_name == 'workflow_run'" in jobs["alert"]["if"]
    on = _on(_load(ALERT))
    assert on["schedule"] and "workflow_run" in on


def test_the_scan_takes_the_latest_unattended_main_run_of_each_watched_workflow():
    import importlib.util

    spec = importlib.util.spec_from_file_location("alert_green_scan", ROOT / "scripts/alert_green_scan.py")
    scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan)

    def run(i, name, event="schedule", branch="main", status="completed", at="2026-11-17T01:00:00Z"):
        return {"id": i, "name": name, "event": event, "head_branch": branch, "status": status,
                "created_at": at}

    runs = [run(1, "A", at="2026-11-16T01:00:00Z"), run(2, "A", at="2026-11-17T01:00:00Z"),
            run(3, "A", event="push", at="2026-11-17T05:00:00Z"),           # a person was watching
            run(4, "B", branch="feature"), run(5, "B", event="workflow_run"),
            run(6, "C", status="in_progress"), run(7, "Z"),                # Z is not watched
            run(8, "V1 Production QA", at="2026-11-17T01:00:00Z"),
            run(9, "V1 Production QA", event="push", at="2026-11-17T06:00:00Z")]  # a merge: nobody watching (S225 (5))
    got = scan.latest_unattended(runs, ["A", "B", "C", "V1 Production QA"])
    assert {k: v["id"] for k, v in got.items()} == {"A": 2, "B": 5, "V1 Production QA": 9}
    assert set(scan.watched_names()) >= {"Daily NSE Momentum Data Sync", "Screener daily price sync (overnight)"}


def test_the_alert_never_queues_behind_another_alert_run():
    """21 alert runs were discarded by one shared concurrency group (S116 e)."""
    group = _load(ALERT)["concurrency"]["group"]
    assert "workflow_run.id" in group and "github.run_id" in group


def test_the_watchdog_watches_the_alert_itself():
    text = WATCHDOG.read_text(encoding="utf-8")
    alert_name = _load(ALERT)["name"]
    # The watchdog scans every workflow file with `on: schedule` (the alert's
    # scan included since 17 Nov 2026), and its reconciliation pass covers the
    # failure half: a
    # failed latest scheduled run with no open issue is reported from outside.
    assert "unreported" in text
    assert 'if not isinstance(on, dict) or "schedule" not in on:' in text
    # The alert is one of the workflows that loop takes: it has a schedule of its own (S264 T03-025: this
    # line read `assert alert_name`, true for any non-empty name).
    assert _scheduled()[ALERT.name] == alert_name


def _watchdog_module():
    run = next(
        step["run"]
        for step in _load(WATCHDOG)["jobs"]["watch"]["steps"]
        if step.get("id") == "scan"
    )
    code = run.split("<<'PY'\n", 1)[1].rsplit("\nPY", 1)[0]
    namespace = {"__name__": "schedule_watchdog"}
    exec(compile(code, str(WATCHDOG), "exec"), namespace)  # noqa: S102
    return namespace


@pytest.fixture(scope="module")
def watchdog():
    return _watchdog_module()


def test_cron_fields_are_read_the_way_github_reads_them(watchdog):
    cron = watchdog["Cron"]("30 17 * * 1-5")
    # Friday 6 Nov 2026 17:30 UTC fires; the Saturday does not.
    assert cron.matches(dt.datetime(2026, 11, 6, 17, 30, tzinfo=UTC))
    assert not cron.matches(dt.datetime(2026, 11, 7, 17, 30, tzinfo=UTC))
    assert not cron.matches(dt.datetime(2026, 11, 6, 17, 31, tzinfo=UTC))
    every_six = watchdog["Cron"]("0 */6 * * *")
    assert every_six.matches(dt.datetime(2026, 11, 6, 18, 0, tzinfo=UTC))
    assert not every_six.matches(dt.datetime(2026, 11, 6, 19, 0, tzinfo=UTC))
    sunday = watchdog["Cron"]("40 6 * * 0")
    assert sunday.matches(dt.datetime(2026, 11, 8, 6, 40, tzinfo=UTC))
    assert not sunday.matches(dt.datetime(2026, 11, 9, 6, 40, tzinfo=UTC))


def test_momentum_health_is_not_overdue_before_its_first_fire(watchdog):
    """cron `23 6 2-6 * *`, added 8 Nov 2026, first real fire 2 Dec 06:23."""
    wf = _load(ROOT / ".github/workflows/momentum_health.yml")
    crons = [c["cron"] for c in _on(wf)["schedule"]]
    assert crons == ["23 6 2-6 * *"]
    cron = watchdog["Cron"](crons[0])
    grace = dt.timedelta(hours=12)

    due = cron.last_fire_before(dt.datetime(2026, 11, 10, 5, 41, tzinfo=UTC) - grace)
    assert due == dt.datetime(2026, 11, 6, 6, 23, tzinfo=UTC)
    # ... which is before the file existed, which is what keeps it quiet. The
    # workflow's first commit is the test: a fire due before it is not a miss.
    born = dt.datetime(2026, 11, 8, tzinfo=UTC)
    assert due < born

    # The day after its first real fire, with no run, it IS overdue.
    after = cron.last_fire_before(dt.datetime(2026, 12, 3, 5, 41, tzinfo=UTC) - grace)
    assert after == dt.datetime(2026, 12, 2, 6, 23, tzinfo=UTC)
    assert after > born


def test_a_schedule_with_no_fire_in_the_lookback_is_not_reported(watchdog):
    """29 February: no fire inside 70 days is "nothing due", not "overdue"."""
    cron = watchdog["Cron"]("0 3 29 2 *")
    assert cron.last_fire_before(dt.datetime(2026, 11, 10, tzinfo=UTC)) is None


def test_the_watchdog_also_runs_the_green_scan():
    """GitHub dropped two of the scan's first three slots; the daily watchdog backs it up."""
    wd = _load(WATCHDOG)
    runs = "\n".join(step.get("run", "") for step in wd["jobs"]["watch"]["steps"])
    assert "python scripts/alert_green_scan.py" in runs
    assert wd["permissions"].get("checks") == "read", "the scan reads annotations"


def test_a_push_run_of_production_qa_or_full_validation_alerts_and_the_names_match():
    """S225 (5): merges to main are unattended since 23 Nov 2026."""
    import importlib.util

    cond = _load(ALERT)["jobs"]["alert"]["if"]
    spec = importlib.util.spec_from_file_location("alert_green_scan", ROOT / "scripts/alert_green_scan.py")
    scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan)
    assert "github.event.workflow_run.event == 'push'" in cond
    watched = scan.watched_names()
    for name in scan.PUSH_WATCHED:
        assert f"'{name}'" in cond and name in watched
        wf = next(p for p in (ROOT / ".github/workflows").glob("*.yml") if _load(p).get("name") == name)
        on = _load(wf).get(True) or _load(wf).get("on")
        assert "push" in on


def test_the_green_scan_reads_every_green_run_since_the_last_scan():
    """S225 (4): a warning in an earlier green run between two scans is read too."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("alert_green_scan", ROOT / "scripts/alert_green_scan.py")
    scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan)

    def run(i, at, conclusion="success", event="schedule", name="A"):
        return {"id": i, "name": name, "event": event, "head_branch": "main", "status": "completed",
                "conclusion": conclusion, "created_at": at}

    runs = [run(1, "2026-11-24T00:00:00Z"), run(2, "2026-11-24T10:00:00Z"),
            run(3, "2026-11-24T12:00:00Z", conclusion="failure"), run(4, "2026-11-24T14:00:00Z"),
            run(5, "2026-11-24T15:00:00Z", event="workflow_dispatch")]
    got = scan.green_since(runs, ["A"], "2026-11-24T09:00:00Z")
    assert [r["id"] for r in got["A"]] == [2, 4]
    assert scan.WINDOW_HOURS > 8   # overlaps the 8-hourly scan


def test_the_green_scan_retries_a_passing_github_5xx(monkeypatch):
    # S263 B7: a 502 on an issue comment failed the watchdog on 25 Nov; it is retried, a 404 is not.
    import importlib.util
    import subprocess
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("ags", Path(__file__).resolve().parents[1] / "scripts" / "alert_green_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        bad = len(calls) < 3
        return subprocess.CompletedProcess(cmd, 1 if bad else 0, "ok" if not bad else "",
                                           "non-200 OK status code: 502 Bad Gateway" if bad else "")
    monkeypatch.setattr(mod.subprocess, "run", run)
    assert mod._gh("issue", "comment", "1", sleep=lambda s: None) == "ok" and len(calls) == 3
    calls.clear()
    monkeypatch.setattr(mod.subprocess, "run", lambda cmd, **kw: (calls.append(cmd), subprocess.CompletedProcess(cmd, 1, "", "HTTP 404"))[1])
    import pytest
    with pytest.raises(RuntimeError):
        mod._gh("api", "x", sleep=lambda s: None)
    assert len(calls) == 1


def test_a_held_long_file_keeps_its_failure_issue_open(monkeypatch):
    # S263 B9: a green nightly run that the hold kept from publishing is not a recovery.
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("ags2", Path(__file__).resolve().parents[1] / "scripts" / "alert_green_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    name = "NSE long price file (backtests from 2010)"
    monkeypatch.setattr(mod, "_gh", lambda *a, **k: '["nse_long_hold.json", "x.parquet"]')
    assert mod._held("o/r", name) and not mod._held("o/r", "Daily Sync")
    monkeypatch.setattr(mod, "_gh", lambda *a, **k: '["x.parquet"]')
    assert not mod._held("o/r", name)
    assert name in (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "nse_long_prices.yml").read_text()


def _scan_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("alert_green_scan_k01", ROOT / "scripts/alert_green_scan.py")
    scan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan)
    return scan


def _evaluate():
    import importlib.util

    spec = importlib.util.spec_from_file_location("_gha_expr", ROOT / "tests" / "_gha_expr.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.evaluate


BOT = {"login": "github-actions[bot]", "type": "Bot"}
OWNER = {"login": "Pareshking", "type": "User"}


def test_a_failed_run_the_catch_up_dispatched_opens_the_issue():
    """S264 K01-012: the catch-up's dispatches carried event workflow_dispatch, so a red one opened no issue.

    GitHub names github-actions[bot] as their triggering_actor (runs 46543305848 and 46550813206,
    1 Dec 2026); a dispatch by hand names the person and stays quiet, as before.
    """
    evaluate = _evaluate()
    scan = _scan_module()
    cond = _load(ALERT)["jobs"]["alert"]["if"]
    assert f"'{scan.MACHINE_ACTOR}'" in cond, "the alert and the green scan must name the same login"

    def alerts(event, by=OWNER, conclusion="failure", name="Daily NSE Momentum Data Sync"):
        p = "github.event.workflow_run."
        return evaluate(cond, {"github.event_name": "workflow_run", p + "event": event, p + "conclusion": conclusion,
                               p + "name": name, p + "triggering_actor.login": by["login"]})

    assert alerts("workflow_dispatch", BOT)
    assert alerts("workflow_dispatch", BOT, conclusion="timed_out")
    assert not alerts("workflow_dispatch", BOT, conclusion="success")
    assert not alerts("workflow_dispatch", OWNER)                     # a person was watching
    # What alerted before still does, and nothing else.
    assert alerts("schedule") and alerts("workflow_run")
    assert alerts("push", name="V1 Production QA") and not alerts("push")
    assert not alerts("pull_request", BOT)


def test_the_green_scan_reads_a_run_the_catch_up_dispatched_as_unattended():
    scan = _scan_module()

    def run(i, at, event="schedule", by=OWNER, actor=None, conclusion="success"):
        return {"id": i, "name": "A", "event": event, "head_branch": "main", "status": "completed",
                "conclusion": conclusion, "created_at": at, "triggering_actor": by, "actor": actor or by}

    runs = [run(1, "2026-12-01T00:00:00Z", conclusion="failure"),
            run(2, "2026-12-01T01:00:00Z", event="workflow_dispatch", by=BOT),              # the catch-up: green
            run(3, "2026-12-01T02:00:00Z", event="workflow_dispatch"),                      # by hand
            run(4, "2026-12-01T03:00:00Z", event="workflow_dispatch", by=OWNER, actor=BOT)]  # a person's re-run of 2
    assert scan.machine_dispatched(runs[1]) and not scan.machine_dispatched(runs[2])
    assert not scan.machine_dispatched(runs[3]) and not scan.machine_dispatched(runs[0])
    # The catch-up's green run is the latest unattended one, so it closes the issue run 1 opened ...
    assert scan.latest_unattended(runs, ["A"])["A"]["id"] == 2
    # ... and its warnings are read.
    assert [r["id"] for r in scan.green_since(runs, ["A"], "2026-11-30T00:00:00Z")["A"]] == [2]


LONG = "NSE long price file (backtests from 2010)"


def _wd_run(i, at, event, conclusion, by=OWNER, name=LONG, status="completed", took=600):
    start = dt.datetime.fromisoformat(at.replace("Z", "+00:00"))
    return {"id": i, "name": name, "event": event, "head_branch": "main", "status": status, "conclusion": conclusion,
            "created_at": at, "run_started_at": at,
            "updated_at": (start + dt.timedelta(seconds=took)).strftime("%Y-%m-%dT%H:%M:%SZ"), "triggering_actor": by}


def test_the_watchdog_reconciles_the_newest_unattended_run(watchdog, monkeypatch):
    """A failed scheduled run that a later green catch-up run recovered is not "unreported"; a red catch-up run is."""
    monkeypatch.setenv("GITHUB_WORKSPACE", str(ROOT))
    pick = watchdog["run_to_reconcile"]
    scheduled = _wd_run(1, "2026-11-28T03:30:00Z", "schedule", "failure")
    catchup = _wd_run(2, "2026-12-01T00:12:50Z", "workflow_dispatch", "success", by=BOT)
    by_hand = _wd_run(3, "2026-12-01T09:00:00Z", "workflow_dispatch", "failure")
    assert pick(scheduled, [by_hand, catchup])["id"] == 2      # a person's dispatch is read past
    assert pick(scheduled, [by_hand])["id"] == 1
    assert pick(None, [catchup])["id"] == 2 and pick(None, []) is None
    later = {**scheduled, "id": 4, "created_at": "2026-12-05T03:30:00Z"}
    assert pick(later, [catchup])["id"] == 4


def test_a_green_push_run_of_the_recovery_audit_answers_its_failed_schedule(watchdog, monkeypatch):
    """S288: the recovery audit's 1 Dec scheduled run 46754498505 failed on a month-filed freeze ('2026-11'),
    fixed 2 Dec (S260); its push runs on main were green from then (46942878891, 47419148103), but a push run
    did not count, so #679 named the failure every day until the next schedule, 1 Jan."""
    monkeypatch.setenv("GITHUB_WORKSPACE", str(ROOT))
    pick = watchdog["run_to_reconcile"]
    name = "R2 recovery audit"
    failed = _wd_run(46754498505, "2026-12-01T21:57:08Z", "schedule", "failure", name=name)
    green = _wd_run(47419148103, "2026-12-04T20:29:45Z", "push", "success", name=name)
    assert pick(failed, [green])["id"] == 47419148103
    # A red push run of it is on the alert too: nobody watches a merge's runs (S225 (5)).
    red = _wd_run(5, "2026-12-05T20:00:00Z", "push", "failure", name=name)
    assert pick(failed, [red, green])["id"] == 5


def test_the_watchdog_reads_the_runs_the_green_scan_reads(watchdog, monkeypatch):
    """S264: #718 was closed on 29 Nov by a green chained run; the watchdog read only scheduled (and, from c3a9d09,
    catch-up) runs, so 28 Nov's failed Saturday build 46143195231 stayed on #679 as "not reported"."""
    monkeypatch.setenv("GITHUB_WORKSPACE", str(ROOT))
    pick = watchdog["run_to_reconcile"]
    saturday = _wd_run(46143195231, "2026-11-28T12:08:40Z", "schedule", "failure")
    chained = _wd_run(46325687671, "2026-11-29T23:52:56Z", "workflow_run", "success")
    skipped = _wd_run(46601955828, "2026-12-01T07:52:22Z", "workflow_run", "skipped", took=2)
    assert pick(saturday, [skipped, chained])["id"] == 46325687671    # the run the green scan closed #718 on
    # A red chained run with no issue is still "not reported"; a run that never ran says nothing.
    red = _wd_run(5, "2026-12-01T05:59:09Z", "workflow_run", "failure")
    assert pick(saturday, [skipped, red, chained])["id"] == 5
    queued = _wd_run(6, "2026-12-01T06:00:00Z", "workflow_run", "cancelled", took=3)
    timed_out = _wd_run(7, "2026-12-01T06:30:00Z", "workflow_run", "cancelled", took=7200)
    assert pick(saturday, [queued, chained])["id"] == 46325687671
    assert pick(saturday, [timed_out, chained])["id"] == 7
    # A watched push counts as on the alert; another workflow's push does not.
    qa = "V1 Production QA"
    push_qa = _wd_run(8, "2026-12-02T01:00:00Z", "push", "failure", name=qa)
    assert pick(_wd_run(9, "2026-12-01T01:00:00Z", "schedule", "success", name=qa), [push_qa])["id"] == 8
    assert pick(saturday, [_wd_run(10, "2026-12-02T01:00:00Z", "push", "success")])["id"] == 46143195231
    assert pick(_wd_run(11, "2026-12-02T01:00:00Z", "schedule", "failure", status="in_progress"), [chained])["id"] \
        == 46325687671
    # One test of "unattended" for both: the watchdog loads the green scan's own, and reads the same runs.
    scan = _scan_module()
    text = WATCHDOG.read_text(encoding="utf-8")
    assert "green_scan().unattended" in text and "scripts\" / \"alert_green_scan.py" in text
    query = "?branch=main&status=completed&per_page=30"
    assert query in text and query in (ROOT / "scripts/alert_green_scan.py").read_text(encoding="utf-8")
    assert watchdog["green_scan"]().unattended(chained) and scan.unattended(chained)


def test_the_catch_up_dispatches_with_the_workflow_token():
    """The alert knows a catch-up run by its github-actions[bot] starter: a personal token would make it a person's."""
    doc = _load(ROOT / ".github/workflows/screener_catchup.yml")
    job = doc["jobs"]["check"]
    assert job["env"]["GH_TOKEN"] == "${{ github.token }}"
    for step in job["steps"]:
        assert "GH_TOKEN" not in (step.get("env") or {}), step.get("name")
    runs = "\n".join(step.get("run", "") for step in job["steps"])
    assert "gh workflow run screener_sync.yml" in runs and "scripts/data_catchup.py" in runs
