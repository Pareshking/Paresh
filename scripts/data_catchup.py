#!/usr/bin/env python3
"""Catch up every file the pages read when its nightly job was missed (S248, owner 1 Dec 2026).

Owner, 1 Dec 2026: "ensure such sync issues never arise for price, market cap or index or anything".
GitHub drops scheduled runs outright (23 Nov: the Screener sync and both daily-sync slots; 30 Nov: the
index closes and both FII/DII slots). S221 caught up the prices and S246 the index closes; this does the
same for every dated file in `src/core/datasets.py`, run by `screener_catchup.yml` after the price step:

  1. Each dated file is read from the checkout (main as it is now) and compared with what its source has
     published: daily files with the newest session NSE has settled (22:30 IST, NSE's holiday list),
     less the source's own lag; monthly files with the last finished month; weekly ones with their days.
  2. For each writer with a file behind, one of:
       running        a run of it, or of a workflow upstream of it, is queued or running, or the price step
                      just dispatched one: nothing more is started;
       dispatch       started once (workflow_dispatch on main); the first behind writer upstream wins, so a
                      dispatched daily sync covers the long file's nightly build after it;
       held           the long file's nightly build is held by rule (nse_long_hold.json, S225 (1)): never
                      dispatched, never an issue of its own;
       not published  its last run started after the data was due and succeeded, and the file is still
                      behind: the source has not published it (or refused); not dispatched again, except a
                      source that keeps no history (NSE's FII/DII report), which is retried every slot;
       waits          only files of the new pages' nights are behind and the market is open: started by the first slot
                      after 16:00 IST, so that no job's commit sets the site at work while it is read most (S430);
       alert only     a writer the catch-up must not start (the track record and model book, the Screener sync,
                      which the price step decides). The long file's build is started only as a nightly one
                      (nightly=yes, #741), which publishes nothing while held.
     When NSE's holiday list does not cover the year, every weekday counts as a session (a holiday then
     reads as a session late) and from 15 Dec an issue asks for next year's list (5. below).
     A writer marked `evening` (the results calendar) is started too when its last good run began before the session
     settled, though its file has the day's date (S362, user, 29 Dec 2026: "in one go it update everything"): what
     GitHub fetched in the morning is last evening's slot, and the dates told since would wait for the next one.
  3. The app pack (`app_pack.yml`, what the site serves from R2) is dispatched when a file it carries was
     committed after its last successful run started and nothing else was dispatched (each writer's run
     starts it when it finishes: a run this job dispatched does so as its last step, S300). Also once more when its last
     run made no figures for the new pages: that job may fail without turning the run red (S430).
  4. Issues (label `scheduled-failure`, one per file, titled "Data behind its rule: <name>"): opened or
     commented for a file still behind when the catch-up can do no more ("not published", "alert only") in any
     slot, and for one it dispatches from the 02:07 IST slot (or a run by hand); never while a run that may bring
     it is going, nor for a hold. Every run closes the issue of a file that has caught up. So once that slot has
     run (about 06:30-08:30 IST on November's delays, S252) each file is within its rule, on its way in a run that
     is going, or named in an issue.
  5. NSE's holiday list: without next year's, every weekday counts as a session from 1 Jan (S248), so a weekday
     holiday reads as a session late (one wasted run that night). From 15 Dec the
     02:07 IST slot opens one issue until `nse_reference_sync.yml` has loaded it (the handover session, 1 Dec).
  6. The outside clock (F4, S307: cloudflare/clock/worker.mjs, a Cloudflare Worker) starts this job minutes after
     each weekday session settles. A run an hour or more after the settle that finds no catch-up the clock started
     since opens one issue (CLOCK_ISSUE); the first one the clock starts closes it. Nothing is said before the
     clock has called once (not deployed yet).

Usage:
  data_catchup.py --repo OWNER/NAME [--price-action screener|daily|none|busy] [--escalate true|false]
                  [--retry true|false] [--dry-run]
Prints one line per writer and a summary; writes $GITHUB_STEP_SUMMARY when set.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from alert_green_scan import _gh as _gh_retrying  # noqa: E402
from alert_green_scan import CLOCK_TITLE, clock_started  # noqa: E402
from src.core import datasets as ds  # noqa: E402
# 22:30 IST, when a session's files are settled (screener_catchup.target_session's window); and the one reading of a
# GitHub or git time stamp, aware, a stamp with no zone read as UTC (S264 C11-011).
from src.core.market_time import DOWNLOAD_SETTLES  # noqa: E402
from src.core.market_time import parse_instant as _when  # noqa: E402

BUSY = {"queued", "in_progress", "waiting", "pending", "requested"}
ISSUE_PREFIX = "Data behind its rule: "
LABEL = "scheduled-failure"
HOLD_ASSET = "nse_long_hold.json"
APP_PACK = "app_pack.yml"
CATCHUP = "screener_catchup.yml"
CLOCK_ISSUE = "Outside clock did not start the catch-up (cloudflare/clock)"
# The clock's first call is due at 22:37 IST, seven minutes after the settle; a look before 23:30 IST could read a
# call still on its way.
CLOCK_GRACE = timedelta(hours=1)


@dataclass(frozen=True)
class Finding:
    dataset: ds.Dataset
    last: pd.Timestamp | None
    behind: bool
    due_since: datetime | None   # when the missing data became collectable (UTC); None: cannot tell
    detail: str


@dataclass(frozen=True)
class RunState:
    busy: bool = False
    last_success: datetime | None = None   # when the newest successful run started (UTC)
    last_success_url: str = ""


# No job is started for the new pages' files alone in these hours of a trading day (S430).
MARKET = (time(9, 15), time(16, 0))


@dataclass(frozen=True)
class Action:
    writer: str
    verb: str          # running, dispatch, waits, held, not published, alert only
    reason: str
    files: tuple[str, ...]


def _ist(day: date, at: time) -> datetime:
    from src.core.market_time import INDIA_TZ
    return datetime.combine(day, at, tzinfo=INDIA_TZ)


def _fmt(ts) -> str:
    return f"{pd.Timestamp(ts):%-d %b %Y}"


def check(d: ds.Dataset, root: Path, target: date | None, today: date) -> Finding | None:
    """Is `d` behind what its source has published? None for a file the catch-up does not date."""
    if d.kind == ds.REFERENCE or not d.how or not d.in_git:
        return None
    last = ds.read_date(str(root / d.file), d.how, str(root / d.frozen_into) if d.frozen_into else None)
    if d.kind == ds.DAILY:
        if target is None:
            return Finding(d, last, True, None, "cannot tell which session is due (NSE's holiday list does not "
                                                "cover the year)")
        if last is None:
            return Finding(d, None, True, _ist(target, DOWNLOAD_SETTLES), f"missing or unreadable; {_fmt(target)} is due")
        if ds.sessions_between(last, pd.Timestamp(target)) > d.source_lag:
            posts = f" (its source posts {d.source_lag} sessions late)" if d.source_lag else ""
            return Finding(d, last, True, _ist(target, DOWNLOAD_SETTLES), f"ends {_fmt(last)}; {_fmt(target)} is due{posts}")
        return Finding(d, last, False, None, f"ends {_fmt(last)}")
    if last is None:
        return Finding(d, None, True, _ist(today.replace(day=1), time(0, 0)), "missing or unreadable")
    if d.kind == ds.MONTHLY:
        months = (pd.Period(today, "M") - last.to_period("M")).n
        allowed = ds.months_allowed(d.lag, today)
        if months > allowed:
            return Finding(d, last, True, _ist(today.replace(day=1), time(0, 0)),
                           f"ends {last:%b %Y}, {months} months before {today:%b %Y} (its rule: {allowed})")
        return Finding(d, last, False, None, f"ends {last:%b %Y}")
    days, word = (pd.Timestamp(today) - last).days, "built" if d.how == "built" else "ends"
    if days > d.lag:
        return Finding(d, last, True, _ist((last + pd.Timedelta(days=d.lag)).date(), time(0, 0)),
                       f"{word} {_fmt(last)}, {days} days ago (its rule: {d.lag})")
    return Finding(d, last, False, None, f"{word} {_fmt(last)}")


def downstream(writer: str) -> set[str]:
    """`writer` and every workflow its finished runs start, as far as they go."""
    out, todo = set(), [writer]
    while todo:
        w = todo.pop()
        if w in out:
            continue
        out.add(w)
        todo.extend(ds.WRITERS[w].then if w in ds.WRITERS else ())
    return out


def covered_by_price_step(price_action: str) -> set[str]:
    """Workflows the price step has just started, or found running, with the ones they start."""
    return {"screener": downstream("screener_sync.yml"), "busy": downstream("screener_sync.yml"),
            "daily": downstream("daily_sync.yml")}.get(price_action, set())


def plan(findings: list[Finding], runs: dict[str, RunState], *, held: bool, covered: set[str],
         retry: bool = False, settled: datetime | None = None, market: bool = False) -> list[Action]:
    """One action per writer with a file behind, upstream writers first (pure: no I/O). retry: a press of
    Configuration's "Sync everything behind" (S249) starts again a job the night found "not published".
    settled: when the newest session's files were settled; an `evening` writer whose last good run began before it
    is started once more (S362). Its late slot on GitHub stays, for what is told after that. market: NSE is open; a
    writer behind only with files of the new pages' nights waits (S430)."""
    covered = set(covered)
    for w, state in runs.items():
        if state.busy:
            covered |= downstream(w)
    behind: dict[str, list[Finding]] = {}
    for f in findings:
        if f.behind:
            behind.setdefault(f.dataset.writer, []).append(f)
    order = [w for w in ds.WRITERS if w in behind] + sorted(w for w in behind if w not in ds.WRITERS)
    actions = []
    for w in order:
        fs = behind[w]
        files = tuple(f.dataset.file for f in fs)
        writer = ds.WRITERS.get(w)
        state = runs.get(w, RunState())
        if w in covered:
            reason = "a run is queued or running" if state.busy else "it follows a run that is queued, running or just started"
            actions.append(Action(w, "running", reason, files))
        elif w == "nse_long_prices.yml" and held:
            actions.append(Action(w, "held", f"held by rule: {HOLD_ASSET} is on the data-latest release (S225 (1)); "
                                             "it lifts when a build passes the audits", files))
        elif writer is None or not writer.dispatch:
            actions.append(Action(w, "alert only", writer.why if writer else "not a known writer", files))
        elif not (writer.perishable or retry) and all(f.due_since is not None and state.last_success is not None
                                                      and state.last_success >= f.due_since for f in fs):
            actions.append(Action(w, "not published",
                                  f"its run of {state.last_success:%-d %b %H:%M} UTC succeeded after the data was due "
                                  f"and the file is still behind: the source has not published it, or refused, or the step that "
                                  f"writes it failed ({state.last_success_url})", files))
        elif market and not any(f.dataset.page for f in fs):
            actions.append(Action(w, "waits", "only files of the new pages' nights are behind and the market is open: it is "
                                              "started by the first look after 16:00 IST (S430)", files))
        else:
            ran = state.last_success is not None and all(f.due_since is not None and state.last_success >= f.due_since
                                                         for f in fs)
            reason = ("behind, and no run of it has succeeded since the data was due" if not ran else
                      "behind after a green run, retried from Configuration's Sync everything behind" if retry else
                      "behind after a green run, retried: its source keeps no history")
            actions.append(Action(w, "dispatch", reason, files))
            covered |= downstream(w)
    # A file of it that stays behind after green runs holds this up no longer: one failing step of the Results calendar must not
    # keep the evening's dates from the pages (S430).
    on_its_way = {a.writer for a in actions if a.verb in ("running", "dispatch")}
    for w, writer in ds.WRITERS.items():
        ran = runs.get(w, RunState()).last_success
        if (writer.evening and settled is not None and w not in on_its_way and w not in covered
                and (ran is None or ran < settled)):
            actions.append(Action(w, "dispatch", "no run of it has succeeded since the session settled: what was told this "
                                                 "evening is not in yet (S362)", ()))
    return actions


def dispatch_inputs(writer: str) -> list[str]:
    """`gh api` fields for the writer's workflow_dispatch inputs (the long file's nightly=yes)."""
    w = ds.WRITERS.get(writer)
    return [arg for k, v in (w.inputs if w else ()) for arg in ("-f", f"inputs[{k}]={v}")]


def pack_action(last_commit: datetime | None, pack: RunState, dispatched: bool, nights_failed: int = 0) -> Action | None:
    """Dispatch the app pack when a file it carries changed after its last successful run started, or when that run's figures for the new pages
    failed (`nights_failed` in a row, newest first): once more, not again and again, as the scan of green runs tells of it (S430)."""
    if dispatched or pack.busy:
        return None
    if nights_failed == 1:
        return Action(APP_PACK, "dispatch", "its last run put the pack out and failed to make the new pages' figures (S430)", ())
    if last_commit is None:
        return None
    if pack.last_success is not None and pack.last_success >= last_commit:
        return None
    seen = f"{pack.last_success:%-d %b %H:%M} UTC" if pack.last_success else "never"
    return Action(APP_PACK, "dispatch", f"a file it carries was committed {last_commit:%-d %b %H:%M} UTC, after its "
                                        f"last successful run ({seen})", ())


# --- GitHub (gh api, REST only) -------------------------------------------------------------------------------

def _gh(*args: str, check: bool = True) -> str:
    """`gh api` through scripts/alert_green_scan.py's helper (S264 C11-012): a transient 50x is asked again and a
    hung call times out. Its own copy had neither, so one 502 stopped the run."""
    return _gh_retrying("api", *args, check=check)


def run_state(repo: str, workflow: str) -> RunState:
    rows = json.loads(_gh(f"repos/{repo}/actions/workflows/{workflow}/runs?per_page=20")).get("workflow_runs", [])
    ok = next((r for r in rows if r.get("conclusion") == "success"), None)
    return RunState(busy=any(r.get("status") in BUSY for r in rows),
                    last_success=_when(ok and (ok.get("run_started_at") or ok.get("created_at"))),
                    last_success_url=(ok or {}).get("html_url", ""))


def nights_failed(repo: str) -> int:
    """How many of the app pack's last runs in a row made no figures for the new pages, newest first. A run whose `night` never began (the pack failed,
    or a newer run took its place while it waited) says nothing of it."""
    rows = json.loads(_gh(f"repos/{repo}/actions/workflows/{APP_PACK}/runs?branch=main&status=completed&per_page=6")).get("workflow_runs", [])
    n = 0
    for r in rows:
        jobs = json.loads(_gh(f"repos/{repo}/actions/runs/{r['id']}/jobs?per_page=100")).get("jobs", [])
        night = next((j for j in jobs if j.get("name") == "night" and j.get("steps")), None)
        if night is None:
            continue
        if night.get("conclusion") == "success":
            break
        n += 1
        if n == 2:
            break
    return n


def market_open(now: datetime) -> bool:
    """Whether `now` (India time) lies in the trading hours of a session, and the half hour after them in which its closes settle."""
    from src.loaders.nse_calendar import sessions
    day = pd.Timestamp(now.date())
    return MARKET[0] <= now.time() < MARKET[1] and len(sessions(day, day)) > 0


def long_file_held(repo: str) -> bool:
    out = _gh(f"repos/{repo}/releases/tags/data-latest", "--jq", "[.assets[].name]", check=False)
    try:
        return HOLD_ASSET in json.loads(out or "[]")
    except ValueError:
        return False


def last_pack_commit(root: Path) -> datetime | None:
    from src.loaders.app_pack import FILES
    out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%cI", "--", *FILES],
                         capture_output=True, text=True).stdout.strip()
    return _when(out)


def open_issues(repo: str) -> dict[str, int]:
    rows = json.loads(_gh(f"repos/{repo}/issues?labels={LABEL}&state=open&per_page=100"))
    return {r["title"]: r["number"] for r in rows
            if (r["title"].startswith(ISSUE_PREFIX) or r["title"] == CLOCK_ISSUE) and "pull_request" not in r}


def clock_verdict(runs: list[dict], target: date | None, now: datetime) -> str:
    """Did the outside clock (F4, S307) start the catch-up since `target`'s session settled? `runs` are the
    catch-up's own workflow_dispatch runs, newest first.

    "called" or "missed"; else "not seen": the clock has never called among the runs read (not deployed yet; an
    issue already open stays open), or "cannot tell": no due session, a weekend session (Muhurat, which the
    clock's Monday-to-Friday schedule does not cover), or under CLOCK_GRACE since the settle."""
    from screener_catchup import settled_at

    clock = [r for r in runs if clock_started(r)]
    if not clock:
        return "not seen"
    if target is None or target.weekday() >= 5:
        return "cannot tell"
    since = settled_at(target)
    if now < since + CLOCK_GRACE:
        return "cannot tell"
    started = [_when(r.get("created_at")) for r in clock]
    return "called" if any(at is not None and at >= since for at in started) else "missed"


def clock_runs(repo: str) -> list[dict]:
    """The catch-up's last 100 workflow_dispatch runs (about six weeks of the clock's three calls a weekday)."""
    out = _gh(f"repos/{repo}/actions/workflows/{CATCHUP}/runs?event=workflow_dispatch&per_page=100")
    return json.loads(out).get("workflow_runs", [])


def clock_body(target: date | None, run_url: str) -> str:
    return (f"The outside clock (`cloudflare/clock/worker.mjs`, a Cloudflare Worker) has not started the catch-up "
            f"since {target}'s session settled (22:30 IST): no run named \"{CLOCK_TITLE}\" since then. Until it "
            f"calls again, the night's prices wait for GitHub's own slots, which start hours late.\n\n"
            f"Most likely its GitHub token expired or was revoked (the Worker's log in Cloudflare reads 401), or the "
            f"Worker or its Cron Triggers were removed. What to check and how to renew the token: "
            f"`cloudflare/clock/README.md`.\n\nThis run: {run_url}\n\nThis issue closes itself at the first "
            f"catch-up the clock starts (`scripts/data_catchup.py`, F4).")


def should_open(f: Finding, action: Action | None, escalate: bool) -> bool:
    """Does a file still behind get an issue? Never while a run that may bring it is queued or going (GitHub
    starts the Screener chain hours late: on 26 and 27 Nov it was still running at 07:07 IST), never for a
    hold (reported, never an issue of its own) or when the due session cannot be told. A conclusion ("not
    published", "alert only") is named in any slot; a writer dispatched now only from the 02:07 IST slot or a
    run by hand, as by then an earlier slot's dispatch has not brought the file."""
    if not f.behind or f.due_since is None or action is None or action.verb in ("running", "held", "waits"):
        return False
    return escalate or action.verb != "dispatch"


CALENDAR_TITLE = ISSUE_PREFIX + "NSE's holiday list for {year} (data/reference/nse/holidays.csv)"


def calendar_gap(today: date, covers) -> int | None:
    """The year NSE's holiday list should cover and does not: this year, or from 15 Dec the next one.

    Without it every weekday counts as a session (S248): a weekday holiday reads as a session late and costs one run.
    `nse_reference_sync.yml` (sync_nse_holidays.py) loads the list daily once NSE publishes it, usually mid-December."""
    if not covers(today.year):
        return today.year
    if (today.month, today.day) >= (12, 15) and not covers(today.year + 1):
        return today.year + 1
    return None


def issue_title(d: ds.Dataset) -> str:
    return f"{ISSUE_PREFIX}{d.name} ({d.file})"


FOOT = ("\n\nChecked every 3 hours (nominal; this issue is raised by the 02:07 IST slot) by `screener_catchup.yml` (`scripts/data_catchup.py`, S248). "
        "This issue closes itself when the file is within its rule again.")


def issue_body(f: Finding, action: Action | None, run_url: str) -> str:
    d = f.dataset
    what = f"**{d.name}** (`{d.file}`, written by `{d.writer}`) {f.detail}."
    if action is not None:
        what += f"\n\nThe catch-up: **{action.verb}**: {action.reason}."
    return what + f"\n\nThis run: {run_url}" + FOOT


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--price-action", default="", help="what the price step decided (screener, daily, none, busy)")
    ap.add_argument("--escalate", default="false", choices=("true", "false"),
                    help="true: open or comment issues for files still behind (the 02:07 IST slot, a run by hand)")
    ap.add_argument("--retry", default="false", choices=("true", "false"),
                    help="true: also start a job the night found not published (Configuration's button, S249)")
    ap.add_argument("--dry-run", action="store_true", help="decide and print; start nothing, write no issue")
    a = ap.parse_args(argv)
    if not a.repo:
        ap.error("give --repo or set GITHUB_REPOSITORY")

    from screener_catchup import settled_at, target_session
    from src.core.market_time import ist_now

    now = ist_now()
    target = target_session(now, weekdays_if_unknown=True)
    root = Path(a.root)
    findings = [f for f in (check(d, root, target, now.date()) for d in ds.DATASETS) if f is not None]
    writers = {f.dataset.writer for f in findings if f.behind} | set(ds.WRITERS)
    runs = {w: run_state(a.repo, w) for w in sorted(writers)}
    actions = plan(findings, runs, held=long_file_held(a.repo), covered=covered_by_price_step(a.price_action),
                   retry=a.retry == "true", settled=settled_at(target) if target else None, market=market_open(now))
    dispatched = any(x.verb == "dispatch" for x in actions) or a.price_action in ("screener", "daily")
    state = run_state(a.repo, APP_PACK)
    try:
        failed_nights = 0 if dispatched or state.busy else nights_failed(a.repo)
    except (RuntimeError, ValueError) as exc:   # one unreadable list must not stop the catch-up
        print(f"::warning::could not read whether the new pages' figures were made: {exc}")
        failed_nights = 0
    pack = pack_action(last_pack_commit(root), state, dispatched, failed_nights)
    if pack is not None:
        actions.append(pack)

    failed: list[str] = []

    def write(*args: str) -> None:
        """One dispatch or issue write. A failure is named and the run carries on: one refused dispatch stopped
        every later writer and every issue in the slot (S264 C11-012). The run exits 1 at the end."""
        try:
            _gh(*args)
        except RuntimeError as exc:
            failed.append(str(exc))
            print(f"::error::{exc}")

    run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{a.repo}/actions/runs/"
               f"{os.environ.get('GITHUB_RUN_ID', '')}")
    try:
        clock = clock_verdict(clock_runs(a.repo), target, now)
    except (RuntimeError, ValueError) as exc:   # one unreadable list must not stop the catch-up
        print(f"::warning::could not read the catch-up's runs for the outside clock: {exc}")
        clock = "cannot tell"
    lines = [f"Due session: {target or 'cannot tell'}; price step: {a.price_action or 'not run'}; "
             f"outside clock: {clock}", ""]
    for f in findings:
        lines.append(f"{'BEHIND' if f.behind else 'ok    '}  {f.dataset.file}: {f.detail}")
    lines.append("")
    for x in actions:
        lines.append(f"{x.verb.upper():<14} {x.writer}: {x.reason}")
        if x.verb == "dispatch" and not a.dry_run:
            write("-X", "POST", f"repos/{a.repo}/actions/workflows/{x.writer}/dispatches", "-f", "ref=main",
                *dispatch_inputs(x.writer))
    if not actions:
        lines.append("Every dated file is within its rule: nothing to catch up.")
    print("\n".join(lines))

    from src.loaders.nse_calendar import covers
    gap = calendar_gap(now.date(), covers)
    if gap is not None:
        lines.append(f"NSE's holiday list does not cover {gap}: from 1 Jan {gap} every weekday counts as a session (a holiday reads as late).")
        print(lines[-1])

    if not a.dry_run:
        by_writer = {x.writer: x for x in actions}
        issues = open_issues(a.repo)
        for title, number in issues.items():
            if title.startswith(ISSUE_PREFIX + "NSE's holiday list for "):
                year = int(title.split(" for ")[1].split()[0])
                if covers(year):
                    write("-X", "POST", f"repos/{a.repo}/issues/{number}/comments",
                        "-f", f"body=NSE's list now covers {year}. {run_url}")
                    write("-X", "PATCH", f"repos/{a.repo}/issues/{number}", "-f", "state=closed",
                        "-f", "state_reason=completed")
        if gap is not None and a.escalate == "true" and CALENDAR_TITLE.format(year=gap) not in issues:
            write("-X", "POST", f"repos/{a.repo}/issues", "-f", f"title={CALENDAR_TITLE.format(year=gap)}",
                "-f", f"body=NSE's holiday list (`data/reference/nse/holidays.csv`) does not cover {gap}. Until it does, "
                      f"the night catch-up counts every weekday as a session (S248): a weekday holiday reads as a "
                      f"session late and costs one wasted run that night. `nse_reference_sync.yml` "
                      f"(`scripts/sync_nse_holidays.py`) loads it once NSE publishes it, usually mid-December; "
                      f"if NSE has published and the job has not loaded it, run that job. This run: {run_url}" + FOOT,
                "-f", f"labels[]={LABEL}")
        number = issues.get(CLOCK_ISSUE)
        if clock == "called" and number:
            write("-X", "POST", f"repos/{a.repo}/issues/{number}/comments",
                "-f", f"body=The outside clock started the catch-up after {target}'s session settled. {run_url}")
            write("-X", "PATCH", f"repos/{a.repo}/issues/{number}", "-f", "state=closed", "-f", "state_reason=completed")
        elif clock == "missed" and not number:
            write("-X", "POST", f"repos/{a.repo}/issues", "-f", f"title={CLOCK_ISSUE}",
                "-f", f"body={clock_body(target, run_url)}", "-f", f"labels[]={LABEL}")
        elif clock == "missed" and a.escalate == "true":
            write("-X", "POST", f"repos/{a.repo}/issues/{number}/comments", "-f", f"body={clock_body(target, run_url)}")
        for f in findings:
            title = issue_title(f.dataset)
            number = issues.get(title)
            if not f.behind and number:
                write("-X", "POST", f"repos/{a.repo}/issues/{number}/comments",
                    "-f", f"body=Within its rule again: {f.detail}. {run_url}")
                write("-X", "PATCH", f"repos/{a.repo}/issues/{number}", "-f", "state=closed", "-f", "state_reason=completed")
            elif should_open(f, by_writer.get(f.dataset.writer), a.escalate == "true"):
                body = issue_body(f, by_writer.get(f.dataset.writer), run_url)
                if number:
                    write("-X", "POST", f"repos/{a.repo}/issues/{number}/comments", "-f", f"body={body}")
                else:
                    write("-X", "POST", f"repos/{a.repo}/issues", "-f", f"title={title}", "-f", f"body={body}",
                        "-f", f"labels[]={LABEL}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("### Files the pages read (S248)\n\n```\n" + "\n".join(lines) + "\n```\n")
    if failed:
        print(f"::error::{len(failed)} GitHub write(s) failed in this catch-up; the rest were made.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
