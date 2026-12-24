"""Production QA must not pass when the browser shows the site broken (S264).

C12-001: page errors, console errors, 5xx and 404 responses and a missing
Streamlit websocket were collected and printed, and none of them ever failed a
run. C12-002: the ticker-click probe failed only when the stock page opened but
the address bar did not follow. C10-004: a menu that would not open was read as
every page reachable, and the reason was printed nowhere.

The noise every live run shows (the 100 Production QA runs on main from
45213434807, 23 Nov, to 46887773189, 2 Dec 2026) must still pass: LIVE_EVENTS.
"""
import contextlib
import importlib.util
import json
import pathlib
import sys
import types

import pytest

_ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("production_qa", _ROOT / "scripts" / "production_qa.py")
qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa)

APP = "https://paresh.streamlit.app"
ECHO = "Failed to load resource: the server responded with a status of {} ()"

# Every error response the live runs show, each echoed on the console (the echo
# carries the URL only in its location).
LIVE_RESPONSES = [
    (404, "https://cdn.heapanalytics.com/js/heap-.js"),
    (404, "https://sdk.us.heap-api.com/js/heap-.js"),
    (404, f"{APP}/api/v2/user/details"),
    (403, f"{APP}/api/v1/app/event/open"),
    (404, f"{APP}/~/+/screener/_stcore/health"),
    (404, f"{APP}/~/+/screener/_stcore/host-config"),
    (404, f"{APP}/~/+/configuration/_stcore/health"),
    (404, f"{APP}/~/+/configuration/_stcore/host-config"),
]
LIVE_CONSOLE = [(ECHO.format(s), u) for s, u in LIVE_RESPONSES]


def _judge(responses=(), console=(), page_errors=(), ws=True, ready=True, base=None):
    return qa.judge_browser_signals(list(responses), list(console), list(page_errors), ws, ready,
                                    base=base)


# ── C12-001: the judgement itself ───────────────────────────────────────────


def test_every_error_the_live_runs_show_is_known_noise():
    failures, summary = _judge(LIVE_RESPONSES, LIVE_CONSOLE)
    assert failures == []
    assert summary["warnings"] == []
    assert sum(summary["known_noise"].values()) == len(LIVE_RESPONSES)


def test_a_page_error_in_the_app_fails_as_application():
    failures, _ = _judge(page_errors=[("TypeError: x is undefined", f"{APP}/~/+/static/js/index.js")])
    assert [f["kind"] for f in failures] == ["APPLICATION"]
    assert "TypeError" in failures[0]["detail"]


def test_a_page_error_with_no_source_is_the_apps():
    failures, _ = _judge(page_errors=[("Error: boom", "")])
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_a_5xx_on_the_apps_mount_fails_as_application():
    failures, _ = _judge(responses=[(503, f"{APP}/~/+/_stcore/host-config")])
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_a_5xx_from_streamlit_clouds_wrapper_fails_as_infrastructure():
    failures, _ = _judge(responses=[(502, f"{APP}/api/v2/app/status")])
    assert [f["kind"] for f in failures] == ["INFRASTRUCTURE"]


def test_a_missing_file_on_the_mount_or_the_charts_cdn_is_the_apps():
    failures, _ = _judge(responses=[
        (404, f"{APP}/~/+/app/static/logo.png"),
        (404, "https://cdn.jsdelivr.net/npm/lightweight-charts@9.9.9/dist/x.js")])
    assert sorted(f["kind"] for f in failures) == ["APPLICATION", "APPLICATION"]


def test_a_console_error_from_a_component_frame_is_the_apps():
    failures, _ = _judge(console=[("Uncaught chart error", "about:srcdoc")])
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_the_allow_list_does_not_cover_the_mounts_own_health_check():
    """The page-path 404s are noise; the mount's own health answering 404 is not."""
    failures, _ = _judge(responses=[(404, f"{APP}/~/+/_stcore/health")])
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_new_third_party_noise_warns_without_failing():
    failures, summary = _judge(
        responses=[(500, "https://qjmnz4vd2y07.statuspage.io/embed/frame"),
                   (404, f"{APP}/api/v3/something-new")],
        console=[("heap broke", "https://cdn.heapanalytics.com/js/heap-2.js")])
    assert failures == []
    assert len(summary["warnings"]) == 3


def test_a_rendered_app_without_its_websocket_is_a_harness_failure():
    failures, _ = _judge(ws=False, ready=True)
    assert [f["kind"] for f in failures] == ["QA"]
    assert _judge(ws=False, ready=False)[0] == []


def test_run_locally_the_whole_host_is_the_app():
    base = "http://localhost:8599/"
    failures, _ = _judge(responses=[(404, "http://localhost:8599/screener/_stcore/health"),
                                    (404, "http://localhost:8599/static/js/gone.js")], base=base)
    assert [f["kind"] for f in failures] == ["APPLICATION"]
    assert "gone.js" in failures[0]["detail"]


# ── C12-002: the ticker click ───────────────────────────────────────────────

# The click as the live probe recorded it on run 46887773189 (and 96 of the 100
# runs): the URL moved, the stock page was not yet drawn.
LIVE_CLICK = {"symbol": "SHREEJISPG", "from": f"{APP}/screener",
              "to": f"{APP}/screener?stock=SHREEJISPG", "seconds": 1.4, "state": "ready",
              "reached_stock_page": False}
LINK = {"selector": "a[data-stock]", "frame_url": "about:srcdoc"}
GOOD_LINK = {"link_found": LINK, "click": {**LIVE_CLICK, "reached_stock_page": True}}


def test_no_ticker_link_is_the_harnesss_failure():
    failures = qa.judge_stock_link({"click": {"error": "no ticker link found"}})
    assert [f["kind"] for f in failures] == ["QA"]


def test_a_click_that_raised_fails_as_application():
    failures = qa.judge_stock_link({"link_found": LINK, "click": {"error": "TimeoutError: x"}})
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_a_click_that_never_reached_the_stock_page_fails_as_application():
    failures = qa.judge_stock_link({"link_found": LINK, "click": LIVE_CLICK})
    assert [f["kind"] for f in failures] == ["APPLICATION"]


def test_a_stock_page_the_address_bar_did_not_follow_still_fails():
    click = {**LIVE_CLICK, "reached_stock_page": True, "to": f"{APP}/screener"}
    assert [f["kind"] for f in qa.judge_stock_link({"link_found": LINK, "click": click})] == [
        "APPLICATION"]


def test_a_good_click_passes():
    assert qa.judge_stock_link(GOOD_LINK) == []


class _Count:
    def __init__(self, n):
        self._n = n

    def count(self):
        return self._n


class _Text(_Count):
    def __init__(self, text):
        super().__init__(1)
        self._text = text

    def inner_text(self, timeout=None):
        return self._text


class _StockApp:
    """A Screener whose ticker click moves the address bar at once and draws the
    stock page `draw_after` waits later, as the click reloads the app's frame."""

    def __init__(self, draw_after=3):
        self.url = f"{APP}/screener"
        self.clicked, self.waits, self.draw_after = False, 0, draw_after
        self.frames = [self]
        self.main_frame = self

    def wait_for_timeout(self, ms):
        self.waits += 1

    def locator(self, sel):
        if sel == "body":
            drawn = self.clicked and self.waits >= self.draw_after
            return _Text("← Back to screener\nSHREEJISPG" if drawn else "Screener\nUniverse: 750")
        return _Count(1 if ("stApp" in sel or "stPageLink" in sel) else 0)


class _Ticker:
    def __init__(self, app):
        self.app = app

    def get_attribute(self, name):
        return "SHREEJISPG" if name == "data-stock" else None

    def scroll_into_view_if_needed(self, timeout=None):
        pass

    def click(self, timeout=None):
        self.app.clicked = True
        self.app.url = f"{APP}/screener?stock=SHREEJISPG"


def test_a_ticker_click_waits_for_the_stock_page_not_the_address_bar():
    """Every live run stopped when the URL moved and read the old page."""
    app = _StockApp(draw_after=3)
    click = qa._click_ticker(app, _Ticker(app), {})["click"]
    assert click["reached_stock_page"] is True
    assert "stock=SHREEJISPG" in click["to"]


# ── S236 F16: one Back press after the ticker click ─────────────────────────


class _BackApp(_StockApp):
    """The same click, then Back: with streamlit.app's dead entry (before S236 F16) the frame stays on the stock
    page; with src/ui/host_history.py it goes back to the Screener and the address bar loses ?stock=."""

    def __init__(self, back_works=True):
        super().__init__(draw_after=0)
        self.back_works = back_works

    def evaluate(self, script):
        if "history.back" in script and self.back_works:
            self.clicked = False
            self.url = f"{APP}/screener"


def test_one_back_after_a_ticker_click_leaves_the_stock_page():
    app = _BackApp(back_works=True)
    out = qa._click_ticker(app, _Ticker(app), {})
    assert out["click"]["reached_stock_page"] is True
    assert out["back"]["left_stock_page"] is True and "stock=" not in out["back"]["to"]
    assert qa.judge_stock_link({"link_found": LINK, **out}) == []


def test_a_back_that_lands_on_a_dead_entry_fails_as_application(monkeypatch):
    monkeypatch.setattr(qa, "BACK_WAIT_S", 0.2)
    app = _BackApp(back_works=False)
    out = qa._click_ticker(app, _Ticker(app), {})
    assert out["back"]["left_stock_page"] is False
    failures = qa.judge_stock_link({"link_found": LINK, **out})
    assert [f["kind"] for f in failures] == ["APPLICATION"] and "S236 F16" in failures[0]["detail"]


def test_back_judgements():
    good = {"link_found": LINK, "click": GOOD_LINK["click"]}
    stale = {**good, "back": {"left_stock_page": True, "to": f"{APP}/?stock=SHREEJISPG"}}
    assert [f["kind"] for f in qa.judge_stock_link(stale)] == ["APPLICATION"]
    raised = {**good, "back": {"error": "TimeoutError: x"}}
    assert [f["kind"] for f in qa.judge_stock_link(raised)] == ["QA"]
    assert qa.judge_stock_link({**good, "back": {"left_stock_page": True, "to": f"{APP}/screener"}}) == []


# ── C10-004: a menu that did not open ───────────────────────────────────────


def test_a_menu_that_did_not_open_fails_with_its_reason():
    failures, line = qa.judge_reachability(
        "mobile_375x812", [qa.MENU_DID_NOT_OPEN], ["click 1: menu not open after 5s"])
    assert [f["kind"] for f in failures] == ["APPLICATION"]
    assert "menu not open after 5s" in failures[0]["detail"] and "menu not open" in line


def test_reachability_ok_is_still_ok():
    assert qa.judge_reachability("mobile_375x812", [], []) == ([], "ok")


# ── End to end: main() with a stand-in browser ─────────────────────────────


def _console(text, url):
    return types.SimpleNamespace(type="error", text=text, location={"url": url})


class _PageError(Exception):
    def __init__(self, message, stack):
        super().__init__(message)
        self.message, self.stack = message, stack


WS = ("websocket", types.SimpleNamespace(url="wss://paresh.streamlit.app/~/+/_stcore/stream"))
LIVE_EVENTS = [WS] + [
    ev for (s, u), (t, _) in zip(LIVE_RESPONSES, LIVE_CONSOLE)
    for ev in (("response", types.SimpleNamespace(status=s, url=u)), ("console", _console(t, u)))]


FIRST_LOAD_MARKS = {"app_s": 4.1, "menu_s": 5.0, "drawn_s": 6.9}   # one live visit, 18 Dec 2026


class _Page:
    def __init__(self, events):
        self._events, self._handlers = events, {}
        self.url, self.frames = "about:blank", []
        self.init_scripts, self.scripts_at_first_visit = [], None

    def on(self, name, fn):
        self._handlers.setdefault(name, []).append(fn)

    def add_init_script(self, script):
        self.init_scripts.append(script)

    def goto(self, url, **_):
        if self.scripts_at_first_visit is None:
            self.scripts_at_first_visit = list(self.init_scripts)
        self.url = url
        for name, payload in self._events:
            for fn in self._handlers.get(name, []):
                fn(payload)

    def content(self):
        return ""

    def screenshot(self, **_):
        pass


def _run_main(monkeypatch, tmp_path, events, stock_link=GOOD_LINK, **overrides):
    page = _Page(events)
    ctx = types.SimpleNamespace(new_page=lambda: page, close=lambda: None)
    browser = types.SimpleNamespace(new_context=lambda **_: ctx, close=lambda: None)

    @contextlib.contextmanager
    def sync_playwright():
        yield types.SimpleNamespace(chromium=types.SimpleNamespace(launch=lambda **_: browser))

    api = types.ModuleType("playwright.sync_api")
    api.sync_playwright = sync_playwright
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", api)
    for name, value in {
        "URL": f"{APP}/", "OUT": tmp_path, "EXPECTED_SHA": "", "VIEWPORTS": {}, "SOURCE_WAIT_S": 0,
        "http_probe": lambda: {"app": {"status": 200}},
        "read_state": lambda p: {"state": "ready", "frames": []},
        "app_frame": lambda p: None, "audit_nav_styling": lambda f: {},
        "audit_stock_link_navigation": lambda p: stock_link,
        "audit_deep_links": lambda p: {"mounted_query": {"reached_stock_page": True}},
        "measure_page_loads": lambda b, base: {}, "read_previous_times": lambda *a, **k: None,
        "write_page_times": lambda now, *a, **k: {},
        "time_to_idle": lambda *a, **k: 6.9,
        # The browser stamps exist only if main installed them before its first visit.
        "read_first_load_marks": lambda p, started_epoch: (
            dict(FIRST_LOAD_MARKS) if qa.FIRST_LOAD_MARKS_JS in (p.scripts_at_first_visit or []) else {}),
        **overrides,
    }.items():
        monkeypatch.setattr(qa, name, value)
    try:
        qa.main()
        code = 0
    except SystemExit as exc:
        code = exc.code
    return code, json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))


def test_main_passes_on_what_the_live_site_shows(monkeypatch, tmp_path):
    code, report = _run_main(monkeypatch, tmp_path, LIVE_EVENTS)
    assert (code, report["failures"]) == (0, [])


def test_main_prints_how_the_price_frames_were_resolved(monkeypatch, tmp_path, capsys):
    """S304 A's reading comes from the page's telemetry, so no hand probe is needed to know it."""
    facts = {"resolved_prices_disk": "hit", "resolved_prices_s": 0.41, "daily_history_published": "hit"}
    sha = "08ef8a1b4d2aff2e551ef2ac6dde5dd06ba6c1f3"
    code, report = _run_main(
        monkeypatch, tmp_path, LIVE_EVENTS, EXPECTED_SHA=sha,
        read_revision=lambda p, wait_s=0: (sha, ""), wait_for_deploy=lambda p, served, why, *a: (served, why),
        read_telemetry=lambda p: {"loaded_revision": sha, "facts": facts})
    assert code == 0
    assert {k: report[k] for k in facts} == facts
    out = capsys.readouterr().out
    assert "price frames          : hit in 0.41s (first visit after the last cache drop)" in out
    assert "daily history         : hit" in out


def test_main_says_nothing_of_price_frames_an_older_app_does_not_report(monkeypatch, tmp_path, capsys):
    code, report = _run_main(monkeypatch, tmp_path, LIVE_EVENTS)
    assert code == 0 and "resolved_prices_disk" not in report
    assert "price frames" not in capsys.readouterr().out


def test_main_times_the_first_visit_with_stamps_installed_before_it(monkeypatch, tmp_path, capsys):
    code, report = _run_main(monkeypatch, tmp_path, LIVE_EVENTS)
    assert code == 0
    assert report["first_load"] == FIRST_LOAD_MARKS
    assert report["first_page_drawn_s"] == 6.9
    assert "first load            : menu 5.0s, page drawn 6.9s" in capsys.readouterr().out


@pytest.mark.parametrize("extra, stock_link, kind", [
    ([("pageerror", _PageError("TypeError: x is undefined",
                               f"TypeError\n    at f ({APP}/~/+/static/js/index.js:1:200)"))],
     GOOD_LINK, "APPLICATION"),
    ([("response", types.SimpleNamespace(status=503, url=f"{APP}/~/+/_stcore/host-config"))],
     GOOD_LINK, "APPLICATION"),
    ([], {"click": {"error": "no ticker link found"}}, "QA"),
    ([], {"link_found": LINK, "click": LIVE_CLICK}, "APPLICATION"),
    ([], {"link_found": LINK, "click": {"error": "TimeoutError: x"}}, "APPLICATION"),
])
def test_main_fails_on_a_broken_site(monkeypatch, tmp_path, extra, stock_link, kind):
    code, report = _run_main(monkeypatch, tmp_path, LIVE_EVENTS + extra, stock_link)
    assert code == 1
    assert [f["kind"] for f in report["failures"]] == [kind]


def test_main_fails_when_the_browser_saw_no_websocket(monkeypatch, tmp_path):
    code, report = _run_main(monkeypatch, tmp_path, [e for e in LIVE_EVENTS if e is not WS])
    assert code == 1
    assert [f["kind"] for f in report["failures"]] == ["QA"]


# ── S309 (U13-02): each timed page is read for errors once its run has ended ─────────────────────────────────────

class _Frame:
    def __init__(self, body: str, exceptions: int = 0):
        self.body, self.exceptions = body, exceptions

    def locator(self, sel):
        if sel == "body":
            return types.SimpleNamespace(inner_text=lambda timeout=None: self.body)
        return types.SimpleNamespace(count=lambda: self.exceptions if "stException" in sel else 0)


def _timed_pages(monkeypatch, frames: dict, read=None):
    """measure_page_loads over fake pages: `frames` maps a page's path to the frame its run leaves."""
    monkeypatch.setattr(qa, "PAGE_ERRORS", {})      # module state: kept from leaking into other tests
    opened = {}

    def new_page():
        page = types.SimpleNamespace(goto=lambda url, **k: opened.update(page=url))
        return page

    ctx = types.SimpleNamespace(new_page=new_page, close=lambda: None)
    browser = types.SimpleNamespace(new_context=lambda **_: ctx)
    monkeypatch.setattr(qa, "time_to_idle", lambda page, t0, why=None: 1.0)
    monkeypatch.setattr(qa, "read_telemetry", lambda page: {})
    monkeypatch.setattr(qa, "app_frame", read or (lambda page: frames.get(opened["page"].rsplit("/", 1)[-1], _Frame("ok"))))
    return qa.measure_page_loads(browser, "https://x/~/+/")


def test_a_page_that_raises_after_the_click_is_caught_once_its_run_ends(monkeypatch):
    """The walk read Backtest "ok (0.5s)" in all 9 runs of 17-22 Dec while its run took 1.8-24.5 s; a page raising 3 s
    in was judged ok. Each timed page is now read when its run is over."""
    times = _timed_pages(monkeypatch, {"backtest": _Frame("Backtest\nTraceback (most recent call last)"),
                                       "actions": _Frame("Actions", exceptions=1)})
    assert qa.PAGE_ERRORS == {"Backtest": ["Traceback"], "Actions": ["stException"]}
    assert times["Backtest"] == 1.0 and times["Actions"] == 1.0      # the timing stands


def test_a_failed_read_keeps_the_timing_and_fails_nothing(monkeypatch):
    def boom(page):
        raise TimeoutError("body")
    times = _timed_pages(monkeypatch, {}, read=boom)
    assert qa.PAGE_ERRORS == {} and set(times.values()) == {1.0} and qa.PAGE_TIME_WHY == {}


def test_main_fails_on_a_page_error_found_after_its_run(monkeypatch, tmp_path):
    monkeypatch.setattr(qa, "PAGE_ERRORS", {})

    def timed(browser, base):
        qa.PAGE_ERRORS.clear()
        qa.PAGE_ERRORS["Market"] = ["KeyError:"]
        return {}
    code, report = _run_main(monkeypatch, tmp_path, LIVE_EVENTS, measure_page_loads=timed)
    assert code != 0
    assert any("Market: runtime error tokens ['KeyError:'] once its run had ended" in str(f) for f in report["failures"])
