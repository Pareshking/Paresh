"""Memory telemetry (ported from #417, bounded) and the S65 guardrails.

Owner, 8 Oct 2026: memory checkpoints so production logs show where memory
goes; one backtest computing at a time across the server; a ceiling on the
parameter sweep a web reader can start.
"""

import threading
import time
from pathlib import Path

import pandas as pd
import pytest

from src.core import startup_metrics as metrics
from src.engine import compute_gate

# Files are read from the repository, not the directory pytest was started in (S264 T02-010).
ROOT = Path(__file__).resolve().parents[1]


# ── Memory checkpoints ───────────────────────────────────────────────────────

def test_a_checkpoint_records_resident_and_peak_memory():
    metrics.reset_for_tests()
    point = metrics.memory_checkpoint("unit")
    assert point["label"] == "unit"
    facts = metrics.snapshot()["facts"]
    assert facts["memory_checkpoints"][-1]["label"] == "unit"
    assert facts["memory_latest"]["unit"] is point
    if "VmHWM" in point:  # Linux
        assert point["VmRSS"] > 0 and point["VmHWM"] >= point["VmRSS"]
        assert facts["memory_peak_bytes"] == point["VmHWM"]


def test_a_stage_records_memory_at_both_ends():
    metrics.reset_for_tests()
    with metrics.stage("unit_stage"):
        pass
    labels = [c["label"] for c in metrics.snapshot()["facts"]["memory_checkpoints"]]
    assert labels == ["unit_stage:start", "unit_stage:end"]


def test_checkpoints_stay_bounded_for_the_life_of_the_process():
    """#417 appended every checkpoint forever; a stage runs on every rerun."""
    metrics.reset_for_tests()
    for i in range(5_000):
        with metrics.stage("price_source"):
            pass
        metrics.memory_checkpoint(f"page:{i % 10}")
    facts = metrics.snapshot()["facts"]
    assert len(facts["memory_checkpoints"]) == metrics.MEMORY_COLD_CHECKPOINTS
    assert facts["memory_checkpoints"][0]["label"] == "price_source:start", "the cold start is kept"
    assert len(facts["memory_latest"]) == 12
    for i in range(500):
        metrics.memory_checkpoint(f"label{i}")
    assert len(metrics.snapshot()["facts"]["memory_latest"]) == metrics.MEMORY_MAX_LABELS


def test_the_peak_is_logged_when_it_climbs_not_on_every_checkpoint(monkeypatch, caplog):
    metrics.reset_for_tests()
    readings = iter([100, 120, 160, 170, 230, 231])
    monkeypatch.setattr(metrics, "_process_memory",
                        lambda: (lambda mb: {"VmRSS": mb * 2**20, "VmHWM": mb * 2**20})(next(readings)))
    import logging
    with caplog.at_level(logging.INFO, logger="nse_momentum"):
        logger = logging.getLogger("nse_momentum")
        logger.addHandler(caplog.handler)
        try:
            for i in range(6):
                metrics.memory_checkpoint(f"page:p{i}")
        finally:
            logger.removeHandler(caplog.handler)
    # The app's logger may not propagate, hence the handler; dedupe in case it does.
    lines = list(dict.fromkeys(r.getMessage() for r in caplog.records if "Memory peak" in r.getMessage()))
    # 100 (first), 160 (+60), 230 (+70); 120, 170, 231 are under the 50 MB step.
    assert [line.split(" at ")[1].split(" ")[0] for line in lines] == ["page:p0", "page:p2", "page:p4"]


def test_memory_facts_reach_the_page_for_the_probe():
    metrics.reset_for_tests()
    metrics.memory_checkpoint("unit")
    assert "memory_checkpoints" in metrics.public_snapshot()["facts"]


# ── One backtest at a time (S65) ─────────────────────────────────────────────

def test_gated_work_runs_one_at_a_time():
    active, peak = [0], [0]
    lock = threading.Lock()

    @compute_gate.serialised
    def work():
        with lock:
            active[0] += 1
            peak[0] = max(peak[0], active[0])
        time.sleep(0.05)
        with lock:
            active[0] -= 1

    threads = [threading.Thread(target=work) for _ in range(6)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert peak[0] == 1
    assert not compute_gate.busy()


def test_busy_is_true_only_while_work_runs():
    started, release = threading.Event(), threading.Event()

    @compute_gate.serialised
    def work():
        started.set()
        release.wait(2)

    t = threading.Thread(target=work)
    t.start()
    started.wait(2)
    assert compute_gate.busy()
    release.set()
    t.join()
    assert not compute_gate.busy()


def test_the_gate_is_reentrant():
    @compute_gate.serialised
    def inner():
        return 1

    @compute_gate.serialised
    def outer():
        return inner() + 1

    assert outer() == 2


def test_a_cache_hit_is_not_queued_behind_a_running_backtest():
    """The gate sits UNDER st.cache_data, so it is taken only on a miss.

    The hit must return while the other run still holds the gate (S264 T02-010: a
    0.5 s wall-clock bound stood for this). A queued hit could only return after the
    long run let go, so the long run being alive and the gate busy prove it was not."""
    import streamlit as st

    calls = []

    @st.cache_data(max_entries=4)
    @compute_gate.serialised
    def work(key: str):
        calls.append(key)
        return key

    assert work("a") == "a"
    started, release = threading.Event(), threading.Event()

    @compute_gate.serialised
    def long_run():
        started.set()
        release.wait(10)

    t = threading.Thread(target=long_run)
    t.start()
    assert started.wait(10)
    try:
        assert work("a") == "a"
        held = t.is_alive() and compute_gate.busy()
    finally:
        release.set()
        t.join()
    assert held, "the cache hit waited for the running computation"
    assert calls == ["a"]


def test_run_backtest_is_gated_under_its_cache():
    """The cache is the outer wrapper and the gate the one inside it (read from the
    function, S264 T02-010: this sliced the decorator lines out of the source)."""
    from src.engine.backtester import run_backtest

    def _gated():
        return None

    gate_code = compute_gate.serialised(_gated).__code__
    assert type(run_backtest).__name__ == "CachedFunc", "run_backtest is not cached at the top"
    assert run_backtest.__wrapped__.__code__ is gate_code, "the gate is not directly under the cache"
    assert run_backtest.__wrapped__.__wrapped__.__name__ == "run_backtest"


def test_the_cache_key_still_follows_run_backtests_own_code():
    """st.cache_data hashes the function's source; through functools.wraps it
    must still be run_backtest's body, or a code change would serve old results."""
    import inspect

    from src.engine.backtester import run_backtest

    assert "Executes a walk-forward momentum backtest" in inspect.getsource(run_backtest.__wrapped__)
    assert run_backtest.__wrapped__.__name__ == "run_backtest"


# ── The sweep left the page (owner, 9 Oct 2026) ─────────────────────────────

def test_the_backtest_page_runs_no_parameter_sweep():
    """Removed from the web app: heavy on the shared server and easy to fit to
    noise. The engine itself was deleted in S212 (owner, 23 Nov 2026)."""
    src = (ROOT / "src" / "ui" / "views" / "backtest_view.py").read_text(encoding="utf-8")
    assert "run_parameter_sweep" not in src and "parameter_sweep" not in src.split("\n# The parameter sweep was removed")[0]


# ── The backtest's 52-week high (production OOM, 8 Oct 2026) ─────────────────

def test_the_rolling_high_does_not_pin_its_window():
    """run_backtest keeps one of these per signal date for the whole run."""
    import tracemalloc

    import numpy as np
    import pandas as pd

    from src.engine.backtester import _rolling_high_at

    prices = pd.DataFrame(np.random.default_rng(0).random((600, 400)),
                          index=pd.bdate_range("2020-01-01", periods=600))
    tracemalloc.start()
    kept = {i: _rolling_high_at(prices, i) for i in range(300, 600, 10)}
    retained, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    window_bytes = 252 * 400 * 8
    assert retained < 3 * window_bytes, (
        f"{len(kept)} kept highs retain {retained / 1e6:.1f} MB: each is pinning its "
        "252-row rolling frame again"
    )


def test_the_rolling_high_values_are_unchanged():
    import numpy as np
    import pandas as pd

    from src.engine.backtester import _rolling_high_at

    prices = pd.DataFrame(np.random.default_rng(1).random((400, 30)),
                          index=pd.bdate_range("2020-01-01", periods=400))
    prices.iloc[50:80, 3] = np.nan
    full = prices.rolling(252, min_periods=126).max()
    for idx in (130, 251, 252, 399):
        pd.testing.assert_series_equal(_rolling_high_at(prices, idx), full.iloc[idx], check_names=False)


# ── Freed memory goes back to the system (src/core/memory.py) ────────────────

def test_release_freed_memory_never_raises_and_reports_its_time(monkeypatch):
    """It calls malloc_trim(0) and returns the seconds taken; a trim that raises gives None, and a
    platform without malloc_trim gives None (S264 T02-010: "never raises" was not exercised and a
    1 s wall-clock bound stood for "fast"; the bound kept on the real call is a hang guard)."""
    import platform

    from src.core import memory

    trimmed = []
    monkeypatch.setattr(memory, "_malloc_trim", lambda: trimmed.append)
    took = memory.release_freed_memory()
    assert trimmed == [0] and isinstance(took, float) and took >= 0

    def refuses(_pad):
        raise OSError("no trim here")

    monkeypatch.setattr(memory, "_malloc_trim", lambda: refuses)
    assert memory.release_freed_memory() is None
    monkeypatch.setattr(memory, "_malloc_trim", lambda: None)
    assert memory.release_freed_memory() is None
    monkeypatch.undo()

    took = memory.release_freed_memory()
    if platform.system() == "Linux" and platform.libc_ver()[0] == "glibc":
        assert took is not None and took < 5.0
    else:
        assert took is None


def test_release_freed_memory_returns_what_a_thread_freed():
    """The production pattern: work on a short-lived thread, freed into its arena.

    Measured in a fresh interpreter (S322 G8): which arena the thread gets, and so what it leaves resident, depends
    on everything the process ran before. In the suite it left 27 MB once in 13 runs; with MALLOC_ARENA_MAX=1 it
    leaves 47; alone, 110."""
    import os
    import platform
    import subprocess
    import sys

    if not (platform.system() == "Linux" and platform.libc_ver()[0] == "glibc"):
        pytest.skip("glibc only")
    env = {k: v for k, v in os.environ.items() if not k.startswith("MALLOC_") and k != "GLIBC_TUNABLES"}
    run = subprocess.run([sys.executable, "-c", _THREAD_ARENA_PROBE], cwd=ROOT, env=env, capture_output=True,
                         text=True, timeout=120)
    assert run.returncode == 0, run.stderr[-2000:]
    left, returned = map(int, run.stdout.split()[-2:])
    # Measured 3 Dec 2026 (glibc, Linux): the thread leaves ~110 MB resident and the release returns ~108.
    assert left >= 50, f"the thread left {left} MB in its arena: the premise of this test is gone"
    assert returned >= left / 2, f"left {left} MB, the release returned {returned} MB"


# Prints the MB a finished thread left resident and the MB the release then returned.
_THREAD_ARENA_PROBE = """
import threading
import numpy as np
from src.core import memory

def rss_mb():
    with open("/proc/self/status") as fh:
        return next(int(line.split()[1]) // 1024 for line in fh if line.startswith("VmRSS"))

def small_work():
    blocks = [np.ones(8_000) for _ in range(4_000)]  # 4k x 64 KB = ~256 MB
    del blocks

# Start from trimmed arenas, so what the thread leaves behind is its own (S264 T02-010: the test
# asserted only that resident memory did not grow, which a release that returned nothing meets).
memory.release_freed_memory()
base = rss_mb()
t = threading.Thread(target=small_work)
t.start()
t.join()
before = rss_mb()
memory.release_freed_memory()
print(before - base, before - rss_mb())
"""


def test_every_page_run_ends_with_a_release(offline_market_data, monkeypatch):
    """The real app is run and the order of its calls read (S264 T02-010: this compared
    two offsets in app.py's text)."""
    from streamlit.testing.v1 import AppTest

    from src.core import memory

    events: list[str] = []
    checkpoint = metrics.memory_checkpoint
    monkeypatch.setattr(metrics, "memory_checkpoint", lambda label: events.append(label) or checkpoint(label))
    monkeypatch.setattr(memory, "release_freed_memory", lambda: events.append("release") or 0.0)
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120).run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    pages = [i for i, e in enumerate(events) if e.startswith("page:")]
    assert pages, events
    assert "release" in events[pages[-1] + 1:], events


def test_the_gate_knows_whose_computation_holds_it(monkeypatch):
    """With one reader the gate is usually held by that reader's own abandoned
    rerun; the page must not call it 'another reader's'."""
    started, release = threading.Event(), threading.Event()
    sessions = iter(["session-A", "session-B"])
    monkeypatch.setattr(compute_gate, "current_session", lambda: next(sessions))

    @compute_gate.serialised
    def work():
        started.set()
        release.wait(2)

    t = threading.Thread(target=work)
    t.start()
    started.wait(2)
    assert compute_gate.holder() == "session-A"
    release.set()
    t.join()
    assert compute_gate.holder() is None


class _Slot:
    """Stands in for the st.empty() the page shows its queued message in."""

    def __init__(self):
        self.shown: list[tuple[str, str]] = []

    def warning(self, body, **_):
        self.shown.append(("warning", body))

    def info(self, body, **_):
        self.shown.append(("info", body))

    def empty(self):
        self.shown.append(("empty", ""))


def _queued_message(monkeypatch, *, busy, holder, me):
    """What the page's own run (backtest_view._run) shows while the gate is in the given state."""
    import streamlit as st

    from src.ui.views import backtest_view as bv

    slot = _Slot()
    monkeypatch.setattr(st, "empty", lambda: slot)
    monkeypatch.setattr(bv, "run_backtest", lambda *a, **k: {"ran": True})
    monkeypatch.setattr(bv, "engine_kwargs", lambda s: {})
    monkeypatch.setattr(bv.compute_gate, "busy", lambda: busy)
    monkeypatch.setattr(bv.compute_gate, "holder", lambda: holder)
    monkeypatch.setattr(bv.compute_gate, "current_session", lambda: me)
    close = pd.DataFrame({"A": [1.0, 2.0]}, index=pd.bdate_range("2026-01-01", periods=2))
    h = {"close": close, "close_fingerprint": "probe", "traded_value": None, "membership": {},
         "sector_map": {}, "months": None, "start": pd.Period("2026-01", "M"), "floor": 0.0}
    assert bv._run({}, h, pd.Series(dtype=float), 0.10, 0.30) == {"ran": True}
    return slot.shown


def test_the_queued_message_is_amber_and_names_whose_run_it_is(monkeypatch):
    """The page's run is called with the gate held (S264 T02-010: this grepped the view's source)."""
    mine = _queued_message(monkeypatch, busy=True, holder="session-A", me="session-A")
    theirs = _queued_message(monkeypatch, busy=True, holder="session-B", me="session-A")
    idle = _queued_message(monkeypatch, busy=False, holder=None, me="session-A")
    assert [k for k, _ in mine] == [k for k, _ in theirs] == ["warning", "empty"]      # amber, then cleared
    assert "Your previous settings are still computing" in mine[0][1]
    assert "Another reader's backtest is computing" in theirs[0][1]
    assert idle == [("empty", "")]


def test_app_puts_pyarrow_on_the_system_allocator_at_import():
    # TODO S64 (13 Oct 2026): ~85 MB lower peaks with 4 readers, output identical.
    import pyarrow as pa

    from src.core.memory import use_system_arrow_pool

    before = pa.default_memory_pool()
    try:
        assert use_system_arrow_pool() == "system"
        assert pa.default_memory_pool().backend_name == "system"
    finally:
        pa.set_memory_pool(before)
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert src.index("use_system_arrow_pool()") < src.index("from src.engine")
