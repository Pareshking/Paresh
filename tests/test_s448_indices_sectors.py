"""S448, Indices and Sectors: what their sentences say is what the code and the data say (46 finds of 2 January 2027)."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import indices, market, sectors
from tests.test_s388_second_reader import cut, said

PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
JS, HTML = ({p: (PAGES / p / f).read_text(encoding="utf-8") for p in ("indices", "sectors")} for f in ("page.js", "page.html"))
T = pd.Timestamp
WORDS = "const num=n=>['no','one','two','three','four','five','six','seven','eight','nine','ten'][n]??String(n),cap=s=>s[0].toUpperCase()+s.slice(1),and=a=>a.length<2?a.join(''):a.slice(0,-1).join(', ')+' and '+a.at(-1),un=(v,d=1)=>Math.abs(v).toFixed(d)+'%',low=s=>s[0].toLowerCase()+s.slice(1),amp=s=>s;"


# ── figures ───────────────────────────────────────────────────────────────────

def test_dividends_are_what_the_exchanges_own_index_with_them_added(monkeypatch):
    """The yield averaged over a year in which it was counted in three ways said 1.3 points for the Nifty 50; the index with dividends says 1.0."""
    from src.loaders import index_total_return
    days = pd.to_datetime(["2026-01-01", "2026-07-01", "2026-12-31", "2027-01-01"])
    close = pd.DataFrame({"nifty_50": [100, 95, 110, 110.], "nifty_500": [100, 90, 99, 100.]}, index=days)
    monkeypatch.setattr(index_total_return, "read", lambda: pd.DataFrame({"nifty_50": [200, 192, 222, 222.], "nifty_500": [50, 46, None, None]}, index=days))
    assert indices.dividends_added(close, T("2026-01-01"), T("2027-01-01")) == {"Nifty 50": pytest.approx(1.0)}          # the other one ends half a year early: left out
    monkeypatch.setattr(index_total_return, "read", lambda: pd.DataFrame(index=pd.DatetimeIndex([])))
    assert indices.dividends_added(close, T("2026-01-01"), T("2027-01-01")) == {}
    told = said("const P={},put=(k,t)=>{P[k]=t};(" + cut("indices", "()=>{const y=HELD.yields", ",\n /* the first screen */") + ")();const out=P.paid;",
                [{"HELD": {"yields": y}} for y in ({}, {"Nifty 50": 1.0}, {"Nifty 50": 1.0, "Smallcap 250": .6, "Microcap 250": .5}, {"Nifty 50": 1.0, "Smallcap 250": .6, "Microcap 250": .6})])
    assert told == ["dividends are not in them", "in the last twelve months dividends added 1.0 points to the Nifty 50", "in the last twelve months dividends added 1.0 points to the Nifty 50, 0.6 to the Smallcap 250, 0.5 to the Microcap 250",
                    "in the last twelve months dividends added 1.0 points to the Nifty 50, 0.6 to the Smallcap 250 and the Microcap 250"]


def test_the_next_results_are_those_of_a_company_in_the_list(monkeypatch):
    """"The next results come from 6 January": of a company in none of these indices. The first of the 750 was the 7th."""
    from src.engine import results_calendar as rc
    cal = pd.DataFrame([("OUT", T("2027-01-06"), 1, "quarter ended December 31, 2026"), ("IN", T("2027-01-07"), 1, "for the Third quart")], columns=["symbol", "date", "results", "detail"])
    monkeypatch.setattr(rc, "load", lambda: cal)
    ask = lambda who: market.results_ahead(T("2027-01-01"), T("2026-09-30"), who)  # noqa: E731
    assert (ask(None), ask({"IN"}), ask([]), ask(pd.Index(["IN", "OUT"]))) == ("2027-01-06", "2027-01-07", None, "2027-01-06")


def test_a_part_of_the_value_is_that_of_the_day_the_year_began():
    """"Construction lost 9% in 2026; without Larsen & Toubro, 27%": counted with its 61% of that day, and the words beside it said 71%, of today."""
    v = pd.Series({"A": 61., "B": 39., "C": None})
    assert (sectors.part_of(v, "A"), sectors.part_of(v, "C"), sectors.part_of(v[:0], "A")) == (61, None, None)
    assert "b[6]" in JS["sectors"] and "b[1]}% of its value" not in JS["sectors"]


def test_the_weights_of_the_whole_market_are_shown_too():
    source = Path(indices.__file__).read_text(encoding="utf-8")
    assert '("Total Market", MARKET)' in source and "||s.m?['Of ₹100 in it','not here yet'" in JS["indices"]


def test_half_a_year_is_not_a_year_that_was_won():
    """From July on the running year stood as the whole next one: on 1 July 2026 four of 59 cases were judged by half a year."""
    source = Path(sectors.__file__).read_text(encoding="utf-8")
    line = next(r for r in source.splitlines() if r.strip().startswith("whole = day.year - 1"))
    def whole(d):
        box = {"day": T(d), "pd": pd}
        exec(line.strip(), box)                                            # noqa: S102  (one line of the page's own code)
        return box["whole"]
    assert [whole(d) for d in ("2026-07-01", "2026-12-30", "2026-12-31", "2027-01-01")] == [2025, 2025, 2026, 2026]


# ── Sectors: sentences ────────────────────────────────────────────────────────

def test_one_company_is_named_only_when_it_gave_most_of_the_lead():
    """Capital goods was 5.5 points ahead of its middle company and still 4.0 without its largest: not "through one company"."""
    piece = "const gp=" + cut("sectors", "k=>SX(k).big[2]-SX(k).big[4]", ",nB=R.filter(bigger)") + ";const out=alone('k');"
    rows = {"capital goods": [None, 9, 9.1, 7.6, 3.6], "construction": [None, 71, -8.6, -26.8, -28.7], "household": [None, 31, 3.4, -4, -8.9], "behind": [None, 40, -9, -2, 3], "one only": [None, 90, 9, None, 1]}
    assert said(piece, [{"B": b} for b in rows.values()], "const SX=()=>({big:B});") == [False, True, True, False, False]


def test_those_that_share_the_last_place_are_all_named():
    piece = "const P={},put=(k,t)=>{P[k]=t};{const p=k=>V[k]," + cut("sectors", "n=k=>low(SEC[k]),top=", "},\n ()=>{const n=HELD.missing") + "}const out=P.h1;"
    got = said(piece, [{"V": v, "K": list(v)} for v in ({"Healthcare": 19, "Services": 14, "Telecom": -14, "Construction": -18}, {"Healthcare": 19, "Power": 19, "Telecom": -18, "Construction": -18}, {"Healthcare": 3, "Power": 3})],
               WORDS + "const SEC=new Proxy({},{get:(o,k)=>k});")
    assert got == ["Over six months healthcare led, then services. Construction came last.", "Over six months healthcare and power led. Telecom and construction came last.", "Over six months healthcare and power led."]


def test_a_month_that_ends_before_a_holiday_is_over():
    """31 March 2026 was a holiday: on the 30th the month was over, and the page would have said "March so far"."""
    piece = cut("sectors", "nextDay=(()=>", ";\n/* a part of a hundred")
    got = said("const " + piece + ";const out=[nextDay,MONTHEND,YEAREND];", [{"NOW": n, "HELD": {"shut": s}} for n, s in (("2026-03-30", ["2026-03-31"]), ("2026-03-30", []), ("2026-12-31", []), ("2027-01-01", []))],
               "const dt=s=>new Date(s+'T00:00:00Z'),iso=d=>d.toISOString().slice(0,10);")
    assert got == [["2026-04-01", True, False], ["2026-03-31", False, False], ["2027-01-01", True, True], ["2027-01-04", False, False]]


def test_percent_is_called_percent_when_the_market_falls():
    """A loss of 6.1% was told as "lost 6.1 points" of an index that stands at 13,299."""
    js = JS["sectors"]
    assert "`lost ${pl(L[0])}%`" in js and "${pl(pts)} of ${pl(L[0])}%, with" in js and "one point is one percent of the index" in js and "lost ${pl(L[0])} points" not in js


def test_an_index_that_is_late_is_not_called_missing():
    piece = cut("sectors", "const ixWords=", "const a=ix[5]") + "return''};const out=ixWords({},null,0,'sector',k);"
    held = {"ix": {"a": [0] * 11}, "ix_known": ["Metals"]}
    assert said(piece, [{"HELD": held, "k": "Metals"}, {"HELD": held, "k": "Textiles"}]) == ["The exchange’s index of these companies is not here yet.", "The exchange keeps no index of just these companies, so there is nothing to set beside them."]


def test_finance_says_which_of_its_companies_stand_as_reported():
    piece = cut("sectors", "const priced=(o,k)=>", "function openRow(") + "const out=priced({pe:[17.2,15,20,117,0]},k)[0];"
    bank, other = said(piece, [{"k": "Financial Services"}, {"k": "Power"}])
    assert bank == "Price to profit, as filed" and other == "Price to profit, without other income"
    assert HTML["sectors"].count("banks, lenders, insurers and holding companies as reported") == 2 and "banks and lenders as reported" not in HTML["sectors"]


def test_a_fall_that_came_with_the_market_is_not_called_alone():
    """Technology lost 38.5 of its 44% in two falls of the whole market; it only did not come back with it."""
    piece = cut("sectors", "const alone=top=>", "\npart('c-held'") + "const out=alone([{n:'IT'}]);"
    row = [-44, "2024-12-13", "2026-07-01", -1.2]
    got = said(piece, [{"HELD": {"alone": {"IT": r}}} for r in (row, [*row[:3], 3.4], [*row[:3], .2], [*row[:3], -9])], WORDS + "const ixn=n=>'Technology',MON=['January','February','March','April','May','June','July','August','September','October','November','December'],longDay=s=>s;")
    assert got == [f" Technology fell 44% from December 2024 to July 2026 and did not come back with the market: the Nifty 500 ended {e}." for e in ("1% lower", "3% higher", "where it began")] + [""]


# ── Indices: sentences ────────────────────────────────────────────────────────

def test_the_large_are_counted_not_excepted():
    """"Not so for the large": it was so for them too, in seven of the same ten years."""
    piece = "const at={},$=k=>at[k]??={},part=(k,f)=>f();" + cut("indices", "part('habit',", "\npart('left',") + ";const out=at['#habit'].textContent;"
    rows = lambda *d: [[2017 + i, 0, v, 50] for i, v in enumerate(d)]  # noqa: E731
    got = said(piece, [{"HELD": {"hab": {"small": rows(*[-10] * 10), "large": rows(*large)}}} for large in ([-2] * 7 + [1, 2, 3], [1] * 10, [-1] + [2] * 9)], WORDS + "const YEAR='2027',YEAREND=false;")
    start = "In each of the last ten years, the middle share of the Smallcap 250 did worse than the index, usually by 10 points. For the Nifty 50 it was "
    assert got == [start + w for w in ("seven of ten, usually by 2 points.", "none of ten.", "one of ten.")]


def test_an_estimate_of_the_dividends_is_named_where_one_is_left():
    """The Value 50 stood at 22.4% a year with dividends from its yield; the exchange's own level says 19.6% (S461). No lead hangs on an estimate now;
    where the exchange gives no level, the page names the index and how far the estimate has been off."""
    js = JS["indices"]
    assert "UNSURE" not in js and "says nothing. " not in js
    piece = "const P={},put=(k,t)=>{P[k]=t},BY={},nm=s=>s,sureOnes=()=>[];(" + cut("indices", "()=>{const I=HELD.clever;if(!I.length)return;const past", ",\n ()=>{const all=Object.entries(HELD.cal)") + ")();const out=P.young1;"
    own = lambda *e: [{"key": n, "index": n, "lead_points_a_year": 1, "ahead_by_price": True, "estimated": n in e} for n in ("A", "B", "C", "D", "E")]  # noqa: E731
    got = said(piece, [{"HELD": {"clever": own(*e), "waits": {}}} for e in ("", "B", "ABCD")], WORDS)
    start, end = "Style indices with at least five years of public life. Dividends are as the exchange itself counts them. ", ": there they are our estimate from the published yield, which has been up to three points a year too high. "
    assert got == [start, start + "Not so for B" + end, start + "Not so for 4 of them" + end]


def test_what_was_typed_or_half_true_on_indices_is_gone():
    js, html = JS["indices"], HTML["indices"]
    for gone in ("had fallen", "Strong blue: a record", "The six sizes are ringed", "By days the Nifty 500 fell", "changed once before", "is sure to within", "its profit jumped by", "Banks, lenders and insurers are left out"):
        assert gone not in js, gone
    for gone in ("insurers without other income", "not the Nifty 500, by week", "jumped by a quarter", ": smaller companies fall further", "(since March 2025)"):
        assert gone not in html, gone
    assert "Banks, other lenders, insurers and holding companies as reported." in html and "futures, arbitrage, dividend points" in html


def test_a_high_of_last_year_says_its_year():
    day = "const MON=['Jan'],day=(s,o)=>+s.slice(8)+' Jan'+(o.y?' '+s.slice(0,4):'');"
    assert said("const " + cut("indices", "dayY=s=>", ",mthOf=") + ";const out=dayY(d);", [{"d": "2026-01-02"}, {"d": "2027-01-02"}], day + "const YEAR='2027';") == ["2 Jan 2026", "2 Jan"]
