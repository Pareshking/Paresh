"""What the making of one page reads in several places, read once (S393).

After a restart the Screener read the same quarterly results twice, put NSE's closes in order six times over (twice for each of the three lists) and
read the first list again for the other two: each place asks for what it needs, and none knows of the other. Inside `together()` the answer of `of`
is held and given to the next one who asks under the same key; when the block ends everything is let go. So nothing can grow old, and a server that
makes no page holds nothing of it. Outside such a block, and in every other thread, `of` only calls `make`.

An answer is shared: who gets a table of it copies it before he writes into it (`frame.copy(deep=False)` is enough, pandas copies on write).
"""
from __future__ import annotations

import threading
from collections.abc import Callable, Hashable
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from src.core import code_reload

# On `sys` (code_reload.PERSISTENT), as what is being made outlives a pull: this module is loaded anew then, and what a making loads after it
# would know nothing of what the making holds already, read all of it again, and tell nobody that something was missing (S427).
_HERE = code_reload.PERSISTENT.setdefault("once", {}).setdefault("here", threading.local())


@contextmanager
def together():
    """One making, in this thread. A making inside another shares with it."""
    if getattr(_HERE, "held", None) is not None:
        yield
        return
    _HERE.held, _HERE.missing = {}, False
    try:
        yield
    finally:
        _HERE.held = None


def amiss() -> None:
    """Said where a making goes on without something that could not be read, a list or a book: what comes of it is not kept as if it were
    whole (src/newlook/lib/kept.py). 2 January 2027: new code came while the Screener was being made, one list could not be read for a
    moment, and every later reader was told so until the next prices (S427)."""
    _HERE.missing = True


def whole() -> bool:
    """Whether nothing was missing so far in this making; outside one nothing is."""
    return getattr(_HERE, "held", None) is None or not _HERE.missing


@contextmanager
def watched(ask: Callable[[], None] | None):
    """Makings begun in this thread ask `ask` at each step, and it may raise to give them up (src/newlook/lib/ahead.py)."""
    before, _HERE.ask = getattr(_HERE, "ask", None), ask
    try:
        yield
    finally:
        _HERE.ask = before


def asked() -> Callable[[], None] | None:
    """What this thread's makings ask, for a thread that goes on with one of them (src/newlook/lib/kept.py, Apart)."""
    return getattr(_HERE, "ask", None)


def step() -> None:
    """A place at which a making can be given up: nothing is half written here."""
    if (ask := asked()) is not None:
        ask()


def of(key: Hashable | None, make: Callable[[], Any]) -> Any:
    """`key` None: nothing names what `make` reads, so it is made."""
    step()
    held = getattr(_HERE, "held", None)
    if held is None or key is None:
        return make()
    if key not in held:
        held[key] = make()
    return held[key]


def file(path: Path | str, read: Callable[[Any], Any]) -> Any:
    """`read(path)`, for as long as the file stays the one it is. OSError when it is not there."""
    at = Path(path).stat()
    return of((str(path), at.st_mtime_ns, at.st_size), lambda: read(path))
