"""The night catch-up starts a missed writer once, never one it must not, and names what it cannot fix (S248)."""
import importlib.util
import sys
from datetime import date, datetime, UTC
from pathlib import Path

import pandas as pd

from src.core import datasets as ds

_spec = importlib.util.spec_from_file_location("data_catchup", Path(__file__).resolve().parents[1] / "scripts/data_catchup.py")
dc = importlib.util.module_from_spec(_spec)
sys.modules["data_catchup"] = dc  # its dataclasses look themselves up there
_spec.loader.exec_module(dc)

MORNING = date(2026, 12, 1)          # 05:07 IST on 1 Dec 2026
DUE = date(2026, 11, 30)


def _root(tmp_path, **ends):
    """A checkout whose dated files end on the given days (by file name stem), the rest on 30 Nov."""
    for d in ds.DATASETS:
        if d.kind == ds.REFERENCE or not d.in_git:
            continue
        p = tmp_path / d.file
        p.parent.mkdir(parents=True, exist_ok=True)
        end = ends.get(Path(d.file).stem, "2026-11-30")
        if d.how == "dii_day":
            pd.DataFrame({"kind": ["day"], "period": [ends.get("nse_dii", "2026-11-26")], "net": [1.0]}).to_csv(p, index=False)
        elif d.how == "month":
            pd.DataFrame({"month": [ends.get(Path(d.file).stem, "2026-10")]}).to_csv(p, index=False)
        elif p.suffix == ".json":
            p.write_text('{"%s": "%s"}' % (d.how, end if d.kind != ds.MONTHLY else ends.get(Path(d.file).stem, "2026-10-30")))
        elif d.kind == ds.MONTHLY:
            pd.DataFrame({d.how: [ends.get(Path(d.file).stem, "2026-10-01")]}).to_csv(p, index=False)
        else:
            pd.DataFrame({d.how: [end]}).to_csv(p, index=False)
    return tmp_path


def _findings(root, target=DUE, today=MORNING):
    return [f for f in (dc.check(d, root, target, today) for d in ds.DATASETS) if f is not None]


def _ran(day, hh=0):
    return dc.RunState(last_success=datetime(2026, 11, day, hh, 42, tzinfo=UTC), last_success_url="run")


def test_the_30_nov_night_dispatches_the_two_missed_jobs(tmp_path):
    # 1 Dec 2026: GitHub never started nse_indices (30 Nov 14:10 UTC) nor either fii_dii slot; both files end 27 Nov.
    # Under the page's rule FII/DII may lag a session, but NSE keeps no history: the catch-up must not wait.
    root = _root(tmp_path, nse_indices_recent="2026-11-27", fii_dii_flows="2026-11-27")
    found = {f.dataset.file: f for f in _findings(root) if f.behind}
    assert set(found) == {"data/nse_indices_recent.csv", "data/fii_dii_flows.csv"}
    actions = dc.plan(_findings(root), {"fii_dii.yml": _ran(28), "nse_indices.yml": _ran(28)}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in actions] == [("nse_indices.yml", "dispatch"), ("fii_dii.yml", "dispatch")]


def test_a_job_that_ran_after_the_data_was_due_is_not_started_again(tmp_path):
    # nse_indices ran green at 1 Dec 01:42 UTC (after 30 Nov 22:30 IST) and the file still ends 27 Nov: NSE has not
    # posted, or refused. Not started again; the 07:07 slot names it with the run.
    root = _root(tmp_path, nse_indices_recent="2026-11-27")
    after = dc.RunState(last_success=datetime(2026, 12, 1, 1, 42, tzinfo=UTC), last_success_url="u")
    actions = dc.plan(_findings(root), {"nse_indices.yml": after}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in actions] == [("nse_indices.yml", "not published")]
    assert "u" in actions[0].reason
    # NSE's FII/DII report keeps no history: retried every slot all the same.
    root = _root(tmp_path, nse_indices_recent="2026-11-30", fii_dii_flows="2026-11-27")
    actions = dc.plan(_findings(root), {"fii_dii.yml": after}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in actions] == [("fii_dii.yml", "dispatch")]
    assert "retried" in actions[0].reason


def test_a_running_or_upstream_run_covers_the_writer(tmp_path):
    root = _root(tmp_path, benchmarks="2026-11-27", breadth_history="2026-11-27")
    # The price step dispatched the Screener sync: the daily sync and the long file's nightly build follow it.
    actions = dc.plan(_findings(root), {}, held=False, covered=dc.covered_by_price_step("screener"))
    assert {(a.writer, a.verb) for a in actions} == {("daily_sync.yml", "running"), ("nse_long_prices.yml", "running")}
    # A daily sync already running covers the long file too.
    actions = dc.plan(_findings(root), {"daily_sync.yml": dc.RunState(busy=True)}, held=False, covered=set())
    assert {a.verb for a in actions} == {"running"}
    # Nothing running: the daily sync is dispatched, once, and the long file's build counts as following it.
    actions = dc.plan(_findings(root), {"daily_sync.yml": _ran(27)}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in actions] == [("daily_sync.yml", "dispatch"), ("nse_long_prices.yml", "running")]


def test_the_long_file_is_never_dispatched_and_a_hold_is_no_issue(tmp_path):
    root = _root(tmp_path, breadth_history="2026-11-27")
    held = dc.plan(_findings(root), {}, held=True, covered=set())
    assert [(a.writer, a.verb) for a in held] == [("nse_long_prices.yml", "held")]
    f = next(f for f in _findings(root) if f.behind)
    assert not dc.should_open(f, held[0], escalate=True)
    alone = dc.plan(_findings(root), {}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in alone] == [("nse_long_prices.yml", "alert only")]
    assert dc.should_open(f, alone[0], escalate=True)
    assert not dc.should_open(f, alone[0], escalate=False)   # the 05:07 slot only acts; 07:07 names


def test_cannot_tell_the_session_dispatches_and_opens_no_issue(tmp_path):
    root = _root(tmp_path)
    found = [f for f in _findings(root, target=None) if f.behind]
    assert found and all(f.due_since is None for f in found if f.dataset.kind == ds.DAILY)
    actions = dc.plan(found, {}, held=False, covered=set())
    assert ("nse_indices.yml", "dispatch") in {(a.writer, a.verb) for a in actions}
    assert not any(dc.should_open(f, None, escalate=True) for f in found if f.dataset.kind == ds.DAILY)


def test_monthly_and_weekly_rules(tmp_path):
    root = _root(tmp_path)
    assert not any(f.behind for f in _findings(root, today=date(2026, 12, 6)))
    late = {f.dataset.file for f in _findings(root, today=date(2026, 12, 7)) if f.behind}
    assert {"data/momentum_health.csv", "data/momentum_health_latest.json", "data/book_exposure.csv"} <= late
    root = _root(tmp_path, backtest_reference="2026-11-20")
    assert "data/backtest_reference.json" in {f.dataset.file for f in _findings(root) if f.behind}


def test_the_nse_dii_workbook_may_trail_two_sessions(tmp_path):
    assert not any(f.behind for f in _findings(_root(tmp_path, nse_dii="2026-11-26")))
    assert "data/nse_dii.csv" in {f.dataset.file for f in _findings(_root(tmp_path, nse_dii="2026-11-25")) if f.behind}


def test_the_app_pack_is_dispatched_only_when_a_commit_is_newer():
    commit = datetime(2026, 12, 1, 4, 1, tzinfo=UTC)
    assert dc.pack_action(commit, dc.RunState(last_success=datetime(2026, 12, 1, 3, 54, tzinfo=UTC)), False).verb == "dispatch"
    assert dc.pack_action(commit, dc.RunState(last_success=datetime(2026, 12, 1, 4, 2, tzinfo=UTC)), False) is None
    assert dc.pack_action(commit, dc.RunState(busy=True), False) is None
    assert dc.pack_action(commit, dc.RunState(), True) is None       # a dispatched writer starts it when it ends
    assert dc.pack_action(None, dc.RunState(), False) is None


def test_the_committed_files_are_within_their_rules_on_a_settled_session():
    # The checkout itself reads end to end (a reader broken on the real files would call everything behind).
    found = _findings(Path(__file__).resolve().parents[1], target=None)
    assert len(found) == sum(1 for d in ds.DATASETS if d.kind != ds.REFERENCE and d.in_git)
