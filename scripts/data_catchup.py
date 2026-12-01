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
       alert only     a writer the catch-up must not start (the long file's manual build, the track record).
     When the holiday list does not cover the year the due session cannot be told: the writer is
     dispatched, as before this job existed, and no issue is opened.
  3. The app pack (`app_pack.yml`, what the site serves from R2) is dispatched when a file it carries was
     committed after its last successful run started and nothing else was dispatched (each writer's run
     starts it when it finishes).
  4. Issues (label `scheduled-failure`, one per file, titled "Data behind its rule: <name>"): the 07:07 IST
     slot and a run by hand open or comment one for each file still behind; every run closes the issue of a
     file that has caught up. So by 07:30 IST each file is within its rule or an issue names it.

Usage:
  data_catchup.py --repo OWNER/NAME [--price-action screener|daily|none|busy] [--escalate] [--dry-run]
Prints one line per writer and a summary; writes $GITHUB_STEP_SUMMARY when set.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.core import datasets as ds  # noqa: E402

BUSY = {"queued", "in_progress", "waiting", "pending", "requested"}
SETTLE = time(22, 30)          # IST; scripts/screener_catchup.target_session
ISSUE_PREFIX = "Data behind its rule: "
LABEL = "scheduled-failure"
HOLD_ASSET = "nse_long_hold.json"
APP_PACK = "app_pack.yml"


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


@dataclass(frozen=True)
class Action:
    writer: str
    verb: str          # running, dispatch, held, not published, alert only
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
    last = ds.read_date(str(root / d.file), d.how)
    if d.kind == ds.DAILY:
        if target is None:
            return Finding(d, last, True, None, "cannot tell which session is due (NSE's holiday list does not "
                                                "cover the year)")
        if last is None:
            return Finding(d, None, True, _ist(target, SETTLE), f"missing or unreadable; {_fmt(target)} is due")
        if ds.sessions_between(last, pd.Timestamp(target)) > d.source_lag:
            posts = f" (its source posts {d.source_lag} sessions late)" if d.source_lag else ""
            return Finding(d, last, True, _ist(target, SETTLE), f"ends {_fmt(last)}; {_fmt(target)} is due{posts}")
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
    days = (pd.Timestamp(today) - last).days
    if days > d.lag:
        return Finding(d, last, True, _ist((last + pd.Timedelta(days=d.lag)).date(), time(0, 0)),
                       f"built {_fmt(last)}, {days} days ago (its rule: {d.lag})")
    return Finding(d, last, False, None, f"built {_fmt(last)}")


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


def plan(findings: list[Finding], runs: dict[str, RunState], *, held: bool, covered: set[str]) -> list[Action]:
    """One action per writer with a file behind, upstream writers first (pure: no I/O)."""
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
        elif not writer.perishable and all(f.due_since is not None and state.last_success is not None
                                           and state.last_success >= f.due_since for f in fs):
            actions.append(Action(w, "not published",
                                  f"its run of {state.last_success:%-d %b %H:%M} UTC succeeded after the data was due "
                                  f"and the file is still behind: the source has not published it, or refused "
                                  f"({state.last_success_url})", files))
        else:
            ran = state.last_success is not None and all(f.due_since is not None and state.last_success >= f.due_since
                                                         for f in fs)
            reason = ("behind after a green run, retried: its source keeps no history" if ran else
                      "behind, and no run of it has succeeded since the data was due")
            actions.append(Action(w, "dispatch", reason, files))
            covered |= downstream(w)
    return actions


def pack_action(last_commit: datetime | None, pack: RunState, dispatched: bool) -> Action | None:
    """Dispatch the app pack when a file it carries changed after its last successful run started."""
    if last_commit is None or dispatched or pack.busy:
        return None
    if pack.last_success is not None and pack.last_success >= last_commit:
        return None
    seen = f"{pack.last_success:%-d %b %H:%M} UTC" if pack.last_success else "never"
    return Action(APP_PACK, "dispatch", f"a file it carries was committed {last_commit:%-d %b %H:%M} UTC, after its "
                                        f"last successful run ({seen})", ())


# --- GitHub (gh api, REST only) -------------------------------------------------------------------------------

def _gh(*args: str, check: bool = True) -> str:
    done = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if check and done.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args[:3])}: {done.stderr.strip()[-300:]}")
    return done.stdout


def _when(text: str | None) -> datetime | None:
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def run_state(repo: str, workflow: str) -> RunState:
    rows = json.loads(_gh(f"repos/{repo}/actions/workflows/{workflow}/runs?per_page=20")).get("workflow_runs", [])
    ok = next((r for r in rows if r.get("conclusion") == "success"), None)
    return RunState(busy=any(r.get("status") in BUSY for r in rows),
                    last_success=_when(ok and (ok.get("run_started_at") or ok.get("created_at"))),
                    last_success_url=(ok or {}).get("html_url", ""))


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
    return {r["title"]: r["number"] for r in rows if r["title"].startswith(ISSUE_PREFIX) and "pull_request" not in r}


def should_open(f: Finding, action: Action | None, escalate: bool) -> bool:
    """An issue for a file still behind at the 07:07 IST slot (or a run by hand), except when the due session
    cannot be told or the file is held by rule: a hold is reported, never an issue of its own."""
    return f.behind and escalate and f.due_since is not None and not (action is not None and action.verb == "held")


def issue_title(d: ds.Dataset) -> str:
    return f"{ISSUE_PREFIX}{d.name} ({d.file})"


FOOT = ("\n\nChecked at 05:07 and 07:07 IST by `screener_catchup.yml` (`scripts/data_catchup.py`, S248). "
        "This issue closes itself when the file is within its rule again.")


def issue_body(f: Finding, action: Action | None, run_url: str) -> str:
    d = f.dataset
    what = f"**{d.name}** (`{d.file}`, written by `{d.writer}`) {f.detail}."
    if action is not None:
        what += f"\n\nThe catch-up: **{action.verb}**: {action.reason}."
    return what + f"\n\nThis run: {run_url}" + FOOT


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--price-action", default="", help="what the price step decided (screener, daily, none, busy)")
    ap.add_argument("--escalate", action="store_true", help="open or comment issues for files still behind")
    ap.add_argument("--dry-run", action="store_true", help="decide and print; start nothing, write no issue")
    a = ap.parse_args()
    if not a.repo:
        ap.error("give --repo or set GITHUB_REPOSITORY")

    from screener_catchup import target_session
    from src.core.market_time import ist_now

    now = ist_now()
    target = target_session(now)
    root = Path(a.root)
    findings = [f for f in (check(d, root, target, now.date()) for d in ds.DATASETS) if f is not None]
    writers = {f.dataset.writer for f in findings if f.behind} | set(ds.WRITERS)
    runs = {w: run_state(a.repo, w) for w in sorted(writers)}
    actions = plan(findings, runs, held=long_file_held(a.repo), covered=covered_by_price_step(a.price_action))
    dispatched = any(x.verb == "dispatch" for x in actions) or a.price_action in ("screener", "daily")
    pack = pack_action(last_pack_commit(root), run_state(a.repo, APP_PACK), dispatched)
    if pack is not None:
        actions.append(pack)

    run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{a.repo}/actions/runs/"
               f"{os.environ.get('GITHUB_RUN_ID', '')}")
    lines = [f"Due session: {target or 'cannot tell'}; price step: {a.price_action or 'not run'}", ""]
    for f in findings:
        lines.append(f"{'BEHIND' if f.behind else 'ok    '}  {f.dataset.file}: {f.detail}")
    lines.append("")
    for x in actions:
        lines.append(f"{x.verb.upper():<14} {x.writer}: {x.reason}")
        if x.verb == "dispatch" and not a.dry_run:
            _gh("-X", "POST", f"repos/{a.repo}/actions/workflows/{x.writer}/dispatches", "-f", "ref=main")
    if not actions:
        lines.append("Every dated file is within its rule: nothing to catch up.")
    print("\n".join(lines))

    if not a.dry_run:
        by_writer = {x.writer: x for x in actions}
        issues = open_issues(a.repo)
        for f in findings:
            title = issue_title(f.dataset)
            number = issues.get(title)
            if not f.behind and number:
                _gh("-X", "POST", f"repos/{a.repo}/issues/{number}/comments",
                    "-f", f"body=Within its rule again: {f.detail}. {run_url}")
                _gh("-X", "PATCH", f"repos/{a.repo}/issues/{number}", "-f", "state=closed", "-f", "state_reason=completed")
            elif should_open(f, by_writer.get(f.dataset.writer), a.escalate):
                body = issue_body(f, by_writer.get(f.dataset.writer), run_url)
                if number:
                    _gh("-X", "POST", f"repos/{a.repo}/issues/{number}/comments", "-f", f"body={body}")
                else:
                    _gh("-X", "POST", f"repos/{a.repo}/issues", "-f", f"title={title}", "-f", f"body={body}",
                        "-f", f"labels[]={LABEL}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("### Files the pages read (S248)\n\n```\n" + "\n".join(lines) + "\n```\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
