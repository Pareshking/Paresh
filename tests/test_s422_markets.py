"""S422: what a strict second reading found on Market, Indices and Sectors, each held where it can go wrong again: figures that were written
by hand, sentences that stop being true one day, and the controls that lost the keyboard."""
from __future__ import annotations

import re

import pandas as pd
import pytest

from src.newlook.figures.market import big_day
from tests.test_s388_second_reader import PAGES, cut, said

JS = {p: (PAGES / p / "page.js").read_text(encoding="utf-8") for p in ("market", "indices", "sectors")}
HTML = {p: (PAGES / p / "page.html").read_text(encoding="utf-8") for p in JS}


# ── Market: counted from the figures, not written by hand ─────────────────────

def test_the_closed_gaps_are_counted():
    """"the five gaps that closed" stood in the script, whatever the figures held."""
    piece = cut("market", "const stripsOf=", "\n")
    shut, still = ["2013-03-01", "2014-03-01"], ["2026-11-20", "open"]
    out = said(piece + ";const out=stripsOf(G)", [{"G": [shut] * 6 + [still]}, {"G": [shut]}, {"G": [still]}, {"G": [shut] * 5}, {"G": []}])
    assert out[0].startswith("The numbered strips are the six gaps that closed;") and out[0].endswith("the gap that is open now. ")
    assert out[1] == "The numbered strip is the one gap that closed; blue where the middle share caught up. "
    assert out[2] == "The strip at the end is the gap that is open now. "
    assert "the five gaps" in out[3] and "open" not in out[3]
    assert out[4] == ""
    assert "five gaps" not in JS["market"]


def test_the_ten_falls_open_at_the_newest():
    chart = cut("market", "safe('c-ten'", "safe('c-", )
    assert "home:R.length-1" in chart and not re.search(r"home:\d", chart)


def closes(moves: dict[str, float], first: str = "2023-01-02", last: str = "2026-06-30") -> pd.Series:
    days = pd.bdate_range(first, last)
    step = pd.Series([0.1 if i % 2 else -0.1 for i in range(len(days))], index=days)
    for day, pct in moves.items():
        step[pd.Timestamp(day)] = pct
    return 1000 * (1 + step / 100).cumprod()


def test_a_big_day_is_the_largest_in_a_year_at_least():
    end = pd.Timestamp("2026-06-30")
    assert big_day(closes({"2024-06-04": -7.0, "2026-06-30": -5.0}), end) == {"pct": -5.0, "since": "2024-06-04", "begins": 2023}
    assert big_day(closes({"2026-06-30": 4.0}), end) == {"pct": 4.0, "since": None, "begins": 2023}
    assert big_day(closes({"2026-02-03": 4.5, "2026-06-30": 4.0}), end) is None, "as large five months ago: no day to remember"
    assert big_day(closes({"2026-02-03": -4.5, "2026-06-30": 4.0}), end)["since"] is None, "a fall is not a rise"
    assert big_day(closes({"2026-06-30": 2.9}), end) is None
    assert big_day(closes({"2026-06-29": 4.0}), end) is None, "yesterday's rise is not the news of today"
    assert big_day(closes({"2026-06-30": 4.0}), pd.Timestamp("2026-07-01")) is None, "the index is a day late"
    assert big_day(closes({"2026-06-30": 4.0}, first="2026-01-01"), end) is None, "half a year of closes cannot say it"
    assert big_day(pd.Series(dtype=float, index=pd.DatetimeIndex([])), end) is None


def test_the_headline_of_a_big_day():
    """On 4 June 2024 the page began with the age of the last record, and the largest fall in four years stood nowhere on top."""
    piece = cut("market", "const bigDay=", "\n")
    myr = "const " + cut("market", "myr=s=>", ",mName=") + ";"
    out = said(myr + piece + ";const out=bigDay(b,end).replace(/<[^>]+>/g,'')", [
        {"b": {"pct": -6.8, "since": "2020-03-23", "begins": 1995}, "end": "2024-06-04"},
        {"b": {"pct": 4.0, "since": None, "begins": 1995}, "end": "2026-04-08"}, {"b": None, "end": "2027-01-01"}])
    assert out == ["The Nifty 500 fell 6.8% on 4\u00a0June, the most in one day since March 2020.",
                   "The Nifty 500 rose 4.0% on 8\u00a0April, the most in one day since our closes begin, in 1995.", ""]


def test_the_highest_close_is_said_only_while_it_is_the_highest():
    """26 September 2024 is the day of the highest close until an index closes higher; then it is a date and no more."""
    piece = cut("market", "const TOPDAY=", "\n")
    base = "2024-09-26"
    case = lambda record, rows: {"REC": "26 September 2024", "D": {"base": base, "wait": {"record": record}, "breadth": {"market": rows}}}   # noqa: E731
    low, top, higher = ["2024-01-01", 90.0], [base, 100.0], ["2027-02-01", 101.0]
    out = said(piece + ";const out=[TOPDAY,PEAK]", [case(base, [low, top]), case("2027-02-01", [low, top]), case(base, [low, top, higher])])
    assert out == [[True, "26 September 2024, the day of its highest close"], [False, "26 September 2024"], [False, "26 September 2024"]]


# ── Indices ───────────────────────────────────────────────────────────────────

def test_the_words_of_a_band_make_room_for_what_crosses_them():
    """At 1280 px the blue line of the market ran through "Ahead of the market: 41"."""
    piece = cut("indices", "HD=(sub,own)=>", ",big='style=")
    sums = said("const " + re.sub(r"/\*.*?\*/", "", piece) + ";const out=[inWay(t,sub,xs),HD(sub,inWay(t,sub,xs))]", [
        {"s": False, "up": False, "A": 10, "t": "Ahead of the market: 41", "sub": "", "xs": 120}, {"s": False, "up": False, "A": 10, "t": "Ahead of the market: 41", "sub": "", "xs": 600},
        {"s": True, "up": False, "A": 10, "t": "Ahead of the market: 41", "sub": "", "xs": 120}, {"s": False, "up": True, "A": 10, "t": "Ahead of the market: 41", "sub": "", "xs": 120}])
    assert sums == [[True, 40], [False, 8], [False, 26], [False, 40]]


def test_two_momentum_indices_are_ahead_level_or_behind():
    """"one is 0.0 points ahead": a tenth of nothing is level."""
    at = JS["indices"].index("const v=(HELD.sty.Momentum||[])")
    piece = JS["indices"][at:JS["indices"].index("\n", at)].rstrip().removesuffix("},")
    out = said("let SAID='';const put=(k,t)=>{SAID=t};" + piece + ";const out=SAID", [
        {"HELD": {"sty": {"Momentum": [{"vs": [0, 0, a]}, {"vs": [0, 0, b]}]}}} for a, b in ((3.2, -1.4), (3.2, 1.1), (-3.2, -1.1), (.01, -.04), (.01, 2.5), (-2.5, .0))])
    assert out == ["Of the two momentum indices one is 3.2 points ahead of the Nifty Total Market over twelve months, the other 1.4 behind.",
                   "Both momentum indices are ahead of the Nifty Total Market over twelve months, by 3.2 and 1.1 points.",
                   "Both momentum indices are behind the Nifty Total Market over twelve months, by 1.1 and 3.2 points.",
                   "Over twelve months both momentum indices were level with the Nifty Total Market.",
                   "Over twelve months one momentum index was level with the Nifty Total Market, the other 2.5 points ahead.",
                   "Over twelve months one momentum index was level with the Nifty Total Market, the other 2.5 points behind."]


def test_the_five_best_are_ahead_by_a_figure_not_by_a_sign():
    """The reading gave the gain of the five and called it their lead: the lead is the difference, and both its parts stand beside it."""
    piece = cut("indices", "a=r=>r.gain-r.market", ";later") if ";later" in cut("indices", "a=r=>r.gain-r.market", "\n") else cut("indices", "a=r=>r.gain-r.market", "]]})") + "]]})"
    out = said("const MP='',pt=v=>Math.abs(v).toFixed(1),p1=(v,u='')=>(v<0?'\u2212':'+')+Math.abs(v).toFixed(1)+u," + piece + ";const out=tp(r).r.map(x=>x[1]+' '+x[2])",
               [{"r": {"led": 2025, "gain": 28.2, "market": 6.7, "next_year": -5.0, "market_next": -2.0}}])[0]
    assert out == ["21.5 points ahead of the Nifty 500 in 2025 (+28.2% against +6.7%)", "3.0 points behind it the year after (\u22125.0% against \u22122.0%)"]


def test_the_thin_lines_of_a_phone_stand_at_a_round_number_the_bars_reach():
    out = said(cut("indices", "const stepIn=", "\n") + ";const out=stepIn(v)", [{"v": v} for v in (62, 50, 23.9, 9, 1.2, .4)])
    assert out == [50, 50, 20, 5, 1, 0]


def test_the_long_list_of_style_indices_opens_short_everywhere():
    """All 24 on a computer left its words half a screen above the picture."""
    assert "let all24=false" in JS["indices"] and "[0,'A short list']" in JS["indices"]


# ── Sectors ───────────────────────────────────────────────────────────────────

def test_the_keyboard_stays_on_the_button_that_shows_more():
    """`replaceChildren` lifts the pressed button out of the page: the next Tab began at the top of the list."""
    piece = cut("sectors", "const held=document.activeElement===btn", "/* the button was lifted")
    at = piece.index("$('#rows').replaceChildren")
    assert piece.index("held=document.activeElement===btn") < at < piece.index("if(held)btn.focus({preventScroll:true})")


def test_a_year_that_is_not_over_is_named_with_its_question():
    """"not over yet: a year later" read like an answer."""
    piece = cut("sectors", "nm=r=>KN[r.sector]", "};\n") + "}"
    r = {"sector": "x", "day": "2026-03-02", "further": -4.0, "y1": None, "y3": None, "m3": None}
    out = said("const BP='',B='',pcs=v=>v+'%',p1=(v,u='')=>v+u,KN={x:'Realty'},R=[r]," + piece + ";const out=tp(0).r.slice(1).map(q=>q[1]+' '+q[2])", [{"r": r}, {"r": {**r, "y1": 12.5}}])
    assert out == [["A year later: not over yet", "Three years later: not over yet"], ["12.5% a year after that day", "Three years later: not over yet"]]    # since S438: not a year after the lowest


def test_the_rows_of_falls_and_rises_carry_their_counts():
    chart = cut("sectors", "label:`In which of ${nF} falls", "'n')});")
    assert "T(nw+nF*c+4,m+5,r.x,'n')" in chart and "m+5,r.y," in chart


# ── all three ─────────────────────────────────────────────────────────────────

def test_no_table_has_an_empty_head():
    """`<td></td>` or '' at the head of a column is a column nobody can name who listens."""
    heads = re.findall(r"tbl\('[^']*',\[(.{2})", JS["market"])
    assert len(heads) >= 8 and "''" not in heads and "``" not in heads
    for page in ("indices", "sectors"):
        assert "t.setAttribute('aria-label',host.getAttribute('aria-label'))" in JS[page], page


@pytest.mark.parametrize("page", sorted(JS))
def test_less_is_not_minus_and_one_thing_has_one_name(page):
    """"A less B" is the accountant's minus. Price to profit, style indices and the lowest allowed price each go by one name on these pages."""
    words = JS[page] + HTML[page]
    for old in ("bought less sold", "strongest less", "rupee of profit", "Price for a year’s profit", "Price for profit", "clever ind", "times of profit", "lowest price allowed"):
        assert old not in words, (page, old)


def test_the_size_that_led_over_both_times_is_named_once():
    """7 April 2025: "Over 12 months the Nifty 50 led; since 31 December the Nifty 50." """
    piece = cut("market", "const same=fr&&bs", "put('ledYear'").replace("put('ledAnswer',", "const out=[").replace(");", "].join('');")
    sizes = {"SIZEN": {"Nifty 50": "the Nifty 50", "250 micro": "the 250 micro companies"}, "NA": "–"}
    got = said(piece, [{"a": ["Nifty 50"], "bs": ["Nifty 50"], "fr": "31 December", **sizes}, {"a": ["250 micro"], "bs": ["Nifty 50"], "fr": "30 September", **sizes},
                       {"a": ["Nifty 50"], "bs": None, "fr": None, **sizes}])
    assert got == ["By index, over 12 months, and since 31 December too, the Nifty 50 led.", "By index, over 12 months the 250 micro companies led; since 30 September the Nifty 50.", "By index, over 12 months the Nifty 50 led."]


def test_a_day_of_results_that_has_passed_is_not_still_to_come():
    """8 November 2026: "the next results come from 10 October". """
    piece = cut("indices", "put('next',HELD.results", "const s=HELD.season").replace("put('next',", "const out=[").replace("'');", "''].join('');")
    got = said(piece, [{"HELD": {"results": "2026-10-10", "as_of": day}} for day in ("2026-11-08", "2026-09-30")] + [{"HELD": {"results": None, "as_of": "2026-09-30"}}],
               "const longDay=s=>({'2026-10-10':'10 October'})[s];")
    assert got == ["; the next results have come from 10 October on", "; the next results come from 10 October", ""]


def test_the_sizes_of_a_band_fit_the_phone():
    """7 April 2025: all six sizes stood in one band of the Indices map, and the line ran to 562 px on a screen of 390."""
    piece = cut("indices", "const beside=", "part('c-map'").rstrip() + "const out=beside(sub,room);"
    six = "Nifty 50, Nifty 500, Total Market, Midcap 150, Smallcap 250, Microcap 250"
    got = said(piece, [{"SIX": [0] * 6, "sub": six, "room": 345}, {"SIX": [0] * 6, "sub": six, "room": 1100}, {"SIX": [0] * 6, "sub": six[10:], "room": 345}, {"SIX": [0] * 6, "sub": "Nifty 50", "room": 60}])
    assert got[0] == "with all six sizes" and got[1] == "with " + six
    assert got[2] == "with Nifty 500, Total Market, Midcap 150 and 2 more" and got[3] == "with Nifty 50"


def test_a_sector_before_the_word_companies_is_written_as_on_sectors():
    """23 March 2026: "10 of 48 automobiles companies"."""
    piece = cut("market", "const kind=", "/* \"48 auto") + "const out=names.map(kind);"
    got = said(piece, [{"names": ["Automobiles", "Textiles", "Chemicals", "Healthcare", "Metals and mining", "Construction materials"]}], "const low=s=>s.toLowerCase();")
    assert got == [["automobile", "textile", "chemical", "healthcare", "metals and mining", "construction materials"]]
