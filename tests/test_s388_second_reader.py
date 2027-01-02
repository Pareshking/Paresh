"""S388, the second reader: what the new pages say on other days than the one they were built on: a new year, a deep fall, a list that is mostly
cash, none, one or all of a group, a file that is a day late. One test per kind of fault. The sentences are cut out of the pages' own scripts and
run as they stand there."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.lib import stock_words

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
NODE = shutil.which("node")
THEME = (ROOT / "static" / "newlook" / "theme.js").read_text(encoding="utf-8")
WORDS = THEME[:THEME.index("/* ---------- chart frame")]                   # the site's own numbers, days and "and"
T = pd.Timestamp


def cut(page: str, first: str, last: str) -> str:
    """The piece of a page's script from `first` up to `last`, which must both be there."""
    script = (PAGES / page / "page.js").read_text(encoding="utf-8")
    at = script.index(first)
    return script[at:script.index(last, at + len(first))]


def said(piece: str, asked: list, before: str = "") -> list:
    """What `piece` makes of each case: a case is a list of [name, value] and the piece ends in an expression called `out`."""
    if NODE is None:
        pytest.skip("node is not installed")
    js = f"""const CASES={json.dumps(asked)},CODE={json.dumps(before + piece)},WORDS={json.dumps(WORDS)};
const matchMedia=()=>({{matches:false}}),document={{}};
console.log(JSON.stringify(CASES.map(c=>new Function('matchMedia','document','CASE',WORDS+'\\n{{const '+Object.keys(c).map(k=>k+'=CASE['+JSON.stringify(k)+']').concat('_=0').join(',')+';'+CODE+'\\nreturn out}}')(matchMedia,document,c))))"""
    done = subprocess.run([NODE, "-e", js], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return json.loads(done.stdout.strip().splitlines()[-1])


# ── none, one, both, all ──────────────────────────────────────────────────────

def test_none_one_and_all_that_rose_or_fell():
    got = said(cut("portfolio", "const UPDN=", "\n") + "\nconst out=UPDN(u,d,n);",
               [dict(u=0, d=0, n=20), dict(u=20, d=0, n=20), dict(u=0, d=20, n=20), dict(u=19, d=1, n=20), dict(u=0, d=3, n=4), dict(u=1, d=0, n=1)])
    assert got == ["None has moved", "All 20 have risen", "All 20 have fallen", "19 have risen and 1 has fallen", "none has risen, 3 have fallen and 1 stands where it was", "It has risen"]


def test_a_count_of_nothing_is_none_on_every_page():
    """num(0) is the word "no", which is true for a script: `num(x)||'none'` never says none."""
    for f in PAGES.glob("*/page.js"):
        assert not re.search(r"num\((?:[^()]|\([^()]*\))*\)\|\|'[Nn]one'", f.read_text(encoding="utf-8")), f.parent.name


def test_fewer_than_twenty_pass_the_filters():
    piece = cut("actions", "few20=", ";\n  return`<section id=\"moves\"")
    got = said("let " + piece + ";const out=few20;", [dict(p=p, I=[0] * i, since="1 January") for p, i in ((20, 5), (0, 0), (1, 1), (2, 2), (5, 0), (9, 3))])
    assert got == ["", "No share passes both filters now: the best 20 places are empty.",
                   "Only one share passes both filters now; it is new among the best 20 since 1 January.",
                   "Only two shares pass both filters now; both of them are new among the best 20 since 1 January.",
                   "Only five shares pass both filters now; none of them is new among the best 20 since 1 January.",
                   "Only nine shares pass both filters now; three of them are new among the best 20 since 1 January."]


def test_places_nobody_takes_are_counted_over_all_checks():
    got = said(cut("dashboard", "const places=", "\n") + "\nconst out=places({h:Array(held).fill(0)},leave,come,'would stay');",
               [dict(held=20, leave=1, come=1), dict(held=20, leave=19, come=5), dict(held=5, leave=2, come=0)])
    assert got == ["", " 14 of the 20 places would stay empty: no other share fits the rules, and that money is cash.",
                   " 17 of the 20 places would stay empty: no other share fits the rules, and that money is cash."]


def test_an_index_of_which_none_stands_lower():
    piece = "const out=`" + cut("indices", "${low.length?cap(num(low.length)):'None'}", " ${near.length===1") + "`;"
    assert said(piece, [dict(low=[], n=6), dict(low=[1], n=6), dict(low=[1, 2, 3], n=6)]) == [
        "None of the six is further under its one-year high than a month ago.", "One of the six is further under its one-year high than a month ago.", "Three of the six are further under their one-year high than a month ago."]


# ── a new year ────────────────────────────────────────────────────────────────

def test_a_year_that_is_not_over_is_not_counted_with_the_others():
    piece = "const dt=s=>new Date(s+'T00:00:00Z');" + cut("market", "const yearOf=", "/* the same day some months before */") + \
        "const out=[OPENYEAR,overYears([[2025],[2026],[2027]].filter(r=>r[0]<=+END.slice(0,4))).length,pickYear(YS),deepYear(YS)];"
    piece = piece.replace("const dt=s=>new Date(s+'T00:00:00Z');", "")
    calm, deep = [[2025, -14.0], [2026, -15.0], [2027, -2.0]], [[2025, -14.0], [2026, -15.0], [2027, -24.0]]
    got = said(piece, [dict(END="2026-12-31", YS=calm[:2]), dict(END="2027-01-04", YS=calm), dict(END="2027-01-22", YS=deep), dict(END="2027-06-01", YS=calm)])
    assert got == [[0, 2, 1, 1], [2027, 2, 1, 1], [2027, 2, 1, 2], [2027, 2, 2, 2]]     # early in a year the last whole one, unless this one fell deeper


def test_a_year_of_two_months_is_no_year_won_or_lost():
    from src.newlook.lib import market_figures
    m = pd.period_range("2024-01", "2027-02", freq="M").astype(str)
    got = market_figures.strong_lately(pd.DataFrame({"month": m, "top50": [2.0] * len(m), "nifty500": 1.0}))
    assert (got["years"], got["years_ahead"], [y for y, _ in got["last_years"]], got["running"][0]) == (3, 3, [2025, 2026], 2027)
    assert market_figures.strong_lately(pd.DataFrame({"month": m[:35], "top50": 2.0, "nifty500": 1.0}))["running"] is None      # eleven months count, as in 2010


def test_a_year_that_falls_from_its_first_day_falls_from_the_close_before_it():
    from src.newlook.lib import index_past as ip
    s = pd.Series([90.0, 100, 95, 80, 84], index=pd.to_datetime(["2024-12-31", "2025-12-31", "2026-01-01", "2026-02-02", "2026-03-02"]))
    assert ip.by_year(s, first=2025)["rows"][-1] == [2026, -20.0, -16.0]        # never less than what the year itself has lost


def test_the_first_results_stay_the_first_once_they_are_past(monkeypatch):
    from src.engine import results_calendar as rc
    from src.newlook.figures import market
    cal = pd.DataFrame({"symbol": ["A", "B"], "date": [T("2027-01-11"), T("2027-01-25")], "results": [1, 1]})
    monkeypatch.setattr(rc, "load", lambda: cal)
    monkeypatch.setattr(rc, "fetched_on", lambda: None)            # of these days (S409: one that is not tells no day)
    assert {market.results_ahead(T(d), T("2026-09-30")) for d in ("2027-01-01", "2027-01-22", "2027-02-01")} == {"2027-01-11"}
    got = said(cut("market", "put('nextResults',", ";\n").replace("put('nextResults',", "const out=(") + ";",
               [dict(D=dict(results_next=n), END="2027-01-22") for n in ("2027-01-25", "2027-01-11", None)], "const full=s=>s;")
    assert got[0] == " The first results of the next quarter are announced for 2027-01-25." and got[2] == ""
    assert got[1] == " The first results of the next quarter were due on 2027-01-11; it is counted here once most companies have reported."


def test_a_result_whose_last_day_has_passed_is_not_still_to_come():
    from src.newlook.lib.stock_words import _next_result as n
    assert [n(None, "2027-02-14", d) for d in ("2027-02-12", "2027-02-26")] == ["by 14 February; not announced", "was due by 14 February; we do not have it"]
    assert n("2027-01-20", "2027-02-14", "2027-01-04") == "20 January, announced"


# ── a place, a split, a reason ────────────────────────────────────────────────

def _placed(among: int, passing: int, fails=(), ranked=None) -> dict:
    w: dict = {}
    one = {"k": "tm", "among": among, "pass": passing, "place": 1, "of": 750, "buffer": 90, "held": bool(fails), "ranked": ranked}
    stock_words._place(w, NS(lists=[one], unread=[], who={"kind": "share"}, d={"sec": ["Healthcare", 67, 1, 1], "week": [], "per": [], "q": None},
                             price={"sessions": 300}, sector="Healthcare", still=None, fails=list(fails), day=T("2027-01-22")))
    return w


def test_a_held_share_that_fails_a_filter_is_not_said_to_pass():
    """One sentence for every state (S448): Shyam Metalics, 124th, failed the 50-day filter and was past the 90th place, and the page said neither."""
    w = _placed(25, 460)
    assert w["h5"] == "25th of the 460 shares the rule counts." and w["s5"].startswith("It counts the 460 that pass both filters. The selling limit at 90th is a place among these; among all 750 it is 1st.")
    w = _placed(124, 217, ["average"], 219)
    assert w["h5"] == "124th of the 219 shares the rule counts." and w["s5"].startswith("It counts the 217 that pass both filters, and two more that the portfolio holds: this share is one of them.")
    assert "pass both filters, and one more that the portfolio holds: this share." in _placed(6, 5, ["average"])["s5"] and _placed(1, 1)["h5"] == "The only share the rule counts."


def test_a_split_whose_day_has_passed_is_no_longer_to_come(monkeypatch):
    from src.engine import action_checks
    from src.loaders import nse_prices
    from src.newlook.lib import changes
    row = {"symbol": "A", "ex_date": "2027-01-08", "kinds": ["split"], "factor": .2, "status": "due"}
    monkeypatch.setattr(action_checks, "load_announced", lambda *a: {"rows": [row]})
    monkeypatch.setattr(changes, "checked", lambda day, *a: day)            # the nightly check is of the day
    monkeypatch.setattr(nse_prices, "load", lambda: None)
    assert [changes.table(T(d))[0]["status"].tolist() for d in ("2027-01-01", "2027-02-01")] == [["due"], ["waiting"]]


def test_the_line_a_share_is_past_is_the_one_the_rule_names():
    piece = cut("portfolio", "const crossed=", ";\n") + ";const out=crossed(h);"
    F = {"rules": {"place": 90, "price": 20}}
    got = said(piece, [dict(F=F, h=dict(st="sell", hi=hi, o=[1, 2, o], rule=r)) for hi, o, r in ((-22.0, 8, "price"), (-11.5, None, "average"), (-3.0, 108, "place"))],
               "const flat=v=>Math.abs(v).toFixed(1),F0={rules:{average:200}}," + cut("portfolio", "UNDER=", "/* the same rule").replace("F.rules", "F0.rules") + ";")
    assert got == ["22.0% below its one-year high", "below its 200-day average", "below 90th place"]


# ── a list that is mostly cash ────────────────────────────────────────────────

def test_parts_of_the_money_are_of_all_of_it():
    cash = said(cut("dashboard", "const CASH=", "\n") + "\nconst out=CASH(L);", [dict(L=dict(h=[dict(w=8.0)] * 5)), dict(L=dict(h=[]))])
    assert cash == [60, 100]
    small = said("const smallOf=r=>r[2]+r[3]," + cut("portfolio", "SZ=MO?", "/* of all its money") + ";const out=SNOW;",
                 [dict(MO=dict(size=[[0, 0, 20, 15], [50, 32, 10, 8]]), F=dict(money=dict(shares=m, cash=100 - m))) for m in (100, 40)])
    assert small == [18, 7.2]


def test_the_months_are_named_when_not_all_are_listed():
    piece = "let h=H;" + cut("dashboard", "const s0=dt(L.start)", "  $('#h-list').textContent=h;") + "const out=h;"
    H = "Behind the market in November, ahead in December and January; ahead so far in February."
    got = said(piece, [dict(H=H, L=dict(start=s), D=dict(as_of="2027-02-01"), done=[0] * 3, part={"k": 1}, over=False) for s in ("2026-09-30", "2026-11-02")])
    assert got == ["The last three months: behind the market in November, ahead in December and January; ahead so far in February.", H]


# ── a list that holds no share ────────────────────────────────────────────────

def test_a_list_that_sold_all_its_shares_has_not_just_begun():
    from src.newlook.lib.systems import System
    trades = pd.DataFrame({"Action": ["BUY", "SELL", "SELL", "SELL"], "Period Start": [T("2026-12-31"), T("2026-12-31"), T("2027-01-29"), T("2027-01-29")]})
    none, some = pd.DataFrame({"Symbol": []}), pd.DataFrame({"Symbol": ["A"]})
    at = lambda book, **record: System.emptied.func(NS(book=book, record=record))  # noqa: E731
    assert at(none, tradebook=trades, live_meta={"fill_date": "x"}) == {"day": "2027-01-29", "sold": 2}
    assert at(some, tradebook=trades, live_meta={"fill_date": "x"}) is None and at(none) is None
    e = dict(day="2027-01-29", since="2026-09-30", a=-44.2)
    got = said("const out=INCASH(e);", [dict(e=dict(e, sold=20, b=-43.8)), dict(e=dict(e, sold=1, b=None))])
    plain = [g.replace("\u00a0", " ") for g in got]
    assert "its last 20 shares were sold" in plain[0] and plain[0].endswith("Since 30 September it lost 44.2%; the market lost 43.8%.")
    assert "its last share was sold" in plain[1] and plain[1].endswith("it lost 44.2%.")


def test_no_symbols_make_an_empty_table_with_its_columns():
    from src.newlook.lib import price_to_profit as pp
    empty = pp.table([], NS(quarters=pd.DataFrame({"symbol": ["A"]}), day=T("2027-02-01")))
    assert empty.empty and list(empty.columns) == list(pp.COLUMNS) and {"filed", "without", "quarter"} <= set(empty.columns)


# ── a close or a file that has not arrived ────────────────────────────────────

def test_a_holding_without_the_days_close_is_not_called_past_a_place():
    from src.engine.exit_watch import no_close_reason, rules_at
    from src.newlook.lib import book_figures
    row = pd.Series({"why": no_close_reason(T("2027-01-04")), "room places": None, "vs 52W high %": -1.6})
    assert book_figures.nearest(row, rules_at(T("2027-01-28"))) == ("close", None)
    piece = cut("portfolio", "const crossed=", ";\n") + ";const out=crossed(h);"
    assert said(piece, [dict(F={"rules": {"place": 90, "price": 20}}, END="2027-01-04", h=dict(st="sell", hi=-1.6, o=[27, 26, None], rule="close"))],
                "const flat=v=>Math.abs(v).toFixed(1);") == ["without a close of 4\u00a0January"]
    f = lambda last, kind="ranked": NS(price={"last": last}, day="2027-01-04", who={"kind": kind})  # noqa: E731
    assert [stock_words._mute(f(d)) for d in ("2027-01-01", "2027-01-04")] == [True, False] and not stock_words._mute(f("2020-01-01", "gone"))


def test_dates_that_did_not_arrive_are_not_none_announced(monkeypatch):
    from src.engine import results_calendar
    from src.newlook.figures import dashboard
    monkeypatch.setattr(results_calendar, "load", lambda *a: None)
    assert dashboard.results_ahead(T("2027-01-04"), ["A"]) is None
    monkeypatch.setattr(results_calendar, "load", lambda *a: pd.DataFrame({"symbol": ["B"], "date": [T("2027-01-20")], "purpose": ["Financial Results"], "results": [1]}))
    assert dashboard.results_ahead(T("2027-01-04"), ["A"]) == []


def test_a_page_without_the_counts_of_the_day_says_what_it_does_not_know():
    """The Dashboard's part "strong or weak" when the file of averages and lows has not arrived: no fault, and no verdict from one figure."""
    stubs = """const T={},put=(k,t)=>{T[k]=t},$=()=>({}),f1=(k,x)=>x,ico=()=>'',LATER='Not here yet: ';"""
    dots = {"of": 750, "middle": -20, "usual_middle": -18, "lo": -30, "hi": -8, "as_far_on_pct_of_days": 40, "since": "2021-10"}
    got = said(cut("dashboard", "function usual(v,on){", "/* ---------- sizes:") + ";usual({asOf:'2026-12-31'},null);const out=[T.usualHead,T.usualOne];",
               [dict(D=dict(dots=dict(v=dots), above200=None, lows=None, fear=None, ways12=dict(middle_share_pct=None)))], stubs)
    assert got == [["Only a part of this is known today.", "Not here yet: how many shares are at a one-year low."]]


def test_closes_that_are_overdue_are_said_to_be_late():
    """A day's closes are due by nine the next morning; before that, over a weekend and on a holiday nothing is late."""
    dates = [["2026-12-30", "2026-12-31"], ["2027-01-28", "2027-01-29"]]
    at = lambda last, now, busy=False: dict(last=last, now=now, busy=busy, dates=dates, shut=["2027-01-26"])  # noqa: E731
    got = said("const out=overdue(last,dates,shut,busy,now).replace(/\\u00a0/g,' ');",
               [at("2026-12-31", "2027-01-01T20:00"), at("2027-01-01", "2027-01-04T18:00"), at("2027-01-25", "2027-01-27T08:59"), at("2026-12-31", "2027-01-02T09:00", True),
                at("2026-12-31", "2027-01-02T09:00"), at("2026-12-29", "2026-12-31T10:00"), at("2026-12-29", "2027-01-01T10:00"), at("2027-01-27", "2027-01-29T10:00")])
    assert got[:4] == [""] * 4
    assert got[4] == "<b>Everything below is from Thu 31 Dec.</b> We cannot say what has happened since."
    assert got[5].endswith("A new list is due to be bought at today\u2019s close. We cannot show it until the prices arrive.")
    assert got[6].endswith("A new list was due to be bought on Thu 31 Dec; this is still the old one.") and got[7].endswith("until the prices arrive.")


def test_an_index_a_day_late_has_no_change_to_the_day_of_its_parts():
    from src.newlook.lib import lifting
    days = pd.DatetimeIndex(["2026-12-30", "2026-12-31", "2027-01-01"])
    t = pd.DataFrame({"sector": ["X"], "then": [1.0], "now": [1.1], "worth": [1.0], "outside": [1.0], "weight": [100.0], "change": [10.0], "points": [10.0]}, index=["A"])
    whole, late = (lifting.figures(t, pd.Series([100.0, 105.0, 110.0], index=days)[:end], days[0], days[2]) for end in (days[2], days[1]))
    assert whole["sum"] == [10.0, 10.0] and late["sum"] == [10.0, None]


def test_points_better_or_worse_are_counted_in_words_that_fit():
    got = said(cut("portfolio", "const beat=", "\n") + "\nconst out=beat(v);", [dict(v=v) for v in (19.2, 1.2, -0.7, 0.3)])
    assert got == ["19 points better", "1 point better", "1 point worse", ""]


def test_a_count_of_companies_is_said_once_when_it_did_not_change():
    piece = "const out=[" + cut("sectors", "o.b50[1]===o.b50[0]?`", "],['Place of its middle share'") + "].join(' ');"
    got = said(piece, [dict(o=dict(b50=b)) for b in ([1, 1], [0, 0], [4, 4], [1, 3], [5, 0])])
    assert got == ["1 company, as a month ago", "none of its companies, as a month ago", "4 companies, as a month ago", "3 to 1 company", "0 to 5 companies"]


# ── more than tenfold ─────────────────────────────────────────────────────────

def test_a_thousand_per_cent_has_its_comma():
    assert said("const out=[sg(v),un(v)];", [dict(v=1358.66), dict(v=-999.96), dict(v=12.34)]) == [["+1,358.7%", "1,358.7%"], ["\u22121,000.0%", "1,000.0%"], ["+12.3%", "12.3%"]]
    assert stock_words.sg(1358.66, 1) == "+1,358.7%"


# ── names ─────────────────────────────────────────────────────────────────────

def test_a_name_in_capitals_keeps_its_initials():
    from src.newlook.lib import names
    assert names.full("X", "KNOWLEDGE MARINE (INDIA) LTD") == "Knowledge Marine (India)"
    assert names.full("X", "S.A.L. STEEL LTD.") == "S.A.L. Steel"


def test_two_and_others_are_not_joined_twice():
    got = said("const " + cut("data", "SET=(n,L)=>", ",WHOLE=") + ";const out=SET(3,L);", [dict(L=list("AB")), dict(L=list("ABCDE"))])
    assert got == ["A and B", "A, B, C and others"]
