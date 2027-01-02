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


# The browser's history in small: the outer page's entries, which outlive a reload of the frame, and the frame's own one, which does not
_BROWSER = r"""
const wait = ms => new Promise(f => setTimeout(f, ms));
globalThis.PopStateEvent = class {constructor(t, o) {this.state = o.state}};
function page(href, state) {
  const w = {entries: [[href, state]], at: 0, hears: [], History: function () {}};
  const url = () => new URL(w.entries[w.at][0], 'https://x.app'), go = (u, s, add) => {if (add) {w.entries.splice(w.at + 1); w.entries.push(['', null]); w.at++} w.entries[w.at] = [new URL(u, url()).pathname + new URL(u, url()).search + new URL(u, url()).hash, s]};
  w.location = {get pathname() {return url().pathname}, get search() {return url().search}, get hash() {return url().hash}, get href() {return url().href}};
  w.history = {get state() {return w.entries[w.at][1]}, backs: 0, back() {this.backs++; if (w.at) {w.at--; w.hears.forEach(f => f({state: w.history.state}))}}};
  w.History.prototype.pushState = (s, t, u) => go(u, s, true); w.History.prototype.replaceState = (s, t, u) => go(u ?? url().href, s, false);
  w.history.pushState = w.History.prototype.pushState; w.history.replaceState = w.History.prototype.replaceState; return w;
}
let top_, S; const outer = () => top_, heard = [];
function frame(href) {const w = page(href, null); globalThis.window = w; globalThis.History = w.History; globalThis.history = w.history; globalThis.location = w.location; S = {root: {isConnected: true}, steps: 0};
  w.dispatchEvent = globalThis.dispatchEvent = e => {S.steps++; heard.push([location.pathname + location.search, e.state])}; w.__newlook = {shown: () => shown()}; top_.hears = [moved]; steps(top_)}
const here = () => new URL(location.href), all = () => top_.entries.map(e => e[0]);
"""


def _walk(case: str):
    if NODE is None:
        pytest.skip("node is not installed")
    piece = re.search(r"const shown = .*?(?=/\* where the reader stands, kept with the address)", FRAME, re.S).group(0)
    done = subprocess.run([NODE, "--input-type=module", "-e", _BROWSER + piece + case], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-900:]
    return json.loads(done.stdout)


_TWO_STEPS = """top_ = page('/screener', {idx: 0}); frame('/~/+/screener'); history.replaceState({y: 700}, ''); history.pushState({from: 'screener'}, '', '/~/+/stock?stock=X');
history.replaceState({from: 'screener', y: 90}, ''); history.pushState({from: 'stock'}, '', '/~/+/market');"""


def test_each_step_is_one_step_of_the_outer_page_with_its_address():
    out = _walk(_TWO_STEPS + "console.log(JSON.stringify({all: all(), idx: top_.entries.map(e => e[1].idx), frame: window.entries.length}))")
    assert out == {"all": ["/screener", "/stock?stock=X", "/market"], "idx": [0, 1, 2], "frame": 1}


def test_back_brings_the_page_before_with_what_was_kept_with_it():
    out = _walk(_TWO_STEPS + "history.back(); history.back(); console.log(JSON.stringify({heard, backs: top_.history.backs, at: location.pathname}))")
    assert out == {"heard": [["/~/+/stock?stock=X", {"from": "screener", "y": 90}], ["/~/+/screener", {"y": 700}]], "backs": 2, "at": "/~/+/screener"}


def test_after_a_reload_back_still_knows_the_steps_before():
    """The frame is made anew and its own history is gone: on a phone every page that lay in the background is reloaded."""
    out = _walk(_TWO_STEPS + "history.replaceState({from: 'stock', y: 40}, ''); frame('/~/+/market'); const first = history.state; history.back(); console.log(JSON.stringify({first, heard}))")
    assert out == {"first": {"from": "stock", "y": 40}, "heard": [["/~/+/stock?stock=X", {"from": "screener", "y": 90}]]}


def test_a_note_the_outer_page_wiped_at_the_reload_is_read_from_this_tab():
    """The app names its page to the outer page before the frame's script runs, and the answer writes the step anew without our note: after Back and a reload
    the reader stood at the top of a page with nothing opened (2 January 2027)."""
    wiped = ("globalThis.sessionStorage = {k: {}, getItem(k) {return this.k[k] ?? null}, setItem(k, v) {this.k[k] = v}};" + _TWO_STEPS + "history.back(); history.replaceState({y: 95, view: {'pick by': 'y'}}, '');"
             "top_.History.prototype.replaceState({idx: 1}, '', '/stock?stock=X'); top_.performance = {getEntriesByType: () => [{type: HOW}]}; frame('/~/+/stock?stock=X'); console.log(JSON.stringify(history.state))")
    assert _walk(wiped.replace("HOW", "'reload'")) == {"y": 95, "view": {"pick by": "y"}}
    assert _walk(wiped.replace("HOW", "'navigate'")) is None                # the same address typed anew is a new visit


def _address(case: str):
    """What stands in the address of the switches that are seen (frame.js, named, asked, bare)."""
    if NODE is None:
        pytest.skip("node is not installed")
    piece = re.search(r"const asked = .*?\n}\n", FRAME, re.S).group(0)
    done = subprocess.run([NODE, "--input-type=module", "-e", "const S = {plain: [['pick q', 'q'], ['from pick', 'pick']]}; let at, history = {}; const here = () => new URL(at);" + piece + case], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-900:]
    return json.loads(done.stdout)


def test_the_switches_one_sees_stand_in_the_address_and_nothing_else():
    out = _address("""at = 'https://x.app/sectors?list=small#map'; const a = named({'pick q': 'most', 'fold months': true}).href; at = a; const again = named({'pick q': 'most'}), got = asked(), b = named({}).href;
      history.state = {list: 'tm'}; at = 'https://x.app/'; const first = named({'pick q': 'did'}).href;
      console.log(JSON.stringify({first, a, again, got, b, same: bare('?list=small&q=most') === bare('?list=small'), other: bare('?list=small&q=most') === bare('?q=most')}))""")
    assert out.pop("first") == "https://x.app/?q=did&list=total"           # who gets the link may have another list kept in his browser
    assert out == {"a": "https://x.app/sectors?list=small&q=most#map", "again": None, "got": {"pick q": "most"}, "b": "https://x.app/sectors?list=small#map", "same": True, "other": False}


def test_another_page_opened_in_the_frame_does_not_take_over_what_belonged_to_the_last_one():
    assert _walk(_TWO_STEPS + "frame('/~/+/guide'); console.log(JSON.stringify({s: history.state}))") == {"s": None}


def test_what_the_outer_page_writes_itself_keeps_our_address_and_our_notes():
    out = _walk(_TWO_STEPS + "top_.history.replaceState({key: 'k', idx: 3}, '', '/screener'); const [u, s] = top_.entries[2]; console.log(JSON.stringify({u, s, n: all().length}))")
    assert out == {"u": "/market", "s": {"key": "k", "idx": 3, "nl": {"u": "/market", "s": {"from": "stock"}}}, "n": 3}


def test_an_empty_step_from_before_is_passed_over():
    out = _walk("""top_ = page('/market', {idx: 0}); top_.History.prototype.pushState({idx: 1}, '', '/market'); frame('/~/+/market');
top_.history.back(); await wait(120); console.log(JSON.stringify({backs: top_.history.backs, heard}))""")
    assert out == {"backs": 2, "heard": []}


def test_a_page_of_todays_look_finds_the_outer_page_as_it_was():
    out = _walk(_TWO_STEPS + "delete window.__newlook; top_.history.replaceState({idx: 2}, '', '/config'); console.log(JSON.stringify(top_.entries[2]))")
    assert out == ["/config", {"idx": 2}]
    assert "for (const k of ['pushState', 'replaceState', 'back']) delete history[k]; try {delete top.history.replaceState} catch {}" in FRAME


def test_the_frame_hears_the_outer_page_and_counts_its_own_steps():
    assert "if (o1) steps(o1);" in FRAME and "o1?.addEventListener('popstate', moved, o)" in FRAME
    assert re.search(r"function popped\(e\) \{\n\s+if \(S\.telling\) return; S\.steps = ", FRAME)
    assert "shown: () => outer() && shown()" in FRAME


def test_the_small_outer_page_keeps_the_rules_of_the_real_one():
    """Without these the walk was green while Back did nothing on the real host: its push names the page it last knew, and its frame may not move it."""
    host = (ROOT / "scripts/newlook_host.mjs").read_text(encoding="utf-8")
    assert "width:137px;height:46px" in host
    assert "if(m.type==='SET_QUERY_PARAM')go({search:m.queryParams})" in host and "history.pushState({idx:++idx},'',u)" in host
    assert "go({path:'/'+m.currentPageName},true)" in host
    sandbox = re.search(r'<iframe sandbox="([^"]*)"', host).group(1).split()
    assert "allow-same-origin" in sandbox and not [x for x in sandbox if "navigation" in x]


def test_the_stock_page_says_why_its_picture_is_orange_or_not():
    page = (ROOT / "static/newlook/pages/stock/page.js").read_text(encoding="utf-8")
    assert "orange, because it is in the paper portfolio. " in page
    assert "no selling line, because it is not in the paper portfolio; a share in it is drawn in orange. " in page
    assert page.count(":why+(w0.on?") == 3                         # the three pictures that have a selling line, or could have one
