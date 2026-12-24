"""S310 P3, P4, P6, P7 (audit 23 Dec 2026, §6.1): runner minutes and requests to Screener spent for nothing.

P3 (U04-06): the catch-up walked Screener in every slot while the store's publication was refused.
P4 (U08-02): merges reran the full validation when main differed from the passed PR only by the nightly data.
P6 (U12-02): the weekly earnings run read almost every page in the filing window.
(P7, the weekly link crawl, is tested in test_s264_c11_022_combined_crawl.py.)
"""
from __future__ import annotations

import importlib.util
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest

from scripts import ci_already_validated as cav
from src.core.market_time import INDIA_TZ

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ── P3: two refused walks of one session, then wait for the next night ────────────────────────────────────────────

sc = _load("screener_catchup_s310", "screener_catchup.py")
TARGET = date(2026, 12, 22)
SETTLED = datetime(2026, 12, 22, 22, 30, tzinfo=INDIA_TZ)


def _decide(refused):
    return sc.decide(TARGET, date(2026, 12, 21), None, None, refused=refused)


def test_the_catch_up_walks_again_after_one_refusal():
    assert _decide([])[0] == "screener"
    assert _decide([SETTLED + timedelta(hours=3)])[0] == "screener"


def test_after_two_refused_walks_of_the_session_it_waits_for_the_next_night():
    action, why = _decide([SETTLED + timedelta(hours=3), SETTLED + timedelta(hours=7)])
    assert action == "none" and "2 Screener syncs" in why and "next night" in why


def test_refusals_of_an_earlier_session_do_not_count():
    before = SETTLED - timedelta(hours=1)
    assert _decide([before, before - timedelta(hours=6), SETTLED + timedelta(hours=2)])[0] == "screener"
    assert _decide([None, None])[0] == "screener"


def test_a_current_store_is_not_held_back_by_refusals():
    later = [SETTLED + timedelta(hours=h) for h in (1, 2, 3)]
    assert sc.decide(TARGET, TARGET, None, None, refused=later)[0] == "none"
    pub = datetime(2026, 12, 23, 1, 0, tzinfo=INDIA_TZ)
    assert sc.decide(TARGET, TARGET, pub, None, refused=later)[0] == "daily"


def test_the_workflow_passes_the_refused_runs():
    wf = (ROOT / ".github/workflows/screener_catchup.yml").read_text(encoding="utf-8")
    assert '--refused "$refused"' in wf
    # Only the two steps that refuse a store count: a sync that crashed is retried in the next slot as before.
    sync = (ROOT / ".github/workflows/screener_sync.yml").read_text(encoding="utf-8")
    for step in ("Three-source vote", "Check the app can rank"):
        assert f"- name: {step}" in sync and step in wf


# ── P4: a merge behind main only by the nightly data is already validated ──────────────────────────────────────────

BOT = {"login": cav.BOT}
SHA, HEAD = "m" * 40, "h" * 40
PR = {"number": 9, "merged_at": "2026-12-24T05:00:00Z", "merge_commit_sha": SHA, "head": {"sha": HEAD}}


def _tree(**files) -> dict:
    return {"truncated": False, "tree": [{"path": p.replace("__", "/"), "mode": "100644", "type": "blob", "sha": s}
                                         for p, s in files.items()] + [{"path": "data", "type": "tree", "sha": "x"}]}


DATA_MESSAGE = "chore(data): NSDL FPI daily " + "[skip" + " ci]"     # the data jobs' marker, not typed whole here


def _commit(sha, *, login=cav.BOT, name=cav.BOT, message=DATA_MESSAGE, parents=1):
    return {"sha": sha, "parents": [{}] * parents, "author": {"login": login}, "committer": {"login": login},
            "commit": {"author": {"name": name}, "committer": {"name": name}, "message": message}}


def _compare(*between) -> dict:
    commits = [*between, _commit(SHA, login="someone", name="someone", message="S310 (#900)")]
    return {"total_commits": len(commits), "commits": commits}


HEAD_TREE = _tree(app__py="a1", data__fii_dii_flows__csv="d1")
MAIN_TREE = _tree(app__py="a1", data__fii_dii_flows__csv="d2")


def _verdict(head=HEAD_TREE, main=MAIN_TREE, compare=None, passed=1):
    drift = cav.data_only_drift(SHA, head, main, compare if compare is not None else _compare(_commit("b1")))
    return cav.decide(SHA, "t-main", [PR], "t-head", passed, drift)


def test_main_ahead_by_the_bots_data_commits_alone_is_already_validated():
    ok, why = _verdict()
    assert ok and "only by the nightly data" in why and "1 data file(s) from 1 data commit(s)" in why


@pytest.mark.parametrize("case, kwargs", [
    ("a file outside data/ differs", {"main": _tree(app__py="a2", data__fii_dii_flows__csv="d2")}),
    ("a file only main has, outside data/", {"main": _tree(app__py="a1", data__fii_dii_flows__csv="d2", x__py="n")}),
    ("a commit by a person", {"compare": _compare(_commit("b1"), _commit("p1", login="Someone", name="Someone"))}),
    ("bot's name, another account", {"compare": _compare(_commit("b1", login="Someone"))}),
    ("bot's account, another git name", {"compare": _compare(_commit("b1", name="Someone"))}),
    ("a bot commit that does not skip CI", {"compare": _compare(_commit("b1", message="chore(data): x"))}),
    ("a merge commit", {"compare": _compare(_commit("b1", parents=2))}),
    ("no commit between, yet files differ", {"compare": _compare()}),
    ("commits paged", {"compare": {**_compare(_commit("b1")), "total_commits": 300}}),
    ("the merge is not last", {"compare": {"total_commits": 1, "commits": [_commit("b1")]}}),
    ("a tree cut short", {"main": {**MAIN_TREE, "truncated": True}}),
    ("trees differ, files do not", {"main": HEAD_TREE}),
    ("no passed PR run", {"passed": 0}),
])
def test_any_doubt_runs_the_full_suite(case, kwargs):
    ok, why = _verdict(**kwargs)
    assert ok is False, case
    assert "#9" in why


def test_an_unreadable_compare_or_no_evidence_runs_the_full_suite():
    assert cav.decide(SHA, "t-main", [PR], "t-head", 1)[0] is False                    # no drift read
    assert cav.decide(SHA, "t-main", [PR], "t-head", 1, (False, "x"))[0] is False
    assert cav.data_only_drift(SHA, HEAD_TREE, MAIN_TREE, {"commits": "?"})[0] is False
    assert cav.data_only_drift(SHA, {}, MAIN_TREE, _compare(_commit("b1")))[0] is False


def test_main_reads_the_trees_and_the_commits_between(monkeypatch, capsys):
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_TOKEN", "x")
    answers = {
        f"/repos/o/r/commits/{SHA}/pulls": [PR],
        f"/repos/o/r/git/commits/{HEAD}": {"tree": {"sha": "t-head"}},
        f"/repos/o/r/actions/workflows/{cav.WORKFLOW}/runs?head_sha={HEAD}&event=pull_request&status=success"
        "&per_page=1": {"total_count": 1},
        "/repos/o/r/git/trees/t-head?recursive=1": HEAD_TREE,
        "/repos/o/r/git/trees/t-main?recursive=1": MAIN_TREE,
        f"/repos/o/r/compare/{HEAD}...{SHA}": _compare(_commit("b1")),
    }
    monkeypatch.setattr(cav, "_get", lambda path, token: answers[path])
    assert cav.main([SHA, "t-main"]) == 0
    assert capsys.readouterr().out.strip() == "already=true"
    answers[f"/repos/o/r/compare/{HEAD}...{SHA}"] = _compare(_commit("p1", login="Someone", name="Someone"))
    assert cav.main([SHA, "t-main"]) == 0
    assert capsys.readouterr().out.strip() == "already=false"


# ── P6: the weekly earnings run reads a page only when it can have something new ──────────────────────────────────

se = _load("screener_earnings_s310", "screener_earnings.py")


def _stored(*symbols):
    return pd.DataFrame([{"symbol": s, "quarter_end": "2026-09-30", "fetched": "2026-12-26"} for s in symbols])


def _calendar(*rows):
    return pd.DataFrame([{"symbol": s, "date": d, "results": 1} for s, d in rows],
                        columns=["symbol", "date", "results"])


def test_no_page_is_read_for_want_of_a_calendar_in_the_first_three_weeks():
    """2 Jan 2027 read 670 pages on the committed data, none of which could have December's results yet."""
    stored, cal = _stored("A", "B"), _calendar(("A", "2026-11-10"))       # A's Sep-quarter meeting only
    for today in (date(2027, 1, 2), date(2027, 1, 9), date(2027, 1, 16)):
        assert se.pages_to_read(["A", "B"], stored, cal, today)[0] == [], today
    got, why = se.pages_to_read(["A", "B"], stored, cal, date(2027, 1, 23))
    assert got == ["A", "B"] and why["window, no calendar"] == 2           # from 21 Jan; an old meeting is no calendar


def test_a_meeting_announced_for_after_the_quarter_end_waits_for_that_meeting():
    stored = _stored("SOON", "HELD")
    cal = _calendar(("SOON", "2027-02-05"), ("HELD", "2027-01-27"))
    got, why = se.pages_to_read(["SOON", "HELD"], stored, cal, date(2027, 1, 30))
    assert got == ["HELD"] and why["results announced"] == 1 and why["skipped"] == 1
    assert se.pages_to_read(["SOON"], stored, cal, date(2027, 2, 6))[0] == ["SOON"]   # the Saturday after it


def test_the_deadline_refresh_and_new_stocks_are_unchanged():
    stored = _stored("A")
    assert se.pages_to_read(["A", "NEW"], stored, None, date(2027, 1, 2))[0] == ["NEW"]
    assert se.pages_to_read(["A"], stored, None, date(2027, 2, 20))[0] == ["A"]          # first run after 14 Feb
    assert se.NO_CALENDAR_WAIT_DAYS == 21
