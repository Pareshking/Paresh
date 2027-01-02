"""The night catch-up starts a missed writer once, never one it must not, and names what it cannot fix (S248)."""
import importlib.util
import json
import sys
from datetime import date, datetime, UTC
from pathlib import Path

import pandas as pd

from src.core import datasets as ds

_spec = importlib.util.spec_from_file_location("data_catchup", Path(__file__).resolve().parents[1] / "scripts/data_catchup.py")
dc = importlib.util.module_from_spec(_spec)
sys.modules["data_catchup"] = dc  # its dataclasses look themselves up there
_spec.loader.exec_module(dc)

# Loaded by its path too (S264 T01-026: `import screener_catchup` worked only when an earlier test had put
# scripts/ on sys.path).
_sc_spec = importlib.util.spec_from_file_location(
    "screener_catchup_under_test", Path(__file__).resolve().parents[1] / "scripts/screener_catchup.py")
sc = importlib.util.module_from_spec(_sc_spec)
_sc_spec.loader.exec_module(sc)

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
        elif d.how == "parquet":
            pd.DataFrame({"A": [1.0]}, index=pd.DatetimeIndex([end])).to_parquet(p)
        elif d.how == "book_month":
            pd.DataFrame({"date": [ends.get(Path(d.file).stem, "2026-10-01")]}).to_csv(p, index=False)
        elif d.how == "header":
            pd.DataFrame({"symbol": ["A"], "2026-10-01": [1.0], end: [1.0]}).to_csv(p, index=False)
        elif d.how == "month":
            pd.DataFrame({"month": [ends.get(Path(d.file).stem, "2026-10")]}).to_csv(p, index=False)
        elif p.suffix == ".json":
            held = "2026-10-30" if d.lag else "2026-11-30"
            p.write_text('{"%s": "%s"}' % (d.how, end if d.kind != ds.MONTHLY else ends.get(Path(d.file).stem, held)))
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


def test_the_indices_file_a_freeze_emptied_is_not_behind(tmp_path):
    # S294: a freeze moves every row of data/nse_indices_recent.csv into the history; the catch-up reads the
    # history's last session, not "missing or unreadable".
    root = _root(tmp_path)
    pd.DataFrame(columns=["date", "key"]).to_csv(root / "data/nse_indices_recent.csv", index=False)
    pd.DataFrame({"date": pd.to_datetime([str(DUE)]), "key": ["nifty 50"]}).to_parquet(
        root / "data/nse_indices_history.parquet")
    f = dc.check(ds.BY_FILE["data/nse_indices_recent.csv"], root, DUE, MORNING)
    assert not f.behind and f.last == pd.Timestamp(DUE)
    # A history that ends before the due session is behind, as a stale file is.
    pd.DataFrame({"date": pd.to_datetime(["2026-11-27"]), "key": ["nifty 50"]}).to_parquet(
        root / "data/nse_indices_history.parquet")
    assert dc.check(ds.BY_FILE["data/nse_indices_recent.csv"], root, DUE, MORNING).behind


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


def test_the_long_file_only_as_a_nightly_build_and_a_hold_is_no_issue(tmp_path):
    root = _root(tmp_path, breadth_history="2026-11-27")
    held = dc.plan(_findings(root), {}, held=True, covered=set())
    assert [(a.writer, a.verb) for a in held] == [("nse_long_prices.yml", "held")]
    f = next(f for f in _findings(root) if f.behind)
    assert not dc.should_open(f, held[0], escalate=True)
    # Not held, and the daily sync current: its nightly build alone (#741), with nightly=yes.
    alone = dc.plan(_findings(root), {}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in alone] == [("nse_long_prices.yml", "dispatch")]
    assert dc.dispatch_inputs("nse_long_prices.yml") == ["-f", "inputs[nightly]=yes"]
    assert dc.dispatch_inputs("nse_indices.yml") == []
    # A fresh dispatch is named only from the 07:07 slot.
    assert dc.should_open(f, alone[0], escalate=True) and not dc.should_open(f, alone[0], escalate=False)


def test_no_issue_while_a_run_that_may_bring_the_file_is_going(tmp_path):
    # 26 and 27 Nov 2026: the Screener chain started 00:57 UTC and was still running at the 07:07 IST slot.
    root = _root(tmp_path, benchmarks="2026-11-27", nse_market_caps="2026-11-27")
    found = [f for f in _findings(root) if f.behind]
    running = dc.plan(found, {"screener_sync.yml": dc.RunState(busy=True)}, held=False, covered=set())
    assert {a.verb for a in running} == {"running"}
    assert not any(dc.should_open(f, running[0], escalate=True) for f in found)
    # Dispatched now: named only from the 07:07 slot, when an earlier slot's dispatch has not brought it.
    sent = dc.plan(found, {"daily_sync.yml": _ran(27)}, held=False, covered=set())
    assert sent[0].verb == "dispatch"
    assert not dc.should_open(found[0], sent[0], escalate=False) and dc.should_open(found[0], sent[0], escalate=True)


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


def test_the_holiday_list_for_next_year_is_asked_for_from_15_december():
    # The committed list ends with 2026; from 1 Jan 2027 every slot would dispatch everything and check nothing.
    only_2026 = lambda year: year == 2026  # noqa: E731
    assert dc.calendar_gap(date(2026, 12, 14), only_2026) is None
    assert dc.calendar_gap(date(2026, 12, 15), only_2026) == 2027
    assert dc.calendar_gap(date(2027, 1, 2), only_2026) == 2027
    assert dc.calendar_gap(date(2026, 12, 20), lambda year: year in (2026, 2027)) is None
    assert "2027" in dc.CALENDAR_TITLE.format(year=2027) and dc.CALENDAR_TITLE.startswith(dc.ISSUE_PREFIX)


def test_weekdays_stand_in_when_the_list_does_not_reach_the_year(monkeypatch):
    # At 05:07 IST on Tue 5 Jan 2027, with no holiday list for 2027, the due session is Mon 4 Jan, not "cannot tell".
    # The list is made not to reach 2027 here (S264 T01-026: the test returned early once the 2027 list was committed).
    from src.core.market_time import INDIA_TZ
    from src.loaders import nse_calendar
    monkeypatch.setattr(nse_calendar, "covers", lambda year: year <= 2026)
    at = datetime(2027, 1, 5, 5, 7, tzinfo=INDIA_TZ)
    assert sc.target_session(at) is None
    assert sc.target_session(at, weekdays_if_unknown=True) == date(2027, 1, 4)


def test_the_book_is_dated_by_its_month_under_either_fill(tmp_path):
    # S245: from the January 2027 book the fill is the previous month's last session (31 Dec 2026).
    for fill, today, behind in (("2026-11-02", date(2026, 12, 7), False), ("2026-12-31", date(2027, 2, 7), False),
                                ("2026-11-02", date(2027, 1, 7), True), ("2026-12-31", date(2027, 3, 8), True)):
        root = _root(tmp_path, book_exposure=fill)
        f = dc.check(ds.BY_FILE["data/book_exposure.csv"], root, DUE, today)
        assert f.behind is behind, (fill, today)


def test_a_press_of_the_page_button_retries_what_the_night_found_not_published(tmp_path):
    # The source posted after the night's green run: the night leaves it, the owner's press starts it again (S249).
    root = _root(tmp_path, nse_indices_recent="2026-11-27")
    after = dc.RunState(last_success=datetime(2026, 12, 1, 1, 42, tzinfo=UTC), last_success_url="u")
    night = dc.plan(_findings(root), {"nse_indices.yml": after}, held=False, covered=set())
    pressed = dc.plan(_findings(root), {"nse_indices.yml": after}, held=False, covered=set(), retry=True)
    assert night[0].verb == "not published" and pressed[0].verb == "dispatch" and "Configuration" in pressed[0].reason
    # Never what the catch-up must not start, nor a second copy of a running job.
    root = _root(tmp_path, nse_indices_recent="2026-11-30", book_exposure="2026-09-01")
    late = [f for f in _findings(root, today=date(2026, 12, 7)) if f.behind]
    verbs = {a.writer: a.verb for a in dc.plan(late, {}, held=False, covered=set(), retry=True)}
    assert verbs["monthly_track_record.yml"] == "alert only"
    root = _root(tmp_path, breadth_history="2026-11-30", nse_indices_recent="2026-11-27")
    busy = {"nse_indices.yml": dc.RunState(busy=True)}
    assert dc.plan(_findings(root), busy, held=False, covered=set(), retry=True)[0].verb == "running"


# ── the files of the new pages' nights (S430) ─────────────────────────────────────────────────────────────────────

NIGHTS = {d.file: d for d in ds.DATASETS if d.kind != ds.REFERENCE and not d.page}


def test_each_file_of_the_new_pages_nights_is_watched():
    for f in ("closes_beside.csv", "highest_close.json", "index_funds.json", "results_days.csv", "results_told.csv", "rule_on_past_prices.json",
              "strong_by_size.csv", "share_changes.csv", "at_limit_study.json", "at_limit.csv", "price_limits.json", "gold.csv", "fear_bonds_cash.csv",
              "reference/nse_result_parts.csv", "reference/nse/index_weights.csv", "reference/nse/founders.csv", "reference/nse/owner_kinds.csv"):
        assert f"data/{f}" in NIGHTS, f
    root = Path(__file__).resolve().parents[1]
    late = [f.detail for d in NIGHTS.values() if (f := dc.check(d, root, None, date(2027, 1, 2))) and d.kind != ds.DAILY and f.behind]
    assert not late                                                         # the checkout's own files, as they stood that day


def _year(every: int) -> int:
    """Most days a file is old in 2027, which each session's night writes anew once its last day is `every` days back."""
    from src.loaders.nse_calendar import sessions
    held, most = pd.Timestamp("2026-12-31"), 0
    open_ = set(sessions("2027-01-01", "2027-12-31"))
    for day in pd.date_range("2027-01-01", "2027-12-31"):
        most = max(most, (day - held).days)                                 # the looks of the day, before its night
        if day in open_ and (day - held).days >= every:
            held = day
    return most


def test_a_weekly_file_does_not_cry_over_a_weekend_or_a_holiday():
    from scripts import build_closes_beside, build_price_limits
    for f, every in (("data/highest_close.json", build_closes_beside.WEEK), ("data/at_limit_study.json", build_price_limits.STUDY_DAYS)):
        assert _year(every) <= ds.BY_FILE[f].lag <= _year(every) + 4, (f, _year(every))
    sunday = ds.BY_FILE["data/rule_on_past_prices.json"]
    assert sunday.lag == ds.BY_FILE["data/backtest_reference.json"].lag == 8 and sunday.writer == "backtest_reference.yml"


def test_a_monthly_file_is_late_from_the_7th_and_a_result_after_three_weeks(tmp_path):
    def late(today, **ends):
        return {Path(f.dataset.file).stem for f in _findings(_root(tmp_path, **ends), today=today) if f.behind}
    january = {"index_funds": "2027-01-01", "strong_by_size": "2026-12", "index_weights": "2026-12-31"}
    for today in (date(2027, 1, 31), date(2027, 2, 1), date(2027, 2, 6)):
        assert not late(today, **january) & set(january)
    assert {"index_funds", "strong_by_size"} <= late(date(2027, 2, 7), **january) and "index_weights" not in late(date(2027, 2, 14), **january)
    assert "index_weights" in late(date(2027, 2, 15), **january)
    quiet = {"results_days": "2026-03-20 2026-03-28", "results_told": "2026-03-28 18:02", "nse_result_parts": "2026-03-27 20:07"}
    assert not late(date(2026, 4, 8), **quiet) & set(quiet) and set(quiet) <= late(date(2026, 4, 21), **quiet)


def test_a_step_that_fails_in_a_green_run_is_named_and_its_job_not_started_again_and_again(tmp_path):
    root = _root(tmp_path, closes_beside="2026-11-27")
    green = dc.RunState(last_success=datetime(2026, 11, 30, 17, 14, tzinfo=UTC), last_success_url="u")
    found = _findings(root)
    actions = dc.plan(found, {"nse_long_prices.yml": green}, held=False, covered=set())
    assert [(a.writer, a.verb) for a in actions] == [("nse_long_prices.yml", "not published")] and "failed" in actions[0].reason
    late = next(f for f in found if f.behind)
    assert late.detail.startswith("ends 27 Nov 2026") and dc.should_open(late, actions[0], escalate=False)


def test_while_the_market_is_open_nothing_is_started_for_the_new_pages_files_alone(tmp_path):
    found = _findings(_root(tmp_path, closes_beside="2026-11-27", rule_on_past_prices="2026-11-20"))
    waits = dc.plan(found, {}, held=False, covered=set(), market=True, retry=True)
    assert {(a.writer, a.verb) for a in waits} == {("nse_long_prices.yml", "waits"), ("backtest_reference.yml", "waits")}
    assert not any(dc.should_open(f, waits[0], escalate=True) for f in found)
    assert {a.verb for a in dc.plan(found, {}, held=False, covered=set())} == {"dispatch"}
    # A file every page needs is fetched at any hour, as before.
    found = _findings(_root(tmp_path, closes_beside="2026-11-27", breadth_history="2026-11-27"))
    assert [a.verb for a in dc.plan(found, {}, held=False, covered=set(), market=True)] == ["dispatch"]


def test_the_hours_the_market_is_open():
    from src.core.market_time import INDIA_TZ
    at = lambda *a: dc.market_open(datetime(*a, tzinfo=INDIA_TZ))  # noqa: E731
    assert [at(2027, 1, 4, 9, 14), at(2027, 1, 4, 9, 15), at(2027, 1, 4, 15, 59), at(2027, 1, 4, 16, 0)] == [False, True, True, False]
    assert not at(2027, 1, 2, 11, 7) and not at(2027, 1, 26, 11, 7)         # a Saturday, Republic Day


def test_a_late_side_file_does_not_hold_up_the_evening_results_calendar(tmp_path):
    found = _findings(_root(tmp_path, results_told="2026-10-20 18:00"))
    settled = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)
    said = lambda ran: [(a.writer, a.verb) for a in dc.plan(found, {"results_calendar.yml": dc.RunState(last_success=ran)}, held=False, covered=set(), settled=settled)]  # noqa: E731
    assert said(datetime(2026, 11, 30, 3, 0, tzinfo=UTC)) == [("results_calendar.yml", "not published"), ("results_calendar.yml", "dispatch")]
    assert said(datetime(2026, 11, 30, 17, 9, tzinfo=UTC)) == [("results_calendar.yml", "not published")]


def _pack_runs(monkeypatch, *nights):
    """GitHub's answers: the app pack's last runs, newest first, each with how its `night` ended (None: it never began)."""
    def gh(path, *a, **k):
        if "/workflows/" in path:
            return json.dumps({"workflow_runs": [{"id": i} for i in range(len(nights))]})
        night = nights[int(path.split("/runs/")[1].split("/")[0])]
        return json.dumps({"jobs": [{"name": "pack", "conclusion": "success", "steps": [{}]},
                                    {"name": "night", "conclusion": night or "cancelled", "steps": [{}] if night else []}]})
    monkeypatch.setattr(dc, "_gh", gh)
    return dc.nights_failed("o/r")


def test_a_pack_whose_night_failed_is_not_done_and_is_tried_once_more(monkeypatch):
    done = dc.RunState(last_success=datetime(2027, 1, 5, 17, 20, tzinfo=UTC))
    earlier = datetime(2027, 1, 5, 17, 19, tzinfo=UTC)
    assert dc.pack_action(earlier, done, False) is None
    for commit in (earlier, None):
        again = dc.pack_action(commit, done, False, _pack_runs(monkeypatch, None, "failure", "success"))
        assert again.verb == "dispatch" and again.writer == "app_pack.yml" and "new pages" in again.reason
    assert dc.pack_action(earlier, done, False, _pack_runs(monkeypatch, "failure", "failure", "success")) is None     # tried: the scan tells of it
    assert _pack_runs(monkeypatch, "success", "failure") == 0 and _pack_runs(monkeypatch, None, None) == 0 and _pack_runs(monkeypatch) == 0
    assert dc.pack_action(earlier, dc.RunState(busy=True), False, 1) is None and dc.pack_action(earlier, done, True, 1) is None
