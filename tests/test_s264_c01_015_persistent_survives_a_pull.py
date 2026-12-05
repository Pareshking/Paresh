"""S264 C01-015: a pull drops src.core.code_reload with every other app module. PERSISTENT, the state the cached
loaders record into, now lives on `sys` as the import lock does, so the re-imported module carries it; and app.py
records its baseline through the code_reload imported after the reload, not the dropped copy bound at its top."""
import importlib
import sys
import types
from pathlib import Path

import src.core
from src.core import code_reload

APP = Path(__file__).resolve().parents[1] / "app.py"


def _drop_code_reload(monkeypatch):
    """What a pull does to this module; the original is put back after the test."""
    monkeypatch.delitem(sys.modules, "src.core.code_reload")
    monkeypatch.setattr(src.core, "code_reload", code_reload)


def test_persistent_outlives_a_reimport_of_code_reload(monkeypatch):
    code_reload.PERSISTENT["test.c01_015"] = {"rankings": "r2"}
    try:
        _drop_code_reload(monkeypatch)
        fresh = importlib.import_module("src.core.code_reload")
        assert fresh is not code_reload
        assert fresh.PERSISTENT is code_reload.PERSISTENT
        assert fresh.PERSISTENT["test.c01_015"] == {"rankings": "r2"}
        assert fresh._LOCK is code_reload._LOCK
    finally:
        code_reload.PERSISTENT.pop("test.c01_015", None)


def test_app_py_records_the_baseline_in_the_live_code_reload(monkeypatch, tmp_path):
    # The line app.py runs after its imports, run as app.py runs it, after a reload that dropped code_reload and
    # with nothing having imported it again.
    line = next(s.strip() for s in APP.read_text(encoding="utf-8").splitlines()
                if s.strip().startswith("mark_loaded = ") and "_code_reload.mark_loaded" not in s)
    _drop_code_reload(monkeypatch)
    f = tmp_path / "menu.py"
    f.write_text("x = 1\n")
    menu = types.ModuleType("src.ui.menu_c01_015")
    menu.__file__ = str(f)
    namespace = {"importlib": importlib, "sys": sys, "mark_loaded": code_reload.mark_loaded}
    exec(line, namespace)
    namespace["mark_loaded"]({"src.ui.menu_c01_015": menu})
    live = sys.modules.get("src.core.code_reload")
    assert live is not None and live is not code_reload
    assert str(f) in live._SEEN               # the copy the next run's reload_if_changed reads
    assert str(f) not in code_reload._SEEN    # not the dropped one
