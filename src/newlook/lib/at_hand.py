"""What several pages read and work out, kept for the next page for a while (S440).

After a start the pages are made one after another, and each read the three lists with their prices anew, ranked two of them and worked out the names and the
changes of every share: about a quarter of the whole work, done six times. `of` gives a page what the one before it left, as long as `state`, a name for
everything it is made from, is the same. All is let go HOLD_S after the last page that asked, or when a round is over (lib/ahead.py): the lists with their
prices are some 40 MB each. Who gets a table of it copies it before he writes into it, as with src/core/once.py.
"""
from __future__ import annotations

import threading
import time
from collections.abc import Callable, Hashable
from typing import Any

from src.core import code_reload, memory, once

HOLD_S = 120
FULL_MB = 1300          # a process that holds more keeps nothing for the next page: that page reads it again, as before
_HELD: dict[str, tuple[Hashable, Any]] = code_reload.PERSISTENT.setdefault("newlook_at_hand", {})       # name -> (state, the thing); another code is another state
_CLOCK: dict[str, Any] = code_reload.PERSISTENT.setdefault("newlook_at_hand_clock", {"used": 0.0, "thread": None})


def there(name: str, state: Hashable, good: Callable[[Any], bool] = lambda thing: True) -> Any | None:
    """What is held under `name`, when it is of `state` and still `good`; else None, and what was held is let go before another is read."""
    held = _HELD.get(name)
    if held is None or held[0] != state or not good(held[1]):
        _HELD.pop(name, None)
        return None
    _used()
    return held[1]


def of(name: str, state: Callable[[], Hashable], read: Callable[[], Any], good: Callable[[Any], bool] = lambda thing: True) -> Any:
    now = state()
    thing = there(name, now, good)
    if thing is None:
        thing = read()
        # not when something was missing, or new things came in while it was read
        if thing is not None and good(thing) and once.whole() and state() == now and (memory.resident_mb() or 0) < FULL_MB:
            _HELD[name] = (now, thing)
            _used()
    return thing


def let_go() -> None:
    _HELD.clear()


def _used() -> None:
    _CLOCK["used"] = time.monotonic()
    if (before := _CLOCK["thread"]) is None or not before.is_alive():
        _CLOCK["thread"] = threading.Thread(target=_wait, name="newlook-at-hand", daemon=True)
        _CLOCK["thread"].start()


def _wait() -> None:
    while _HELD:
        left = _CLOCK["used"] + HOLD_S - time.monotonic()
        if left <= 0:
            let_go()
            memory.release_freed_memory()
            return
        time.sleep(min(left, 5))
