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
