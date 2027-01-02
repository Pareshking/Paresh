"""S369, the eye check of 2 January 2027, on Indices: what a reader who saw the page for the first time could not find, or read wrongly."""
from __future__ import annotations

import csv
import math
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
    case = {"HELD": {"long": {"from": f}}, "BY": {"t": {"f": "2021-10"}, "m": {"f": "2021-05"}, "a": {"f": "2012"}}, "AGO1": "2026-12-01",
            "SIX": [{"n": "Nifty 50", "k": "a", "lg": [1, 2, 3]}, {"n": "Nifty Total Market", "k": "t", "lg": [1, 2, None]}, {"n": "Microcap 250", "k": "m", "lg": [1, 2, None]}]}
    got = said(piece, [case, {**case, "SIX": case["SIX"][:1]}, {**case, "HELD": {}}], NUM + "const full=d=>d,mthOf=d=>d,theN=n=>'the '+n;")
    assert got == ["1M from 2026-12-01, 3Y from 2024-01-01, 5Y from 2021-12-31 and 10Y from 2016-12-30. A dash: not public yet. The Nifty Total Market began in 2021-10 and the Microcap 250 in 2021-05; "
                   "the exchange’s count back before that is not shown. Each size, year by year",
                   "1M from 2026-12-01, 3Y from 2024-01-01, 5Y from 2021-12-31 and 10Y from 2016-12-30. Each size, year by year", ""]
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
    assert got == [start + "31% more; over a whole year, by the exchange’s count, 10% more (Market).", start + "4% less; over a whole year, by the exchange’s count, 3% less (Market).",
                   start + "the same; over a whole year, by the exchange’s count, the same (Market).", start + "31% more."]


# ── I20: one answer to one question ───────────────────────────────────────────

def test_one_head_for_how_many_were_ahead_and_whether_it_was_luck():
    """"Twelve of 24 did, four of them by too little to tell", "None has led by more than luck could explain", "By price alone 9 of the 24 are ahead": three answers."""
    row = lambda lead, years, need: {"lead_points_a_year": lead, "years": years, "years_needed_to_rule_out_luck": need}  # noqa: E731
    luck, sure, lost = row(5, 8, 15), row(5, 20, 15), row(-2, 8, None)
    got = said(cut("indices", "const sureOnes=", "\npart('c-half'") + "const out=plainOne(I);", [{"I": i} for i in ([luck] * 12 + [lost] * 12, [luck, sure, lost], [sure, sure, lost], [lost, lost], [luck, lost], [sure, lost])], NUM)
    assert got == ["Twelve of 24 were ahead, none by more than luck.", "Two of 3 were ahead, one by more than luck.", "Two of 3 were ahead, all by more than luck.", "None of the 2 did.", "One of 2 was ahead, by no more than luck.",
                   "One of 2 was ahead, by more than luck."]
    assert "too little to tell" not in JS and "byprice" not in JS + HTML and "More than luck could explain" not in JS
