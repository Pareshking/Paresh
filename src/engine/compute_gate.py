"""One heavy computation at a time, process-wide (TODO S65).

Streamlit runs every session's script on its own thread in one process, so
two readers starting backtests at once each hold a walk-forward's working set
together. The owner's call (8 Oct 2026): serialise them, and tell the reader
who waits rather than risk the container's memory limit.

`serialised` wraps the body of a computation. Put it UNDER @st.cache_data, so
the gate is taken only on a cache miss: a reader whose result is already
cached is never queued behind another reader's run. A sweep takes it once per
combination, so other readers interleave with a long sweep instead of waiting
for all of it.

`busy()` is a hint for the UI ("a backtest is running"), read without locking;
it can be stale by the time the caller acts, which only means the message
shows when no wait follows, or the wait comes without the message.
"""

from __future__ import annotations

import functools
import threading
import time
from contextlib import contextmanager

from src.core import code_reload
from src.core import startup_metrics as metrics
from src.core.logger import logger

# Re-entrant: a gated computation that calls another (nested backtests) must
# not deadlock on its own thread.
# It outlives an update, as what computes behind it does: this module is loaded anew then, and with a gate of its own each update's code computed
# beside that of the updates before it (load trial, 2 Jan 2027: four grounds of the stock page at once, 4,028 MB at the most).
_STATE: dict = code_reload.PERSISTENT.setdefault("compute_gate", {"gate": threading.RLock(), "count": threading.Lock(), "running": 0, "waiting": 0, "holder": None, "thread": None})
_GATE, _count_lock = _STATE["gate"], _STATE["count"]
# The Streamlit session whose computation holds the gate, so the page can tell
# a reader "your previous settings are still computing" from "another reader's
# backtest is". Streamlit abandons a rerun when a widget changes but cannot stop
# a backtest mid-calculation, so with ONE reader the gate is often held by that
# reader's own earlier settings (seen on production, 9 Oct 2026).
# _STATE["holder"]: that session; _STATE["thread"]: the thread that holds the gate.
# A computation waiting this long for the gate says so in the log, and again
# each time this passes, so a hung holder shows while it hangs instead of
# only after it ends (S264 C04-033). The wait itself is unchanged.
WAIT_NOTE_S = 30.0


def busy() -> bool:
    return _STATE["running"] > 0


def waiting() -> int:
    """How many computations wait for the gate now."""
    return _STATE["waiting"]


def holder() -> str | None:
    """Session id of the computation holding the gate, if it ran in a session."""
    return _STATE["holder"] if busy() else None


def current_session() -> str | None:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        ctx = get_script_run_ctx(suppress_warning=True)
        return ctx.session_id if ctx is not None else None
    except Exception:  # noqa: BLE001 - outside Streamlit (scripts, tests)
        return None


def mine() -> bool:
    """Whether this thread holds the gate already: what it computes next waits for nobody."""
    return _STATE["thread"] == threading.get_ident()


@contextmanager
def turn(name: str = "A computation", meanwhile=None, every: float = 0.5):
    """Hold the gate for a block. `serialised` takes it for one computation; a run that starts before 2010 takes it from the
    building of its price frame on (S334), so readers who wait do not each hold a frame of 27 years while they do. `meanwhile` is
    called every `every` seconds of the waiting; it may raise to give the place up (a reader's own test: src/newlook/own_test.py)."""
    waited = noted = time.perf_counter()
    with _count_lock:
        _STATE["waiting"] += 1
    try:
        while not _GATE.acquire(timeout=every if meanwhile else WAIT_NOTE_S):
            if meanwhile:
                meanwhile()
                if time.perf_counter() - noted < WAIT_NOTE_S:
                    continue
                noted = time.perf_counter()
            logger.warning("%s has waited %.0f s for the compute gate (held by session %s).",
                           name, time.perf_counter() - waited, _STATE["holder"] or "outside a session")
    finally:
        with _count_lock:
            _STATE["waiting"] -= 1
    try:
        waited = time.perf_counter() - waited
        if waited > 0.5:
            metrics.incr("compute_gate_waits")
            metrics.note("compute_gate_last_wait_s", round(waited, 2))
        with _count_lock:
            outer = _STATE["holder"], _STATE["thread"]
            _STATE.update(running=_STATE["running"] + 1, holder=current_session(), thread=threading.get_ident())
        try:
            yield
        finally:
            with _count_lock:
                _STATE.update(running=_STATE["running"] - 1, holder=outer[0], thread=outer[1])
    finally:
        _GATE.release()


def serialised(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        with turn(getattr(func, "__qualname__", "A computation")):
            return func(*args, **kwargs)
    return wrapper
