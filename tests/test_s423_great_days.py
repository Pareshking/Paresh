"""S423: the pages on days of big moves (23 March and 8 April 2026, drawn by account B), and account B's last finds on Actions."""
from __future__ import annotations

import json

import pytest

from src.newlook import pages
from tests.test_s388_second_reader import cut, said


def js(page: str) -> str:
    return (pages.STATIC / f"pages/{page}/page.js").read_text(encoding="utf-8")


@pytest.mark.parametrize("over, words", [(False, "at the next close"), (True, "on Thursday")])
def test_a_close_that_is_over_is_named_by_its_day(over, words):
    """28 January after 15:30, its prices still to come: "To be decided at the next close" sent the reader to the 29th."""
    when = cut("actions", "const when=", "\n")
    got = said("const NOW='2027-01-27',dt=d=>new Date(d+'T00:00:00Z'),between=()=>[1],wdLong=()=>'Thursday',longDay=()=>'28 January',isPast=()=>OVER;" + when
               + "\nconst out=when('2027-01-28');", [dict(OVER=over)])[0]
    assert got == words


def test_the_screener_opens_on_the_list_the_reader_looks_at():
    assert "<a href=\"screener${TM?'':'?list='+listWord(LIST)}\">All of them, on the Screener" in js("actions")


def test_a_table_drawn_after_a_change_of_list_gets_its_name():
    frame = (pages.STATIC / "frame.js").read_text(encoding="utf-8")
    assert "addEventListener('change', () => setTimeout(names, " in frame


@pytest.mark.parametrize("p, q", [(360, 372), (372, 360), (350, 350), (100, 300), (300, 100), (380, 120)])
def test_two_figures_at_the_end_of_two_lines_never_meet_nor_stand_on_the_dates(p, q):
    """8 April 2026: the list at −9.5% and the market at −14.2% stood on each other and on "30 Mar"."""
    two = cut("portfolio", "two=(p,q)=>", ",[a1,a2]=")
    a, b = said(f"const h=400,b=26,{two};const out=two({p},{q});", [{}])[0]
    assert max(a, b) <= 400 - 26 - 6 and abs(a - b) >= 18
    if abs(p - q) >= 18 and max(p, q) <= 368:
        assert [a, b] == [p, q], "where there is room nothing moves"


def test_the_line_says_where_the_money_over_the_sale_comes_from():
    """Smaller companies, 28 January drawn ahead: ₹3.85 lakh leave, ₹5.00 lakh come in, and the ₹1.40 lakh of cash was not named."""
    page = js("actions")
    assert "The rest comes out of the ${lakh(L.cash)} it ${A?'held':'holds'} in cash." in page
    assert "that leave${o.length===1?'s is':' are'} ${sum.toFixed(1)}% of the whole" in page
    figures = (pages.STATIC.parents[1] / "src/newlook/figures/actions.py").read_text(encoding="utf-8")
    assert '"cash": number(p.uninvested, 0)' in figures


def test_the_five_best_are_named_as_far_as_the_line_has_room():
    part = cut("portfolio", "const N5=", "s+=T(l+5*cw+10")
    def line(room: int) -> str:
        names = json.dumps(["Acutaas", "Great Eastern", "Hindalco", "Hindustan Copper", "Tech Mahindra"])
        code = part.replace("D.slice(0,5).map(r=>brief(r[0][0]))", names).replace("(WW-5*cw-10)/7.4", str(room))
        return said(f"const num=n=>['','one','two','three','four'][n];{code}const out=N5.slice(0,k).join(', ')+(k<5?` and ${{num(5-k)}} more`:'');", [{}])[0]
    assert line(90) == "Acutaas, Great Eastern, Hindalco, Hindustan Copper, Tech Mahindra"
    assert line(36) == "Acutaas, Great Eastern and three more" and line(1) == "Acutaas and four more"
