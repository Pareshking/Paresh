"""A reader's own test on the Backtest page: the bench it runs on, and the way there and back (S388).

The browser sends the address of the rules ("1~shares_30~stop_15"), never code; `settings.read` checks all of it. One test runs at a time in the
whole process, on a thread of its own, the others wait in turn. While a reader waits his page asks every second how far it is; who leaves or presses Stop
stops asking, and his place is free. One list's prices are held between two tests, and none ten minutes after the last.

The site computes one heavy thing at a time (src/engine/compute_gate.py): while it makes a page, a test waits and says so, and lets its prices go when both would
be too much; while a test runs, a page waits. A result that is kept waits for nobody."""
from __future__ import annotations

import json
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.core import code_reload
from src.core.logger import logger
from src.core.memory import GUARD_MB, release_freed_memory, resident_mb
from src.engine import compute_gate

GONE_S = 12             # a page that has not asked for so long is closed
IDLE_S = 600            # then the prices are let go
LOOK_S = 0.5            # how often a test that waits for a page looks again
PAGE_MB = 500           # what the making of a page takes beside them: with less room than that they are let go before
USUAL_S = {False: 6, True: 15, "slow": 90}      # until this process has run one; True: its list's prices have to be read first; slow: `slow()`
KEPT = 40               # results, about 15 KB each
WAITING = 6             # more readers than this are sent away with a sentence
LONGEST = 1500          # signs of an address


def slow(r) -> bool:
    """Rules that look at the whole list on most evenings, not once a month: a review every day or two, or a sale on any day whose money buys at once."""
    return 0 < r.every_days <= 2 or (r.between and r.buy_next)


class Stopped(Exception):
    """The reader left or pressed Stop."""


@dataclass
class Job:
    id: str
    text: str
    state: str = "wait"         # wait, run, done, stop, cannot, prices, broke, full
    seen: float = field(default_factory=time.monotonic)
    began: float = 0.0
    part: float = 0.0
    words: str = ""
    result: dict | None = None
    cold: bool = True           # the prices of its list are not at hand
    slow: bool = False

    @property
    def kind(self) -> bool | str:
        return "slow" if self.slow else self.cold

    @property
    def open(self) -> bool:
        return self.state in ("wait", "run")


class Bench:
    def __init__(self, run=None):
        self.run = run or run_one
        self.turn = threading.Condition()
        self.line: list[Job] = []
        self.jobs: OrderedDict[str, Job] = OrderedDict()
        self.kept: OrderedDict[tuple, dict] = OrderedDict()
        self.took: dict[bool | str, list[float]] = {k: [] for k in USUAL_S}
        self.worker: threading.Thread | None = None
        self.shut = False                       # the first in the line waits for the site to have made a page
        self.held: dict[str, Any] = {}          # the one list's panel, and the live rules over the months asked for

    def ask(self, id_: str, text: str) -> dict:
        """A new test, or how far it is."""
        from src.engine.owntest import settings
        from src.newlook.figures import backtest
        with self.turn:
            job = self.jobs.get(id_)
            if job is None:
                job = self.jobs[id_] = Job(id_, text)
                while len(self.jobs) > 200:
                    self.jobs.popitem(last=False)
                try:
                    if len(text) > LONGEST:
                        raise settings.CannotRun("", "This address is too long to be a test.")
                    rules = settings.read(text).rules
                    job.cold, job.slow = self.held.get("list") != rules.list, slow(rules)
                except settings.CannotRun as no:
                    job.state, job.words = "cannot", str(no)
                if job.open and (told := self.kept.get((text, backtest.last_day()))) is not None:
                    job.state, job.result = "done", told                    # run before: it waits for nobody
                self._sweep()
                if job.open and len(self.line) >= WAITING:
                    job.state = "full"
                if job.open:
                    self.line.append(job)
                    if self.worker is None or not self.worker.is_alive():
                        self.worker = threading.Thread(target=self._work, name="own-test", daemon=True)
                        self.worker.start()
                    self.turn.notify_all()
            job.seen = time.monotonic()
            self._sweep()
            return self._told(job)

    def stop(self, id_: str) -> dict | None:
        with self.turn:
            job = self.jobs.get(id_)
            if job is not None and job.open:
                job.state = "stop"
            self._sweep()
            return self._told(job) if job else None

    def _sweep(self) -> None:
        for job in self.line:
            if job.open and time.monotonic() - job.seen > GONE_S:
                job.state = "stop"
        self.line = [j for j in self.line if j.open]

    def usual(self, job: Job) -> int:
        """Seconds a test like this one takes: the middle of the last nine."""
        took = self.took[job.kind]
        return max(1, round(sorted(took)[len(took) // 2])) if took else USUAL_S[job.kind]

    def _told(self, job: Job) -> dict:
        ahead = self.line.index(job) if job in self.line else 0
        out = {"id": job.id, "state": job.state, "ahead": ahead, "usual": self.usual(job)}
        if job.state == "run":
            out |= {"part": round(job.part, 3), "gone": round(time.monotonic() - job.began, 1)}
        if self.shut and self.line[:1] == [job]:
            out["busy"] = True
        return out | ({"words": job.words} if job.words else {}) | ({"result": job.result} if job.state == "done" else {})

    def _work(self) -> None:
        while True:
            with self.turn:
                self._sweep()
                until = time.monotonic() + IDLE_S
                while not self.line and time.monotonic() < until:
                    self.turn.wait_for(lambda: self.line, timeout=min(2.0, max(until - time.monotonic(), 0)))
                    if not self.line and compute_gate.busy():
                        self._make_room()
                if not self.line:
                    self.held.clear()
                    self.worker = None
                    break
                job = self.line[0]
                job.state, job.began = "run", time.monotonic()

            def beat(part: float, job=job) -> None:
                job.part = part
                if job.state != "run" or time.monotonic() - job.seen > GONE_S:
                    raise Stopped
            state, words, result = "broke", "", None
            try:
                result, fresh = self._result(job, beat)
                state = "done"
                if fresh:
                    self.took[job.kind] = [*self.took[job.kind][-8:], time.monotonic() - job.began]
            except Stopped:
                state = "stop"
            except Exception as bad:  # noqa: BLE001 - the reader gets a sentence, the log the fault
                missing = type(bad).__name__ == "Missing"
                state = "prices" if isinstance(bad, FileNotFoundError) or missing else "broke"
                if missing:                             # the page names the file that is not at hand
                    words = str(bad) if str(bad).startswith("there ") else f"not here yet: {bad}"
                logger.exception("Own test %s: %s", state, job.text[:300])
            with self.turn:
                job.state, job.words, job.result = "stop" if job.state == "stop" else state, words, result
                self._sweep()
            if (resident_mb() or 0) > GUARD_MB:         # the site needs the room more than the next test
                self.held.clear()
                release_freed_memory()
        release_freed_memory()

    def _make_room(self) -> None:
        """The making of a page and a list's prices do not fit beside one another: the prices go, a test reads them again in some seconds."""
        if self.held and (resident_mb() or 0) > GUARD_MB - PAGE_MB:
            self.held.clear()
            release_freed_memory()

    def _result(self, job: Job, beat) -> tuple[dict, bool]:
        from src.newlook.figures import backtest
        last = backtest.last_day()
        key = (job.text, last)
        if key not in self.kept:
            def page_is_made() -> None:
                self.shut = True
                self._make_room()                       # the prices make room for it as it grows
                beat(0.0)                               # who has left or pressed Stop meanwhile
            self.shut = compute_gate.busy()
            if self.shut:
                self._make_room()
            try:
                with compute_gate.turn("A reader's own test", page_is_made, LOOK_S):
                    self.shut, job.began = False, time.monotonic()          # the waiting is no part of how long a test takes
                    beat(0.0)
                    before = self.held.get("list")
                    self.kept[key] = self.run(job.text, last, beat, self.held)
                    job.cold = before != self.held.get("list")
            finally:
                self.shut = False
            while len(self.kept) > KEPT:
                self.kept.popitem(last=False)
            return self.kept[key], True
        self.kept.move_to_end(key)
        return self.kept[key], False


def run_one(text: str, last: str, beat, held: dict[str, Any]) -> dict:
    """The test and, over the same months, the live rules: what the page prints of both. It ends where the page's own figures end.

    The live rules are run on the same prices, also over all months (S434): what the page's file holds of them was counted another day, and a test
    that changes no trade stood ten lakh beside them for it. A run is kept with the prices, and one takes a second."""
    from src.engine.owntest import files, panel, settings
    t = settings.read(text)
    beat(0.0)
    dates = {k: v for k, v in t.changes.items() if k in ("from", "to")}
    end = None if "to" in dates else pd.Timestamp(last)
    live = settings.make({**dates, "from": str(t.rules.first)} if t.rules.first else dates)
    key, lives = (live.text, last), held.setdefault("live", {})

    def ran(test, a: float, b: float) -> tuple[dict, Any]:
        p = _panel(test.rules.list, held)
        if test.rules.locked and p.lock is None:    # without the days at a price limit nothing would wait, and the gap to the live rules would be that
            raise panel.Missing("the days a share stood at its price limit")
        level = files.level("nifty_500")
        beat(a)
        return counted(p, test, level, end, lambda x: beat(a + x * (b - a)))

    def today(a: float, b: float) -> None:
        if key not in lives:
            lives[key] = ran(live, a, b)
            while len(lives) > 24:
                lives.pop(next(iter(lives)))
    same = t.text == live.text
    # a list is read once: the one at hand, or the one the next test will want, stands last
    if not same and t.rules.list != live.rules.list and held.get("list") != t.rules.list:
        today(0.02, 0.3)
    yours, line = ran(t, 0.35 if key in lives else 0.02, 0.96 if key in lives else 0.6) if not same or key not in lives else lives[key]
    if same:
        lives[key] = yours, line
    today(0.62, 0.96)
    beat(0.97)
    return {"text": t.text, "last": last, "yours": yours, "live": {k: v for k, v in lives[key][0].items() if k != "ix"}, "beside": None if same else against(line, lives[key][1], yours["cash"] - lives[key][0]["cash"])}


def counted(p, test, level, end, beat) -> tuple[dict, Any]:
    """(what the page prints of one run, its daily closes)."""
    from src.engine.owntest import measures, results
    o = results.own_run(p, test, level, end=end, beat=beat, rows=False, lines=True)
    out = short(o)
    out["st"], out["ix"]["st"] = measures.one(o["line"], o["index"]), measures.one(o["index"], o["index"])
    out["sure"] = measures.beside(o["line"], o["index"])
    return out, o["line"]


def against(line, live, cash: float) -> dict:
    """The test beside the live rules, and those with as much more of their money in cash as the test had (`cash`, points)."""
    from src.engine.owntest import measures
    return {**measures.beside(line, live), "cash": measures.with_cash(live, cash / 100) if cash > 0 else None}


def _panel(key: str, held: dict[str, Any]) -> Any:
    from src.engine.owntest import files
    if held.get("list") != key:
        held.pop("panel", None)         # one list at a time: two hold 450 MB more
        held["list"], held["panel"] = None, files.panel(key)
        held["list"] = key
    return held["panel"]


def short(o: dict) -> dict:
    """What the page prints of one run (results.own_run), in its own short names."""
    from src.engine.rebalance_calendar import closes_month
    done = closes_month(o["last"])          # a year is whole when its last session is in, as on the page
    whole = [y for y in o["years"] if y[1] == 12 and (done or str(y[0]) != o["last"][:4])]
    return {"y": o["a_year"], "t": o["after_tax"], "fall": o["fall"], "l": o["lakh"], "lt": o["lakh_after_tax"], "ah": [sum(y[2] > y[3] for y in whole), len(whole)], "tr": o["sold_a_year"], "me": o["month_ends"],
            "cash": o["cash"], "n": o["shares_held"], "few": o["fewest_held"], "won": o["won"], "days": o["days_held"], "waits": o["waits"], "idle": o["idle"], "amount": o.get("amount"),
            "first": o["first"], "last": o["last"], "months": o["months"], "b10": o["before_2010"], "s10": o["since_2010"],
            "ix": {"y": o["index_a_year"], "t": o["index_after_tax"], "fall": o["index_fall"], "l": o["index_lakh"], "me": o["index_month_ends"]}}


def bench() -> Bench:
    held = code_reload.PERSISTENT.setdefault("newlook_bench", {})
    if "bench" not in held:
        held["bench"] = Bench()
    return held["bench"]


# ── the way from the page and back ────────────────────────────────────────────

def answer(asked: Any, session: str) -> dict:
    """What the browser's message gets: {do: run|look|stop, id, test, off: the test this one takes the place of}. Anything else gets nothing."""
    if not isinstance(asked, dict) or not isinstance(asked.get("id"), str) or not isinstance(asked.get("test"), str):
        return {}
    id_ = f"{session}:{asked['id'][:40]}"
    if isinstance(asked.get("off"), str):
        bench().stop(f"{session}:{asked['off'][:40]}")
    told = bench().stop(id_) if asked.get("do") == "stop" else bench().ask(id_, asked["test"])
    return {**(told or {}), "id": asked["id"][:40], "n": asked.get("n") if isinstance(asked.get("n"), int) else 0}


def mount() -> None:
    """The component the page speaks through. It is a fragment: a message runs these lines alone, not the app."""
    import streamlit as st

    from src.newlook import frame

    @st.fragment
    def speak() -> None:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
        asked = getattr(st.session_state.get("newlook_test"), "ask", None)
        told = answer(asked, ctx.session_id if ctx else "")
        frame._send("test", json.loads(json.dumps({"test": told})))
    speak()
