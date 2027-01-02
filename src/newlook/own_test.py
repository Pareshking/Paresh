"""A reader's own test on the Backtest page: the bench it runs on, and the way there and back (S388).

The browser sends the address of the rules ("1~shares_30~stop_15"), never code; `settings.read` checks all of it. One test runs at a time in the
whole process, on a thread of its own, the others wait in turn. While a reader waits his page asks every second how far it is; who leaves or presses Stop
stops asking, and his place is free. One list's prices are held between two tests, and none ten minutes after the last.

The site computes one heavy thing at a time (src/engine/compute_gate.py): while it makes a page, a test waits and says so, and lets its prices go when both would
be too much; while a test runs, a page waits. A result that is kept waits for nobody.

A result is kept under the name of all it was counted from, `prices()`, and so are the prices held: when a past price is corrected, both are counted and read anew,
though the last day stays (S456)."""
from __future__ import annotations

import json
import threading
import time
import zlib
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.core import code_reload, disk_memo
from src.core.logger import logger
from src.core.memory import GUARD_MB, release_freed_memory, resident_mb
from src.engine import compute_gate

GONE_S = 12             # a page that has not asked for so long is closed
IDLE_S = 600            # then the prices are let go
LOOK_S = 0.5            # how often a test that waits for a page looks again
PAGE_MB = 500           # what the making of a page takes beside them: with less room than that they are let go before
MANY_RUNS = ("costs", "days")      # of PARTS: takes runs of its own, one after another
USUAL_S = {False: 6, True: 15, "slow": 90}      # until this process has run one; True: its list's prices have to be read first; slow: `slow()`
KEPT = 40               # results, about 15 KB each, and what was counted for an opened fold, packed
PARTS = {"costs": 3, "trades": 1, "sectors": 1, "days": 30}       # what is counted only when its fold is opened (src/engine/owntest/parts.py), and the seconds it takes when the prices are at hand
AT_HAND = ("trades", "sectors")         # of PARTS: the test leaves it with the prices, so it takes no second run unless another test came between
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
    want: str = ""              # one of PARTS; "": the test itself

    @property
    def kind(self) -> bool | str:
        return "slow" if self.slow and self.want not in AT_HAND else self.want or self.cold

    @property
    def open(self) -> bool:
        return self.state in ("wait", "run")


Name = tuple[tuple[str, Any], ...]


def prices() -> Name:
    """A name for all a test is counted from: the code, and what each file holds (src/engine/owntest/files.py), a pair a file. Nothing is read for it: a file under data/ is when it was
    written since the last time, and of those on R2 the revision is asked every ten minutes (nse_long.published), of all at once."""
    from src.engine.owntest import files
    from src.loaders import nse_long
    from src.newlook.lib import version

    def published(name: str) -> str | None:
        return nse_long.published(name=name, dataset=files.FETCHED[name])
    own = {f: files._file(f) for f in files.fetched()}
    if due := [f for f in own if own[f] is None and not nse_long.asked_lately(f)]:
        with ThreadPoolExecutor(len(due)) as pool:
            list(pool.map(published, due))
    return (("code", disk_memo.code_fingerprint()), *((f, version.stamp(version.held(f))) for f in files.DATA), *((p.name, version.stamp(p)) for p in files.COUNTS),
            *((f, published(f) if path is None else version.stamp(path)) for f, path in own.items()))


class Bench:
    def __init__(self, run=None, more=None):
        self.run, self.more, self.code = run or run_one, more or part_of, disk_memo.code_fingerprint()
        self.turn = threading.Condition()
        self.line: list[Job] = []
        self.jobs: OrderedDict[str, Job] = OrderedDict()
        self.kept: OrderedDict[tuple, dict] = OrderedDict()
        self.took: dict[bool | str, list[float]] = {k: [] for k in (*USUAL_S, *PARTS)}
        self.worker: threading.Thread | None = None
        self.shut = False                       # the first in the line waits for the site to have made a page
        self.held: dict[str, Any] = {}          # the one list's panel, and the live rules over the months asked for
        self.of: Name | None = None             # the name of the prices in `held`
        self.over = False                       # a bench with newer code has taken its place

    def ask(self, id_: str, text: str, want: str = "") -> dict:
        """A new test, or one of PARTS of it, or how far it is."""
        from src.engine.owntest import settings
        from src.newlook.figures import backtest
        of = None if id_ in self.jobs else prices()             # before the turn is taken: R2 may have to be asked
        with self.turn:
            job = self.jobs.get(id_)
            if job is None:
                of = of or prices()
                job = self.jobs[id_] = Job(id_, text, want=want)
                while len(self.jobs) > 200:
                    self.jobs.popitem(last=False)
                try:
                    if len(text) > LONGEST:
                        raise settings.CannotRun("", "This address is too long to be a test.")
                    rules = settings.read(text).rules
                    job.cold, job.slow = self.held.get("list") != rules.list or self.of not in (None, of), slow(rules)
                    if want and later(rules)[want] is None:
                        raise settings.CannotRun("", "This is not counted for rules that rank the whole index on most evenings.")
                except settings.CannotRun as no:
                    job.state, job.words = "cannot", str(no)
                if job.open and (told := self._at_hand((text, backtest.last_day(), want, of))) is not None:
                    job.state, job.result = "done", _open(told)                    # run before: it waits for nobody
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

    def _at_hand(self, key: tuple) -> dict | bytes | None:
        """What was counted under this key. What was counted from other prices nobody asks for again: it goes."""
        with self.turn:
            for old in [k for k in self.kept if k[-1] != key[-1]]:
                del self.kept[old]
            if key in self.kept:
                self.kept.move_to_end(key)
            return self.kept.get(key)

    def close(self) -> None:
        """The site has newer code: whoever waits here begins anew at the bench with it, and these prices go."""
        with self.turn:
            for job in self.line:
                job.state = "stop"
            self.over = True
            self._sweep()
            self.turn.notify_all()

    def _sweep(self) -> None:
        for job in self.line:
            if job.open and time.monotonic() - job.seen > GONE_S:
                job.state = "stop"
        self.line = [j for j in self.line if j.open]

    def usual(self, job: Job) -> int:
        """Seconds a test like this one takes: the middle of the last nine."""
        took = self.took[job.kind]
        usual = PARTS[job.want] if job.kind == job.want else USUAL_S[job.kind]
        return max(1, round(sorted(took)[len(took) // 2])) if took else usual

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
                while not self.line and not self.over and time.monotonic() < until:
                    self.turn.wait_for(lambda: self.line or self.over, timeout=min(2.0, max(until - time.monotonic(), 0)))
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
        told = self._at_hand((job.text, backtest.last_day(), job.want, prices()))
        if told is not None:
            return _open(told), False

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
                of, last = prices(), backtest.last_day()                # what is here now: the page that was waited for may have brought new prices
                if self.of not in (None, of):
                    self.held.clear()
                    release_freed_memory()
                self.of, before = of, self.held.get("list")
                told = self.run(job.text, last, beat, self.held) if not job.want else _packed(self.more(job.want, job.text, last, beat, self.held))
                job.cold = before != self.held.get("list")
                if self._is_of(of):
                    with self.turn:
                        self.kept[job.text, last, job.want, of] = told
                        while len(self.kept) > KEPT:
                            self.kept.popitem(last=False)
                else:                                                   # something came in while it ran: this reader has it and nobody after him
                    logger.info("Own test: the prices changed while it ran; its result is not kept.")
                    self.held.clear()
        finally:
            self.shut = False
        return _open(told), True

    def _is_of(self, of: Name) -> bool:
        """Whether what has just been counted is of these prices: nothing has changed since, and no older copy was read because the one that is published could not be fetched."""
        return prices() == of and set(getattr(self.held.get("panel"), "read", {}).items()) <= set(of)


def _packed(part: dict) -> bytes:
    """A part as it is kept: one of 1,467 trades is ten times the size of a result."""
    return zlib.compress(json.dumps(part).encode(), 6)


def _open(kept: dict | bytes) -> dict:
    return json.loads(zlib.decompress(kept)) if isinstance(kept, bytes) else kept


def later(r) -> dict[str, int | None]:
    """What else can be counted of a run when its fold is opened, and in about how many seconds; None: not for these rules, whose runs take a minute each."""
    return {k: None if slow(r) and k in MANY_RUNS else USUAL_S["slow"] if slow(r) and k not in AT_HAND else s for k, s in PARTS.items()}


def part_of(want: str, text: str, last: str, beat, held: dict[str, Any]) -> dict:
    """One of PARTS, for the reader's rules and for today's rule, each over the months of the test. What today's rule gave is kept with the prices.
    The trades are those of the test alone: today's rule has its own list on the page."""
    from src.engine.owntest import parts, settings
    t = settings.read(text)
    beat(0.0)
    live, end = _today(t), None if "to" in t.changes else pd.Timestamp(last)
    level, name = _index(t.rules)
    lives, out = held.setdefault("parts", {}), {}
    text_, last_, left = held.get("at_hand") or ("", "", {})
    got = left.get(want) if (text_, last_) == (t.text, last) else None
    if want == "trades":
        got = got or parts.trades(_prices(t, held), t, level, end, beat)
        return {"part": want, **got, "names": called(got["codes"])}

    def count(test, a: float, b: float) -> dict:
        if test is t and got:
            return got
        beat(a)
        return getattr(parts, want)(_prices(test, held), test, level, end, lambda x: beat(a + x * (b - a)))

    def today(a: float, b: float) -> None:
        key = (want, live.text, last, name)
        if key not in lives:
            _keep(lives, key, count(live, a, b))
        out["live"] = lives[key]
    if t.text == live.text:
        today(0.02, 0.97)
    else:       # the list at hand first
        first = held.get("list") == live.rules.list != t.rules.list
        if first:
            today(0.02, 0.5)
        out["yours"] = count(t, 0.5 if first else 0.02, 0.97 if first else 0.5)
        if not first:
            today(0.5, 0.97)
    return {"part": want, **out, **parts.between(want, out.get("yours"), out["live"])}


def _keep(lives: dict, key: tuple, what: Any) -> None:
    """What today's rule gave over some months stays beside the prices, for the last 24 such spans."""
    lives[key] = what
    while len(lives) > 24:
        lives.pop(next(iter(lives)))


def _index(rules) -> tuple[Any, str | None]:
    """(the closes of the index beside a test, its name when it is not the Nifty 500): for the 750 the Nifty Total Market, as on every page of the portfolio that picks from them;
    for the Nifty 1000 too, whose own index is on file only from 16 November 2026, after its first purchases."""
    from src.engine.owntest import files
    own = files.level("nifty_total_market") if rules.list in ("nifty_total_market", "nifty_1000") else None
    return (files.level("nifty_500"), None) if own is None else (own, "Nifty Total Market")


def _today(t) -> Any:
    """Today's rule over the months of a test, and no month before its list began."""
    from src.engine.owntest import settings
    dates = {k: v for k, v in t.changes.items() if k in ("from", "to")}
    return settings.make({**dates, "from": str(t.rules.first)} if t.rules.first else dates)


def run_one(text: str, last: str, beat, held: dict[str, Any]) -> dict:
    """The test and, over the same months, the live rules: what the page prints of both. It ends where the page's own figures end.

    The live rules are run on the same prices, also over all months (S434): what the page's file holds of them was counted another day, and a test
    that changes no trade stood ten lakh beside them for it. A run is kept with the prices, and one takes a second."""
    from src.engine.owntest import parts, settings
    t = settings.read(text)
    settings.long_enough(t, pd.Timestamp(last))
    beat(0.0)
    dates = {k: v for k, v in t.changes.items() if k in ("from", "to")}
    end = None if "to" in dates else pd.Timestamp(last)
    live = _today(t)
    key, lives = (live.text, last, t.rules.list == "nifty_total_market"), held.setdefault("live", {})

    def ran(test, a: float, b: float) -> tuple[dict, Any]:
        p, (level, name) = _prices(test, held), _index(t.rules)
        beat(a)
        out, line, account = counted(p, test, level, end, lambda x: beat(a + x * (b - a)))
        lay = parts.lay(p, account)
        if test is t:
            held["at_hand"] = t.text, last, {"trades": parts.listed(p, t.rules, account), "sectors": lay}     # of the last test alone: its folds are opened next, if at all
        if test.text == live.text:
            _keep(held.setdefault("parts", {}), ("sectors", live.text, last, name), lay)
        return out, line

    def today(a: float, b: float) -> None:
        if key not in lives:
            _keep(lives, key, ran(live, a, b))
    same = t.text == live.text
    # a list is read once: the one at hand, or the one the next test will want, stands last
    if not same and t.rules.list != live.rules.list and held.get("list") != t.rules.list:
        today(0.02, 0.3)
    yours, line = ran(t, 0.35 if key in lives else 0.02, 0.96 if key in lives else 0.6) if not same or key not in lives else lives[key]
    if same:
        lives[key] = yours, line
    today(0.62, 0.96)
    beat(0.97)
    name = _index(t.rules)[1]
    return {"text": t.text, "last": last, "more": later(t.rules), **({"index": name} if name else {}), "yours": yours, "live": {k: v for k, v in lives[key][0].items() if k != "ix"}, "beside": None if same else against(line, lives[key][1], yours["cash"] - lives[key][0]["cash"])}


def counted(p, test, level, end, beat) -> tuple[dict, Any, Any]:
    """(what the page prints of one run, its daily closes, the run itself)."""
    from src.engine.owntest import measures, results
    o = results.own_run(p, test, level, end=end, beat=beat, rows=False, lines=True)
    out = short(o)
    out["st"], out["ix"]["st"] = measures.one(o["line"], o["index"]), measures.one(o["index"], o["index"])
    out["sure"] = measures.beside(o["line"], o["index"])
    return out, o["line"], o["account"]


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


def _prices(test, held: dict[str, Any]) -> Any:
    from src.engine.owntest import panel
    p = _panel(test.rules.list, held)
    if test.rules.locked and p.lock is None:    # without the days at a price limit nothing would wait, and the gap to the live rules would be that
        raise panel.Missing("the days a share stood at its price limit")
    return p


def named(single: dict | None) -> dict | None:
    """The best and the worst sales with the companies' names."""
    if not single:
        return single
    who = [r[0] for k in ("best", "worst") for r in single[k]]
    name = dict(zip(who, called(who), strict=True))
    return {**single, **{k: [[name[r[0]], *r[1:]] for r in single[k]] for k in ("best", "worst")}}


def called(codes: list[str]) -> list[str]:
    """The companies' names: as the page has them, which knows those that left the exchange too, else as the exchange lists them."""
    from src.newlook.lib import names, version
    try:
        whole = json.loads(version.held("backtest_page.json").read_text(encoding="utf-8"))
        known = dict(zip(*(whole[k] for k in ("codes", "names")), strict=True))
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("the names of the Backtest page could not be read (%s): the exchange's list alone", type(exc).__name__)
        known = {}
    now = names.listed()
    return [names.full(s, now[s]) if s in now else known.get(s, s) for s in codes]


def short(o: dict) -> dict:
    """What the page prints of one run (results.own_run), in its own short names."""
    from src.engine.rebalance_calendar import closes_month
    done = closes_month(o["last"])          # a year is whole when its last session is in, as on the page
    whole = [y for y in o["years"] if y[1] == 12 and (done or str(y[0]) != o["last"][:4])]
    return {"y": o["a_year"], "t": o["after_tax"], "fall": o["fall"], "l": o["lakh"], "lt": o["lakh_after_tax"], "ah": [sum(y[2] > y[3] for y in whole), len(whole)], "tr": o["sold_a_year"], "me": o["month_ends"],
            "cash": o["cash"], "n": o["shares_held"], "few": o["fewest_held"], "won": o["won"], "days": o["days_held"], "one": named(o.get("single")), "waits": o["waits"], "idle": o["idle"], "amount": o.get("amount"),
            "first": o["first"], "last": o["last"], "months": o["months"], "b10": o["before_2010"], "s10": o["since_2010"],
            "ix": {"y": o["index_a_year"], "t": o["index_after_tax"], "fall": o["index_fall"], "l": o["index_lakh"], "me": o["index_month_ends"]}}


def bench() -> Bench:
    """The process's one bench. It outlives a pull, and with it the prices it holds, unless the pull brought other code: that one would count by the old."""
    held, code = code_reload.PERSISTENT.setdefault("newlook_bench", {}), disk_memo.code_fingerprint()
    old = held.get("bench")
    if getattr(old, "code", None) != code:
        held["bench"] = Bench()
        if hasattr(old, "close"):
            old.close()
    return held["bench"]


# ── the way from the page and back ────────────────────────────────────────────

def answer(asked: Any, session: str) -> dict:
    """What the browser's message gets: {do: run|look|stop, id, test, want: one of PARTS, off: the test this one takes the place of}. Anything else gets nothing."""
    if not isinstance(asked, dict) or not isinstance(asked.get("id"), str) or not isinstance(asked.get("test"), str):
        return {}
    id_ = f"{session}:{asked['id'][:40]}"
    if isinstance(asked.get("off"), str):
        bench().stop(f"{session}:{asked['off'][:40]}")
    want = asked.get("want", "")
    if want and (not isinstance(want, str) or want not in PARTS):
        return {}
    told = bench().stop(id_) if asked.get("do") == "stop" else bench().ask(id_, asked["test"], want)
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
