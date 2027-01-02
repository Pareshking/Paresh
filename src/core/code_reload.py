"""Pick up changed app code in a long-running Streamlit process.

Streamlit re-executes app.py on every rerun, but modules it has already
imported (everything under src/ and r2/) stay as they were loaded until the
process restarts -- and Streamlit Cloud pulls a push WITHOUT restarting. On
2026-09-25 that left the #177 menu fix merged, on disk and not running until
someone pressed Reboot.

app.py calls reload_if_changed() before its other imports and mark_loaded()
after them. It compares the file behind every loaded src/ and r2/ module with
what it was when the module was loaded;
if any changed, it drops all of them from sys.modules, so the imports that
follow load the current code. This is what Streamlit's own file watcher does
on a change, done here because on Cloud it evidently does not.

A day with no code change (the daily data commit touches only data/) finds
nothing changed and costs one os.stat per loaded module. st.cache_data entries
survive a reload: they are keyed by each function's source, not by the
module object.
"""

from __future__ import annotations

import os
import sys
import threading
import time
from contextlib import contextmanager

_PACKAGES = ("src", "r2")
_PREFIXES = tuple(p + "." for p in _PACKAGES)

# State other modules want to outlive a reload, keyed by its owner. A module
# dropped here is re-imported with fresh globals, while its st.cache_data
# results are served from the cache without running again -- so anything the
# cached function records as a side effect (which source served a file) is
# lost unless it is kept somewhere the reload does not touch.
#
# Kept on `sys`, as _LOCK below is: this module is dropped on a pull too
# (_is_app_module below), and a module-level dict started every pull empty
# (S264 C01-015). What it carries from the old code into the new is the
# record of what the cached loaders read (app_source.SOURCES, UNREACHED) and
# the R2 pack already fetched (app_pack); a pull that clears the caches runs
# those loaders again, and each overwrites its own entry.
_PERSISTENT_NAME = "_paresh_persistent"
PERSISTENT: dict[str, dict] = getattr(sys, _PERSISTENT_NAME, None)
if PERSISTENT is None:
    PERSISTENT = {}
    setattr(sys, _PERSISTENT_NAME, PERSISTENT)

# path -> (mtime_ns, size) as first seen after the module was loaded.
_SEEN: dict[str, tuple[int, int]] = {}
# One lock for the life of the process, kept on `sys` because this module is
# itself dropped and re-imported on a pull: a module-level RLock() was a new
# lock after every pull, so the eviction patch below (installed with the first
# lock) and app_import_guard (on the new one) stopped excluding each other.
# Owner's log, 26 Nov 2026 10:38 UTC: four import tracebacks on the first pull
# after the S232 fix had itself been re-imported.
_LOCK_NAME = "_paresh_app_import_lock"
_LOCK = getattr(sys, _LOCK_NAME, None)
if _LOCK is None:
    _LOCK = threading.RLock()
    setattr(sys, _LOCK_NAME, _LOCK)


@contextmanager
def app_import_guard():
    """Serialize the reload + app-import window across Streamlit script threads.

    reload_if_changed() deliberately removes all application modules from
    sys.modules before app.py imports them again. That operation is safe only
    if no second script run can import from the same cache in between those
    two steps. Streamlit can execute multiple script threads concurrently, so
    app.py holds this re-entrant lock across the complete reload/import window.
    """
    with _LOCK:
        yield


def _is_app_module(name: str) -> bool:
    # Include this module too. Streamlit Cloud can keep code_reload.py itself
    # imported across a pull; excluding it would leave newly added helpers
    # (notably app_import_guard) stale forever until a full process restart.
    return name in _PACKAGES or name.startswith(_PREFIXES)


def drop(modules: dict | None = None, wait_s: float = 2.0) -> None:
    """Empty src/ and r2/ out of sys.modules, so that the next import reads the code on disk. The one way to do it, for app.py too.

    The lock keeps other runs out of app.py's imports, but a run that is past them loads what it needs as it goes, and a page's figures are made
    in a thread of their own: a module taken away while it was being loaded there is `KeyError: 'src.engine.metrics'` for that reader (2 Jan
    2027: the Nifty 1000 missing on the Screener, S427). So it waits until none is half loaded; those loads need no lock of ours and end by
    themselves. After `wait_s` it goes on, as before."""
    mods = sys.modules if modules is None else modules
    with _LOCK:
        _settle(mods, wait_s)
        for name in [n for n in list(mods) if _is_app_module(n)]:
            mods.pop(name, None)


def _settle(mods: dict, wait_s: float = 2.0) -> None:
    """Wait until no app module is half loaded in another run."""
    until = time.monotonic() + wait_s
    while time.monotonic() < until and any(getattr(getattr(m, "__spec__", None), "_initializing", False)
                                           for n, m in list(mods.items()) if _is_app_module(n)):
        time.sleep(.002)


def _stamp(path: str) -> tuple[int, int] | None:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size


def mark_loaded(modules: dict | None = None) -> None:
    """Record the files behind every app module loaded so far.

    Call it right after the imports. reload_if_changed() alone would first
    see a module on the NEXT run, after a pull may already have changed its
    file -- and record the new file as if it were the loaded one (the toy
    app that tested this reported "OLD MENU" forever).

    Then app.py itself: a run of an app.py older than the file on disk is
    started again on the new one (rerun_if_main_script_is_old).
    """
    mods = sys.modules if modules is None else modules
    with _LOCK:
        for name, mod in list(mods.items()):
            if _is_app_module(name):
                path = getattr(mod, "__file__", None)
                now = _stamp(path) if path else None
                if now is not None:
                    _SEEN.setdefault(path, now)
    if modules is None:
        rerun_if_main_script_is_old()


# app.py's stamp when Streamlit's compiled copy of it was last thrown away. On `sys`: it must outlive this module.
_MAIN_NAME = "_paresh_main_script_stamp"


def _main_script_code():
    """The compiled app.py this run is executing: the outermost module-level code below Streamlit's own frames."""
    frame, found = sys._getframe(1), None
    while frame is not None:
        code = frame.f_code
        if code.co_name == "<module>" and os.path.basename(code.co_filename) == "app.py":
            found = code
        frame = frame.f_back
    return found


def main_script_is_old() -> bool:
    """True when this run executes an app.py that is no longer the one on disk; Streamlit's copy is then the new one.

    Streamlit compiles app.py once and drops that copy only when its file watcher fires or the last open tab closes. On
    Streamlit Cloud a pull with a tab open somewhere did neither: the pull of #890 (25 Dec 2026) ran the new src/ under
    the old app.py, which did not add the column the new pages read, and every page with a ranking failed. Never raises:
    a Streamlit whose copy cannot be reached is left as it is."""
    try:
        from streamlit.runtime import get_instance

        running = _main_script_code()
        if running is None:
            return False
        path = os.path.abspath(running.co_filename)
        now = _stamp(path)
        if now is None:
            return False
        cache = get_instance()._script_cache
        if getattr(sys, _MAIN_NAME, None) != now:
            cache.clear()
            cache.get_bytecode(path)            # compiled from disk; a file still being written raises, and the next run looks again
            setattr(sys, _MAIN_NAME, now)
        return bool(cache.get_bytecode(path) != running)
    except Exception:  # noqa: BLE001 - never let the check take a page down
        return False


def rerun_if_main_script_is_old() -> None:
    """Start this run again when it began on an older app.py. The new run takes the new copy, so this happens once."""
    if main_script_is_old():
        start_again()


def start_again() -> None:
    """Begin this run anew on the page it was asked for. For the lines before st.navigation: until then Streamlit counts every run as the main
    page's, so its own st.rerun() took a reader who had opened /actions to the Dashboard, and in the new look he saw "Still loading" without end
    (2 Jan 2027, S427). Falls back to st.rerun() when this Streamlit keeps the page elsewhere."""
    import streamlit as st

    try:
        from streamlit.runtime.scriptrunner import RerunData, RerunException, get_script_run_ctx

        ctx = get_script_run_ctx()
        pages = ctx.pages_manager
        again = RerunException(RerunData(query_string=ctx.query_string, page_script_hash=pages.intended_page_script_hash or "",
                                         page_name=pages.intended_page_name or "", cached_message_hashes=ctx.cached_message_hashes,
                                         context_info=ctx.context_info))
    except Exception:  # noqa: BLE001 - another Streamlit: its own way
        st.rerun()
        return
    raise again


def changed(modules: dict | None = None) -> bool:
    """Whether the file of a loaded app module is another one now, or gone. Nothing is unloaded: for work of our own that is to end when a pull comes
    (src/newlook/lib/ahead.py)."""
    mods = sys.modules if modules is None else modules
    for name, mod in list(mods.items()):
        path = getattr(mod, "__file__", None) if _is_app_module(name) else None
        if path and path in _SEEN and _stamp(path) != _SEEN[path]:
            return True
    return False


def reload_if_changed(modules: dict | None = None) -> list[str]:
    """Unload every app module if any of their files changed; return those files.

    `modules` is sys.modules unless a test passes its own.
    """
    mods = sys.modules if modules is None else modules
    with _LOCK:
        changed: list[str] = []
        for name, mod in list(mods.items()):
            if not _is_app_module(name):
                continue
            path = getattr(mod, "__file__", None)
            if not path:
                continue
            now = _stamp(path)
            if now is None:
                continue
            seen = _SEEN.setdefault(path, now)
            if now != seen:
                changed.append(path)
        if not changed:
            return []
        # All of them, not only the changed files: a changed module's
        # importers hold references to its old objects.
        drop(mods)
        _SEEN.clear()  # re-recorded from the fresh imports on the next run
        return sorted(changed)


def guard_streamlit_evictions() -> bool:
    """Make Streamlit's own module eviction wait for the app's import window.

    On a pull Streamlit's file watcher marks every src/ and r2/ module for
    eviction and drops them from sys.modules at the start of each session's
    next script run (`LocalSourcesWatcher.flush_pending_evictions`). sys.modules
    is shared by every session, and that drop does not take `_LOCK`, so a
    second session starting a run while the first was importing pulled the
    modules from under it: `KeyError: 'src'` (and `'src.core.logger'`, ...) in
    app.py's imports, 48 tracebacks in the owner's log of 24-26 Nov 2026, the
    last at the 26 Nov 05:05 UTC pull. Holding the same lock makes the drop wait
    until the importing session has finished. Returns True once patched.

    app.py calls this first on every run, so an old app.py that fails in its
    imports, before mark_loaded, is caught here on the next run.
    """
    rerun_if_main_script_is_old()
    try:
        from streamlit.watcher.local_sources_watcher import LocalSourcesWatcher
    except Exception:  # noqa: BLE001 - another Streamlit: leave it as it is
        return False
    original = getattr(LocalSourcesWatcher, "flush_pending_evictions", None)
    if original is None:
        return False
    # A wrapper from an earlier copy of this module (before a pull) is replaced,
    # not kept: it may hold that copy's lock. The new one wraps Streamlit's own.
    while getattr(original, "_app_import_guarded", False):
        original = original.__wrapped__

    def flush_pending_evictions(self) -> None:
        with getattr(sys, _LOCK_NAME, _LOCK):
            _settle(sys.modules)
            original(self)

    flush_pending_evictions._app_import_guarded = True  # type: ignore[attr-defined]
    flush_pending_evictions.__wrapped__ = original  # type: ignore[attr-defined]
    LocalSourcesWatcher.flush_pending_evictions = flush_pending_evictions
    return True
