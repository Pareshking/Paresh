"""S314: a pull of small data files keeps the prices and their figures; anything else, and any doubt, drops all."""
from __future__ import annotations

import ast
import os
import re
import types
from pathlib import Path

import pytest

from src.core import cache_scope as cs
from src.core import memory
from src.loaders import app_pack, nse_long, nse_prices, shared_prices

ROOT = Path(__file__).resolve().parents[1]


def _caches() -> dict[str, str]:
    """{"file: function": "cache_data" or "cache_resource"} of every Streamlit cache in the app."""
    out = {}
    for path in [ROOT / "app.py", *sorted((ROOT / "src").rglob("*.py")), *sorted((ROOT / "r2").rglob("*.py"))]:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            for deco in getattr(node, "decorator_list", ()):
                kind = re.match(r"st\.(cache_data|cache_resource)\b", ast.unparse(deco))
                if kind:
                    out[f"{path.relative_to(ROOT).as_posix()}:{node.name}"] = kind.group(1)
    return out


def test_every_streamlit_cache_is_kept_or_cleared_and_none_is_both():
    found = _caches()
    in_app = {f"app.py:{name}" for name in cs.CLEARED_IN_APP}
    lists = [cs.KEPT, cs.KEPT_DATA, frozenset(cs.CLEARED), in_app]
    assert set().union(*lists) == set(found), "a cache is in no list of src/core/cache_scope.py, or a listed one is gone"
    assert sum(map(len, lists)) == len(found), "a cache is in two lists"
    assert {found[n] for n in cs.KEPT} == {"cache_resource"} and {found[n] for n in cs.KEPT_DATA} == {"cache_data"}


def test_app_py_clears_its_own_ones():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    call = app[app.index("_run_app_clears(("):]
    assert set(re.findall(r"\w+", call[:call.index("))")])) - {"_run_app_clears"} == set(cs.CLEARED_IN_APP)
    assert app.count("_cache_scope.app_clears_due()") == 2           # a pull's part drop and a pack's


def test_a_run_stopped_before_app_pys_clears_leaves_them_to_the_next():
    """app.py's own caches are defined after Streamlit calls where a second click stops the run."""
    box, cleared = types.SimpleNamespace(), []
    ok = types.SimpleNamespace(clear=lambda: cleared.append(1))
    assert cs.run_app_clears([ok], box) is False and cleared == []
    cs.app_clears_due(box)                                           # the run stopped here
    with pytest.raises(ZeroDivisionError):
        cs.run_app_clears([ok, types.SimpleNamespace(clear=lambda: 1 / 0)], box)
    assert cs.run_app_clears([ok], box) is True and cleared == [1, 1]
    assert cs.run_app_clears([ok], box) is False                     # once


def test_the_small_files_are_ones_the_kept_prices_do_not_read():
    assert cs.SMALL_FILES.keys() <= set(app_pack.FILES)              # served by the pack, so a switch names them
    assert not cs.SMALL_FILES.keys() & set(shared_prices.watched_files())
    assert "data/nse_indices_recent.csv" not in cs.SMALL_FILES       # benchmark closes: keys hold only their last date
    kept = cs.KEPT | cs.KEPT_DATA
    assert all(name in kept for readers in cs.SMALL_FILES.values() for name in readers)


def test_a_kept_cache_whose_own_code_reads_a_small_file_is_mapped_to_it():
    names = {Path(f).name: f for f in cs.SMALL_FILES}
    for name in cs.KEPT | cs.KEPT_DATA:
        path, function = name.split(":")
        node = next(n for n in ast.walk(ast.parse((ROOT / path).read_text(encoding="utf-8")))
                    if isinstance(n, ast.FunctionDef) and n.name == function)
        body = ast.unparse(node)
        for file, rel in names.items():
            if file in body or (file == "breadth_history.csv" and "pit_breadth.load" in body):
                assert name in cs.SMALL_FILES[rel], (name, rel)


@pytest.fixture
def checkout(tmp_path):
    for rel in ("app.py", "data/results_calendar.csv", "data/benchmarks.csv", "data_cache/closes", ".git/HEAD"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("a")
    return tmp_path


def _write(path: Path, text: str) -> None:
    path.write_text(text)
    os.utime(path, ns=(path.stat().st_mtime_ns + 1_000_000,) * 2)


def test_the_files_a_pull_changed_are_named_once(checkout):
    box = types.SimpleNamespace()
    assert cs.files_changed(checkout, box) is None and cs.has_baseline(box)      # the first look
    _write(checkout / "data/results_calendar.csv", "b")
    _write(checkout / "data_cache/closes", "b")                                   # not git's
    _write(checkout / ".git/HEAD", "b")
    assert cs.files_changed(checkout, box) == {"data/results_calendar.csv"}
    assert cs.files_changed(checkout, box) == frozenset()
    (checkout / "data/benchmarks.csv").unlink()
    (checkout / "data/new.csv").write_text("n")
    assert cs.files_changed(checkout, box) == {"data/benchmarks.csv", "data/new.csv"}


def test_only_known_small_files_make_a_part_drop():
    assert cs.is_small({"data/results_calendar.csv", "data/nse_dii.csv"})
    assert not cs.is_small({"data/results_calendar.csv", "app.py"})
    assert not cs.is_small({"data/nse_market_caps.csv"})
    assert not cs.is_small(frozenset()) and not cs.is_small(None)


@pytest.fixture
def quiet(monkeypatch):
    """No network: the pack and both published files answer as told."""
    held = {"closes": "r2:1", "long": "r2:9"}
    monkeypatch.setattr(app_pack, "refresh", lambda *a, **k: None)
    monkeypatch.setattr(app_pack, "ask_again", lambda: None)
    monkeypatch.setattr(app_pack, "_STATE", {})
    monkeypatch.setattr(nse_prices, "closes_path", lambda *a: None)
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: None)
    monkeypatch.setattr(nse_prices, "_held_revision", lambda path: held["closes"])
    monkeypatch.setattr(nse_long, "_held_revision", lambda path: held["long"])
    return held


def test_a_part_drop_needs_the_published_files_unchanged_since_the_last_full_one(quiet):
    box = types.SimpleNamespace()
    assert "published NSE file" in cs.refused(box)                                # nothing noted yet
    cs.note_full_drop(box)
    assert cs.refused(box) is None
    for name in ("closes", "long"):
        was, quiet[name] = quiet[name], "r2:new"
        assert "published NSE file" in cs.refused(box), name
        quiet[name] = was
    quiet["long"] = None
    cs.note_full_drop(box)
    assert cs.refused(box)                                                        # unknown is not unchanged


def test_a_full_drop_notes_the_newest_published_files_not_the_ones_from_before(quiet, monkeypatch):
    """28 Dec 2026, live: the note held the old copy, the first build fetched the new one, and the next small pull
    dropped everything."""
    box = types.SimpleNamespace()
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: quiet.update(long="r2:10"))      # a newer one is published
    monkeypatch.setattr(nse_prices, "_CLOSES_CHECKED", {"cache": (1.0, "r2:1")})
    cs.renew_published()
    cs.note_full_drop(box)
    assert nse_prices._CLOSES_CHECKED == {}
    assert cs.refused(box) is None
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: 1 / 0)
    cs.renew_published()                                                          # never fails a page
    app = (ROOT / "app.py").read_text(encoding="utf-8")                           # before both full drops, then the note
    assert len(re.findall(r"renew_published\(\)\n\s+\S+ = \S+\(\[st\.cache_data\.clear, st\.cache_resource\.clear\]\)\n"
                          r"\s+_cache_scope\.note_full_drop\(\)", app)) == 2


def test_a_slow_answer_never_holds_the_drop_and_what_it_brings_late_is_not_trusted(quiet, monkeypatch):
    import threading
    import time

    box, answer = types.SimpleNamespace(), threading.Event()

    def slow(*a, **k):
        answer.wait(10)
        quiet["long"] = "r2:late"

    monkeypatch.setattr(cs, "ASK_WAIT_S", 0.05)
    cs.note_full_drop(box)
    monkeypatch.setattr(nse_long, "_fetch", slow)
    t = time.perf_counter()
    assert cs.refused(box) == "the published NSE files did not answer"      # a small pull: all goes
    cs.renew_published()                                                          # the full drop goes on as well
    cs.note_full_drop(box)
    assert time.perf_counter() - t < 2
    answer.set()
    for thread in threading.enumerate():
        if thread.name == "ask-published":
            thread.join(5)
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: None)
    assert "published NSE file is not known" in cs.refused(box)                   # it came after the note


def test_a_part_drop_is_refused_when_the_new_pack_changes_another_file(quiet):
    box = types.SimpleNamespace()
    cs.note_full_drop(box)
    app_pack._STATE["replaced"] = frozenset({"data/results_calendar.csv"})
    assert cs.refused(box) is None
    app_pack._STATE["replaced"] = frozenset({"data/results_calendar.csv", "data/nse_market_caps.csv"})
    assert cs.refused(box) == "the new app pack changes data/nse_market_caps.csv"


@pytest.mark.parametrize("why", ["pack", "unknown", "error"])
def test_every_refusal_makes_the_full_drop_ask_for_the_closes(quiet, monkeypatch, why):
    """The modules stay loaded, so the ten-minute check time would hand the rebuild the closes from before."""
    box = types.SimpleNamespace()
    if why != "unknown":
        cs.note_full_drop(box)
    if why == "pack":
        app_pack._STATE["replaced"] = frozenset({"data/nse_market_caps.csv"})
    if why == "error":
        monkeypatch.setattr(app_pack, "refresh", lambda: 1 / 0)
    monkeypatch.setattr(nse_prices, "_CLOSES_CHECKED", {"cache": (1.0, "r2:1")})
    assert cs.refused(box) and nse_prices._CLOSES_CHECKED == {}


def test_a_check_that_fails_drops_all(quiet, monkeypatch):
    box = types.SimpleNamespace()
    cs.note_full_drop(box)
    monkeypatch.setattr(nse_prices, "closes_path", lambda *a: 1 / 0)
    assert cs.refused(box) == "the published NSE files did not answer"


def test_the_files_of_a_stopped_runs_drop_are_kept_for_the_next():
    box = types.SimpleNamespace()
    cs.due({"data/breadth_history.csv"}, box)                                     # this run stopped before its drop
    cs.due({"data/nse_dii.csv"}, box)
    assert cs.take_due(box) == {"data/breadth_history.csv", "data/nse_dii.csv"}
    assert cs.take_due(box) == frozenset()


def test_the_clears_name_the_changed_files_readers():
    names = {fn.__qualname__ for fn in cs.part_clears({"data/results_calendar.csv"})}
    assert names == set(cs.CLEARED)
    reader = "src/ui/views/dashboard_home_view.py:_history_reads"
    assert {fn.__qualname__ for fn in cs.part_clears({"data/breadth_history.csv"})} == names | {reader}


def test_a_clear_empties_that_cache_alone(monkeypatch):
    import src.ui.views.ranking_view as rv
    cleared = []
    monkeypatch.setattr(rv, "_new_listings", types.SimpleNamespace(clear=lambda: cleared.append("listings")))
    monkeypatch.setattr(rv, "_qualified_trail", types.SimpleNamespace(clear=lambda: cleared.append("trail")))
    out = memory.drop_caches_for_new_revision(cs.part_clears({"data/results_calendar.csv"}))
    assert cleared == ["listings"] and out["errors"] == []


def test_the_kept_memo_survives_and_the_others_do_not():
    mod = types.ModuleType("src.loaders.fake")
    mod._BASIS_MEMO, mod._DOWNLOAD_MEMO = {"k": 1}, {"u": 1}
    memory.clear_module_memos({"src.loaders.fake": mod}, keep=cs.KEPT_MEMOS)
    assert mod._BASIS_MEMO == {"k": 1} and mod._DOWNLOAD_MEMO == {}
    memory.clear_module_memos({"src.loaders.fake": mod})
    assert mod._BASIS_MEMO == {}


def test_app_py_never_lets_a_part_drop_replace_a_full_one():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert 'if _part_pull and getattr(sys, _DROP_DUE, None) in (None, "DROP_PART"):' in app
    # Another pull, or the memory guard, turns a part drop still due into a full one.
    assert 'if _revision_pulled or getattr(sys, _DROP_DUE, None) in (None, "DROP_PART"):' in app
    head = app[:app.index("_code_reloaded = reload_if_changed()")]
    assert re.search(r"if not _part_pull:\n\s+for _name in \[n for n in sys\.modules", head)
    # Refused, or a clear that failed: everything goes, under the full drop's name.
    drop = app[app.index("_why_all = _cache_scope.refused()"):]
    assert drop.index('_drop_due = "DROP_REVISION"') < drop.index("if not _part_dropped:") \
        < drop.index("_drop_caches([st.cache_data.clear, st.cache_resource.clear])")


def test_the_switch_of_a_pack_names_its_changed_files(tmp_path, monkeypatch):
    monkeypatch.setattr(app_pack, "_STATE", {"dir": None, "revision": None, "checked": 0.0, "files": {}})
    monkeypatch.setenv("APP_PACK_DIR", str(tmp_path / "packs"))
    monkeypatch.delenv(app_pack.OFF_ENV, raising=False)
    (tmp_path / "data").mkdir()

    def switch(calendar: str, benchmarks: str) -> None:
        (tmp_path / "data/results_calendar.csv").write_text(calendar)
        (tmp_path / "data/benchmarks.csv").write_text(benchmarks)
        body = app_pack.build(tmp_path, files=("data/results_calendar.csv", "data/benchmarks.csv"))
        reader = types.SimpleNamespace(
            resolve_current=lambda dataset: types.SimpleNamespace(revision_sha256=app_pack.sha256(body)),
            read_bytes=lambda ref: body)
        app_pack.refresh(reader, force=True)

    switch("1", "1")
    assert app_pack.replaced_files() == frozenset()
    switch("2", "1")
    assert app_pack.replaced_files() == {"data/results_calendar.csv"}
    switch("2", "2")                                                 # a second switch before a run took the first
    assert app_pack.replaced_files() == {"data/results_calendar.csv", "data/benchmarks.csv"}
    assert app_pack.take_replaced() is True and app_pack.replaced_files() == frozenset()


def test_the_attributes_kept_on_sys_do_not_clash():
    assert len({cs._FILES_ATTR, cs._PUBLISHED_ATTR, cs._DUE_ATTR, cs._APP_DUE_ATTR,
                memory._REVISION_ATTR, memory._DROP_ATTR}) == 6
