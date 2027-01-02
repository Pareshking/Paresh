"""S415: what the two blind audits of 1 January 2027 found wrong on Backtest, and what holds it right."""
from __future__ import annotations

import copy
import json
import re

import pandas as pd
import pytest

from src.engine.owntest import settings as st
from src.newlook.figures import backtest
from src.newlook.lib import names
from tests.test_s388_backtest_page import HTML, ROOT, SCRIPT, WHOLE, own_words, sentences

WORDS = re.sub(r"/\*.*?\*/", "", SCRIPT, flags=re.S)        # the script without its remarks


@pytest.fixture
def whole() -> dict:
    return copy.deepcopy(WHOLE)


def piece(first: str, last: str) -> str:
    at = SCRIPT.index(first)
    return SCRIPT[at:SCRIPT.index(last, at)]


# ── the rule of today tested on old prices is never called live ───────────────

def test_no_word_of_the_readers_own_test_calls_past_sums_live(whole):
    sheet = WORDS[WORDS.index("const TODAY="):]
    assert not re.search(r"[Tt]he live rules|Live rules</|Back to live", sheet)
    assert "Today’s rule<small>on past prices</small></th>" in sheet and "Back to today’s rule" in sheet
    title, why = own_words(whole, "headline({kind: 'live', full: true})")
    assert title == "Today’s rule" and "tested on past prices" in why
    assert own_words(whole, "nameOf({set: null, ch: {}})") == "Today’s rule"


# ── the last month's end is ranked and not traded ─────────────────────────────

def test_the_last_months_end_is_told_as_not_traded(whole):
    """Cupid stood 38% under its high and "still held": the test makes no orders at its last month's end, and its list is the one before."""
    assert whole["ord"][-1][:2] == [whole["months"][-1][0], 0] and sorted(x[0] for x in whole["lists"][-1][2]) == sorted(x[0] for x in whole["lists"][-2][2])
    said = sentences(whole)
    before, last = (f"{pd.Period(m[0], 'M'):%B %Y}" for m in whole["months"][-2:])
    assert f"At the end of {before}. The end of {last} is not traded in this test, so its shares are those of {before}" in said["tail"]
    whole["ord"][-1][1:4] = [5, 2, 3]                        # a file whose last month's end is traded says nothing
    assert "tail" not in sentences(whole) or not sentences(whole)["tail"]


# ── the size of the lead, and the Dashboard's years ───────────────────────────

def test_the_lead_that_takes_65_years_has_its_size():
    words = re.sub(r"<[^>]+>", "", HTML)
    assert "about 5 points a year before tax, takes about 65 years to stand clear of luck in 8 of 10 cases. The Dashboard names fewer years" in words
    assert "A lead of this size" not in words
    assert words.count("a little under half of the past lead stays") == 2        # beside the odds, and beside the three lines


# ── numbers of the reader's own ───────────────────────────────────────────────

def told(whole: dict, mixes: list[dict]) -> list[list]:
    return own_words(whole, json.dumps([{"set": None, "ch": c} for c in mixes]) + ".map(d => [bads(d).map(b => b[1]), chipsOf(d).map(c => c[1]), shown(SB[Object.keys(d.ch)[0]], d)])")


def test_half_a_share_and_no_number_at_all_cannot_run(whole):
    for v, chip in (("x", "How many shares: no number yet"), ("2.5", "2.5 shares")):
        why, chips, _ = told(whole, [{"shares": v}])[0]
        assert why == ["“How many shares” needs a whole number from 1 to 200."] and chips == [chip], v
    assert told(whole, [{"shares": "x"}])[0][2] == "no number yet"
    assert not any(why for why, *_ in told(whole, [{"shares": "7"}, {"keephigh": "12.5"}, {"sector": "33.5"}, {"rise": "5.5-4"}]))      # a part of 100 may have a half
    with pytest.raises(st.CannotRun, match="whole number from 1 to 200"):
        st.read("1~shares_2.5")
    with pytest.raises(st.CannotRun, match="whole numbers"):
        st.read("1~rise_5-4.5")


def test_the_page_and_the_engine_count_the_same_things_in_whole_numbers(whole):
    page = own_words(whole, "SX.flatMap(s => (s.own||[]).filter(o => !o.w5).flatMap(o => o.two ? [0, 1].filter(j => whole(o, j)).map(j => [s.id, j]) : whole(o) ? [[s.id, o.p]] : []))")
    assert {tuple(x) for x in page} == st.WHOLE | {(k, j) for k, two in st.WHOLE_OF_TWO.items() for j in two}


# ── the third rule that sells, and the fourth ─────────────────────────────────

def test_the_average_a_share_is_sold_below_is_told_whole(whole):
    say = own_words(whole, "[{}, {buyavg: '100'}, {buyavg: 'off'}, {keepavg: '50'}].map(ch => shown(SB.keepavg, {set: null, ch}))")
    assert say == ["both averages, of 200 and 50 days", "both averages, of 200 and 100 days", "not for an average: no average is asked for buying", "50-day average"]
    assert "<li>no longer in the Nifty 500</li>" in SCRIPT


# ── a finished test outlives a reload; a double press starts it once ──────────

def test_the_last_test_is_kept_for_the_tab(whole):
    got = {"yours": {"y": 15.2, "t": 12.3, "fall": {"pct": -72.0}, "l": 49, "ah": [13, 27], "tr": 15, "me": [1, 2], "cash": 0, "ix": {"y": 13.1, "t": 12.5, "fall": {"pct": -68.0}, "l": 29, "me": [1, 2]}}, "live": None}
    stubs = ("const SHELF = {}, shelf = {getItem: k => SHELF[k] ?? null, setItem: (k, v) => {SHELF[k] = v}}, localStorage = shelf, sessionStorage = shelf, history = {}; let WHERE = ''; const location = {get search() {return WHERE}, pathname: '/backtest', hash: '', href: ''};")
    more = stubs + piece("/* ============ 3. KEPT IN THIS BROWSER", "/* ============ 4. THE SHEET")
    ran = f"""(() => {{const out = []; const fresh = () => {{ST.d = {{set: null, ch: {{}}}}; ST.done = ST.run = ST.note = null}};
      const d = {{set: null, ch: {{shares: '3'}}}}; ST.d = d; ST.done = {{d, R: solve(d, {json.dumps(got)}), nth: 1}}; TAB.set();
      fresh(); WHERE = '?test=1~shares_3'; out.push(TAB.back(), pack(ST.d), ST.done.R.you.y, ST.done.nth);
      fresh(); WHERE = '?test=1~shares_9'; out.push(TAB.back(), ST.done);
      fresh(); WHERE = ''; ST.d = {{set: null, ch: {{shares: '7'}}}}; ST.run = {{}}; TAB.set(); fresh(); out.push(TAB.back(), pack(ST.d), ST.note.h);
      return out}})()"""
    assert own_words(whole, ran, more) == [True, "1~shares_3", 15.2, 1, False, None, True, "1~shares_7", "The test was cut off when you left the page."]


def test_the_second_press_of_a_double_one_does_not_stop_the_test():
    assert re.search(r"a==='stop'\)\{if\(ST\.run&&performance\.now\(\)-ST\.run\.at<\d+\)return;", WORDS) and "at:performance.now()" in WORDS


def test_none_and_one_that_waited_are_said_in_words(whole):
    ask = "[[1,0],[0,1],[11,2]].map(([sales, purchases]) => after({got: {yours: {waits: {known: true, sales, purchases}, n: 20, few: 20, days: 60, won: 47}}}))"
    one, two, three = own_words(whole, ask, piece("function after(R)", "function ownResult()"))
    assert "One sale and no purchase waited" in one and "No sale and one purchase waited" in two and "Eleven sales and two purchases waited" in three


# ── words and names ───────────────────────────────────────────────────────────

def test_the_falls_of_the_index_are_named_as_picked_with_their_size(whole):
    said = sentences(whole)
    assert said["own-t"] == "The rule fell by 20% or more eleven times. And when the index fell?"
    assert said["guide37"].startswith("We picked these nine; the index had others of 10% and more.")


def test_no_reader_is_told_of_a_page_he_never_saw(whole):
    assert not [t for t in sentences(whole).values() if "Our page until" in t or "Until December it did not" in t]
    assert "page until December" not in HTML
    assert f"{whole['J']['fresh'][1]:.1f}% begun anew at the end of 2009" in sentences(whole)["fresh"] and "gave 24.4 and 24.6%" in sentences(whole)["fresh"]


def test_a_listed_share_has_the_name_of_the_other_pages(whole):
    told = dict(zip(WHOLE["codes"], backtest._named(whole)["names"]))
    assert (told["TITAN"], told["GAIL"], told["FEDERALBNK"], told["DRREDDY"], told["KPRMILL"]) == ("Titan Company", "GAIL (India)", "Federal Bank", "Dr. Reddy’s Laboratories", "K.P.R. Mill")
    assert told["BAJAJTEMPO"] == "Bajaj Tempo"               # gone: the name it had then
    made = backtest.make(whole)
    assert {c[1] for c in made["DATA"]["case"]} <= set(told.values())


def test_the_shares_with_another_sector_elsewhere_are_counted(whole, monkeypatch):
    from src.loaders import nse_classification
    code = {c: i for i, c in enumerate(whole["codes"])}
    at = {i: b[12] for b in sorted(whole["buys"], key=lambda b: b[1]) for i in [b[0]]}
    a, b = code["UNITECH"], code["TITAN"]
    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda: {"UNITECH": "Realty", "TITAN": at[b]})
    assert backtest.sectors_elsewhere(whole) == {"n": 1, "of": 2, "one": [whole["names"][a], names.sector(at[a]), "Property"]}
    assert "Of the 2 shares it held that our other pages know too, 1 stands in another sector there, such as Unitech: Construction in this test, Property there." in sentences(whole)["sec-other"]
    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda: {"TITAN": at[b]})
    assert backtest.sectors_elsewhere(whole) is None and not sentences(whole).get("sec-other")


# ── the pictures ──────────────────────────────────────────────────────────────

def test_a_picture_is_read_by_keyboard_from_where_its_line_says():
    assert "startAt(host,o.from??o.n-1)" in SCRIPT and "from:S.findIndex(r=>r[0]===st.lw[0])" in SCRIPT
    for figure in ("c-buys", "c-near", "c-five"):
        assert f"startAt($('#{figure}')," in SCRIPT, figure


def test_the_rule_is_plain_orange_on_every_screen():
    """No stripe and no dashes: they stood for "worked out", which no page says any more (S453)."""
    css = (ROOT / "static/newlook/pages/backtest/page.css").read_text(encoding="utf-8")
    for gone in ("stripe", "striped", "'str'", "'dash'", 'url(#dash)', "dashed:"):
        assert gone not in SCRIPT and gone not in css and gone not in HTML, gone
    assert "gold(q):" in piece("function grow(", "const counts=")


def test_on_the_phone_no_word_of_an_axis_lies_on_the_marks():
    """The words of the axis of the falls, the years, the starts, the orders, the purchases and the twelve months stand beside the drawing: none has the pale rim of a word that lies on it."""
    for first, last in (("const fallPic=", "const N=(d,v,t"), ("const yearsPic=", "Yr.forEach((y,i)=>{const b="), ("function theStart()", "const a=[],b=[]"), ("tf('#c-ord'", "const L=(k,o,col"),
                        ("const rollPic=", "return{h:246"), ("function theBuys()", "const ten=n-")):
        assert "hal(" not in piece(first, last), first
