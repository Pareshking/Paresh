"""The shared price frames kept on disk across cache drops (S304 A; owner, 17 Dec 2026: "A").

A disk copy outlives the process and every cache drop, so a key that misses one input would serve
prices built from files that have since changed, for as long as the copy is kept. These tests pin
the key: the build reads no data file `watched_files` does not list, a change to any watched file's
bytes changes the key, a hit gives the same frames as a fresh build, and a file that changes while
the build runs keeps the result off the disk.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.core import disk_memo
from src.core import startup_metrics as metrics
from src.loaders import app_pack, nse_prices, shared_prices

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.bdate_range(end="2026-12-14", periods=320)
# A renamed stock under both its tickers (one Screener id, 2733, and NSE's change of 20 Nov 2026), so the
# alias path runs and reads the Nano Cap lists, two tickers of the 30 Nov 2026 list and two made-up ones.
SYMBOLS = ["SHUKRAPHAR", "SHUKRAMED", "JPL", "SBIFUNDS", "AAAZZ", "BBBZZ"]

# ── Recording every file a call opens ────────────────────────────────────────
# Python's open() raises the "open" audit event (pathlib reads and pandas' CSV and JSON readers go
# through it). pyarrow opens a parquet file in C++, past the audit hook, so its readers are wrapped.
# An audit hook cannot be removed: it is installed once and records only while _OPENED is a list.
_OPENED: list | None = None
_HOOKED = False


def _record(path) -> None:
    if _OPENED is not None and isinstance(path, (str, bytes, os.PathLike)):
        try:
            _OPENED.append(Path(os.fsdecode(path)).resolve())
        except (OSError, ValueError):
            pass


def _audit(event, args):
    if event == "open" and args:
        _record(args[0])


def _opened_during(monkeypatch, call):
    global _OPENED, _HOOKED
    import pyarrow.parquet as pq

    if not _HOOKED:
        sys.addaudithook(_audit)
        _HOOKED = True
    for module, name in ((pd, "read_parquet"), (pq, "read_table"), (pq, "ParquetFile")):
        original = getattr(module, name)

        def wrapped(source, *args, _original=original, **kwargs):
            _record(source)
            return _original(source, *args, **kwargs)

        monkeypatch.setattr(module, name, wrapped)
    _OPENED = []
    try:
        result = call()
        return result, set(_OPENED)
    finally:
        _OPENED = None


# ── A store and closes the build can use ─────────────────────────────────────

def _store() -> pd.DataFrame:
    cols = {}
    for i, sym in enumerate(SYMBOLS):
        cols[(sym, "Close")] = np.linspace(100 + i, 140 + i, len(DAYS))
        cols[(sym, "Volume")] = np.full(len(DAYS), 1000.0 + i)
    return pd.DataFrame(cols, index=DAYS)


def _closes(path: Path) -> Path:
    """NSE's closes for the same symbols, one session past the store's last (so the NSE fill adds one)."""
    days = pd.bdate_range(end="2026-12-15", periods=60)
    frame = pd.DataFrame({sym: np.linspace(130 + i, 141 + i, len(days)) for i, sym in enumerate(SYMBOLS)},
                         index=days)
    frame.to_parquet(path)
    return path


@pytest.fixture
def offline(monkeypatch, tmp_path):
    """No network: the committed files, not the pack; the published closes from tmp_path; memos in tmp_path."""
    monkeypatch.setenv(app_pack.OFF_ENV, "1")
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "memo"))
    closes = _closes(tmp_path / nse_prices.CLOSES_CACHE_NAME)
    (tmp_path / (nse_prices.CLOSES_CACHE_NAME + ".revision")).write_text("r1\n")
    monkeypatch.setattr(nse_prices, "_published_closes", lambda *a, **k: closes)
    metrics.reset_for_tests()
    return tmp_path


def _data_files(paths) -> set[Path]:
    """The opened files that are data: in the repository (not code, git or settings), in DATA_DIR or in the
    temp folder (the app pack's and the published closes' copies live there). Libraries and /sys are not."""
    import tempfile

    from src.core.config import DATA_DIR

    roots = [Path(DATA_DIR).resolve(), Path(tempfile.gettempdir()).resolve()]
    libraries = {Path(p).resolve() for p in (sys.prefix, sys.base_prefix, *sys.path)
                 if p and Path(p).is_dir() and Path(p).resolve() != ROOT}
    out = set()
    for p in paths:
        if p.suffix in (".py", ".pyc") or not p.is_file() or any(lib in p.parents for lib in libraries):
            continue
        if ROOT in p.parents:
            if p.relative_to(ROOT).parts[0] not in (".git", ".streamlit"):   # secrets.toml names R2, no price
                out.add(p)
        elif any(r in p.parents for r in roots):
            out.add(p)
    return out


def test_the_build_reads_no_data_file_the_key_does_not_cover(monkeypatch, offline):
    (usable, src, _deep, _fp), opened = _opened_during(
        monkeypatch, lambda: shared_prices.build(_store(), SYMBOLS))
    assert usable and src is not None
    watched = {p.resolve() for p in shared_prices.watched_files().values() if p is not None}
    data = _data_files(opened)
    assert {ROOT / "data/nse_prices/actions.parquet", ROOT / "data/nse_prices/notes.json",
            ROOT / "data/nanocap_membership.json", (offline / nse_prices.CLOSES_CACHE_NAME).resolve()} <= data, (
        "the audit did not see the build's known reads: " + ", ".join(sorted(map(str, data))))
    unwatched = sorted(str(p) for p in data - watched)
    assert not unwatched, f"the build read files its disk key does not cover: {unwatched}"


# ── The key ──────────────────────────────────────────────────────────────────

@pytest.fixture
def small_root(monkeypatch, tmp_path):
    """A repository of a few files, so a test can change each one."""
    root = tmp_path / "repo"
    for rel, text in {"data/nse_prices/notes.json": "{}", "data/reference/nse/equity_l.csv": "SYMBOL\nAAA\n",
                      "data/reference/weekly_fill_nano.parquet": "x", "data/nanocap_membership.json": "{}",
                      "data/screener_company_ids.json": "{}"}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    closes = tmp_path / "closes.parquet"
    closes.write_text("c1")
    closes.with_name("closes.parquet.revision").write_text("r1")
    monkeypatch.setattr(shared_prices, "ROOT", root)
    monkeypatch.setattr(nse_prices, "closes_path", lambda *a, **k: closes)
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "memo"))
    metrics.reset_for_tests()
    return root, closes


def test_a_change_to_any_watched_file_changes_the_key(small_root):
    root, closes = small_root
    files = [root / "data/nse_prices/notes.json", root / "data/reference/nse/equity_l.csv",
             root / "data/reference/weekly_fill_nano.parquet", root / "data/nanocap_membership.json",
             root / "data/screener_company_ids.json", closes, closes.with_name("closes.parquet.revision")]
    before = shared_prices.disk_key("rev", "syms")
    for path in files:
        text = path.read_text()
        path.write_text(text[::-1] + "!")     # new bytes
        assert shared_prices.disk_key("rev", "syms") != before, path
        mtime = path.stat().st_mtime_ns
        path.write_text(text)
        os.utime(path, ns=(mtime, mtime))     # the same bytes again: the key is the content, not the time
        assert shared_prices.disk_key("rev", "syms") == before, path
    (root / "data/reference/new.csv").write_text("a")
    assert shared_prices.disk_key("rev", "syms") != before, "a new file in a watched folder"
    (root / "data/reference/new.csv").unlink()
    assert shared_prices.disk_key("rev", "syms") == before
    assert shared_prices.disk_key("rev2", "syms") != before
    assert shared_prices.disk_key("rev", "syms2") != before


def test_the_code_is_part_of_the_key(small_root, monkeypatch):
    before = shared_prices.disk_key("rev", "syms")
    monkeypatch.setattr(disk_memo, "code_fingerprint", lambda *a, **k: "another revision of src/")
    assert shared_prices.disk_key("rev", "syms") != before


def test_the_pack_copy_is_what_is_keyed(small_root, monkeypatch, tmp_path):
    root, _ = small_root
    pack_copy = tmp_path / "pack" / "nanocap_membership.json"
    pack_copy.parent.mkdir()
    pack_copy.write_text('{"months": {}}')
    monkeypatch.setattr(app_pack, "resolve",
                        lambda p: pack_copy if Path(p).name == "nanocap_membership.json" else p)
    assert shared_prices.watched_files()["data/nanocap_membership.json"] == pack_copy
    before = shared_prices.disk_key("rev", "syms")
    pack_copy.write_text('{"months": {"2026-12-31": {}}}')
    assert shared_prices.disk_key("rev", "syms") != before


# ── The disk copy ────────────────────────────────────────────────────────────

def test_a_second_build_is_served_from_disk_and_equals_a_fresh_one(monkeypatch, offline):
    store = _store()
    calls = []
    real = shared_prices.build
    monkeypatch.setattr(shared_prices, "build", lambda *a: calls.append(1) or real(*a))
    first = shared_prices.resolved("rev", "syms", store, SYMBOLS)
    assert calls == [1] and metrics.snapshot()["facts"]["resolved_prices_disk"] == "built"
    again = shared_prices.resolved("rev", "syms", store, SYMBOLS)
    assert calls == [1], "built again with nothing changed"
    assert metrics.snapshot()["facts"]["resolved_prices_disk"] == "hit"
    fresh = real(store, SYMBOLS)
    for got in (first, again):
        assert got[0] == fresh[0] and got[3] == fresh[3]
        pd.testing.assert_frame_equal(got[2], fresh[2])
        for name in ("adj_close", "close", "high", "low", "volume"):
            a, b = getattr(got[1], name), getattr(fresh[1], name)
            assert (a is None) == (b is None), name
            if a is not None:
                pd.testing.assert_frame_equal(a, b)
        assert got[1].notes == fresh[1].notes and got[1].source == fresh[1].source
        assert got[1].middle_errors == fresh[1].middle_errors
        assert (got[1].weekly_fill is None) == (fresh[1].weekly_fill is None)
    assert again[1] is not first[1], "a hit hands out its own copy, never the object another call holds"


def test_a_changed_input_builds_again(small_root, monkeypatch):
    root, _ = small_root
    calls = []
    monkeypatch.setattr(shared_prices, "build", lambda store, symbols: calls.append(1) or ("value", len(calls)))
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 1)
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 1)
    (root / "data/nse_prices/notes.json").write_text('{"new": 1}')
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 2)
    assert calls == [1, 1]


def test_a_file_changed_during_the_build_keeps_the_result_off_the_disk(small_root, monkeypatch, tmp_path):
    root, _ = small_root
    notes = root / "data/nse_prices/notes.json"
    calls = []

    def build(store, symbols):
        calls.append(1)
        if len(calls) == 1:
            notes.write_text('{"written by the nightly sync mid-build": 1}')
        return ("value", len(calls))

    monkeypatch.setattr(shared_prices, "build", build)
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 1)
    assert metrics.snapshot()["facts"]["resolved_prices_disk"].startswith("built, not kept")
    assert not list((tmp_path / "memo" / shared_prices.NAME).glob("*.pkl")), "kept under the old key"
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 2), "the unkept result was served"
    assert shared_prices.resolved("rev", "syms", None, []) == ("value", 2)
    assert calls == [1, 1]


def test_clear_cached_files_removes_the_disk_copies(monkeypatch, tmp_path):
    """Configuration's "Clear cached files" says the prices are loaded again: their disk copies go too."""
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    for name in (shared_prices.NAME, "daily_history", "backtest"):
        disk_memo.get(name, f"{name}-key", lambda: 1)
    assert disk_memo.clear(shared_prices.NAME, "daily_history") == 2
    assert not list((tmp_path / shared_prices.NAME).glob("*.pkl"))
    assert not list((tmp_path / "daily_history").glob("*.pkl"))
    assert list((tmp_path / "backtest").glob("*.pkl")), "only the names asked for"
    assert disk_memo.clear("never-written") == 0
    view = (ROOT / "src/ui/views/config_view.py").read_text(encoding="utf-8")
    button = view[view.index('"Clear cached files"'):view.index("def _sync_all_row(")]
    assert f'disk_memo.clear("{shared_prices.NAME}", "daily_history")' in button
    assert 'disk_memo.get("daily_history"' in (ROOT / "src/ui/daily_history.py").read_text(encoding="utf-8")
