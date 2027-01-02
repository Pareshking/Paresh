"""S437 to S442 on the Screener and the Watchlist: a span or a day that every row shares stands once, as a figure, in the head; readings say what they
count; the selling rule in the words of every page; words that send elsewhere are links. And S1 to S16 of 2 January 2027."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

NEW = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
SCR, CSS = (NEW / "screener" / "page.js").read_text(encoding="utf-8"), (NEW / "screener" / "page.css").read_text(encoding="utf-8")
WATCH, HTML = (NEW / "watchlist" / "page.js").read_text(encoding="utf-8"), (NEW / "watchlist" / "page.html").read_text(encoding="utf-8")


def test_the_heads_carry_the_spans_as_figures():
    assert re.findall(r"\n  c(?:1|3|6|12):\{h:'(\w+)'", SCR) == ["1M", "3M", "6M", "1Y"]
    for old in ("'A month ago'", "'3 months ago'", "'1 and 3 months'", "'6 and 12 months'", "'Deepest fall in 12 months'", "after ${t}</small>`).join(['a month'"):
        assert old not in SCR
    assert "two(1,r.c1,3,r.c3)" in SCR and "two(6,r.c6,12,r.c12)" in SCR


def test_the_day_of_the_place_before_stands_once_in_the_head():
    """ "3rd on 1 Dec", "59th on 1 Dec", "36th on 1 Dec": one day, told in every row."""
    assert "' on '+day(M.month)" not in SCR and "u:()=>UNDER?day(M.month)" in SCR and "${r.before??'new'}</small>`" in SCR


def test_the_ring_of_a_share_one_holds_stays_and_stands_beside_the_first_word_of_its_name():
    """The owner, 2 Jan 2027, 10:14: the ring stays as it is. On the phone it stood alone on a line above a long name, whose box began below it."""
    assert ".tb tr.my .nm a::before{content:\"\";display:inline-block;inline-size:.5rem" in CSS and not re.search(r"\.nm a\{[^}]*display:(inline-)?block", CSS) and ".nm .nl>span{" not in CSS
    assert ".tk{" not in CSS and "you hold it</small>" not in SCR and "you hold it, in a ring" not in SCR
    assert """${mine.has(r.s)?'<span class="vh">you hold it, </span>':''}""" in SCR          # a screen reader hears it


def test_the_arrow_stands_inside_the_margin_and_the_flag_at_the_last_word():
    phone = CSS[CSS.index("the arrow at the row's end stands inside"):]
    assert "inset-inline-end:.1rem" in phone[:400] and 'class="lwd"' in SCR and ".lwd{display:inline-block" in CSS


@pytest.mark.parametrize("page", [SCR, WATCH])
def test_the_rule_that_sells_has_the_words_of_every_page(page):
    """S438: the short rule; the one exception stands in the Guide, and beside a share only where it holds."""
    assert re.search(r"below (its )?\$\{(D200|AVE200)\}", page) and not re.search(r"unless it is above|not above its 50-day|both (its|their) (50-day|averages)|below both", page)


def test_readings_say_what_they_count():
    for words in ("is its worth", "times a year’s profit'],['',pmp", "profit against a year ago']]}", "sales against a year ago']", "'by size'"):
        assert words in SCR
    assert "['',size1(r.size),'']" not in SCR and "in 100 did.`" not in WATCH and "From its 200-day average" in WATCH


def test_words_that_send_elsewhere_are_links():
    assert 'href="actions">Actions</a> counts' in SCR and "stands on <a href=\"backtest\">" in SCR and 'href="#f-marks">a flag</a>' in SCR and "see “Price to profit”" not in SCR and "see the flag" not in SCR
    assert '<a href="actions">Actions</a> and under <a href="screener?mine=1">' in HTML


def test_no_year_is_called_last_year_on_the_watchlist():
    assert not re.search(r"last year|Last year", re.sub(r"D\.last_year|/\*.*?\*/", "", WATCH) + HTML)


def test_back_finds_the_list_one_came_from():
    """Total Market, Nifty 1000, Smaller, Back: still Smaller. The address of the list left behind took the new list before the step was made."""
    assert "setList(t.value);go(LISTS[t.value].n+': ');listKeep(t.value)" in SCR


def test_pasted_names_are_read_before_they_are_looked_up_and_counts_are_counted():
    submit = SCR[SCR.index("addEventListener('submit'"):][:900]
    assert submit.index("want(['~names']") < submit.index("hunt(x)") and "250 stand outside" not in SCR and "The 250 outside" not in SCR and "'No price to profit'" in SCR
