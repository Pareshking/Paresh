"""S393, the first visit after a restart: what one making reads in several places is read once (src/core/once.py), the quick ways of counting give the
bits of the slow ones, and the stock page stands before its studies are counted. Made-up closes."""
import threading
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.core import once
from src.engine import calendar_momentum as cm
from src.engine.backtester import _composite_z_score
from src.newlook.figures import stock
from src.newlook.lib import everybody

DAYS = pd.bdate_range("2024-06-03", periods=420)


@pytest.fixture
def closes():
    r = np.random.default_rng(5)
    v = 100 * np.exp(np.cumsum(r.normal(0, .02, (len(DAYS), 30)), axis=0))
    v[r.random(v.shape) < .05] = np.nan
    v[:300, 2], v[:, 4], v[:, 7] = np.nan, 50.0, v[:, 6]                 # a young share, one that never moves, two alike
    return pd.DataFrame(v, index=DAYS, columns=[f"S{i:02d}" for i in range(30)])


def test_one_making_reads_once_and_keeps_nothing():
    made = []
    ask = lambda: once.of("a", lambda: made.append(1) or len(made))  # noqa: E731
    assert (ask(), ask()) == (1, 2)                                     # outside a making nothing is held
    with once.together():
        assert (ask(), ask()) == (3, 3)
        with once.together():
            assert ask() == 3                                           # a making inside another shares with it
        assert once.of(None, lambda: "made") == "made" and ask() == 3
        other = []
        t = threading.Thread(target=lambda: other.append(ask()))
        t.start()
        t.join()
        assert other == [4] and ask() == 3                              # another thread has its own
    assert ask() == 5


def test_a_making_that_breaks_off_lets_go_too_and_a_changed_file_is_read_again(tmp_path):
    f = tmp_path / "f"
    f.write_text("one")
    with pytest.raises(ZeroDivisionError), once.together():
        assert once.file(f, lambda p: p.read_text()) == "one"
        f.write_text("another")
        assert once.file(f, lambda p: p.read_text()) == "another"
        1 / 0  # noqa: B018
    assert getattr(once._HERE, "held", None) is None


def test_the_composite_from_arrays_is_that_of_the_tables_to_the_last_bit(closes):
    windows, weights = (3, 6, 9, 12), (.25, .25, .25, .25)
    ret, anchor = cm.daily_log_returns(closes), cm.anchor_frame(closes)
    who = np.flatnonzero(closes.columns != "S09")
    for at in (20, 130, 260, 330, len(closes) - 1):
        slow = _composite_z_score(closes.iloc[:, who], ret.iloc[:, who], at, windows, weights, prices_anchor=anchor.iloc[:, who]).to_numpy()
        fast = cm.composite_at(closes.to_numpy().T, anchor.to_numpy().T, ret.to_numpy().T, who, closes.index, at, windows, weights)
        assert np.array_equal(slow, fast, equal_nan=True)


def test_the_last_closes_of_the_exchange_carry_on_what_is_held():
    d = DAYS[:6]
    beside = pd.DataFrame({"OLD": [1., 2., 3., np.nan], "GONE": [np.nan] * 4, "STAY": [7.] * 4}, index=d[:4])
    printed = pd.DataFrame({"OLD": [30., 4., 5.], "NEW": [8., 9., np.nan], "CUT": [100., 10., 11.], "NONE": [np.nan] * 3}, index=d[2:5])
    changed = pd.DataFrame({"code": ["CUT"], "date": [d[3]], "kind": ["split"]})
    got = everybody.with_the_last(beside, printed, changed)
    assert list(got.columns) == ["GONE", "STAY", "OLD", "NEW", "CUT"]
    assert got["OLD"].tolist()[:3] == [1., 2., 3.] and got["OLD"].tolist()[3:] == [4., 5.]
    assert got["CUT"].dropna().to_dict() == {d[3]: 10., d[4]: 11.} and got["NEW"].last_valid_index() == d[3]
    assert everybody.ends(got)["STAY"] == (d[3], 7.) and "GONE" not in everybody.ends(got)


@pytest.fixture
def page(monkeypatch):
    m = {"key": None, "ground": None, "made": {}}
    for name, value in {"_memory": lambda: m, "_key": lambda: "now", "_asked": lambda: "AAA", "_by_night": lambda *a, **k: None,
                        "ground": lambda site: SimpleNamespace(studies={}), "_studies": lambda g: {"since": 2010},
                        "page": lambda g, code: {"co": code, "since": g.studies.get("since")}}.items():
        monkeypatch.setattr(stock, name, value)
    return m


def test_the_stock_page_stands_before_its_studies_and_then_whole(page):
    shown = []
    assert stock.figures(SimpleNamespace(show=shown.append)) == {"co": "AAA", "since": 2010}
    assert shown == [] or shown == [{"co": "AAA", "since": None}]       # too quick here to be waited for; never the whole twice
    assert page["key"] == "now" and not stock._LOCK.locked()
    before = list(shown)
    assert stock.figures(SimpleNamespace(show=shown.append)) == {"co": "AAA", "since": 2010} and shown == before       # in memory: nothing is made


def test_a_reader_who_leaves_at_the_first_part_costs_the_next_one_nothing(page, monkeypatch):
    go = threading.Event()
    monkeypatch.setattr(stock, "_studies", lambda g: go.wait(20) and {"since": 2010})

    def leaves(data):
        assert data == {"co": "AAA", "since": None}
        go.set()
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        stock.figures(SimpleNamespace(show=leaves))
    monkeypatch.setattr(stock, "ground", lambda site: 1 / 0)
    assert stock.figures(None) == {"co": "AAA", "since": 2010} and not stock._LOCK.locked()


def test_a_share_whose_page_fails_leaves_the_ground_to_the_next(page, monkeypatch):
    monkeypatch.setattr(stock, "page", lambda g, code: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        stock.figures(SimpleNamespace(show=print))
    assert page["ground"] is not None and not stock._LOCK.locked()
