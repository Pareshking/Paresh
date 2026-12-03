"""S264 C10-002: scripts/_settle.mjs says a page that never settles is measured as it is and reported. Until
2 Dec 2026 its waits returned nothing and printed nothing at their ceilings, so no caller could know."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

SETTLE = Path(__file__).resolve().parents[1] / "scripts" / "_settle.mjs"


def _run(state: str, sizes: list[str]) -> tuple[dict, str]:
    """Settle a stub page whose app reads `state` and whose frame sizes cycle through `sizes`, with small ceilings."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = f"""
const {{ settle }} = await import({json.dumps(SETTLE.as_uri())});
let i = 0;
const sizes = {json.dumps(sizes)};
const frame = {{
  isDetached: () => false,
  evaluate: async fn => {{
    const src = String(fn);
    if (src.includes('script-state')) return {json.dumps(state)} !== 'notRunning';
    if (src.includes('scrollHeight')) return sizes[i++ % sizes.length];
    return true;
  }},
}};
const page = {{ mainFrame: () => frame, frames: () => [frame], url: () => 'http://stub/page',
  waitForTimeout: ms => new Promise(r => setTimeout(r, ms)) }};
const out = await settle(page, {{ run: {{ maxMs: 300, every: 20 }}, still: {{ maxMs: 300, every: 20 }} }});
console.log(JSON.stringify(out));
"""
    done = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, check=True,
                          timeout=60)
    return json.loads(done.stdout.strip().splitlines()[-1]), done.stderr


def test_a_page_whose_run_never_ends_is_reported_not_settled():
    out, err = _run("running", ["100"])
    assert out["settled"] is False
    assert out["run"]["settled"] is False and out["run"]["waitedMs"] >= 300
    assert "did not finish within 0.3 s" in err and "http://stub/page" in err


def test_a_page_that_keeps_resizing_is_reported_not_settled():
    out, err = _run("notRunning", ["100", "200"])
    assert out["run"]["settled"] is True
    assert out["still"]["settled"] is False
    assert "still changing size after 0.3 s" in err


def test_a_quiet_page_settles_and_prints_nothing():
    out, err = _run("notRunning", ["100"])
    assert out["settled"] is True
    assert err == ""
