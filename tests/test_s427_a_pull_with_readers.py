"""S427: new code arrives while readers are on the site (the owner's log of 25 Dec 2026 to 2 Jan 2027: 85 pulls, three with an error page).

Two of the three are app.py's own first lines: a second reader's run stood at `from src.core import memory` while the first dropped src/, and a run
that began while the pull was still writing its files found app.py new and src/ old."""
from __future__ import annotations

import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "app.py").read_text(encoding="utf-8")

RACE = '''
import logging, sys, threading, time
logging.disable(50); sys.path.insert(0, "."); sys.setswitchinterval(1e-5)
text = open("app.py", encoding="utf-8").read()
code = compile(text[text.index("import importlib\\nimport sys"):text.index("# The drop a run has seen is due")], "app.py", "exec")
end, faults, runs = time.time() + 4, [], []
def reader():
    while time.time() < end:
        try:
            exec(code, {"__name__": "__main__"}); runs.append(1)
        except BaseException as exc:
            faults.append(f"{type(exc).__name__}: {exc}")
def pull():
    while time.time() < end:
        with vars(sys).setdefault("_paresh_app_import_lock", threading.RLock()):
            for n in [n for n in list(sys.modules) if n in ("src", "r2") or n.startswith(("src.", "r2."))]:
                sys.modules.pop(n, None)
        time.sleep(.002)
threads = [threading.Thread(target=f) for f in (reader, reader, reader, pull)]
[t.start() for t in threads]; [t.join() for t in threads]
print(len(runs), len(faults), faults[:2])
'''


def test_a_reader_at_the_first_lines_is_not_hit_by_anothers_pull():
    out = subprocess.run([sys.executable, "-c", RACE], cwd=ROOT, capture_output=True, text=True, timeout=120)
    runs, faults = out.stdout.split()[:2]
    assert int(runs) > 20, out.stdout + out.stderr[-2000:]
    assert int(faults) == 0, out.stdout


class Again(Exception):
    """Streamlit's own sign that a run begins anew."""


def _window():
    """app.py's _import_window, with a Streamlit that only counts."""
    part = APP[APP.index('_TRIED = "_import_tries"'):APP.index("with _import_window():")]
    slept, state = [], {}

    def rerun():
        raise Again

    @contextmanager
    def app_import_guard():
        yield

    import threading
    ns = {"contextmanager": contextmanager, "app_import_guard": app_import_guard, "_import_lock": threading.RLock(),
          "st": SimpleNamespace(session_state=state, rerun=rerun), "sys": SimpleNamespace(modules={"src": 1, "src.core": 1, "json": 1}),
          "_time": SimpleNamespace(sleep=slept.append)}
    exec(part, ns)
    return ns, state, slept


@pytest.mark.parametrize("fault", [ImportError("cannot import name 'new_look' from 'src.core'"), KeyError("src.core.memory")])
def test_a_half_written_checkout_is_tried_again_and_a_real_fault_shows(fault):
    ns, state, slept = _window()
    for n in range(3):
        with pytest.raises(Again):
            with ns["_import_window"]():
                raise fault
        assert len(slept) == n + 1 and list(ns["sys"].modules) == ["json"]
    with pytest.raises(type(fault)):
        with ns["_import_window"]():
            raise fault
    with ns["_import_window"]():
        pass
    assert not state, "a run that came through begins the count anew"


def test_streamlits_own_stop_passes_through():
    ns, _, slept = _window()
    with pytest.raises(Again):
        with ns["_import_window"]():
            raise Again
    assert not slept
