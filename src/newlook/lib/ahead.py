"""The site counts its pages by itself after a start, so that no reader waits for a count (S440).

Before, a page was counted when somebody opened it: after a restart without the night's figures the first reader of each page waited 40 to 47 seconds
(the test host, 2 January 2027). Now one thread of the process goes through ORDER, one page at a time, by the same calls as a reader's visit
(each page's own `figures`, lib/kept.py): figures that stand, or the night's of exactly what the site holds (lib/night.py), are left or taken, and only what
is missing is counted.

A reader goes first. It begins when nobody waits, so the first page after a start is not held up; while somebody waits, for a page or at the gate
(src/engine/compute_gate.py), it stands still, and a count that is under way is given up at its next step (`once.step`) unless he waits for that very page.
What it had read of the lists stays at hand (lib/at_hand.py), so beginning again costs little.

It ends by itself when new code is on the disk or loaded, when the switch is turned off, and when the process holds too much for another page.
A run of a page looks at most once a minute whether there is anything to do. With the switch off this file is never imported (src/core/new_look.py); with
NEW_LOOK_AHEAD = "off", in the app's secrets or the environment, nothing is counted ahead and every page is counted when it is opened, as before.
"""
from __future__ import annotations

import gc
import importlib
import os
import sys
import threading
import time
from types import SimpleNamespace
from typing import Any

from src.core import code_reload, memory, new_look, once
from src.core import startup_metrics as metrics
from src.core.logger import logger
from src.engine import compute_gate

ORDER = ("dashboard", "portfolio", "actions", "screener", "market", "sectors", "indices", "stock", "backtest", "watchlist", "data", "guide")
OFF_ENV = "NEW_LOOK_AHEAD"
AGAIN_S = 60            # so long after a round nobody looks again
QUIET_S = 1.5           # nobody has waited for so long: the first page is on its way to its reader
LOOK_S = .25
FULL_MB = 1150          # a page needs up to 450 MB more than what stands; the host gives 2.7 GB, and at 1.8 GB every cache is dropped (src/core/memory.py)
_STATE: dict[str, Any] = code_reload.PERSISTENT.setdefault("newlook_ahead", {"thread": None, "of": None, "ended": None})
_WAIT: dict[threading.Thread, str] = code_reload.PERSISTENT.setdefault("newlook_waiting", {})      # a reader's run -> the page he waits for
_START = code_reload.PERSISTENT.setdefault("newlook_locks", {}).setdefault("ahead", threading.Lock())
_ME = object()          # another one each time this file is loaded: the round of the code before sees that it is over


class Stopped(BaseException):
    """A count given up half way. Not an Exception: a page goes on without a part that failed, and would be kept with a hole in it."""


# ── who waits ─────────────────────────────────────────────────────────────────

def waits(page: str) -> None:
    """This run has nothing newest to show yet: it reads the prices and counts `page`. Forgotten with its thread when the reader leaves."""
    _WAIT[threading.current_thread()] = page


def served() -> None:
    _WAIT.pop(threading.current_thread(), None)


def waited_for() -> set[str]:
    for run in [t for t in list(_WAIT) if not t.is_alive()]:
        _WAIT.pop(run, None)
    return set(_WAIT.values())


# ── the round ─────────────────────────────────────────────────────────────────

def begin() -> None:
    """Asked by every run of a new page. One thread in the process, whoever asks and however many."""
    if os.environ.get(OFF_ENV, "").strip().lower() == "off":
        return
    now = time.monotonic()
    with _START:
        before = _STATE["thread"]
        mine = _STATE["of"] is _ME
        if mine and ((before is not None and before.is_alive()) or (_STATE["ended"] is not None and now - _STATE["ended"] < AGAIN_S)):
            return
        _STATE.update(of=_ME, thread=threading.Thread(target=_run, args=(before,), name="newlook-ahead", daemon=True))
        _STATE["thread"].start()


def _run(before: threading.Thread | None) -> None:
    try:
        if before is not None:
            before.join(120)        # the round of the code before gives up at its next step; whatever it still holds, the gate is one
        _round()
    except Exception:  # noqa: BLE001 - the pages are then counted as they are opened
        logger.exception("New look: the pages could not be counted ahead.")
    finally:
        if _STATE["of"] is _ME:
            _STATE["ended"] = time.monotonic()


def over() -> bool:
    """Whether this round is of code that is no longer the site's."""
    return _STATE["of"] is not _ME or sys.modules.get(code_reload.__name__) is not code_reload or code_reload.changed()


def _free() -> bool:
    return not waited_for() and not compute_gate.busy() and not compute_gate.waiting()


def _quiet(since: list[float]) -> bool:
    """True when nobody has waited for QUIET_S (`since`: when somebody last did); False when the round is over."""
    while not over():
        if not _free():
            since[0] = time.monotonic()
        elif time.monotonic() - since[0] >= QUIET_S:
            return new_look.position() != new_look.OFF
        time.sleep(LOOK_S)
    return False


def _watch(page: str):
    """Asked at each step of a count (once.step): gives it up for new code, and for a reader who waits for something else."""
    asked = [time.monotonic()]

    def ask() -> None:
        if time.monotonic() - asked[0] < LOOK_S:
            return
        asked[0] = time.monotonic()
        people = waited_for()
        if over() or (page not in people and (people or compute_gate.waiting())):
            raise Stopped
    return ask


def _site() -> SimpleNamespace:
    """What app.py hands a page, with no list loaded: the page reads the lists itself (lib/systems.py), on the site's own settings. `show`: no
    part is made sooner than the rest, as nobody waits for one and it is work done twice."""
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.loaders.price_loader import fetch_benchmark_history
    return SimpleNamespace(system=None, ranking=None, prices=None, deep_prices=None, volume=None, weights=DEFAULT_LOOKBACK_WEIGHTS, show=None,
                           benchmark=lambda: fetch_benchmark_history(period="5y"))


def _room() -> bool:
    """Whether another page fits: what the last one left behind goes back first, then the lists."""
    from src.newlook.lib import at_hand
    for let_go in (lambda: None, at_hand.let_go):
        let_go()
        gc.collect()
        memory.release_freed_memory()
        if (memory.resident_mb() or 0) < FULL_MB:
            return True
    return False


def _one(page: str) -> str:
    """"stands", "coming" (the night's are on their way) or "counted"."""
    from src.newlook.lib import kept, pieces
    with code_reload.app_import_guard():
        m = importlib.import_module(f"src.newlook.figures.{page}")
    its = getattr(m, "KEPT", None)
    if its is not None or page == "stock":
        held = m.kept() if its is None else pieces.ready(its)
        if held is not None and held[1]:
            return "stands"
        said = (m.newer if its is None else its.newer)()
        if said == kept.COMING:
            return "coming"
        if said == kept.HERE and (its is None or pieces.ready(its) is not None):
            return "stands"
    with once.watched(_watch(page)):
        m.figures(_site())
    return "counted"


def _round() -> None:
    from src.newlook.lib import at_hand
    started, counted, left = time.monotonic(), [], list(ORDER)
    since = [started]
    while left and _quiet(since):
        if not _room():
            logger.warning("New look: %d MB are held, so these pages are not counted ahead: %s.", memory.resident_mb() or 0, ", ".join(left))
            left = []
            break
        page = left[0]
        try:
            if _one(page) == "counted":
                counted.append(page)
        except Stopped:
            logger.info("New look: the count of %s is given up for the moment.", page)
            continue                    # begun again when nobody waits, or not at all when new code is here (`_quiet`)
        except Exception:  # noqa: BLE001 - its reader gets what he always got
            logger.exception("New look: the figures of %s could not be counted ahead.", page)
        left.pop(0)
    if left:
        logger.info("New look: the counting ahead ends with %d pages left: new code is here, or the switch was turned off.", len(left))
    at_hand.let_go()
    gc.collect()
    memory.release_freed_memory()
    if counted:
        metrics.note("newlook_ahead", f"{len(counted)} pages in {time.monotonic() - started:.0f} s")
        logger.info("New look: %d pages were counted ahead in %.0f s (%s); %s MB are held.", len(counted), time.monotonic() - started, ", ".join(counted), memory.resident_mb())
