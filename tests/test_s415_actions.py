"""S415: what the two blind audits of 1 January 2027 found wrong on Actions, and what holds it right."""
from __future__ import annotations

import json
import re
from types import SimpleNamespace as NS

import pandas as pd

from src.newlook import pages
from src.newlook.figures import actions
from src.ui.views import actions_page
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
PAGE = (pages.STATIC / "pages/actions/page.js").read_text(encoding="utf-8")
RULE = {"place": 90, "price": 20, "average": 200, "need": 126}
#             symbol, name, rank, passes, below its high
ALL = [["ETERNAL", "Eternal", 7, 7, -3.0], ["ITC", "ITC", 700, 0, -30.0], ["SBIN", "State Bank of India", 300, 7, -5.0], ["DHOOTTRANS", "Dhoot Transmission", 40, 3, None],
       ["SBICARD", "SBI Cards and Payment", 500, 0, -40.0], ["RAYMONDLSL", "Raymond Lifestyle", 600, 0, -50.0]]
F = {"all": ALL, "names": {}, "rules": RULE, "was": {"ZOMATO": "ETERNAL", "Zomato": "ETERNAL"}, "nick": {"SBI": "SBIN"},
     "beside": {"MANAKSTEEL": ["Manaksia Steels", "smaller_companies", 29, 469], "FILATEX": ["Filatex India", "nifty_1000", 102, 1000]}}
READ = ("const RULE=F.rules,NOW='2027-01-01',PLAN={ins:[],out:[]},nth=n=>n+'th';let MINE=M;const document0=0;" + cut("actions", "const ALL=new Map(", "\n") + "\n"
        + cut("actions", "const fn=c=>", "/* fn: the whole name") + "\n" + cut("actions", "const U750=", "const keep=()=>") + cut("actions", "const room20=", "function own(){"))


def read(text: str, mine: list | None = None) -> dict:
    return said(READ + "\nconst r=read(X);MINE=r.ok;const out={...r,rows:rowsOf().map(r=>[r.n,answer(r.v,0,r.s),r.x])};", [dict(F=F, M=mine or [], X=text)])[0]


def test_an_old_name_finds_the_share_as_in_the_other_searches():
    got = read("zomato 10\nSBI 4")
    assert [(o["s"], o["q"]) for o in got["ok"]] == [("ETERNAL", 10), ("SBIN", 4)] and got["bad"] == []
    assert got["was"] == [["Zomato", "ETERNAL"]]                    # a nickname is no old name


def test_a_count_that_cannot_be_read_is_not_an_unknown_name():
    got = read("ITC 10 300\nITC\t12\t310\nITC -5\nno such thing 5\nRaymond 3")
    assert got["ok"] == []
    assert [b[1] for b in got["bad"]] == ["the count cannot be read; write ITC 10 @ 300", "the count cannot be read; write ITC 12 @ 310", "the count cannot be read; write ITC 5",
                                          "no such name among the 750", "not among the 750; Raymond Lifestyle is RAYMONDLSL"]
    assert [(o["s"], o["q"], o["price"]) for o in read("ITC 10 @ 300")["ok"]] == [("ITC", 10, 300)]


def test_a_share_too_young_for_a_one_year_high_is_past_no_line():
    """Dhoot Transmission, 3.1% below its highest close ever, with 95 of 126 sessions: "past the 20% line"."""
    got = read("Dhoot Transmission 3\nITC")
    assert got["rows"] == [["ITC", "past the 20% line and below its 200-day average", 2], ["Dhoot Transmission", "no one-year high yet", 7]]
    assert "R.filter(r=>r.x>0&&r.x<7).length),'past a line'" in PAGE and "'it needs '+RULE.need+' sessions'" in PAGE


def test_a_share_of_another_list_has_its_name_and_its_place_there():
    got = read("MANAKSTEEL\nFilatex India 4\nNOSUCH")
    assert got["rows"] == [["Manaksia Steels", "not among the 750; 29th of 469 smaller companies", 9], ["Filatex India", "not among the 750; 102th of the Nifty 1000", 9],
                           ["NOSUCH", "not among the 750", 9]]
    frame = lambda *r: NS(ranking=pd.DataFrame(r, columns=["Symbol", "Rank"]))  # noqa: E731
    lists = {"total_market": frame(("A", 1)), "nifty_1000": frame(("A", 1), ("B", 2), ("C", 3)), "smaller_companies": frame(("C", 1), ("D", 2))}
    assert actions.other_lists(lists, str.lower) == {"C": ["c", "smaller_companies", 1, 2], "D": ["d", "smaller_companies", 2, 2], "B": ["b", "nifty_1000", 2, 3]}
    assert actions.other_lists({"total_market": lists["total_market"], "nifty_1000": None}, str) == {}


def test_one_share_alone_is_not_one_of_one():
    got = said(cut("actions", "const oneOf=", "\n") + "\nconst out=[0,1,2,7,8,9].map(x=>oneOf({x}).replace(/<[^>]+>/g,'').replace(/\\u00a0/g,' '));", [dict(NOW="2027-01-01")])[0]
    assert got == ["Inside all three limits", "Past a limit", "Past two limits", "No answer yet: it is too young for a one-year high", "No close of 1 January", "Not ranked here: it is not among the 750"]


def since(left: float, came: float, index: float) -> list[str]:
    return said("const put=(k,t)=>{O.push(t)},O=[],IXA=()=>'the '+L.ix;" + cut("actions", "function since(){", "/* ---------- 9.") + ";since();const out=O;",
                [dict(L={"ix": "Nifty X", "last": {"day": "2026-12-01"}, "since": {"left": [0] * 7, "came": [0] * 7, "days": [["2026-12-01", 0, 0, 0], ["2027-01-01", left, came, index]]}})])[0]


def test_two_groups_less_than_a_point_apart_are_level():
    """The seven that left fell 14.9%, the seven that came in 14.7%, the index 3.5%: "the seven that came in did better"."""
    got = since(-14.9, -14.7, -3.5)
    assert got[0] == "Since the last change the seven that left and the seven that came in fell about as much."
    assert "the seven that left fell 14.9% on average; the seven that came in fell 14.7%, the Nifty X 3.5%" in got[1]
    assert since(-9, -4, -3)[0].endswith("the seven that came in fell less.") and since(9, 4, 3)[0].endswith("the seven that left rose more.")
    assert since(-1, 4, 3)[0].endswith("the seven that came in did better.") and since(-.2, .3, 3)[0].endswith("stand about level.")


def test_the_headline_does_not_make_two_shares_of_one():
    names = {"SHYAMMETL": ["Shyam Metalics and Energy", "Shyam"], "KOTAKBANK": ["Kotak Mahindra Bank", "Kotak"]}
    got = said("const ALL=new Map();" + cut("actions", "const fn=c=>", "/* fn: the whole name") + "\nconst out=[inn('SHYAMMETL'),inn('KOTAKBANK')];", [dict(F={"names": names})])[0]
    assert got == ["Shyam Metalics", "Kotak Mahindra Bank"]
    assert "and(L.map(q=>inn(q.c)))" in PAGE


def test_the_words_say_what_a_place_counts():
    assert "A place counts only the shares that pass both filters" not in PAGE
    assert "A place here counts the shares that pass both filters, and shares of the portfolio that are past no other selling limit." in PAGE


def test_the_step_of_the_order_file_speaks_of_the_paper_list_alone():
    """The foot of the page says: do not use them to buy, sell or hold any share. A step that tells the reader what to set in his account cannot stand over it."""
    step = re.search(r"<ol class=\"steps\">.*?</ol>", PAGE)[0]
    assert "The order file</b> holds the paper portfolio’s own lines" in step and "not a guide to trading" in step
    assert not re.search(r"Set the|really held|come closest", step)


def test_the_reach_of_the_dates_is_the_day_the_list_was_asked_for(tmp_path, monkeypatch):
    """Asked on 1 January for 21 days ahead; the last date in it is 11 January. Actions said 11, the Watchlist 22."""
    monkeypatch.setattr(actions_page, "_pack", lambda p: p)
    nse = tmp_path / "data/reference/nse"
    nse.mkdir(parents=True)
    assert actions_page._asked_to(tmp_path) is None
    (nse / "MANIFEST.json").write_text(json.dumps({"fetched_at_utc": "2027-01-01T14:24:29+00:00", "files": {"corporate_actions_recent.json": {"days_ahead": 21}}}))
    assert actions_page._asked_to(tmp_path) == T("2027-01-22")
    (nse / "MANIFEST.json").write_text("{}")
    assert actions_page._asked_to(tmp_path) is None


def test_the_sum_and_the_thin_trading_stand_on_the_page():
    lines = cut("actions", "const thinLine=", "const roomShown=")
    got = said("const inn=0,RULE={thin:10},fn=c=>'Craftsman',rs=v=>'₹'+Math.round(v).toLocaleString('en-IN');" + lines + ";const out=[thinLine(),wholeLine()].map(t=>t.replace(/<[^>]+>/g,'').replace(/\\u00a0/g,' '));",
               [dict(NOW="2027-01-01", L={"thin": [13, 20], "whole": {"s": "C", "p": 13788.0, "all": 275760, "even": 2481840}}), dict(NOW="2027-01-01", L={"thin": None, "whole": None})])
    assert got == [["These shares trade little: 13 of the 20 less than ₹10 Cr on a usual day. They may not be bought or sold at the price shown.",
                    "In whole shares 20 equal parts take ₹2.8 lakh or more: one share of Craftsman costs ₹13,788, and with less it cannot be held. From about ₹25 lakh no part falls more than a tenth short of its equal share. Counted at the closes of 1 January."], ["", ""]]
    assert PAGE.count("${thinLine()}") == 2 and "say(wholeLine())" in PAGE
