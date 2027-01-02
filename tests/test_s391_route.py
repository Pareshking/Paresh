"""S391: a new page whose figures stand ready opens without the site's prices; every other visit goes the way it went before."""
from __future__ import annotations

import ast
import json
import sys
import threading
import types
from pathlib import Path

import pytest
from streamlit.runtime.scriptrunner_utils.exceptions import StopException

from src.core import code_reload, new_look
from src.loaders import screener_cache
from src.newlook import frame, pages, route
from src.newlook.lib import kept, version

ROOT = Path(__file__).resolve().parents[1]


def _look(shown="v1", prices=True, name="market"):
    drawn = []
    return types.SimpleNamespace(page=pages.Page(name, name.title(), prices=prices), shown=shown, draw=lambda **_: drawn.append(name), drawn=drawn)


# ── the branches ──────────────────────────────────────────────────────────────

def _stop():
    raise StopException


@pytest.fixture(autouse=True)
def _in_a_run(monkeypatch, request):
    """st.stop ends a run; outside one it does nothing. The test of the whole app has a real one."""
    if "whole_app" not in request.node.name:
        monkeypatch.setattr(route.st, "stop", _stop)


@pytest.fixture
def rest(monkeypatch):
    done = []
    monkeypatch.setattr(route, "_rest", done.append)
    return done


def test_figures_of_tonights_data_end_the_run(rest):
    look = _look()
    with pytest.raises(StopException):
        route.go(look)
    assert rest == [look]


def test_older_figures_or_none_leave_the_run_to_app_py(rest):
    look = _look(shown="")          # frame.Look: "" when nothing stood ready, and when what stood ready is of an earlier evening
    assert route.go(look) is look and rest == []


def test_a_page_that_says_it_needs_no_prices_never_waits_for_them(rest):
    with pytest.raises(StopException):
        route.go(_look(shown="", prices=False))
    assert len(rest) == 1


def test_a_fault_on_the_short_way_leaves_the_long_one(monkeypatch):
    monkeypatch.setattr(route, "_rest", lambda look: 1 / 0)
    look = _look()
    assert route.go(look) is look


def test_what_stood_ready_decides(monkeypatch):
    """Through frame.begin itself: tonight's figures, last night's, none, and a page's module that fails."""
    sent, held = [], {}
    monkeypatch.setattr(frame, "_send", lambda kind, data: sent.append(kind))
    monkeypatch.setattr(frame, "_GOOD", {})
    monkeypatch.setattr(frame.st, "session_state", {})
    monkeypatch.setattr(frame.st, "query_params", types.SimpleNamespace(get=lambda k, d=None: d, to_dict=dict))
    monkeypatch.setattr(pages, "asked", lambda: "market")
    monkeypatch.setattr(frame.Look, "_module", lambda self: types.SimpleNamespace(kept=lambda: held["now"]()))
    monkeypatch.setattr(route, "_rest", lambda look: None)
    held["now"] = lambda: ({"as_of": "2026-12-31"}, True)
    with pytest.raises(StopException):
        frame.begin()
    assert sent == ["frame", "early"]           # the reader has his page before the run ends
    for way in (lambda: ({"as_of": "2026-12-30"}, False), lambda: None, lambda: 1 / 0):
        held["now"] = way
        assert frame.begin().page.name == "market"


def test_the_switch_lets_the_end_of_the_run_through(monkeypatch):
    """new_look.begin turns every fault into today's page; the end of a run is none."""
    def ends(mark=""):
        raise StopException
    monkeypatch.setenv(new_look.NAME, "on")
    monkeypatch.setattr(new_look, "_secret", lambda name: "")
    monkeypatch.setattr(frame, "begin", ends)
    with pytest.raises(StopException):
        new_look.begin(lambda: False)


def test_todays_form_and_a_page_not_built_never_come_here(monkeypatch):
    monkeypatch.setattr(route, "go", lambda look: pytest.fail("the route was asked"))
    monkeypatch.setattr(frame.st, "session_state", {})
    for asked, look in (("market", "today"), ("configuration", "today"), ("no-such-page", "")):
        monkeypatch.setattr(pages, "asked", lambda asked=asked: asked)
        monkeypatch.setattr(frame.st, "query_params", {"look": look})
        assert frame.begin() is None


# ── tonight's data ────────────────────────────────────────────────────────────

@pytest.fixture
def page(monkeypatch, tmp_path):
    """A page's kept figures over data whose version the test sets."""
    monkeypatch.setattr(code_reload, "PERSISTENT", {})
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    now = {"v": "30 December"}
    k = kept.Kept("a_page_of_this_test", lambda: now["v"])
    k.now = now
    return k


def test_a_new_evening_while_a_page_is_open(page):
    """The next visit finds last night's figures under their date and makes tonight's; the one after it opens at once."""
    page.figures(lambda: {"as_of": "2026-12-30"})
    assert page.ready() == ({"as_of": "2026-12-30"}, True)
    page.now["v"] = "31 December"
    assert page.ready() == ({"as_of": "2026-12-30"}, False)
    page.figures(lambda: {"as_of": "2026-12-31"})
    assert page.ready() == ({"as_of": "2026-12-31"}, True)


def test_a_reader_whose_figures_are_ready_waits_for_nobody(page):
    """Two at once: while one reader's run makes the new figures, another is answered at once, with the last ones and their date."""
    page.figures(lambda: {"as_of": "2026-12-30"})
    page.now["v"] = "31 December"
    begun, go_on = threading.Event(), threading.Event()

    def slow():
        begun.set()
        assert go_on.wait(10)
        return {"as_of": "2026-12-31"}
    maker = threading.Thread(target=page.figures, args=(slow,))
    maker.start()
    assert begun.wait(10) and page.ready() == ({"as_of": "2026-12-30"}, False)
    go_on.set()
    maker.join(10)
    assert page.ready()[1]


def test_the_stores_revision_is_asked_for_without_the_store(monkeypatch):
    from r2.consumers import r2_streamlit
    monkeypatch.setattr(r2_streamlit, "enabled", lambda: True)
    monkeypatch.setattr(r2_streamlit, "configuration_key", lambda: "a key")
    monkeypatch.setattr(screener_cache, "_current_pin", lambda key: types.SimpleNamespace(dataset="d", as_of="2026-12-31", revision_sha256="abc"))
    monkeypatch.setattr(screener_cache, "_read_revision", lambda *a: "the store")
    assert screener_cache.revision() == screener_cache.configured()[1] == "abc"
    monkeypatch.setattr(screener_cache, "_read_revision", lambda *a: pytest.fail("the store was read"))
    assert version.of("a_page", ()) == version.of("a_page", ())
    monkeypatch.setattr(r2_streamlit, "enabled", lambda: False)
    monkeypatch.setattr(screener_cache, "configured", lambda: ("the store", "from its content"))
    assert screener_cache.revision() == "from its content"


def test_the_owner_alone_gets_his_part_of_data_and_gets_it_at_once(monkeypatch):
    from src.newlook.figures import data
    from src.ui.views import config_view
    held = {"as_of": "2026-12-30", "D": {"files": []}}
    monkeypatch.setattr(data.pieces, "ready", lambda k: (held, True))
    monkeypatch.setattr(data.pieces, "figures", lambda k, make, *rest: held)
    monkeypatch.setattr(data, "owners", lambda: "his part")
    for owner in (False, True):
        monkeypatch.setattr(config_view, "owner_mode", lambda owner=owner: owner)
        early, now = data.kept()
        assert now and early == data.figures(None) and early["D"].get("own") == ("his part" if owner else None) and ("_own" in early) == owner
    assert held["D"] == {"files": []}           # what is kept for everybody stays without it
    monkeypatch.setattr(data.pieces, "ready", lambda k: None)
    assert data.kept() is None


# ── the same site ─────────────────────────────────────────────────────────────

def test_the_router_is_app_pys_own():
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    said = {t.id: n.value for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if getattr(t, "id", "") in ("_PAGES", "_MOVED")}
    ours = []
    for call in said["_PAGES"].elts:
        k = {w.arg: ast.literal_eval(w.value) for w in call.keywords}
        ours.append((k.get("url_path", ""), k["title"]))
        assert ("url_path" not in k) == bool(k.get("default"))
    assert tuple(ours) == route.PAGES and tuple(ast.literal_eval(said["_MOVED"]).items()) == route.MOVED


def test_the_whole_app_opens_a_ready_page_without_its_prices(monkeypatch):
    """app.py itself, the switch on: the page's name, the start's timings, and not one of its loaders."""
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv(new_look.NAME, "on")
    monkeypatch.setattr(code_reload, "reload_if_changed", lambda: [])
    from src.newlook.figures import dashboard
    monkeypatch.setattr(dashboard, "kept", lambda: ({"as_of": "2026-12-31"}, True))
    lines = []

    def watch(f, event, arg):
        if f.f_code.co_filename == str(ROOT / "app.py"):
            lines.append(f.f_code.co_name)
    threading.setprofile(watch)
    try:
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
        at.run()
    finally:
        threading.setprofile(None)
    assert not at.exception and not at.error
    assert "load_all_data" not in lines and lines
    told = [e.proto.body for e in at.main if e.type == "html" and "umiya-startup-metrics" in e.proto.body]
    assert not at.markdown          # each page would fetch the whole Markdown reader for it
    assert len(told) == 1 and json.loads(told[0].split(">", 1)[1].rsplit("<", 1)[0])["facts"]["script_outcome"] == "ok"
    assert sys.modules["src.newlook.figures.dashboard"] is dashboard
