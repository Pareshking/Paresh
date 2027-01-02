"""A page's figures, made once for each state of what they are read from, and at hand before app.py has loaded anything.

    KEPT = Kept("dashboard", version)           # version(): a name for everything the figures are made from; it must be cheap
    def figures(site): return KEPT.figures(lambda: make(site))
    kept = KEPT.ready                           # frame.py asks for it first thing in a run

In memory they outlive a pull of new code, on the machine's disk a restart (src/core/disk_memo.py). When the prices are new, the last figures
are shown at once, under their date and with a line that newer ones are on their way (frame.py, `early`), and the new ones follow. Figures
made by other code than today's are never shown: the page's script may not know their form.

Figures the nightly job made of exactly what the site holds are taken before any are made here (lib/night.py). What is made here is made one page
at a time, behind the gate a reader's own Backtest test waits at too (src/engine/compute_gate.py): each needs several hundred MB (S393).
"""
from __future__ import annotations

import hashlib
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from src.core import code_reload, disk_memo, once
from src.core import startup_metrics as metrics
from src.core.logger import logger
from src.engine import compute_gate
from src.newlook.lib import night, version

ROOT = Path(__file__).resolve().parents[3]
SLOT = "page"
AMISS_S = 300          # figures made while something could not be read stand this long, then they are made again
_AMISS: dict[str, tuple[int, float]] = code_reload.PERSISTENT.setdefault("newlook_amiss", {})     # name -> (times within three hours, the last)


def form(root: Path = ROOT) -> str:
    """A name for the form the figures have: the code that makes them. A change of a page's script or words alone does not alter them."""
    h = hashlib.sha256()
    for p in sorted((root / "src" / "newlook").rglob("*.py")):
        h.update(p.read_bytes() + b"\0")
    return h.hexdigest()


def code() -> str:
    """The part of every name that is not data: figures of another evening may stand for a while when the same code made them, others may not."""
    return disk_memo.digest(disk_memo.code_fingerprint(), form(), version.tools())


def stand_for(name: str) -> float:
    """Seconds that figures with something missing stand: five minutes, twice as long each time it happens again within three hours, an hour at most.
    What is missing for a moment is back soon; what is missing all day would have the page made anew every five minutes, a minute's work each."""
    times, last = _AMISS.get(name, (0, 0.0))
    times = times + 1 if times and time.monotonic() - last < 3 * 3600 else 1
    _AMISS[name] = (times, time.monotonic())
    return min(AMISS_S * 2 ** (times - 1), 3600)


class Apart:
    """A count in a thread of its own. A reader who leaves takes his script with him, and Streamlit ends it at its next call: the count would be
    lost and the next reader's begin anew (the Guide on 1 January 2027: eight readers, eight beginnings). `after` is called when it has ended."""
    def __init__(self, count: Callable[[], Any], after: Callable[[], None] = lambda: None):
        self._over, self._got, self._fault = threading.Event(), None, None
        asked = once.asked()

        def run() -> None:
            try:
                with once.watched(asked):
                    self._got = count()
            except BaseException as exc:  # noqa: BLE001 - handed to the reader who waits
                self._fault = exc
            finally:
                after()
                self._over.set()
        threading.Thread(target=run, name="newlook-count", daemon=True).start()

    def done(self, wait: float) -> bool:
        return self._over.wait(wait)

    def result(self) -> Any:
        self._over.wait()
        if self._fault is not None:
            raise self._fault
        return self._got


HERE, COMING = "here", "coming"         # what Kept.newer says


class Kept:
    def __init__(self, page: str, name: Callable[[], str]):
        self.page, self.name, self.version, self.form = page, f"newlook_{page}", name, form()
        self.run = threading.local()                # .began: the name the figures had when this run began, before app.py read its prices
        self.made: dict[str, tuple[str, dict]] = code_reload.PERSISTENT.setdefault("newlook_made", {})
        self.parts: dict[str, tuple[str, dict]] = code_reload.PERSISTENT.setdefault("newlook_parts", {})
        self.until: dict[str, float] = code_reload.PERSISTENT.setdefault("newlook_until", {})       # only of figures with something missing
        self.lock = code_reload.PERSISTENT.setdefault("newlook_locks", {}).setdefault(page, threading.Lock())

    def _key(self) -> str:
        """What the figures are made from and the code that makes them: figures kept under a key are never of another form."""
        return disk_memo.digest(self.version(), self.form)

    def _began(self) -> str:
        """The name at the beginning of a run; app.py reads its prices after it."""
        self.run.began = key = self._key()
        return key

    def _last(self) -> tuple[str, dict] | None:
        """(key, {form, data}) of the newest figures of this page."""
        held = self.made.get(self.name)
        if held is None and (held := disk_memo.newest(self.name, SLOT)) is not None:
            self.made.setdefault(self.name, held)
        return held if held is not None and held[1].get("form") == self.form else None

    def _stands(self, held: tuple[str, dict] | None, key: str) -> bool:
        """Whether these are the figures of `key`, and not ones with something missing whose time is over."""
        return held is not None and held[0] == key and time.monotonic() < self.until.get(self.name, float("inf"))

    def ready(self) -> tuple[dict, bool] | None:
        """(the newest figures, whether they are of what the site holds now); None when there are none yet."""
        key, held = self._began(), self._last()
        if not self._stands(held, key):             # with something to show R2 is asked after it stands (`newer`)
            held = self._by_night(key, ask=held is None, hold=held is None) or self._of_last_night(held) or held
        return None if held is None else (held[1]["data"], self._stands(held, key))

    def newer(self) -> str:
        """Asked when the last figures stand on the screen: HERE when the night's for what the site holds now have come (`ready` has them then),
        COMING when they can still be on their way, so that nothing is to be made here (lib/night.py), "" when the site is to make them."""
        key, held = self._began(), self._last()
        if self._stands(held, key):
            return HERE
        waits = held is not None and held[1].get("code") == code() and night.coming(self.page, key)
        if self._by_night(key, hold=not waits):
            return HERE
        return COMING if waits or (held is not None and held[1].get("code") == code() and night.coming(self.page, key)) else ""

    def _of_last_night(self, held: tuple[str, dict] | None) -> tuple[str, dict] | None:
        """The night's figures of an evening later than what is held here (after a restart nothing is)."""
        of = night.last(self.page, code(), str(held[1]["data"].get("as_of") or "") if held else "")
        return None if of is None else self._keep(of[0], lambda: of[1])

    def _by_night(self, key: str, ask: bool = True, hold: bool = True) -> tuple[str, dict] | None:
        """The figures the nightly job made under this very name, kept as our own are."""
        data = night.take(self.page, key, ask, hold)
        if data is None:
            return None
        metrics.note(self.name, "of the night")       # read from outside, on the live site: whether the nightly job serves
        return self._keep(key, lambda: data)

    def _keep(self, key: str, make: Callable[[], dict], sure: Callable[[], bool] = lambda: True) -> tuple[str, dict]:
        """`sure`, asked when they are made: whether they are of what `key` names. If not, this reader has them and nobody after him."""
        held = (key, disk_memo.get(self.name, key, lambda: {"form": self.form, "code": code(), "data": make()}, keep=lambda: once.whole() and sure(), slot=SLOT))
        if sure():
            self.made[self.name] = held
            self.until.pop(self.name, None)
            if not once.whole():            # in memory alone, and not for long: a list that could not be read for a moment is no fact of the day (S427)
                self.until[self.name] = time.monotonic() + stand_for(self.name)
        return held

    def instead(self, data: dict) -> dict:
        """`data` in place of the newest figures, here in memory: the same figures in another form (lib/pieces.py)."""
        if (held := self._last()) is not None:
            self.made[self.name] = (held[0], {**held[1], "data": data})
        return data

    def files_again(self) -> None:
        """The files the figures held here name, put in place again when they are the night's (lib/pieces.py)."""
        if (held := self._last()) is not None:
            night.files(self.page, held[0])

    def figures(self, make: Callable[[], dict], first: Callable[[], dict] | None = None, show: Callable[[dict], Any] | None = None) -> dict:
        """The figures of what the site holds now. Two readers at once wait for one count, they do not make two. `first`: a part that is
        made sooner, for `show` to put before a reader who has nothing yet; the second reader gets it while he waits."""
        key, seen = self._key(), show is None
        # new data came between app.py's prices and here: last evening's would be kept under tonight's name, and every later reader told they are the newest
        same = getattr(self.run, "began", key) == key

        def part() -> None:
            nonlocal seen
            held = self.parts.get(self.name)
            if not seen and held is not None and held[0] == key:
                seen = True
                show(held[1])
        while not self.lock.acquire(timeout=.25):
            part()
        work = None
        try:
            held = self._last()
            if not self._stands(held, key):
                held = self._by_night(key)
            if held is None:
                work = Apart(lambda: self._make(key, make, first if not seen else None, lambda: same and self._key() == key), self.lock.release)
        finally:
            if work is None:
                self.lock.release()
        if work is not None:
            while not work.done(.25):
                part()
            held = work.result()
        return held[1]["data"]

    def _make(self, key: str, make: Callable[[], dict], first: Callable[[], dict] | None, sure: Callable[[], bool]) -> tuple[str, dict]:
        with compute_gate.turn(f"New look: the figures of {self.page}"), once.together():
            if first is not None:
                self.parts[self.name] = (key, first())
            held = self._keep(key, make, sure)
        self.parts.pop(self.name, None)
        metrics.note(self.name, "made here")
        logger.info("New look: the figures of %s are made.", self.name)
        return held
