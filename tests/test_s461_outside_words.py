"""S461: where the new pages and the outside world disagreed on 2 January 2027, and what a sentence says of it now."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import screener
from src.newlook.lib import shares
from tests.test_s388_second_reader import cut, said
from tests.test_s388_stock import said as words

PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
T = pd.Timestamp


# ── whose profit it is, at the figure (Foseco: 55 times alone, 38 by its group's) ─────────────────────────────────────

def test_a_profit_of_the_company_alone_says_so_where_its_group_files_too():
    plain, alone = (words(d__group=False, group_too=too)[0] for too in (False, True))
    assert "alone" not in plain and "alone" not in plain["l3"] and plain["l3"].startswith("Without other income")
    assert alone["alone"] == "Of the company alone, without its group."
    assert alone["l3"] == "Of the company alone, w" + plain["l3"][1:] and alone["k3"] == plain["k3"]
    changed = {k for k in alone if alone[k] != plain.get(k)}
    assert changed == {"alone", "l3", "agwhat"}                             # the figures and every other word stay


def test_no_profit_and_no_figure_are_told_apart():
    """A loss of the company alone is told as such (Ather Energy); "four quarters make a year" needs no such word (Vedanta Power)."""
    loss = words(d__group=False, group_too=True, earn__times=None, earn__timesx=None, earn__times_why="loss", earn__times_wo=None, earn__loss_without_other=False)[0]
    assert loss["k3"] == "No profit to compare" and loss["l3"].startswith("Of the company alone. It made a loss over four quarters.")
    few = words(d__group=False, group_too=True, earn__times=None, earn__timesx=None, earn__times_why="fewer than four quarters", earn__times_wo=None, earn__loss_without_other=False)[0]
    assert few["k3"] == "Cannot be said yet" and "alone" not in few["l3"] and few["alone"]


def test_the_first_answer_about_its_profit_begins_with_it():
    line = cut("stock", "if(w.alone)w.l2=", "\n")
    assert said("const w={...W_};" + line + ";const out=w.l2;", [{"W_": {"alone": "Of the company alone, without its group.", "l2": "Profit a share: 2."}}, {"W_": {"l2": "Profit a share: 2."}}]) == \
        ["Of the company alone, without its group. Profit a share: 2.", "Profit a share: 2."]
    js = (PAGES / "stock" / "page.js").read_text(encoding="utf-8")
    assert js.index("...twoProfits()}") < js.index(line) < js.index("NAMES.forEach(k=>{put(k")


def test_the_screeners_opened_row_says_it_too():
    filed = pd.DataFrame({"symbol": ["AAA", "AAA", "BBB"], "quarter_end": [T("2026-09-30"), T("2026-06-30"), T("2026-09-30")], "group": [True, False, False]})
    assert screener.group_too(filed) == {("AAA", T("2026-09-30"))} and screener.group_too(None) == set()
    piece = cut("screener", "const WHO=r=>", "paise=v=>") + "_w=0;const D=(a,b,c)=>c,NA='-',tms=v=>v+' times',low=t=>t,day=t=>t,toDay=t=>t,M={quarter:'q'};const out=[WHO(r),WHOSE(r),...[" + cut("screener", "D('Price to profit", ")].join('')") + "];"
    row = {"grp": 0, "tf": 54.9, "timesx": 54.6, "times_why": None, "times_wo": None, "times_kind": None, "loss_without_other": False, "other": 4, "other_was": None, "tq": "q", "full": 1}
    lost = row | {"tf": None, "times_why": "loss"}
    got = said(piece, [{"r": r} for r in (row | {"alone": 1}, row | {"alone": 0}, row | {"alone": 0, "grp": 1}, lost | {"alone": 1}, lost | {"alone": 1, "times_why": "fewer than four quarters"})])
    said_ = "as filed, other income counted; <b>54.6 times</b> without it, as on its own page"
    assert got[:3] == [["the company", "the company alone, without its group", "of the company alone; " + said_], ["the company", "the company", said_], ["the whole group", "the whole group", said_]]
    assert got[3][2] == "of the company alone; a loss over four quarters" and got[4][2] == "fewer than four quarters"
    js = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    assert "${WHOSE(r)}, ${M.q} against ${M.q0}" in js
    piece = cut("screener", "const WHO=r=>", "paise=v=>") + "_w=0;const D=(a,b,c)=>c,pmp=v=>v,M={q:'Jul-Sep',q0:'2025'};const out=" + cut("screener", "D('Sales',pmp(r.sales)", ",\n") + ";"
    bare = {"sales": 31.8, "alone": 1, "profit": None, "profit_why": None}      # outside the 750, and its profit is not told: Foseco
    assert said(piece, [{"r": r} for r in (bare, bare | {"profit": 12.0}, bare | {"alone": 0})]) == ["the company alone, without its group, Jul-Sep against 2025", "Jul-Sep against 2025", "Jul-Sep against 2025"]


# ── at a one-year high or low: the count's own tenth of a per cent ────────────────────────────────────────────────────

def test_the_sentences_say_how_near_a_one_year_low_counts():
    """"20 closed at a one-year high and 20 at a one-year low": exactly at it were 18 and 18. The site has one count, by a tenth of a per cent, on every
    page and in its usual values (engine/market_questions._hl_flags, engine/breadth); the sentence says it."""
    assert shares.NEAR == .001
    for page, sentence in (("dashboard", "at or within 0.1% of their one-year low, against"), ("market", "closed at or within 0.1% of a one-year high, ${HL.now[1]||'none'} of a one-year low;"),
                           ("market", "A share counts within 0.1% of its high or low of a year.")):
        assert sentence in "".join((PAGES / page / f).read_text(encoding="utf-8") for f in ("page.js", "page.html")), page


# ── a year that begins on the day of the first purchase ───────────────────────────────────────────────────────────────

@pytest.mark.parametrize(("first", "month", "told"), [
    ("2026-01-01", "2026-01", " 2026 counts from the close of 1 January, the day of the first purchase."),
    ("2026-12-31", "2027-01", ""), (None, None, "")])                       # bought at the last close before it: a year like any other
def test_the_first_year_of_the_portfolio_says_its_first_day(first, month, told):
    """The Nifty Total Market's 2026: -0.8% on Portfolio, from the close of 1 January; -0.6% on Market, from that of 31 December."""
    piece = cut("portfolio", "const FROMDAY=", "\n") + "const out=FROMDAY.replace(/\\u00a0/g,' ');"
    assert said("const YR4=s=>s.slice(0,4);" + piece, [{"F": {"first": first}, "M0": [[month]] if month else []}]) == [told]
    js = (PAGES / "portfolio" / "page.js").read_text(encoding="utf-8")
    assert js.count("FROMDAY") == 4                                           # the strip of months, the table of months, the bars of the years
