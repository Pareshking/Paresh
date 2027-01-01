"""S388: the bench a reader's own test runs on: one at a time, the others in turn, a place that is free again when its reader has gone, and a sentence for all that
cannot run. The runs here are made up; the engine has tests of its own (test_s388_owntest*.py)."""
from __future__ import annotations

from pathlib import Path
import inspect
import json
import re
import threading
import time

import pytest

from src.engine import compute_gate
from src.newlook import own_test
from src.newlook.figures import backtest


class Slow:
    """A run that goes on until it is let go, and tells how many ran at once."""

    def __init__(self):
        self.go, self.now, self.most, self.ran = threading.Event(), 0, 0, []

    def __call__(self, text, last, beat, held):
        self.now += 1
        self.most = max(self.most, self.now)
        try:
            while not self.go.wait(.01):
                beat(.5)
            self.ran.append(text)
            return {"text": text, "last": last}
        finally:
            self.now -= 1


def until(bench: own_test.Bench, id_: str, text: str, *states: str) -> dict:
    for _ in range(400):
        told = bench.ask(id_, text)
        if told["state"] in states:
            return told
        time.sleep(.01)
    raise AssertionError(told)


@pytest.fixture
def slow():
    return Slow()


def test_one_runs_and_the_others_wait_in_turn(slow):
    b = own_test.Bench(slow)
    assert until(b, "a", "1~shares_25", "run")["ahead"] == 0
    assert [b.ask("b", "1~shares_30")[k] for k in ("state", "ahead")] == ["wait", 1] and b.ask("c", "1~stop_15")["ahead"] == 2
    b.stop("b")
    assert b.ask("b", "1~shares_30")["state"] == "stop" and b.ask("c", "1~stop_15")["ahead"] == 1       # the one behind moves up
    slow.go.set()
    assert until(b, "a", "1~shares_25", "done")["result"]["text"] == "1~shares_25" and until(b, "c", "1~stop_15", "done")
    assert slow.most == 1 and slow.ran == ["1~shares_25", "1~stop_15"]


def test_who_leaves_or_stops_frees_the_place(slow, monkeypatch):
    b = own_test.Bench(slow)
    until(b, "a", "1~shares_25", "run")
    assert b.stop("a")["state"] == "stop"
    until(b, "b", "1~shares_30", "run")
    monkeypatch.setattr(own_test, "GONE_S", .15)
    time.sleep(.2)                      # his page has asked no more
    slow.go.set()
    assert until(b, "c", "1~stop_15", "done") and "1~shares_30" not in slow.ran and "1~shares_25" not in slow.ran


def test_the_same_test_is_not_run_twice(slow):
    slow.go.set()
    b = own_test.Bench(slow)
    assert until(b, "a", "1~shares_25", "done") and until(b, "b", "1~shares_25", "done")
    assert slow.ran == ["1~shares_25"]
    assert until(b, "c", "1~shares_30", "done") and len(slow.ran) == 2


@pytest.mark.parametrize("text, words", [("1~shares_30~place_20", "It would sell what it has just bought"), ("1~gold_5", "gold"), ("1~from_320~to_325", "twelve months"),
                                         ("1~" + "x" * 2000, "too long"), ("__import__('os')", "")])
def test_what_cannot_run_is_told_and_takes_no_place(slow, text, words):
    b = own_test.Bench(slow)
    told = b.ask("a", text)
    assert told["state"] == "cannot" and told["words"] and words in told["words"] and not b.line and b.worker is None


def test_a_fault_and_missing_prices_have_their_own_state():
    def broken(text, last, beat, held):
        raise FileNotFoundError("no prices") if "25" in text else ZeroDivisionError("x")
    b = own_test.Bench(broken)
    assert until(b, "a", "1~shares_25", "prices", "done", "broke")["state"] == "prices"
    assert until(b, "b", "1~shares_30", "prices", "done", "broke")["state"] == "broke"
    assert until(b, "c", "1~shares_30", "broke")             # the bench still stands


def test_the_seconds_are_those_of_tests_like_it(slow, monkeypatch):
    b = own_test.Bench(slow)
    assert b.ask("a", "1~shares_25")["usual"] == own_test.USUAL_S[True]
    b.held["list"] = "nifty_500"
    assert b.ask("b", "1~shares_30")["usual"] == own_test.USUAL_S[False]
    b.took[False] = [3.2, 2.9, 40.0]
    assert b.ask("b", "1~shares_30")["usual"] == 3 and b.ask("c", "1~list_small250")["usual"] == own_test.USUAL_S[True]
    slow.go.set()
    until(b, "c", "1~list_small250", "done")


def test_the_prices_are_let_go_when_the_site_is_short_of_room(slow, monkeypatch):
    slow.go.set()
    b = own_test.Bench(slow)
    b.held["list"] = "nifty_500"
    until(b, "a", "1~shares_25", "done")
    assert b.held
    monkeypatch.setattr(own_test, "resident_mb", lambda: own_test.GUARD_MB + 1)
    until(b, "b", "1~shares_30", "done")
    time.sleep(.05)
    assert not b.held


class APage:
    """The site making a page: it holds the gate until told."""

    def __enter__(self):
        self.made, begun = threading.Event(), threading.Event()

        def make():
            with compute_gate.turn("A page"):
                begun.set()
                self.made.wait(10)
        self.thread = threading.Thread(target=make, daemon=True)
        self.thread.start()
        assert begun.wait(5)
        return self

    def done(self):
        self.made.set()
        self.thread.join(5)

    def __exit__(self, *_):
        self.done()


def test_a_test_waits_while_the_site_makes_a_page_and_says_so(slow, monkeypatch):
    slow.go.set()
    b = own_test.Bench(slow)
    until(b, "k", "1~shares_40", "done")
    b.held.update(list="nifty_500", panel="450 MB")
    with APage() as page:
        until(b, "a", "1~shares_25", "run")
        time.sleep(.05)
        told = b.ask("a", "1~shares_25")
        assert told["busy"] and told["part"] == 0 and slow.ran == ["1~shares_40"] and b.held           # room enough: the prices stay
        assert "busy" not in b.ask("b", "1~shares_30") and b.stop("a")["state"] == "stop"               # Stop is heard while it waits
        assert b.ask("b", "1~shares_30")["busy"] and b.stop("b")["state"] == "stop"                     # the next one waits for the same page
        assert b.ask("k2", "1~shares_40")["result"]["text"] == "1~shares_40"                            # a kept result waits for nobody
        page.done()
        told = until(b, "c", "1~stop_15", "done")
    assert "busy" not in told and slow.ran == ["1~shares_40", "1~stop_15"] and max(b.took[True] + b.took[False]) < .2       # the waiting is not counted


def test_with_little_room_a_waiting_test_lets_the_prices_go(slow, monkeypatch):
    slow.go.set()
    b = own_test.Bench(slow)
    b.held.update(list="nifty_500", panel="450 MB")
    monkeypatch.setattr(own_test, "resident_mb", lambda: own_test.GUARD_MB - own_test.PAGE_MB + 1)
    with APage():
        until(b, "c", "1~stop_15", "run")
        time.sleep(.05)
        assert b.ask("c", "1~stop_15")["busy"] and not b.held
    assert until(b, "c", "1~stop_15", "done")


def test_the_prices_go_when_the_page_it_waits_for_grows(slow, monkeypatch):
    """Dashboard, Screener and a test in one second: 2,114 MB, because the room was looked at only as the waiting began (1 Jan 2027)."""
    slow.go.set()
    b, room = own_test.Bench(slow), [100]
    b.held.update(list="nifty_500", panel="450 MB")
    monkeypatch.setattr(own_test, "LOOK_S", .01)
    monkeypatch.setattr(own_test, "resident_mb", lambda: room[0])
    with APage():
        until(b, "c", "1~stop_15", "run")
        time.sleep(.05)
        assert b.held
        room[0] = own_test.GUARD_MB
        time.sleep(.1)
        assert not b.held and b.ask("c", "1~stop_15")["busy"] and slow.ran == []
    assert until(b, "c", "1~stop_15", "done")


def test_a_page_that_takes_the_gate_first_is_seen_too(slow, monkeypatch):
    """A page that waited for the last test takes the gate between two tests: the next one finds it free, waits all the same, and must look there."""
    slow.go.set()
    b = own_test.Bench(slow)
    b.held.update(list="nifty_500", panel="450 MB")
    monkeypatch.setattr(own_test, "LOOK_S", .01)
    monkeypatch.setattr(own_test, "resident_mb", lambda: own_test.GUARD_MB)
    monkeypatch.setattr(compute_gate, "busy", lambda: False)
    with APage():
        until(b, "c", "1~stop_15", "run")
        time.sleep(.1)
        assert not b.held and b.ask("c", "1~stop_15")["busy"] and slow.ran == []
        assert b.stop("c")["state"] == "stop"
        time.sleep(.05)
        assert not b.line


def test_a_page_waits_while_a_test_runs(slow):
    b = own_test.Bench(slow)
    until(b, "a", "1~shares_25", "run")
    time.sleep(.05)
    assert compute_gate.busy() and not compute_gate.mine()
    slow.go.set()
    until(b, "a", "1~shares_25", "done")
    time.sleep(.05)
    assert not compute_gate.busy()


def test_the_prices_go_when_a_page_is_made_between_two_tests(slow, monkeypatch):
    slow.go.set()
    b = own_test.Bench(slow)
    until(b, "a", "1~shares_25", "done")
    b.held["list"] = "nifty_500"
    monkeypatch.setattr(own_test, "resident_mb", lambda: own_test.GUARD_MB - own_test.PAGE_MB + 1)
    with APage():
        for _ in range(60):
            if not b.held:
                break
            time.sleep(.05)
        assert not b.held


def test_too_many_readers_are_sent_away(slow):
    b = own_test.Bench(slow)
    for i in range(own_test.WAITING):
        assert b.ask(str(i), "1~shares_30")["state"] in ("wait", "run")
    assert b.ask("last", "1~shares_30")["state"] == "full"
    for i in range(own_test.WAITING):
        b.stop(str(i))


def test_a_message_that_is_none_gets_nothing(slow, monkeypatch):
    b = own_test.Bench(slow)
    monkeypatch.setattr(own_test, "bench", lambda: b)
    for odd in (None, 7, "1~shares_30", {}, {"id": 3, "test": "1"}, {"id": "a"}, {"test": "1"}):
        assert own_test.answer(odd, "s") == {}
    told = own_test.answer({"do": "run", "id": "a", "test": "1~shares_30", "n": 4}, "s")
    assert told["id"] == "a" and told["n"] == 4 and own_test.answer({"do": "stop", "id": "a", "test": ""}, "another reader") .get("state") is None
    assert own_test.answer({"do": "stop", "id": "a", "test": ""}, "s")["state"] == "stop"


def test_rules_that_look_every_evening_are_not_said_to_take_seconds(slow):
    """"Usually about 6 seconds" stood over a test of two minutes (account B, 1 Jan 2027)."""
    b = own_test.Bench(slow)
    for text, long in (("1~review_d1", True), ("1~review_d2", True), ("1~next_on~stop_5", True), ("1~stop_5", False), ("1~review_d10", False), ("1~shares_30", False)):
        b.took = {k: [] for k in own_test.USUAL_S}
        usual = b.ask(text, text)["usual"]
        assert (usual == own_test.USUAL_S["slow"] and 75 <= usual <= 120) if long else usual < 20, text
        b.stop(text)
    assert "k<=120?'a minute or two'" in (Path(__file__).resolve().parents[1] / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")


def test_without_the_days_at_a_price_limit_nothing_runs(monkeypatch):
    """Seen on 31 December 2026: the file was not there, every share was dealt in at once, and the test stood 1.4 points a year above the live rules for it."""
    from types import SimpleNamespace

    from src.engine.owntest import files
    monkeypatch.setattr(files, "panel", lambda key: SimpleNamespace(lock=None))
    monkeypatch.setattr(files, "level", lambda name: 1 / 0)
    b = own_test.Bench()
    told = until(b, "a", "1~shares_25", "prices", "done", "broke")
    assert told["state"] == "prices" and told["words"] == "not here yet: the days a share stood at its price limit"
    assert "sorry(m.words?'This cannot run now.'" in (Path(__file__).resolve().parents[1] / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")
    assert until(b, "b", "1~shares_25~locked_any", "prices", "done", "broke")["state"] == "broke"           # that one asks for no such day


def test_a_year_counts_as_whole_only_with_its_last_session():
    fall = {"pct": -1.0}
    one = {k: None for k in ("a_year", "after_tax", "lakh", "lakh_after_tax", "sold_a_year", "month_ends", "cash", "shares_held", "fewest_held", "won", "days_held", "waits", "idle", "first",
                             "months", "before_2010", "since_2010", "index_a_year", "index_after_tax", "index_lakh", "index_month_ends")} | {"fall": fall, "index_fall": fall}
    years = [[2024, 12, 5.0, 1.0], [2025, 12, -5.0, 1.0], [2026, 12, 9.0, 1.0]]
    assert own_test.short(one | {"years": years, "last": "2026-12-30"})["ah"] == [1, 2]
    assert own_test.short(one | {"years": years, "last": "2026-12-31"})["ah"] == [2, 3]


def test_it_ends_where_the_page_ends():
    assert backtest.last_day() == backtest.figures()["DATA"]["F"]["last"]


def test_the_page_waits_longer_until_it_was_heard_once():
    """Beside other readers the site needed 27 seconds to open the way of a first visit (31 December 2026): the page gives up after 20
    seconds without an answer only when it has had one; before that it waits 90, and says that the site is busy."""
    page = (Path(__file__).resolve().parents[1] / "static/newlook/pages/backtest/page.js").read_text(encoding="utf-8")
    assert "mute>(R.told?20000:90000)" in page and "R.heard=performance.now();R.told=true;" in page and "R.busy=!!m.busy;" in page
    assert "The site is busy; it starts as soon as there is room" in page
    assert own_test.GONE_S < 20


def test_the_page_its_tables_and_an_own_test_count_the_tax_in_one_way():
    """One place says which costs lower a gain (account.NET). The file says by which count it was made, and nobody asks for another."""
    root = Path(__file__).resolve().parents[1]
    from src.engine.owntest import account
    assert account.NET == "law"
    for f in (account.run, account.Ledger):
        assert inspect.signature(f).parameters["net"].default == account.NET
    made = json.loads((root / "data/backtest_page.json").read_text(encoding="utf-8"))["about"]
    assert made["tax_count"] == account.NET
    readers = [root / "scripts/build_backtest_page_figures.py", root / "scripts/run_backtest_page_studies.py", root / "src/newlook/own_test.py",
               *(p for p in (root / "src/engine/owntest").glob("*.py") if p.name != "account.py")]
    assert not [p.name for p in readers if re.search(r"\bnet\s*=", p.read_text(encoding="utf-8"))]
