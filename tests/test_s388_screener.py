"""S388: the Screener of the new look: the places are the ranking's own, a reader's own order of months is the engine's, what a share's flags say, how
the browser reads an address. The shares, prices and results are made up here."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.engine.exit_watch import Rules
from src.newlook.figures import screener
from src.newlook.lib import shares, usual_counts

T = pd.Timestamp
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "screener"
JS = (PAGE / "page.js").read_text(encoding="utf-8")
NODE = shutil.which("node")
DAYS = pd.bdate_range(end="2026-12-30", periods=420)


@pytest.fixture(scope="module")
def ranked():
    """Forty shares ranked by the engine; four more, listed three weeks to four months ago, two of them too young for a place."""
    from src.engine import pipeline
    rng = np.random.default_rng(7)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(.0006, .02, (420, 44)), axis=0)), index=DAYS, columns=[f"S{i:02d}" for i in range(44)])
    for s, n in (("S40", 15), ("S41", 30), ("S42", 75), ("S43", 90)):
        px.loc[px.index[:-n], s] = np.nan
    vol = px * 0 + 1e5
    who = pd.DataFrame({"Symbol": px.columns, "Industry": "Services", "Company Name": px.columns, "Indices": "N50"})
    caps = pd.Series(1e11, index=px.columns)
    engine = pipeline.build_engine(px, px, px, px, vol, who, caps)
    of = lambda w: pipeline.rank_with_weights(engine, tuple(v / 100 for v in w), who, caps, px)[1]  # noqa: E731
    return px, of


def test_a_readers_own_order_is_the_engines_own_to_the_last_place(ranked):
    px, of = ranked
    r = of((10, 30, 30, 20, 10))
    young = set(px.columns) - set(r["Symbol"])
    assert young                                                            # they count in the mean of a period they have
    z = screener.by_month(NS(ranking=r, prices=px))
    assert list(z.index) == list(r.sort_values("Rank")["Symbol"])
    for w in ((10, 30, 30, 20, 10), (20, 20, 20, 20, 20), (5, 15, 40, 25, 15), (100, 0, 0, 0, 0)):
        want = of(w).set_index("Symbol")["Rank"]
        have = z.notna() * np.array(w)
        mine = ((z.fillna(0) * np.array(w)).sum(axis=1) / have.sum(axis=1)).rank(ascending=False, method="first")
        assert (mine.astype(int) == want.reindex(mine.index).astype(int)).all(), w


@pytest.mark.skipif(NODE is None, reason="node is not here")
def test_the_browser_puts_them_in_the_same_order(ranked):
    px, of = ranked
    r = of((10, 30, 30, 20, 10))
    z = screener.by_month(NS(ranking=r, prices=px))
    part = [re.search(p, JS, re.M)[0] for p in (r"^const periods=.*$", r"^const ZC=.*\n?", r"^function orderBy.*$")]
    rows = [{"s": s} for s in z.index]
    code = (f"const ROWS={{'~months':{{tm:{json.dumps([[None if v != v else round(v, 6) for v in z[m]] for m in z])}}}}},DATA={{lists:{{tm:{json.dumps([[s] for s in z.index])}}}}},"
            f"L={{k:'tm',rows:{json.dumps(rows)}}};{' '.join(part)};console.log(JSON.stringify([[20,20,20,20,20],[5,15,40,25,15]].map(w=>orderBy(w).map(x=>x[0].s))))")
    got = json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got == [list(of(w).sort_values("Rank")["Symbol"]) for w in ((20,) * 5, (5, 15, 40, 25, 15))]


def test_the_places_are_the_rankings_own(ranked):
    from src.engine.exit_watch import qualified_ranks, with_exit_average
    px, of = ranked
    rules = Rules(buffer_n=10, high_pct=.8, exit_ema=200)
    r = with_exit_average(of((10, 30, 30, 20, 10)), px, 200)
    book = pd.DataFrame({"Symbol": ["S03", "S11"], "Entry Date": [T("2026-10-01")] * 2})
    y = NS(ranking=r, rules=rules, book=book)
    got = {q[0]: q for q in screener.in_order(y)}
    among = qualified_ranks(r, held={"S03", "S11"}, rules=rules)
    assert [q[1] for q in screener.in_order(y)] == list(range(1, len(r) + 1))
    assert {s: q[4] for s, q in got.items() if q[4] is not None} == {s: int(v) for s, v in among.items() if s in got and pd.notna(v)}
    assert {s for s, q in got.items() if q[5]} == {"S03", "S11"} and got["S03"][7] == "2026-10-01"


def test_a_filter_of_a_month_ago_asks_what_the_ranking_asks(ranked):
    """Counted at today's closes, the steps say what the ranking of today says: so a month ago they say what it said then."""
    px, of = ranked
    r = of((10, 30, 30, 20, 10)).set_index("Symbol")
    index = pd.Series(100.0, index=DAYS)
    fit = screener.fitted(px, px * 0 + 6.0, index, DAYS[-1])
    for s in r.index:
        t, o = r.loc[s], fit[s]
        assert ("rulepass" in o) == bool(t["Above 50 EMA"] and t["Near 52W High"]), s
        assert ("traded5" in o) and ("traded10" not in o)
        if pd.notna(t["12M Return"]):
            assert ("ahead12" in o) == (t["12M Return"] > 0), s
    assert fit["S40"] is None                                               # fewer closes than a place needs


def test_the_nearer_of_the_two_price_lines():
    rules = Rules(buffer_n=90, high_pct=.8, exit_ema=200)
    assert screener.lines({"CMP": 90.0, "52W High": 100.0, "% 50 EMA": 5.0, "% 200 EMA": 20.0}, rules) == (11.11, "high")
    assert screener.lines({"CMP": 100.0, "52W High": 100.0, "% 50 EMA": 2.0, "% 200 EMA": 4.0}, rules) == (3.8499, "averages")      # 3.846: not 3.85, which the page would show as 3.9
    assert screener.lines({"CMP": 70.0, "52W High": 100.0, "% 50 EMA": 2.0, "% 200 EMA": 4.0}, rules) == (-14.29, "high")
    assert screener.lines({"CMP": 70.0, "52W High": None}, rules) == (None, None)


def test_new_highs_and_a_share_without_a_year(ranked):
    px, _ = ranked
    p = px[["S00", "S41"]].copy()
    p.iloc[-3, 0] = p["S00"].max() * 1.2
    high, low = shares.new_ones(p)
    days = shares.last_day(high)
    assert days["S00"] == str(DAYS[-3].date()) and days["S41"] is None      # thirty closes have no one-year high
    rising = pd.Series(np.linspace(100, 130, 30), index=DAYS[-30:])
    assert shares.since_first(rising) == "h" and shares.since_first(rising[::-1].set_axis(rising.index)) == "l"


def test_the_quietest_month_and_the_usual_day():
    r = pd.DataFrame({"A": np.r_[np.full(300, 5.0), np.full(20, 1.0), np.full(100, 8.0)], "B": 4.0}, index=DAYS)
    r.loc[DAYS[:-60], "B"] = np.nan
    r.loc[DAYS[-30:-5], "B"] = np.nan                                       # sessions without a trade
    q = shares.quietest(r, DAYS[-1])
    assert q["A"] == (1.0, False) and q["B"] == (0.0, True)
    assert shares.usual_day(r)["A"] == 8.0


def test_the_flags_of_a_share():
    plain = {k: None for k in ("times", "more", "other", "times_why", "times_wo")} | {"one_quarter": False, "loss_without_other": False}
    say = lambda more, **k: shares.flags(plain | more, **({"place_from": 5, "listed": None, "split_off": None, "delivery": False, "full": True} | k))  # noqa: E731
    assert say({}) == []
    assert say({"other": 50}) == [] and say({"other": 51}) == ["51% of the year's profit is other income"]
    assert say({"one_quarter": True, "times": 20.0}) == ["one quarter made over half of the year's profit"] and say({"one_quarter": True}) == []
    assert say({"more": 10.4}) == ["10% more shares in a year"] and say({"times_why": "loss"}) == ["a loss over the last four quarters"]
    assert say({"other": 90}, full=False, place_from=3) == ["place from 3 of 5 periods"]      # the profit of a share outside the 750 is not checked


def test_what_is_usual_comes_from_the_sites_own_past_places():
    assert callable(usual_counts.count) and callable(usual_counts.asked)
    assert not re.search(r"\b(?:55 in 100|41 of (?:the )?61|usually 280)\b", JS)          # no count of the drawing stands in for one


def test_the_page_holds_no_figure_of_the_drawing_and_says_what_is_missing():
    assert "Not here yet" in JS and "DATA.meta" in JS and "STATE" not in JS
    page = json.loads((PAGE / "page.json").read_text(encoding="utf-8"))
    assert page["title"] == "Screener" and page["asks"] == []
    assert not re.search(r"buy now|should buy|recommend", JS, re.I)


def test_a_share_that_left_the_list_is_counted_where_it_is_now():
    """Without it "On the list" shows nine of twenty and nobody says where the others are."""
    y = lambda codes, held: NS(system="x", ranking=pd.DataFrame({"Symbol": codes}), book=pd.DataFrame({"Symbol": held}))  # noqa: E731
    have = {"total_market": y(["A", "B"], ["A"]), "nifty_1000": y(["A", "B", "C"], ["B", "C"]), "smaller_companies": y(["D", "E"], ["D", "C", "Z", "B"])}
    assert screener.moved_away(have) == {"small": {"tm": 1, "n1000": 1, "": 1}}
    assert "+AWAY()+LEFT()" in JS and "M.sold" in JS


# ── what was left of the blind check (2 January 2027, S436) ───────────────────────────────────────────────────────────

def test_an_arrow_in_the_headline_stands_only_where_a_choice_opens():
    """ "All 750⌄ shares⌄, strongest first⌄": three equal arrows did three things, and the one at 750 led to the foot of the page."""
    from tests.test_s388_second_reader import cut, said
    say = ("const S={sort:'place',dir:1,f:{},w:null},C={place:{w:['strongest first','weakest first'],d:1}},nk=String,pl=(n,a,b)=>n===1?a:b,wished=()=>false,phrase=()=>['shares'],M={},"
           "e={classList:{add(){},remove(){}},dataset:{},scrollHeight:0,clientHeight:9},$=()=>e,L={k,N:n},FIT=Array(n);document.title='';\n"
           + cut("screener", "const arrow=t=>", "\nfunction phrase(") + "\n" + cut("screener", "const orderWords=", "\n/* one quiet line under the headline")
           + "\nheadline();const out=e.innerHTML;")
    for h, leads in zip(said(say, [dict(k="tm", n=750), dict(k="small", n=468)]), (["750"], ["468", "smaller companies"])):
        pressed = re.findall(r'<(?:span|em) class="(?:mk )?w"([^>]*)>(.*?)</(?:span|em)>(?=[ ,.]|$|</)', h)
        foot = [re.sub(r"<[^>]*>", "", b) for a, b in pressed if 'data-do="lists"' in a]
        assert foot == leads and not any("wa" in b for a, b in pressed if 'data-do="lists"' in a)
        assert h.count('<i class="wa"></i>') == h.count("data-g=") > 0


def test_the_place_says_of_how_many_on_the_phone_too():
    assert "${UNDER&&k==='place'?`<small class=\"mkw\">of ${nk(L.N)}</small>`:''}" in JS
    assert "a name for its page<span>," in JS and "a row for more" in JS


# ── what the other account's two checkers found (S448, 2 January 2027) ────────

def _rules(rows: list[dict]) -> list[str]:
    from tests.test_s388_second_reader import cut, said
    before = ("const RN={buy:50,keep:200},RULE={high:20,keep:90,near:5},D50='50-day average',D200='200-day average',CHK='',M={need:126},hiP=r=>r.hi,rupee=v=>'₹'+Math.round(v),pc=v=>Math.abs(v).toFixed(1),"
              "bl=r=>(-r.below).toFixed(1),in20=r=>r.below>=-20,under50=r=>r.close<r.e50,pl=(n,a,b)=>n===1?a:b;")
    piece = cut("screener", "function rules(r){", "\nconst ") + "\nconst out=rules(r).replace(/<[^>]*>/g,' ').replace(/ +/g,' ');"
    return said(piece, [dict(r=r) for r in rows], before)


def test_the_average_that_sells_is_the_lower_of_the_two():
    """ITC, 2 January 2027: "Below its 50-day average, 293". The code sells below the 200-day average only what is below the 50-day one as well (src/engine/backtester.py, the keep rule)."""
    itc = dict(close=297.6, e50=293, e200=297, hi=364, below=-18.3, d50=1.6, room=1.6, sitepp=189, held=False)
    got = _rules([itc, dict(itc, e50=305, e200=290)])
    assert "Below both averages, 50 and 200 days: ₹293, the lower one" in got[0] and "Below its 50-day average" not in got[0]
    assert "Below its 200-day average, ₹290" in got[1] and "Below both" not in got[1]


def test_a_part_split_off_is_told_for_the_four_quarters_it_counts():
    """Hindustan Unilever, split off on 5 December 2025: thirteen months ago, and "within the year"."""
    assert "split off within the year" not in JS and JS.count("split off within the last four quarters") == 3
    assert "Not checked here outside the 750: profits, and parts split off." in JS


def test_the_note_of_the_sorted_head_says_the_order_and_no_more():
    """Twelve lines lay over the table just put in order; the same words stand above it."""
    from tests.test_s388_second_reader import cut, said
    piece = cut("screener", "const headNote=", "\n") + "\nconst out=[['times',true],['times',false],['c1',true]].map(([k,a])=>{ABOVE=a;return headNote(k)});"
    before = "let ABOVE;const S={sort:'times',w:null},C={times:{h:'Price to profit',x:()=>'long'},c1:{h:'1M',x:()=>'long too'}},orderWords=()=>'lowest price to profit first';"
    assert said(piece, [{}], before)[0] == ["<b>Price to profit.</b> Now lowest price to profit first. Press again to turn it round. What it counts stands above the table.",
                                            "<b>Price to profit.</b> long", "<b>1M.</b> long too"]
    assert JS.count("headNote(") == 3 and ".h}.</b> ${C[h" not in JS


def test_a_click_on_the_map_leaves_the_map_in_sight():
    """It jumped to the table, which grew from 50 rows to 750."""
    click = JS[JS.index("$('#c-map').addEventListener('click'"):][:330]
    assert "setTimeout(besideDot)" in click and "data-take=" in JS and "if(d.take){take({s:d.take});return}" in JS


def test_a_figure_keeps_to_one_line():
    """"+66." and "6" under it, in the last column of Returns on a phone."""
    css = (PAGE / "page.css").read_text(encoding="utf-8")
    assert ".tb .fg{white-space:nowrap}" in css and "{c12:1.3}[k]||1" in JS
