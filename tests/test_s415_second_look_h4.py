"""S415, the stock page looked at a second time: what was found on 1 January 2027, each mended for all shares. The share it was seen on is named beside each."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.figures import stock
from src.newlook.lib import paid, stock_words
from tests.test_s388_second_reader import cut
from tests.test_s388_second_reader import said as run
from tests.test_s388_stock import said
from tests.test_s404_stock_page import ENDS, page, quarter, share

T = pd.Timestamp
DAY = T("2027-01-01")


# ── how far it can fall before the line (row 1) ───────────────────────────────

def test_the_distance_to_the_line_is_how_far_it_can_fall():
    """Anand Rathi: "14% above the line"; its close stood 16% above it, and a fall of 14% reaches it."""
    piece = cut("stock", "{const g=selling();put('room'", "$('#ruled .near1')") + "}"
    got = run(piece, [{"g_": {"gap": 13.6, "out": []}}, {"g_": {"gap": 0, "out": ["It left"]}}], "let out='';const selling=()=>g_,put=(k,t)=>{out=t},un=(v,d)=>v.toFixed(d)+'%';")
    assert "<span>It can fall <b>14%</b> before it reaches the line. " in got[0] and "above the line" not in got[0] and "It left" in got[1]


# ── a handful of closes of an older share (row 2) ─────────────────────────────

OLD = dict(whole_life=False, on=False, lists=[], price__sessions=8, price__from="2026-12-22", price__ever="2026-12-22", price__top=[35.05, "2027-01-01"], price__hi=[35.05, "2027-01-01"], price__first="2027-01-01", price__close=35.05, price__last="2027-01-01",
           day="2027-01-01", d__per=[], d__ch=4.2, d__c0=33.65)


def test_eight_closes_of_an_older_share_are_neither_its_change_nor_its_high():
    """Globe International Carriers: "At its highest close", 31% under its close of February. We have its closes since 22 December."""
    w, _ = said(**OLD, traded_since=T("2026-02-10"))
    assert w["few"] and w["k1"] == "We have eight closes of it" and w["h1a"] == "We have only its last eight closes."
    assert w["s1"] == "The highest of them, \u20b935.05, is of 1 January. It has been on the NSE since February 2026, so it may have stood much higher before."
    assert not [k for k, v in w.items() if isinstance(v, str) and ("its highest close" in v.lower() or "since December 2026" in v)]


def test_a_share_listed_last_week_keeps_its_high_and_its_change():
    w, _ = said(**OLD | {"whole_life": True})
    assert not w["few"] and w["k1"].startswith("Up 4% since it was listed")
    assert not said()[0]["few"]


@pytest.mark.parametrize(("few", "ath", "has"), [(True, None, "the highest of these"), (False, None, "its highest close"), (False, [70, "2020-07-03"], "the highest of these")])
def test_the_word_at_the_last_close_of_the_picture(few, ath, has):
    """"its highest close" stood beside the last close of a line that holds only a part of its life, while the page names a higher one (Siemens)."""
    f = share([quarter(ENDS[-1], 2.0)], px=[[i * 7, 20 + i, None, None, None, None, 5] for i in range(40)], d0="2026-03-31", ath=ath or [59, "2026-12-29"], hi=[59, "2026-12-29"], first="2026-12-25")
    f["W"]["AAA"]["few"] = few
    texts = page(f, "span='all';life();return seen('c-life',1280).texts.map(t=>t.t)")
    assert has in texts and {"the highest of these": "its highest close", "its highest close": "the highest of these"}[has] not in texts


# ── a payment of the larger company (row 3) ───────────────────────────────────

def changes(*rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "kind", "factor", "status"]).assign(date=lambda x: pd.to_datetime(x["date"]))


def payments(*rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "rupees"]).assign(date=lambda x: pd.to_datetime(x["date"]))


def test_a_dividend_from_before_a_split_off_is_set_against_the_price_as_the_older_closes_are():
    """Vedanta: 11 rupees of March 2026, at a price of 649, were told as a part of today's 226: 7.1% in place of 4.0%."""
    got = paid.against_today(payments(("2026-03-30", 11.0), ("2026-07-07", 5.0)), changes(("2026-04-30", "demerger", .3618, "ok")), DAY)
    assert got == (pytest.approx(11 * .3618 + 5), 11)
    both = paid.against_today(payments(("2026-03-30", 10.0)), changes(("2026-04-30", "demerger", .5, "ok"), ("2026-08-03", "split", .2, "ok")), DAY)
    assert both == (pytest.approx(1.0), pytest.approx(2.0))          # the payment itself is told in today's shares
    for c in (changes(("2026-03-02", "demerger", .5, "ok")), changes(("2026-04-30", "split", .5, "ok")), changes(("2026-04-30", "demerger", None, "ok"))):
        assert paid.against_today(payments(("2026-03-30", 11.0)), c, DAY) is None
    w, _ = said(price__close=226.25, pay={"year": [16.0, None, None, "off", 0], "today": [8.98, 11.0]})
    assert w["divi"] == "<b>It paid \u20b916 a share in twelve months,</b> \u20b911 of it before a part of the company left. Lowered for that as the older prices are, it is \u20b98.98, 4.0% of today\u2019s price."
    assert said(price__close=226.25, pay={"year": [16.0, 1.0, -6.0, "", 0], "today": None})[0]["divi"] == "<b>It paid \u20b916 a share in twelve months,</b> 7.1% of today\u2019s price."


# ── a share that is not listed any more (row 4) ───────────────────────────────

def test_nothing_ahead_is_said_of_a_share_that_left_the_exchange():
    """Hindware: "40 in 100 were back within a year" and what its year will be on 15 January, of a share that is not traded any more."""
    k = dict(whole_life=False, on=False, lists=[], price__close=72.0, price__top=[100.0, "2026-06-01"], price__hi=[100.0, "2026-06-01"], price__first="2024-12-30", studies={"back": [40, 43, 71], "since": 2010},
             d__per=[[1, "2026-11-30", 1.0, 1.0], [12, "2025-12-30", -29.0, 1.0]])
    assert said(**k)[0]["back"] and said(**k)[0]["backhead"].startswith("40 in 100")
    w, _ = said(**k, who={"kind": "gone", "last": "2026-12-08", "why": "", "into": None})
    assert w["back"] == w["backhead"] == ""


# ── what the year will be at the same price (row 5) ───────────────────────────

@pytest.mark.parametrize(("now", "then", "has"), [(-14, (-15, -4), "changes"), (-13, (-6, -7), "shrinks"), (20, (24, 31), "grows"), (20, (17, 31), "changes"), (-14, (-3, 16), "changes")])
def test_a_year_that_grows_first_and_then_shrinks_is_said_to_change(now, then, has):
    """Concord Biotech: "The \u221214% shrinks even at the same price: to \u221215% by 15 January and \u22124% by 29 January"."""
    f = NS(stands=[["2027-01-15", then[0]], ["2027-01-29", then[1]]])
    assert f"% {has} even at the same price:</b> to " in stock_words._leaves(f, {12: [12, "2026-01-01", now, None]})


# ── it was first this high, or today's price was reached (row 8) ──────────────

def test_the_day_todays_price_was_first_reached_is_not_told_of_the_high():
    """Bank of Baroda: "Its highest close, 324.45, was on 26 February 2026. The price was first this high in June 2024." """
    k = dict(whole_life=False, price__close=272.9, price__last="2027-01-01", day="2027-01-01", price__from="2024-01-01", price__top=[324.45, "2026-02-26"], price__hi=[324.45, "2026-02-26"], price__first="2024-06-03")
    assert said(**k)[0]["s1"] == "Its highest close, \u20b9324.45, was on 26 February 2026. Today\u2019s price was first reached in June 2024."


# ── from another exchange (row 12) ────────────────────────────────────────────

def test_a_share_that_came_from_another_exchange_was_not_listed_that_day():
    """EFC: "Up 1% since it was listed"; it was traded elsewhere since 2008 and came here in August 2025."""
    k = dict(price__ever="2008-01", price__from="2025-08-06", price__top=[352.13, "2025-07-15"], price__hi=[340.0, "2026-06-01"], price__first="2025-07-14", price__close=300.0)
    w, _ = said(**k)
    assert "before it came to the NSE in August 2025" in w["s1"] and w["spanall"] == "All we have" and "since it was listed" not in w["k1"] + w["h1a"]
    assert said()[0]["spanall"] == "Since listing"
    p = pd.Series(100.0, index=pd.bdate_range("2025-08-06", "2025-08-20"))
    g = NS(all=NS(changed=pd.DataFrame(columns=["code", "date", "kind", "factor", "status"])))
    told = [stock.notes_of(g, "EFCIL", {"was": None, "code": "EFCIL"}, p, True, None, c)[0][2] for c in (True, False)]
    assert told == ["It came to the NSE, first close \u20b9100 in today\u2019s shares.", "Listed, first close \u20b9100 in today\u2019s shares."]
