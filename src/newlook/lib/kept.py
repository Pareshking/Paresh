"""A page's figures, made once for each state of what they are read from, and at hand before app.py has loaded anything.

    KEPT = Kept("dashboard", version)           # version(): a name for everything the figures are made from; it must be cheap
    def figures(site): return KEPT.figures(lambda: make(site))
    kept = KEPT.ready                           # frame.py asks for it first thing in a run

In memory they outlive a pull of new code, on the machine's disk a restart (src/core/disk_memo.py). When the prices are new, the last figures
are shown at once, under their date and with a line that newer ones are on their way (frame.py, `early`), and the new ones follow. Figures
made by other code than today's are never shown: the page's script may not know their form.
"""
from __future__ import annotations

import hashlib
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from src.core import code_reload, disk_memo
from src.core.logger import logger

ROOT = Path(__file__).resolve().parents[3]
SLOT = "page"


def form(root: Path = ROOT) -> str:
    """A name for the form the figures have: the code that makes them. A change of a page's script or words alone does not alter them."""
    h = hashlib.sha256()
    for p in sorted((root / "src" / "newlook").rglob("*.py")):
        h.update(p.read_bytes() + b"\0")
    return h.hexdigest()


class Kept:
    def __init__(self, page: str, version: Callable[[], str]):
        self.name, self.version, self.form = f"newlook_{page}", version, form()
        self.made: dict[str, tuple[str, dict]] = code_reload.PERSISTENT.setdefault("newlook_made", {})
        self.parts: dict[str, tuple[str, dict]] = code_reload.PERSISTENT.setdefault("newlook_parts", {})
        self.lock = code_reload.PERSISTENT.setdefault("newlook_locks", {}).setdefault(page, threading.Lock())

    def _key(self) -> str:
        """What the figures are made from and the code that makes them: figures kept under a key are never of another form."""
        return disk_memo.digest(self.version(), self.form)

    def _last(self) -> tuple[str, dict] | None:
        """(key, {form, data}) of the newest figures of this page."""
        held = self.made.get(self.name)
        if held is None and (held := disk_memo.newest(self.name, SLOT)) is not None:
            self.made.setdefault(self.name, held)
        return held if held is not None and held[1].get("form") == self.form else None

    def ready(self) -> tuple[dict, bool] | None:
        """(the newest figures, whether they are of what the site holds now); None when there are none yet."""
        held = self._last()
        return None if held is None else (held[1]["data"], held[0] == self._key())

    def figures(self, make: Callable[[], dict], first: Callable[[], dict] | None = None, show: Callable[[dict], Any] | None = None) -> dict:
        """The figures of what the site holds now. Two readers at once wait for one count, they do not make two. `first`: a part that is
        made sooner, for `show` to put before a reader who has nothing yet; the second reader gets it while he waits."""
        key, seen = self._key(), show is None

        def part() -> None:
            nonlocal seen
            held = self.parts.get(self.name)
            if not seen and held is not None and held[0] == key:
                seen = True
                show(held[1])
        while not self.lock.acquire(timeout=.25):
            part()
        try:
            held = self._last()
            if held is None or held[0] != key:
                part()
                if not seen and first is not None:
                    self.parts[self.name] = (key, first())
                    part()
                held = (key, disk_memo.get(self.name, key, lambda: {"form": self.form, "data": make()}, slot=SLOT))
                self.made[self.name] = held
                self.parts.pop(self.name, None)
                logger.info("New look: the figures of %s are made.", self.name)
        finally:
            self.lock.release()
        return held[1]["data"]
