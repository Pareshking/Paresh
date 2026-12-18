"""QA times the first visit to the second, and says when the page under the menu was drawn (owner, 18 Dec 2026).

The first load used to be read every 10 s (POLL_S), so "ready" was known only to the nearest 10 s: 11.6 to
11.9 s in 12 of 16 runs, 13-18 Dec 2026, on Streamlit 1.67 and 1.68 alike. Whether a release made first load
faster could not be seen. It is now read every second; the log keeps each change of state and one line every
10 s while a state holds, so a slow cold start does not write ten times the lines.

A read from Python can itself take many seconds while the app is drawing (about 18 s once, 18 Dec), so the
browser also stamps the moments as the DOM changes: app mounted, menu shown, page drawn. Four live visits on
18 Dec: menu 4.6-5.0 s, page drawn 6.6-7.0 s; Python's reads came 0.1 to 1 s later.
"""
import importlib.util
import inspect
import pathlib

_spec = importlib.util.spec_from_file_location(
    "production_qa", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "production_qa.py"
)
qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(qa)


def _reads(monkeypatch, states):
    """read_state returns `states` in turn (the last one repeats), each with its read number."""
    n = {"i": 0}

    def fake(page):
        i = n["i"]
        n["i"] += 1
        return {"state": states[min(i, len(states) - 1)], "read": i}

    monkeypatch.setattr(qa, "read_state", fake)
    return n


def test_first_load_is_read_every_second():
    assert qa.FIRST_LOAD_POLL_S == 1
    assert qa.POLL_S == 10   # the other waits keep their pace
    assert inspect.signature(qa.poll_first_load).parameters["poll_s"].default == qa.FIRST_LOAD_POLL_S


def test_stops_at_ready_and_keeps_only_the_changes(monkeypatch):
    n = _reads(monkeypatch, ["unknown"] + ["pipeline_running"] * 15 + ["ready"])
    state, timeline = qa.poll_first_load(None, 0.0, budget_s=60, poll_s=0, keep_every_s=1e9)
    assert state["state"] == "ready"
    assert n["i"] == 17                                   # every read made, none after ready
    assert [s["state"] for s in timeline] == ["unknown", "pipeline_running", "ready"]
    assert timeline[-1]["read"] == 16 and "t_s" in timeline[-1]


def test_a_state_that_holds_is_kept_once_every_keep_interval(monkeypatch):
    _reads(monkeypatch, ["pipeline_running"] * 5 + ["ready"])
    _, timeline = qa.poll_first_load(None, 0.0, budget_s=60, poll_s=0, keep_every_s=0)
    assert [s["read"] for s in timeline] == [0, 1, 2, 3, 4, 5]


def test_a_broken_app_or_a_cloud_state_ends_the_wait(monkeypatch):
    for end in ("app_exception", "app_data_init_failed", "cloud_sleeping"):
        n = _reads(monkeypatch, ["unknown", end, "ready"])
        state, _ = qa.poll_first_load(None, 0.0, budget_s=60, poll_s=0, keep_every_s=1e9)
        assert state["state"] == end and n["i"] == 2


def test_the_last_read_is_kept_when_the_budget_runs_out(monkeypatch):
    n = _reads(monkeypatch, ["pipeline_running"])
    state, timeline = qa.poll_first_load(None, 0.0, budget_s=0.05, poll_s=0, keep_every_s=1e9)
    assert state["state"] == "pipeline_running"
    assert n["i"] > 2 and len(timeline) == 2              # the first read and the last
    assert timeline[-1]["read"] == n["i"] - 1


def test_the_verdict_line():
    line = qa.first_load_line
    assert line({"ready_after_s": 11.7, "first_page_drawn_s": 14.25}) == "menu 11.7s, page drawn 14.2s"
    assert line({"ready_after_s": 3.2, "first_page_drawn_why": qa.RUN_NEVER_SEEN}) == \
        "menu 3.2s, page already drawn at the first read"
    assert line({"ready_after_s": 3.2, "first_page_drawn_why": qa.TIMEOUT}) == \
        f"menu 3.2s, page not drawn {qa.PAGE_TIMEOUT_S:.0f}s after the menu"
    assert line({"ready_after_s": 3.2}) == "menu 3.2s, page not timed"
    # Timed on the build before the one QA then waited for: say so, or the time reads as the new build's.
    assert line({"ready_after_s": 5.0, "first_page_drawn_s": 9.0, "first_load_revision": "aaaaaaa",
                 "served_revision": "bbbbbbb"}) == \
        "menu 5.0s, page drawn 9.0s (timed on aaaaaaa; QA then waited for bbbbbbb)"
    assert line({"ready_after_s": 5.0, "first_page_drawn_s": 9.0, "first_load_revision": "bbbbbbb",
                 "served_revision": "bbbbbbb"}) == "menu 5.0s, page drawn 9.0s"


def test_main_uses_them():
    src = inspect.getsource(qa.main)
    assert "poll_first_load(page, started)" in src
    assert "time_to_idle(" in src and "first_page_drawn_s" in src
    assert 'report["first_load_revision"]' in src
    assert "first_load_line(report)" in src


class _MarksFrame:
    def __init__(self, marks): self._marks = marks
    def evaluate(self, js): return self._marks


def test_the_browser_stamps_are_read_as_seconds_from_the_visit_start(monkeypatch):
    start = 1_800_000_000.0
    marks = {"app": (start + 3.84) * 1000, "menu": (start + 4.66) * 1000, "idle": (start + 6.93) * 1000,
             "ran": True}
    monkeypatch.setattr(qa, "app_frame", lambda page: _MarksFrame(marks))
    assert qa.read_first_load_marks(None, start) == {"app_s": 3.8, "menu_s": 4.7, "drawn_s": 6.9}
    # A run still going when read: no drawn time, and nothing made up.
    monkeypatch.setattr(qa, "app_frame", lambda page: _MarksFrame({"app": (start + 1) * 1000, "idle": None}))
    assert qa.read_first_load_marks(None, start) == {"app_s": 1.0}
    monkeypatch.setattr(qa, "app_frame", lambda page: _MarksFrame(None))
    assert qa.read_first_load_marks(None, start) == {}


def test_the_stamps_watch_the_apps_mount_menu_and_run_state():
    js = qa.FIRST_LOAD_MARKS_JS
    assert '[data-testid="stApp"]' in js and "data-test-script-state" in js
    assert all(sel.replace('"', '\\"') in js for sel in qa.NAV_CONTAINERS)
    assert "performance.timeOrigin" in js   # wall-clock milliseconds, comparable with time.time()


def test_the_verdict_prefers_the_browsers_stamps():
    report = {"ready_after_s": 5.8, "first_page_drawn_s": 7.08,
              "first_load": {"app_s": 4.1, "menu_s": 5.0, "drawn_s": 6.9}}
    assert qa.first_load_line(report) == "menu 5.0s, page drawn 6.9s"
    # No stamps (an older browser, or the frame never ran the script): the times Python read.
    assert qa.first_load_line({**report, "first_load": {}}) == "menu 5.8s, page drawn 7.1s"


def test_main_installs_the_stamps_before_the_visit():
    src = inspect.getsource(qa.main)
    assert src.index("page.add_init_script(FIRST_LOAD_MARKS_JS)") < src.index("page.goto(URL")
    assert "started, started_epoch = time.perf_counter(), time.time()" in src
    assert 'report["first_load"] = read_first_load_marks(page, started_epoch)' in src
