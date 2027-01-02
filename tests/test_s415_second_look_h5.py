"""S415, second look: what the reader's own test on Backtest said otherwise than the engine behind it, and its way back."""
from __future__ import annotations

import copy
import inspect
import json
import re

import pytest

from src.engine.owntest import panel
from src.engine.owntest import settings as st
from src.engine.owntest.changes import CHANGES
from tests.test_s388_backtest_page import SCRIPT, WHOLE, own_words


@pytest.fixture
def whole() -> dict:
    return copy.deepcopy(WHOLE)


def piece(first: str, last: str) -> str:
    at = SCRIPT.index(first)
    return SCRIPT[at:SCRIPT.index(last, at)]


def mixes(ask: list[dict]) -> str:
    return json.dumps([{"set": None, "ch": c} for c in ask])


# ── the list of changes and the own test speak of the same test ───────────────

def test_a_change_of_our_list_is_the_same_mix_in_the_readers_own_test(whole):
    """Parts by calmness were counted with up to 10% in a share; the setting alone keeps 5%, where nothing changes, and stood beside the verdict of the other."""
    page = own_words(whole, "Object.entries(TESTED).map(([k, n]) => [n, k])")
    wrong = {n: (k, CHANGES[n]) for n, k in page if sorted(k.split(";")) != sorted(CHANGES[n].split(";"))}
    assert not wrong and len(page) > 100
    alone, both = own_words(whole, mixes([{"parts": "calm"}, {"parts": "calm", "maxshare": "10"}]) + ".map(d => solve(d).try ?? null)")
    assert alone is None and both == "size: by inverse volatility"
    assert st.make({"parts": "calm"}, "live").rules.share_cap == .05 and st.make({"parts": "calm", "maxshare": "10"}, "live").rules.share_cap == .1
    said = own_words(whole, "found(SB.parts, opt(SB.parts, 'calm'))[0]", piece("const words1=t=>", "const inp="))
    assert said.startswith("With up to 10% in one share: ")


# ── two saved tests side by side ──────────────────────────────────────────────

def figures(y: float) -> dict:
    return {"y": y, "t": y - 4, "fall": {"pct": -30.0}, "l": 3, "ah": [5, 7], "tr": 50, "me": [1, 2], "cash": 0, "ix": {"y": 13.3, "t": 12.0, "fall": {"pct": -38.3}, "l": 2.4, "me": [1, 2]}}


def test_two_tests_side_by_side_have_their_own_figures_or_say_that_they_were_not_run(whole):
    """Two ticked tests showed dashes without a word, also after both had run; and a ready set over fewer months had other figures than in its own result."""
    more = ("const esc = t => t, unpack = r => ({d: {set: null, ch: JSON.parse(r)}}); let BOX = {t: []};" + re.search(r"^const lk=.*$", SCRIPT, flags=re.M)[0] + "\n" + piece("const ABS=NA", "/* the growth of one lakh")
            + piece("/* two saved tests, over the months", "/* the next of the two"))
    ran = f"""(() => {{const out = [], two = (...r) => {{BOX.t = r.map((x, i) => ({{n: 'ab'[i], r: x}})); ST.cmp = [0, 1]; return cmpTable()}};
      out.push(two('{{"shares":"10"}}', '{{"place":"180"}}'));
      hold({{set: null, ch: {{shares: '10'}}}}, {{yours: {json.dumps(figures(21.1))}, live: null}}); out.push(two('{{"shares":"10"}}', '{{"place":"180"}}'));
      hold({{set: null, ch: {{place: '180'}}}}, {{yours: {json.dumps(figures(25.2))}, live: null}}); out.push(two('{{"shares":"10"}}', '{{"place":"180"}}'));
      out.push(two('{{"from":"246"}}', '{{"shares":"10"}}')); out.push(two('{{}}', '{{"cost":"0.3"}}')); return out}})()"""
    none, one, both, cut, live = own_words(whole, ran, more)
    assert "“a” and “b” have no figures here yet for July 1999 to" in none and "Run both" in none and "<table" not in none
    assert "“b” has no figures here yet" in one and "Run it" in one and "<table" not in one
    assert "21.1%" in both and "25.2%" in both and "no figures here" not in both
    assert "“a” and “b” have no figures here yet for January 2020 to" in cut          # never cut out of the whole time: a test that begins then buys other shares
    assert "<table" in live


# ── what an average line is ───────────────────────────────────────────────────

def test_the_average_line_is_told_as_the_engine_counts_it(whole):
    assert "ewm(" in inspect.getsource(panel) and "rolling(50)" not in inspect.getsource(panel)
    said = own_words(whole, "SB.buyavg.w")
    assert "recent days count more" in said and "mean of its last closes" not in SCRIPT


# ── another list brings another number of shares ──────────────────────────────

def test_the_number_of_shares_another_list_brings_is_told_as_a_change(whole):
    for s in whole["own"]["sets"]:                  # a year later: the Nifty 1000 has its twelve months and is a choice like the others (S453)
        s["me"] = s["me"] + s["me"][-1:] * 12
    got = own_words(whole, mixes([{"list": k} for k in st.LISTS if k != "n500"]) + ".map(d => [d.ch.list, chipsOf(d).map(c => c[1]), notes(d, null).join(' '), opt(SB.list, d.ch.list)[3]])")
    assert len(got) == len(st.LISTS) - 1
    for k, chips, notes, option in got:
        n = st.make({"list": k}, "live").rules.shares
        if k in ("n750", "n1000"):         # these keep the twenty of the portfolio (S447); the page names the number to the server
            assert chips[1:] == [] and "held, not" not in notes and ", with 20 shares." in option
            continue
        assert n != 20 and chips[1:] == [f"{n} held, not 20"] and f"<b>{n} shares are held, not 20:</b>" in notes and f", with {n} shares." in option, k
    chips = own_words(whole, mixes([{"list": "n750", "shares": "20"}, {"list": "n750", "shares": "25"}, {"shares": "25"}, {}]) + ".map(d => chipsOf(d).map(c => c[1]))")
    assert [len(c) for c in chips] == [1, 2, 1, 0] and chips[1][1] == "25 shares"


# ── one is no plural ──────────────────────────────────────────────────────────

def test_one_is_said_as_one(whole):
    ask = [{"shares": "1"}, {"sector": "s1"}, {"review": "d1"}, {"skip": "1"}, {"nogain": "1"}, {"hold": "1"}, {"wait": "1"}, {"buybacks": "1"}, {"sectors": "1"}, {"rise": "5-1"}]
    chips = own_words(whole, mixes(ask) + ".map(d => chipsOf(d)[0][1])")
    assert not [c for c in chips if re.search(r"\b(1|one) (shares|months|days|times|strongest|trading days)\b", c)], chips
    assert own_words(whole, mixes([{"shares": "7"}, {"rise": "5-4"}]) + ".map(d => chipsOf(d)[0][1])") == ["7 shares", "up at least 5% in four months"]


# ── the head of a verdict ─────────────────────────────────────────────────────

def test_the_head_says_when_both_parts_point_one_way_and_one_clearly(whole):
    """"Cannot tell." stood over the calmest 20: ten points a year behind in both parts."""
    f = lambda lb, ob, ls, os: dict(lb=lb, ob=ob, ls=ls, os=os, v="cannot tell")
    heads = own_words(whole, json.dumps([f(-10.6, 14, -10.2, 0), f(1.2, 93, .6, 82), f(-5.9, 20, -2.4, 24), f(-.4, 41, 1.6, 97), f(-2.1, 11, -2.7, 0)]) + ".map(f => verdict(f)[0])")
    assert heads == [f"Cannot tell whether it is better: {s}." for s in ("behind before 2010 and since", "a little ahead before 2010 and since", "behind before 2010 and since", "behind before 2010, ahead since", "behind before 2010 and since")]


# ── Back, from the sheet ──────────────────────────────────────────────────────

WAY = """
const E = [{state: {newlook: 1}, url: ''}]; let at = 0, scrollY = 700; const pops = [], ends = [];
const location = {get search() {return E[at].url}, get href() {return E[at].url}};
const history = {get state() {return E[at].state}, replaceState(s, t, u) {E[at] = {state: s, url: u || E[at].url}}, pushState(s, t, u) {E.splice(++at, 9, {state: s, url: u})}, back() {go(-1)}};
const go = n => {at += n; if (at < 0) return; pops.forEach(f => f())}, addEventListener = (t, f) => pops.push(f);
const SH = {open: false, addEventListener: (t, f) => ends.push(f), close() {if (SH.open) {SH.open = false; ends.forEach(f => f())}}};
let AT = ''; const addr = r => {AT = r; E[at].url = r ? '?test=' + r : ''}, sheet = (kind, step = true) => {if (step) stepIn(); SH.open = true}; ST.view = 'res';
"""


def test_back_closes_the_sheet_and_stays_on_the_page(whole):
    ran = "(() => {" + WAY + piece("/* Back closes the sheet", "/* the page's own buttons lead here") + """
      const out = [], see = () => out.push([at, SH.open, location.search]);
      sheet('all'); see(); go(-1); see(); go(1); see(); SH.close(); see();           /* opened, Back, Forward, the cross */
      sheet('all'); addr('1~shares_25'); go(-1); see(); return [out, E.length, E.map(e => e.state.key), E[0].state.y]})()"""
    out, n, keys, y = own_words(whole, ran)
    assert out == [[1, True, ""], [0, False, ""], [1, True, ""], [0, False, ""], [0, False, "?test=1~shares_25"]]
    assert n == 2 and keys == ["page", "sheet"] and y == 700                         # one step more, and never a second
    start = SCRIPT[SCRIPT.index("{const q=new URLSearchParams(location.search),t=q.get('test')"):]
    assert "sheet('link',false)" in start and "sheet(ST.note?'link':'mine',false)" in start      # an address that opens the test makes no step: Back leaves as before


# ── a search without a hit ────────────────────────────────────────────────────

def test_a_search_of_the_changes_without_a_hit_says_so(whole):
    tab = SCRIPT[SCRIPT.index("const tab=q=>"):SCRIPT.index("tab('');sideways(")]
    none, stop, sector, every = own_words(whole, "(() => {const K = D.chg;" + tab + "return ['zzz', 'stop', 'sector', ''].map(q => {tab(q); return said['#t-tries']})})()")
    assert "No change by that word." in none and "<th" not in none
    assert all("<th scope=\"row\">" in s and "No change by that word" not in s for s in (stop, sector, every))      # the two words it proposes do find something


# ── a choice no file can serve ────────────────────────────────────────────────

def test_a_price_no_file_gives_cannot_be_chosen_to_no_effect(whole, monkeypatch):
    """"The next day's open" stood among the choices, and a reader waited for a run that cannot be made: no file of opening prices reached the
    site (S425). Said at the choice and before the run as long as there is none; with the file both sentences go."""
    from src.newlook.figures import backtest
    ask = "[SB.fill.w, ..." + mixes([{"fill": "open"}, {"fill": "next"}]) + ".map(d => bads(d).map(b => b[1]).join(' '))]"
    said, no = own_words(whole, ask), "The next day’s open cannot be tested: no file of opening prices is held."
    assert no in said[0] and no in said[1] and said[2] == ""
    make = backtest.make
    monkeypatch.setattr(backtest, "make", lambda w: make(w, opens=True))
    assert own_words(whole, ask) == ["Ranked on the evening before.", "", ""]
