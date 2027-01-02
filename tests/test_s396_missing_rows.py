"""S396: the approved parts that were lost on the way to the new pages (docs/archive/S388_BUILD/step_17_row_check.md) and stand there again. The
shares, prices and flows are made up here; whether a part is drawn is looked at in a browser by scripts/newlook_check.mjs."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.engine.exit_watch import Rules
from src.newlook.figures import screener, watchlist
from src.newlook.lib import market_figures as mf
from src.newlook.lib import signs

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not here")


def script(page: str) -> str:
    return (PAGES / page / "page.js").read_text(encoding="utf-8")


def part(js: str, start: str, end: str) -> str:
    """The lines of a page's script from the one that begins with `start` to the one before `end`."""
    i = js.index("\n" + start) + 1
    return js[i:js.index("\n" + end, i)]


def run(code: str):
    return json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)


# ── Screener: "What if the months counted otherwise?" opened empty ─────────────

@needs_node
def test_the_fold_of_the_months_is_never_empty():
    """Before the five periods are here it shows the site's own order whole; a weight touched meanwhile says that they are being read, then what they
    say; when they do not come it says so, and asks again at the next touch."""
    js = script("screener")
    own = part(js, "const P5=[1,3", "/* ---------- keeping a wish")
    code = ("const location={pathname:'/screener'},PUT={},put=(k,h)=>{PUT[k]=h},SP={1:'1M',3:'3M',6:'6M',9:'9M',12:'1Y'},M={weights:[10,30,30,20,10],equal:{tm:3}},RULE={buy:2},MI='-',ST=null,pl=(n,a,b)=>n===1?a:b,num=String,orList=a=>a.join(' and '),S={w:null,f:{}},"
            "ROWS={},DATA={lists:{tm:[['A'],['B'],['C']]}},L={k:'tm',rows:['A','B','C'].map((s,i)=>({s,n:s,site:i+1}))},store={set(){}},foldMoved=()=>{},steady=(q,f)=>f(),refocus=()=>{};"
            "let wake,asked=0,answer;const $=q=>q==='#f-order'?{addEventListener:(t,f)=>{wake=f}}:{},document={getElementById:()=>1,activeElement:null},FIGURES={_take:()=>{asked++;return new Promise(r=>{answer=r})}};"
            + own + ";(async()=>{const out=[],see=()=>out.push([PUT.order1.match(/own2\">(.*?)<\\/p>/)[1],/data-do=\"use\" disabled/.test(PUT.order1),asked]);"
            "own();see();wake({target:{open:true}});own();see();TRY=[100,0,0,0,0];months();own();see();"                 # opened, then touched before they are here
            "answer();await 0;await 0;await 0;see();"                                                                   # they did not come
            "months();own();ROWS['~months']={tm:[[1,2,3],[3,2,1],[3,2,1],[3,2,1],[3,2,1]]};answer();await 0;await 0;await 0;see();"     # the second time they did
            "console.log(JSON.stringify(out))})()")
    got = run(code)
    assert got[0][0] == got[1][0] == "This is the order every page uses." and got[0][1] and got[1][2] == 1
    assert got[2] == ["The five periods of every share are being read.", True, 1]                  # asked once, not twice
    assert got[3] == ["The five periods could not be read just now. Try it once more in a minute.", True, 1]
    assert got[4] == ["<b>1 of the strongest 2 would be others:</b> C instead of the open dots.", False, 2]


def test_the_check_in_the_browser_opens_every_fold():
    js = (ROOT / "scripts" / "newlook_check.mjs").read_text(encoding="utf-8")
    assert "opens empty" in js and js.index("await folds(p)") < js.index("--folds') await done()") < js.index("for (const width of [320, 390, 768, 1280])")


# ── Market: the seven signs, foreign money beside the value, the strongest fifth by month ─────────────────────────

DAY = pd.Timestamp("2026-12-31")
SESSIONS = pd.bdate_range("2016-01-04", DAY)


def _line(change: float = .0004, seed: int = 1) -> pd.Series:
    return pd.Series(10000 * np.exp(np.cumsum(np.random.default_rng(seed).normal(change, .01, len(SESSIONS)))), index=SESSIONS)


def _share(now: float, before: float, seed: int = 2) -> pd.Series:
    s = pd.Series(np.random.default_rng(seed).uniform(30, 80, len(SESSIONS)), index=SESSIONS)
    s[SESSIONS < "2026-12-01"] = s[SESSIONS < "2026-12-01"].where(SESSIONS[SESSIONS < "2026-12-01"] < "2026-11-25", before)
    s.iloc[-1] = now
    return s


def _seven(**x):
    """The signs of a made-up evening; x changes what they are counted from."""
    health = pd.DataFrame({"date": pd.date_range("2016-01-31", periods=130, freq="ME").strftime("%Y-%m-%d"), "qualified": np.linspace(.1, .9, 130)})
    nsdl = pd.DataFrame({"date": SESSIONS[1:], "equity_net": 100.0, "exchange_net": 60.0, "primary_net": 40.0})
    f = {"index": _line(), "breadth": pd.DataFrame({"above_200": _share(40, 50), "above_50": _share(66, 51)}), "nsdl": nsdl, "health": health,
         "pass_now": {pd.Timestamp(d): v for d, v in (("2026-09-30", 20.0), ("2026-11-30", 48.0), ("2026-12-31", 30.0))}, "sessions": SESSIONS, "day": DAY} | x
    return signs.seven(**f)


def test_the_seven_signs_say_where_they_stand_and_whether_they_are_there():
    s = _seven()
    r = s["rows"]
    assert set(r) == {"above200", "above10", "few200", "fewpass", "foreign", "jump", "rebound"} and s["on"] == ["2026-09-30", "2026-11-30", "2026-12-31"]
    assert r["few200"]["was"][2] == 40 and r["few200"]["there"] == 1 and r["jump"]["there"] == 1 and r["jump"]["was"][1:] == [51, 66]      # 40 or fewer; 15 more than at the end of November
    assert r["fewpass"]["was"] == [20, 48, 30] and r["fewpass"]["there"] == 1 and s["cut"]["pass"] == 30.0                                # a quarter of the month ends lie at 30 or below
    assert r["foreign"]["was"] == [2100, 2100, 2100] and r["foreign"]["to"] == "2026-12-30" and 2100 <= s["cut"]["flow"] <= 2300           # reported a day after the trade: to the 30th
    assert all(0 <= v["lower"] <= 100 and v["since"] >= 2016 for v in r.values())
    up = (_seven(index=pd.Series(np.linspace(100, 200, len(SESSIONS)), index=SESSIONS)))["rows"]
    assert up["above200"]["there"] == up["above10"]["there"] == 1 and up["rebound"]["was"] == [0, 0, 0] and up["rebound"]["there"] == 0    # at its high, and no jump to it


def test_a_sign_whose_readings_are_missing_is_left_out_and_a_late_one_says_its_day():
    empty = pd.DataFrame(columns=["above_200", "above_50"], index=pd.DatetimeIndex([]), dtype=float)
    r = _seven(breadth=empty, nsdl=None, health=None, pass_now={})["rows"]
    assert set(r) == {"above200", "above10", "rebound"}
    late = _seven(index=_line()[:"2026-12-30"])["rows"]
    assert late["above200"]["to"] == late["above10"]["to"] == "2026-12-30" and late["few200"]["to"] is None
    assert "above200" not in _seven(index=_line()[:"2026-11-30"])["rows"]


def test_the_signs_are_those_of_the_dashboard_of_before():
    """On the files of the site: the same readings, the same yes and no. Foreign money is counted by the day of the trade here, by the day of the report there."""
    from src.engine import dashboard_insights as di
    from src.engine.pit_breadth import load
    from src.loaders import benchmark_store
    from src.ui.views import dashboard_home_view as old
    index, breadth = benchmark_store.read()["nifty500"].dropna(), load("nifty500")
    day = min(index.index[-1], breadth.index[-1])
    index, breadth = index[:day], breadth[:day]
    nsdl, health = (pd.read_csv(ROOT / "data" / n) for n in ("nsdl_fpi_daily.csv", "momentum_health.csv"))
    passes = old._qualify_saved(day)
    new = signs.seven(index, breadth, nsdl, health, {k: v * 100 for k, v in passes.items()}, index.index, day)["rows"]
    was = {x["key"]: x for x in old._signals(health, index, day, di.flows_summary(di.cut_at(nsdl, day), day), {c: breadth[c] for c in ("above_200", "above_50")}, old._load_tests(), passes)}
    for mine, theirs, unit in (("above200", "trend_fast", "%"), ("above10", "trend_slow", "%"), ("rebound", "rebound", "%"), ("few200", "breadth_thin", None), ("jump", "participation_jump", None),
                               *((("fewpass", "qualify", None),) if len(passes) == 3 else ())):
        assert [old.sg(v, unit="%") if unit else f"{v:.0f}%" for v in new[mine]["was"]] == was[theirs]["cells"], mine
        assert bool(new[mine]["there"]) == bool(was[theirs]["on"]), mine


def test_what_passes_is_counted_when_the_nightly_file_is_of_another_evening(monkeypatch, tmp_path):
    day, name = pd.Timestamp("2026-12-31"), "qualified_now.json"
    (tmp_path / name).write_text(json.dumps({"as_of": "2026-12-31", "nifty500": {"2026-09-30": .196, "2026-11-30": .482, "2026-12-31": .334}}))
    monkeypatch.setattr(signs.version, "held", lambda n: tmp_path / n)
    monkeypatch.setattr(signs, "counted", lambda *a: "counted")
    assert list(signs.passing(None, {}, day).values()) == pytest.approx([19.6, 48.2, 33.4])
    assert signs.passing(None, {}, day + pd.Timedelta(days=4)) == "counted"
    (tmp_path / name).write_text("{")
    assert signs.passing(None, {}, day) == "counted"


def test_foreign_money_of_every_thousand_rupees():
    caps = pd.Series({"A": 6e11, "B": 4e11, "C": 9e11})                       # rupees: 60,000 and 40,000 crore
    flow = {"now": {"foreign": 50.0}, "twelve": {"foreign": -400.0}}
    assert mf.of_the_value(caps, ["A", "B"], flow) == pytest.approx({"worth": 100000.0, "of": 2, "now": .5, "twelve": -4.0}, abs=1e-5)
    assert mf.of_the_value(caps, ["A", "D"], flow) is None and mf.of_the_value(caps, ["A"], None) is None and mf.of_the_value(caps.iloc[:0], ["A"], flow) is None


def _record(months: int = 30, last: str = "2026-11") -> pd.DataFrame:
    m = pd.period_range(end=last, periods=months, freq="M").astype(str)
    return pd.DataFrame({"month": m, "top": [2.0, -1.0, 1.0] * (months // 3), "ew": [1.0, 1.0, 1.0] * (months // 3)})


def test_the_strongest_fifth_by_month():
    f = mf.strongest_fifth(_record(), 3.0, DAY)                               # the last close of December: a whole month
    assert f["rows"][0] == ["2024-06", 1.0] and f["rows"][-1] == ["2026-12", 3.0] and not f["part"] and (f["led"], f["of"]) == (11, 31) and f["usual"] == 0
    assert (f["lo"], f["hi"]) == (-2.0, 1.0) and f["month"] == "2026-11"
    assert f["windows"][1] == 0 and f["windows"][3] == pytest.approx((1.02 * .99 * 1.01 - 1.01 ** 3) * 100, abs=1e-3)
    part = mf.strongest_fifth(_record(), 3.0, pd.Timestamp("2026-12-15"))     # a month that is not over is drawn and not counted
    assert part["part"] and len(part["rows"]) == 31 and (part["led"], part["of"]) == (10, 30)
    assert mf.strongest_fifth(_record(), None, DAY)["late"] and mf.strongest_fifth(_record(last="2026-09"), 3.0, DAY) is None and mf.strongest_fifth(None, None, DAY) is None


def test_the_marks_of_the_ranking_are_counted():
    r = pd.DataFrame({"Data Gap": ["", "⏸", "🔴", "🔴⏸"], "FFill %": [0.0, 1.0, 12.0, 29.0]})
    assert mf.without_a_close(r) == {"old": 2, "gap": 2, "of": 4} and mf.without_a_close(r.iloc[:1]) == {"old": 0, "gap": 0, "of": 1}


def test_market_shows_what_it_counts():
    js, html = script("market"), (PAGES / "market" / "page.html").read_text(encoding="utf-8")
    for name in ("sevenSigns", "sevenSay", "moneyWorth", "fifthAnswer", "fifthHow", "fifthLately", "fifthSure"):
        assert f'data-t="{name}"' in html and f"put('{name}'" in js, name
    assert 'id="c-fifth"' in html and "safe('c-fifth',fifth)" in js and "q.average_share_pct" in js
    assert html.count("The sign</th>") == 1 and "not four votes" in js and "better months" not in js.lower()      # one table; the statistician's ruling: one reading, not four
    from src.newlook.figures import market
    assert {"qualified_now.json", "momentum_health_750.csv"} <= set(market.FILES)


# ── the small ones: marks of old or missing closes, places among those that pass, how the indices are counted ─────────────────────────

WORDS = "const MON=['January','February','March','April','May','June','July','August','September','October','November','December'],WD=[],NB='\\u00a0';"


def theme(*names: str) -> str:
    """Lines of theme.js by the name each begins with."""
    js = (ROOT / "static" / "newlook" / "theme.js").read_text(encoding="utf-8")
    return "\n".join(re.search(rf"^const {re.escape(n)}=.*$", js, re.M)[0] for n in names)


def test_a_share_with_old_or_missing_closes_is_marked():
    assert screener.old_prices(None, 0.0) == [] and screener.old_prices(None, np.nan) == [] and screener.old_prices(None, 10.0) == []
    assert screener.old_prices("2026-12-30", 29.0) == ["last close 2026-12-30", "many closes are missing"]


@needs_node
def test_each_new_mark_has_its_sentence_its_line_and_stays_without_profits():
    js = script("screener")
    marks = screener.old_prices("2026-12-30", 29.0)
    said = run(WORDS + theme("dt", "day", "longDay", "NUM") + "const M={asof:'2026-12-31'};" + part(js, "const markSay=", "/* how often it closed") + f"console.log(JSON.stringify({json.dumps(marks)}.map(markSay)))")
    assert [s.replace("\u00a0", " ") for s in said] == [
        "It has no close of 31 December. Its last one is of 30 Dec 2026: its price, its place and every change here are of that day.",
        "More than one close in ten of the last 12 months is missing: its changes, its averages and its place rest on fewer prices."]
    for m in marks:
        assert any(re.search(x, m) for x in re.findall(r"\[/([^/]+)/,'(?:No close|More than one close)", js)), m              # a bar in "How many shares carry a flag"
        assert re.search(re.search(r"b\.marks\.filter\(m=>/(.+?)/\.test", js)[1], m), m                                     # kept on an evening without the results
    assert "put('ages2'" in js and 'data-t="ages2"' in (PAGES / "screener" / "page.html").read_text(encoding="utf-8")


@needs_node
def test_the_buttons_to_new_highs_and_lows_count_right():
    of = run("const nk=String;" + part(script("screener"), "const freshBtns=", "function folds1") + "console.log(JSON.stringify([[0,0],[1,0],[0,1],[128,147]].map(a=>freshBtns(...a).replace(/<[^>]+>/g,'|'))))")
    assert of == ["", "||Show the one new high in the table||", "||Show the one new low in the table||", "||Show the 128 new highs in the table||Show the 147 new lows||"]


def _list(**x):
    """A paper list with only what the Screener asks of it."""
    return NS(**{"book": pd.DataFrame(), "emptied": None, "system": "750", "rules": Rules()} | x)


def test_a_list_that_sold_everything_is_read_and_holds_none():
    sold = screener.book_of(_list(emptied={"day": "2008-10-31", "sold": 3}))
    assert sold is not None and not len(sold) and set(sold["Symbol"]) == set() and dict(zip(sold["Symbol"], sold["Entry Date"])) == {}
    assert screener.book_of(_list()) is None                                                    # no shares and no sale: it could not be read
    held = pd.DataFrame({"Symbol": ["A"], "Entry Date": [pd.Timestamp("2026-12-01")]})
    assert screener.book_of(_list(book=held)) is held


@needs_node
def test_none_less_dear_is_said_as_none():
    js = script("market")
    said = re.search(r"\$\{S3\.less_pct[^}]*\} in 100", js)[0]
    assert run(f"console.log(JSON.stringify([0,7].map(v=>{{const S3={{less_pct:v}};return`{said}`}})))") == ["none in 100", "7 in 100"]


def _ranking():
    """Five shares: B is under its 50-day average and held, C is too far below its high, E has no close of the day."""
    return pd.DataFrame({"Symbol": list("ABCDE"), "Rank": [1, 2, 3, 4, 5], "Above 50 EMA": [True, False, True, True, True], "Near 52W High": [True, True, False, True, True],
                         "Above 200 EMA": [True] * 5, "Data Gap": ["", "", "", "", "⏸"]})


def test_the_watchlist_has_the_place_among_those_that_pass():
    y = _list(ranking=_ranking(), book=pd.DataFrame({"Symbol": ["B"]}), rules=Rules(exit_ema=200))
    assert watchlist.among_passing(y) == {"A": 1, "B": 2, "D": 3}                               # a held share keeps its place until the line that sells it
    assert watchlist.among_passing(_list(ranking=_ranking(), emptied={"day": "x"})) == {"A": 1, "D": 2}


@needs_node
def test_the_watchlist_says_the_place_or_what_fails():
    js = script("watchlist")
    code = theme("NUM", "ord", "and") + "const D={rules:{below_high:20}},D50='50-day average';" + part(js, "const passing=", "/* above or below an average")
    got = run(code + "console.log(JSON.stringify([[{among:85,close:9,e50:8,plan:[]},5],[{among:0,close:7,e50:8,plan:[]},26],[{among:0,close:9,e50:8,plan:[]},20],[{among:0,close:9,e50:8,plan:[]},1]].map(a=>passing(...a).join(' '))))")
    assert got == ["85th; the rule buys only shares within 20% of their high and above their 50-day average", "No place: it stands more than 20% below its high and below its 50-day average",
                   "No place: it stands more than 20% below its high", "No place: it is too young to have a one-year high"]
    assert "['Among those the rule counts',...passing(z,dn)]" in js


def test_the_file_has_the_places_among_those_that_passed_before(monkeypatch):
    from src.ui.views import ranking_view
    days = pd.bdate_range(end="2026-12-31", periods=420)
    px = pd.DataFrame(100 * np.exp(np.cumsum(np.random.default_rng(5).normal(.0006, .02, (420, 30)), axis=0)), index=days, columns=[f"S{i:02d}" for i in range(30)])
    px.loc[px.index[:-70], "S29"] = np.nan                                                      # listed 70 days ago: no place before
    ranking = pd.DataFrame({"Symbol": px.columns, "Rank": range(1, 31)})
    got, before = screener.passed_before(NS(prices=px, ranking=ranking)), ranking_view.qualified_trail(px, ranking)
    assert sum(v is not None for r in got.values() for v in r) > 20
    for s in px.columns:
        assert got.get(s, [None] * 4) == [before[f"{m}m"].get(s) for m in (1, 2, 3, 6)], s
    assert "Place of those that passed ${t} ago" in script("screener") and "r.ago[L.k]?.[2+i]" in script("screener")


def test_the_indices_are_added_up_as_the_owner_decided_and_the_guide_says_how():
    import importlib.util
    spec = importlib.util.spec_from_file_location("screener_earnings", ROOT / "scripts" / "screener_earnings.py")
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    assert set(made.LEFT_OUT) == mf.NOT_ADDED
    for page in ("market", "indices"):
        assert "- mf.NOT_ADDED" in (ROOT / "src" / "newlook" / "figures" / f"{page}.py").read_text(encoding="utf-8"), page
    guide, indices = script("guide"), (PAGES / "indices" / "page.html").read_text(encoding="utf-8")
    answer = guide[guide.index("['counting','How are the indices counted?'"):guide.index("['before2021',")]
    for words in ("dividends are not in it", "On 31 March 2021", "Tata Motors", "Rajesh Exports", "Without finance", "#points"):
        assert words in answer, words
    assert 'href="guide#counting"' in indices and "Rajesh Exports" in indices and "counting:'" in guide
