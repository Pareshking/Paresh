"""S369, the eye check of 2 January 2027, on Indices: what a reader who saw the page for the first time could not find, or read wrongly."""
from __future__ import annotations

import csv
import math
import re
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import indices
from src.newlook.lib import index_counts as ic
from tests.test_s388_second_reader import cut, said

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "indices"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
NUM = "const NUM=['no','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'],num=n=>NUM[n]??String(n),cap=s=>s[0].toUpperCase()+s.slice(1),un=v=>Math.abs(v).toFixed(1)+'%',and=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1),NA='–';"


# ── I1: three, five and ten years of each size ────────────────────────────────

def test_a_change_a_year_is_none_for_an_index_that_was_not_public_yet():
    s = pd.Series([100.0, 110, 121], pd.to_datetime(["2024-01-01", "2025-01-01", "2026-01-01"]))
    assert ic.a_year(s, s.index[0], s.index[-1], 2) == pytest.approx(10)
    assert ic.a_year(s, pd.Timestamp("2023-12-29"), s.index[-1], 3) is None        # its past before the first public day is not told
    assert ic.a_year(s, None, s.index[-1], 10) is None and ic.a_year(s.iloc[:0], s.index[0], s.index[-1], 2) is None
    assert ic.a_year(pd.Series([100.0, 50], s.index[[0, 2]]), s.index[0], s.index[2], 2) == pytest.approx(-29.289, abs=.001)


def test_the_rates_are_those_of_the_other_held_file():
    """Every rate a year again from data/benchmark_indices.csv, which another job writes, as a sum of logarithms over calendar years."""
    from src.ui.indices_data import frames
    close = frames().close
    day = close.index[-1]
    held: dict[str, dict] = {}
    for r in csv.DictReader((ROOT / "data" / "benchmark_indices.csv").open(encoding="utf-8")):
        held.setdefault(r["index"], {})[pd.Timestamp(r["date"])] = float(r["close"])
    day = min(day, max(held["smallcap250"]))
    seen = 0
    for key, other in (("nifty_50", "nifty50"), ("nifty_midcap_150", "midcap150"), ("nifty_smallcap_250", "smallcap250"), ("nifty_microcap_250", "microcap250"), ("nifty_total_market", "nifty_total_market")):
        for years in indices.LONG:
            start = close.index[close.index <= day - pd.DateOffset(years=years)][-1]
            got = ic.a_year(close[key].dropna(), start, day, years)
            if start < min(held[other]):
                assert got is None, (key, years)
                continue
            marks = [start, *(max(d for d in held[other] if d.year == y) for y in range(start.year + 1, day.year)), day]
            grown = sum(math.log(held[other][b] / held[other][a]) for a, b in zip(marks, marks[1:]))
            assert got == pytest.approx((math.exp(grown / years) - 1) * 100, abs=.02), (key, years)
            seen += 1
    assert seen >= 12


def test_small_beside_large_over_ten_years_stands_at_the_top():
    piece = "const P={},put=(k,t)=>{P[k]=t},s1='';{" + cut("indices", "const ten=n=>", "},\n ()=>{put('day'") + "}const out=P.intro.trim();"
    six = lambda a, b: {"SIX": [{"n": "Nifty 50", "lg": [1, 2, b]}, {"n": "Smallcap 250", "lg": [1, 2, a]}]}  # noqa: E731
    got = said(piece, [six(14.39, 11.93), six(3, 11.9), six(8.2, 8.0), six(-1, -4), six(None, 9)], NUM + "const went=v=>`${v<0?'fell':'rose'} ${un(v)}`;")
    assert got == ["Over ten years small companies did better than large ones: the Smallcap 250 rose 14.4% a year, the Nifty 50 rose 11.9%.",
                   "Over ten years small companies did worse than large ones: the Smallcap 250 rose 3.0% a year, the Nifty 50 rose 11.9%.",
                   "Over ten years small companies did about as well as large ones: the Smallcap 250 rose 8.2% a year, the Nifty 50 rose 8.0%.",
                   "Over ten years small companies did better than large ones: the Smallcap 250 fell 1.0% a year, the Nifty 50 fell 4.0%.", ""]


def test_the_spans_are_named_and_a_dash_says_why():
    piece = "const P={},put=(k,t)=>{P[k]=t},LG=[['3'],['5'],['10']];(" + cut("indices", "()=>{const F=HELD.long?.from", ",\n ()=>{const k=REC") + ")();const out=(P.spanfoot||'').replace(/<[^>]*>/g,'');"
    f = {"3": "2024-01-01", "5": "2021-12-31", "10": "2016-12-30"}
    case = {"HELD": {"long": {"from": f}}, "BY": {"t": {"f": "2021-10"}, "m": {"f": "2021-05"}, "a": {"f": "2012"}}, "AGO1": "2026-12-01", "AGO3": "2026-10-01",
            "SIX": [{"n": "Nifty 50", "k": "a", "lg": [1, 2, 3]}, {"n": "Nifty Total Market", "k": "t", "lg": [1, 2, None]}, {"n": "Microcap 250", "k": "m", "lg": [1, 2, None]}]}
    got = said(piece, [case, {**case, "SIX": case["SIX"][:1]}, {**case, "HELD": {}}], NUM + "const full=d=>d,mthOf=d=>d,theN=n=>'the '+n;")
    assert got == ["1M from 2026-12-01, 3M from 2026-10-01, 3Y from 2024-01-01, 5Y from 2021-12-31 and 10Y from 2016-12-30. A dash: not public yet. The Nifty Total Market began in 2021-10 and the Microcap 250 in 2021-05; "
                   "the exchange’s count back before that is not shown. Each size, year by year",
                   "1M from 2026-12-01, 3M from 2026-10-01, 3Y from 2024-01-01, 5Y from 2021-12-31 and 10Y from 2016-12-30. Each size, year by year", ""]
    assert 'id="spans"' in HTML and HTML.count("Y a year</span>") == 3 and "['10','ten years']" in JS


def test_all_little_bars_have_one_scale():
    """−0.1% in a day was drawn half as long as −3.5% in a month (I3)."""
    assert "own scale;" not in HTML and "One scale for all bars." in HTML and "top[i]" not in JS


# ── I19: one quarter, and a whole year ────────────────────────────────────────

def test_the_quarter_says_that_it_is_one_and_what_a_whole_year_was():
    """+31% here and +9.7% on Market for the same 750 companies: the reason stood in a fold."""
    piece = "const P={},put=(k,t)=>{P[k]=t}," + cut("indices", "more=v=>", ",mean=") + ";(" + cut("indices", "()=>{const e=E['Total Market']", "\n  const w=HELD.why") + "})();const out=P.earnline.replace(/<[^>]*>/g,'');"
    e = lambda total, year: {"E": {"Total Market": {"all": [[total, 23, 20, 19, 743, 750]]}}, "QE": ["2026-09-30"], "HELD": {"yp": year}}  # noqa: E731
    got = said(piece, [e(31.2, [9.7, 22]), e(-4, [-3.2, 1]), e(0.2, [0.1, 1]), e(31, [None, None])], NUM + "const MON=['January','February','March','April','May','June','July','August','September'];")
    start = "One quarter only, against the same of 2025: July to September, without other income. All its companies together earned "
    assert got == [start + "31% more; over a whole year, as filed, 10% more by the exchange’s count (Market).", start + "4% less; over a whole year, as filed, 3% less by the exchange’s count (Market).",
                   start + "the same; over a whole year, as filed, the same by the exchange’s count (Market).", start + "31% more."]


# ── I20: one answer to one question ───────────────────────────────────────────

def test_one_head_for_how_many_were_ahead_and_whether_it_was_luck():
    """"Twelve of 24 did, four of them by too little to tell", "None has led by more than luck could explain", "By price alone 9 of the 24 are ahead": three answers."""
    row = lambda lead, years, need: {"lead_points_a_year": lead, "years": years, "years_needed_to_rule_out_luck": need}  # noqa: E731
    luck, sure, lost = row(5, 8, 15), row(5, 20, 15), row(-2, 8, None)
    got = said(cut("indices", "const sureOnes=", "\npart('c-half'") + "const out=plainOne(I);", [{"I": i} for i in ([luck] * 12 + [lost] * 12, [luck, sure, lost], [sure, sure, lost], [lost, lost], [luck, lost], [sure, lost])], NUM)
    assert got == ["Twelve of 24 were ahead, none by more than luck.", "Two of 3 were ahead, one by more than luck.", "Two of 3 were ahead, all by more than luck.", "None of the 2 did.", "One of 2 was ahead, by no more than luck.",
                   "One of 2 was ahead, by more than luck."]
    assert "too little to tell" not in JS and "byprice" not in JS + HTML and "More than luck could explain" not in JS


# ── decided for all pages on 2 January 2027 ───────────────────────────────────

def test_the_sizes_have_the_exchanges_names():
    """"250 small", "50 large" and "150 middle-sized" go; a plain word may stand beside the name, not in its place."""
    assert not re.findall(r"\b(?:50|100|150|250) (?:large|middle-sized|middle|small|micro|very small)\b|small sizes|Microcap’s", JS + HTML)


def test_every_price_to_profit_says_which_profit():
    """Two counts stay, and each place says which: as filed (the exchange's) or without other income (ours)."""
    assert JS.count("['Price to profit, as filed',") == 3 and "['Price to profit',r" not in JS
    assert "Price in times of a year’s profit as filed, by the exchange’s own count" in HTML and "Price to profit as filed, price to book" in HTML and "profit without other income; all together, by the same count" in JS.replace("\\u2019", "’")


# ── I4, I24, I25: a year of a few days ────────────────────────────────────────

def test_a_year_of_a_few_days_stands_in_no_picture_of_years():
    """2027, one day old, had a column as high as a good whole year, and the first row of each table of years."""
    piece = cut("indices", "const YOUNG=", "\n/* the same six rows") + ";const out=told([2025,'2026','2027']).join();"
    days = lambda n: ["2026-12-31"] + [f"2027-01-{i + 1:02}" for i in range(n)]  # noqa: E731
    assert said(piece, [{"D": days(n), "YEAR": "2027"} for n in (1, 14, 15)]) == ["2025,2026", "2025,2026", "2025,2026,2027"]
    assert JS.count("YR=told(") == 2 and "filter(([y])=>told([y]).length),OPEN" in JS


def test_the_newest_whole_year_is_the_first_row_and_the_middle_falls_the_last():
    table = cut("indices", "$('#fallt').innerHTML", "`});")
    assert table.index("[...YR].reverse()") < table.index("Middle fall, 2022 to") < table.index("Middle fall, 2017 to") < table.index("</tbody>")
    assert HTML.index('id="fallt"') < HTML.index('id="c-falls"') and HTML.index('id="calt"') < HTML.index('id="c-cal"') and "Swipe the table for the other sizes" not in HTML


def test_the_year_and_the_twelve_months_are_set_side_by_side_while_they_differ_by_a_day():
    piece = "const P={},put=(k,t)=>{P[k]=t},YEAREND=false,full=d=>d;(" + cut("indices", "()=>{const v=HELD.yrs['Nifty 50']", ",\n ()=>{const F=HELD.fall") + ")();const out=P.yearday;"
    case = {"HELD": {"yrs": {"Nifty 50": {"2026": [-3.1, 0]}}}, "YEAR": "2027", "SIX": [{"d": {"year": -3.3}}], "AGO12": "2026-01-01", "NOW": "2027-01-01", "YOUNG": True}
    got = said(piece, [case, {**case, "YOUNG": False}, {**case, "SIX": [{"d": {"year": -3.1}}]}], "const p1=(v,u='')=>v.toFixed(1)+u;")
    assert got == ["The year 2026 ended on 31 December; 1Y at the top of the page runs from 2026-01-01 to 2027-01-01: for the Nifty 50 -3.3% there, -3.1% here.", "", ""]


# ── the other rows ────────────────────────────────────────────────────────────

def test_how_long_each_has_trailed_is_said_by_name():
    """"Years. The lead over the Nifty 500 was largest 31 months ago at Momentum 30." was read three times (I12)."""
    got = said(cut("indices", "const waited=", "\nconst sayAll") + "const out=waited(G);", [{"G": g} for g in ({"81": ["Quality 30", "Low Volatility 30"], "31": ["Momentum 30"]}, {"1": ["A", "B"]}, {"0": ["A"], "5": ["B"]}, {"0": ["A"]}, {})],
               NUM + "const months=n=>n+(n===1?' month':' months');")
    assert got == ["Momentum 30 has trailed the Nifty 500 for 31 months, Quality 30 and Low Volatility 30 for 81.", "A and B have trailed the Nifty 500 for 1 month.", "B has trailed the Nifty 500 for 5 months.",
                   "This month all of them had their best lead over the Nifty 500.", ""]


def test_a_style_has_one_figure_for_a_year_in_its_row():
    """"1Y −3.9 on the Nifty 200" stood beside the bar "−5.0" of the same index (I11); the second measure stands in the opened row."""
    row = cut("indices", "part('stylerows'", "function openStyle(")
    assert ".par" not in row and "'ahead'" not in row and "v.par[2]" in cut("indices", "function openStyle(", "\n  const all=")


def test_the_words_at_a_line_across_stand_clear_of_the_line():
    """The picture of a year had two lines across and no figure at them (I5)."""
    got = said(cut("indices", "function freeSpot(", "\n/* one picture for a line") + "const out=freeSpot(pts,60,10,300,y0,20,180);",
               [{"pts": [], "y0": 100}, {"pts": [[30, 112]], "y0": 100}, {"pts": [[20, 110], [20, 92], [60, 110], [60, 92]], "y0": 100}, {"pts": [], "y0": 22}, {"pts": [[x, y] for x in range(0, 300, 5) for y in range(0, 200, 5)], "y0": 100}])
    assert got == [[10, 115], [10, 94], [70, 115], [10, 37], [10, 115]]


def test_the_picture_of_six_follows_the_index_chosen_beside_it():
    js = "let sent=[];const c={value:4,dispatchEvent(e){sent.push([c.value,e.type])}},$=()=>c,KeyboardEvent=function(t){this.type=t},Event=KeyboardEvent,SIX=[{k:'a'},{k:'b'}];" + cut("indices", "const beside6=", "\nconst whole=") + "beside6('b');beside6('z');const out=sent;"
    assert said(js, [{"_x": 0}]) == [[[1, "keyup"], [1, "blur"]]]
    assert "pickd=SIX[lone].k" in JS


def test_the_sentence_says_the_figures_of_its_table():
    """"15% for the Smallcap 250" over a table with −15.5% (figures, row 15)."""
    assert "Math.abs(F.same[k]).toFixed(1)" in JS and "the other exchange’s index: not here" in JS and "' of them for each year; no costs or dividends.'" in JS


def test_the_index_of_medicine_makers_is_not_the_sector_healthcare_and_the_tab_says_where_it_leads():
    """"Pharma (medicines)" here stood against "Healthcare" on Sectors, and a tab said "Price" for the part that asks whether an index is dear."""
    assert "(medicines)'" not in JS.replace(".replace(' (medicines)','')", "") and "nifty_pharma:'medicine makers only'" in JS and JS.count("'Nifty Pharma'") == 2
    assert '<span class="wide">Dear or cheap</span><span class="slim">Dear?</span>' in HTML
