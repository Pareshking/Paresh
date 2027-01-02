"""S436, Portfolio: the rest of the finds of 2 January 2027. The days of the Dashboard, why 24 sales are 21 shares, the first count of the worked-out months, no dash between two
losses, one figure once on the first day of a month, and the days a practice portfolio is counted over."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.figures import portfolio
from src.newlook.lib import record
from tests.test_s388_second_reader import PAGES, cut, said

PAGE = (PAGES / "portfolio/page.js").read_text(encoding="utf-8")
CSS = (PAGES / "portfolio/page.css").read_text(encoding="utf-8")
SAY = ("const LD=s=>s,many=(n,a,b=a+'s')=>n+' '+(n===1?a:b),num=n=>String(n),cap=s=>s[0].toUpperCase()+s.slice(1),list3=a=>a.join(' and '),nm=s=>s,upOf=L=>L.filter(r=>r[5]>0).length,"
       "MYR=s=>s,SO='since October',OUTS='January to September 2026',sg=(v,p=1)=>(v<0?'-':'+')+Math.abs(v).toFixed(p)+'%',MN=s=>'M'+s.slice(5),upto=(a,z)=>a===z?a:a+' to '+z,wide=t=>t,slim=t=>'',short3=t=>t;")


def test_the_last_days_are_the_four_of_the_dashboard():
    """"The last four trading days -3.4%, -0.5%" there, "in the last five trading days -4.5%, the market -0.3%" here, on one evening."""
    dash = (PAGES / "dashboard/page.js").read_text(encoding="utf-8")
    assert "v.listFour=ch(4,1)" in dash and "v.idxFour=ch(4,2)" in dash and record.OVER[0] == 4
    days = pd.bdate_range("2026-12-01", periods=8)
    y = NS(as_of=days[-1], series=NS(equity=pd.Series([100, 101, 102, 104, 103, 105, 106, 99.0], index=days)))
    got = record.last_days(y, pd.Series([50, 50, 50, 50, 50, 50, 50, 51.0], index=days), days[0])
    assert got["over"] == [4, 20] and got["rows"][-1][4] == pytest.approx((99 / 104 - 51 / 50) * 100, abs=1e-3) and got["rows"][2][4] is None and got["rows"][3][4] is not None
    assert "[NEARD,FARD]=F.last.over" in PAGE and "ch(NEARD,1),ch(NEARD,2),ch(NEARD,3)" in PAGE
    for old in ("five trading days", "Five trading days", "ch(5,", "lead(i,5)", "Over 5 days"):
        assert old not in PAGE, old


def test_more_sales_than_sold_shares_has_its_reason():
    piece = cut("portfolio", "const SALES=", "\nconst tradesLine=") + cut("portfolio", "const salesWhy=", "\n") + ";const out=salesWhy();"
    row = lambda s, d: [s, "2026-09-01", d, 1, 1, 1]  # noqa: E731
    F = {"held": [{"s": "A"}, {"s": "X"}]}
    got = said(piece, [dict(F=F, LIVE0="2026-09-30", SOLD=[row("Z", "2026-09-30"), row("A", "2026-10-01"), row("B", "2026-10-01"), row("C", "2026-11-02")]),       # A came back
                       dict(F=F, LIVE0="2026-09-30", SOLD=[row("B", "2026-10-01"), row("B", "2026-12-01"), row("C", "2026-11-02")]),                                 # B was sold twice
                       dict(F=F, LIVE0="2026-09-30", SOLD=[row("B", "2026-10-01"), row("C", "2026-11-02")]), dict(F=F, LIVE0="2026-09-30", SOLD=[])], SAY)
    assert got == ["Since October it made 3 sales. 1 of those shares it bought again later and holds now: A. So 2 are sold.", "Since October it made 3 sales, of 2 shares.", "", ""]
    assert PAGE.count("(salesWhy())") == 2           # beside "the 21 it has sold", and under the trades
    line = cut("portfolio", "const SALES=", "\nconst salesWhy=") + ";const out=tradesLine();"
    sold = [["A", "", "2026-10-01", 1, 1, 5], ["B", "", "2026-10-01", 1, 1, -5]]
    assert said(line, [dict(F=F, LIVE0="2026-09-30", OUTK="worked out", TO=[[0] * 5 + [1]], SOLD=sold), dict(F=F, LIVE0="2026-09-30", TO=[], SOLD=sold[1:])], SAY) == [
        "Since October it made 2 sales, 1 of them with a gain; from January to September 2026 it was 1 of 1.", "Since October it made 1 sale, none of them with a gain."]


def test_every_count_of_the_first_months_stands_under_can_i_check_this():
    """The Dashboard's fold said "January to August went from +39% to +44%"; beside the +44.4% here nothing did. In the card until S453, since then with its picture in the fold."""
    piece = "const MNY=s=>'M'+s.slice(5)+' 2026',pc=v=>sg(v),say=t=>t;const out=" + cut("portfolio", "(F.versions?say(`", "+(ATL?") + ";"
    v = lambda *a: {"versions": {"from": "2026-01", "to": "2026-08", "all": list(a)}}  # noqa: E731
    assert said(piece, [dict(F=v(38.7, 45.2, 44.2)), dict(F={"versions": None})], SAY) == ["M01 to M08 2026 was calculated 3 times: between +38.7% and +45.2%, now +44.2%.", ""]
    assert "F.versions?fig('c-exact')" in PAGE and "each time it was calculated. The last one is in use." in PAGE


def test_on_the_first_day_of_a_month_the_day_and_the_month_stand_once():
    first = cut("portfolio", "const FIRSTDAY=", ",DAY1=") + ";const out=!!FIRSTDAY;"
    live = lambda *d: [[x, 1, 1] for x in d]  # noqa: E731
    got = said(first, [dict(RUN=True, END="2027-01-01", LIVE=live("2026-12-31", "2027-01-01")), dict(RUN=True, END="2027-01-04", LIVE=live("2026-12-31", "2027-01-01", "2027-01-04")),
                       dict(RUN=False, END="2026-12-31", LIVE=live("2026-12-30", "2026-12-31")), dict(RUN=True, END="2027-01-01", LIVE=[])])
    assert got == [True, False, False, False] and "if(!FIRSTDAY)R.push([cap(MONTH)" in PAGE


def test_no_mark_that_reads_as_a_minus_stands_between_two_losses():
    row = cut("portfolio", "const nowRow=", "const now3=")
    assert "ix='market'" in row and "INDEXED(id,y)?'index':'market'" in PAGE and "MKI" not in row and "key mkt" not in row and ".now dd .key" not in CSS


def test_what_the_other_months_lost_is_counted_from_the_months_before_rounding():
    """-0.2, +0.7 and -9.9: "lost 9%" stood beside the quarter's -9.5%."""
    piece = cut("portfolio", "const STRETCH=", "\n") + ";const out=[STRETCH.from,STRETCH.n,+STRETCH.rest.toFixed(1)];"
    out = [["2026-01", "", -.2], ["2026-02", "", .7], ["2026-03", "", -9.9], ["2026-04", "", 18.8]]
    made = [["2026-01", "", "", "", -.2123], ["2026-02", "", "", "", .6951], ["2026-03", "", "", "", -9.8934], ["2026-04", "", "", "", 18.778]]
    case = dict(OUT=out, F={"made": made}, OUTY="2026", END="2027-01-01")
    assert said(piece, [case, case | {"F": {"made": []}}], SAY + "const YR4=s=>s.slice(0,4);") == [["M04", 3, -9.5]] * 2 and "flat(STRETCH.rest)}%" in PAGE


def test_a_practice_portfolio_says_from_and_to_which_close_it_is_counted():
    """Its December ran from the close of the 1st to that of the 31st, not to 1 January: the Nifty 500 in its file, -2.4989%, is that of these two closes."""
    days = pd.bdate_range("2026-10-01", "2027-02-26")
    worth, T = pd.Series(100.0, index=days), pd.Timestamp
    assert portfolio.practice_days(worth, pd.Period("2026-12", "M"), 1) == (T("2026-12-01"), T("2026-12-31"))
    assert portfolio.practice_days(worth, pd.Period("2027-01", "M"), 1) == (T("2026-12-31"), T("2027-01-29"))           # bought at the last close of the month before
    assert portfolio.practice_days(worth, pd.Period("2026-09", "M"), 1) is None
    assert "PEND[0]?', to\\u00a0'+DY(PEND[0]):'')" in PAGE and "each month counts from its first day" not in PAGE


def test_days_on_the_phone_name_their_month_once():
    """"N, 1 D, 31 D, 1st" stood under the columns."""
    piece = cut("portfolio", "const lab3=", "\n") + "\nconst out=monthOnce(L,i=>i*10,0);"
    got = said(piece, [dict(L=["Nov", "1\u00a0Dec", "31\u00a0Dec", "1\u00a0Jan"]), dict(L=["Oct", "Nov"])], "const NARROW='n',T=(x,y,t,c,a,o)=>`[${x} ${t}${o?' narrow':''}]`;")
    assert got == ["[15 Dec][30 Jan narrow]", ""] and "'1st'" not in PAGE and "xs:lab1," in PAGE


def test_the_words_of_the_small_finds():
    for now in ("'delivery only since '+", "'Change to '+DY(LIVE0)", "'Change since '+DY(LIVE0)", "'Change since bought'", 'POINT+\' a day to read the Momentum 50 too, NSE’s index of 50 strong shares.\'', "'Past its limit: '+r.out",
                "then the ones held longest.", "'The one held longest stands first.'"):
        assert now in PAGE, now
    for old in ("trading limited since", "'of it to '", "'of it since'", "(touch?'':' the picture')"):
        assert old not in PAGE, old


def test_by_night_the_years_before_have_a_line_round_them():
    """The card alone: the strip under it is one ground over all the years (S453)."""
    assert "@media (prefers-color-scheme:dark){.card.before.night{border:1.25px solid var(--edge)}}" in CSS and "nightline" not in PAGE + CSS
