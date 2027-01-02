"""S456: a reader's own test and the prices it was counted from. On 2 January 2027 a past price was corrected and the last day stayed: the site showed the old result until it was
started again. Here the real engine runs on made-up prices in a folder, and the bench on made-up runs."""
from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.engine import compute_gate
from src.engine import index_universe as iu
from src.engine.membership import members_on
from src.engine.owntest import files
from src.loaders import nse_early, nse_long, price_history
from src.loaders import own_test_tables as ot
from src.newlook import own_test
from src.newlook.lib import version
from tests.test_s388_own_test import APage, Slow, until

ROOT = Path(__file__).resolve().parents[1]
TEXT, OTHER = "1~from_270", "1~from_270~shares_10"          # from January 2022


# ── the engine on prices in a folder ──────────────────────────────────────────

@pytest.fixture(scope="module")
def made() -> dict[str, pd.DataFrame]:
    """Sixty shares that were in the Nifty 500 in 2022 and in 2026, from December 2007 to the page's last day."""
    held = iu.index_history("nifty_500")
    both = sorted(members_on(held, "2022-01-03", canonical=True) & members_on(held, "2026-12-01", canonical=True))[:60]
    days = pd.bdate_range("2007-12-03", "2026-12-31")
    rng = np.random.default_rng(4)
    line = 100 * np.exp(np.cumsum(rng.normal(np.linspace(0, .0012, len(both)), .015, (len(days), len(both))), axis=0))
    close = pd.DataFrame(line, index=days, columns=both).astype("float32")
    early, late = close[close.index < "2010-01-01"], close[close.index >= "2008-01-01"]
    return {nse_early.CLOSE_FILE: early, nse_early.VALUE_FILE: (early * 0 + 40).assign(ALL=9000.0), nse_long.CLOSE_FILE: late, nse_long.VALUE_FILE: late * 0 + 40}


@pytest.fixture
def folder(made, tmp_path, monkeypatch):
    def put(name: str, what: pd.DataFrame) -> None:
        what.to_parquet(tmp_path / "new")
        os.replace(tmp_path / "new", tmp_path / name)

    def tables(*locked) -> None:
        close = made[nse_long.CLOSE_FILE]
        ot.write(tmp_path / "new", close.index[-1], lock=pd.DataFrame([*locked, (close.columns[0], close.index[5], -1.0)], columns=["symbol", "date", "value"]), price=ot.stretches(close, close),
                 turnover=pd.DataFrame({"symbol": ot.ALL, "date": close.index, "value": 9000.0}))
        os.replace(tmp_path / "new", tmp_path / ot.FILE)
    for name, what in made.items():
        put(name, what)
    tables()
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    return SimpleNamespace(put=put, tables=tables, at=tmp_path)


def asked(b: own_test.Bench, id_: str, text: str) -> dict:
    return until(b, id_, text, "done", "broke", "prices", "cannot")["result"]["yours"]


def mended(close: pd.DataFrame) -> pd.DataFrame:
    """A split of June 2024 that had not been taken out of thirty shares: every price before it is halved, the last day is as it was."""
    return close.where((close.index >= "2024-06-03")[:, None] | ~close.columns.isin(close.columns[::2]), close / 2)


def test_a_corrected_price_gives_another_answer_though_the_last_day_stays(made, folder):
    b = own_test.Bench()
    was = asked(b, "a", TEXT)
    assert asked(b, "b", TEXT) == was
    folder.put(nse_long.CLOSE_FILE, mended(made[nse_long.CLOSE_FILE]))
    now = asked(b, "c", TEXT)
    assert now["last"] == was["last"] == "2026-12-31" and now["y"] > was["y"] + 1
    assert now == asked(own_test.Bench(), "fresh", TEXT)                # as a site that has just been started
    assert len(b.kept) == 1                                             # nothing of the old prices stays


def test_the_prices_held_are_read_anew(made, folder):
    """The kept result is one place, the prices in the worker's hand another: the next test, of other rules, was counted from those of before."""
    b = own_test.Bench()
    asked(b, "a", TEXT)
    panel = b.held["panel"]
    asked(b, "b", OTHER)
    assert b.held["panel"] is panel                                     # nothing new: not read again
    folder.put(nse_long.CLOSE_FILE, mended(made[nse_long.CLOSE_FILE]))
    now = asked(b, "c", "1~from_270~shares_15")
    assert b.held["panel"] is not panel and now == asked(own_test.Bench(), "fresh", "1~from_270~shares_15")


def test_the_days_at_a_price_limit_are_read_anew(made, folder):
    """The file of S388 is published by a job of its own too, and the closes stay as they are then."""
    b, held = own_test.Bench(), made[nse_long.CLOSE_FILE]
    was = asked(b, "a", TEXT)
    days = held.index[held.index >= "2021-12-01"]
    folder.tables(*((s, d, 2.0) for s in held.columns[40:] for d in days))      # the twenty that rose most could not be bought
    now = asked(b, "b", TEXT)
    assert now != was and now == asked(own_test.Bench(), "fresh", TEXT)


# ── the bench on made-up runs ─────────────────────────────────────────────────

@pytest.fixture
def name(monkeypatch):
    """The name of the prices, to be changed by the test."""
    now = SimpleNamespace(of=(("nse_long_close.parquet", "r2:a"),), asked=0)

    def prices():
        now.asked += 1
        return now.of
    monkeypatch.setattr(own_test, "prices", prices)
    now.to = lambda revision: setattr(now, "of", (("nse_long_close.parquet", revision),))
    return now


def test_the_same_prices_are_counted_once_and_others_again(name):
    ran = []
    b = own_test.Bench(lambda text, *_: ran.append(text) or {"n": len(ran)}, lambda want, text, *_: ran.append(want) or {"n": len(ran)})
    look = lambda id_, text, *want: next(t for _ in range(400) if (t := b.ask(id_, text, *want))["state"] == "done" or time.sleep(.01))["result"]["n"]
    assert [look("a", TEXT), look("b", TEXT), look("c", TEXT, "costs"), look("d", TEXT, "costs")] == [1, 1, 2, 2]
    name.to("r2:b")
    assert b.ask("e", OTHER)["state"] in ("wait", "run", "done") and {k[-1] for k in b.kept} <= {name.of}      # with the first question of anyone the old ones are gone
    assert [look("f", TEXT), look("g", TEXT, "costs"), look("h", TEXT)] == [4, 5, 4] and len(b.kept) == 3


def test_how_far_a_test_is_asks_no_name(name):
    b = own_test.Bench(Slow())
    until(b, "a", TEXT, "run")
    time.sleep(.05)
    before = name.asked
    assert [b.ask("a", TEXT)["state"] for _ in range(5)] == ["run"] * 5 and name.asked == before
    b.stop("a")


def test_prices_that_change_while_a_test_runs(name):
    """Its reader has the answer, nobody after him, and it stands under neither name."""
    ran, go = [], threading.Event()

    def run(text, last, beat, held):
        held.update(list="nifty_500", panel=SimpleNamespace(read={}))
        ran.append(name.of)
        go.wait(5)
        return {"n": len(ran)}
    b = own_test.Bench(run)
    until(b, "a", TEXT, "run")
    time.sleep(.05)
    name.to("r2:b")
    go.set()
    assert until(b, "a", TEXT, "done")["result"] == {"n": 1} and not b.kept and not b.held
    assert until(b, "b", TEXT, "done")["result"] == {"n": 2} == until(b, "c", TEXT, "done")["result"]
    name.to("r2:a")
    assert until(b, "d", TEXT, "done")["result"] == {"n": 3}


def test_prices_that_come_with_the_page_it_waits_for(name):
    """The name of the moment it begins counts, not that of the moment it was asked for."""
    b = own_test.Bench(lambda *_: {"of": name.of[0][1]})
    with APage():
        until(b, "a", TEXT, "run")
        time.sleep(.05)
        name.to("r2:b")
    assert until(b, "a", TEXT, "done")["result"] == {"of": "r2:b"} and [k[-1] for k in b.kept] == [name.of]


def test_an_older_copy_read_because_the_new_one_could_not_be_fetched(name):
    """R2 names the new prices and then does not give them: the copy of yesterday serves. Its answer is not kept under the name of the new ones."""
    copy = {"is": "r2:a"}
    name.to("r2:b")

    def run(text, last, beat, held):
        if "panel" not in held:
            held.update(list="nifty_500", panel=SimpleNamespace(read={"nse_long_close.parquet": copy["is"]}))
        return {"of": held["panel"].read["nse_long_close.parquet"]}
    b = own_test.Bench(run)
    assert until(b, "a", TEXT, "done")["result"] == {"of": "r2:a"} and not b.kept and not b.held
    copy["is"] = "r2:b"
    assert until(b, "b", TEXT, "done")["result"] == {"of": "r2:b"} and len(b.kept) == 1 and b.held


def test_the_seconds_told_are_those_of_reading_the_prices_again(name):
    b = own_test.Bench(Slow())
    b.held["list"], b.of = "nifty_500", name.of
    assert b.ask("a", "1~shares_25")["usual"] == own_test.USUAL_S[False]
    name.to("r2:b")
    assert b.ask("b", "1~shares_30")["usual"] == own_test.USUAL_S[True]
    b.stop("a"), b.stop("b")


# ── a pull ────────────────────────────────────────────────────────────────────

def test_other_code_has_a_bench_of_its_own(name, monkeypatch):
    """The bench outlives a pull (code_reload.PERSISTENT), and its functions are those of before it."""
    monkeypatch.setattr(own_test.code_reload, "PERSISTENT", {})
    monkeypatch.setattr(own_test.disk_memo, "code_fingerprint", lambda *_: "old")
    old = own_test.bench()
    old.run = Slow()
    until(old, "a", TEXT, "run")
    old.held.update(list="nifty_500", panel="450 MB")
    assert own_test.bench() is old                                      # a pull of data alone: it stays
    monkeypatch.setattr(own_test.disk_memo, "code_fingerprint", lambda *_: "new")
    new = own_test.bench()
    assert new is not old and new is own_test.bench() and not new.kept
    for _ in range(300):
        if old.worker is None:
            break
        time.sleep(.01)
    assert old.worker is None and not old.held and old.run.ran == [] and not compute_gate.busy()
    new.run = lambda *_: {"by": "new"}
    assert until(new, "a", TEXT, "done")["result"] == {"by": "new"}     # his page asks on, and the test begins anew


# ── the name ──────────────────────────────────────────────────────────────────

@pytest.fixture
def named(tmp_path, monkeypatch):
    """Every file of the name as a small one of its own."""
    def at(name: str) -> Path:
        p = tmp_path / name.replace("/", "_")
        if not p.exists():
            p.write_text(name)
        return p
    told = dict.fromkeys(files.FETCHED, "r2:a")
    monkeypatch.delenv("BACKTEST_PAGE_FILES", raising=False)
    monkeypatch.setattr(version, "held", at)
    monkeypatch.setattr(files, "COUNTS", tuple(at(p.name) for p in files.COUNTS))
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda name, dataset=None: told[name] if dataset == files.FETCHED[name] else None)
    monkeypatch.setattr(nse_long, "_named_by_release", lambda *_: None)
    return at, told


@pytest.mark.parametrize("what", [*files.DATA, *(p.name for p in files.COUNTS), *files.FETCHED, "code"])
def test_each_file_changes_the_name(named, monkeypatch, what):
    at, told = named
    was = own_test.prices()
    assert own_test.prices() == was
    if what == "code":
        monkeypatch.setattr(own_test.disk_memo, "code_fingerprint", lambda *_: "another")
    elif what in told:
        told[what] = "r2:b"
        assert own_test.prices() == was                                 # asked within the last ten minutes
        monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    else:
        at(what).write_text(what[::-1])
    now = own_test.prices()
    assert [a[0] for a, b in zip(was, now, strict=True) if a != b] == [what]


def test_the_name_reads_no_file_twice_and_asks_nobody_again(named, monkeypatch):
    was = own_test.prices()
    monkeypatch.setattr(version.hashlib, "file_digest", lambda *_: pytest.fail("read again"))
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda *_: pytest.fail("asked again"))
    monkeypatch.setattr(own_test, "ThreadPoolExecutor", lambda *_: pytest.fail("nobody is to be asked"))
    assert own_test.prices() == was


OPENED: set[str] | None = None


def _heard(event: str, args: tuple) -> None:
    if OPENED is not None and event == "open" and isinstance(args[0], (str, os.PathLike)):
        OPENED.add(os.path.abspath(os.fspath(args[0])))


def test_what_a_test_reads_is_in_its_name(folder, monkeypatch):
    """A file read and not named would bring the old answer back the day it is corrected. Parquet is opened outside of Python, so its reader is asked."""
    global OPENED
    from src.loaders import nse_calendar
    from src.newlook.figures import backtest
    from src.newlook.lib import names
    last = backtest.last_day()                                          # the page's own reading
    for read_once in (names._whole, names._listed, nse_calendar._lists):
        read_once.cache_clear()
    monkeypatch.setattr(version, "_SEEN", {})
    real = pd.read_parquet
    monkeypatch.setattr(pd, "read_parquet", lambda path, *a, **k: OPENED.add(os.path.abspath(os.fspath(path))) or real(path, *a, **k))
    sys.addaudithook(_heard)
    OPENED = set()
    try:
        held: dict = {}
        for more in ("", "~value_0-20000~traded_20", "~mintrade_5~filter_all~fidx_mid150", "~large_n50~amount_500000", "~list_n750"):
            own_test.run_one(TEXT + more, last, lambda _: None, held)
    finally:
        opened, OPENED = OPENED, None
    of_ours = {Path(p).relative_to(ROOT).as_posix() for p in opened if Path(p).is_relative_to(ROOT) and not p.endswith((".py", ".pyc", ".pyi"))}
    named = {f"data/{f}" for f in files.DATA} | {p.relative_to(ROOT).as_posix() for p in files.COUNTS}
    assert {p for p in of_ours if p.startswith(("data/", "nse_index_rebuild/"))} <= named
    assert {"data/membership_history.json", "data/nse_indices_history.parquet", "nse_index_rebuild/shares/counts.csv"} <= of_ours       # it does hear them
    assert all((ROOT / f).is_file() for f in named)


def test_every_fetched_file_is_named(folder, monkeypatch):
    """The ones of R2, asked at the place where all of them are fetched."""
    monkeypatch.delenv("BACKTEST_PAGE_FILES")
    asked_ = {}

    def fetch(name, base, cache, as_of=None, try_r2=True, dataset=None):
        asked_[name] = dataset or nse_long.R2_DATASETS[name]
        return folder.at / name if (folder.at / name).exists() else None
    monkeypatch.setattr(nse_long, "_fetch", fetch)
    monkeypatch.setattr(nse_long, "load", lambda **_: (pd.read_parquet(fetch(nse_long.CLOSE_FILE, "", "")), None, {"revision": "x"}))
    files.panel("nifty_500"), files.value()
    assert asked_ == files.FETCHED


def test_a_folder_with_the_prices_in_one_form_is_asked_for_no_other(tmp_path, monkeypatch):
    """S402: the one price file, or the two old ones; what the folder does not hold of the other form is not looked for on the net."""
    one, two = {*price_history.R2_DATASETS}, {nse_early.CLOSE_FILE, nse_early.VALUE_FILE, nse_long.CLOSE_FILE, nse_long.VALUE_FILE}
    monkeypatch.setattr(files, "FETCHED", dict.fromkeys((*one, *two, ot.FILE), "x"))
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    assert set(files.fetched()) == {*one, *two, ot.FILE}
    (tmp_path / nse_long.CLOSE_FILE).write_text("")
    assert set(files.fetched()) == {*two, ot.FILE} and files._prices_read(price_history.CLOSE_FILE, nse_early.CLOSE_FILE, nse_long.CLOSE_FILE) == (nse_early.CLOSE_FILE, nse_long.CLOSE_FILE)
    (tmp_path / price_history.CLOSE_FILE).write_text("")
    assert set(files.fetched()) == {*one, ot.FILE} and files._prices_read(price_history.CLOSE_FILE, nse_early.CLOSE_FILE, nse_long.CLOSE_FILE) == (price_history.CLOSE_FILE,)


def test_a_result_from_the_two_old_files_does_not_stand_for_the_one_that_was_not_had(tmp_path, monkeypatch):
    """S402: while the one price file is published and cannot be fetched, the old two are read. Their answer says so, and is not kept (Bench._is_of)."""
    monkeypatch.delenv("BACKTEST_PAGE_FILES", raising=False)
    monkeypatch.setattr(files, "FETCHED", dict.fromkeys((*price_history.R2_DATASETS, nse_early.CLOSE_FILE, nse_long.CLOSE_FILE), "x"))
    monkeypatch.setattr(files, "DATA_DIR", tmp_path)
    for name in (nse_early.CLOSE_FILE, nse_long.CLOSE_FILE):
        nse_long._write(tmp_path, name, b"old", "r2:old")
    read = lambda: files.copies(*files._prices_read(price_history.CLOSE_FILE, nse_early.CLOSE_FILE, nse_long.CLOSE_FILE))      # noqa: E731
    assert read() == {price_history.CLOSE_FILE: None, nse_early.CLOSE_FILE: "r2:old", nse_long.CLOSE_FILE: "r2:old"}
    nse_long._write(tmp_path, price_history.CLOSE_FILE, b"one", "r2:one")
    assert read() == {price_history.CLOSE_FILE: "r2:one"}


# ── R2's pointer and what was read by it ──────────────────────────────────────

@pytest.fixture
def store(tmp_path, monkeypatch):
    """R2 as the loader reads it: a pointer and the bytes it names."""
    now = SimpleNamespace(at="a", bytes=b"a", day="2027-01-01T20:00:00Z")

    class Reader:
        def __init__(self, _):
            pass

        def resolve_current(self, dataset, as_of=None):
            return SimpleNamespace(revision_sha256=now.at, as_of=as_of or "2027-01-01", manifest={"created_at": now.day})

        def read_bytes(self, ref):
            if now.bytes is None:
                raise OSError("R2 does not answer")
            return now.bytes
    monkeypatch.setattr("r2.consumers.r2_streamlit.enabled", lambda: True)
    monkeypatch.setattr("src.loaders.app_source.r2_config", lambda: object())
    monkeypatch.setattr("src.storage.r2.R2Archive", lambda _: None)
    monkeypatch.setattr("src.storage.reader.R2DatasetReader", Reader)
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    monkeypatch.setattr(nse_long, "PUBLISHED_AT", {})
    now.read = lambda **k: nse_long._fetch(price_history.CLOSE_FILE if price_history.on() else nse_long.CLOSE_FILE, "http://nowhere", tmp_path, **k)
    now.told = lambda: nse_long.published("http://nowhere", tmp_path)
    return now


def test_what_has_just_been_read_is_what_is_published(store):
    """The pointer is asked every ten minutes, a load asks each time: new prices read in between stood under the name of the old ones."""
    assert store.told() == "r2:a"
    store.at, store.bytes, store.day = "b", b"b", "2027-01-02T20:00:00Z"
    assert store.told() == "r2:a"
    store.read(as_of="2026-12-24")                                      # a day that was asked for is not the newest
    assert store.told() == "r2:a"
    assert store.read().read_bytes() == b"b" and store.told() == "r2:b"
    assert nse_long.PUBLISHED_AT["r2:b"] == "2027-01-02T20:00:00Z"      # the time "as of" stands by (version.newest)
    store.at, store.bytes = "c", None                                   # named and not to be had: the copy here serves, and says what it is
    assert store.read().read_bytes() == b"b" and store.told() == "r2:b" and nse_long._held_revision(store.read()) == "r2:b"


def test_the_release_gives_the_name_only_where_r2_never_did(monkeypatch):
    monkeypatch.setattr(nse_long, "_PUBLISHED", {"x": (0.0, "r2:a", 5.0), "y": (0.0, "release:1", None)})
    for path in "xyz":
        nse_long._just_read(Path(path), "release:2")
    assert {k: v[1] for k, v in nse_long._PUBLISHED.items()} == {"x": "r2:a", "y": "release:2"}
