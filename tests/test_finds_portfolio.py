"""What two readers found on Portfolio on 2 January 2027 by pressing everything: the lists other than Total Market rested on their oldest month and lacked three
figures on their card, what was opened under a picture was shut after a look at another list, and the head of the wide table moved when one sorted by it."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.figures import portfolio
from tests.test_s388_second_reader import PAGES, cut, said

PAGE = (PAGES / "portfolio/page.js").read_text(encoding="utf-8")
CSS = (PAGES / "portfolio/page.css").read_text(encoding="utf-8")
DAYS = pd.to_datetime(["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"])
ROW = ("const NA='-',FIRSTDAY=CASE.first||false,DAY1='the first day',pc=v=>v==null?NA:(v>0?'+':'')+v.toFixed(1)+'%',flat=v=>Math.abs(v).toFixed(1),MN=s=>s.slice(5,7),DY=d=>d,longDay=d=>d,END='2027-01-04';")


def a_list(*worth: float) -> NS:
    return NS(as_of=DAYS[len(worth) - 1], series=NS(equity=pd.Series(worth, index=DAYS[:len(worth)], dtype=float)))


def test_where_a_younger_list_stands_is_counted_from_its_own_days():
    index = pd.Series([50, 51, 50.49, 50.49], index=DAYS)
    got = portfolio.standing(a_list(99.85, 110, 104.5, 99), index, DAYS[0])
    assert got["last"][0] == "2026-11-05" and got["last"][1:] == pytest.approx([(99 / 104.5 - 1) * 100, 0], abs=1e-3) and got["high"] == ["2026-11-03", -10]
    assert portfolio.standing(a_list(99.85), index, DAYS[0]) == {"last": None, "high": ["2026-11-02", 0]}            # bought at today's close: no day has gone by
    late = portfolio.standing(a_list(100, 101), index[:1], DAYS[0])                                                 # the index has no close of the day yet
    assert late["last"] == ["2026-11-03", 1, None]


def test_the_card_of_every_list_has_the_same_three_figures():
    piece = cut("portfolio", "const nowRow=", "const now3=") + ";const out=nowRow(L,m,h).replace(/<\\/div>/g,'; ').replace(/<[^>]+>/g,' ').replace(/ +/g,' ').trim();"
    got = said(piece, [dict(L=["2027-01-04", -.5, None], m=["2027-01", "running", 1.2, -.4], h=["2026-12-09", -7.9]), dict(L=None, m=["2026-12", "live", 1.2, -.4], h=["2026-12-31", 0]),
                       dict(first=True, L=["2027-01-04", -.5, -.1], m=["2027-01", "running", -.5, -.1], h=["2026-12-09", -7.9])], ROW)
    assert got == ["2027-01-04 -0.5% market - ; 01 so far +1.2% market -0.4% ; Below its high 7.9% the high: 2026-12-09 ;", "2027-01-04 - ; 12 +1.2% market -0.4% ; At its high 0.0% ;",
                   "the first day -0.5% market -0.1% ; Below its high 7.9% the high: 2026-12-09 ;"]          # the day and the month are one: once (S436)
    assert "${y.high&&run?nowRow(y.last,run,y.high,INDEXED(id,y)?'index':'market'):''}</article>" in PAGE and "Every trade, and the files to check them with, are shown there alone too." in PAGE


def test_the_younger_lists_rest_on_their_newest_month():
    assert "home:YM.length-1,label:'The live months: '" in PAGE and "from('c-'+L,YM.length-1)" in PAGE and "home:0," not in PAGE


def test_a_list_is_drawn_once_and_again_on_another_kind_of_screen():
    """A fresh drawing shuts what the reader had opened."""
    piece = cut("portfolio", "const DRAWN=", "\nconst choose=") + ";let n=0;const out=[];for(const[k,p]of go){phone.matches=p;drawOnce(k,()=>n++);out.push(n)}"
    assert said(piece, [dict(go=[["tm", True], ["small", True], ["tm", True], ["small", True], ["tm", False], ["small", False], ["tm", False]])], "const phone={};") == [[1, 2, 2, 2, 3, 4, 4]]
    assert "choose(show)" in PAGE and "choose(render)" not in PAGE and "{fold();show()}" in PAGE


def test_the_head_that_sorts_has_its_room_from_the_start():
    assert 'data-t="${c[0]}"><span>${c[0]}</span></button>' in PAGE
    assert ".sort::before{content:attr(data-t);font-weight:var(--w-strong);visibility:hidden}" in CSS and ".sort>span,.sort::before{grid-area:1/1}" in CSS


# ── sentences that were right when they were written ──────────────────────────

def test_no_count_and_no_day_of_the_drawing_is_left_in_the_words():
    for old in ("'One month cannot tell", "close together: no pattern", "may pass 40%", "taxed at 20%", "beat all 2,000", "of 2,000 random", "most of these companies are smaller still", "not counted here yet",
                "stands a little lower here", "The deepest was mostly its own", ">See the 20<", "'Read the 20 shares", "a full column 40%"):
        assert old not in PAGE, old


def test_the_rules_of_the_live_months_are_named_by_the_day_the_count_goes_to():
    """Counted to November the live months followed the old rules; from January on the same sentence would have been wrong."""
    piece = "const NEWDAY='2026-12-31';const out=`" + cut("portfolio", "${B.all_months<95?", "`)}`:`<h2") + "`;"
    got = said(piece, [dict(RESTS="", B=dict(all_months=61.4, live_to="2026-11-30")), dict(RESTS="", B=dict(all_months=97, live_to="2027-01-29"))])
    assert got[0] == ", which chance alone can do. Both by the rules until December 2026."
    assert got[1] == ", which chance alone seldom does. The live months to December 2026 and all worked-out ones by the rules of that time, those since then by the new ones."


def test_starts_are_counted_and_their_range_is_told():
    piece = "const pc=v=>v+'%',num=n=>n,say=t=>t;const out=" + cut("portfolio", "(V=>`These ${num(V.length)} starts", ")+fine('Earlier starts") + ";"
    assert said(piece, [dict(F=dict(starts=[["a", 2.2], ["b", 6.8], ["c", -1.6]]))]) == ["These 3 starts, each a month after the one before, made between -1.6% and 6.8%. Too few, and too close together, to show a pattern."]
    assert said(piece, [dict(F=dict(starts=[["a", i] for i in range(12)]))]) == ["These 12 starts, each a month after the one before, made between 0% and 11%."]
