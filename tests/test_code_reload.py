"""Changed src/ or r2/ code is reloaded without restarting the process."""

import os
from pathlib import Path
import time
import threading
import types

from src.core import code_reload as cr

APP = Path(__file__).resolve().parents[1] / "app.py"


def _module(name, path):
    m = types.ModuleType(name)
    m.__file__ = str(path)
    return m


def _fresh(monkeypatch):
    monkeypatch.setattr(cr, "_SEEN", {})


def test_unchanged_files_reload_nothing(tmp_path, monkeypatch):
    _fresh(monkeypatch)
    f = tmp_path / "menu.py"
    f.write_text("x = 1\n")
    mods = {"src.ui.menu": _module("src.ui.menu", f), "pandas": _module("pandas", f)}
    cr.mark_loaded(mods)
    assert cr.reload_if_changed(mods) == []
    assert "src.ui.menu" in mods


def test_a_changed_file_unloads_every_app_module_but_nothing_else(tmp_path, monkeypatch):
    """The #177 case: the file changed on disk after the module was imported."""
    _fresh(monkeypatch)
    menu, other = tmp_path / "menu.py", tmp_path / "other.py"
    menu.write_text("x = 1\n")
    other.write_text("y = 1\n")
    mods = {
        "src": _module("src", other),
        "src.ui.menu": _module("src.ui.menu", menu),
        "r2.consumers.r2_streamlit": _module("r2.consumers.r2_streamlit", other),
        "pandas": _module("pandas", other),
        cr.__name__: _module(cr.__name__, other),
    }
    cr.mark_loaded(mods)
    time.sleep(0.01)
    menu.write_text("x = 22\n")
    os.utime(menu, None)
    assert cr.reload_if_changed(mods) == [str(menu)]
    assert set(mods) == {"pandas"}  # all application modules, including the reloader, are re-imported


def test_a_module_first_seen_after_its_file_changed_is_not_missed(tmp_path, monkeypatch):
    """Without mark_loaded, the first sighting recorded the NEW file (toy app: 'OLD MENU' forever)."""
    _fresh(monkeypatch)
    f = tmp_path / "menu.py"
    f.write_text("x = 1\n")
    mods = {"src.ui.menu": _module("src.ui.menu", f)}
    cr.mark_loaded(mods)              # right after the imports
    f.write_text("x = 222\n")         # the pull lands between runs
    assert cr.reload_if_changed(mods) == [str(f)]


def test_app_py_calls_the_reloader_before_and_after_its_imports():
    src = APP.read_text(encoding="utf-8")
    first_src_import = src.index("from src.core import startup_metrics")
    assert src.index("reload_if_changed()") < first_src_import
    assert src.index("mark_loaded()") > src.rindex("from src.ui.views")


def test_app_py_marks_the_baseline_in_the_code_reload_now_loaded():
    """A reload drops code_reload too; app_source and app_pack import it afresh, so the
    baseline must go into that copy, not the dropped one bound at the top (S264 C01-015)."""
    src = APP.read_text(encoding="utf-8")
    rebind = 'mark_loaded = importlib.import_module("src.core.code_reload").mark_loaded'
    assert src.index("_code_reloaded = reload_if_changed()") < src.index(rebind)
    assert src.index(rebind) < src.index("mark_loaded()  # the baseline")


def test_app_py_declares_its_code_current_only_after_the_reload_check():
    """QA run 580: a push that only ADDED src/core/code_reload.py reloaded
    nothing, so loaded_revision kept naming the start build and QA reported
    a new, running file as stale."""
    src = APP.read_text(encoding="utf-8")
    assert src.index("metrics.mark_code_current()") > src.index("mark_loaded()")


def test_mark_code_current_moves_loaded_revision_to_disk(monkeypatch):
    from src.core import startup_metrics as metrics

    monkeypatch.setattr(metrics, "LOADED_REVISION", "a" * 40)
    monkeypatch.setattr(metrics, "_revision", lambda: "b" * 40)
    assert metrics.snapshot()["loaded_revision"] == "a" * 40
    metrics.mark_code_current()
    assert metrics.snapshot()["loaded_revision"] == "b" * 40


def test_app_import_guard_serializes_reload_and_import_windows():
    """A second Streamlit script thread cannot enter while one run reloads/imports."""
    from src.core.code_reload import app_import_guard

    first_entered = threading.Event()
    release_first = threading.Event()
    second_entered = threading.Event()

    def first():
        with app_import_guard():
            first_entered.set()
            assert release_first.wait(timeout=2)

    def second():
        assert first_entered.wait(timeout=2)
        with app_import_guard():
            second_entered.set()

    t1 = threading.Thread(target=first)
    t2 = threading.Thread(target=second)
    t1.start()
    assert first_entered.wait(timeout=2)
    t2.start()
    assert not second_entered.wait(timeout=0.1)
    release_first.set()
    t1.join(timeout=2)
    t2.join(timeout=2)
    assert not t1.is_alive()
    assert not t2.is_alive()
    assert second_entered.is_set()


def test_streamlit_evictions_wait_for_the_app_import_window(monkeypatch):
    """26 Nov 2026: a second session's start-of-run eviction emptied sys.modules
    under a session that was importing (KeyError: 'src'). The eviction now
    takes the app's import lock."""
    from streamlit.watcher.local_sources_watcher import LocalSourcesWatcher

    calls = []

    def fake_flush(self):
        calls.append(time.perf_counter())

    monkeypatch.setattr(LocalSourcesWatcher, "flush_pending_evictions", fake_flush)
    assert cr.guard_streamlit_evictions() is True
    assert cr.guard_streamlit_evictions() is True          # once, not wrapped twice
    flush = LocalSourcesWatcher.flush_pending_evictions
    assert flush.__wrapped__ is fake_flush

    released = []
    held = threading.Event()

    def importer():
        with cr.app_import_guard():
            held.set()
            time.sleep(0.3)
            released.append(time.perf_counter())

    t = threading.Thread(target=importer)
    t.start()
    held.wait(2)
    flush(object())
    t.join()
    assert calls and released and calls[0] >= released[0]


def test_the_import_lock_survives_a_reimport_of_this_module(monkeypatch):
    """26 Nov 2026 10:38 UTC: four import tracebacks on the pull after the S232
    fix. A pull drops and re-imports code_reload itself; its RLock() was then a
    new lock, while the eviction patch kept the first one, so the two stopped
    excluding each other. The lock now lives on sys, and a re-import re-wraps
    Streamlit's own flush instead of keeping the old wrapper."""
    import importlib

    from streamlit.watcher.local_sources_watcher import LocalSourcesWatcher

    calls = []

    def fake_flush(self):
        calls.append(time.perf_counter())

    monkeypatch.setattr(LocalSourcesWatcher, "flush_pending_evictions", fake_flush)
    assert cr.guard_streamlit_evictions() is True
    first_lock = cr._LOCK

    fresh = importlib.reload(cr)                            # what a pull does
    assert fresh._LOCK is first_lock
    assert fresh.guard_streamlit_evictions() is True
    flush = LocalSourcesWatcher.flush_pending_evictions
    assert flush.__wrapped__ is fake_flush                  # one wrapper, not two

    released = []
    held = threading.Event()

    def importer():
        with fresh.app_import_guard():
            held.set()
            time.sleep(0.3)
            released.append(time.perf_counter())

    t = threading.Thread(target=importer)
    t.start()
    held.wait(2)
    flush(object())
    t.join()
    assert calls and released and calls[0] >= released[0]


# ── app.py itself (25 Dec 2026) ───────────────────────────────────────────────
# The pull of #890 with a tab open: new src/ under the old compiled app.py, and every page with a ranking failed.

class _Cache:
    """Streamlit's ScriptCache: one compiled copy per path until it is cleared."""

    def __init__(self, path):
        self.path, self.code = path, None

    def clear(self):
        self.code = None

    def get_bytecode(self, path):
        assert path == str(self.path)
        if self.code is None:
            self.code = compile(self.path.read_text(), path, "exec")
        return self.code


def _streamlit(monkeypatch, cache):
    import streamlit.runtime
    monkeypatch.setattr(streamlit.runtime, "get_instance", lambda: types.SimpleNamespace(_script_cache=cache))
    monkeypatch.delattr(cr.sys, cr._MAIN_NAME, raising=False)


def _run_app(cache, path):
    """One script run, as Streamlit makes it: the compiled copy it holds, executed. Returns what the check said."""
    env = {"old": cr.main_script_is_old, "said": []}
    exec(cache.get_bytecode(str(path)), env)  # noqa: S102
    return env["said"]


def test_a_run_of_an_app_py_older_than_the_file_is_seen_and_the_next_run_is_the_new_one(tmp_path, monkeypatch):
    app = tmp_path / "app.py"
    app.write_text("version = 'old'\nsaid.append((version, old()))\n")
    cache = _Cache(app)
    _streamlit(monkeypatch, cache)
    assert _run_app(cache, app) == [("old", False)]                       # nothing changed: no rerun, also on the first look
    app.write_text("version = 'new one'\nsaid.append((version, old()))\n")
    assert _run_app(cache, app) == [("old", True)]                        # the old copy still runs, and says so
    assert _run_app(cache, app) == [("new one", False)]                   # the rerun is the file on disk, once


def test_a_second_session_midway_through_the_old_copy_is_started_again_too(tmp_path, monkeypatch):
    app = tmp_path / "app.py"
    app.write_text("said.append(old())\n")
    cache = _Cache(app)
    _streamlit(monkeypatch, cache)
    first = cache.get_bytecode(str(app))
    app.write_text("said.append(old())\nx = 1\n")
    assert _run_app(cache, app) == [True]                                 # session one has already refreshed the copy
    env = {"old": cr.main_script_is_old, "said": []}
    exec(first, env)  # noqa: S102  session two began on the old one
    assert env["said"] == [True]


def test_the_check_never_takes_a_page_down(tmp_path, monkeypatch):
    app = tmp_path / "app.py"
    app.write_text("said.append(old())\n")
    cache = _Cache(app)
    code = cache.get_bytecode(str(app))
    _streamlit(monkeypatch, cache)
    app.write_text("said.append(old(\n")                                   # half written by the pull
    env = {"old": cr.main_script_is_old, "said": []}
    exec(code, env)  # noqa: S102
    assert env["said"] == [False] and not hasattr(cr.sys, cr._MAIN_NAME)   # looked at again on the next run
    import streamlit.runtime
    monkeypatch.setattr(streamlit.runtime, "get_instance", lambda: types.SimpleNamespace())
    exec(code, env)  # noqa: S102  a Streamlit without that copy
    assert env["said"] == [False, False]


def test_both_calls_app_py_makes_look_at_app_py(monkeypatch):
    """mark_loaded, after the imports, heals the run that saw the pull; guard_streamlit_evictions, first of all, the run
    after an old app.py that failed in its imports."""
    seen = []
    monkeypatch.setattr(cr, "rerun_if_main_script_is_old", lambda: seen.append(1))
    cr.mark_loaded()
    cr.guard_streamlit_evictions()
    cr.mark_loaded({})
    assert len(seen) == 2
    src = APP.read_text(encoding="utf-8")
    assert src.index("guard_streamlit_evictions") < src.index("with app_import_guard():") < src.index("    mark_loaded()")
