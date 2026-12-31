"""S388: the stock page's figures, begun: which share an address means, its closes joined from two files, its price against its own ordinary days. Made-up shares."""
from __future__ import annotations

from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.loaders import nse_long
from src.newlook.figures import stock
from src.newlook.lib import price_to_profit

DAYS = pd.bdate_range(end="2026-12-30", periods=400)


@pytest.fixture
def ground():
    rng = np.random.default_rng(2)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(.001, .01, (400, 2)), axis=0)), index=DAYS, columns=["AAA", "OLDB"])
    shares = NS(new_code={"OLDB": "NEWB"}, old_codes={"AAAOLD": "AAA"}, others={"SIDE": "Side Ltd"}, gone=lambda last: [["LEFT", "Left Ltd"]])
    beside = pd.DataFrame({"SIDE": [5.0, 6.0]}, index=DAYS[-2:])
    all_ = NS(day=DAYS[-1], index=pd.Series(1000.0, index=DAYS), shares=shares, beside=beside, printed=pd.DataFrame(), names={"two": [{"typed": "TWIN", "into": ["AAA", "SIDE"]}]})
    return NS(all=all_, px=px, lines=px, rupees=px * 0 + 7.0, of={"AAA": {}, "OLDB": {}})


def test_which_share_an_address_means(ground):
    kind = lambda s: {k: v for k, v in stock.which(ground, s).items()}  # noqa: E731
    assert kind("aaa") == {"s": "AAA", "code": "AAA", "kind": "ranked"}
    assert kind("NEWB") == kind("OLDB") == {"s": "OLDB", "code": "NEWB", "kind": "ranked"}      # its figures stand under the ranking's code, the page says today's
    assert kind("AAAOLD") == {"s": "AAA", "code": "AAA", "kind": "ranked", "typed": "AAAOLD"}
    assert kind("TWIN")["into"] == ["AAA", "SIDE"] and kind("SIDE")["kind"] == "listed" and kind("LEFT")["kind"] == "gone" and kind("NOPE")["kind"] == "unknown"


def test_the_older_closes_stand_in_the_newer_ones_measure(ground, monkeypatch):
    old = pd.concat([pd.Series(50.0, index=pd.bdate_range(end=DAYS[0] - pd.Timedelta(days=1), periods=10)), ground.px["AAA"] / 2])      # as before a split of one into two
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: pd.DataFrame({"AAA": old}))
    p = stock.closes_of(ground, "AAA")
    assert len(p) == 410 and p.iloc[0] == pytest.approx(100.0) and p.iloc[-1] == ground.px["AAA"].iloc[-1]
    monkeypatch.setattr(nse_long, "load_columns", lambda c, **k: None)
    assert stock.closes_of(ground, "AAA").equals(ground.px["AAA"]) and len(stock.closes_of(ground, "SIDE")) == 2 and stock.closes_of(ground, "NOPE").empty


def test_the_price_against_its_own_ordinary_days(ground):
    p = ground.px["AAA"].copy()
    p.iloc[-1] = p.iloc[-2] * 1.2
    d = stock.price(ground, "AAA", p)
    assert d["move"] == 20 and d["larger"] == 100 and d["first"] == d["top"][1] == str(DAYS[-1].date()) and d["last"] == str(DAYS[-1].date())
    assert len(d["px"]) == 400 and d["px"][-1][1] == round(p.iloc[-1], 2) and d["px"][0][2] is None and d["px"][-1][5] == 7
    short = stock.price(ground, "SIDE", p.tail(30))
    assert short["ordinary"] is None and short["e200"] is None and short["larger"] is None            # thirty days have no ordinary one


def test_no_share_to_tell_apart_is_no_fault():
    q = pd.DataFrame({"symbol": ["AAA"], "quarter_end": [pd.Timestamp("2026-09-30")], "net_profit": [5.0], "eps": [1.0]})
    assert price_to_profit.growth_a_share(["AAA"], NS(quarters=q, day=DAYS[-1])) == {}


def test_what_the_site_does_not_hold_is_named_with_the_file_it_needs():
    assert set(stock.NOT_HELD) == {"money", "loans", "owners", "reported", "parts", "makes", "limits"} and all("MB" in v or "file" in v or "by hand" in v for v in stock.NOT_HELD.values())
