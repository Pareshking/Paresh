"""S264 C11-022: the link crawl never visited ?sys=combined, a system the app offers (Configuration), because
v1-full-validation passed no --systems and link_crawl.mjs defaults to the other three. The scheduled (weekly since S310
P7) and manual runs now crawl all four; a PR run keeps three, so the fourth system's ~100 s is not added to every PR."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import yaml

from src.engine.extra_universe import SYSTEMS

ROOT = Path(__file__).resolve().parents[1]


def _crawl_script() -> str:
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(encoding="utf-8"))
    runs = [s.get("run", "") for s in wf["jobs"]["app"]["steps"] if "link_crawl.mjs" in s.get("run", "")]
    assert len(runs) == 1, "the crawl should run in one step"
    return runs[0]


def _parts_on(event: str, schedule: str) -> list[str]:
    """The parts the `app` job is split into on `event`: the scope step's own lines, run in bash."""
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(encoding="utf-8"))
    assert wf["jobs"]["app"]["strategy"]["matrix"] == {"part": "${{ fromJSON(needs.scope.outputs.parts) }}"}
    run = next(s for s in wf["jobs"]["scope"]["steps"] if s.get("id") == "scope")["run"]
    lines = run.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith("PARTS="))
    last = next(i for i, line in enumerate(lines) if i > first and line == "fi")
    script = ("\n".join(lines[first:last + 1] + ['echo "$PARTS"']).replace("${{ github.event_name }}", event)
              .replace("${{ github.event.schedule }}", schedule if event == "schedule" else ""))
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True).stdout
    return json.loads(out.splitlines()[-1])


WEEKLY = "23 23 * * 0"   # Sunday's scheduled slot: the only scheduled run that crawls (S310 P7)


def _systems_on(event: str, schedule: str = WEEKLY) -> list[str]:
    """The --systems the crawl gets on `event`: the step's own lines up to the crawl, run in bash with the event put
    in, and the crawl itself replaced by printing its --systems argument (link_crawl.mjs's default when none).
    [] when the run has no `links` part (a scheduled night other than Sunday's; S315)."""
    if "links" not in _parts_on(event, schedule):
        return []
    lines = _crawl_script().splitlines()
    start = next((i for i, line in enumerate(lines) if "CRAWL_SYSTEMS=" in line), None)
    crawl = next(i for i, line in enumerate(lines) if "link_crawl.mjs" in line)
    body = lines[start:crawl] if start is not None else []
    cmd = lines[crawl]
    body.append(re.sub(r"^\s*node scripts/link_crawl\.mjs", "printf '%s\\n'", cmd))
    script = ("\n".join(body).replace("${{ github.event_name }}", event)
              .replace("${{ github.event.schedule }}", schedule if event == "schedule" else ""))
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True).stdout.split("\n")
    if "http://localhost:8501/" not in out:
        return []
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    default = re.search(r"opt\('systems', '([^']+)'\)", js).group(1)
    return (out[out.index("--systems") + 1] if "--systems" in out else default).split(",")


def test_the_weekly_scheduled_and_manual_runs_crawl_every_system_the_app_offers():
    for event in ("schedule", "workflow_dispatch"):
        assert sorted(_systems_on(event)) == sorted(SYSTEMS), event


def test_the_other_scheduled_nights_do_not_crawl():
    """S310 P7 (audit U13): the crawl was 411 s of the nightly run's 902 s browser step; it is weekly on a schedule."""
    assert _systems_on("schedule", "23 23 * * 1-6") == []
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(encoding="utf-8"))
    crons = sorted(c["cron"] for c in (wf.get(True) or wf.get("on"))["schedule"])
    assert crons == ["23 23 * * 0", "23 23 * * 1-6"]        # one run a night, at the time it always ran
    assert _parts_on("schedule", "23 23 * * 1-6") == ["pages"]
    for event in ("schedule", "workflow_dispatch", "pull_request", "push"):
        assert _parts_on(event, WEEKLY) == ["pages", "links"], event


def test_a_pull_request_or_a_merge_crawls_three_systems():
    for event in ("pull_request", "push"):
        assert _systems_on(event) == ["750", "1000", "nano"], event


def test_the_crawler_names_the_combined_system():
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    assert "['Combined', 'combined']" in js


def test_the_crawl_knows_every_name_a_system_can_carry():
    # "See it in <system> →" links change system on purpose; the crawl reads the system from the link's words. Nano is
    # named after its newest list's rule, so from the 30 Dec 2026 list it reads "Ultra Nano Cap". Rehearsal 1 (15 Dec,
    # the 30 Dec sandbox) found the crawl knew only "> ₹2,000 Cr" and called the link a lost ?sys=: CI would have
    # gone red from the 30 Dec night.
    from src.engine.extra_universe import NANO_TERMS, SYSTEM_NANO, SYSTEM_NAMES
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    table = re.search(r"const SYS_NAMES = (\[.*?\]);\n", js).group(1)
    pairs = dict(re.findall(r"\['([^']+)', (?:'([^']*)'|null)\]", table))
    for key in SYSTEMS:
        names = [t["name"] for t in NANO_TERMS.values()] if key == SYSTEM_NANO else [SYSTEM_NAMES[key]]
        for name in names:
            assert name in pairs, f"link_crawl.mjs does not know {name!r}"
            assert (pairs[name] or "750") == key, f"{name!r} maps to {pairs[name]!r}, not {key!r}"


def test_the_crawl_reads_the_line_a_system_that_has_ended_shows():
    # From 1 Jan 2027 ?sys=combined opens the 750 with systems.retired_line and drops ?sys= by design (S198 (e) D4).
    # Rehearsal 1 (15 Dec 2026) found the nightly crawl calling each Combined link a lost ?sys=: Full Validation would
    # have gone red from the 1 Jan run. The crawl now opens each system first and leaves out one whose page says it
    # has ended; its pattern must match the app's wording, or the crawl goes red again the day the wording changes.
    from src.engine import systems
    from src.engine.extra_universe import SYSTEM_NAMES
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    pattern = re.compile(re.search(r"const ENDED = /(.+)/;\n", js).group(1))
    table = re.search(r"const SYS_NAMES = (\[.*?\]);\n", js).group(1)
    pairs = dict(re.findall(r"\['([^']+)', (?:'([^']*)'|null)\]", table))
    ended = [s for s in SYSTEMS if systems.last_month(s) is not None]
    assert ended, "no system has a last month: the test reads nothing"
    for key in ended:
        m = pattern.search(f"Prices · closes of 31 Dec\n{systems.retired_line(key)}\nParesh Patel")
        assert m, f"link_crawl.mjs does not read {key}'s line: {systems.retired_line(key)!r}"
        assert m.group(1) == SYSTEM_NAMES[key] and pairs.get(m.group(1)) == key
    assert not pattern.search("Combined ended with December 2026; its record stays on Portfolio.")   # not a part line
