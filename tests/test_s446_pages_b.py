"""S446, part B: the Nifty 500 as the fourth list on Screener, Stock, Watchlist, Data and Guide. Every share of it stands in the Nifty Total Market too, so it adds
no share to any page and changes no figure of the other three. Made-up shares."""
from __future__ import annotations

import importlib
import json
import re
import subprocess
from pathlib import Path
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
    assert set(everybody.LISTS) == set(systems.LISTS) == set(screener.SHORT) and set(stock_words.IN) == set(stock_words.ITS) == set(stock_words.LEFT) == set(stock_words.OF) == set(screener.SHORT.values())


def test_the_file_of_its_members_stands_in_every_name():
    """The night leaves out a page that read a file its name does not hold (scripts/newlook_night.py): without this one it left out every page with the lists."""
    assert "indices/ind_nifty500list.csv" in version.LISTS


def test_the_watchlist_tells_its_portfolio_by_the_fourth_number():
    row = {"CMP": 100.0, "52W High": 110.0, "% 50 EMA": 5.0, "% 200 EMA": 25.0, "ok": True, "q": 7.0, "Symbol": "BOTH"}
    got, _ = watchlist.plans({"total_market": _list([row], []), "nifty_500": _list([{**row, "q": 3.0}], ["BOTH"])})
    assert got["BOTH"] == [[0, 0, [], 88.0, 7], [3, 1, [["close"]], 88.0, 3]]


@pytest.mark.parametrize("name,why,told", [("smaller_companies", "in the Nifty 1000, so off the Smaller companies from 1 Feb 2027", "nifty_1000"),
                                           ("nifty_1000", "not in the Nifty 1000 from 1 Feb 2027", "not in the Nifty 1000 from 1 Feb 2027"),
                                           ("nifty_500", "not in the Nifty 500 from 1 Feb 2027", "not in the Nifty 500 from 1 Feb 2027")])
def test_a_share_that_left_the_nifty_1000_is_not_said_to_belong_to_it(name, why, told):
    row = {"CMP": 100.0, "52W High": 110.0, "% 50 EMA": 5.0, "% 200 EMA": 25.0, "ok": True, "q": 7.0, "Symbol": "LEFT"}
    got, _ = watchlist.plans({name: _list([row], ["LEFT"], {"LEFT": why})})
    assert got["LEFT"][0][2] == [["off", told]]


@pytest.mark.parametrize("missing,told", [((), 3), (("nifty_500",), 3), (("smaller_companies",), None)])
def test_the_guide_counts_the_listed_shares_without_the_nifty_500_too(missing, told):
    ranked = {"total_market": {"X"}, "nifty_1000": {"X", "Y"}, "smaller_companies": {"Y"}, "nifty_500": {"X"}}
    assert guide.every_listed([["V", "Vee"]], {k: v for k, v in ranked.items() if k not in missing}) == told


def test_the_stock_page_names_it_after_the_larger_list():
    n500 = share().lists[0] | {"k": "n500", "of": 500, "since": "2026-12-01"}
    w, _ = said(lists=[share().lists[0], n500])
    assert w["rule"].startswith("<b>In the paper portfolio since 2 November:</b>") and w["rule"].endswith(" The Nifty 500 portfolio holds it too.")
    alone, r = said(lists=[share().lists[0] | {"held": False}, n500])
    assert alone["rule"].startswith("<b>In the Nifty 500 paper portfolio since 1 December:</b> bought at \u20b91,542, now <b>+45%.</b>")
    assert r["of"] == 500 and not r["small"]
    gone, r = said(left=[{"k": "n500", "of": 500, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": None}], list__held=False, decided=False)
    assert "It is no longer in the Nifty 500, so " in gone["rule"] and r["sell"][0][0] == "No longer in the Nifty 500"


def test_a_place_in_it_is_told_after_the_first_ones(monkeypatch):
    monkeypatch.setattr(stock, "_weeks", lambda g, k: {"days": [], "of": [], "place": {}})
    one = lambda k, n, of: {"k": k, "place": n, "of": of, "score": 1.0, "ago": [None] * 4, "pass": 9, "ranked": 9, "among": n}  # noqa: E731
    d: dict = {}
    stock._placed(NS(), "X", {"lists": [one("tm", 9, 750), one("n1000", 12, 1000), one("n500", 5, 500)]}, d)
    assert (d["place"], d["list"]) == (9, "tm") and d["other"] == [["the Nifty 1000", 12, 1000], ["the Nifty 500", 5, 500]]


@pytest.mark.parametrize("system,name", [("500", "Nifty 500"), ("1000", "Nifty 1000")])
def test_a_share_that_left_the_index_is_told_by_the_indexs_name(system, name):
    """Watchlist prints the reason as it is: "not in the 500" names nothing."""
    assert off_list_reasons(["X"], system, "2027-01-29", list_name=system) == {"X": f"not in the {name} from 29 Jan 2027"}


def test_a_share_that_another_portfolio_holds_has_both_places_with_their_names():
    """Bosch, held by the Nifty 500 portfolio alone: "61st of the 219 shares the rule counts" and, in the table of the selling limits, "49th"."""
    tm, n500 = share().lists[0] | {"held": False, "among": 61, "ranked": 219}, {**share().lists[0], "k": "n500", "of": 500, "place": 50, "among": 49, "ranked": 164}
    w, _ = said(lists=[tm, n500])
    assert w["h5"] == "61st of the 219 shares the rule counts in the Nifty Total Market."
    assert "<b>The Nifty 500 portfolio holds it:</b> there it is 49th of 164, and its selling limit is a place among those." in w["s5"]
    assert "holds it:</b>" not in said(lists=[share().lists[0], n500])[0]["s5"]


def _page(name):
    return (Path(__file__).parents[1] / "static" / "newlook" / "pages" / name / "page.js").read_text(encoding="utf-8")


def test_two_portfolios_with_two_reasons_each_say_their_own():
    """Shyam Metalics, 1 January 2027: "124th of the shares the rule counts; 92nd of the shares the rule counts", and no word whose place each is."""
    js = _page("watchlist")
    each = re.search(r"each=a=>\{.*?\.join\('; '\)\}", js)[0]
    code = ("const LISTS=['the Total Market','','','the Nifty 500'],cap=s=>s[0].toUpperCase()+s.slice(1),why=p=>[p[2]];const " + each
            + ";console.log(JSON.stringify([each([[0,1,'124th'],[3,1,'92nd']]),each([[0,1,'below it'],[3,1,'below it']]),each([[3,1,'92nd']])]))")
    told = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert told == ["In that of the Total Market: 124th; in that of the Nifty 500: 92nd", "Below it", "92nd"]


def test_a_place_on_the_watchlist_stands_with_its_list_where_another_portfolio_holds_the_share():
    """Bosch is 61st as the rule counts the 750 and 49th in the Nifty 500, whose portfolio holds it."""
    js = _page("watchlist")
    passing = re.search(r"^const passing=.*?\};?$", js, re.M | re.S)[0]
    code = ("const D={rules:{below_high:20}},D50='50-day average',LISTS=['the Total Market','the Nifty 1000','smaller companies','the Nifty 500'],and=a=>a.join(' and '),"
            "cap=s=>s,ord=n=>n+'th';" + passing + ";const z=(among,plan)=>passing({close:100,e50:90,among,grp:0,plan},5);"
            "console.log(JSON.stringify([z(61,[[3,0,[],1,49]])[0],z(0,[[3,0,[],1,49]]),z(7,[[0,0,[],1,7]])[0]]))")
    told = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert told[0] == "61th in the Total Market, 49th in the Nifty 500"
    assert told[1] == ["49th in the Nifty 500;", "no place in the Total Market: it is too young to have a one-year high"]
    assert told[2] == "7th;"


def test_the_months_of_the_nifty_500_name_its_index_once():
    js = _page("portfolio")
    assert "...(L==='n500'?[]:['Nifty 500'])],rows:" in js and "...(L==='n500'?[]" in js.split("...(L==='n500'?[]:['Nifty 500'])],rows:")[1][:200]


def test_the_dashboard_leads_to_the_purchases_only_where_they_are():
    assert "$('#to-trades').hidden=!!LISTS[cur].sys" in _page("dashboard")


@pytest.mark.parametrize("page", ["dashboard", "portfolio", "actions", "screener", "stock", "watchlist", "data", "guide"])
def test_the_record_of_the_nifty_500_stands_in_every_name_before_it_exists(page):
    """Its file comes with the first freeze of February. A page that reads it and does not name it is left out of the night's figures, and keeps the old ones."""
    files = importlib.import_module(f"src.newlook.figures.{page}").FILES
    assert {"track_record_1000.json", "track_record_500.json"} <= set(files)
