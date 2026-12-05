"""S264 C11-022: the link crawl never visited ?sys=combined, a system the app offers (Configuration), because
v1-full-validation passed no --systems and link_crawl.mjs defaults to the other three. The nightly and manual runs now
crawl all four; a PR run keeps three, so the fourth system's ~100 s is not added to every PR."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import yaml

from src.engine.extra_universe import SYSTEMS

ROOT = Path(__file__).resolve().parents[1]


def _crawl_script() -> str:
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(encoding="utf-8"))
    runs = [s.get("run", "") for s in wf["jobs"]["validate"]["steps"] if "link_crawl.mjs" in s.get("run", "")]
    assert len(runs) == 1, "the crawl should run in one step"
    return runs[0]


def _systems_on(event: str) -> list[str]:
    """The --systems the crawl gets on `event`: the step's own lines up to the crawl, run in bash with the event put
    in, and the crawl itself replaced by printing its --systems argument (link_crawl.mjs's default when none)."""
    lines = _crawl_script().splitlines()
    start = next((i for i, line in enumerate(lines) if "CRAWL_SYSTEMS=" in line), None)
    crawl = next(i for i, line in enumerate(lines) if "link_crawl.mjs" in line)
    body = lines[start:crawl] if start is not None else []
    cmd = lines[crawl]
    body.append(re.sub(r"^\s*node scripts/link_crawl\.mjs", "printf '%s\\n'", cmd))
    script = "\n".join(body).replace("${{ github.event_name }}", event)
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True).stdout.split("\n")
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    default = re.search(r"opt\('systems', '([^']+)'\)", js).group(1)
    return (out[out.index("--systems") + 1] if "--systems" in out else default).split(",")


def test_the_nightly_and_manual_runs_crawl_every_system_the_app_offers():
    for event in ("schedule", "workflow_dispatch"):
        assert sorted(_systems_on(event)) == sorted(SYSTEMS), event


def test_a_pull_request_or_a_merge_crawls_three_systems():
    for event in ("pull_request", "push"):
        assert _systems_on(event) == ["750", "1000", "nano"], event


def test_the_crawler_names_the_combined_system():
    js = (ROOT / "scripts" / "link_crawl.mjs").read_text(encoding="utf-8")
    assert "['Combined', 'combined']" in js
