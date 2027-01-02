"""S369, the eye check of 2 January 2027: what two people who had never seen the Backtest page stumbled over."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from tests.test_s388_backtest_page import sentences
from tests.test_s434_backtest_finds import SCRIPT, WHOLE, page

ROOT = Path(__file__).resolve().parents[1]


def test_the_head_over_a_change_is_the_verdict_of_the_list():
    """30 shares (29 and 47 of 100) stood under "No: behind before 2010 and since.", while the scale on the same screen and the list of every change said that we cannot tell."""
    got = page("Object.entries(C).map(([k,c])=>[k,c[3],...verdict(facts(c))]).concat(OW.sets.filter(s=>s.v!=='live').map(s=>[s.n,s.v,...verdict(s)]))")
    assert len(got) == len(WHOLE["chg"]) + len([s for s in WHOLE["own"]["sets"] if s["v"] != "live"])
    for name, v, head, why in got:
        assert head.startswith({"passes": "Better than today’s rule, on paper: ", "worse": "Not better than today’s rule: ", "cannot tell": "Cannot tell whether it is better: "}[v]), name
        assert why and why.count(":") <= 1 and "only" not in head + (why if v == "cannot tell" else ""), name
    told = {k: (head, why) for k, _, head, why in got}
    assert told["stocks: 30"] == told["stocks: 15"] == ("Cannot tell whether it is better: a little behind before 2010 and since.", "Luck alone often makes a gap like this.")
    assert told["stocks: 10"] == ("Cannot tell whether it is better: behind before 2010 and since.", "Since 2010 clearly; before 2010 it may be luck.")
    assert "Of everything else we cannot tell." in SCRIPT and "Not shown" not in SCRIPT


def test_the_first_table_says_what_the_first_half_year_made():
    """27.2% a year, 33.8 before 2010: only a grey line under the long picture said that the last six months of 1999 alone made 116%."""
    table, still = page("[$('#pairs').innerHTML,SAID['still-3']]", "AFTER=false;say();")
    months = WHOLE["months"]
    a_year = lambda j, lo, hi: (lambda v: 100 * (np.prod([1 + r[j] / 100 for r in v]) ** (12 / len(v)) - 1))([r for r in months if lo <= r[0] <= hi])
    row = re.search(r'<tr class="sub">.*?</tr>', table).group(0)
    assert f"{a_year(1, '2000-01', '2009-12'):.1f}%" in row and f"{a_year(3, '2000-01', '2009-12'):.1f}%" in row and table.count('class="sub"') == 1
    half = np.prod([1 + r[1] / 100 for r in months[:6]]) - 1
    assert f"which made {100 * half:.0f}%" in row and f"without 1999 ({100 * half:.0f}%)" in row and months[5][0] == "1999-12"
    assert f"{a_year(1, '2000-01', '2099-12'):.1f}% without the first six months" in table
    assert f"({WHOLE['R']['jan']['three5']:.1f}% on the average of five buying days)" in still and "five buying days" not in table and "The first six months alone made" not in SCRIPT


def test_the_list_of_purchases_stands_whole_on_a_wide_screen():
    """At 1440 px the last of twelve columns was cut in the figure: a price read "₹1". Why a share was sold stands under its name, as on the phone, and the heads may break."""
    table = page("$('#t-all').innerHTML")
    assert "Closed because" not in table and table.split("</thead>")[0].count("<th ") == 11 and "${m||P()||b[2]?`<small>${cap(RUL[b[5]])}</small>`" in SCRIPT
    css = (ROOT / "static/newlook/pages/backtest/page.css").read_text(encoding="utf-8")
    assert "@media (min-width:64em){#t-all thead th{white-space:normal" in css


def test_what_first_readers_could_not_follow_is_said_plainly():
    got = page("[SAID,$('#found').innerHTML,CH.shares[3],headline(solve({set:null,ch:{shares:'10'}}))]", "say();")
    said, found, five, _ = got
    jan, limit = WHOLE["R"]["jan"], "a share at its price limit waits"
    assert f"{limit}, gives {jan['deep10'][0]:.1f}%" in found                                         # 36.8% stood against 33.0% on the same page, the same rule and the same years
    assert sentences(WHOLE)["luck-h"] == "Hardly luck in picking shares. Perhaps luck in choosing the rule."
    assert "They did not double more often than the others: " in five or "They doubled more often than the others: " in five
    assert "90 of 100 reshuffled pasts (the years cut up and put together again by chance) it made" in said["otherdays"] and "dealt out" not in SCRIPT and "alarm" not in said["alarm"]
    assert SCRIPT.count("data-o=\"live\">Back to today’s rule</button>") == 1


def test_back_at_today_s_rule_says_so():
    """After two tests and a press on "Today's rule" the sheet said "You have not run a test yet"."""
    told = lambda c: page("$('#o-stat').innerHTML", f"BOX.c={c};ST.done=null;ST.run=null;ST.note=null;ST.d={{set:null,ch:{{}}}};stat();")
    assert "You have not run a test yet." in told("[]") and "You are back at today’s rule." in told("['a','b']") and "not run a test" not in told("['a']")


def test_the_size_groups_carry_nse_s_own_names():
    assert "{'largest 100':'Nifty 100','next 150':'Midcap 150','rest':'Smallcap 250'}" in SCRIPT
    assert "by company value on the day" in SCRIPT, "the groups are cut by company value, and the table says so"


def test_the_three_longest_waits_stand_in_one_table_and_years_with_a_loss_count_whole_years():
    assert "Longest wait in months: from a high until it was back" in SCRIPT and "the same, for a new best lead over the Nifty 500" in SCRIPT
    assert "Y=D.years.filter(y=>!partYear(y))" in SCRIPT and "whole years`,lossJ,lossN" in SCRIPT
    assert "At every month’s check since January 2010 it picked" in SCRIPT and "203 checks" not in SCRIPT


def test_a_set_with_its_own_way_shows_its_values():
    from src.engine.owntest import settings as st
    off = {"buy_average": 0, "buy_far": None, "keep_average": 0, "keep_far": None}
    for name, want in {"plain12": {"score": "plain12"}, "calmest": {"score": "calm"}, "likeindex": {"weights": st.MONTHS["6-12"], "place": 45}}.items():
        assert (off | want).items() <= st.OWN_WAY[name].items(), name
    words = re.search(r"const HAS=\{.*?\}\};", SCRIPT, re.S)[0]
    for text in ("buyavg:'No average needed'", "keephigh:'Never for this'", "likeindex:'45th place'", "likeindex:'Six and twelve months'", "plain12:'Twelve months'", "calmest:'Only the swing counts'"):
        assert text in words


def test_an_own_result_carries_its_question_and_its_picture_a_unit():
    assert "Not better than today’s rule: it was ahead" in SCRIPT and "Perhaps more than luck: it was ahead of today’s rule" in SCRIPT
    svg = page("DREW['#r'].draw(328).svg", "rangePic({id:'#r'},[['today’s rule','',12,-2.5,-5.7,1.0],['the Nifty 500','',99,11.7,3.8,20.6]]);")
    assert "ahead, points a year" in svg and ">behind<" in svg
    told = sentences(WHOLE)
    assert "750" not in told["often"]
    assert "it looks once a month, so the sale usually comes at about ${p0(J.usual)}" in SCRIPT and "by then usually" not in SCRIPT


def test_the_luckiest_try_is_a_ring_in_the_key_as_in_the_picture():
    js, css = ((ROOT / "static/newlook/pages/backtest" / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "css"))
    luck = js[js.index("/* ============ luck:"):]
    luck = luck[:luck.index("\n/* ======", 10)]
    assert luck.count("'sq ring']") == 2 and "luckiest','sq']" not in luck and "filters','sq']" not in luck
    assert "#c-luck .rd i.ring{background:none!important;" in css and "fill:none;stroke:var(--ink)" in luck
