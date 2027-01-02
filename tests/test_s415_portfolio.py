"""S415: what the two blind audits of 1 January 2027 found wrong on Portfolio, and what holds it right."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.newlook import pages
from src.newlook.lib import book_figures as bf
from tests.test_s388_second_reader import THEME, cut, said

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
WORDS = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],MNY=s=>MN(s)+' '+YR4(s),list3=and,pc=(v,p=1)=>sg(v,p),flat=(v,p=1)=>Math.abs(v).toFixed(p);"


def test_every_list_leads_with_how_far_it_stands_from_its_index():
    """Smaller companies, 14.5% down against 6.1%: the headline said "ahead of its index in one of three finished months"."""
    got = said(cut("portfolio", "const stands=", "\n") + "\nconst out=stands(a,b,who,m).replace(/<[^>]+>/g,'');",
               [dict(a=-14.5, b=-6.1, who="its index", m="2026-10-01"), dict(a=6.0, b=1.0, who="the market", m="2026-10"), dict(a=2.0, b=2.9, who="its index", m="2026-11-02"), dict(a=-3.0, b=None, who="its index", m="2026-10")], WORDS + "const MYR=MN;")
    assert got == ["8.4 points behind its index since October.", "5.0 points ahead of the market since October.", "Level with its index since November.", "−3.0% since October."]
    assert "const h1=stands(y.a,y.b,ixw,y.old?M1:y.start);" in PAGE and "const headline=()=>stands(liveA,liveB,'the market',M1);" in PAGE


def test_the_months_of_a_highest_part_are_all_named():
    """90% in small and micro companies stood in August, September, October and November: the page named August alone."""
    d = [f"2026-{m:02d}-01" for m in range(1, 13)]
    got = said(cut("portfolio", "const atTop=", "\n") + "\nconst out=atTop(D,V);",
               [dict(D=d, V=[40, 35, 30, 65, 80, 65, 85, 90.2, 90, 90, 89.6, 85]), dict(D=d, V=[5, 5, 5, 30, 5, 15, 15, 15, 20, 15, 30, 21]), dict(D=d, V=[40, *[1] * 11]),
                dict(D=d, V=[40, 40, *[1] * 10]), dict(D=d, V=[40, 1, 40, 1, 40, 1, 40, *[1] * 5]), dict(D=["2026-11-02", "2026-12-01", "2026-12-31", "2027-02-01"], V=[9, 9, 9, 1])], WORDS)
    assert got == ["from August to November 2026", "in April and November 2026", "in January 2026", "in January and February 2026", "in 4 months, first in January 2026",
                   "from November to December 2026"]


def test_a_rise_too_small_to_print_is_still_a_rise():
    """Gland Pharma, 3,377.00 to 3,378.30: "1 stands where it was"."""
    got = said("const H=F.held;" + cut("portfolio", "UPH=(F.held", ",DNH=").replace("UPH=", "const u=") + ";const out=u;", [dict(F={"held": [dict(p=3377.0, c=3378.3, g=0.0), dict(p=10, c=10, g=0)]})])
    assert got == [1]
    assert "up=R.filter(r=>r.b>r.a)" in PAGE and "r.g>0" not in cut("portfolio", "const twenty=", "\n")


def test_two_lists_of_one_month_carry_their_days():
    got = said(cut("portfolio", "const lab3=", "\n") + "\nconst L=lab3(D),out=[L.map(x=>x.replace(/\\u00a0/g,' ')),L.map(lab1).map(x=>x.replace(/\\u00a0/g,' '))];",
               [dict(D=["2026-10-01", "2026-12-01", "2026-12-31", "2027-01-29"])], WORDS)
    assert got == [[["Oct", "1 Dec", "31 Dec", "Jan \u201927"], ["O", "1", "31", "J"]]]          # the first list of another year names it (S441); on the phone the month stands once under its days (monthOnce)


def test_the_random_lists_say_to_which_day_they_reach():
    """S441: and December, recorded since, is named with the day it joins the count."""
    assert "${LUCKOUT.length?`From ${MYR(M1)} to ${LD(B.live_to)}`:cap(SO)} it beat ${" in PAGE, "a heading on part of the months says to which day"
    assert "`Counted so far: ${monthsOf(LUCKM)}.`" in PAGE and "on Sunday, ${longDay(SUNDAY)}, when the random portfolios are drawn again." in PAGE


def test_what_came_back_is_not_called_back_while_it_is_behind():
    got = said("const out=" + cut("portfolio", "`What put it behind, and ${LEAD", ",(()=>") + ";", [dict(LEAD=-4.1), dict(LEAD=1.2), dict(LEAD=None)])
    assert got == ["What put it behind, and how much came back?", "What put it behind, and back?", "What put it behind, and back?"]


def test_a_table_that_goes_on_to_the_right_says_so():
    region = cut("portfolio", "region=(id,name", ";\n")
    assert "wide-t" in region and "sideways($$('.wide-t'))" in PAGE and "More columns to the right" in THEME and "t.scrollWidth<=t.clientWidth+1" in THEME


def test_the_smallest_sum_in_whole_shares():
    got = bf.whole_shares(pd.Series({"A": 13788.0, "B": 900.0, "C": None}))
    assert got == {"s": "A", "p": 13788.0, "all": 275760.0, "even": 2481840.0}
    assert bf.whole_shares(pd.Series(dtype=float)) is None
    prices = np.array([13788.0, 9200.0, 5001.0, 900.0, 31.0])          # the claim itself: from `even` on no part is more than a tenth short
    for part in np.linspace(got["even"] / 20, got["even"], 5000):
        assert (np.floor(part / prices) * prices >= .9 * part - 1e-6).all(), part
    low = (got["even"] - 20) / 20
    assert np.floor(low / 13788) * 13788 < .9 * low                    # and just below it one is


def test_a_list_of_which_half_is_hardly_traded_says_so():
    assert bf.hardly_traded({"A": 2.0, "B": 9.9, "C": 10.0, "D": None}) == [2, 3]
    assert bf.hardly_traded({"A": 2.0, "B": 90.0, "C": 40.0}) is None and bf.hardly_traded({"A": None}) is None
    got = said(cut("portfolio", "const thinLine=", ",lakh1=") + ";const out=[thinLine({thin:[13,20]}),thinLine({thin:[20,20]}),thinLine({thin:null})].map(t=>t.replace(/<[^>]+>/g,''));", [dict(RU=dict(thin=bf.THIN))])[0]
    assert got == ["These shares trade little: 13 of the 20 less than ₹10 Cr on a usual day. They may not be bought or sold at the price shown.",
                   "These shares trade little: each of the 20 less than ₹10 Cr on a usual day. They may not be bought or sold at the price shown.", ""]
    assert "${lateBox()}${thinLine(y)}" in PAGE


def test_a_sum_is_rounded_up():
    got = said(cut("portfolio", "lakh1=v=>", ",wholeLine=").replace("lakh1=", "const f=", 1) + ";const out=[2.7576e5,24.818e5,1.45e5,2e5,12.01e6].map(f);", [{}])[0]
    assert got == ["₹2.8 lakh", "₹25 lakh", "₹1.5 lakh", "₹2 lakh", "₹1.3 Cr"]
