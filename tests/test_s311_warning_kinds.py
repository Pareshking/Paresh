"""S311, the rest of S310 F12 (audit U08-04): one warning issue per KIND of warning.

One issue per workflow could not close while any of its warnings came back (#541, NSE reference feeds sync: open
since 16 Nov 2026 with 26 comments), and a new kind was one more comment on it. The texts below are the real ones of
26 Nov to 23 Dec 2026, from the issues' own comments.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FEEDS = "NSE reference feeds sync"

# Rows of one kind: the same warning about another stock, index, date or number.
ONE_KIND = [
    ["ETF check Nifty Smallcap250 Momentum Quality 100 vs SMALLGROWW, 1M: index +7.45%, ETF +5.81% · DISAGREE (tolerance 1.5 pts)",
     "ETF check Nifty500 Momentum 50 vs MOMENTUM50, 1M: index +7.61%, ETF +5.89% · DISAGREE (tolerance 1.5 pts)"],
    ['corporate_actions touches an index member: {"bcEndDate": "-", "comp": "Tech Mahindra Limited", "exDate": "30-Nov-2026"',
     'corporate_actions touches an index member: {"bcEndDate": "-", "comp": "Bosch Limited", "exDate": "23-Dec-2026"',
     'equity_l.csv touches an index member: {"SYMBOL": "EDUCOMP", "NAME OF COMPANY": "Educomp Solutions Limited"}'],
    ["nifty_500 differs from NSE's published list on 2026-11-27: {\"only_niftyindices\": [\"HEGRAPHITE\"]}",
     "nifty_next_50 differs from NSE's published list on 2026-11-19: {\"only_niftyindices\": []}"],
    ["ind_prs03122026_1.pdf excludes HINDWAREAP from 2026-12-11; the history still holds it",
     "ind_prs07012027.pdf excludes BAJAJNIV from 2027-01-15; the history still holds it"],
    ["ind_prs03122026_1.pdf includes MPIMANIPAL from 2026-12-11; the history does not hold it"],
    ["Nifty Total Market: 01 Mar 2022 not fetched (ParserError: Error tokenizing data. C error: Expected 1 fields)",
     "Nifty Total Market: 14 Apr 2022 not fetched (HTTPError: 503)"],
    ["Symbol-change check exited non-zero (an unjoined handover, a twin, or a failure) -- read the step log."],
    ["Corporate-actions check exited non-zero (new find or failure) -- read the step log."],
    ["Corporate-actions check DID NOT RUN (exit 2) -- it scanned nothing. Read the step log."],
    ["NSE's holiday list does not cover 2027 yet (NSE usually posts it in December)"],
    ["NSE refused this runner; the rest resumes on the next run"],
]


@pytest.fixture
def scan():
    spec = importlib.util.spec_from_file_location("alert_green_scan_s311", ROOT / "scripts/alert_green_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class GitHub:
    """The issue calls the scan makes, kept as issues."""

    def __init__(self, scan, monkeypatch):
        self.issues, self.scan = {}, scan
        monkeypatch.setattr(scan, "_gh", self)
        monkeypatch.setattr(scan, "_issue_text", lambda repo, n: "\n".join(
            [self.issues[int(n)]["body"], *self.issues[int(n)]["comments"]]))
        monkeypatch.setattr(scan, "_held", lambda repo, name: False)
        monkeypatch.setattr(scan, "watched_names", lambda: [FEEDS])
        monkeypatch.setenv("GH_REPO", "o/r")
        self.monkeypatch = monkeypatch

    def open(self):
        return [i for i in self.issues.values() if i["open"]]

    def __call__(self, *a, **k):
        if a[:2] == ("issue", "list"):
            title = a[a.index("--search") + 1][len('in:title "'):-1] if "--search" in a else None
            return json.dumps([{x: i[x] for x in ("number", "title", "body")} for i in self.open()
                               if title is None or i["title"] == title])
        if a[:2] == ("issue", "create"):
            n = 900 + len(self.issues)
            self.issues[n] = {"number": n, "title": a[a.index("--title") + 1], "body": a[a.index("--body") + 1],
                              "open": True, "comments": []}
            return f"https://github.com/o/r/issues/{n}\n"
        if a[0] == "issue":
            issue = self.issues[int(a[2])]
            if a[1] == "comment":
                issue["comments"].append(a[a.index("--body") + 1])
            elif a[1] == "edit":
                issue["body"] = a[a.index("--body") + 1]
            elif a[1] == "close":
                issue["open"] = False
        return ""

    def night(self, *runs):
        """One scan over `runs`, (run id, hours ago, warnings), oldest first."""
        rows = []
        for i, hours, _w in runs:
            at = (dt.datetime.now(dt.UTC) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
            rows.append({"id": i, "name": FEEDS, "event": "schedule", "head_branch": "main", "status": "completed",
                         "conclusion": "success", "created_at": at, "run_started_at": at, "updated_at": at,
                         "html_url": f"https://github.com/o/r/actions/runs/{i}", "head_sha": "abcdef1234"})
        warned = {i: w for i, _h, w in runs}
        self.scan._open_rows.cache_clear()                 # a scan is a process of its own
        self.monkeypatch.setattr(self.scan, "_runs", lambda repo, names: rows)
        self.monkeypatch.setattr(self.scan, "_warnings", lambda repo, i: warned[i])
        assert self.scan.main() == 0


def test_a_kind_is_the_same_whatever_stock_or_number_it_names(scan):
    keys = [{scan.kind_key(t) for t in texts} for texts in ONE_KIND]
    assert [len(k) for k in keys] == [1] * len(ONE_KIND), keys
    assert len(set.union(*keys)) == len(ONE_KIND), keys


def test_each_kind_opens_its_own_issue_and_a_repeat_adds_no_comment(scan, monkeypatch):
    gh = GitHub(scan, monkeypatch)
    pdf, holidays = ONE_KIND[3][0], ONE_KIND[9][0]
    gh.night((1, 30, [pdf, holidays]))
    assert [i["title"] for i in gh.open()] == [f"Scheduled workflow warning: {FEEDS}: {pdf[:90]}",
                                               f"Scheduled workflow warning: {FEEDS}: {holidays}"]
    gh.night((2, 6, [pdf, holidays]))
    assert len(gh.issues) == 2 and all(i["comments"] == [] for i in gh.issues.values())
    assert all("actions/runs/2" in i["body"] for i in gh.open())          # last seen moved instead
    gh.night((3, 2, [ONE_KIND[3][1], holidays]))                          # the same kind, another stock
    assert [len(i["comments"]) for i in gh.issues.values()] == [1, 0]
    assert "BAJAJNIV" in gh.issues[900]["comments"][0]
    gh.night((3, 2, [ONE_KIND[3][1], holidays]))                          # the same run read again: nothing
    assert [len(i["comments"]) for i in gh.issues.values()] == [1, 0]


def test_a_kind_closes_when_it_has_cleared_while_another_stays(scan, monkeypatch):
    gh = GitHub(scan, monkeypatch)
    pdf, holidays = ONE_KIND[3][0], ONE_KIND[9][0]
    gh.night((1, 100, [pdf, holidays]))
    gh.night((2, 3, [holidays]))                                          # 100 h ago is past QUIET_DAYS
    assert [i["title"].endswith(holidays) for i in gh.open()] == [True]
    # A kind last seen yesterday waits, in case it comes back tomorrow.
    gh.night((3, 24, [pdf, holidays]))
    gh.night((4, 1, [holidays]))
    assert len(gh.open()) == 2


def test_one_scan_opens_only_so_many_and_the_rest_go_on_the_workflow_s_issue(scan, monkeypatch):
    gh = GitHub(scan, monkeypatch)
    texts = [t[0] for t in ONE_KIND[1:7]]
    gh.night((1, 2, texts))
    assert scan.MAX_NEW_ISSUES == 3 and len(gh.open()) == 4
    general = [i for i in gh.open() if i["title"] == f"Scheduled workflow warning: {FEEDS}"]
    assert len(general) == 1 and general[0]["body"].count("\n- ") == 3
    gh.night((1, 2, texts))                                               # the next scan opens the other three
    assert not general[0]["open"] and len(gh.open()) == 6


def test_two_runs_of_one_scan_share_the_issue_the_first_opened(scan, monkeypatch):
    gh = GitHub(scan, monkeypatch)
    gh.night((1, 6, [ONE_KIND[9][0]]), (2, 2, [ONE_KIND[9][0]]))
    assert len(gh.issues) == 1 and "actions/runs/2" in gh.issues[900]["body"]


# ── a step that failed in a green run (S430) ─────────────────────────────────────────────────────────────────────

LIMITS, TABLES = "Price limits, numbers of shares and gold (S389)", "The days at a price limit, for a reader's own test (S395)"
STEPS = [{"name": n, "conclusion": "success", "started_at": f"2027-01-05T17:{a}Z", "completed_at": f"2027-01-05T17:{b}Z"}
         for n, a, b in (("Set up job", "00:00", "00:02"), (LIMITS, "00:02", "00:40"), (TABLES, "00:40", "01:20"), ("Complete job", "01:20", "01:21"))]
BARE = ("failure", "Process completed with exit code 1.")


class Run:
    """GitHub's answers about one green run of one job: its annotations and its log."""

    def __init__(self, scan, monkeypatch, notes, log):
        self.notes, self.log = notes, log
        monkeypatch.setattr(scan, "_gh", self)

    def __call__(self, *a, **k):
        if "/annotations" in a[1]:
            return json.dumps([{"annotation_level": level, "message": text} for level, text in self.notes])
        if a[1].endswith("/logs"):
            if self.log is None:
                raise RuntimeError("HTTP 404")
            return "\ufeff" + "\n".join(f"2027-01-05T17:{at}.1234567Z {text}" for at, text in self.log)
        return json.dumps({"jobs": [{"id": 5, "name": "build", "conclusion": "success", "steps": STEPS}]})


def _log(*of_tables):
    return [("00:02", "##[group]Run rc=0"), ("00:03", "python scripts/build_price_limits.py"), ("00:40", "##[group]Run set -euo pipefail"), *of_tables]


def test_a_step_that_stopped_in_a_green_run_is_named(scan, monkeypatch):
    """1 January 2027, run 53151884494: the night job failed, the run was green, and the scan read only its warnings: nobody was told."""
    Run(scan, monkeypatch, [("notice", "x"), BARE], _log(("01:19", "Traceback (most recent call last):"), ("01:20", "##[error]Process completed with exit code 1.")))
    assert scan._warnings("o/r", 1) == [f'The step "{TABLES}" stopped with exit code 1 and did not turn the run red.'] and not scan._UNREAD
    Run(scan, monkeypatch, [BARE], [("00:02", "##[group]Run rc=0"), ("00:39", "##[error]Process completed with exit code 2."), *_log()[2:]])
    assert scan._warnings("o/r", 2) == [f'The step "{LIMITS}" stopped with exit code 2 and did not turn the run red.']
    assert scan.kind_key(scan._warnings("o/r", 1)[0]) != scan.kind_key(scan._warnings("o/r", 2)[0])        # an issue for each


def test_a_step_that_said_what_was_wrong_is_told_once_in_its_own_words(scan, monkeypatch):
    own = "own test: the closes are not the ones the site reads"
    for i, level in ((1, "failure"), (2, "warning")):
        mark = "##[error]" if level == "failure" else "##[warning]"
        Run(scan, monkeypatch, [(level, own), BARE], _log(("01:10", mark + own), ("01:20", "##[error]Process completed with exit code 1.")))
        assert scan._warnings("o/r", i) == [own]
    # two scripts in one step: one says a word, the other breaks
    Run(scan, monkeypatch, [("warning", own), BARE],
        _log(("00:50", "Traceback (most recent call last):"), ("01:10", "##[warning]" + own), ("01:20", "##[error]Process completed with exit code 1.")))
    assert scan._warnings("o/r", 3) == [f'The step "{TABLES}" stopped with exit code 1 and did not turn the run red.', own]
    Run(scan, monkeypatch, [("failure", "The action 'X' has timed out after 10 minutes.")], None)
    assert scan._warnings("o/r", 4) == ["The action 'X' has timed out after 10 minutes."]                  # names itself: no log is asked for


def test_a_log_that_cannot_be_read_is_told_and_closes_nothing(scan, monkeypatch):
    Run(scan, monkeypatch, [BARE], None)
    assert scan._warnings("o/r", 7) == ['A step of the job "build" stopped and did not turn the run red; its log could not be read.'] and 7 in scan._UNREAD


def test_the_issue_of_a_failed_step_keeps_its_title_and_closes_by_itself(scan, monkeypatch):
    gh = GitHub(scan, monkeypatch)
    told = [f'The step "{TABLES}" stopped with exit code {n} and did not turn the run red.' for n in (1, 137)]
    gh.night((1, 100, told[:1]))
    title = gh.open()[0]["title"]
    gh.night((2, 90, told[1:]))
    assert [i["title"] for i in gh.open()] == [title]
    gh.night((3, 2, []))
    assert not gh.open()


def test_the_faults_of_a_red_run_are_left_to_the_alert_job(scan, monkeypatch):
    """It has the issue "Scheduled workflow failing" already; no second one is opened from its notes."""
    gh = GitHub(scan, monkeypatch)
    at = (dt.datetime.now(dt.UTC) - dt.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    red = {"id": 1, "name": FEEDS, "event": "schedule", "head_branch": "main", "status": "completed", "conclusion": "failure", "created_at": at,
           "run_started_at": at, "updated_at": at, "html_url": "https://github.com/o/r/actions/runs/1", "head_sha": "abcdef1234"}
    scan._open_rows.cache_clear()
    monkeypatch.setattr(scan, "_runs", lambda repo, names: [red])
    monkeypatch.setattr(scan, "_warnings", lambda repo, i: 1 / 0)
    assert scan.main() == 0 and not gh.issues
