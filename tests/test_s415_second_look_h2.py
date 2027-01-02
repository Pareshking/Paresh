"""S415, the second look at Market, Indices and Sectors (2 January 2027): each test fails on the code the helper looked at."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.newlook.lib import sector_counts as sc
from tests.test_s388_second_reader import cut, said

LOOK = Path(__file__).resolve().parents[1] / "static" / "newlook"
plain = lambda html: re.sub(r"<[^>]*>", "", html)  # noqa: E731


def test_the_year_of_a_sector_is_not_told_as_its_largest_companys():
    """"HDFC Bank: −1.6%; without it +0.4%": the whole of finance lost 1.6% in 2026, HDFC Bank 14.5%. Since S437 the two stand as figures under a head that says whose they are, and the largest company with the count."""
    piece = cut("sectors", "const kindOf=", "\nconst ASK") + ";const ASK={\n" + cut("sectors", " one:{by:", "\n  ax:") + "}};const out=[ASK.one.sy(o),ASK.one.lt(),ASK.one.nm(o)];"
    before = ("const phone={matches:false},NA='–',amp=s=>s,co=s=>({HDFCBANK:'HDFC Bank',LT:'Larsen & Toubro'})[s]||s,cs=s=>({LT:'L&T'})[s]||co(s),pcs=v=>(v<0?'−':'+')+Math.abs(v).toFixed(1)+'%',pcs2=v=>v==null?NA:pcs(v),"
              "count=z=>z.n+(z.n===1?' company':' companies'),HELD={told:2026};")
    bank = ["HDFCBANK", 11, -1.6, 0.4, -10.5, 117]
    got = said(piece, [dict(lv="sector", o={"n": 117, "big": bank}), dict(lv="industry", o={"n": 34, "big": bank}), dict(lv="sector", o={"n": 1, "big": bank}),
                       dict(lv="sector", o={"n": 3, "big": ["X", 90, None, None, None, 0]}), dict(lv="sector", o={"n": 2, "big": ["X", 90, 5.0, None, 5.0, 1]}), dict(lv="sector", o={"n": 23, "big": ["LT", 71, -8.6, -26.8, -28.7, 23]})], before)
    assert [f for f, _, _ in got] == [["−1.6%", "+0.4%"], ["−1.6%", "+0.4%"], ["−1.6%", "+0.4%"], ["–", "–"], ["+5.0%", "nothing left"], ["−8.6%", "−26.8%"]]
    assert got[0][1][:3] == ["The sector in 2026", "whole", "without its largest"] and got[1][1][0] == "The industry in 2026"
    assert "HDFC Bank" in plain(got[0][2]) and plain(got[2][2]).startswith("1 company")


def test_each_end_of_the_order_stands_beside_the_lead_it_was_tested_against():
    """"The first does not hold ... the best of 27 would still lead by about 14 points", beside a first place that led by 22."""
    change = pd.Series(np.random.default_rng(1).normal(0, 20, 100), index=range(100))
    out = sc.dealt_blind(change, [20] * 5, [40.0, -1.0], deals=500)
    assert out["first"][0] == 40 and out["first"][0] > out["first"][1] > out["best"] and out["first_holds"]
    assert out["last"][0] == -1 and out["last"][1] < out["last"][0] and not out["last_holds"]
    piece = cut("sectors", "const orderSay=", "\nfunction list") + "\nconst out=orderSay('sector');"
    deal = lambda first, last, a, b: {"deal": {"sector": {"groups": 27, "best": 13.87, "first": first, "last": last, "first_holds": a, "last_holds": b}}}  # noqa: E731
    got = [plain(t) for t in said(piece, [dict(HELD=deal([22.2578, 23.5706], [-18.249999, -16.1946], False, True)), dict(HELD=deal([18.2, 17.8], [-9.0, -14.0], True, False)), dict(HELD={})])]
    assert got[0] == ("How sure? The last place holds, the first does not. If the companies were dealt out blind, the best of 27 would still lead by about 14 points, and once in twenty times by more than 24; "
                      "the first here leads by 22. The last would trail by more than 16 once in twenty times; here it trails by 18. Do not read an order into the rest.")
    assert "by more than 17.8; the first here leads by 18.2." in got[1]          # not "by more than 18 ... leads by 18", with a place that holds
    assert got[2] == ""


def test_an_industry_in_two_sectors_says_so_and_belongs_to_the_larger_part():
    """Construction had 23 companies as a sector and 24 as an industry. The one more, in the sector services, would have made all of it services on the day it ranked first."""
    at = cut("sectors", "const nameOf=", "\nconst ranked")
    piece = at + "\n" + cut("sectors", "const WHAT=", "\nconst count") + "\nconst out=[PAR.Construction,of('Construction','industry'),of('Banks','industry'),of('Cement','industry')];"
    sector = {"Construction": {"n": 3, "sy": ["LT", "NCC", "KEC"]}, "Services": {"n": 1, "sy": ["CMPDI"]}, "Finance": {"n": 2, "sy": ["SBIN", "BAJFINANCE"]}}
    industry = {"Construction": {"n": 4, "sy": ["CMPDI", "LT", "NCC", "KEC"]}, "Banks": {"n": 1, "sy": ["SBIN"]}, "Cement": {"n": 1, "sy": ["GONE"]}}
    case = dict(lv="sector", G={"sector": sector, "industry": industry}, SEC={k: k for k in sector}, IND={}, low=None)
    got = said("const low=s=>s[0].toLowerCase()+s.slice(1);" + piece, [{k: v for k, v in case.items() if k != "low"}])[0]
    assert got == ["Construction", ": three in the sector construction and one in services", ", finance", ""]


def test_the_styles_are_shown_from_their_first_whole_year():
    """Ten columns, counted back from this year: 2017 of Low volatility went on 1 January, and the note still said "from the first whole year"."""
    piece = cut("indices", "const ST=Object.keys(HELD.cal)", ",P=ST.flatMap") + ";const out=YR;"
    assert said(piece, [dict(YEAR="2027", HELD={"cal": {"Momentum": {"2021": 1.0, "2027": 0.1}, "Low volatility": {"2017": 1.7, "2027": 0.0}}})], "const told=a=>a;") == [list(range(2017, 2028))]
    page = (LOOK / "pages" / "indices" / "page.js").read_text(encoding="utf-8")
    assert page.count("YR.indexOf(TOLDYEAR)") == 2 and "c=(w-g-nw)/10" not in page


def test_the_names_of_a_wide_table_stay_when_it_is_pushed_sideways():
    css = (LOOK / "theme.css").read_text(encoding="utf-8")
    rule = re.search(r"\.scroll tr>:first-child:where\(:not\(\[colspan\]\)\)\{([^}]*)\}", css)
    assert rule and all(w in rule[1] for w in ("position:sticky", "inset-inline-start:0", "background:var(--bg)"))
