#!/usr/bin/env python3
"""The failure alert's green path, as a scan three times a day (S141, 17 Nov 2026).

Until 17 Nov 2026 `scheduled_failure_alert.yml` ran a job after EVERY successful
scheduled or chained run of a watched workflow: 506 runs in the week of 10-16
Nov, each a few seconds but billed as a whole minute (219 minutes; owner: make
a reduction). Failures are still reported the moment they happen, by the same
workflow's `alert` job. What moved here is the other half:

  - a workflow whose latest unattended run succeeded gets its open
    "Scheduled workflow failing: <name>" issue commented and closed;
  - a successful run that printed `::warning::` annotations, or `::error::` ones in a step
    or a job that may fail without turning the run red (`continue-on-error`, S430), has each KIND of
    warning on an issue of its own, "Scheduled workflow warning: <name>: <text>"
    (S311; one issue per workflow before it: #541 has been open since 16 Nov with
    26 comments, because one of its kinds is always there). The issue's body says
    when the kind was last seen; a comment is made only when its words are new
    (another stock), and it closes once the latest unattended run is green
    without the kind and QUIET_DAYS have passed since it was last seen. One scan
    opens at most MAX_NEW_ISSUES; kinds past that go on the workflow's own
    "Scheduled workflow warning: <name>" issue as before (S310 F12), which closes
    when nothing on the latest run needs it;
  - a red run the catch-up dispatched is reported on "Scheduled workflow failing:
    <name>" (S271): GitHub starts no workflow_run event for a run made with a
    workflow's own token, so the `alert` job never sees it, and the daily
    schedule watchdog used to be the first to say so, up to a day later.

Unattended means a schedule or workflow_run run, a push run of PUSH_WATCHED, a
run the catch-up dispatched (MACHINE_ACTOR, S264 K01-012), or a catch-up the outside
clock started (CLOCK_TITLE, F4). The latest unattended
run of each watched workflow on main is read, and every green one of the last
WINDOW_HOURS (9 hours, one more than the 8 between scans; S225 (4)).

    python scripts/alert_green_scan.py            # needs GH_TOKEN, GH_REPO
"""
from __future__ import annotations

import datetime as dt
import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALERT_WORKFLOW = ROOT / ".github" / "workflows" / "scheduled_failure_alert.yml"
UNATTENDED = ("schedule", "workflow_run")
# A merge to main is unattended too since the owner's "merge it once CI is green"
# (23 Nov 2026): nobody watches the push runs these make (S225 (5)). The recovery
# audit runs the live R2 audit only on main (no PR runs it), and its next schedule is
# a month away: its 1 Dec scheduled failure (fixed 2 Dec, S260; push runs green since)
# was reported every day until 1 Jan, because a push run did not count (S288). Kept
# in step with the alert job's `if:` in scheduled_failure_alert.yml.
PUSH_WATCHED = ("V1 Production QA", "V1 Full Validation", "R2 recovery audit")
# A run a workflow dispatched with its own token (S264 K01-012): the catch-up (screener_catchup.yml and
# scripts/data_catchup.py, S221/S248) starts the Screener and daily syncs and nine other writers that way, so
# their runs carry event workflow_dispatch and nobody is watching them. GitHub names this login as the run's
# triggering_actor (and actor): runs 46543305848 and 46550813206, 1 Dec 2026; a schedule, a chained run and a
# dispatch by hand carry the owner's login. A person's re-run of one carries the person, so it stays attended.
# Kept in step with the alert job's `if:` in scheduled_failure_alert.yml.
MACHINE_ACTOR = "github-actions[bot]"
# A catch-up the outside clock started (F4, S307: cloudflare/clock/worker.mjs). The clock asks with the owner's
# token, so GitHub names the owner as its triggering_actor, but nobody is watching it. screener_catchup.yml names
# such a run this (its run-name), and the alert job's `if:` in scheduled_failure_alert.yml reads the same title.
CLOCK_TITLE = "Price sync catch-up (outside clock)"


def watched_names(path: Path = ALERT_WORKFLOW) -> list[str]:
    import yaml

    wf = yaml.safe_load(path.read_text(encoding="utf-8"))
    on = wf.get(True) or wf.get("on")
    return list(on["workflow_run"]["workflows"])


# The scan runs every 8 hours (scheduled_failure_alert.yml); a 9-hour window
# overlaps the last one, and a run already named on the warning issue is skipped.
WINDOW_HOURS = 9


def machine_dispatched(run: dict) -> bool:
    """A workflow_dispatch run that a workflow started, not a person (S264 K01-012)."""
    return run.get("event") == "workflow_dispatch" and (run.get("triggering_actor") or {}).get("login") == MACHINE_ACTOR


def clock_started(run: dict) -> bool:
    """A catch-up the outside clock started (F4, S307), known by its run name."""
    return run.get("event") == "workflow_dispatch" and run.get("display_title") == CLOCK_TITLE


def unattended(run: dict) -> bool:
    """A run nobody was watching. The schedule watchdog reconciles by this same test (S264), so a run this scan
    closes an issue on is one the watchdog reads too."""
    return (run.get("event") in UNATTENDED or (run.get("event") == "push" and run.get("name") in PUSH_WATCHED)
            or machine_dispatched(run) or clock_started(run))


# The alert job's gate: a cancelled run alerts only when it ran this long, so a queued run replaced by a newer one
# (which never ran) is not reported. The schedule watchdog's ran() reads past the same runs.
CANCELLED_RAN_S = 300
RED = ("failure", "timed_out", "cancelled")


def _seconds(run: dict) -> int | None:
    start, end = run.get("run_started_at"), run.get("updated_at")
    if not start or not end:
        return None
    took = dt.datetime.fromisoformat(end.replace("Z", "+00:00")) - dt.datetime.fromisoformat(start.replace("Z", "+00:00"))
    return int(took.total_seconds())


def unreported_failure(run: dict) -> str | None:
    """What to report for a red run the catch-up dispatched, or None (S271).

    No alert run follows such a run: GitHub starts no workflow_run event for one made with a workflow's own token
    (3 Dec 2026: fii_dii 47199061122 and results_calendar 47199065547 failed at 20:43 UTC with no alert run). Only
    these: a red scheduled, chained or watched push run has the `alert` job's report already. The wording is the
    alert job's, cancelled included."""
    if not machine_dispatched(run) or run.get("conclusion") not in RED:
        return None
    if run["conclusion"] != "cancelled":
        return run["conclusion"]
    took = _seconds(run)
    if took is None:
        return "cancelled"
    return f"cancelled after {took}s (likely its timeout)" if took >= CANCELLED_RAN_S else None


def ran(run: dict) -> bool:
    """False for a run that never ran: skipped by its job's `if:`, or cancelled in the queue (under 5 minutes).

    Such a run says nothing either way, so the latest run is the one before it, as the watchdog's `ran()` reads.
    The scan took it as the latest: on 3 Dec the skipped chained run 47180485462 of "NSE long price file" hid
    its green run 47153102444, and a red catch-up run before a skipped one went unreported (S271)."""
    if run.get("conclusion") == "skipped":
        return False
    if run.get("conclusion") == "cancelled":
        took = _seconds(run)
        return took is None or took >= CANCELLED_RAN_S
    return True


# The workflows whose first job looks whether anything is left to fetch and may stop the run there (S316,
# scripts/fetch_done.py). No such run has taken this long; the shortest real one took 228 seconds (December 2026).
LOOKS_FIRST = ("Screener daily price sync (overnight)", "Daily NSE Momentum Data Sync")
LOOKED_S = 300


def stopped(repo: str, run: dict) -> bool:
    """A green run that found nothing left to do and stopped after its look (S316).

    It has no warning because it did nothing, so the scan reads past it: taken as the latest run, it would close the
    warning of the run before it."""
    took = _seconds(run)
    if run.get("conclusion") != "success" or took is None or took >= LOOKED_S:
        return False
    jobs = json.loads(_gh("api", f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100")).get("jobs", [])
    return any(j.get("conclusion") == "skipped" and j.get("name") != "look" for j in jobs)


def only_waited(repo: str, run: dict) -> bool:
    """A cancelled run none of whose jobs was stopped at work: the one that was cancelled had been waiting its turn, and a newer run took its
    place (S430: the app pack's `night`, one at a time). However long it waited it says nothing, as a run replaced in the queue does; `ran` tells
    by the time alone and takes it for a timeout. The alert job's gate asks the same of GitHub."""
    if run.get("conclusion") != "cancelled" or not unattended(run) or not ran(run):
        return False
    try:
        jobs = json.loads(_gh("api", f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100")).get("jobs", [])
    except (RuntimeError, ValueError) as exc:
        print(f"could not read the jobs of run {run['id']}, so it counts as one that ran: {exc}")
        return False
    return not any(j.get("steps") and j.get("conclusion") not in ("success", "skipped") for j in jobs)


def green_since(runs: list[dict], names: list[str], since: str) -> dict[str, list[dict]]:
    """Every green unattended main run of each watched name created at or after `since`, oldest first.

    S225 (4): a job that runs 3-4 times a day had only its latest green run read,
    so a warning in an earlier run between two scans was never reported.
    """
    out: dict[str, list[dict]] = {}
    wanted = set(names)
    for run in runs:
        if run.get("name") not in wanted or not unattended(run):
            continue
        if run.get("status") != "completed" or run.get("head_branch") != "main":
            continue
        if run.get("conclusion") != "success" or run.get("created_at", "") < since:
            continue
        out.setdefault(run["name"], []).append(run)
    for got in out.values():
        got.sort(key=lambda r: r["created_at"])
    return out


def latest_unattended(runs: list[dict], names: list[str]) -> dict[str, dict]:
    """Newest completed unattended run that ran, of each watched name (schedule, workflow_run, push of PUSH_WATCHED,
    catch-up)."""
    out: dict[str, dict] = {}
    wanted = set(names)
    for run in runs:
        name = run.get("name")
        if name not in wanted or not unattended(run):
            continue
        if run.get("status") != "completed" or run.get("head_branch") != "main" or not ran(run):
            continue
        best = out.get(name)
        if best is None or run["created_at"] > best["created_at"]:
            out[name] = run
    return out


# GitHub's passing 5xx (25 Nov 2026: "502 Bad Gateway" on an issue comment failed the watchdog; S263 B7).
_RETRY_DELAYS = (5, 15)
# One gh call's limit. There was none, so a hung call held the scan until the job's own timeout (S264 C10-007).
GH_TIMEOUT_S = 120


def _gh(*args: str, check: bool = True, sleep=None) -> str:
    import time
    sleep = sleep or time.sleep
    for delay in (*_RETRY_DELAYS, None):
        try:
            done = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            done = subprocess.CompletedProcess(["gh", *args], 124, "", f"timed out after {GH_TIMEOUT_S}s")
        transient = done.returncode != 0 and re.search(r"\b50[0234]\b", done.stderr or "") is not None
        if not transient or delay is None:
            break
        sleep(delay)
    if check and done.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {done.stderr.strip()[-300:]}")
    return done.stdout


# A workflow whose green run publishes nothing while a hold is on (S263 B9: #718 was closed as "Recovered" on
# 29 Nov by a nightly long-file run that the hold kept from publishing; the failure came back as #679).
HELD_BY = {"NSE long price file (backtests from 2010)": "nse_long_hold.json"}


def _held(repo: str, name: str) -> bool:
    """Whether a hold keeps this workflow's green run from publishing.

    A lookup that fails counts as held, so the failure issue stays open: it read as "not held", and a failed call
    closed the issue as "Recovered" (S264 C10-007). The next scan asks again."""
    asset = HELD_BY.get(name)
    if not asset:
        return False
    try:
        out = _gh("api", f"repos/{repo}/releases/tags/data-latest", "--jq", "[.assets[].name]")
        return asset in json.loads(out or "[]")
    except (RuntimeError, ValueError) as exc:
        print(f"{name}: could not read whether {asset} is on the release, so its issue stays open: {exc}")
        return True


def _runs(repo: str, names: list[str]) -> list[dict]:
    """The latest completed main runs of each watched workflow, however old.

    Per workflow, not one window over the whole repository: the monthly
    workflows' last run can be weeks old, and a shared window either misses
    them or pages through thousands of runs.
    """
    body = json.loads(_gh("api", f"repos/{repo}/actions/workflows?per_page=100"))
    ids = {w["name"]: w["id"] for w in body.get("workflows", [])}
    runs: list[dict] = []
    for name in names:
        if name not in ids:
            print(f"{name}: no such workflow")
            continue
        got = json.loads(_gh("api", f"repos/{repo}/actions/workflows/{ids[name]}/runs"
                                    "?branch=main&status=completed&per_page=30"))
        rows = got.get("workflow_runs", [])
        runs += [r for r in rows if not only_waited(repo, r) and not (name in LOOKS_FIRST and stopped(repo, r))]
    return runs


def _open_issue(repo: str, title: str) -> int | None:
    out = _gh("issue", "list", "--repo", repo, "--label", "scheduled-failure", "--state", "open",
              "--search", f'in:title "{title}"', "--json", "number,title")
    for row in json.loads(out or "[]"):
        if row["title"] == title:
            return int(row["number"])
    return None


# Runs whose annotations could not all be read: their warning issue is not closed on their word (S310 F12).
_UNREAD: set[int] = set()


# All that GitHub notes of a step that stopped by an exception or an exit code: neither the step nor the reason.
_STOPPED = re.compile(r"Process completed with exit code (\d+)\.?")


def _stopped_steps(repo: str, job: dict) -> list[str]:
    """The steps of a job that stopped and may (S430), each by its name, from the job's log. A step that said itself what was wrong (`::error::`,
    `::warning::`) is not named again, unless an exception was printed too: of two scripts in a step one may say, the other break. GitHub's list of steps calls such a step a success, so its name is the one that was at work when the command began and when it ended."""
    log = _gh("api", f"repos/{repo}/actions/jobs/{job['id']}/logs")
    found, began, said, broke = [], "", False, False
    for line in log.splitlines():
        at, _, text = line.lstrip("\ufeff").partition(" ")
        if text.startswith("##[group]Run "):
            began, said, broke = at, False, False
        elif text.startswith("Traceback (most recent call last)"):
            broke = True
        elif text.startswith(("##[error]", "##[warning]")):
            code = _STOPPED.fullmatch(text.removeprefix("##[error]").strip())
            if code is None:
                said = True
            elif broke or not said:
                names = [s["name"] for s in job.get("steps") or [] if s.get("name") and (s.get("started_at") or "9")[:19] <= began[:19]
                         and at[:19] <= (s.get("completed_at") or "9")[:19]]
                found.append(f'The step "{" or ".join(names) or "?"}" stopped with exit code {code[1]} and did not turn the run red.')
    return found


@functools.cache      # the latest run is read twice, to report it and to close by it
def _warnings(repo: str, run_id: int) -> list[str]:
    """What a GREEN run noted as a warning or as a fault. A fault there is of a step or a job that may fail: it was dropped until S430, and a night job
    that failed on 1 January 2027 (run 53151884494) was told to nobody. A red run is the alert job's alone: its faults are never asked for here."""
    jobs = json.loads(_gh("api", f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100"))
    found: set[str] = set()
    for job in jobs.get("jobs", []):
        # A failed call printed nothing and read as "no warnings" (S264 C10-007); it is named now.
        try:
            rows = json.loads(_gh("api", f"repos/{repo}/check-runs/{job['id']}/annotations") or "[]")
        except (RuntimeError, json.JSONDecodeError) as exc:
            print(f"could not read annotations of job {job['id']}: {exc}")
            _UNREAD.add(int(run_id))
            continue
        said = {r["message"] for r in rows if r.get("annotation_level") in ("warning", "failure") and r.get("message")}
        bare = {m for m in said if _STOPPED.fullmatch(m.strip())}
        found |= said - bare
        if bare:
            try:
                found |= set(_stopped_steps(repo, job))
            except RuntimeError as exc:
                print(f"could not read the log of job {job['id']}: {exc}")
                _UNREAD.add(int(run_id))
                found.add(f'A step of the job "{job.get("name")}" stopped and did not turn the run red; its log could not be read.')
    return sorted(found)


def _issue_text(repo: str, number: int) -> str:
    """The issue's body and its comments (the first 100), as one text."""
    issue = json.loads(_gh("api", f"repos/{repo}/issues/{number}"))
    comments = json.loads(_gh("api", f"repos/{repo}/issues/{number}/comments?per_page=100"))
    return "\n".join([issue.get("body") or ""] + [c.get("body") or "" for c in comments])


def _mentions(repo: str, number: int, url: str) -> bool:
    return url in _issue_text(repo, number)


def _kind(text: str) -> str:
    """A warning with its numbers taken out: "3 ETFs DISAGREE" and "4 ETFs DISAGREE" are one kind."""
    return re.sub(r"\s+", " ", re.sub(r"\d[\d.,:%-]*", "#", text)).strip()


def new_first(warns: list[str], seen: str) -> list[str]:
    """The warnings as lines, those whose kind `seen` (the issue so far) has not held first, marked "(new)" (S310 F12):
    a new kind was the 17th comment on a weeks-old issue, among recurring ones."""
    known = _kind(seen)
    fresh = [w for w in warns if _kind(w) not in known]
    return [f"- **(new)** {w}" for w in fresh] + [f"- {w}" for w in warns if w not in fresh]


# ── One issue per kind of warning (S311, the rest of F12) ───────────────────────────────────────────────────────

# At most this many new warning issues from one scan (three scans a day), all workflows together: a run that prints a
# hundred odd warnings must not open a hundred issues.
MAX_NEW_ISSUES = 3
# A kind is over once the latest run is without it and it was last seen this long ago. Without the wait, kinds that
# come and go with the data (a corporate action touching an index member: 16, 20, 23, 26, 27 Nov) would close and
# open an issue each time.
QUIET_DAYS = 3
_LAST_SEEN = re.compile(r"^Last seen: (\S+)", re.M)
_KIND_MARK = re.compile(r"<!-- warning-kind: (.*?) -->")


def kind_key(text: str) -> str:
    """The words a warning keeps whatever stock, index, date or number it is about.

    What varies in the real texts is capitals, digits, brackets or a file's name: "nifty_500 differs from NSE's
    published list on 2026-11-27: {...}", "ind_prs03122026_1.pdf excludes HINDWAREAP from 2026-12-11; the history
    still holds it". So the key is the plain lower-case words before any "{", and the first word when it is not a
    symbol ("Symbol-change check exited non-zero" and "Corporate-actions check exited non-zero" are two)."""
    plain = re.sub(r"\([^()]*\)", " ", text.split("{", 1)[0])
    words = [w.strip(".,;:!?\"'`*·") for w in plain.split()]
    first = words[0].replace("'s", "") if words else ""
    kept = [w for w in words[1:] if re.fullmatch(r"[a-z]{2,}(-[a-z]+)*", w)]
    if re.fullmatch(r"[A-Za-z]+(-[A-Za-z]+)*", first) and any(c.islower() for c in first):
        kept.insert(0, first)
    return " ".join(kept) or _kind(text).replace("--", "-")[:200]


def _by_kind(warns: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for w in warns:
        out.setdefault(kind_key(w), []).append(w)
    return out


@functools.cache
def _open_rows(repo: str) -> list[dict]:
    """Every open issue the alerts label, read once a scan; an issue this scan opens or edits is kept in step, so the
    next run read in the same scan finds it."""
    return json.loads(_gh("issue", "list", "--repo", repo, "--label", "scheduled-failure", "--state", "open",
                          "--limit", "500", "--json", "number,title,body") or "[]")


def _kind_issues(repo: str, name: str) -> dict[str, dict]:
    """{kind: its open issue} for one workflow, read by the mark in the issue's body, never by its title's words."""
    return {m[1]: row for row in _open_rows(repo) if row["title"].startswith(f"Scheduled workflow warning: {name}: ")
            and (m := _KIND_MARK.search(row.get("body") or ""))}


def _kind_body(name: str, key: str, texts: list[str], run: dict) -> str:
    """The issue's body: what the latest run with the kind said, and when. Replaced on each such run, so a kind that
    comes every night is one line that moves, not a comment a night."""
    return (f"**{name}** finished GREEN with this warning. A warning, or a step that may fail, does not fail the job on purpose; the "
            f"step log says more.\n\nLast seen: {run['updated_at']} on `{run['head_sha'][:7]}`: {run['html_url']}\n\n"
            + "\n".join(f"- {w}" for w in texts)
            + f"\n\nThe scan closes this when the latest run is without it and it was last seen {QUIET_DAYS} days ago."
              f"\n<!-- warning-kind: {key} -->")


def _report_kinds(repo: str, name: str, run: dict, warns: list[str], opened: list[str]) -> list[str]:
    """Put each kind on its own issue; returns the warnings left for the workflow's own issue (the cap)."""
    own, left = _kind_issues(repo, name), []
    for key, texts in _by_kind(warns).items():
        issue = own.get(key)
        if issue is None:
            if len(opened) >= MAX_NEW_ISSUES:
                left += texts
                continue
            # A symbol in the title would go stale; the first words of the text say what it is.
            title = f"Scheduled workflow warning: {name}: {re.sub(r'\s+', ' ', texts[0].split('{', 1)[0]).strip()[:90]}"
            body = _kind_body(name, key, texts, run)
            made = _gh("issue", "create", "--repo", repo, "--title", title, "--label", "scheduled-failure",
                       "--body", body)                       # prints the new issue's address
            _open_rows(repo).append({"number": made.strip().rsplit("/", 1)[-1], "title": title, "body": body})
            opened.append(key)
            print(f"{name}: opened an issue for a new kind of warning: {texts[0][:120]}")
            continue
        seen = _LAST_SEEN.search(issue["body"])
        if seen and run["updated_at"] <= seen[1]:
            continue                                        # this run, or a later one, is on it already
        number = str(issue["number"])
        known = _kind(_issue_text(repo, issue["number"]))
        fresh = [w for w in texts if _kind(w) not in known]
        if fresh:
            _gh("issue", "comment", number, "--repo", repo, "--body",
                f"On {run['html_url']} ({run['updated_at']}), new words of the same kind:\n\n"
                + "\n".join(f"- {w}" for w in fresh))
        issue["body"] = _kind_body(name, key, texts, run)
        _gh("issue", "edit", number, "--repo", repo, "--body", issue["body"])
        print(f"{name}: #{number} last seen on {run['html_url']}")
    return left


def _close_kinds(repo: str, name: str, run: dict, warns: list[str], now: dt.datetime) -> None:
    """Close each kind the latest unattended run (green) is without, once it has been quiet for QUIET_DAYS."""
    present = set(_by_kind(warns))
    for key, issue in _kind_issues(repo, name).items():
        seen = _LAST_SEEN.search(issue["body"])
        last = dt.datetime.fromisoformat(seen[1].replace("Z", "+00:00")) if seen else now
        if key in present or now - last < dt.timedelta(days=QUIET_DAYS):
            continue
        number = str(issue["number"])
        _gh("issue", "comment", number, "--repo", repo, "--body",
            f"Not seen since {seen[1]}; the latest run is green without it: {run['html_url']}")
        _gh("issue", "close", number, "--repo", repo, "--reason", "completed")
        _open_rows(repo).remove(issue)
        print(f"{name}: closed #{number}, not seen since {seen[1]}")


def _close_warnings(repo: str, name: str, run: dict) -> None:
    """Close the workflow's own warning issue once nothing on the latest unattended run (green) needs it: it has no
    warning, or each kind has an issue of its own (S310 F12, S311)."""
    number = _open_issue(repo, f"Scheduled workflow warning: {name}")
    if number is None:
        return
    if int(run["id"]) in _UNREAD:
        print(f"{name}: annotations of {run['html_url']} could not all be read, so #{number} stays open")
        return
    _gh("issue", "comment", str(number), "--repo", repo, "--body",
        f"Nothing left for this issue on the latest run: **{name}** green on `{run['head_sha'][:7]}` at "
        f"{run['updated_at']}: {run['html_url']}\n\nClosed; each kind of warning has an issue of its own.")
    _gh("issue", "close", str(number), "--repo", repo, "--reason", "completed")
    print(f"{name}: no warning on the latest run without its own issue, closed #{number}")


def _report_warnings(repo: str, name: str, run: dict, opened: list[str] | None = None) -> bool:
    """Report one green run's warning annotations: each kind on its own issue, those past the cap on the workflow's,
    once per run. True when the workflow's own issue is still needed for this run."""
    url, sha, when = run["html_url"], run["head_sha"][:7], run["updated_at"]
    warns = _report_kinds(repo, name, run, _warnings(repo, int(run["id"])), [] if opened is None else opened)
    if not warns:
        return False
    title = f"Scheduled workflow warning: {name}"
    number = _open_issue(repo, title)
    seen = _issue_text(repo, number) if number is not None else ""
    if url in seen:
        print(f"{name}: {len(warns)} warning(s), already reported for {url}")
        return True
    body = (f"**{name}** finished GREEN on `{sha}` at {when} with {len(warns)} warning "
            f"annotation(s): {url}\n\n" + "\n".join(new_first(warns, seen) if number is not None
                                                      else [f"- {w}" for w in warns]))
    if number is not None:
        _gh("issue", "comment", str(number), "--repo", repo, "--body", body)
    else:
        body += ("\n\nA warning here does not fail the job on purpose: the step log is the "
                 "deliverable (daily_sync.yml). The scan closes this once the workflow's latest run has none.")
        _gh("issue", "create", "--repo", repo, "--title", title,
            "--label", "scheduled-failure", "--body", body)
    print(f"{name}: reported {len(warns)} warning(s) for {url}")
    return True


def _report_failure(repo: str, name: str, run: dict, conclusion: str) -> bool:
    """Put a red catch-up run on its workflow's failure issue, once per run (S271). True when it wrote."""
    url, sha = run["html_url"], run["head_sha"][:7]
    title = f"Scheduled workflow failing: {name}"
    number = _open_issue(repo, title)
    if number is not None and _mentions(repo, number, url):
        print(f"{name}: {conclusion}, already on #{number} ({url})")
        return False
    # The first line is the alert job's, so the issue reads the same whoever wrote it.
    body = (f"**{name}** {conclusion} on `{sha}`: {url}\n\n"
            "The catch-up dispatched this run, so no alert run followed it; the green scan reports it (S271).")
    if number is not None:
        _gh("issue", "comment", str(number), "--repo", repo, "--body", body)
        print(f"{name}: {conclusion}, reported on #{number}")
    else:
        _gh("issue", "create", "--repo", repo, "--title", title, "--label", "scheduled-failure",
            "--body", body + "\n\nClose this issue once the workflow is green again.")
        print(f"{name}: {conclusion}, opened \"{title}\"")
    return True


def main() -> int:
    repo = os.environ["GH_REPO"]
    _gh("label", "create", "scheduled-failure", "--repo", repo, "--color", "B60205",
        "--description", "A scheduled production workflow failed", check=False)
    names = watched_names()
    runs = _runs(repo, names)
    latest = latest_unattended(runs, names)
    since = (dt.datetime.now(dt.UTC) - dt.timedelta(hours=WINDOW_HOURS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent = green_since(runs, names, since)
    opened: list[str] = []           # kinds this scan opened an issue for, all workflows together (MAX_NEW_ISSUES)
    for name in names:
        run = latest.get(name)
        # The latest green run is read even when it is older than the window, as
        # before, so a missed scan still reports it.
        todo = list(recent.get(name, []))
        if run is not None and run.get("conclusion") == "success" and all(r["id"] != run["id"] for r in todo):
            todo.append(run)
        warned = latest_warned = False
        for one in todo:
            got = _report_warnings(repo, name, one, opened)
            warned |= got
            if run is not None and one["id"] == run["id"]:
                latest_warned = got
        if run is None:
            print(f"{name}: no unattended run that ran among its last 30 on main")
            continue
        if run.get("conclusion") != "success":
            why = unreported_failure(run)
            if why:
                _report_failure(repo, name, run, why)
            else:
                print(f"{name}: latest unattended run {run.get('conclusion')} -- the alert job reports failures")
            continue
        if not latest_warned:
            _close_warnings(repo, name, run)
        if int(run["id"]) not in _UNREAD:
            _close_kinds(repo, name, run, _warnings(repo, int(run["id"])), dt.datetime.now(dt.UTC))
        url, sha, when = run["html_url"], run["head_sha"][:7], run["updated_at"]
        number = _open_issue(repo, f"Scheduled workflow failing: {name}")
        if number is not None and _held(repo, name):
            print(f"{name}: green but held, so nothing was published; #{number} stays open")
            continue
        if number is not None:
            _gh("issue", "comment", str(number), "--repo", repo, "--body",
                f"Recovered: **{name}** succeeded on `{sha}` at {when}: {url}")
            _gh("issue", "close", str(number), "--repo", repo, "--reason", "completed")
            print(f"{name}: recovered, closed #{number}")
        elif not warned:
            print(f"{name}: green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
