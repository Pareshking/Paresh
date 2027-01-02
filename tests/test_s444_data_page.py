"""S444: what three readers' questions of 2 January 2027 showed on the Data page: a sentence on Wipro's split-off of 2013 that had been mended that morning
("still a fall of 0.0%"), a table that called falling prices "days at one price", and "not checked" for a share that is not traded any more."""
import json
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import nse_long
from src.newlook.figures import data
from src.newlook.lib import changes
from tests.test_s409_missing_files_b import data_page


@pytest.mark.parametrize(("lines", "got"), [(["DALMIASUG 2025-10-31: Demerger"], [("DALMIASUG", "2025-10-31")]), ([], []), (["not checked: KeyError: x"], None), (None, None)])
def test_the_split_offs_still_in_the_file_are_those_its_build_names(tmp_path, monkeypatch, lines, got):
    f = tmp_path / "r.json"
    f.write_text(json.dumps({"built": "2027-01-02", **({} if lines is None else {"demergers_not_taken_out": lines})}))
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: f)
    assert nse_long.demergers_left() == got
    monkeypatch.setattr(nse_long, "_fetch", lambda *a, **k: None)
    assert nse_long.demergers_left() is None


def test_the_page_says_how_many_are_left_and_nothing_when_it_does_not_know():
    one = data_page(left_in=[["DALMIASUG", "Dalmia Sugar", "2025-10-31", .09]])["older"]
    assert one == ("Older days: of the shares we hold, every split-off in the exchange’s list since 2008 is taken out of the price history but one: "
                   "that of Dalmia Sugar on 31 October 2025, worth about 0.1% of its price.")
    assert data_page(left_in=[])["older"].endswith("is taken out of the price history.") and data_page(left_in=None)["older"] == ""
    two = data_page(left_in=[["A", "Alpha", "2013-04-09", None], ["B", "Beta", "2014-04-09", None]])["older"]
    assert "two split-offs" in two.lower() and "Alpha on 9 April 2013 and Beta on 9 April 2014" in two
    assert "still a fall" not in one + two


def test_a_share_stuck_at_its_lowest_price_is_told_with_its_fall_and_the_longest_first():
    """Ratnaveer, 1 January 2027: eight days in a row at the lowest price, 514.55 to 205.96. "Days at one price: 7" read as if the price stood still."""
    px = [514.55, 411.65, 329.35, 296.45, 266.85, 240.2, 228.2, 216.8, 205.96]
    closes = pd.DataFrame({"R": px, "A": [*[10.0] * 8, 8.0], "N": [*[None] * 8, 5.0], "F": [1.0] * 9})
    got = data.at_the_lowest({"A": [1, 0, 0], "R": [8, 7, 7], "N": [1, 1, 1], "F": None}, closes, NS(name=lambda s: s + "x"))
    assert got == [["R", "Rx", 8, 7, -60.0], ["N", "Nx", 1, 1, None], ["A", "Ax", 1, 0, -20.0]]
    page = (data.__file__ and open("static/newlook/pages/data/page.js", encoding="utf-8").read())
    assert "Days at one price" not in page and "Days in a row at it" in page


def test_a_share_that_ended_says_so():
    """NSE Indices, 3 December 2026: "scheme of amalgamation of Hindware Home Innovation Ltd. into Hindware Ltd.\""""
    assert changes.words("demerger", None, "HINDWAREAP", pd.Timestamp("2026-12-11")) == "merged into Hindware Ltd."
    assert changes.words("demerger", None, "HINDWAREAP", pd.Timestamp("2025-12-11")) == "" and changes.words("demerger", None, "VEDL", "2026-04-30") == "four parts split off"


def test_the_smaller_october_gives_its_reason_and_another_month_does_not():
    """F110: recorded without STL Networks, which had no prices on 3 November 2026."""
    odd = {"month": "October", "at": "2026-10", "printed_pct": -5.7, "own_shares_pct": -6.6}
    said = data_page(again_small=odd)["mistake"]
    assert "The smaller companies’ October was recorded at −5.7%; its shares give −6.6%. One of the 20, STL Networks, had no prices here then and was left out; it fell 21%." in said
    other = data_page(again_small={**odd, "month": "March", "at": "2027-03"})["mistake"]
    assert "March was recorded at −5.7%" in other and "STL Networks" not in other
    assert "smaller" not in data_page(again_small=None)["mistake"]


def test_only_ranked_shares_are_counted_at_their_lowest_price():
    """BLS Polymers, on no list of ours, made 15 of 14 on 1 January 2027."""
    code = open(data.__file__, encoding="utf-8").read()
    assert "for s in all_.ranked.columns if s in group} if limits.known" in code
    page = open("static/newlook/pages/data/page.js", encoding="utf-8").read()
    assert "shares ranked here" in page and "shares of our lists" not in page
    assert "rest:{h:'Not today: the days round the change',r:[" in page
