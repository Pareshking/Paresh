"""S440: after a start the site counts its pages by itself, one at a time, a reader first; each list is ranked once for each state of the data; the gate and the
stock page's locks outlive an update, and that page shows its last figures like the others."""
from __future__ import annotations

import importlib
import importlib.util
import subprocess
import sys
import threading
import time
from collections import OrderedDict
from pathlib import Path
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.core import code_reload, new_look, once
from src.engine import compute_gate
from src.newlook import frame, pages
from src.newlook.figures import stock
from src.newlook.lib import ahead, at_hand, everybody, kept, night, pieces, systems

ROOT = Path(__file__).resolve().parents[1]


def until(said, seconds: float = 30.0) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if said():
            return True
        time.sleep(.005)
    return False


@pytest.fixture(autouse=True)
def _room(monkeypatch):
    """A test process that ran a hundred files may hold more than the site."""
    monkeypatch.setattr(at_hand.memory, "resident_mb", lambda: 800)


# ── each list is ranked once for each state of the data ───────────────────────

@pytest.fixture
def lists(monkeypatch):
    """`systems.load` on a made-up list of two shares, with a count of its rankings."""
    from src.engine import corporate_actions, pipeline
    from src.loaders import extra_universe_loader, indices_loader, mcap_loader, ranking_store, screener_cache, shared_prices
    px = pd.DataFrame({"A": [1.0, 2], "B": [3.0, 4]}, index=pd.to_datetime(["2026-12-31", "2027-01-01"]))
    now = NS(state="tonight", ranked=[], px=px)
    monkeypatch.setattr(systems, "state", lambda: now.state)
    monkeypatch.setattr(indices_loader, "fetch_indices_data", lambda _: pd.DataFrame({"Symbol": ["A", "B"]}))
    monkeypatch.setattr(extra_universe_loader, "extra_members", lambda system: pd.DataFrame(columns=["Symbol"]))
    monkeypatch.setattr(extra_universe_loader, "system_universe", lambda *a: pd.DataFrame({"Symbol": ["A", "B"]}))
    monkeypatch.setattr(extra_universe_loader, "split_symbols", lambda *a: ([], []))
    monkeypatch.setattr(screener_cache, "configured", lambda: (None, "r1"))
    monkeypatch.setattr(shared_prices, "resolved", lambda *a: (True, NS(adj_close=now.px, close=now.px, volume=None, source="s"), now.px, "f"))
    monkeypatch.setattr(corporate_actions, "load_events", list)
    monkeypatch.setattr(mcap_loader, "fetch_market_caps", lambda *a, **k: pd.Series(dtype=float))
    monkeypatch.setattr(ranking_store, "fetch_snapshot", lambda **k: (None, None))
    monkeypatch.setattr(pipeline, "build_engine", lambda *a, **k: now.ranked.append(1) or 7)
    monkeypatch.setattr(pipeline, "rank_with_weights", lambda *a: (None, pd.DataFrame({"Symbol": ["A", "B"], "Rank": [1, 2]})))
    monkeypatch.setattr(systems, "prepared", lambda ranking, *a: ranking)
    return now


def test_a_list_is_ranked_once_for_every_page_until_the_data_change(lists):
    a, b = systems.load("1000", None), systems.load("1000", None)
    assert lists.ranked == [1] and a.ranking is not b.ranking and list(b.ranking["Symbol"]) == ["A", "B"]
    b.ranking.loc[0, "Rank"] = 99                              # a page that writes into its table writes into its own
    assert systems.load("1000", None).ranking.loc[0, "Rank"] == 1
    systems.load("nano", None)
    assert len(lists.ranked) == 2                               # another list
    lists.state = "tomorrow"
    systems.load("1000", None)
    assert len(lists.ranked) == 3


def test_a_ranking_made_while_new_data_came_is_not_kept(lists, monkeypatch):
    def rank(*a):
        lists.state = "new prices"
        return None, pd.DataFrame({"Symbol": ["A"], "Rank": [1]})
    from src.engine import pipeline
    monkeypatch.setattr(pipeline, "rank_with_weights", rank)
    systems.load("1000", None)
    assert systems._RANKED == {}


def test_the_lists_go_from_page_to_page_with_what_was_worked_out(lists, monkeypatch):
    site = NS(system=None, weights=(.1, .3, .3, .2, .1), benchmark=lambda: None)
    first, second = (systems.all_of(site)["nifty_1000"] for _ in range(2))
    assert first is second
    first.__dict__["unread"] = "the lists of its members"       # it lacked a file when it was asked: read again, as a page does that could not read it
    assert systems.all_of(site)["nifty_1000"] is not first
    held = systems.all_of(site)["nifty_1000"]
    lists.state = "tomorrow"
    assert systems.all_of(site)["nifty_1000"] is not held


def test_the_record_files_are_looked_at_and_not_opened():
    """The nightly job leaves a page out that opened a file it does not name (scripts/newlook_night.py), and Market names no record."""
    out = subprocess.run([sys.executable, "-c", """
import sys, os
seen = []
sys.addaudithook(lambda e, a: seen.append(os.path.basename(os.fspath(a[0]))) if e == "open" and isinstance(a[0], (str, os.PathLike)) else None)
from src.newlook.lib import systems
had = dict(zip(systems.RECORD, systems.state()[1], strict=True))
assert [f for f, state in had.items() if state is None] in ([], ["track_record_500.json"])          # the Nifty 500's record begins later (S446)
print([f for f in systems.RECORD if f in seen], "benchmarks.csv" in seen)
"""], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert out.stdout.strip().splitlines()[-1:] == ["[] True"], out.stdout + out.stderr[-1500:]


def test_a_readers_own_indices_stay_his(monkeypatch):
    """The count runs in a thread of its own, where st.session_state is empty: a reader who ranks the Nifty 50 on today's Configuration made that list every
    reader's Nifty Total Market, until the next prices. frame.py tells his indices now."""
    monkeypatch.setattr(systems, "load", lambda system, bench: f"the site's {system}")
    site = NS(system="750", weights=(.1, .3, .3, .2, .1), ranking=1, deep_prices=2, volume=3, benchmark=lambda: 4, indices=["NIFTY 50"])
    assert systems.all_of(site, "total_market")["total_market"] == "the site's 750"
    at_hand.let_go()
    site.indices = ["NIFTY TOTAL MARKET"]
    assert isinstance(systems.all_of(site, "total_market")["total_market"], systems.System)
    site.state = "read before the new prices came"
    assert systems.all_of(site, "total_market")["total_market"] == "the site's 750"


def test_the_frame_tells_the_readers_indices_and_what_his_prices_are_of(monkeypatch):
    got = []
    look = frame.Look(pages.Page("market", "Market"))
    look.state = ("before",)
    monkeypatch.setattr(look, "_module", lambda: NS(figures=lambda site: got.append((site.indices, site.state)) or {}))
    monkeypatch.setattr(frame, "mount", lambda *a, **k: "v")
    monkeypatch.setattr(frame.st, "session_state", {"cfg_indices": ["NIFTY 50"]})
    ahead.waits("market")
    look.draw(ranking=1)
    assert got == [(["NIFTY 50"], ("before",))] and ahead.waited_for() == set()          # served: the other pages may go on


# ── what several pages read ───────────────────────────────────────────────────

def test_at_hand_keeps_only_what_is_whole_and_of_now(monkeypatch):
    read = []

    def make():
        read.append(1)
        return object()
    a = at_hand.of("x", lambda: 1, make)
    assert at_hand.of("x", lambda: 1, make) is a and len(read) == 1
    assert at_hand.of("x", lambda: 2, make) is not a and len(read) == 2
    states = iter([3, 4, 3])
    at_hand.of("x", lambda: next(states), make)                 # the state moved while it was read
    assert at_hand.there("x", 3) is None and at_hand.there("x", 4) is None
    with once.together():
        once.amiss()
        at_hand.of("y", lambda: 1, make)
    assert at_hand.there("y", 1) is None
    assert at_hand.of("z", lambda: 1, lambda: None) is None and "z" not in at_hand._HELD
    monkeypatch.setattr(at_hand.memory, "resident_mb", lambda: at_hand.FULL_MB)         # many readers at once: no room for what the next page could use
    assert at_hand.of("full", lambda: 1, make) and "full" not in at_hand._HELD


def test_what_is_at_hand_goes_when_no_page_asks_any_more(monkeypatch):
    monkeypatch.setattr(at_hand, "HOLD_S", .15)
    at_hand.of("x", lambda: 1, object)
    assert at_hand._HELD and until(lambda: not at_hand._HELD)


def test_every_share_is_read_once_for_the_pages_that_ask_it(monkeypatch):
    read = []

    def every(site, page, first=False):
        read.append((page, first))
        return NS(lists={"total_market": 1, "nifty_1000": None if page == "a list is missing" else 1})
    monkeypatch.setattr(everybody, "_read", every)
    monkeypatch.setattr(everybody, "_version", lambda: "v")
    monkeypatch.setattr(systems, "state", lambda: "s")
    everybody.read(None, "a list is missing")
    a = everybody.read(None, "the Screener")
    assert everybody.read(None, "the Watchlist") is a and everybody.read(None, "the Watchlist", True) is not a
    assert read == [("a list is missing", False), ("the Screener", False), ("the Watchlist", True)]


# ── the round ─────────────────────────────────────────────────────────────────

@pytest.fixture
def round_(monkeypatch):
    """The round on pages that only count, with its times short; the switch is on."""
    log: list[str] = []
    world = NS(log=log, work=lambda page: None, kept={}, newer={}, position=new_look.ON, held=800)
    monkeypatch.delenv(ahead.OFF_ENV, raising=False)
    monkeypatch.setattr(ahead, "QUIET_S", .02)
    monkeypatch.setattr(ahead, "LOOK_S", .01)
    monkeypatch.setattr(ahead.new_look, "position", lambda: world.position)
    monkeypatch.setattr(ahead.memory, "resident_mb", lambda: world.held)
    monkeypatch.setattr(ahead, "_site", lambda: None)
    monkeypatch.setattr(ahead, "gc", NS(collect=lambda: 0))                     # half a second a page in a test process that holds much
    monkeypatch.setattr(pieces, "ready", lambda k: k.ready())
    monkeypatch.setattr(ahead, "_STATE", {"thread": None, "of": None, "ended": None})
    monkeypatch.setattr(ahead, "_WAIT", {})

    def module(name):
        page = name.rsplit(".", 1)[1]

        def figures(site):
            def count():
                with compute_gate.turn(page):
                    log.append(page)
                    world.work(page)
                    log.append(f"{page} done")
            kept.Apart(count).result()
        said = NS(ready=lambda: world.kept.get(page), newer=lambda: world.newer.get(page, ""))
        return NS(figures=figures, KEPT=said, kept=said.ready, newer=said.newer)
    monkeypatch.setattr(ahead, "importlib", NS(import_module=module))
    yield world
    world.position = new_look.OFF
    assert until(lambda: not (ahead._STATE["thread"] and ahead._STATE["thread"].is_alive()))


def over(world) -> bool:
    return until(lambda: ahead._STATE["thread"] is not None and not ahead._STATE["thread"].is_alive())


def test_all_pages_in_order_once_for_the_process_and_not_for_each_visitor(round_):
    visits = [threading.Thread(target=ahead.begin) for _ in range(20)]
    [t.start() for t in visits]
    [t.join() for t in visits]
    assert over(round_) and [p for p in round_.log if "done" not in p] == list(ahead.ORDER)
    assert round_.log[1::2] == [f"{p} done" for p in ahead.ORDER]               # one ends before the next begins
    ahead.begin()                                                               # the next visitor, within a minute
    assert len(round_.log) == 2 * len(ahead.ORDER)
    assert set(ahead.ORDER) == set(pages.built())                               # a page that is built and not counted would have its reader wait


def test_what_stands_or_comes_from_the_night_is_not_counted(round_):
    round_.kept = {"market": ({}, True), "stock": ({}, True), "guide": ({}, False)}
    round_.newer = {"guide": kept.COMING, "data": kept.HERE}
    round_.kept["data"] = ({}, False)
    ahead.begin()
    assert over(round_) and not {"market", "stock", "guide", "data"} & set(round_.log) and "dashboard done" in round_.log


def test_it_waits_for_the_first_reader_and_gives_a_count_up_for_the_next_one(round_):
    gone, second = threading.Event(), threading.Event()

    def reader(page, leaves):
        ahead.waits(page)
        leaves.wait(30)
    first = threading.Thread(target=reader, args=("market", gone))
    first.start()
    until(lambda: ahead._WAIT)
    ahead.begin()
    time.sleep(.15)
    assert round_.log == []                             # the first page is not held up
    started = threading.Event()

    def work(page):
        if page == "dashboard" and not started.is_set():
            started.set()
            threading.Thread(target=reader, args=("indices", second)).start()
            for _ in range(400):
                time.sleep(.005)
                once.of(None, int)                      # as a page reads its files
    round_.work = work
    gone.set()                                          # he leaves: his run's thread ends, and nobody waits
    assert until(started.is_set)
    time.sleep(.2)
    assert round_.log == ["dashboard"]                  # given up, and nothing else begun while he waits
    assert not compute_gate.busy()
    second.set()
    assert over(round_) and round_.log[1:3] == ["dashboard", "dashboard done"] and len(round_.log) == 2 * len(ahead.ORDER) + 1


def test_a_count_goes_on_for_a_reader_who_waits_for_that_very_page(round_):
    leaves = threading.Event()

    def work(page):
        if page == "dashboard":
            threading.Thread(target=lambda: (ahead.waits("dashboard"), leaves.wait(30))).start()
            for _ in range(20):
                time.sleep(.005)
                once.of(None, int)
    round_.work = work
    ahead.begin()
    assert until(lambda: "dashboard done" in round_.log)
    leaves.set()
    assert over(round_) and round_.log.count("dashboard") == 1


def test_a_reader_at_the_gate_goes_first(round_):
    """His own test on Backtest waits there and is no page."""
    def work(page):
        if page == "portfolio" and round_.log.count("portfolio") == 1:
            threading.Thread(target=lambda: compute_gate.serialised(lambda: round_.log.append("his test"))()).start()
            until(compute_gate.waiting)
            for _ in range(200):
                time.sleep(.005)
                once.of(None, int)
    round_.work = work
    ahead.begin()
    assert over(round_)
    at = round_.log.index("his test")
    assert round_.log[at - 1] == "portfolio" and round_.log[at + 1:at + 3] == ["portfolio", "portfolio done"]


@pytest.mark.parametrize("what", ["a file changed", "the code was loaded anew", "another round began", "the switch is off"])
def test_it_ends_when_new_code_comes_or_the_switch_is_turned(round_, monkeypatch, what):
    def work(page):
        if page == "actions":
            if what == "a file changed":
                monkeypatch.setattr(ahead.code_reload, "changed", lambda: True)
            elif what == "the code was loaded anew":
                monkeypatch.setitem(sys.modules, "src.core.code_reload", NS())
            elif what == "another round began":
                ahead._STATE["of"] = object()
            else:
                round_.position = new_look.OFF
                return
            for _ in range(200):
                time.sleep(.005)
                once.of(None, int)
    round_.work = work
    ahead.begin()
    assert over(round_)
    assert round_.log[-1] == ("actions done" if "switch" in what else "actions") and "screener" not in round_.log and not compute_gate.busy()


def test_with_the_switch_off_or_the_counting_off_nothing_is_counted(round_, monkeypatch):
    round_.position = new_look.OFF
    ahead.begin()
    assert over(round_) and round_.log == []
    monkeypatch.setenv(ahead.OFF_ENV, "off")
    ahead._STATE.update(thread=None, ended=None)
    ahead.begin()
    assert ahead._STATE["thread"] is None


def test_the_old_look_never_loads_it():
    out = subprocess.run([sys.executable, "-c", "import sys; from src.core import new_look; print(new_look.begin(lambda: False), any(m.startswith('src.newlook') for m in sys.modules))"],
                         cwd=ROOT, capture_output=True, text=True, timeout=120, env={"PATH": "/usr/bin:/bin", "NEW_LOOK": "off", "HOME": "/tmp"})
    assert out.stdout.split()[-2:] == ["None", "False"], out.stdout + out.stderr[-1500:]


def test_no_page_is_counted_ahead_without_room(round_, monkeypatch):
    let_go = []
    monkeypatch.setattr(ahead.memory, "release_freed_memory", lambda: None)
    monkeypatch.setattr(at_hand, "let_go", lambda: let_go.append(1) or setattr(round_, "held", 900))
    round_.held = ahead.FULL_MB + 1                     # the lists go first, and then it fits
    ahead.begin()
    assert over(round_) and let_go and "guide done" in round_.log
    round_.log.clear()
    monkeypatch.setattr(at_hand, "let_go", lambda: None)
    round_.held = ahead.FULL_MB + 1
    ahead._STATE.update(thread=None, ended=None)
    ahead.begin()
    assert over(round_) and round_.log == []


def test_a_page_that_fails_does_not_end_the_round(round_):
    def work(page):
        if page == "portfolio":
            raise ValueError("no record")
    round_.work = work
    ahead.begin()
    assert over(round_) and "portfolio done" not in round_.log and "guide done" in round_.log


def test_a_count_given_up_is_no_part_that_failed():
    """A page goes on without a part that raised an Exception and would be kept with a hole in it."""
    assert not issubclass(ahead.Stopped, Exception)
    with once.watched(lambda: (_ for _ in ()).throw(ahead.Stopped())), pytest.raises(ahead.Stopped):
        kept.Apart(lambda: once.of(None, int)).result()         # asked in the count's own thread too
    assert once.asked() is None


def test_a_kept_page_given_up_leaves_its_lock_and_the_gate(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    monkeypatch.setattr(night, "_archive", lambda: None)
    k = kept.Kept("market", lambda: "s440")
    k.made.pop(k.name, None)

    def stop():
        raise ahead.Stopped
    with once.watched(stop), pytest.raises(ahead.Stopped):
        k.figures(lambda: once.of(None, lambda: {"a": 1}))
    assert not k.lock.locked() and not compute_gate.busy() and k.name not in k.made
    assert k.figures(lambda: once.of(None, lambda: {"a": 1})) == {"a": 1}
    k.made.pop(k.name, None)


# ── what outlives an update ───────────────────────────────────────────────────

def test_changed_tells_a_pull_without_unloading_anything(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("a = 1")
    mods = {"src.x": NS(__file__=str(f)), "pandas": NS(__file__=str(f))}
    assert not code_reload.changed(mods)                # not seen yet: nothing to compare it with
    code_reload.mark_loaded(mods)
    try:
        assert not code_reload.changed(mods)
        f.write_text("a = 12")
        assert code_reload.changed(mods) and set(mods) == {"src.x", "pandas"}
    finally:
        code_reload._SEEN.pop(str(f), None)


def test_the_gate_is_one_for_the_code_before_and_after_an_update():
    """This module is loaded anew with an update. With a gate of its own the new code computed beside the old: 4,028 MB in the trial of 2 January 2027."""
    spec = importlib.util.spec_from_file_location("gate_after_a_pull", compute_gate.__file__)
    after = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(after)
    order = []
    with compute_gate.turn("the code before"):
        assert after.busy() and after.mine()
        new = threading.Thread(target=lambda: after.serialised(lambda: order.append("new"))())
        new.start()
        assert until(lambda: compute_gate.waiting() == after.waiting() == 1)
        time.sleep(.05)
        order.append("old")
    new.join(30)
    assert order == ["old", "new"] and not after.busy() and after.waiting() == 0 and after.holder() is None


@pytest.fixture
def share(monkeypatch):
    m = {"key": "yesterday", "ground": NS(of="yesterday"), "made": OrderedDict(), "form": kept.form()}
    monkeypatch.setattr(stock, "_memory", lambda: m)
    monkeypatch.setattr(stock, "_key", lambda: "today")
    monkeypatch.setattr(stock, "_asked", lambda: "ITC")
    monkeypatch.setattr(stock, "page", lambda g, code: {"co": code, "of": g.of})
    monkeypatch.setattr(stock.night, "share", lambda *a, **k: None)
    monkeypatch.setattr(stock.night, "last_share", lambda *a, **k: None)
    return m


def test_the_stock_page_shows_its_last_figures_while_the_next_ground_is_made(share):
    got = []
    with stock._LOCK:                                   # another reader's making holds it, for half a minute
        t = threading.Thread(target=lambda: got.append(stock.kept()))
        t.start()
        t.join(30)
    assert got == [({"co": "ITC", "of": "yesterday"}, False)]
    share["form"] = "other new pages"                   # its script may not know their form
    assert stock.kept() is None


def test_a_last_share_that_cannot_be_made_costs_only_the_head_start(share, monkeypatch):
    monkeypatch.setattr(stock, "page", lambda g, code: 1 / 0)
    assert stock.kept() is None


def test_the_ground_and_the_pages_made_of_it_change_together(share, monkeypatch):
    """A reader of the last ground was making his page while the new one came: his page must not stand among those of the new ground."""
    inside, go = threading.Event(), threading.Event()

    def page(g, code):
        if g.of == "yesterday":
            inside.set()
            go.wait(30)
        return {"co": code, "of": g.of}
    monkeypatch.setattr(stock, "page", page)
    monkeypatch.setattr(stock, "ground", lambda site: NS(of="today"))
    monkeypatch.setattr(stock, "_studies", lambda g: {})
    reader = threading.Thread(target=lambda: stock._make(share, "ITC"))
    reader.start()
    inside.wait(30)
    maker = threading.Thread(target=lambda: stock._first_share(None, share, "today", "ITC", None))
    maker.start()
    time.sleep(.05)
    go.set()
    reader.join(30)
    maker.join(30)
    assert share["key"] == "today" and share["made"]["ITC"]["of"] == "today"


def test_the_stock_pages_locks_outlive_an_update():
    held = code_reload.PERSISTENT["newlook_locks"]
    assert held["stock"] is stock._LOCK and held["stock made"] is stock._MADE and importlib.import_module("src.newlook.lib.ahead")._START is held["ahead"]
