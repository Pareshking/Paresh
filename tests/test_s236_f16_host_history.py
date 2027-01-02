"""S236 F16: one Back press per step on paresh.streamlit.app.

Streamlit Cloud's page (the host) answered every query-parameter message from the app with a pushState and
never listened for Back, so a stock link, a header link or a shared stock link opened fresh each took two Back
presses (measured live, 14 Dec 2026). src/ui/host_history.py turns the host's same-path pushes into replaces
and copies the frame's query to the address bar, never ?owner=. The JS tests run the real script in node
against a host page with its own history; they fail on the code before the fix (no bridge: every push adds an
entry, and the address bar keeps the old query).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from streamlit.runtime.state.query_params import QueryParams
from streamlit.testing.v1 import AppTest

from src.ui import host_history

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")
PROBE = str(Path(__file__).parent / "_stock_page_probe_app.py")

# A host page with a real joint history: entries, an index, and a location that follows them.
_HOST = r"""
function makeHost(href) {
  const host = { URL, entries: [href], at: 0 };
  host.location = new URL(href);
  host.history = {
    state: null,
    get length() { return host.entries.length; },
    pushState(s, t, u) { const n = new URL(String(u), host.location.href).href;
      host.entries.splice(host.at + 1); host.entries.push(n); host.at++; host.location = new URL(n); },
    replaceState(s, t, u) { const n = new URL(String(u), host.location.href).href;
      host.entries[host.at] = n; host.location = new URL(n); },
  };
  return host;
}
const timers = [];
globalThis.setTimeout = (f, ms) => { timers.push(f); return timers.length; };
globalThis.clearTimeout = (id) => { timers[id - 1] = null; };
function runTimers() { for (const f of timers.splice(0)) if (f) f(); }
function frame(host, href) { return { top: host, location: new URL(href) }; }
function mount(win) { globalThis.window = win; return bridge(); }
function show(host) { return { href: host.location.href, length: host.history.length }; }
"""


def _run(body: str) -> dict:
    if NODE is None:
        pytest.skip("node is not installed")
    js = host_history.JS.replace("export default function", "const bridge = function", 1)
    done = subprocess.run([NODE, "-e", _HOST + js + "\n" + body], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return json.loads(done.stdout.strip().splitlines()[-1])


@needs_node
def test_a_query_change_on_the_same_page_adds_no_entry():
    """The host's push for SET_QUERY_PARAM (a stock page's ?stock=, a filter, a header link's cleared query)."""
    out = _run("""
      const host = makeHost('https://paresh.streamlit.app/screener');
      mount(frame(host, 'https://paresh.streamlit.app/~/+/screener'));
      host.history.pushState(null, '', '/screener?stock=ABDL');
      console.log(JSON.stringify(show(host)));
    """)
    assert out == {"href": "https://paresh.streamlit.app/screener?stock=ABDL", "length": 1}


@needs_node
def test_a_push_to_another_page_still_pushes_once():
    out = _run("""
      const host = makeHost('https://paresh.streamlit.app/screener');
      mount(frame(host, 'https://paresh.streamlit.app/~/+/screener'));
      mount(frame(host, 'https://paresh.streamlit.app/~/+/screener'));   // a second app document
      host.history.pushState(null, '', '/actions');
      console.log(JSON.stringify(show(host)));
    """)
    # One entry, not two: a new app document replaces the wrapper and calls the host's own pushState.
    assert out == {"href": "https://paresh.streamlit.app/actions", "length": 2}


@needs_node
def test_a_new_page_has_written_its_address_already_and_the_hosts_push_adds_nothing():
    """S433: the host pushes the new question under the page it last knew, while the bar names the new page already."""
    step = """
      const host = makeHost('https://paresh.streamlit.app/screener');
      const win = frame(host, 'https://paresh.streamlit.app/~/+/stock?stock=ABDL');
      %s
      mount(win);
      host.history.replaceState(null, '', '/stock?stock=ABDL');            // the new page's own writing (frame.js, bar)
      host.history.pushState(null, '', '/screener?stock=ABDL');            // SET_QUERY_PARAM, as the host answers it
      const then = show(host);
      host.history.replaceState(null, '', '/stock?stock=ABDL');            // SET_CURRENT_PAGE_NAME
      console.log(JSON.stringify({ then, last: show(host) }));
    """
    out = _run(step % "win.__newlook = { shown: () => '/stock?stock=ABDL' };")
    assert out["then"] == out["last"] == {"href": "https://paresh.streamlit.app/stock?stock=ABDL", "length": 1}
    for old in ("", "win.__newlook = {};", "win.__newlook = { shown: () => null };"):        # a page of today's look, or a frame that has gone: as before
        assert _run(step % old)["then"] == {"href": "https://paresh.streamlit.app/screener?stock=ABDL", "length": 2}


@needs_node
def test_the_address_bar_takes_the_frame_query_after_back():
    """Back from a stock page: the host kept ?stock= on the Dashboard's address, and a refresh reopened it."""
    out = _run("""
      const host = makeHost('https://paresh.streamlit.app/?stock=ABDL');
      mount(frame(host, 'https://paresh.streamlit.app/~/+/'));
      const first = show(host);
      // The host's page-name update can arrive after the bridge ran; the re-checks put the query right.
      host.history.replaceState(null, '', '/?stock=ABDL');
      runTimers();
      console.log(JSON.stringify({ first, then: show(host) }));
    """)
    assert out["first"] == {"href": "https://paresh.streamlit.app/", "length": 1}
    assert out["then"] == {"href": "https://paresh.streamlit.app/", "length": 1}


@needs_node
def test_the_owner_key_never_reaches_the_address_bar():
    """C08-034: ?owner= stays out of the address bar; one the host shows is dropped, the rest is kept."""
    out = _run("""
      const a = makeHost('https://paresh.streamlit.app/config');
      mount(frame(a, 'https://paresh.streamlit.app/~/+/config?owner=SECRET&sys=nano'));
      const b = makeHost('https://paresh.streamlit.app/config?owner=SECRET');
      mount(frame(b, 'https://paresh.streamlit.app/~/+/config?owner=SECRET'));
      console.log(JSON.stringify({ a: show(a), b: show(b) }));
    """)
    assert out["a"] == {"href": "https://paresh.streamlit.app/config?sys=nano", "length": 1}
    assert out["b"] == {"href": "https://paresh.streamlit.app/config", "length": 1}
    assert "SECRET" not in json.dumps(out)


@needs_node
def test_nothing_is_touched_when_the_app_is_the_top_page_or_the_host_is_out_of_reach():
    out = _run("""
      // A local run, or the /~/+/ address: the app is the top page.
      const own = makeHost('http://localhost:8501/screener?stock=ABDL');
      const ownPush = own.history.pushState;
      own.top = own; own.location = new URL('http://localhost:8501/screener?stock=ABDL');
      globalThis.window = own; const r1 = bridge();
      // A host on another origin: reading its location throws.
      const far = { get location() { throw new Error('SecurityError'); }, history: {} };
      const r2 = mount({ top: far, location: new URL('https://x.example/?stock=A') });
      console.log(JSON.stringify({ same: own.history.pushState === ownPush, r1: r1 === undefined,
                                   r2: r2 === undefined, farHistory: Object.keys(far.history).length }));
    """)
    assert out == {"same": True, "r1": True, "r2": True, "farHistory": 0}


@needs_node
def test_the_bridge_stops_its_rechecks_when_it_goes():
    out = _run("""
      const host = makeHost('https://paresh.streamlit.app/');
      const stop = mount(frame(host, 'https://paresh.streamlit.app/~/+/'));
      stop();
      host.history.replaceState(null, '', '/?stock=ABDL');
      runTimers();
      console.log(JSON.stringify(show(host)));
    """)
    assert out == {"href": "https://paresh.streamlit.app/?stock=ABDL", "length": 1}


def test_the_script_only_replaces_and_pushes_only_through_the_hosts_own_push():
    js = host_history.JS
    assert len(re.findall(r"\.pushState\(", js)) == 0          # never pushes by itself
    assert "hostPush.call(h" in js                             # a push to another page is the host's own
    assert js.count("replaceState(") == 3


def test_the_bridge_is_mounted_on_every_page_and_hidden():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert app.index("host_history.mount()") < app.index("_nav.run()")
    css = (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert re.search(r"\.st-key-host_hist\b[^{]*\{\s*display:\s*none", css)
    assert '_component(key="host_hist")' in (ROOT / "src" / "ui" / "host_history.py").read_text(encoding="utf-8")


def test_a_failed_bridge_leaves_the_page_and_logs_once(monkeypatch, caplog):
    class _Boom:
        def component(self, *a, **k):
            raise RuntimeError("no components")

    class _Components:
        v2 = _Boom()

    state: dict = {}
    monkeypatch.setattr(host_history, "_component", None)
    monkeypatch.setattr(host_history.st, "components", _Components())
    monkeypatch.setattr(host_history.st, "session_state", state)
    monkeypatch.setattr(host_history.st.runtime, "exists", lambda: True)
    with caplog.at_level("WARNING"):
        host_history.mount()
        host_history.mount()
    assert len([r for r in caplog.records if "host-history bridge failed" in r.message]) == 1


def _stock_writes(monkeypatch, url_value: str):
    keys: list[str] = []
    real = QueryParams.__setitem__

    def spy(self, key, value):
        keys.append(key)
        return real(self, key, value)

    monkeypatch.setattr(QueryParams, "__setitem__", spy)
    at = AppTest.from_file(PROBE, default_timeout=180)
    at.query_params["stock"] = url_value
    at.run()
    assert not at.exception
    return keys, at


def test_the_stock_page_does_not_write_back_a_symbol_the_url_already_holds(monkeypatch):
    """The write that made Streamlit Cloud's second history entry on a stock link."""
    keys, at = _stock_writes(monkeypatch, "S3")
    assert "stock" not in keys
    assert at.query_params["stock"] == ["S3"] or at.query_params["stock"] == "S3"


def test_the_stock_page_still_writes_back_a_symbol_spelled_differently(monkeypatch):
    keys, at = _stock_writes(monkeypatch, "s3")
    assert keys.count("stock") == 1
    assert at.query_params["stock"] in ("S3", ["S3"])
