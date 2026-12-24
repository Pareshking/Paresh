"""The outside clock (F4, S307; owner 17 Dec 2026: "build the Cloudflare clock").

A Cloudflare Worker (cloudflare/clock/worker.mjs) asks GitHub to start the price catch-up minutes after each weekday
session settles, as GitHub's own slots start hours late. These pin what the Worker sends, when, and what the catch-up,
the failure alert and the green scan make of a run it starts; and that a night the clock did not call opens an issue.
"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pytest
import yaml

from src.core.market_time import DOWNLOAD_SETTLES, INDIA_TZ

ROOT = Path(__file__).resolve().parents[1]
CLOCK = ROOT / "cloudflare/clock"
WORKER = CLOCK / "worker.mjs"
CATCHUP = ROOT / ".github/workflows/screener_catchup.yml"
ALERT = ROOT / ".github/workflows/scheduled_failure_alert.yml"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod   # dataclasses look their module up by name
    spec.loader.exec_module(mod)
    return mod


scan = _load("alert_green_scan_clock", ROOT / "scripts/alert_green_scan.py")
dc = _load("data_catchup_clock", ROOT / "scripts/data_catchup.py")
gha = _load("_gha_expr_clock", ROOT / "tests/_gha_expr.py")


def _yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _crons():
    return tomllib.loads((CLOCK / "wrangler.toml").read_text(encoding="utf-8"))["triggers"]["crons"]


def _const(name):
    m = re.search(rf'^const {name} = ("?)([^";]+)\1;', WORKER.read_text(encoding="utf-8"), re.M)
    assert m, name
    return m.group(2)


def _node(js):
    out = subprocess.run([NODE, "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True,
                         check=True, timeout=60)
    return json.loads(out.stdout)


# ── When the clock calls ──────────────────────────────────────────────────────

def test_the_clock_calls_minutes_after_the_session_settles_on_weekdays_only():
    crons = _crons()
    assert len(crons) <= 5, "the Workers Free plan allows 5 Cron Triggers per account"
    ist = []
    for cron in crons:
        minute, hour, dom, month, dow = cron.split()
        # Cloudflare counts 1 = Sunday, not Monday as GitHub does: weekdays by name, never by number.
        assert (dom, month, dow) == ("*", "*", "MON-FRI"), cron
        ist.append((datetime(2026, 12, 14, int(hour), int(minute)) + timedelta(hours=5, minutes=30)).time())
    settles = datetime.combine(date(2026, 12, 14), DOWNLOAD_SETTLES)
    first = datetime.combine(date(2026, 12, 14), ist[0])
    # Before 22:30 IST the catch-up and the Screener sync take the session before: an earlier call starts nothing.
    assert timedelta(0) < first - settles <= timedelta(minutes=15), ist
    assert ist == [time(22, 37), time(0, 7), time(2, 7)]


def test_the_deploy_steps_name_the_same_times_as_wrangler_toml():
    """The owner pastes the crons from the README into the dashboard; they must be the ones tested above."""
    readme = (CLOCK / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^  - `([^`]+)`$", readme, flags=re.M) == _crons()
    assert "GITHUB_TOKEN" in readme and "Actions, Read and write" in readme


def test_the_night_call_is_the_catch_ups_own_escalating_slot():
    """The Worker's night hour and the catch-up's 02:07 IST schedule are the same slot."""
    night = [c for c in _crons() if int(c.split()[1]) == int(_const("NIGHT_HOUR_UTC"))]
    assert len(night) == 1
    schedules = [s["cron"] for s in _yaml(CATCHUP)[True]["schedule"]]
    assert "37 20 * * *" in schedules and night[0].split()[:2] == ["37", "20"]


def test_the_worker_starts_the_catch_up_on_main_of_this_repository():
    assert _const("WORKFLOW") == CATCHUP.name
    assert _const("REPO").lower() == "pareshking/paresh"
    inputs = _yaml(CATCHUP)[True]["workflow_dispatch"]["inputs"]
    assert inputs["clock"]["options"] == ["none", "evening", "night"] and inputs["clock"]["default"] == "none"
    assert '"main"' in WORKER.read_text(encoding="utf-8")


# ── What the Worker does (run in Node) ────────────────────────────────────────

_HARNESS = """
import * as w from './cloudflare/clock/worker.mjs';
const out = {};
out.slots = ['2026-12-14T17:07:00Z', '2026-12-14T18:37:00Z', '2026-12-14T20:37:00Z']
  .map((t) => w.slotFor(Date.parse(t)));
async function run(statuses) {
  const calls = [], waits = [];
  const fetchImpl = async (url, init) => {
    calls.push({ url, init });
    const s = statuses[calls.length - 1];
    if (s === 'throw') throw new Error('connection reset');
    return { status: s, text: async () => 'body ' + s };
  };
  const res = await w.dispatch('tok', 'evening', { fetchImpl, wait: async (ms) => { waits.push(ms); } });
  return { res, waits, n: calls.length, first: calls[0] };
}
out.ok204 = await run([204]);
out.ok200 = await run([200]);
out.retry = await run([502, 204]);
out.final401 = await run([401, 204]);
out.final422 = await run([422]);
out.down = await run(['throw', 'throw', 'throw', 'throw', 204]);
const res = await w.default.fetch();
out.web = res.status;
const logged = [];
const keep = console.error;
console.error = (s) => logged.push(s);
await w.default.scheduled({ scheduledTime: Date.parse('2026-12-14T17:07:00Z') }, {});
console.error = keep;
out.noToken = logged;
console.log(JSON.stringify(out));
"""


@needs_node
def test_the_worker_asks_once_retries_a_passing_fault_and_stops_on_a_refusal():
    out = _node(_HARNESS)
    assert out["slots"] == ["evening", "evening", "night"]
    first = out["ok204"]["first"]
    assert first["url"] == "https://api.github.com/repos/pareshking/paresh/actions/workflows/screener_catchup.yml/dispatches"
    assert first["init"]["method"] == "POST"
    assert first["init"]["headers"]["Authorization"] == "Bearer tok"
    assert json.loads(first["init"]["body"]) == {"ref": "main", "inputs": {"clock": "evening"}}
    assert out["ok204"]["res"] == {"ok": True, "status": 204, "attempt": 1} and out["ok204"]["n"] == 1
    assert out["ok200"]["res"]["ok"] and out["ok200"]["n"] == 1
    assert out["retry"]["res"]["ok"] and out["retry"]["n"] == 2 and out["retry"]["waits"] == [2000]
    # A bad token, no such workflow, inputs it does not take: asking again changes nothing.
    assert not out["final401"]["res"]["ok"] and out["final401"]["n"] == 1 and out["final401"]["waits"] == []
    assert out["final401"]["res"]["detail"].startswith("401")
    assert not out["final422"]["res"]["ok"] and out["final422"]["n"] == 1
    # Four tries at most, 2, 4 and 8 s apart: well inside a Cron Trigger's 15 minutes.
    assert not out["down"]["res"]["ok"] and out["down"]["n"] == 4 and out["down"]["waits"] == [2000, 4000, 8000]
    assert out["down"]["res"]["detail"].startswith("network:")
    assert out["web"] == 404, "a visit to the Worker's address must start nothing"
    assert len(out["noToken"]) == 1 and "GITHUB_TOKEN" in out["noToken"][0]


@needs_node
def test_cloudflare_can_start_the_worker():
    """Cloudflare reads each export of the entry file as an entry point: a function or an object of handlers. An
    exported text or number stops the Worker from starting ("Incorrect type for map entry 'NIGHT_HOUR_UTC': the
    provided value is not of type 'function or ExportedHandler'": workerd, 24 Dec 2026), which Node does not mind."""
    kinds = _node("import * as w from './cloudflare/clock/worker.mjs';"
                  "console.log(JSON.stringify(Object.fromEntries(Object.entries(w).map(([k, v]) => [k, typeof v]))))")
    assert kinds.pop("default") == "object"
    assert kinds and set(kinds.values()) == {"function"}, kinds


# ── What a run the clock starts is, to the catch-up and the alerts ────────────

def test_a_clock_run_is_named_so_and_any_other_keeps_the_workflow_name():
    doc = _yaml(CATCHUP)
    expr = doc["run-name"]
    assert f"'{scan.CLOCK_TITLE}'" in expr

    def name(event, clock=None):
        return gha.value(expr, {"github.event_name": event, "inputs.clock": clock, "github.workflow": doc["name"]})

    assert name("workflow_dispatch", "evening") == scan.CLOCK_TITLE
    assert name("workflow_dispatch", "night") == scan.CLOCK_TITLE
    assert name("workflow_dispatch", "none") == doc["name"]     # by hand, or Configuration's button
    assert name("schedule") == doc["name"]


def test_only_the_clocks_evening_calls_hold_back_issues():
    step = next(s for s in _yaml(CATCHUP)["jobs"]["check"]["steps"] if s.get("name") == "Catch up every other file the pages read")
    expr = step["env"]["ESCALATE"]

    def escalates(event, clock="none", page=False, schedule=None):
        return gha.evaluate(expr, {"github.event_name": event, "inputs.clock": clock if event == "workflow_dispatch" else None,
                                   "inputs.page": page if event == "workflow_dispatch" else None,
                                   "github.event.schedule": schedule})

    assert not escalates("workflow_dispatch", "evening")
    assert escalates("workflow_dispatch", "night")
    assert escalates("workflow_dispatch", "none")                # a run by hand, as before
    assert not escalates("workflow_dispatch", "none", page=True)  # Configuration's button, as before
    assert escalates("schedule", schedule="37 20 * * *") and not escalates("schedule", schedule="37 23 * * *")


def test_a_failed_clock_run_alerts_and_the_green_scan_reads_it():
    """The clock asks with the owner's token, so GitHub names the owner; the run name says nobody is watching."""
    cond = _yaml(ALERT)["jobs"]["alert"]["if"]
    assert f"'{scan.CLOCK_TITLE}'" in cond, "the alert and the green scan must read the same title"

    def alerts(title, conclusion="failure", by="Pareshking"):
        p = "github.event.workflow_run."
        return gha.evaluate(cond, {"github.event_name": "workflow_run", p + "event": "workflow_dispatch",
                                   p + "conclusion": conclusion, p + "name": "Price sync catch-up (if the nightly run was missed)",
                                   p + "display_title": title, p + "triggering_actor.login": by})

    assert alerts(scan.CLOCK_TITLE) and alerts(scan.CLOCK_TITLE, "timed_out")
    assert not alerts(scan.CLOCK_TITLE, "success")
    assert not alerts("Price sync catch-up (if the nightly run was missed)")   # by hand: a person is watching
    run = {"event": "workflow_dispatch", "display_title": scan.CLOCK_TITLE, "triggering_actor": {"login": "Pareshking"}}
    assert scan.unattended(run) and scan.clock_started(run)
    assert not scan.unattended({**run, "display_title": "Price sync catch-up (if the nightly run was missed)"})
    assert not scan.clock_started({**run, "event": "push"})


# ── A night the clock did not call ────────────────────────────────────────────

THU = date(2026, 12, 17)


def _ist(day, hh, mm):
    return datetime(day.year, day.month, day.day, hh, mm, tzinfo=INDIA_TZ)


def _run(at, title=None):
    return {"event": "workflow_dispatch", "display_title": title or scan.CLOCK_TITLE,
            "created_at": at.isoformat()}


def test_the_verdict_on_the_clock():
    earlier = _run(_ist(date(2026, 12, 16), 22, 37))
    tonight = _run(_ist(THU, 22, 37))
    by_hand = _run(_ist(THU, 22, 40), title="Price sync catch-up (if the nightly run was missed)")
    after = _ist(THU, 23, 45)
    assert dc.clock_verdict([tonight, earlier], THU, after) == "called"
    assert dc.clock_verdict([by_hand, earlier], THU, after) == "missed"
    assert dc.clock_verdict([by_hand], THU, after) == "not seen"            # not deployed yet: say nothing
    assert dc.clock_verdict([earlier], THU, _ist(THU, 23, 0)) == "cannot tell"   # its call may be on its way
    assert dc.clock_verdict([earlier], None, after) == "cannot tell"
    assert dc.clock_verdict([earlier], date(2026, 11, 1), after) == "cannot tell"   # a Sunday (Muhurat) session
    # The next morning still reads the night before; the call at 00:07 IST counts as much as the one at 22:37.
    assert dc.clock_verdict([_run(_ist(date(2026, 12, 18), 0, 7)), earlier], THU, _ist(date(2026, 12, 18), 8, 0)) == "called"


def _main(monkeypatch, runs, issues, now):
    from src.core import market_time

    writes = []

    def gh(*args, check=True):
        if args[0] == "-X":
            writes.append(args)
            return "{}"
        path = args[0]
        if "screener_catchup.yml/runs?event=workflow_dispatch" in path:
            return json.dumps({"workflow_runs": runs})
        if path.startswith("repos/o/r/issues?"):
            return json.dumps([{"title": t, "number": n} for t, n in issues.items()])
        if "/releases/tags/" in path:
            return "[]"
        return json.dumps({"workflow_runs": []})

    monkeypatch.setattr(dc, "_gh", gh)
    monkeypatch.setattr(market_time, "ist_now", lambda: now)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    dc.main(["--repo", "o/r"])
    return [w for w in writes if any(dc.CLOCK_ISSUE in str(a) for a in w) or any("/issues/7" in str(a) for a in w)]


def test_a_missed_night_opens_one_issue_and_the_next_call_closes_it(monkeypatch):
    after = _ist(THU, 23, 45)
    earlier = _run(_ist(date(2026, 12, 16), 22, 37))
    opened = _main(monkeypatch, [earlier], {}, after)
    assert len(opened) == 1 and opened[0][:3] == ("-X", "POST", "repos/o/r/issues")
    assert f"title={dc.CLOCK_ISSUE}" in opened[0] and "labels[]=scheduled-failure" in opened[0]
    assert "cloudflare/clock/README.md" in next(a for a in opened[0] if a.startswith("body="))
    # Already open: an evening slot says nothing more.
    assert _main(monkeypatch, [earlier], {dc.CLOCK_ISSUE: 7}, after) == []
    closed = _main(monkeypatch, [_run(_ist(THU, 22, 37)), earlier], {dc.CLOCK_ISSUE: 7}, after)
    assert [w[:3] for w in closed] == [("-X", "POST", "repos/o/r/issues/7/comments"), ("-X", "PATCH", "repos/o/r/issues/7")]
    # Never deployed: nothing at all.
    assert _main(monkeypatch, [], {}, after) == []
