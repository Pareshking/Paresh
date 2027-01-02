"""S427: new code arrives while readers are on the site (the owner's log of 25 Dec 2026 to 2 Jan 2027: 85 pulls, three with an error page).

Two of the three are app.py's own first lines: a second reader's run stood at `from src.core import memory` while the first dropped src/, and a run
that began while the pull was still writing its files found app.py new and src/ old."""
from __future__ import annotations

import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.core import code_reload, once
from src.newlook.figures import stock
from src.newlook.lib import kept, systems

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
    part = APP[APP.index("def _empty_src()"):APP.index("with _import_window():")]
    slept, state = [], {}

    def rerun():
        raise Again

    @contextmanager
    def app_import_guard():
        yield

    ns = {"contextmanager": contextmanager, "app_import_guard": app_import_guard, "_import_lock": threading.RLock(),
          "st": SimpleNamespace(session_state=state, rerun=rerun), "_code_reload": SimpleNamespace(), "sys": SimpleNamespace(modules={"src": 1, "src.core": 1, "json": 1}),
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


# ── a run that is past app.py's imports and loads what it needs as it goes (found with four readers and twelve updates, 2 January 2027) ──

def _half_loaded(name: str) -> SimpleNamespace:
    return SimpleNamespace(__name__=name, __spec__=SimpleNamespace(_initializing=True))


def test_code_is_not_taken_away_while_another_run_loads_it():
    """Two readers loading six modules over and over while src/ is emptied every 5 ms: 950 faults in 17,000 loads before, 50 in 1,200,000 with the
    wait (the gap between two loads of one import is left; for that a list is read twice)."""
    mods = {"json": 1, "src": SimpleNamespace(), "src.engine.metrics": _half_loaded("src.engine.metrics")}
    done = []

    def load():
        time.sleep(.15)
        done.append("src.engine.metrics" in mods)
        mods["src.engine.metrics"].__spec__._initializing = False
    t = threading.Thread(target=load)
    t.start()
    code_reload.drop(mods, wait_s=10)
    t.join()
    assert done == [True] and list(mods) == ["json"]
    began = time.monotonic()                                # one that never ends holds nobody up for long
    mods["src.stuck"] = _half_loaded("src.stuck")
    code_reload.drop(mods, wait_s=.1)
    assert list(mods) == ["json"] and .1 <= time.monotonic() - began < 2


def test_the_app_empties_src_in_one_way():
    assert APP.count("            _empty_src()\n") == 2 and APP.count("sys.modules.pop(") == 1          # the one: for a pull that first brings `drop`
    called = []
    ns, _, _ = _window()
    ns["_code_reload"].drop = lambda: called.append(1)
    ns["_empty_src"]()
    assert called == [1] and "src" in ns["sys"].modules


def _kept(monkeypatch, tmp_path, now):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    monkeypatch.setattr(kept.night, "take", lambda *a, **k: None)
    monkeypatch.setattr(kept.night, "last", lambda *a, **k: None)
    monkeypatch.setattr(kept.time, "monotonic", lambda: now["t"])

    def one():
        k = kept.Kept("a_test", lambda: "1 January")
        k.made, k.parts, k.until = {}, {}, {}
        return k
    return one


def test_figures_with_something_missing_stand_five_minutes_and_never_on_disk(monkeypatch, tmp_path):
    now = {"t": 1000.0}
    one = _kept(monkeypatch, tmp_path, now)
    k, made = one(), []

    def make():
        made.append(1)
        if len(made) == 1:
            once.amiss()
        return {"lists": len(made) + 1}
    assert k.figures(make) == {"lists": 2} == k.figures(make) and k.ready() == ({"lists": 2}, True) and made == [1]
    assert one().ready() is None, "a restart has nothing of them"
    now["t"] += kept.AMISS_S
    assert k.ready() == ({"lists": 2}, False), "they stand as the last ones while new ones are made"
    assert k.newer() == "" and k.figures(make) == {"lists": 3} and k.ready() == ({"lists": 3}, True) and not k.until
    now["t"] += 10 * kept.AMISS_S
    assert k.figures(make) == {"lists": 3} and one().ready() == ({"lists": 3}, True) and made == [1, 1]


def test_what_is_missing_all_day_is_not_asked_for_every_five_minutes(monkeypatch):
    now = {"t": 50_000.0}
    monkeypatch.setattr(kept.time, "monotonic", lambda: now["t"])
    monkeypatch.setattr(kept, "_AMISS", {})
    waits = []
    for _ in range(6):
        waits.append(kept.stand_for("a page"))
        now["t"] += waits[-1]
    assert waits == [300, 600, 1200, 2400, 3600, 3600] and kept.stand_for("another page") == 300
    now["t"] += 3 * 3600
    assert kept.stand_for("a page") == 300


def test_amiss_ends_with_its_making():
    assert once.whole()
    with once.together():
        once.amiss()
        with once.together():
            assert not once.whole()
    assert once.whole()
    with once.together():
        assert once.whole()


def test_a_making_that_outlives_a_pull_is_still_one():
    """After a pull `once` is loaded anew, and with it what the making still loads: it shares what is held, and its word that something is missing counts."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("once_after_a_pull", once.__file__)
    again = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(again)
    with once.together():
        assert once.of("a list", lambda: 1) == 1 == again.of("a list", lambda: 1 / 0)
        again.amiss()
        assert not once.whole()


@pytest.mark.parametrize("faults,whole", [(0, True), (1, True), (2, False)])
def test_a_list_that_cannot_be_read_is_tried_once_more(monkeypatch, faults, whole):
    asked = []

    def load(system, benchmark):
        asked.append(system)
        if system == systems.LISTS["nifty_1000"] and asked.count(system) <= faults:
            raise KeyError("src.engine.metrics")
        return system
    monkeypatch.setattr(systems, "load", load)
    site = SimpleNamespace(benchmark=lambda: None, weights=(1,), system="another")
    with once.together():
        out = systems.all_of(site)
        assert (out["nifty_1000"] is not None) == whole == once.whole() and sum(v is not None for v in out.values()) == 2 + whole


def test_the_stock_pages_ground_goes_by_the_same_rule():
    now = stock.time.monotonic()
    m = {"ground": 1, "key": "a"}
    assert stock._stands(m, "a") and not stock._stands(m, "b") and not stock._stands({**m, "ground": None}, "a")
    assert stock._stands({**m, "until": now + 60}, "a") and not stock._stands({**m, "until": now - 1}, "a")


def test_every_page_that_goes_on_without_a_part_says_so():
    """In a page's figures a caught fault that is written to the log costs a part of the page: it is followed by once.amiss()."""
    left = []
    for path in sorted((ROOT / "src" / "newlook" / "figures").glob("*.py")):
        lines = path.read_text(encoding="utf-8").split("\n")
        left += [f"{path.name}: {line.strip()[:90]}" for line, after in zip(lines, lines[1:]) if "logger.exception(" in line and "amiss()" not in after]
    # the owner's buttons are no figures; a share shown a moment before its studies is made again with them
    assert len(left) == 2 and "the owner's buttons" in left[0] and "before its studies" in left[1], left


# --- a run that is begun anew stays on the page that was asked for ---

def _asked(monkeypatch, page_name, page_hash=""):
    import streamlit.runtime.scriptrunner as runner

    ctx = SimpleNamespace(query_string="stock=ITC", cached_message_hashes=set(), context_info=None, page_script_hash="main",
                          pages_manager=SimpleNamespace(intended_page_name=page_name, intended_page_script_hash=page_hash))
    monkeypatch.setattr(runner, "get_script_run_ctx", lambda *a, **k: ctx)
    return runner.RerunException


@pytest.mark.parametrize("name,page_hash", [("actions", ""), ("stock", "abc"), ("", ""), (None, None)])
def test_a_run_begun_anew_stays_on_its_page(monkeypatch, name, page_hash):
    """Before st.navigation, st.rerun() sends the run to the main page: a reader of /actions was left on "Still loading" at /."""
    again = _asked(monkeypatch, name, page_hash)
    with pytest.raises(again) as raised:
        code_reload.start_again()
    told = raised.value.rerun_data
    assert (told.page_name, told.page_script_hash, told.query_string) == (name or "", page_hash or "", "stock=ITC")


def test_another_streamlit_is_started_again_its_own_way(monkeypatch):
    import streamlit as st

    _asked(monkeypatch, "actions")
    monkeypatch.setattr("streamlit.runtime.scriptrunner.get_script_run_ctx", lambda *a, **k: SimpleNamespace())
    begun = []
    monkeypatch.setattr(st, "rerun", lambda *a, **k: begun.append(1))
    code_reload.start_again()
    assert begun == [1]


def test_every_early_restart_goes_that_way():
    """app.py and code_reload run before st.navigation: no bare st.rerun() may stand in either, but for the one way out."""
    assert "st.rerun()" not in [line.split("#")[0].strip() for line in (ROOT / "app.py").read_text(encoding="utf-8").splitlines()]
    text = (ROOT / "src/core/code_reload.py").read_text(encoding="utf-8")
    assert text.count("        st.rerun()\n") == 1 and "        start_again()\n" in text
