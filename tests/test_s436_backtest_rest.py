"""S436, Backtest: the finds of 2 January 2027 that could come back. The first table tells the whole time and its two parts, what five buying days make of the
last three years, the deepest falls, and how the rule did on the shares the paper portfolio picks from; every figure is the file's."""
from __future__ import annotations

import json
import re

import pytest

from src.newlook.figures import backtest
from src.newlook.lib import past_prices
from tests.test_s388_backtest_page import PAGE, SCRIPT, WHOLE, sentences
from tests.test_s434_backtest_finds import page

HTML, CSS = ((PAGE / f).read_text(encoding="utf-8") for f in ("page.html", "page.css"))
TABLE = "$('#pairs').innerHTML"


def rows(html: str, phone: bool) -> list[list[str]]:
    """The rows of the first table, as a phone or a computer shows them."""
    html = re.sub(r'<(\w+) class="%s">.*?</\1>' % ("wide(?:only)?" if phone else "slim"), "", html)
    return [[re.sub(r"<[^>]+>", " ", c).replace("\u00a0", " ").strip() for c in re.findall(r"<t[hd][ >].*?</t[hd]>", r)] for r in re.findall(r"<tr.*?</tr>", html[html.index("<tbody>"):])]


def test_the_first_table_has_the_whole_time_and_its_two_parts():
    got, r = rows(page(TABLE), True), WHOLE["R"]["jan"]
    one = lambda v: [f"{x:.1f}%" for x in v]
    assert [q[1:] for q in got[:5]] == [one(r["pairs"][0]), one(r["bl"]["before 2010"]), one(r["b10"]), one(r["bl"]["since 2010"]), one(r["pairs"][2])]
    assert [" ".join(q[0].split()) for q in got] == [f"Since July 1999 without 1999: {r['pairs'][1][0]:.1f}%", "Before 2010 best, least checked", f"without 1999 ({r['six']:.0f}%)", "Since 2010 used to set the rule", f"Last three years {page('G.either')} points may be luck", "Deepest fall since 1999; since 2010"]
    deep = lambda a: f"\u2212{-min(x[3] for x in a):.0f}%; \u2212{-min(x[3] for x in a if x[0] >= '2010'):.0f}%"
    assert got[5][1:] == [deep(r["own"]), deep(WHOLE["F"]["ixfall"]["own"])] == ["\u221266%; \u221233%", "\u221268%; \u221238%"]
    old = rows(page(f"(OLD=true,say(),{TABLE})"), False)
    assert old[1][1:] == one(WHOLE["R"]["old"]["bl"]["before 2010"]) and old[2][1] == f"{WHOLE['R']['old']['b10'][0]:.1f}%"


def test_the_years_before_2010_are_called_the_strongest_only_while_they_are():
    other = json.loads(json.dumps(WHOLE))
    other["R"]["jan"]["bl"]["before 2010"] = [21.0, 17.4]
    told = lambda w: rows(page(TABLE, whole=w), False)[1][0]
    assert "the strongest, but least checked" in told(WHOLE) and "strongest" not in told(other) and "the least checked" in told(other)


def test_the_years_2022_to_2025_on_the_750_stand_near_the_top_and_turn_with_the_figures(monkeypatch):
    held = past_prices.counted("record_rule")
    four = backtest.older_rules_on_the_750("2026-12-31")["four"]
    assert four == {"from": int(held["years"][0][0]), "to": int(held["years"][-1][0]), "rule": held["four_years"][0], "index": held["four_years"][1]}
    told = lambda w, old=False: sentences(w, old)["deep"].replace("\u00a0", " ")
    whole = lambda a, b: {**WHOLE, "R": {**WHOLE["R"], "old": {**WHOLE["R"]["old"], "wider": {"n": 750, "fall": -41.0, "year": [2025, -27.9], "luck": [61, "2021-11"], "four": {"from": 2022, "to": 2025, "rule": a, "index": b}}}}}
    assert "the rule until December 2026 was behind: from 2022 to 2025 it made 28% in all, their own index 61%." in told(whole(27.8, 60.6))
    assert "this rule was behind: from 2022 to 2025 it made 28% in all" in told(whole(27.8, 60.6), True) and " was ahead: " in told(whole(70, 60.6)) and "made \u22125% in all" in told(whole(-5, 60.6))
    monkeypatch.setattr(past_prices, "counted", lambda *_: {**held, "four_years": None})
    assert backtest.older_rules_on_the_750("2026-12-31")["four"] is None
    gone = whole(1, 2)
    gone["R"]["old"]["wider"]["four"] = None
    assert "deep" not in sentences(gone) and sentences(gone)["fresh"].endswith("The paper portfolio picks from 750, not 500.")


def test_the_ten_years_say_which_they_are_and_what_the_half_year_before_them_does():
    r = WHOLE["R"]["jan"]
    ten, half = f"{r['b10'][0]:.1f}%", f"{r['bl']['before 2010'][0]:.1f}%"
    assert f"The ten before, 2000 to 2009, were first tested in December 2026: {ten} a year" in sentences(WHOLE)["luck-2"] and f"with July to December 1999 added, the rule made {half}" in sentences(WHOLE)["luck-2"]
    wide, slim = page("[text(L.draw(1440).svg).slice(0,2),text(L.draw(390).svg).slice(0,3)]", "const L=DREW['#c-line'];")
    assert wide[0] == "2000 to 2009, first tested in December 2026:" and wide[1].startswith(ten) and slim[0] == "2000 to 2009, first" and slim[2].startswith(ten)


def test_every_sale_is_counted_or_said_not_to_be():
    sold, counted = WHOLE["J"]["buys"]["n"], sum(r[1] for r in WHOLE["sell"])
    none = sum(1 for b in WHOLE["buys"] if b[2] and not b[11])
    assert f"{sold - counted} are not counted: after {none} nothing was bought" in sentences(WHOLE)["sell-3"] and f"the other {sold - counted - none} " in sentences(WHOLE)["sell-3"]


def test_what_is_followed_on_paper_is_what_the_record_follows():
    from src.engine.track_record import SHADOWS
    told = page("[$('#found').innerHTML,SAID['found-s'],$('#found-n').innerHTML]")
    assert backtest.followed_on_paper()["n"] == len(SHADOWS) and "three are followed on paper" in told[1] and " portfolios are followed on paper for practice: <a href=\"portfolio#four\">" in told[2]
    assert "Followed on paper since November\u00a02026, with 30 shares; not taken as the rule" in told[0] and "undefined" not in "".join(told) and "since December 2026'" not in SCRIPT


def test_the_small_words():
    assert "if a little under half of the past lead lasts" in HTML and "good part of the past lead" not in HTML
    assert "['still','#before'],['still','#trust']" in SCRIPT and 'class="slim">My test<' in HTML
    assert "Weeks at least 20% below the high" in SCRIPT and "a fifth or more missing" not in SCRIPT and "whole for good" not in SCRIPT
    assert re.search(r"max-width:47\.99em\)\{\.ochip\{max-inline-size:100%;white-space:normal", CSS)


@pytest.mark.parametrize("months,said", [(60, "hold only one stretch of three years that does not."), (72, "hold only two stretches of three years that do not.")])
def test_one_stretch_is_one(months, said):
    line = SCRIPT[SCRIPT.index("(k=>`<p class=\"fine\">These stretches overlap"):]
    piece = line[:line.index("(Math.floor(n/12/m[0]))") + len("(Math.floor(n/12/m[0]))")]
    assert page(piece.replace("YM(n)", "'So many'"), f"{{}};const n={months},m=[3];").endswith(said + "</p>")
