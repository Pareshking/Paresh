"""S446, part B: the Nifty 500 as the fourth list on Screener, Stock, Watchlist, Data and Guide. Every share of it stands in the Nifty Total Market too, so it adds
no share to any page and changes no figure of the other three. Made-up shares."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pytest

from src.engine.actions import off_list_reasons
from src.newlook.figures import guide, screener, stock, watchlist
from src.newlook.lib import everybody, stock_words, systems, version
from tests.test_s388_small_pages import _list
from tests.test_s388_stock import said, share


def test_the_new_list_stands_last_where_the_pages_read_by_position():
    """Guide reads the third of three figures as the smaller companies', Watchlist names a portfolio by its number: an entry in the middle would move them."""
    assert everybody.LISTS[:3] == ("total_market", "nifty_1000", "smaller_companies") and everybody.LISTS[3:] == ("nifty_500",)
    assert everybody.ORDER[:3] == ("total_market", "smaller_companies", "nifty_1000") and everybody.ORDER[3:] == ("nifty_500",)
    assert set(everybody.LISTS) == set(systems.LISTS) == set(screener.SHORT) and set(stock_words.LIST) == set(stock_words.LEFT) == set(stock_words.OF) == set(screener.SHORT.values())


def test_the_file_of_its_members_stands_in_every_name():
    """The night leaves out a page that read a file its name does not hold (scripts/newlook_night.py): without this one it left out every page with the lists."""
    assert "indices/ind_nifty500list.csv" in version.LISTS


def test_the_watchlist_tells_its_portfolio_by_the_fourth_number():
    row = {"CMP": 100.0, "52W High": 110.0, "% 50 EMA": 5.0, "% 200 EMA": 25.0, "ok": True, "q": 7.0, "Symbol": "BOTH"}
    got, _ = watchlist.plans({"total_market": _list([row], []), "nifty_500": _list([{**row, "q": 3.0}], ["BOTH"])})
    assert got["BOTH"] == [[0, 0, [], 88.0, 7], [3, 1, [["close"]], 88.0, 3]]


@pytest.mark.parametrize("missing,told", [((), 3), (("nifty_500",), 3), (("smaller_companies",), None)])
def test_the_guide_counts_the_listed_shares_without_the_nifty_500_too(missing, told):
    ranked = {"total_market": {"X"}, "nifty_1000": {"X", "Y"}, "smaller_companies": {"Y"}, "nifty_500": {"X"}}
    assert guide.every_listed([["V", "Vee"]], {k: v for k, v in ranked.items() if k not in missing}) == told


def test_the_stock_page_names_it_after_the_larger_list():
    n500 = share().lists[0] | {"k": "n500", "of": 500, "since": "2026-12-01"}
    w, _ = said(lists=[share().lists[0], n500])
    assert w["rule"].startswith("<b>The rule</b>") and w["rule"].endswith(" The rule for the Nifty 500 holds it too, since 1 December.")
    alone, r = said(lists=[share().lists[0] | {"held": False}, n500 | {"counted": True}])
    assert alone["rule"].startswith("<b>The rule for the Nifty 500</b> (on paper, no real money) <b>has held it since 1 December</b>, from \u20b91,542: +45%, counted from past prices. ")
    assert r["of"] == 500 and not r["small"]
    gone, r = said(left=[{"k": "n500", "of": 500, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": None}], list__held=False, decided=False)
    assert "It is no longer in the Nifty 500: at its check on 28 January the rule sells it." in gone["rule"] and r["sell"][0][0] == "No longer in the Nifty 500"


def test_a_place_in_it_is_told_after_the_first_ones(monkeypatch):
    monkeypatch.setattr(stock, "_weeks", lambda g, k: {"days": [], "of": [], "place": {}})
    one = lambda k, n, of: {"k": k, "place": n, "of": of, "score": 1.0, "ago": [None] * 4, "pass": 9, "ranked": 9, "among": n}  # noqa: E731
    d: dict = {}
    stock._placed(NS(), "X", {"lists": [one("tm", 9, 750), one("n1000", 12, 1000), one("n500", 5, 500)]}, d)
    assert (d["place"], d["list"]) == (9, "tm") and d["other"] == [["the Nifty 1000", 12, 1000], ["the Nifty 500", 5, 500]]


def test_a_list_without_a_month_on_record_has_no_first_one():
    months = {"2026-11": {"origin": "backfill"}, "2026-12": {"origin": "backfill"}}
    assert screener.live(NS(ledger={"months": months})) is None
    assert screener.live(NS(ledger={"months": months | {"2027-02": {"origin": "recorded"}}})) == "2027-02-01"


@pytest.mark.parametrize("system,name", [("500", "Nifty 500"), ("1000", "Nifty 1000")])
def test_a_share_that_left_the_index_is_told_by_the_indexs_name(system, name):
    """Watchlist prints the reason as it is: "not in the 500" names nothing."""
    assert off_list_reasons(["X"], system, "2027-01-29", list_name=system) == {"X": f"not in the {name} from 29 Jan 2027"}
