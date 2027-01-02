"""The Nifty 500 as the fourth list of the switch (S446, part B): on every page that has one, in the same order, under one word in an address."""
import json
import re
import shutil
import subprocess

import pytest

from src.newlook import pages

NODE = shutil.which("node")
THEME = (pages.STATIC / "theme.js").read_text(encoding="utf-8")
WITH_SWITCH = ("dashboard", "actions", "portfolio", "screener")


@pytest.mark.parametrize("page", WITH_SWITCH)
def test_the_switch_names_four_lists_in_one_order(page):
    html = (pages.STATIC / f"pages/{page}/page.html").read_text(encoding="utf-8")
    labels = re.findall(r'<input type="radio" name="list" value="(\w+)"[^>]*><span>([^<]+)', html)
    assert [name.strip() for _, name in labels] == ["Total Market", "Nifty 1000", "Nifty 500", "Smaller"]
    assert labels[2][0] in ("n500", "nifty_500")


def test_every_page_writes_and_reads_the_same_word():
    if NODE is None:
        pytest.skip("node is not installed")
    line = next(x for x in THEME.splitlines() if x.startswith("const listWord="))
    asked = ["nifty500", "NIFTY500", "n500", "nifty_500", "500", "nifty501", ""]
    done = subprocess.run([NODE, "-e", f"globalThis.location={{search:''}};{line}console.log(JSON.stringify([['tm','n1000','n500','small'].map(listWord),{json.dumps(asked)}.map(listAsked)]))"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-500:]
    assert json.loads(done.stdout) == [["total", "nifty1000", "nifty500", "small"], ["n500"] * 5 + [None, None]]


def test_four_whole_names_have_room_on_a_small_phone():
    """Measured with the site's letters: one row from 320 px on. Without the narrower letters the last name stands outside at 360 px."""
    css = (pages.STATIC / "theme.css").read_text(encoding="utf-8")
    assert "@media (max-width:47.99em){.pick .seg{flex-wrap:wrap}}" in css
    assert re.search(r"max-width:23\.9em\)\{\.pick \.seg label>span\{font-stretch:88%", css) and re.search(r"max-width:22\.4em\)\{\.pick \.seg label>span\{font-stretch:78%", css)


# a list a share of the Nifty 500 is never said to be "mainly" in (Stock), and one a sold share cannot have moved to (Screener)
WITHOUT = {"stock": 2, "screener": 1}


@pytest.mark.parametrize("page", [*WITH_SWITCH, "stock", "watchlist", "guide"])
def test_no_table_of_names_forgets_the_fourth_list(page):
    """Portfolio's had two: the tab of the browser and the word a reader with a screen reader hears said "undefined"."""
    js = (pages.STATIC / f"pages/{page}/page.js").read_text(encoding="utf-8")
    left = [m for m in re.findall(r"\{[^{}]*\b(?:n1000|nifty_1000):'[^{}]*\}", js) if not re.search(r"\b(n500|nifty_500):", m)]
    assert len(left) == WITHOUT.get(page, 0), left


def test_a_part_of_one_list_is_hidden_on_the_other_three():
    """The Nifty 500's stood open under each of the others."""
    css = (pages.STATIC / "pages/portfolio/page.css").read_text(encoding="utf-8")
    assert ".only-small,.only-n1000,.only-n500{display:none}" in css
    for k in ("small", "n1000", "n500"):
        assert f":root[data-list={k}] .only-{k}" in css and f":root[data-list={k}] .only-tm" in css


def test_months_under_the_curve_have_room():
    """Twelve of them printed over each other at 390 px: one is named 46 px after the last at the earliest."""
    assert "x(i)-at>=46&&x(n-1)-x(i)>=46" in (pages.STATIC / "pages/dashboard/page.js").read_text(encoding="utf-8")


def test_the_nifty_500_is_told_its_own_deepest_fall_and_its_own_past():
    """Found by a second count: 15.1% from January to March 2026 stood nowhere beside +17.0%, the sheet said there were no figures before October, and the 66% since 1999,
    which is this rule with these shares, was called the Total Market portfolio's."""
    page, dash = ((pages.STATIC / f"pages/{p}/page.js").read_text(encoding="utf-8") for p in ("portfolio", "dashboard"))
    assert "of ${num(E.length)} months.</b>${FELL(y.old.fall)}</p></article>" in page
    assert "k==='n500'&&Y(k)?.old?[[monthsOf(Y(k).months.filter(r=>r[1]===OUTK).map(r=>r[0]))" in page
    assert "${tm||k==='nifty_500'&&deeper" in dash and "deepest fall so far" not in dash


def test_sentences_made_for_three_lists_are_true_of_four():
    """Eleven sentences read by eye on 2 January: each was true of the older lists and false of, or silent on, the Nifty 500."""
    js = {p: (pages.STATIC / f"pages/{p}/page.js").read_text(encoding="utf-8") for p in ("portfolio", "dashboard", "watchlist", "screener", "guide")}
    assert "the falls of that one\\u2019s rule since 1999 are on Backtest" in js["dashboard"] and js["dashboard"].count("${tm?'':NOTYOURS}") == 2
    assert "const fromClose=L.month&&(k==='total_market'||k==='nifty_500')" in js["dashboard"] and "L.ix.n!=='Nifty 1000'&&k!=='nifty_500'?'of larger companies'" in js["dashboard"]
    assert "n5?/ small$/:" in js["dashboard"] and "L.k==='n500'?'':' or the Microcap 250'" in js["screener"]
    assert "only the portfolios of the Total Market and the Nifty 500 have earlier months" in js["portfolio"] and "it sells by today\u2019s limits in every month" in js["portfolio"]
    assert "in each of its four portfolios" in js["watchlist"] and "The four paper portfolios" in (pages.STATIC / "pages/watchlist/page.html").read_text(encoding="utf-8")
    assert "Those of the Total Market and the Nifty 500 have" in js["guide"]
    assert "@media (max-width:22.9em){.st tbody td:last-child:not([colspan]){white-space:nowrap" in (pages.STATIC / "pages/screener/page.css").read_text(encoding="utf-8")
