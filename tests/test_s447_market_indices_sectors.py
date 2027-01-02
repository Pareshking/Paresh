"""S447 on Market, Indices and Sectors: one word for one thing. The 20 shares held on paper are "the portfolio", the shares counted "the 750", 20 shares picked blind
"a random portfolio"; "list" stays only in its plain sense, and in the legal words at the foot. And what a page counts says of how many and since when."""
from __future__ import annotations

import html
import re
from pathlib import Path

import pytest

from tests.test_s388_second_reader import said

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
JS, HTML = ({p: (PAGES / p / f"page.{k}").read_text(encoding="utf-8") for p in ("market", "indices", "sectors")} for k in ("js", "html"))
# "list" in its plain sense: what an index is, and the exchange's own papers
PLAIN = ("An index is a list of shares kept by a rule", "the exchange’s list of funds", "by the exchange’s own list", "The exchange’s own list, by today’s label")


def words(page: str) -> str:
    """Every word a reader sees or hears: the text and the spoken names of the page, and each piece of text in its script that holds a space, without the legal words."""
    page_ = re.sub(r"<[^>]*>", " ", " ".join(re.findall(r'(?:aria-label|title|alt)="([^"]*)"', HTML[page])) + " " + re.sub(r'<p class="fine legal">.*?</p>', "", HTML[page], flags=re.S))
    code = re.sub(r"/\*.*?\*/", "", JS[page], flags=re.S)
    text = re.sub(r"\$\{[^{}]*\}", " # ", code)
    pieces = [t for q in ("'", "`", '"') for t in re.findall(rf"{q}([^{q}\n]*){q}", text)]
    return html.unescape(page_ + " | " + " | ".join(re.sub(r"<[^>]*>", " ", t) for t in pieces if " " in t and not re.search(r"[;=]|=>", re.sub(r"<[^>]*>", "", t))))


@pytest.mark.parametrize("page", sorted(JS))
def test_none_of_the_old_words_is_read_or_heard(page):
    text = words(page)
    assert len(text) > 9000
    for ok in PLAIN:
        text = text.replace(ok, "")
    found = re.findall(r".{0,40}\b(?:[Ll]ists?|book of|the book\b(?! value)|model book|paper list)\b.{0,30}", text)
    assert not found, found


def test_the_portfolio_is_called_a_paper_portfolio_once_and_first():
    text = words("sectors")
    assert HTML["sectors"].count("paper portfolio") == 1 and "The paper portfolio holds no real money." in HTML["sectors"] and "paper portfolio" not in JS["sectors"]
    assert "a share in the portfolio, no real money" in text and 'class="vh">in the portfolio: </span>' in JS["sectors"] and "<a href=\"portfolio#sectors\">The sectors of the portfolio</a>" in HTML["sectors"]


def test_a_place_on_sectors_says_of_how_many():
    """Gland Pharma is 38th here, of all 750, and 36th on Actions, among those that pass both filters. The number comes from the figures."""
    js = JS["sectors"]
    assert "'Its ten highest places'} of ${ALL.n}</h3>" in js and "['Place of '+ALL.n," in js and "`${ord(s[0])} of ${ALL.n}`" in js and "rank among all ${ALL.n} by" in js and "'Place of its middle share, of '+ALL.n" in js
    assert "of 750`" not in js and "'of 750'" not in js


def test_the_two_filters_are_told_with_the_rules_own_numbers():
    from src.engine.exit_watch import BUY_EMA, Rules
    source = (ROOT / "src" / "newlook" / "figures" / "sectors.py").read_text(encoding="utf-8")
    assert 'out["filters"] = [buys.exit_ema, round((1 - buys.high_pct) * 100)]' in source and Rules().exit_ema == BUY_EMA
    piece = "const out=`" + re.search(r"\$\{HELD\.filters\?.*?passes both filters\.", JS["sectors"]).group(0) + "`;"
    assert said(piece, [{"HELD": {"filters": [60, 25]}}, {"HELD": {}}]) == ["Filters: above its 60-day average, and within 25% of its one-year high, the highest close of a year; the rule buys only what passes both filters.", "The rule buys only what passes both filters."]


def test_what_a_study_found_says_since_when():
    assert "`Since ${a.first} a sector index ahead of the Nifty 500 in one year was ahead the next in ${n} of 100${toss?': no better than a coin toss':''}.`" in JS["sectors"]
    assert "Since 1999 the Nifty 500 showed a loss after a day in ${D.loss.day} of 100 cases" in JS["market"] and "`In ${D.flat.spans} stretches of twelve months since 2010, one to each month’s end, the Nifty 500 moved by less than 5%:" in JS["market"]
