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

_HERE = threading.local()


@contextmanager
def together():
    """One making, in this thread. A making inside another shares with it."""
    if getattr(_HERE, "held", None) is not None:
        yield
        return
    _HERE.held = {}
    try:
        yield
    finally:
        _HERE.held = None


def of(key: Hashable | None, make: Callable[[], Any]) -> Any:
    """`key` None: nothing names what `make` reads, so it is made."""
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
