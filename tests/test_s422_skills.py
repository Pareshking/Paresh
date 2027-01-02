"""S422: what the rounds with each skill found on the new pages (code review, accessibility, charts), 2 January 2027. One test per kind of fault."""
from __future__ import annotations

import pandas as pd

from src.newlook.figures import dashboard
from tests.test_s388_second_reader import PAGES, cut, said
from tests.test_s415_actions import read

FRAME = (PAGES.parent / "frame.js").read_text(encoding="utf-8")
THEME = (PAGES.parent / "theme.js").read_text(encoding="utf-8")


def test_a_pasted_list_says_what_it_leaves_out():
    """A count with a fraction was answered with a price, a number alone was taken for a share, and from the 201st share on nothing was said."""
    got = read("ITC 10.5\n500\nITC 7")
    assert got["bad"] == [["ITC 10.5", "shares are counted whole; write ITC 10"], ["500", "a number without a share"]]
    many = read("\n".join(f"SHARE{i}" for i in range(203)))
    assert len(many["ok"]) == 200 and many["bad"] == [["3 more, from SHARE200 on", "the list holds 200"]]


def test_a_share_outside_the_750_given_up_elsewhere_does_not_come_back():
    """Actions kept it in its own list, and the next press there marked it as held on every page."""
    load = cut("actions", "function load(){", "\n  const was=MINE.length;") + "}"
    got = said("load();const out=MINE.map(m=>m.s);", [{"HAD": "ITC,MANAKSTEEL,NOSUCH"}], before=(
        "let MINE=[];const KEY='k',KEYQ='q',KEYS='s',SYM=/^[A-Z]+$/,BES={MANAKSTEEL:['Manaksia Steels']},mine=new Set(['ITC']),known=s=>s==='ITC',store={get:k=>({k:HAD,q:'',s:'1'})[k]};" + load))
    assert got == [["ITC", "NOSUCH"]]


def test_the_days_of_a_month_leave_out_the_holidays_already_past():
    """On 7 October 2026, the fourth trading day, the Dashboard counted five: the holiday of the 2nd was not among those it was sent."""
    shut = [d for d, _ in dashboard.calendar(pd.Timestamp("2026-10-07"))["shut"]]
    assert shut[0] == "2026-10-02" and all(d >= "2026-10-01" for d in shut)


def test_a_chosen_list_does_not_make_the_next_tab_draw_the_page_again():
    """The address was changed and the frame not told: a tap on a tab then threw the page's open folds away."""
    keep = THEME[THEME.index("const listKeep="):THEME.index("const listFirst=")]
    assert "S.search=location.search" in keep
    assert "S.search=location.search" in cut("backtest", "const addr=", ";\n")


def test_a_lost_address_is_told_beside_old_prices_and_not_in_their_place():
    """/screner on a day without prices said only that there is no such page; /Configuration opened the Screener at its top."""
    assert "${no}<b>Prices could not be read just now.</b>" in FRAME and "if (S.lost) {" not in FRAME
    assert FRAME.index("if (d.lost) {") < FRAME.index("d.part?.[word(here())]")
    assert "now = plain(word(here()))" in FRAME                          # /stock%20page is "stock page" on the server


def test_a_list_of_the_page_is_not_hidden_by_a_helper_of_its_name():
    """`tried`, the list of changes the page has run, was the name of a helper too: for an evening no test of a reader's own showed its result.
    scripts/newlook_check.mjs runs one to its end in three browsers; this is the quick look."""
    script = (PAGES / "backtest" / "page.js").read_text(encoding="utf-8")
    assert script.count("const tried") == 1 and "tried.forEach(" in script


# ── what account B's reading of the four pages found (2 January 2027) ─────────

def test_the_average_line_is_told_as_the_test_uses_it():
    """ "Both averages" is right only when buying and keeping ask for the same distance from the high (owntest/account._stays): with "sold 15% below" the 200-day average decides alone."""
    words = cut("backtest", "const highAt=", "\n") + "\n" + cut("backtest", "const LIVEWORDS={keepavg:", "maxshare:d=>") + "};const out=LIVEWORDS.keepavg(d);"
    base = {"buyavg": "50", "buyhigh": "0-20", "keephigh": "20"}
    got = said("const val=(d,k)=>d[k];" + words, [dict(d=base | c) for c in ({}, {"keephigh": "15"}, {"buyhigh": "off"}, {"buyhigh": "0-10"}, {"keephigh": "off"}, {"buyavg": "200"}, {"buyavg": "off"}, {"buyavg": "100", "buyhigh": "5-20"})])
    assert got == ["Both averages, of 200 and 50 days", "200-day average", "200-day average", "200-day average, unless it still passes", "200-day average, unless it still passes",
                   "200-day average", "Not for an average: no average is asked for buying", "Both averages, of 200 and 100 days"]


def test_small_untruths_of_four_pages_are_gone():
    page = {n: (PAGES / n / "page.js").read_text(encoding="utf-8") for n in ("dashboard", "actions", "portfolio", "backtest")}
    assert "soonDay(W,v)===day(W)" not in page["dashboard"]                 # "28 January" was compared with "28 Jan": the last line named a Thursday four weeks away
    assert "nearest to a selling line" not in page["actions"]               # the order goes by the price alone, not by the place
    assert "${TM?'':'on the Total Market list, '}usually about" in page["actions"]
    assert "was made mostly by other companies" in page["portfolio"]
    assert "', the least it holds'" in page["backtest"] and "d.set==='likeindex'?''" in page["backtest"]
    assert "gapAt(SB.maxshare,v)?Math.max(partOf(d),5)" in page["backtest"]           # a word typed there read "at most NaN% in one"
