"""S447 on the Backtest page: one word for one thing, the numbers of the rule from the engine, a gap in points that is one measure, and an answer that begins with the answer."""
from __future__ import annotations

import json
import math
import re

import pytest

from src.engine import track_record
from src.engine.owntest import settings
from src.newlook import own_test
from src.newlook.figures import backtest
from tests.test_s388_backtest_page import HTML, SCRIPT, WHOLE, sentences
from tests.test_s434_backtest_finds import page
from tests.test_s434_measures import BETTER
from tests.test_s434_page import answer

BARE = re.sub(r"(?m)// .*$", "", re.sub(r"/\*.*?\*/", "", SCRIPT, flags=re.S)).replace("'left the list':", "")      # no comment, and no key of the file


def test_no_word_of_before_stands_on_the_page():
    """The disclaimer stays as the user approved it; “a list” in its plain sense does not occur on this page."""
    shown = re.sub(r"<!--.*?-->", "", HTML[:HTML.index("The ranks, the lists, the model book")] + HTML[HTML.index("past returns do not promise"):], flags=re.S)
    old = r"\b(the|a|an|our own|own|whole|this|another|other|paper|January|month-end|last|three|wider|those|every|ready-made|of) (paper )?(lists?|book)\b|\bon the list|\boff the list|List of shares|>List<|'List'|your own list"
    for name, text in (("html", shown), ("js", BARE)):
        assert not [text[max(0, m.start() - 50):m.end() + 30] for m in re.finditer(old, text)], name


def test_the_portfolio_is_named_in_full_first():
    said = sentences(WHOLE)
    assert "picks from 750" not in said["kick"] and "shares the Total Market portfolio picks from" in said["deep"] and "belongs to the portfolio" in said["guide37"]


def test_the_rule_s_numbers_are_those_of_the_engine():
    jan, live = backtest.rule_numbers("live"), track_record.newest_live_config()
    assert (jan["shares"], jan["place"], jan["keepavg"], jan["buyavg"]) == (live["top_n"], live["buffer_n"], live["exit_ema_period"], live["ema_period"])
    assert (jan["part"], jan["grow"], jan["sector"], tuple(jan["even"])) == (100 * live["stock_cap"], 100 * live["hold_cap"], 100 * live["sector_cap"], tuple(live["weight_reset_months"]))
    assert backtest.rule_numbers("december")["place"] == 40 and jan["cost"] == .3 and jan["near"] == jan["far"] == 20
    whole = json.loads(json.dumps(WHOLE))
    had = backtest.rule_numbers
    try:
        backtest.rule_numbers = lambda preset: {**had(preset), "place": 91, "far": 21, "keepavg": 201, "part": 6, "sector": 41, "cost": .4}
        said = sentences(whole)
        rest = page("[$('#restlist').innerHTML,WAS,$('#sells').innerHTML,RUL]", whole=whole)
    finally:
        backtest.rule_numbers = had
    assert "21% below the high" in said["groups-s"] and "below the 201-day" in said["groups-s"] and said["rest-s"].startswith("At most 6% in a share when bought, 41% in a sector.") and said["gap-cost"].startswith("Of the 0.4%")
    assert "at most 6%" in rest[0] and "0.4% together" in rest[0] and "201-day" in rest[1]["sa"] and "past place 91" in rest[3]


def test_a_gap_in_points_is_the_difference_of_two_rates():
    """10 shares: 2.8 points less over all years, yet 1.3 and 2.7 less in its halves: those were average months. 22 of 165 changes had such halves, none has now."""
    whole = backtest.in_points(WHOLE)
    out = lambda own: [k for k, t in own["tries"].items() if not min(t[5], t[7]) - .05 <= t[0] - own["base5"] <= max(t[5], t[7]) + .05]
    assert len(out(WHOLE["own"])) > 10 and out(whole["own"]) == []
    live, t, raw = WHOLE["own"]["sets"][0], whole["own"]["tries"]["stocks: 10"], WHOLE["own"]["tries"]["stocks: 10"]
    for k, rate in ((5, live["b"]), (7, live["s"])):
        assert t[k] == pytest.approx(100 * ((1 + rate / 100) * math.exp(raw[k] / 100) - 1) - rate)
    assert [c[3:] for c in whole["chg"]] == [c[3:] for c in WHOLE["chg"]] and backtest.in_points(whole) is whole
    assert page("[C['stocks: 10'][1],OW.tries['stocks: 10'][5]]") == [t[5], t[5]]


def test_the_answer_comes_first():
    d = '{set:null,ch:{shares:"10"}}'
    head, why = page(f"headline(solve({d}))")
    assert head == "Cannot tell whether it is better: behind before 2010 and since." and why == "Since 2010 clearly; before 2010 it may be luck."
    for case, said in (("lb:2,ob:95,ls:2,os:97,v:'passes'", "Better than today’s rule, on paper: ahead before 2010 and since."), ("lb:-2,ob:5,ls:-2,os:3,v:'worse'", "Not better than today’s rule: behind before 2010 and since."), ("lb:1,ob:70,ls:-1,os:30,v:''", "Cannot tell whether it is better: ahead before 2010, behind since."),
                       ("lb:1,ob:70,ls:2,os:95,v:''", "Cannot tell whether it is better: ahead before 2010 and since."), ("lb:0,ob:50,ls:0,os:50,v:''", "Cannot tell whether it is better: about level before 2010 and since.")):
        assert page(f"verdict({{{case}}})")[0] == said


def test_the_last_fall_names_the_other_two_figures_of_it():
    whole = json.loads(json.dumps(WHOLE))
    whole["R"]["old"]["wider"] = {"n": 750, "fall": -41.04, "year": [2025, -27.9], "luck": [61, "2021-11"], "four": {"from": 2022, "to": 2025, "rule": 27.8, "index": 60.6}}
    # once, in the line under the first table (in its long and its short form); the part on the falls does not tell it again
    said = sentences(whole)
    assert said["deep"].count("The rule’s deepest fall there since 2021: 37%") == 2 and "41" not in said["deep"] and "750" not in said["often"]
    whole["on_past_prices"] = None
    assert "deepest fall there" not in sentences(whole)["deep"]


def test_one_count_of_what_is_open_and_the_gravest_first():
    assert "${cap(num(b+c))} of ${num(TEN.length)} points are open" in SCRIPT
    gaps = re.findall(r'data-ck="(.*?)"', HTML)
    assert gaps[0] == "Rule chosen after looking" and len(gaps) == 3


def test_the_same_rule_since_2010_says_why_there_is_more_than_one_figure():
    said = sentences(WHOLE)["fresh"]
    j = WHOLE["J"]
    assert said.startswith("Why other figures stand on this page.") and f"Since 2010: {j['own10'][1]:.1f}% carried on from 1999, {j['fresh'][1]:.1f}% begun anew at the end of 2009." in said and f"{j['mean5']:.1f}% on the average of five days" in said
    assert said.endswith("gave 24.4 and 24.6%. All before tax.")           # that the paper portfolio picks from 750 is told under the first table since S436


def test_the_750_keep_twenty_shares_and_an_old_address_still_means_thirty():
    got = page("""[heldN(A),brings(A),chipsOf(A).length,pack(A),pack(unpack(pack(A)).d),unpack('1~list_n750').d.ch.shares,keyOf({set:null,ch:{list:'n750',shares:'20'}}),heldN({set:null,ch:{list:'mid150'}})]""", "const A={set:null,ch:{list:'n750'}};")
    assert got == [20, False, 1, "1~list_n750~shares_20", "1~list_n750~shares_20", "30", "list=n750", 6]
    assert settings.read("1~list_n750~shares_20").rules.shares == 20 == settings.read("1~list_n750~shares_20").rules.place / 4.5 and settings.read("1~list_n750").rules.shares == 30


def test_beside_the_750_stands_their_own_index(monkeypatch):
    from src.engine.owntest import files
    monkeypatch.setattr(files, "level", lambda name: name)
    assert own_test._index(settings.read("1~list_n750~shares_20").rules) == ("nifty_total_market", "Nifty Total Market") and own_test._index(settings.read("1~list_mid150").rules) == ("nifty_500", None)
    got = {**answer(BETTER), "index": "Nifty Total Market"}
    say = page("[table(Q,[Q.you]),more(Q,1)[0],notes(Q0,Q).join(' ')]", f"const Q0={{set:null,ch:{{list:'n750'}}}},Q=solve(Q0,{json.dumps(got)});")
    assert "Nifty 500" not in say[0] + re.sub("picks from the Nifty 500", "", say[1]) and "Nifty Total Market" in say[0] and "ahead of the Nifty Total Market" in say[1] and "The index beside it is the Nifty Total Market," in say[2]
