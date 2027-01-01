"""A Dashboard chart frame that was drawn taller for a moment gives the height back (1 January 2027).

Streamlit sizes the frame by its document's scrollHeight, which is never less than the frame itself, so it could only grow: after a narrower moment
39 px stayed empty under the book by industry at 412 px (V1 runs 53095073223 and 53097058940), 59 px under the months, 303 px once a phone was turned.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
KIT = (ROOT / "static/dash_charts.js").read_text(encoding="utf-8")


def _run(steps: str) -> list:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    code = re.search(r"^const lower = .*?^\(function\(\)\{ if \(!window\.addEventListener.*?\}\)\(\);$", KIT, re.S | re.M).group(0)
    stub = """
const sent = [], on = {}, box = {drawn: 219, width: 340};
const window = {innerWidth: 340, innerHeight: 219, parent: {postMessage: m => sent.push(m)}, addEventListener: (k, f) => { on[k] = f; }};
const document = {documentElement: {getBoundingClientRect: () => ({height: box.drawn}), get scrollWidth() { return window.innerWidth; }},
  body: {get scrollHeight() { return box.drawn; }}, fonts: {addEventListener: (k, f) => { on[k] = f; }}};
const setTimeout = f => f();
"""
    out = subprocess.run([node, "-e", stub + code + steps + "\nconsole.log(JSON.stringify(sent));"], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_a_wider_frame_tells_the_lower_height():
    assert _run("window.innerWidth = 380; box.drawn = 180; on.resize();") == [{"type": "streamlit:iframe:setSize", "width": 380, "height": 180}]


def test_the_letters_coming_in_do_too():
    assert [m["height"] for m in _run("box.drawn = 197; on.loadingdone();")] == [197]


def test_a_reading_moves_nothing_and_a_full_frame_says_nothing():
    assert _run("box.drawn = 180; on.resize();") == []                      # the same width: the frame's height changed, or a reading
    assert _run("window.innerWidth = 380; on.resize(); on.load();") == []   # the drawing fills it
    assert _run("window.innerWidth = 320; box.drawn = 260; on.resize();") == []          # taller: Streamlit's own script says it


def test_the_message_is_the_one_streamlit_listens_to():
    import streamlit

    js = list((Path(streamlit.__file__).parent / "static/static/js").glob("IFrame.*.js"))
    assert js and any("streamlit:iframe:setSize" in f.read_text(encoding="utf-8") for f in js)
