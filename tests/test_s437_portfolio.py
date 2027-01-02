"""S437, S438, S439 on Portfolio (owner, 2 January 2027): spans stand once, as figures, in the head of a table; a reading says what each of its figures counts, and the
selling rule is told in the order it is used; no name or mark stands out by a fixed rule."""
from __future__ import annotations

import re

import pytest

from tests.test_s388_second_reader import PAGES, cut, said

PAGE = (PAGES / "portfolio/page.js").read_text(encoding="utf-8")
SMALL = ("const NA='\u2013',YO='y',MK='m',I2='i',pad=v=>v,rnd=(v,p=1)=>Math.abs(v).toFixed(p),sp=(v,p=1)=>(v>0?'+':v<0?'-':'')+Math.abs(v).toFixed(p),sg=v=>v==null?NA:sp(v)+'%',"
         "day=d=>d,LD=d=>d,DY=d=>d,longDay=d=>d,KEY={L:'ful',A:'hat',B:'hol'};")


# ── S437: a span once, in the head ────────────────────────────────────────────

def test_spans_stand_in_the_heads_as_figures():
    assert PAGE.count("""<div role="columnheader">6M${wide(', points')}</div><div role="columnheader">1M</div>""") == 2
    assert "'Place 1M ago'" in PAGE and "'Place 3M ago'" in PAGE
    for old in ("Six months${", ">Last month<", "'Place a month ago'", "'Place three months ago'", "'From the close of '+LD(r[0])", "' now')", "; market ${pc("):
        assert old not in PAGE, old


def test_a_share_without_a_place_that_day_is_new_unless_it_was_held_then():
    piece = cut("portfolio", "const noPlace=", ";\n") + ";const out=[noPlace(r,0),noPlace(r,1)];"
    row = lambda bought: [0, 0, 0, 0, bought]  # noqa: E731
    days = {"placedays": ["2026-10-01", "2026-12-01", "2027-01-01"]}
    assert said(piece, [dict(F=days, r=row("2026-12-31")), dict(F=days, r=row("2026-11-02")), dict(F=days, r=row("2026-06-01")), dict(F={}, r=row("2026-06-01"))]) == [
        ["new", "new"], ["new", "no place"], ["no place", "no place"], ["new", "new"]]


# ── the selling rule (the owner, 10:55): the 200-day average alone, the 50-day one beside the share that it keeps ────────────────────────────

def test_the_rule_is_told_by_the_average_that_decides():
    got = said(cut("portfolio", "const RULE=", "/* the same rule") + ";const out=[RULE(),UNDER];", [dict(F=dict(rules=dict(place=90, price=20, average=200)))], "const ord=n=>n+'th';")
    assert got == [["past 90th place of those that pass both filters; more than 20% below its one-year high; or below its 200-day average",
                    "below its 200-day average"]]
    assert not re.search(r"both (its|their) averages|averages, of|unless it is above|not above its", PAGE)


def test_the_reasons_of_the_trades_name_the_same_average():
    from src.newlook.figures import portfolio
    from src.newlook.lib import record
    assert portfolio.in_short(record.because("Trend Breakdown (< 200 EMA)")) == "below its 200-day average"
    assert portfolio.in_short("below its 200-day average and not above its 50-day one") == "below its 200-day average"
    assert portfolio.in_short("below its 50-day average") == "below its 50-day average" and portfolio.in_short("out of the best 40, place 83") == "out of the best 40, place 83"
    source = (PAGES.parents[2] / "src/newlook/figures/portfolio.py").read_text(encoding="utf-8")
    assert 'out["trades"] = [[*r[:7], in_short(r[7]), r[8]]' in source
    # and the sentence that counts them speaks of their averages, both times
    piece = "const by=(a,k,v)=>{const m=new Map;a.forEach(r=>m.set(k(r),(m.get(k(r))||0)+v(r)));return[...m].sort((x,y)=>y[1]-x[1])},why=r=>r[7],LD=d=>d,many=(n,a)=>n+' '+a+'s';" + cut("portfolio", "const rulesLine=", "const recordPart=") + ";const NEWDAY='2026-12-31',out=rulesLine();"
    row = [0, 0, "2027-01-29", 0, 0, 0, 0, "below its 200-day average, its own one"]
    assert said(piece, [dict(OLDS=[], NEWS=[row] * 2)]) == ["Since 2026-12-31 2 sales, both below their 200-day average, their own one."]


def test_the_shorter_average_is_told_beside_the_share_that_it_keeps():
    """Below the 200-day average and above the 50-day one a share stays (exit_watch.assess); its distance is then to the 50-day one, and stood under "Above its 200-day average"."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import portfolio
    rules = NS(exit_ema=200)
    assert [portfolio.kept_by({"EMA line": line, "status": st}, rules) for line, st in (("50D EMA", "clear"), ("200D EMA", "clear"), ("50D EMA", "sell"), (None, None))] == [50, None, None, None]
    near = "const PAST=[],UNDER='below its 200-day average'," + cut("portfolio", "NEAR=F.held?", ";\n") + ";const out=NEAR[2];"
    held = lambda **k: dict(F=dict(rules=dict(price=20), held=[dict(s="A", hi=-2, rule="average", room=3.1, **k)]))  # noqa: E731
    assert said(near, [held(kept=50), held(kept=None)]) == ["below its 50-day average, which keeps it now", "below its 200-day average"]
    assert "-day one, which keeps it</small>`" in PAGE and "`Above its ${F.rules.average}-day average`" in PAGE


# ── S438: every figure of a reading has its words ─────────────────────────────

def test_the_reading_of_a_day_says_points_and_of_how_many_days():
    piece = "const L=rows,F={last:{over:[4,20]}},lead=(i,k)=>L[i][k===4?4:5];const o={" + cut("portfolio", "    tip:i=>({h:day(L[i][0]", "    how:'one bar is one trading day") + "};const t=o.tip(0),out=[t.h,...t.r.map(r=>r[1]+' '+r[2])];"
    got = said(piece, [dict(rows=[["Fri", -.5, -.1, -.4, -4.2, None]]), dict(rows=[["Mon", 2.0, 0, 2.0, 1, -3]]), dict(rows=[["Tue", .1, .1, .01, None, None]])], SMALL)
    assert got == [["Fri: 0.4 points behind", "-0.5% the portfolio", "-0.1% the market", "-4.2 points over 4 days"],
                   ["Mon: 2.0 points ahead", "+2.0% the portfolio", "0.0% the market", "+1.0 points over 4 days", "-3.0 points over 20 days"],
                   ["Tue: level", "+0.1% the portfolio", "+0.1% the market"]]


@pytest.mark.parametrize("words", ["'points '+SO,'ful'", "'points before costs','ful'", "'costs of buying and selling'", "'points to '+day(GAP),'pal'", "its largest sectors',r:", "'back at its old high']",
                                   "', from the high so far',r:", "' random portfolios'),r:", "'the middle random one'", "'90 of 100 of them'", "'January’s shares, left alone'", "[r[3],'m',OWN[L](r[0])]"])
def test_figures_of_readings_have_words(words):
    assert words in PAGE


def test_what_a_day_of_trading_carries_is_said_in_every_reading():
    assert PAGE.count("'could be sold in one day'") == 2 and "'in one day'" not in PAGE


def test_the_strip_of_a_year_gives_the_rule_its_own_figure():
    """The readings of 2022 to 2025 gave the middle list and the range, but not what the portfolio made."""
    piece = "const o={" + cut("portfolio", "const read=i=>({h:short3(NMS[i])", "\n  fr('c-luck'").replace("const read=", "read:").rstrip().rstrip(";") + "};const t=o.read(0),out=[t.h,...t.r.map(r=>r[1]+' '+r[2]),t.r[0][3]];"
    row = [0, 0, -1.7, -6, 0, 6.2, 0, 19.9]
    assert said(piece, [dict(NMS=["2022"], BT=["beat 15 of 100"], R=[row], B=dict(live_to="a"), END="a")], SMALL + "const " + cut("portfolio", "short3=", ";/*") + ";") == [
        ["2022: beat 15 of 100 random portfolios", "-1.7% the portfolio", "+6.2% the middle random one", "-6.0% to +19.9% 90 of 100 of them", "ful"]]


# ── S439: nothing stands out by a fixed rule ──────────────────────────────────

def test_every_sector_of_a_reading_has_the_same_sign():
    piece = "const LM=i=>'L',NOUT=0,o={" + cut("portfolio", "tip:i=>({h:LM(i)+', its largest", "\n    how:'one column is the portfolio").rstrip().rstrip(",") + "};const out=o.tip(0).r.map(r=>[r[0],r[2]]);"
    assert said(piece, [dict(A=[["a", 5], ["b", 40], ["c", 0], ["d", 20], ["e", 30]])], SMALL) == [[["y", "b"], ["y", "e"], ["y", "d"]]]


def test_all_practice_portfolios_that_wait_are_named():
    """One of them, the best mix, stood out by its name in the code."""
    piece = cut("portfolio", "const PRNAME=", ";\n") + ";" + cut("portfolio", "const practiceLine=", ";\n") + ";const out=practiceLine();"
    P = lambda *w: dict(F=dict(practice=dict(rows=[], waiting=list(w))))  # noqa: E731
    got = said(piece, [P("Mid lookback, 25 names (from Jan 2027)", "Long lookback, 20 names (from Jan 2027)", "Best mix (from Feb 2027)"), P("Best mix (from Jan 2027)"), P()],
               "const num=n=>['no','one','two','three'][n],cap=s=>s[0].toUpperCase()+s.slice(1),many=(n,a,b)=>num(n)+' '+(n===1?a:b),MON=['January','February'];")
    assert got == ["No practice portfolio has a finished month yet. Three more wait for their first finished month: “25 shares, middle look back” and “20 shares, long look back”, from January 2027; “Best mix”, from February 2027.",
                   "No practice portfolio has a finished month yet. One more waits for its first finished month: “Best mix”, from January 2027.", "No practice portfolio has a finished month yet."]
