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
ROW = ("const NA='-',MKN='|',pc=v=>v==null?NA:(v>0?'+':'')+v.toFixed(1)+'%',flat=v=>Math.abs(v).toFixed(1),MN=s=>s.slice(5,7),DY=d=>d,longDay=d=>d,END='2027-01-04';")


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
    got = said(piece, [dict(L=["2027-01-04", -.5, None], m=["2027-01", "running", 1.2, -.4], h=["2026-12-09", -7.9]), dict(L=None, m=["2026-12", "live", 1.2, -.4], h=["2026-12-31", 0])], ROW)
    assert got == ["2027-01-04 -0.5% |- ; 01 so far +1.2% |-0.4% ; Below its high of 2026-12-09 7.9% ;", "2027-01-04 - ; 12 +1.2% |-0.4% ; At its high 0.0% ;"]
    assert "${y.high&&run?nowRow(y.last,run,y.high):''}</article>" in PAGE and "Every trade, and the files to check them with, are shown there alone too." in PAGE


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
