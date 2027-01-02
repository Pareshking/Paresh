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
    assert len(many["ok"]) == 200 and many["bad"] == [["3 more, from SHARE200 on", "no more than 200 are kept"]]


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
    assert "nearest to a selling limit" not in page["actions"]               # the order goes by the price alone, not by the place
    assert "of 20 change at a check${TM?'':', in the Total Market portfolio'}." in page["actions"]
    assert "was made mostly by other companies" in page["portfolio"]
    assert "', the least it holds'" in page["backtest"] and "d.set==='likeindex'?''" in page["backtest"]
    assert "gapAt(SB.maxshare,v)?Math.max(partOf(d),5)" in page["backtest"]           # a word typed there read "at most NaN% in one"


def test_an_evening_on_which_nobody_leaves_speaks_of_no_trade():
    """"The new list is the old one: no share leaves." stood above "The list changes at the close of Mon 4 Jan." """
    page = (PAGES / "dashboard" / "page.js").read_text(encoding="utf-8")
    intro, last = page[page.index("put('intro',same"):], page[page.index("put('next',"):]
    assert intro.startswith("put('intro',same&&v.phase!=='late'&&v.phase!=='between'?`The same shares stay until the next check")
    assert last.index(":same?''") < last.index("The portfolio ${v.phase==='bought'?'changed':'changes'} at")
    assert page.index(":same&&v.phase!=='between'?`No share ") < page.index("'The portfolio changes at today")


def test_actions_draws_without_the_total_market_list():
    """Its own helper `holds` hid theme.js's: with that list unread the whole page failed, and nothing was held in its place when a choice changed."""
    page = (PAGES / "actions" / "page.js").read_text(encoding="utf-8")
    assert "const holds" not in page and page.count("holds('.bench,.ask,.orders')") == 1 and page.count("planHeld") == 2
    assert said("let D='';const document={getElementById:x=>(D=x,null)};" + cut("actions", "const goTo=", "\n") + "\ngoTo(h);const out=D;", [dict(h="#%zz"), dict(h="#early"), dict(h="")]) == ["", "early", ""]


def test_one_message_stops_the_old_test_and_starts_the_new(monkeypatch):
    """Two messages in one moment: only the last arrived, and the reader waited behind a test of his own."""
    from src.newlook import own_test
    from tests.test_s388_own_test import Slow, until
    b = own_test.Bench(Slow())
    monkeypatch.setattr(own_test, "bench", lambda: b)
    try:
        until(b, "s:a", "1~shares_25", "run")
        told = own_test.answer({"do": "run", "id": "b", "test": "1~shares_30", "off": "a", "n": 2}, "s")
        assert b.jobs["s:a"].state == "stop" and told["ahead"] == 0
        assert own_test.answer({"do": "run", "id": "c", "test": "1~stop_15", "off": "b"}, "another reader")["ahead"] == 1     # nobody stops another's
    finally:
        b.run.go.set()
    page = (PAGES / "backtest" / "page.js").read_text(encoding="utf-8")
    assert "off:ST.run?.id" in page and "was1=TAB.back()" in page and "soft ${" not in page
