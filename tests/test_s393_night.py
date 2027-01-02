"""S393: the new pages' figures are made by a nightly job and taken by the site only when they are of exactly what it holds. A wrong match is worse
than a slow page, so most of this file is about what must not be taken."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import threading
import time
from pathlib import Path

import pytest
import yaml
from botocore.exceptions import ClientError

from src.core import code_reload, disk_memo
from src.engine import compute_gate
from src.loaders import nse_long, screener_cache, shared_prices
from src.newlook import frame, pages
from src.newlook.lib import kept, night, pieces, version

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("newlook_night", ROOT / "scripts" / "newlook_night.py")
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

FIGURES = {"as_of": "2026-12-30", "D": {"rows": [["A", 1.5, None], ["B", 0.1 + 0.2, True]], "word": "\u20b9 5 crore"}}


class R2:
    """What the site and the job use of src/storage/r2.R2Archive."""

    def __init__(self):
        self.held, self.asked, self.fetched, self.cut = {}, 0, 0, None

    def head(self, key):
        self.asked += 1
        if key not in self.held:
            raise ClientError({"ResponseMetadata": {"HTTPStatusCode": 404}}, "HeadObject")
        body = self.held[key]
        return {"ETag": f'"{hashlib.md5(body).hexdigest()}"', "ContentLength": len(body)}

    def get_file(self, key, path):
        self.fetched += 1
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(self.held[key][:self.cut])
        return Path(path)

    def put_file(self, key, path, **_):
        self.held[key] = Path(path).read_bytes()


@pytest.fixture(autouse=True)
def bench(monkeypatch, tmp_path):
    """A machine of its own: nothing in memory, nothing on its disk, an R2 that is empty, a clock that can be put on."""
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "memo"))
    monkeypatch.setattr(night, "_STATE", {})
    monkeypatch.setattr(night, "_FIRST", {})
    monkeypatch.setattr(version, "newest", lambda: None)
    monkeypatch.setattr(night, "_LOCKS", {w: threading.Lock() for w in night.KEYS})
    r2 = R2()
    monkeypatch.setattr(night, "_archive", lambda: r2)
    monkeypatch.setattr(pieces, "_made", lambda: tmp_path / "made")
    for name in ("newlook_made", "newlook_parts"):
        monkeypatch.setitem(code_reload.PERSISTENT, name, {})
    r2.clock = 1000.0
    monkeypatch.setattr(night.time, "monotonic", lambda: r2.clock)
    return r2


def night_file(tmp_path, key="tonight", figures=FIGURES, made=None, page="market", code="ours") -> bytes:
    at = tmp_path / "file.zip"
    parts = [(f"{page}.json", frame.text(figures))]
    told = {"key": key, "code": code, "as_of": figures.get("as_of"), "made": {}}
    for folder, files in (made or {}).items():
        told["made"][folder] = sorted(files)
        parts += [(f"made/{folder}/{n}", b) for n, b in files.items()]
    night.write(at, {page: told}, parts)
    return at.read_bytes()


def put(r2, tmp_path, **k):
    r2.held[night.KEYS["pages"]] = night_file(tmp_path, **k)


# ── what is taken ─────────────────────────────────────────────────────────────

def test_the_figures_come_as_the_site_would_send_them(bench, tmp_path):
    put(bench, tmp_path)
    got = night.take("market", "tonight")
    assert got == FIGURES and frame.text(got) == frame.text(FIGURES)
    bench.clock += 3600
    assert night.take("market", "tonight") and (bench.asked, bench.fetched) == (1, 1)       # R2 is not asked again while they are right


def test_after_a_restart_the_copy_on_this_machine_serves(bench, tmp_path):
    put(bench, tmp_path)
    night.take("market", "tonight")
    night._STATE.clear()
    assert night.take("market", "tonight") == FIGURES and bench.asked == 1


@pytest.mark.parametrize("key", ["another evening", "", "tonigh", "tonight "])
def test_figures_of_another_name_are_never_taken(bench, tmp_path, key):
    put(bench, tmp_path)
    assert night.take("market", key) is None


def test_a_page_the_night_left_out_is_not_taken(bench, tmp_path):
    put(bench, tmp_path)
    assert night.take("sectors", "tonight") is None and night.take("market", "tonight")


def test_no_file_and_no_r2(bench, monkeypatch):
    assert night.take("market", "tonight") is None and night.share("tonight", "ITC") is None
    monkeypatch.setattr(night, "_archive", lambda: None)
    bench.clock += 100
    assert night.take("market", "tonight") is None


def test_r2_is_asked_once_a_minute_and_a_new_night_is_found(bench, tmp_path):
    put(bench, tmp_path, key="last night")
    assert [night.take("market", "tonight") for _ in range(5)] == [None] * 5 and bench.asked == 1
    put(bench, tmp_path, key="tonight")
    assert night.take("market", "tonight") is None
    bench.clock += 61
    assert night.take("market", "tonight") == FIGURES and bench.fetched == 2


def test_the_same_file_is_not_fetched_again_and_again(bench, tmp_path):
    put(bench, tmp_path, key="last night")
    for _ in range(5):
        night.take("market", "tonight")
        bench.clock += 61
    assert (bench.asked, bench.fetched) == (5, 1)


# ── what is broken ────────────────────────────────────────────────────────────

def test_a_download_that_broke_off_is_asked_for_again(bench, tmp_path):
    put(bench, tmp_path)
    bench.cut = 200
    assert night.take("market", "tonight") is None
    bench.cut = None
    bench.clock += 61
    assert night.take("market", "tonight") == FIGURES


def test_half_a_file_in_r2_is_refused_once_and_for_all(bench, tmp_path):
    whole = night_file(tmp_path)
    bench.held[night.KEYS["pages"]] = whole[:len(whole) // 2]
    for _ in range(4):
        assert night.take("market", "tonight") is None
        bench.clock += 61
    assert bench.fetched == 1
    bench.held[night.KEYS["pages"]] = whole
    assert night.take("market", "tonight") == FIGURES


def test_bytes_that_are_not_those_r2_told_of(bench, tmp_path, monkeypatch):
    put(bench, tmp_path)
    monkeypatch.setattr(bench, "head", lambda key, h=bench.head: h(key) | {"ETag": '"0"'})
    assert night.take("market", "tonight") is None


def test_a_copy_that_went_bad_on_this_disk_is_thrown_away(bench, tmp_path):
    put(bench, tmp_path)
    night.take("market", "tonight")
    at = night._STATE["pages"]["path"]
    body = bytearray(at.read_bytes())
    body[60] ^= 1
    at.write_bytes(body)
    assert night.take("market", "tonight") is None and not at.exists()      # while the site runs: the part proves itself each time it is read
    night._STATE.clear()
    at.write_bytes(body)
    bench.held.clear()
    assert night.take("market", "tonight") is None and not at.exists()      # after a restart: the file does


def test_a_list_that_says_other_than_its_parts(bench, tmp_path):
    at = tmp_path / "f.zip"
    told = night.write(at, {"market": {"key": "tonight"}}, [("market.json", b"{}")])
    import zipfile
    with zipfile.ZipFile(at, "w") as z:
        z.writestr("market.json", b'{"other": 1}')
        z.writestr(night.LIST, json.dumps(told))
    bench.held[night.KEYS["pages"]] = at.read_bytes()
    assert night.take("market", "tonight") is None


def test_a_list_of_another_form(bench, tmp_path, monkeypatch):
    monkeypatch.setattr(night, "FORM", 99)
    put(bench, tmp_path)
    monkeypatch.undo()
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "memo"))
    monkeypatch.setattr(night, "_STATE", {})
    monkeypatch.setattr(night, "_archive", lambda: bench)
    assert night.take("market", "tonight") is None


# ── the files of the rows ─────────────────────────────────────────────────────

def _with_rows(tmp_path):
    each = pieces.each("watchlist", {"ITC": [1], "TCS": [2]})
    table = pieces.table("names", {"ITC": "ITC"})
    made = {p.name: {f.name: f.read_bytes() for f in p.iterdir()} for p in (tmp_path / "made").iterdir()}
    shutil.rmtree(tmp_path / "made")
    return {"as_of": "2026-12-30", "_with": {"NAMES": table}, "_each": each}, made


def test_the_files_of_the_rows_come_with_the_figures_and_come_again(bench, tmp_path):
    data, made = _with_rows(tmp_path)
    assert len(made) == 2 and not pieces.there(data)
    put(bench, tmp_path, figures=data, made=made, page="watchlist")
    k = kept.Kept("watchlist", lambda: "x")
    k._key = lambda: "tonight"
    assert pieces.ready(k) == (data, True) and pieces.there(data)
    shutil.rmtree(tmp_path / "made")                                        # a new checkout
    assert pieces.ready(k) == (data, True) and pieces.there(data)


def test_a_folder_that_cannot_be_written_leaves_the_making_to_the_site(bench, tmp_path, monkeypatch):
    data, made = _with_rows(tmp_path)
    put(bench, tmp_path, figures=data, made=made, page="watchlist")
    monkeypatch.setattr(pieces, "_write", lambda *a: None)
    k = kept.Kept("watchlist", lambda: "x")
    k._key = lambda: "tonight"
    assert pieces.ready(k) is None


# ── the site's own way ────────────────────────────────────────────────────────

def test_the_night_comes_first_and_the_making_only_without_it(bench, tmp_path):
    now = {"v": "e1"}
    k = kept.Kept("market", lambda: now["v"])
    assert k.ready() is None and k.figures(lambda: {"own": 1}) == {"own": 1}
    now["v"] = "e2"
    assert k.ready() == ({"own": 1}, False)                                 # the evening before, under its date
    put(bench, tmp_path, key=k._key())
    bench.clock += 61
    assert k.newer() == "here" and k.ready() == (FIGURES, True) and k.figures(lambda: 1 / 0) == FIGURES
    code_reload.PERSISTENT["newlook_made"].clear()
    night._STATE.clear()
    bench.held.clear()
    assert k.ready() == (FIGURES, True)                                     # kept on the disk as our own are


def test_figures_of_other_code_have_another_name(bench, tmp_path, monkeypatch):
    k = kept.Kept("market", lambda: "same data")
    put(bench, tmp_path, key=k._key())
    monkeypatch.setattr(kept, "form", lambda *a: "other code")
    assert kept.Kept("market", lambda: "same data").ready() is None and k.ready()


def test_one_making_at_a_time_and_an_own_test_waits(bench):
    monkey = {"in": 0, "most": 0}

    def make():
        monkey["in"] += 1
        monkey["most"] = max(monkey["most"], monkey["in"])
        time.sleep(.15)
        monkey["in"] -= 1
        return {"a": 1}
    each = [kept.Kept(p, lambda: "e") for p in ("market", "sectors", "indices")]
    threads = [threading.Thread(target=k.figures, args=(make,)) for k in each]
    [t.start() for t in threads]
    time.sleep(.05)
    assert compute_gate.busy()
    with compute_gate.turn("a reader's own test"):
        assert monkey["in"] == 0
    [t.join() for t in threads]
    assert monkey["most"] == 1 and not compute_gate.busy()


# ── between new data and its night ────────────────────────────────────────────

LAST = {"as_of": "2026-12-30", "D": "last evening"}
NEXT = {"as_of": "2026-12-31", "D": "tonight"}


@pytest.fixture
def evening(bench, tmp_path, monkeypatch):
    """A page of which the night's file has last evening's figures, and data that is newer. `k.now`: what the site holds."""
    monkeypatch.setattr(kept, "code", lambda: "ours")
    put(bench, tmp_path, key="last", figures=LAST)
    k = kept.Kept("market", lambda: "")
    k.now = "last"
    k._key = lambda: k.now
    assert k.ready() == (LAST, True)
    k.now = "tonight"
    bench.clock += 61
    return k


def test_last_evenings_figures_stand_until_the_night_has_come(evening, bench, tmp_path):
    for _ in range(3):
        assert evening.ready() == (LAST, False) and evening.newer() == "coming"
    assert bench.asked == 2                                                 # once for last evening's, once for tonight's in this minute
    put(bench, tmp_path, key="tonight", figures=NEXT)
    bench.clock += 61
    assert evening.ready() == (LAST, False)                                 # R2 is asked when they stand, not before
    assert evening.newer() == "here" and evening.ready() == (NEXT, True)


def test_after_45_minutes_the_site_makes_them_itself(evening, bench):
    assert evening.newer() == "coming"
    bench.clock += night.COMING_S - 1
    assert evening.newer() == "coming"
    bench.clock += 1
    assert evening.newer() == "" and evening.ready() == (LAST, False)


def test_a_restart_does_not_begin_the_45_minutes_again(evening, bench, monkeypatch):
    now = time.time()
    for ago, said in ((44 * 60, "coming"), (46 * 60, ""), (-5 * 60, "coming"), (-60 * 60, "")):     # the last two: a clock that was set back
        night._FIRST.clear()
        monkeypatch.setattr(version, "newest", lambda ago=ago: now - ago)
        assert evening.newer() == said, ago


def test_after_a_restart_with_an_empty_disk_the_last_evening_comes_from_r2(evening, bench, tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "new machine"))
    code_reload.PERSISTENT["newlook_made"].clear()
    night._STATE.clear()
    assert evening.ready() == (LAST, False) and evening.newer() == "coming"


@pytest.mark.parametrize("what", ["other code", "no file", "the page is not in it"])
def test_nothing_is_waited_for_that_cannot_come(evening, bench, tmp_path, monkeypatch, what):
    if what == "other code":
        monkeypatch.setattr(kept, "code", lambda: "newer")
    else:
        night._STATE.clear()
        shutil.rmtree(tmp_path / "memo" / "newlook_night")
        bench.held.clear()
        if what != "no file":
            put(bench, tmp_path, key="tonight", page="sectors")
    assert evening.ready() == (LAST, False) and evening.newer() == ""


def test_figures_of_other_code_are_not_taken_from_last_night(bench, tmp_path, monkeypatch):
    monkeypatch.setattr(kept, "code", lambda: "newer")
    put(bench, tmp_path, key="last", figures=LAST)
    k = kept.Kept("market", lambda: "")
    k._key = lambda: "tonight"
    assert k.ready() is None


def test_nobody_waits_while_another_reader_asks_r2(evening, bench, monkeypatch):
    evening.ready()
    with night._LOCKS["pages"]:
        monkeypatch.setattr(night, "WAIT_S", 60)
        assert evening.newer() == "coming"                                  # at once: the test would stand still


def test_all_parts_of_a_page_are_of_the_one_evening(bench, tmp_path, monkeypatch):
    monkeypatch.setattr(kept, "code", lambda: "ours")
    data, made = _with_rows(tmp_path)
    put(bench, tmp_path, key="last", figures=data, made=made, page="watchlist")
    k = kept.Kept("watchlist", lambda: "")
    k._key = lambda: "last"
    assert pieces.ready(k) == (data, True)
    shutil.rmtree(tmp_path / "made")
    k._key = lambda: "tonight"
    assert pieces.ready(k) == (data, False) and pieces.there(data)          # its rows again, by the name they were made under


@pytest.mark.parametrize(("said", "sent", "ends"), [("coming", ["frame", "early"], True), ("here", ["frame", "early", "figures"], True), ("", ["frame", "early"], False)])
def test_the_run_ends_while_the_night_is_awaited(monkeypatch, said, sent, ends):
    from types import SimpleNamespace as NS

    from src.newlook import route
    went, now = [], {"new": False}

    def newer():
        now["new"] = said == "here"
        return said
    monkeypatch.setattr(frame, "_send", lambda kind, data: went.append((kind, data)))
    monkeypatch.setattr(frame, "_GOOD", {})
    monkeypatch.setattr(frame.st, "session_state", {})
    monkeypatch.setattr(frame.st, "query_params", NS(get=lambda k, d=None: d, to_dict=dict))
    monkeypatch.setattr(pages, "asked", lambda: "market")
    monkeypatch.setattr(frame.Look, "_module", lambda self: NS(kept=lambda: (NEXT, True) if now["new"] else (LAST, False), newer=newer))
    monkeypatch.setattr(route, "_rest", lambda look: None)
    monkeypatch.setattr(route.st, "stop", lambda: went.append(("end", b"")))
    look = frame.begin()
    assert [k for k, _ in went] == [*sent, *(["end"] if ends else [])] and (look is None) == ends
    head = json.loads(went[1][1].split(b"\n")[0])
    assert head["busy"] == "old" and head["as_of"] == "2026-12-30"           # under their own date, with the line that newer ones are on their way


def test_the_datas_own_time_is_the_newest_of_its_parts(monkeypatch):
    from r2.consumers import r2_streamlit
    from src.loaders import app_pack
    monkeypatch.undo()
    monkeypatch.setenv(r2_streamlit.ENV_FLAG, "1")
    monkeypatch.setattr(screener_cache, "revision", lambda: "s1")
    monkeypatch.setattr(version, "long_file", lambda: "r2:l1")
    monkeypatch.setitem(app_pack._STATE, "made", None)
    monkeypatch.setattr(version, "_committed", lambda: 1000.0)
    monkeypatch.setattr(r2_streamlit, "PUBLISHED", {})
    assert version.newest() is None                                         # the store's time is not known: by the first look alone
    monkeypatch.setattr(r2_streamlit, "PUBLISHED", {"s1": "2026-12-31T18:08:00Z"})
    monkeypatch.setattr(nse_long, "PUBLISHED_AT", {"r2:l1": "2026-12-31T18:21:00+00:00"})
    assert version.newest() == version._when("2026-12-31T18:21:00Z") > version._when("2026-12-31T18:08:00Z")
    monkeypatch.setitem(app_pack._STATE, "made", version._when("2026-12-31T18:30:00Z"))
    assert version.newest() == version._when("2026-12-31T18:30:00Z")


def test_when_the_files_were_committed_is_read_from_git():
    version._SEEN_COMMIT.clear()
    at = version._committed()
    assert at is None or 1.7e9 < at < time.time() + 86400                   # None where the checkout has no git


# ── the stock page ────────────────────────────────────────────────────────────

def _shares(bench, tmp_path):
    at = tmp_path / "s.zip"
    night.write(at, {"stock": {"key": "tonight", "code": "ours", "first": "ITC", "unknown": {"as_of": "2026-12-30", "kind": "unknown"}, "left_out": ["BAD"]}},
                [("ITC.json", b'{"co": "ITC"}'), ("M&M.json", b'{"co": "M&M"}')])
    bench.held[night.KEYS["stock"]] = at.read_bytes()


def test_a_share_its_first_an_unknown_one_and_one_left_out(bench, tmp_path):
    _shares(bench, tmp_path)
    assert night.share("tonight", "M&M") == {"co": "M&M"} and night.share("tonight", "") == {"co": "ITC"}
    assert night.share("tonight", "NOPE") == {"as_of": "2026-12-30", "kind": "unknown", "co": "NOPE", "typed": "NOPE", "code": "NOPE"}
    assert night.share("tonight", "BAD") is None and night.share("yesterday", "ITC") is None


def test_the_stock_page_needs_no_ground_then_and_lets_go_of_an_old_one(bench, tmp_path, monkeypatch):
    from src.newlook.figures import stock
    _shares(bench, tmp_path)
    m = {"key": "yesterday", "ground": object(), "made": {}}
    monkeypatch.setattr(stock, "_memory", lambda: m)
    monkeypatch.setattr(stock, "_key", lambda: "tonight")
    monkeypatch.setattr(stock, "_asked", lambda: "ITC")
    monkeypatch.setattr(stock, "ground", lambda site: 1 / 0)
    assert stock.kept() == ({"co": "ITC"}, True) and m["ground"] is None
    assert stock.figures(None) == {"co": "ITC"}


def test_a_share_stands_by_its_page_of_last_evening_and_no_ground_is_made(bench, tmp_path, monkeypatch):
    from src.newlook.figures import stock
    _shares(bench, tmp_path)
    m = {"key": None, "ground": None, "made": {}}
    now = {"code": "ours", "key": "the next evening"}
    monkeypatch.setattr(stock, "_memory", lambda: m)
    monkeypatch.setattr(stock, "_key", lambda: now["key"])
    monkeypatch.setattr(stock, "_asked", lambda: "ITC")
    monkeypatch.setattr(kept, "code", lambda: now["code"])
    assert stock.kept() == ({"co": "ITC"}, False) and stock.newer() == "coming"
    bench.clock += night.COMING_S
    assert stock.newer() == ""
    now["code"] = "newer"
    assert stock.kept() is None
    now.update(code="ours", key="tonight")
    assert stock.kept() == ({"co": "ITC"}, True)


# ── the name ──────────────────────────────────────────────────────────────────

@pytest.fixture
def named(monkeypatch, tmp_path):
    files = {n: tmp_path / n for n in ("prices", "closes", "closes.revision", "own", "list")}
    for p in files.values():
        p.write_text(p.name)
    now = {"store": "r1", "long": "l1", "code": "c1", "tools": ("1", "2")}
    monkeypatch.setattr(screener_cache, "revision", lambda: now["store"])
    monkeypatch.setattr(shared_prices, "watched_files", lambda: {n: files[n] for n in ("prices", "closes", "closes.revision")})
    monkeypatch.setattr(version, "held", lambda n: files["list" if n in version.LISTS else "own"])
    monkeypatch.setattr(version, "long_file", lambda: now["long"])
    monkeypatch.setattr(version, "tools", lambda: now["tools"])
    monkeypatch.setattr(disk_memo, "code_fingerprint", lambda *a: now["code"])
    return files, now, lambda: version.of("market", ("own",))


def test_the_name_is_the_same_on_two_machines(named, tmp_path):
    files, _, name = named
    was = name()
    for p in files.values():                                                # written at another time, as by another checkout
        os.utime(p, ns=(1, 1))
    files["closes.revision"].write_text("release:abc")                      # one had the closes from R2, the other from the release
    assert name() == was


@pytest.mark.parametrize("what", ["prices", "closes", "own", "list", "store", "long", "code", "tools"])
def test_anything_else_is_another_name(named, what):
    files, now, name = named
    was = name()
    if what in files:
        s = files[what].stat()
        files[what].write_text(files[what].read_text()[::-1])               # as long as before, and dated as before
        os.utime(files[what], ns=(s.st_atime_ns, s.st_mtime_ns))
    else:
        now[what] = "other"
    assert name() != was


def test_the_first_of_a_month_is_another_name(named, monkeypatch):
    """The pages then say that the month before is over, though no new data has come; from 8 in the morning, when a job makes them anew."""
    from datetime import datetime

    from src.core import market_time
    days = {}
    for day in ("2026-12-30T23:59", "2026-12-31T23:59", "2027-01-01T00:01", "2027-01-01T08:01"):
        monkeypatch.setattr(market_time, "ist_now", lambda day=day: datetime.fromisoformat(day))
        days[day] = named[2]()
    assert days["2026-12-30T23:59"] == days["2026-12-31T23:59"] == days["2027-01-01T00:01"] != days["2027-01-01T08:01"]


def test_a_missing_file_has_a_name_of_its_own(named):
    files, _, name = named
    was = name()
    files["own"].unlink()
    assert name() != was and version.stamp(None) == (None,)


def test_every_list_in_the_name_is_there():
    """highest_close.json is written by the long file's job, the first time after the launch; without it the name says so and the pages fall back (S368)."""
    assert {f for f in (*version.LISTS, *version.APART) if not (ROOT / "data" / f).is_file()} <= {"highest_close.json"}


def test_the_long_file_is_named_without_being_read(monkeypatch, tmp_path):
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    asked = []
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda name: asked.append(1) or "r2:abc")
    monkeypatch.setattr(nse_long, "_named_by_release", lambda base, name: 1 / 0)
    assert [nse_long.published(cache=tmp_path) for _ in range(3)] == ["r2:abc"] * 3 and len(asked) == 1
    assert not (tmp_path / nse_long.CLOSE_FILE).exists()
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})                         # nobody answers: the copy here, which a page would read
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda name: None)
    monkeypatch.setattr(nse_long, "_named_by_release", lambda base, name: None)
    nse_long._write(tmp_path, nse_long.CLOSE_FILE, b"x", "r2:old")
    assert nse_long.published(cache=tmp_path) == "r2:old"


def test_the_report_of_the_long_file_is_in_the_name_of_the_page_that_reads_it(monkeypatch, tmp_path):
    """Right after #931 the night left the Data page out: it reads what the long file's build told (its split-offs), and its name did not hold that file."""
    from src.newlook.figures import data
    readers = {p.stem for p in (ROOT / "src/newlook/figures").glob("*.py") if "demergers_left" in p.read_text(encoding="utf-8")}
    assert readers == {"data"} and data.CACHED == (nse_long.REPORT_FILE,)
    told = {nse_long.CLOSE_FILE: "r2:closes", nse_long.REPORT_FILE: "r2:report"}
    monkeypatch.setattr(nse_long, "_named_on_r2", told.get)
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    before = data._version()
    assert data._version() == before
    told[nse_long.REPORT_FILE] = "r2:another"
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    assert data._version() != before
    from src.core import config
    opened = {str(Path(config.DATA_DIR).resolve() / f"{nse_long.REPORT_FILE}{end}") for end in ("", ".revision")}
    assert script.unnamed(opened, set(), data.CACHED) == [] and len(script.unnamed(opened, set())) == 2


# ── the job ───────────────────────────────────────────────────────────────────

def test_a_file_outside_the_name_is_found(monkeypatch, tmp_path):
    from src.core import config
    monkeypatch.setattr(config, "DATA_DIR", str(tmp_path / "cache"))
    from src.loaders import app_pack
    monkeypatch.setitem(app_pack._STATE, "dir", tmp_path / "pack")
    d = ROOT / "data"
    opened = {str(tmp_path / "pack" / "data" / "packed.csv"), str(d / "benchmarks.csv"), str(d / "new_list.csv"), str(ROOT / "app.py"), str(tmp_path / "cache" / "nse_long_close.parquet"),
              str(tmp_path / "cache" / "else.parquet"), "/etc/hosts"}
    assert script.unnamed(opened, {"benchmarks.csv"}) == ["else.parquet", "new_list.csv", "packed.csv"]


def test_what_the_app_pack_opens_itself_no_page_has_read():
    """It puts all its files down for whatever page asks first; GitHub run 53021922268 left every page out for that."""
    there = {}
    exec(compile("def ask(q):\n    return q()\n", str(ROOT / "src" / "loaders" / "app_pack.py"), "exec"), there)  # noqa: S102
    assert there["ask"](script._by_the_pack) and not script._by_the_pack()


@pytest.fixture
def job(monkeypatch, bench, tmp_path):
    """The run without its processes: `now` are the names, `said` what each page's process tells."""
    now, said, made = {p: f"{p}1" for p in script.PAGES}, {}, []

    def child(*args, memo):
        if args[0] == "--days":
            return "DAYS 2026-12-31 " + said.get("index", "2026-12-31")
        if args[0] == "--names":
            return "NAMES " + json.dumps({p: now[p] for p in args[1:]}) + "\n"
        page, work = args[1], Path(args[args.index("--out") + 1])
        made.append(page)
        told = {"key": now[page], "same": True, "unnamed": [], "seconds": 1, "mb": 1, "made": []} | said.get(page, {})
        if told.pop("fails", False):
            return None
        meanwhile = told.pop("meanwhile", None)
        (work / f"{page}.json").write_bytes(frame.text({"of": told["key"]}))
        for folder in told["made"]:
            (work / "made" / folder).mkdir(parents=True, exist_ok=True)
            (work / "made" / folder / "a.json").write_text(f'"{folder}"')
        (work / f"{page}-0.about").write_text(json.dumps(told))
        now.update(told.pop("then", {}))
        if meanwhile:
            with monkeypatch.context() as m:        # the other night is on a machine of its own
                m.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "another machine"))
                meanwhile()
        return ""
    monkeypatch.setattr(script, "_child", child)

    def run():
        made.clear()
        left = script.run(tmp_path / "out", bench, [*script.PAGES], jobs=1)
        s = night._fetch("pages", {}, bench)
        return left, {p: json.loads(night._part(s, f"{p}.json"))["of"] for p in s["list"]["pages"]}
    return now, said, made, run


def test_the_job_makes_every_page_and_then_only_what_is_new(job):
    now, _, made, run = job
    assert run() == (0, now) and sorted(made) == sorted(script.PAGES)
    now["market"] = "market2"
    assert run() == (0, now) and made == ["market"]
    assert run() == (0, now) and made == []


def test_nothing_is_made_of_two_evenings(job, bench):
    now, said, made, run = job
    assert run() == (0, now)
    before = dict(bench.held)
    said["index"], now["market"] = "2026-12-30", "of both"
    assert script.run(Path(os.environ["APP_DISK_MEMO_DIR"]).parent / "out", bench, [*script.PAGES], jobs=1) == 0
    assert bench.held == before and "market" not in made[len(script.PAGES):]


@pytest.mark.parametrize("told", [{"fails": True}, {"unnamed": ["x.csv"]}, {"same": False}, {"key": "another"}, {"then": {"market": "newer"}}])
def test_a_page_that_is_not_certain_is_left_out(job, told):
    now, said, _, run = job
    said["market"] = told
    left, got = run()
    assert left == 1 and got == {p: k for p, k in now.items() if p != "market"}


# ── two nights at once (S430) ─────────────────────────────────────────────────

def _in_r2(bench) -> dict:
    s = night._fetch("pages", {}, bench)
    for part in s["list"]["files"]:
        night._part(s, part)
    return {p: json.loads(night._part(s, f"{p}.json"))["of"] for p in s["list"]["pages"]}


def test_an_older_night_that_ends_last_takes_nothing_from_the_newer_one(job, bench, tmp_path):
    """1 January 2027: run 53170948523, begun before new data came, put its seven pages over the eight of run 53170992051; the Dashboard was gone."""
    now, said, _, run = job
    ours = [*script.PAGES]

    def newer():
        now.update({p: f"{p}2" for p in script.PAGES})
        said.clear()
        assert script.run(tmp_path / "newer", bench, ours, jobs=1) == 0
        put.append(dict(bench.held))
    put: list = []
    said["guide"] = {"meanwhile": newer}
    left, got = run()
    assert (left, got) == (0, now) and set(now.values()) == {f"{p}2" for p in script.PAGES}
    assert bench.held == put[0]                                             # not even written again


def test_two_nights_that_each_lack_a_page_make_one_whole_file(job, bench, tmp_path):
    now, said, _, run = job
    rows = {"made": ["names-1"]}

    def newer():
        now["market"] = "market2"
        said.update(guide={}, sectors={"fails": True}, portfolio={"made": ["book-1"]})
        assert script.run(tmp_path / "newer", bench, [*script.PAGES], jobs=1) == 1
        assert "sectors" not in _in_r2(bench)
        del said["sectors"]
    said.update(guide={"meanwhile": newer}, watchlist=rows, portfolio=rows)
    left, got = run()
    assert (left, got) == (0, now) and now["market"] == "market2" and _in_r2(bench) == now       # every part of both is there, the files of the rows too


@pytest.mark.parametrize("else_new", [False, True])
def test_a_page_overtaken_by_new_data_stays_as_it_was_the_evening_before(job, bench, else_new):
    """The site then shows that evening until the next night, which the new data starts, and does not make a page of two evenings."""
    now, said, _, run = job
    run()
    before = dict(bench.held)
    now["market"], said["market"] = "market2", {"same": False}
    if else_new:
        now["sectors"] = "sectors2"
    left, got = run()
    assert left == 1 and got == {**now, "market": "market1"}
    assert (bench.held == before) is not else_new
    said["market"] = {}
    assert run() == (0, now)


def test_a_page_that_failed_is_not_waited_for(job):
    """Nothing newer is on its way for it, so the site must not stand by the evening before for 45 minutes: it makes the page itself."""
    now, said, _, run = job
    run()
    now.update(market="market2", sectors="sectors2")
    said["market"] = {"fails": True}
    assert run() == (1, {p: k for p, k in now.items() if p != "market"})


def test_a_night_that_made_nothing_writes_no_empty_file(job, bench, tmp_path):
    _, said, _, _ = job
    said.update({p: {"fails": True} for p in script.PAGES})
    assert script.run(tmp_path / "out", bench, [*script.PAGES], jobs=1) == len(script.PAGES) and not bench.held


def test_r2_that_cannot_be_read_the_second_time_is_no_reason_to_lose_what_was_read_before(job, bench, monkeypatch):
    now, _, _, run = job
    run()
    now["market"] = "market2"
    head, asked = bench.head, []

    def once(key):
        asked.append(key)
        if len(asked) == 2:
            raise OSError("R2 is away")
        return head(key)
    monkeypatch.setattr(bench, "head", once)
    assert run() == (0, now)


def test_shares_overtaken_by_new_data_are_left_out(monkeypatch, bench, tmp_path):
    monkeypatch.setattr(script, "_make", lambda page, work, i, of: {"key": "tonight", "same": i == 0, "codes": 1, "left_out": []})
    monkeypatch.setattr(script, "names", lambda *_: {script.STOCK: "tonight"})
    monkeypatch.setattr(script, "stock_file", lambda *_: 1 / 0)
    assert script._shares(tmp_path, bench, "tonight", 2, tmp_path) == 1 and not bench.held


def test_one_night_at_a_time_and_the_one_at_work_is_not_stopped():
    w = yaml.safe_load((ROOT / ".github" / "workflows" / "app_pack.yml").read_text(encoding="utf-8"))
    late = w["jobs"]["night"]
    assert late["concurrency"] == {"group": "newlook-night", "cancel-in-progress": False}
    assert late["concurrency"]["group"] != w["jobs"]["pack"]["concurrency"]["group"]               # the next pack does not wait for it
    checkout = next(s for s in late["steps"] if "checkout" in s.get("uses", ""))
    assert checkout["with"]["ref"] == "main"                                # one that waited makes what is there when it begins, not when it was asked for


def test_the_job_runs_after_the_pack_and_cannot_hold_or_fail_it():
    w = yaml.safe_load((ROOT / ".github" / "workflows" / "app_pack.yml").read_text(encoding="utf-8"))
    pack, late = w["jobs"]["pack"], w["jobs"]["night"]
    assert "concurrency" not in w and pack["concurrency"] == {"group": "r2-publish-app_pack", "cancel-in-progress": False}
    assert late["needs"] == "pack" and late["continue-on-error"] is True and "needs" not in pack
    assert late["env"]["R2_STREAMLIT_READER_ENABLED"] == "1" and "newlook" not in json.dumps(pack)


def test_the_job_runs_again_after_a_merge_that_changes_the_code():
    """S428: the night's figures are named by the code that made them (kept.code: src/, and the tools' versions). After the merge of 2 Jan 2027,
    01:26 UTC, those held were of older code and nothing made new ones before the next night."""
    w = yaml.safe_load((ROOT / ".github" / "workflows" / "app_pack.yml").read_text(encoding="utf-8"))
    push = (w.get("on") or w[True])["push"]
    assert push["branches"] == ["main"] and {"src/**", "data/**", "requirements.txt"} <= set(push["paths"])


def test_the_job_follows_every_workflow_that_writes_a_file_a_page_is_named_by():
    """S430: the monthly sector job wrote data/reference/nse_classification.csv, which is in every page's name, and no night followed it: from the 3rd
    of a month until the next listed job every page had to be made by the site. The two left out run by hand only."""
    import re
    flows = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / ".github" / "workflows").glob("*.yml")}
    w = yaml.safe_load(flows["app_pack.yml"])
    follows = set((w.get("on") or w[True])["workflow_run"]["workflows"])
    by_hand = {"nse_closes_restore.yml", "nse_prices_backfill.yml"}
    writes = {f: yaml.safe_load(t)["name"] for f, t in flows.items() if re.search(r"^ +git add .*(\bdata/|files)", t, re.M)}
    assert {"nse_classification.yml", "daily_sync.yml", "nse_reference_sync.yml", "screener_earnings.yml"} <= set(writes)
    assert {n for f, n in writes.items() if f not in by_hand} <= follows
    for f in by_hand & set(writes):
        on = yaml.safe_load(flows[f])
        assert "schedule" not in (on.get("on") or on[True]), f


def test_every_page_there_is_has_its_place_in_the_job():
    assert {*script.PAGES, script.STOCK} == {*pages.built()} - {"backtest"}


def test_a_page_that_counts_price_to_profit_names_the_changed_numbers_of_shares():
    """price_to_profit.site_inputs reads data/share_changes.csv. A page that does not name it is left out by the nightly job on every evening the file is
    there (31 December 2026: Guide, Screener, Sectors and Indices were)."""
    import importlib
    folder = Path(__file__).resolve().parents[1] / "src" / "newlook" / "figures"
    pages = [p.stem for p in sorted(folder.glob("*.py")) if "site_inputs(" in p.read_text(encoding="utf-8")]
    assert {"guide", "screener", "sectors", "indices", "dashboard", "stock"} <= set(pages)
    for page in pages:
        assert "share_changes.csv" in importlib.import_module(f"src.newlook.figures.{page}").FILES, page


def test_a_page_that_reads_the_results_calendar_names_the_day_it_was_read():
    """On 1 January 2027 a trial of the night on that day's data left Market and Indices out for results_calendar_meta.json, and the Screener for
    nse_trading_days.json: the first visitor would have waited for all three."""
    import importlib
    named = {p: set(importlib.import_module(f"src.newlook.figures.{p}").FILES) for p in (*script.PAGES, script.STOCK)}
    with_calendar = {p for p, files in named.items() if "results_calendar.csv" in files}
    assert {"market", "indices", "dashboard", "watchlist", "stock"} <= with_calendar
    for page in with_calendar:
        assert "results_calendar_meta.json" in named[page], page
    assert "nse_trading_days.json" in named["screener"]
