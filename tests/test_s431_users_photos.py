"""S431, S432: what the owner's own phone showed on 2 January 2027 and no check had: a button under the host's marks, and a picture that was words after tax.
S430: the first month's small finds that are words on a page or a daily check."""
from __future__ import annotations

import json
import re

import pandas as pd
import pytest

from scripts import newlook_production_qa as qa
from src.engine.owntest import files
from src.engine.owntest import results as rs
from src.newlook import pages
from tests.test_s388_second_reader import cut, said

ROOT = pages.STATIC.parents[1]


def css(page: str) -> str:
    return (pages.STATIC / f"pages/{page}/page.css").read_text(encoding="utf-8")


# ── S431: the corner ──────────────────────────────────────────────────────────

def test_the_corner_of_the_hosts_marks_is_one_measure():
    theme = (pages.STATIC / "theme.css").read_text(encoding="utf-8")
    assert "--mark:140px" in theme and "inline-size:min(100% - var(--mark),26rem)" in theme


def test_the_run_button_stands_over_the_corner_on_a_phone_and_beside_it_on_a_computer():
    small, wide = re.findall(r"\.ofoot\{(?:grid-area:f;display:grid;)?grid-template:([^;]+);[^}]*?padding:([^;}]+)", css("backtest"))[:2]
    assert small[0] == '"c c g" 3.25rem "s b ." 2.75rem/minmax(0,max-content) 1fr 7.5rem' and small[1].endswith(" .15rem"), "the last row is as high as the marks, and empty on its right"
    assert wide[1] == ".7rem calc(var(--mark) + .75rem) .7rem 1.5rem"


def test_the_screeners_sheet_takes_all_back_at_its_head():
    html = (pages.STATIC / "pages/screener/page.html").read_text(encoding="utf-8")
    head, foot = re.search(r'<div class="shtop">(.*?)</div>', html)[1], re.search(r'<div class="shfoot">(.*?)</div>', html)[1]
    assert 'data-do="clear"' in head and 'data-do="clear"' not in foot and 'id="shgo"' in foot


def test_the_standing_check_looks_at_the_corner():
    check = (ROOT / "scripts/newlook_check.mjs").read_text(encoding="utf-8")
    assert "const corner = p =>" in check and "...await corner(p)" in check


# ── S432: after tax the last three years have their picture ───────────────────

@pytest.fixture(scope="module")
def figures() -> dict:
    return json.loads((ROOT / "data/backtest_page.json").read_text(encoding="utf-8"))


def test_the_three_lines_after_tax_end_at_their_own_figures(figures):
    q = figures["F"]["taxed3"]
    n, years = len(q["w"]), (pd.Timestamp(q["w"][-1]) - pd.Timestamp(q["w"][0])).days / 365.25
    assert q["w"][0][:7] == figures["months"][-37][0] and q["w"][-1] == figures["w"][-1] and 150 < n < 165
    for k, pa in zip(("jan", "old", "ix"), q["pa"], strict=True):
        assert len(q[k]) == n and q[k][0] == 100
        assert 100 * ((q[k][-1] / 100) ** (1 / years) - 1) == pytest.approx(pa, abs=.01)
    for k, pa in (("jan", q["pa"][0]), ("old", q["pa"][1])):       # our own buying day is one of the five
        low, high = figures["R"][k]["fresh3"]
        assert low <= round(pa) <= high
    assert figures["F"]["ixfresh"][0] <= round(q["pa"][2]) <= figures["F"]["ixfresh"][1]


def test_the_index_after_tax_is_counted_again_from_the_long_line(figures):
    q, at = figures["F"]["taxed3"], {d: i for i, d in enumerate(figures["w"])}
    line, close = figures["line"][2], files.level("nifty_500")
    first, friday = q["w"][:2]                                 # it begins on a month's end, which is seldom a Friday; the long line has Fridays alone (S457)
    begin = line[at[friday]] * close[first] / close[friday]
    for d, v in list(zip(q["w"], q["ix"], strict=True))[1:]:
        if d in at:
            assert 100 * float(rs.index_after_tax(line[at[d]] / begin)) == pytest.approx(v, abs=.02), d


def test_no_line_falls_on_its_last_day_by_the_tax_kept_back_till_then(figures):
    """The run's own line after tax holds the gain not yet taxed until its last day: 5.8% there. Each week of these is a run that ends in it."""
    q, line = figures["F"]["taxed3"], figures["line"]
    for k, i in (("jan", 0), ("old", 1)):
        assert q[k][-1] / q[k][-2] - 1 == pytest.approx(line[i][-1] / line[i][-2] - 1, abs=.01)


def test_the_first_ten_years_have_their_figures_after_tax_too(figures):
    for k in ("jan", "old"):
        (ours, index), (before, index_before) = figures["F"]["taxed10"][k], figures["R"][k]["b10"]
        assert before * .7 < ours < before and index_before - 1.5 < index < index_before


def test_the_deepest_fall_after_tax_is_read_off_the_line_that_is_drawn():
    got = said("const D={w:['a','b','c','d','e','f']};" + cut("backtest", "const fallOf=", "const yearly=") + ";const out=[fallOf(V,70),fallOf([5,4,6,3,5,5],50)];", [{"V": [100, 120, 40, 119, 121, 90]}])[0]
    assert got == [{"from": "b", "whole": "e", "pct": 70}, {"from": "c", "whole": None, "pct": 50}]


def test_the_box_draws_them_and_its_switch_stays_under_the_finger():
    page = (pages.STATIC / "pages/backtest/page.js").read_text(encoding="utf-8")
    assert "Z=AFTER?[Y3.jan,Y3.ix].map(" in page and "if(AFTER&&!Y3&&G.fresh3)" in page
    assert "host.insertBefore(sw,$('.under',host))" in page, "under the picture, over the words: these may be longer or shorter"


# ── S430 ──────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("last, answer, sentence", [
    ("2027-01-01", "More new lows than highs: by 9.8 of 100 shares in the last seven days.", "In the last seven days, to 1\u00a0January,"),
    ("2026-12-31", "The count of the seven days to 1\u00a0January has not arrived.", "The count of the seven days to 1\u00a0January has not arrived. In the seven to 31\u00a0December")])
def test_the_weeks_count_of_highs_is_named_by_its_own_day(last, answer, sentence):
    """Row 1: for five minutes each evening, and all day after a failed job, "In the last seven days, to 1 January" stood beside the count of 31 December."""
    words = cut("market", "const v=HL.week,", "put('highsMost'")
    case = {"HL": {"week": -9.8, "week_usual": 3, "to": "2027-01-01", "weeks": [[last, -9.8]]}, "END": "2027-01-01", "day0": "1\u00a0January"}
    before = "const P={},put=(k,t)=>{P[k]=t},longDay=s=>+s.slice(8)+'\\u00a0'+(s[6]==='1'&&s[5]==='0'?'January':'December');"
    assert said(before + words + "const out=[P.highsAnswer,P.highsWeek.startsWith(S)];", [case | {"S": sentence}])[0] == [answer, True]


def test_the_daily_check_waits_for_the_rest_of_a_page_and_reads_where_the_figures_came_from():
    """Row 9: with the new pages on nobody read whether the server took the night's figures, and a page with only its first part passed."""
    frame = (pages.STATIC / "frame.js").read_text(encoding="utf-8")
    assert "'The rest of this page is still being read.'" in frame and "'The rest has'" in frame and "The rest (of this page|has not)" in qa._REST_JS
    here = {"dashboard": "of the night", "actions": "made here"}
    assert "actions" in qa.told_of_the_night(here, "schedule") and "dashboard" not in qa.told_of_the_night(here, "schedule")
    assert qa.told_of_the_night(here, "push") == "" == qa.told_of_the_night({"dashboard": "of the night"}, "schedule") == qa.told_of_the_night({}, "schedule")


def test_backtest_promises_no_day_for_what_is_there_already():
    """Row 12: "Six other lists: from January 2027" stood beside the workbench that has them."""
    page = (pages.STATIC / "pages/backtest/page.js").read_text(encoding="utf-8")
    assert not any(f"{w} from January 2027" in page for w in ("lists:", "your own:", "can be set", "under a name:"))
    assert page.count("data-open=\"all\">Your own test</button>") >= 4              # a name of a part can be pressed (S442)


def test_a_list_says_whether_it_was_taken_or_ranked_here():
    """Row 11: after the lock of 29 January the check of S418 reads this note; only today's pages wrote one."""
    load = (ROOT / "src/newlook/lib/systems.py").read_text(encoding="utf-8").split("def load(")[1].split("\ndef ")[0]
    assert 'metrics.note(f"newlook_list_{system}", "published" if fits else' in load
