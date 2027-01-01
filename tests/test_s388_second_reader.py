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
        "None of the six stands lower than a month ago.", "One of the six stands lower than a month ago.", "Three of the six stand lower than a month ago."]


# ── a new year ────────────────────────────────────────────────────────────────

def test_a_year_that_is_not_over_is_not_counted_with_the_others():
    piece = "const dt=s=>new Date(s+'T00:00:00Z');" + cut("market", "const yearOf=", "/* the same day some months before */") + \
        "const out=[OPENYEAR,overYears([[2025],[2026],[2027]].filter(r=>r[0]<=+END.slice(0,4))).length,pickYear(YS),deepYear(YS)];"
    piece = piece.replace("const dt=s=>new Date(s+'T00:00:00Z');", "")
    calm, deep = [[2025, -14.0], [2026, -15.0], [2027, -2.0]], [[2025, -14.0], [2026, -15.0], [2027, -24.0]]
    got = said(piece, [dict(END="2026-12-31", YS=calm[:2]), dict(END="2027-01-04", YS=calm), dict(END="2027-01-22", YS=deep), dict(END="2027-06-01", YS=calm)])
    assert got == [[0, 2, 1, 1], [2027, 2, 1, 1], [2027, 2, 1, 2], [2027, 2, 2, 2]]     # early in a year the last whole one, unless this one fell deeper


def test_a_year_that_falls_from_its_first_day_falls_from_the_close_before_it():
    from src.newlook.lib import index_past as ip
    s = pd.Series([90.0, 100, 95, 80, 84], index=pd.to_datetime(["2024-12-31", "2025-12-31", "2026-01-01", "2026-02-02", "2026-03-02"]))
    assert ip.by_year(s, first=2025)["rows"][-1] == [2026, -20.0, -16.0]        # never less than what the year itself has lost


def test_the_first_results_stay_the_first_once_they_are_past(monkeypatch):
    from src.engine import results_calendar as rc
    from src.newlook.figures import market
    cal = pd.DataFrame({"symbol": ["A", "B"], "date": [T("2027-01-11"), T("2027-01-25")], "results": [1, 1]})
    monkeypatch.setattr(rc, "load", lambda: cal)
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

def _placed(among: int, passing: int, fails=()) -> str:
    from src.newlook.lib import stock_words
    w: dict = {}
    one = {"k": "tm", "among": among, "pass": passing, "place": 1, "of": 750, "buffer": 90}
    stock_words._place(w, NS(lists=[one], unread=[], who={"kind": "share"}, d={"sec": ["Healthcare", 67, 1, 1], "week": [], "per": [], "q": None},
                             price={"sessions": 300}, sector="Healthcare", still=None, fails=list(fails), day=T("2027-01-22")))
    return w["h5"]


def test_a_held_share_that_fails_a_filter_is_not_said_to_pass():
    assert _placed(25, 460) == "25th of the 460 that pass both filters."
    assert _placed(1, 5, ["average"]) == _placed(6, 5).replace("6th", "1st") == "1st of those that pass both filters and the held ones the rule keeps."
    assert _placed(1, 1) == "The only one that passes both filters."


def test_a_split_whose_day_has_passed_is_no_longer_to_come(monkeypatch):
    from src.engine import action_checks
    from src.loaders import nse_prices
    from src.newlook.lib import changes
    row = {"symbol": "A", "ex_date": "2027-01-08", "kinds": ["split"], "factor": .2, "status": "due"}
    monkeypatch.setattr(action_checks, "load_announced", lambda: {"rows": [row]})
    monkeypatch.setattr(nse_prices, "load", lambda: None)
    assert [changes.table(T(d))[0]["status"].tolist() for d in ("2027-01-01", "2027-02-01")] == [["due"], ["waiting"]]


def test_the_line_a_share_is_past_is_the_one_the_rule_names():
    piece = cut("portfolio", "const crossed=", ";\n") + ";const out=crossed(h);"
    F = {"rules": {"place": 90, "price": 20}}
    got = said(piece, [dict(F=F, h=dict(st="sell", hi=hi, o=[1, 2, o], rule=r)) for hi, o, r in ((-22.0, 8, "price"), (-11.5, None, "average"), (-3.0, 108, "place"))],
               "const flat=v=>Math.abs(v).toFixed(1);")
    assert got == ["22.0% below its one-year high", "below both its averages", "below 90th place"]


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


# ── names ─────────────────────────────────────────────────────────────────────

def test_a_name_in_capitals_keeps_its_initials():
    from src.newlook.lib import names
    assert names.full("X", "KNOWLEDGE MARINE (INDIA) LTD") == "Knowledge Marine (India)"
    assert names.full("X", "S.A.L. STEEL LTD.") == "S.A.L. Steel"


def test_two_and_others_are_not_joined_twice():
    got = said("const " + cut("data", "SET=(n,L)=>", ",WHOLE=") + ";const out=SET(3,L);", [dict(L=list("AB")), dict(L=list("ABCDE"))])
    assert got == ["A and B", "A, B, C and others"]
