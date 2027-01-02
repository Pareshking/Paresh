"""Back on Streamlit's own servers (S433), where an outer page adds a step to the browser's history for each page of ours; and the
words that say why one share's picture is orange and another's is not (S435). The whole walk needs a browser:
scripts/newlook_host.mjs makes the outer page, and the walk is Screener, a share, its own way back, Back, menu, Back three times."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FRAME = (ROOT / "static/newlook/frame.js").read_text(encoding="utf-8")
NODE = shutil.which("node")


def _steps_back(case: str) -> int:
    """How often the page goes back by itself after `case`, a few lines that stand for what the browser tells it."""
    if NODE is None:
        pytest.skip("node is not installed")
    piece = re.search(r"function beyond\(e\) \{.*?\n\}", FRAME, re.S).group(0)
    js = f"""let back=0;const S={{root:{{isConnected:true}}}},history={{back:()=>back++}};{piece}
const outer=i=>beyond({{state:{{idx:i}}}}),inner=()=>{{S.steps=(S.steps??0)+1}};
{case};setTimeout(()=>console.log(JSON.stringify(back)),150)"""
    done = subprocess.run([NODE, "-e", js], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-600:]
    return json.loads(done.stdout)


def test_a_step_that_moved_only_the_outer_page_goes_one_further():
    assert _steps_back("outer(0)") == 1                          # the first Back of a visit: nothing is known of its steps yet
    assert _steps_back("S.idx=3;outer(2)") == 1


def test_a_step_that_moved_our_page_as_well_is_left_alone():
    assert _steps_back("outer(0);inner()") == 0
    assert _steps_back("outer(0);setTimeout(inner,20)") == 0      # ours may be told a moment later


def test_forward_is_left_alone():
    assert _steps_back("S.idx=0;outer(1)") == 0


def test_the_frame_listens_to_the_outer_page_and_counts_its_own_steps():
    assert "o1?.addEventListener('popstate', beyond, o)" in FRAME
    assert re.search(r"function popped\(e\) \{\n\s+if \(S\.telling\) return; S\.steps = ", FRAME)
    host = (ROOT / "scripts/newlook_host.mjs").read_text(encoding="utf-8")
    assert "history.pushState({idx:++idx}" in host and "width:137px;height:46px" in host


def test_the_stock_page_says_why_its_picture_is_orange_or_not():
    page = (ROOT / "static/newlook/pages/stock/page.js").read_text(encoding="utf-8")
    assert "orange, because it is on the paper list. " in page
    assert "no selling line, because it is not on the paper list; a share on it is drawn in orange. " in page
    assert page.count(":why+(w0.on?") == 3                         # the three pictures that have a selling line, or could have one
