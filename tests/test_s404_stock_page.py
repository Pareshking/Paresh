"""S404: what the stock page draws and says for the shares that are not like most: a quarter that stands as filed, a deep loss, a year without sales,
a figure wider than its bar. The page's own script (static/newlook/pages/stock/page.js) is run in node over made-up shares, and its pictures are
measured: where a bar ends, where a word stands."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.lib import past_prices, rule_numbers

RN = {**rule_numbers.rule_figures(pd.Timestamp("2026-12-31")), "drawn": past_prices.DRAWN}

NEW = Path(__file__).resolve().parents[1] / "static" / "newlook"
NODE = shutil.which("node")
THEME, PAGE = (NEW / "theme.js").read_text(encoding="utf-8"), (NEW / "pages" / "stock" / "page.js").read_text(encoding="utf-8")
WORDS = THEME[:THEME.index("/* ---------- chart frame")]
DRAWS = THEME[THEME.index("/* ---------- drawing: small pieces of SVG"):THEME.index("/* the shares the reader ticked")]
HALO = next(t for t in THEME.splitlines() if t.startswith("const HALO="))
ALL = PAGE[:PAGE.index("HOLD='figure.viz")]                 # every function of the page, before the first of them is called

# A page without a browser: every element there is, none of them drawn; a picture is caught on its way to frame() (theme.js).
BROWSER = r"""
const PIC={},SEEN=new Map,stub=s=>{const e={id:/^#[\w-]+$/.test(s)?s.slice(1):'',dataset:{},children:[],childNodes:[],clientWidth:220,hidden:false,style:{setProperty(){},removeProperty(){}},
  classList:{add(){},remove(){},toggle(){},contains:()=>false},setAttribute(k,v){e[k]=v},getAttribute:k=>e[k]??'x',closest:q=>at(s+'<'+q),querySelector:q=>at(s+' '+q),querySelectorAll:()=>[],
  getBoundingClientRect:()=>({left:0,right:0,top:0,width:0,height:0}),getClientRects:()=>[]};for(const k of ['append','prepend','after','before','remove','replaceChildren','removeAttribute','addEventListener','insertAdjacentHTML'])e[k]=()=>{};
  e.toggleAttribute=(k,v)=>{e[k]=!!v};Object.defineProperty(e,'parentElement',{get:()=>at(s+'<')});return e},at=s=>SEEN.get(s)??SEEN.set(s,stub(s)).get(s);
const document={querySelector:at,querySelectorAll:s=>[at(s)],createElement:at,getElementById:i=>at('#'+i)},matchMedia=()=>({matches:false,addEventListener(){}}),location={search:'',href:'http://x.y/stock'},history={},
  getComputedStyle=()=>({paddingLeft:'50',paddingRight:'50',paddingTop:'0',paddingBottom:'0'}),QUEUE={do(){},later(){}},mine=new Set,frame=(h,o)=>{PIC[h.id]=o};
const told=n=>at(`[data-t="${n}"]`).innerHTML??'';
/* every word and bar of a picture, where it stands */
const seen=(id,w,g=0)=>{const o=PIC[id],d=o.draw(w,g),a=t=>Object.fromEntries([...t.matchAll(/([\w-]+)="([^"]*)"/g)].map(m=>[m[1],m[2]]));
  return{w,h:d.h,texts:[...d.svg.matchAll(/<text ([^>]*)>([^<]*)</g)].map(([,t,s])=>({...a(t),x:+a(t).x,y:+a(t).y,t:s})),
    bars:[...d.svg.matchAll(/<rect ([^>]*)\/>/g)].map(([,t])=>{const q=a(t);return{...q,x:+q.x,y:+q.y,w:+q.width,h:+q.height}}),svg:d.svg,tip:[...Array(o.n).keys()].map(o.tip),table:o.table,how:o.how??o.turns,cap:o.cap}};
"""


def page(figures: dict, ask: str):
    """What `ask`, run behind the page's own functions, returns."""
    if NODE is None:
        pytest.skip("node is not installed")
    js = f"{BROWSER}\nconst FIGURES={json.dumps({"rn": RN, **figures})};\n{{{WORDS}\n{DRAWS}\n{HALO}\n{{{ALL}\nconsole.log(JSON.stringify((()=>{{{ask}}})()))}}}}"
    done = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr[-1200:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def quarter(e: str, eps: float, ex: float | None = None, **k) -> dict:
    """A quarter with a profit a share as filed and one of its business; ten shares to the rupee crore."""
    ex = eps if ex is None else ex
    return {"e": e, "a": None, "sales": 1000, "net": eps * 10, "x": ex * 10, "oi": round((eps - ex) * 10, 2), "asfiled": False, "eps": eps, "ex": ex, "m": eps, "mx": ex, "op": 200, "pbt": eps * 13} | k


ENDS = [f"{y}-{d}" for y in (2024, 2025, 2026) for d in ("03-31", "06-30", "09-30", "12-31")][2:11]           # nine quarters, to September 2026


def share(q: list[dict], years: list[dict] = (), lender: bool = False, **data) -> dict:
    d = {"d0": "2024-01-01", "px": [], "per": [], "bars": [], "week": [], "stuck": [], "cash": [], "own": [], "rd": [], "mv": [], "q": q, "y": list(years), "tr": [], "times": [], "first": None, "ath": None, "hi": None}
    return {"as_of": "2026-12-31", "co": "AAA", "code": "AAA", "kind": "ranked", "due": None, "DATA": {"AAA": d | data}, "META": {"ttm": "September 2026", "new_rules": True},
            "W": {"AAA": {"lender": lender, "full": "A made-up share", "sector": "its sector", "sec1": "chemicals", "notes": [], "codes": ["AAA", "chemicals", "500"], "when": [], "k2": ""}}}


def width(t: str, size: float = 16) -> float:
    """A word in the site's letters, as measured in the browser on 1 January 2027: a figure of 16 px is 9.63 px wide, a large one of 24 px 12.35."""
    of = {16: (9.63, 5.79, 3.67, 8.3), 24: (12.35, 7.7, 4.9, 10.42)}[size]
    return sum(of[2] if c in ".," else of[1] if c == "1" else of[0] if c.isdigit() else of[3] for c in t)


FILED = [quarter(e, 2.5, 2.0) for e in ENDS[:-1]] + [quarter(ENDS[-1], -3.97, .45, asfiled=True)]


# ── 1. a quarter that stands as filed ─────────────────────────────────────────

def test_a_quarter_as_filed_has_one_figure_in_the_picture_the_reading_and_the_table():
    """DELTACORP, July to September 2026: filed -3.97 a share, and the page wrote 0.45 and called it as filed."""
    got = page(share(FILED), "what='share';by='q';pairs();return seen('c-quarters',1200)")
    assert got["tip"][-1]["r"][0][1:3] == ["\u2212\u20b93.97", "as filed; not compared"] and len(got["tip"][-1]["r"]) == 1
    words = [t["t"] for t in got["texts"]]
    assert "\u2212\u20b93.97" in words and "\u20b90.45" not in words
    row = dict(zip(got["table"]["head"], got["table"]["rows"][0]))
    assert (row["Profit from the business"], row["Other income less one-off costs"], row["Profit as filed"], row["A share, our count"]) == ("\u221240", "\u2013", "\u221240", "\u2212\u20b93.97")
    assert got["table"]["rows"][1][5:9] == ["20", "after \u20b920", "5", "25"]              # a quarter like any other keeps both; from 20 in whole crores no per cent (S364)
    for k in ("net", "m"):
        assert page(share(FILED), f"what='{k}';by='q';pairs();return seen('c-quarters',1200).tip.at(-1).r[0][1]").startswith("\u2212")


def test_the_five_steps_and_the_small_picture_hold_filed_beside_filed():
    got = page(share(FILED), "stepsC();return seen('c-steps',1200)")
    last, before = (next(r for r in got["table"]["rows"] if r[0] == n) for n in ("For each share", "After tax"))
    assert last[1:3] == ["\u20b92.50", "\u2212\u20b93.97"] and before[1:3] == ["25", "\u221240"]
    assert [r[1] for r in got["tip"][-1]["r"]] == ["a loss of \u20b93.97", "\u20b92.50", "not compared"]
    other = [quarter(e, 2.5, 2.0) for e in ENDS[:-1]] + [quarter(ENDS[-1], 3.5, .45, asfiled=True)]
    small = page(share(other) | {"PAID": {}, "MONEY": {}}, "minis();return at('#m2').innerHTML")
    assert ">3.50<" in small and ">2.50<" in small and ">0.45<" not in small and ">2.00<" not in small


def test_nothing_a_year_ago_is_not_told_as_a_loss():
    """S399: Sigma Advanced Systems, July to September 2025: 0.57 a share as filed, all of it other income. The page said "from a loss"."""
    say = lambda was: page(share([quarter(e, .57, was) for e in ENDS[:-1]] + [quarter(ENDS[-1], 2.24, 2.05)]), "return twoProfits()")  # noqa: E731
    got = say(0.0)
    assert got["h6"].startswith("Profit a share: its own business from nothing to \u20b92.05; as filed ") and "a loss" not in json.dumps(got)
    each = page(share([quarter(ENDS[0], 1.0)]), "return [[2,0],[-2,0],[0,0],[2,-1],[-2,-1],[-2,1]].map(([a,b])=>growth(a,b,b,LEAST))")
    assert each == ["from nothing", "to a loss", None, "from a loss", "still a loss", "to a loss"]
    assert say(-.3)["h6"].startswith("Profit a share: its own business from a loss to \u20b92.05; as filed ")


# ── 2, 4. a loss, and a year without sales ────────────────────────────────────

@pytest.mark.parametrize(("w", "g"), [(1200, 0), (390, 16), (320, 16)])
@pytest.mark.parametrize("tall", [1, -1])
def test_the_figure_of_a_cut_bar_lies_in_the_picture(w, g, tall):
    """S399: Bengal & Assam Company, 2,622.08 rupees a share in October to December 2023, the first bar of all: half of the rupee sign lay past the edge of a phone."""
    q = [quarter(e, 200.0) for e in ENDS]
    q[tall] = quarter(ENDS[tall], 2622.08)
    got = page(share(q, lender=True), f"what='share';by='q';pairs();return seen('c-quarters',{w},{g})")
    it = next(x for x in got["texts"] if x["t"] == "\u20b92,622.08")
    assert it["text-anchor"] == "middle" and it["x"] - width(it["t"]) / 2 >= 0 and it["x"] + width(it["t"]) / 2 <= w


@pytest.mark.parametrize(("w", "g"), [(1200, 0), (390, 16)])
@pytest.mark.parametrize("what", ["share", "net", "m"])
def test_a_loss_stays_in_the_picture_over_the_years(w, g, what):
    got = page(share(FILED), f"what='{what}';by='q';pairs();return seen('c-quarters',{w},{g})")
    floor = min(t["y"] for t in got["texts"] if re.fullmatch("\u2019\\d\\d", t["t"])) - 12
    assert all(b["y"] + b["h"] <= floor and b["y"] >= 0 for b in got["bars"]), (floor, got["h"])


def test_a_year_without_sales_is_drawn():
    """TRIVENIPT: sales of nothing in its only year, and the picture was not drawn at all."""
    y = [{"e": "Mar 2026", "sales": 0, "net": -1, "x": -1, "eps": -.1, "ex": -.1, "m": None, "mx": None, "lend": None, "ok": True, "asfiled": False}]
    got = page(share([quarter(ENDS[-1], -.1, sales=0, m=None, mx=None)], y), "what='sales';by='y';pairs();return seen('c-quarters',1200)")
    assert "NaN" not in got["svg"] and got["bars"] and "\u20b90" in [t["t"] for t in got["texts"]]


# ── 3. the longest line, against the market ───────────────────────────────────

def test_the_high_of_the_longest_line_against_the_market_has_its_word():
    """GVPIL: its highest close is older than the market's index, and the picture said "of these undefined"."""
    n = 400
    px = [[i * 7, 100 if i == 60 else 70 if i == 380 else 50 + i / 40, None, None, None if i < 200 else 1000 + i, 5] for i in range(n)]
    f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2019-05-10", ath=[100, "2020-07-03"], hi=[70, "2026-12-01"], first="2026-12-25")
    got = page(f, "span='all';over='market';life();return seen('c-life',1280).texts.map(t=>t.t)")
    assert any(t.startswith("of these years, ") for t in got) and not any("undefined" in t for t in got)


# ── 13, 14. a figure in its bar ───────────────────────────────────────────────

def _light(got: dict) -> list[tuple[dict, dict]]:
    """Every light figure of the picture with the bar it stands in."""
    return [(t, next(b for b in got["bars"] if b["x"] <= t["x"] <= b["x"] + b["w"] and b["y"] <= t["y"] - 5 <= b["y"] + b["h"])) for t in got["texts"] if "inv" in t["class"]]


def test_no_light_figure_on_dots():
    """ABREL, AMBER: the last quarter holds a one-off, its bar is dotted, and its figure stood on the dots in white."""
    odd = [quarter(e, 20.) for e in ENDS[:-1]] + [quarter(ENDS[-1], 76.86, asfiled=True, odd=True, like=True)]
    got = page(share(odd), "what='share';by='q';pairs();return seen('c-quarters',1200)")
    assert next(t for t in got["texts"] if t["t"] == "\u20b976.86")["class"] == "v" and not any(b["class"] == "hat" for _, b in _light(got))


@pytest.mark.parametrize("w", [620, 760, 900, 1200])
@pytest.mark.parametrize("by", ["q", "y"])
def test_a_light_figure_is_never_wider_than_its_bar(w, by):
    """MRF: 1,549.41 rupees a share in large figures on a bar of 81 px. At the edge of the picture a figure keeps inside it."""
    q = [quarter(e, 1549.41, 1349.41) for e in ENDS]
    y = [{"e": f"Mar {n}", "sales": 999999, "net": 99999, "x": 88888, "eps": 1549.41, "ex": 1349.41, "m": 9, "mx": 8, "lend": None, "asfiled": False} for n in range(2013, 2027)]
    got = page(share(q, y), f"what='share';by='{by}';pairs();return seen('c-quarters',{w})")
    for t, b in _light(got):
        assert width(t["t"], 24 if "bg" in t["class"] else 16) <= b["w"] - 2, t["t"]
    assert all(t["x"] + width(t["t"]) / 2 <= w for t in got["texts"] if t["text-anchor"] == "middle" and t["t"].startswith("\u20b9"))


# ── 8, 10, 11 and the small ones: words ───────────────────────────────────────

def test_from_when_a_result_counts_is_what_the_line_does():
    """The day each result became known is read since S397 (data/results_told.csv); only where it is missing does the last lawful day count."""
    times = [[f"2026-{m:02d}-{d:02d}", 20] for m in range(6, 13) for d in range(1, 29)]
    f = lambda q: share(q, times=times) | {"PAID": {"AAA": {}}, "MIDDLE": {}}  # noqa: E731
    line = lambda q: page(f(q), "times();return PIC['c-times'].how")  # noqa: E731
    told = [quarter(e, 2.5, a="2026-11-01") for e in ENDS]
    assert line(told).endswith(" A result counts from the first trading day after it became known.")
    assert line([*told[:-1], told[-1] | {"a": None}]).endswith("became known; where we do not have that day, from the last day allowed for it.")
    assert "we do not have the day each was filed" not in PAGE


def test_a_results_day_is_offered_only_where_its_result_opens():
    px = [[i, 50 + i % 9, None, None, None, 5] for i in range(300)]
    f = lambda q: share(q, px=px, d0="2026-03-01", ath=[58, "2026-03-09"], hi=[58, "2026-03-09"], first="2026-12-20", rd=[["2026-06", "2026-08-01 14:00", "2026-08-01", 2.0]])  # noqa: E731
    how = lambda q: page(f(q), "life();return PIC['c-life'].turns[0]")  # noqa: E731
    assert " Yellow: results days; touch one, then open it." in how([quarter(ENDS[-2], 2.5)])
    none = how([])
    assert " Yellow: results days." in none and "open it" not in none


@pytest.mark.parametrize("sector", [None, "not given"])
def test_a_share_without_a_known_sector_has_no_line_of_it(sector):
    bars = [["1 month", "2026-11-30", 5.0, -3.0, 1.0], ["3 months", "2026-09-30", 9.0, -4.0, 2.0]]
    f = share([quarter(ENDS[-1], 2.0)], bars=bars)
    f["W"]["AAA"] |= {"sector": sector and "the middle share of " + sector, "sec1": sector, "codes": ["AAA", sector and "Not given", "on none of our lists"]}
    got = page(f, "three();wayOut();return[seen('c-three',1200),told('seclinks')]")
    assert got[1] == "" and not [b for b in got[0]["bars"] if b["class"] == "sect"] and got[0]["table"]["head"] == ["Over", "This share", "Nifty Total Market"]
    assert "not given" not in json.dumps(got).lower() and "grey" not in got[0]["how"]
    known = page(share([quarter(ENDS[-1], 2.0)], bars=bars), "three();wayOut();return[seen('c-three',1200),told('seclinks')]")
    assert "All of chemicals, on the Screener" in known[1] and len([b for b in known[0]["bars"] if b["class"] == "sect"]) == 2


def test_the_small_words():
    """"The year to TTM", "one years of its results", "1 times"."""
    y = [{"e": e, "sales": 4000, "net": 99, "x": 99, "eps": 9., "ex": 9., "m": 9, "mx": 9, "lend": None, "asfiled": True, "odd": e == "TTM", "like": True} for e in ("Mar 2026", "TTM")]
    how = page(share([quarter(e, 2.5) for e in ENDS[-5:]], y), "what='share';by='y';pairs();return PIC['c-quarters'].how")
    assert "TTM" not in how and "The last bar looks as if a one-off is in it" in how and "e have one year of its results." in how
    assert page(share([quarter(e, 2.5) for e in ENDS[-3:]], y), "what='share';by='y';pairs();return PIC['c-quarters'].how").startswith("full is the business") is True
    assert page(share([quarter(e, 2.5) for e in ENDS[-3:]]), "return[SPAN_()]") == ["three quarters"]
    t = [[f"2026-12-{d:02d}", 1.2] for d in range(1, 29)]
    assert page(share([quarter(ENDS[-1], 2.5)], times=t) | {"PAID": {"AAA": {}}}, "times();return PIC['c-times'].tip(3).r[0].slice(1).join(' ')") == "1 time a year\u2019s profit, without other income"


# ── 15. words over words ──────────────────────────────────────────────────────

LETTERS = {"": 14, "n": 14, "nm": 15, "v": 16, "inv": 16, "hd": 16, "bg": 24, "bg inv": 24, "huge": 46}


def _boxes(got: dict) -> list[tuple[str, float, float, float, float]]:
    """(word, left, right, top, foot) of each word, by the site's letters: a letter is .42 of its size wide, a figure .58."""
    out = []
    for t in got["texts"]:
        size = LETTERS[t["class"]]
        w = sum((.23 if c in " .,\u00a0" else .58 if c.isdigit() else .42) for c in t["t"]) * size * (.86 if size > 16 else 1)
        x = t["x"] - {"start": 0, "middle": w / 2, "end": w}[t["text-anchor"]]
        out.append((t["t"], x, x + w, t["y"] - size * .68, t["y"]))
    return out


def _apart(got: dict) -> None:
    b = _boxes(got)
    for i, (t, x0, x1, y0, y1) in enumerate(b):
        assert x0 >= -1 and x1 <= got["w"] + 1, (t, x0, x1)
        for u, a0, a1, b0, b1 in b[i + 1:]:
            assert min(x1, a1) - max(x0, a0) <= 1 or min(y1, b1) - max(y0, b0) <= 1, (t, u)


@pytest.mark.parametrize(("w", "g"), [(1200, 0), (390, 16), (320, 16)])
@pytest.mark.parametrize("a", [
    {"p": [1660.6, 1958.4], "e": [32.1, 32.9], "t": [52, 60]},          # AEGISLOG: both grew, the older price lay on the newer one
    {"p": [249.35, 260.1], "e": [3.1, 3.3], "t": [80, 79]},             # AEGISVOPAK: the same times
    {"p": [2266, 1984], "e": [80, 74], "t": [28, 27]},                  # COROMANDEL: a little less of both
    {"p": [500, 900], "e": [20, 18], "t": [25, 50]},                    # paid twice as much for a smaller profit
    {"p": [90, 900], "e": [10, 11], "t": [9, 82]}, {"p": [900, 90], "e": [10, 11], "t": [90, 8]}, {"p": [900, 90], "e": [100, 9], "t": [9, 10]}])
def test_two_prices_stand_apart_and_on_their_own_ground(a, w, g):
    f = share([quarter(ENDS[-1], 2.0)], times=[["2026-12-31", 20]]) | {"PAID": {"AAA": a | {"when": "a year", "ago": "a year ago", "g": [1, 1, 1]}}}
    got = page(f, f"area();return seen('c-area',{w},{g})")
    _apart(got)
    dark = next(b for b in got["bars"] if b["class"] == "now")
    for (t, x0, x1, y0, y1), c in zip(_boxes(got), got["texts"]):
        inside = x0 >= dark["x"] and x1 <= dark["x"] + dark["w"] + 1 and y0 >= dark["y"] and y1 <= dark["y"] + dark["h"]
        if "inv" in c["class"]:
            assert inside, t
        else:
            assert min(x1, dark["x"] + dark["w"]) - max(x0, dark["x"]) <= 1 or min(y1, dark["y"] + dark["h"]) - max(y0, dark["y"]) <= 1, t


@pytest.mark.parametrize("w", [1280, 390, 320])
@pytest.mark.parametrize(("parts", "oi"), [([28, 6, 16, 50], 4), ([22, 3, 19, 56], 12), ([12, 1, 20, 67], 0), ([84, 12, 1, 3], 0), ([71.1, 21, 2.7, 5.2], 322), ([62, 21, 5, 12], 2)])
def test_the_names_of_the_hundred_rupees_stand_side_by_side(w, parts, oi):
    """ANTELOPUS, GANESHHOU: small running costs, and their long name lay on the next one. VERANDA: other income of three times its sales."""
    got = page(share([quarter(ENDS[-1], 2.0)]) | {"HUNDRED": {"AAA": [parts, oi, 353]}}, f"hundred();return seen('c-hundred',{w})")
    _apart(got)
    assert all(b["x"] >= -1 and b["x"] + b["w"] <= w + 1 for b in got["bars"]) and min(b["w"] for b in got["bars"] if b["class"] != "hat") > 2
    assert {t["t"] for t in got["texts"]} >= {f"\u20b9{round(v)}" for v in parts[1:]}


# ── on a phone: nothing past the edge ─────────────────────────────────────────

@pytest.mark.parametrize("place_", [192, 7])
def test_a_place_keeps_inside_the_screen(place_):
    """ACI, 192nd: the last figure of its weeks stood 16 px past the edge of a phone."""
    week = [[f"2026-{m:02d}-{d:02d}", 190 - m, 240, ""] for m in range(1, 13) for d in (4, 11, 18, 25)]
    week[-1][1] = place_
    _apart(page(share([quarter(ENDS[-1], 2.0)], week=week), "place();return seen('c-place',390,16)") | {"w": 391})


def test_the_steps_the_owners_and_the_lenders_keep_inside_the_screen():
    q = [quarter(e, 2.5, 2.5) for e in ENDS[:-1]] + [quarter(ENDS[-1], 9.0, 9.0, sales=960, op=800)]                # sales 4% lower, all else higher
    _apart(page(share(q), "stepsC();return seen('c-steps',390,16)"))
    own = [[f"{m} {n}", 100.0, 55.0, 24.2, 20.0, .8, 100000, 55, 24, 20, 1] for n in (2024, 2025, 2026) for m in ("Mar", "Jun", "Sep", "Dec")]
    _apart(page(share(q, own=own, counted=True), "owners();return seen('c-own',390)"))
    y = [{"e": f"Mar {n}", "sales": 1, "net": 1, "x": 1, "eps": 1, "ex": 1, "m": 1, "mx": 1, "asfiled": False, "lend": v} for n, v in zip(range(2017, 2027), (1600, 40, 30, 20, 20, 10, 9, 8, 7, 159))]
    _apart(page(share(q, y), "lend();return seen('c-lend',390,16)"))


def test_the_choices_and_the_first_line_wrap_before_the_page_slides():
    """MANAKSTEEL: code, sector, size and "On the list" in one line that could not break; with the letters not there yet also "Since listing"."""
    css = (NEW / "pages" / "stock" / "page.css").read_text(encoding="utf-8")
    phone = "".join(b for b in css.splitlines() if b.startswith("@media (max-width:47.99em)"))
    assert ".picks .chips{flex-wrap:wrap}" in phone and "nowrap" not in re.sub("white-space:nowrap", "", phone)


# ── what the count over all 2,688 pages found besides (1 January 2027) ────────

@pytest.mark.parametrize(("over", "col"), [("market", 4), ("fifty", 3)])
def test_every_line_of_the_price_picture_lies_in_it(over, col):
    """AFSL against the market: the market's line ran 796 px under the picture, through the words below it. AQYLON: the 50-day average stood over its upper edge."""
    n = 250
    calm = [[i, 201 + (i % 40 == 0) * 8, 201, 201, 100 - 30 * (100 < i < 200), 5] for i in range(n)]             # the price stands, the market falls by a third
    fell = [[i, max(20, 200 - 4 * i), 300, max(20, 260 - 4 * i), 100, 5] for i in range(n)]                      # the price falls, its average is far over it
    px = calm if over == "market" else fell
    assert px[120][col] is not None
    f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2026-04-26", ath=[209, "2026-04-26"], hi=[209, "2026-04-26"], first="2026-12-25")
    got = page(f, f"span='365';over='{over}';life();return seen('c-life',1280)")
    line = re.search(rf'<path class="{"line" if over == "market" else "fifty"}" d="([^"]+)"', got["svg"])[1]
    ys = [float(y) for _, y in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", line)]
    assert len(ys) > 50 and min(ys) >= 40 and max(ys) <= got["h"] - 100, (min(ys), max(ys), got["h"])


def test_a_long_word_of_the_money_list_wraps_on_the_narrowest_phone():
    """TITAN at 320 px: "Traded on a usual day" and its rupees stood in one line, and the page slid sideways by 14 px."""
    css = (NEW / "pages" / "stock" / "page.css").read_text(encoding="utf-8")
    assert ".when dt{color:var(--ink2)}" in css and "@media (min-width:24em){.when dt{white-space:nowrap}}" in css


@pytest.mark.parametrize("w", [1280, 768, 390, 320])
@pytest.mark.parametrize("last", [[94.7, .3, .2, 4.8], [99.0, None, .1, .9], [2.0, 1.0, 1.5, 95.5]])
def test_the_names_beside_the_owners_stay_in_the_picture(w, last):
    """IDBI, KIOCL, PSB: three small parts over a large one pushed "All others" out over the upper edge; the other way round they stand on the ground."""
    own = [[f"{m} {n}", 1075.0, *[None if v is None else v * 10.75 for v in last], 500000, *last] for n in (2025, 2026) for m in ("Mar", "Jun", "Sep", "Dec")]
    got = page(share([quarter(ENDS[-1], 2.0)], own=own, counted=True), f"owners();return seen('c-own',{w})")
    _apart(got)
    boxes = _boxes(got)
    assert min(b[3] for b in boxes) >= 0 and max(b[4] for b in boxes) <= got["h"] + 1 and "All others" in [b[0] for b in boxes]


# ── the highest close ever: only where it is one (S409) ───────────────────────

@pytest.mark.parametrize(("ath", "has", "not_"), [
    ([100, "2020-07-03", None], "all-time high \u20b9100, 3 Jul 2020", "since"),
    ([100, "2020-07-03", "2019-05"], "highest since May 2019 \u20b9100, 3 Jul 2020", "all-time"),
    (None, "21 Aug 2026", "high \u20b9"),
])
def test_the_picture_calls_a_high_the_highest_ever_only_where_it_is(ath, has, not_):
    """WAAREERTL: "all-time high 1,330.50", the highest since it came to this exchange; on the other one it had closed at 2,990.40."""
    n = 400
    px = [[i * 7, 100 if i == 60 else 70 if i == 380 else 50 + i / 40, None, None, None, 5] for i in range(n)]
    f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2019-05-10", ath=ath, hi=[70, "2026-08-21"], first="2026-12-25")
    got = [t["t"].replace("\xa0", " ") for t in page(f, "span='365';life();return seen('c-life',1280).texts")]
    assert any(has in t for t in got) and not any(not_ in t for t in got)


def test_a_phone_s_label_of_a_high_stays_on_its_screen_and_our_first_close_is_no_first_this_high():
    """IFCI at 320 pixels: "7 Sep 2026, the highest since January 2008" began 88 pixels left of the screen, and "first this high on 1 Jan 2008" was the
    day our closes begin."""
    px = [[i * 7, 100 if i == 385 else 60 + i / 40, None, None, None, 5] for i in range(400)]
    for ath, width, label, first in (([100, "2026-09-25", "2019-05"], 320, "25 Sep 2026", 0), ([100, "2026-09-25", "2019-05"], 1280, "25 Sep 2026, the highest since May 2019", 0),
                                     ([100, "2026-09-25", None], 320, "25 Sep 2026, the all-time high", 1), (None, 1280, None, 0)):
        f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2019-05-10", ath=ath, hi=[100, "2026-09-25"], first="2019-05-10")
        got = [t["t"].replace("\xa0", " ") for t in page(f, f"span='all';life();return seen('c-life',{width}).texts")]
        assert label in got if label else not any("highest close" in t for t in got)          # EMBDL: 816.30 for 688.50
        assert sum("first" in t for t in got) == first, (ath, width, got)


def test_two_long_comparisons_stand_side_by_side_on_the_narrowest_phone():
    """54 pages at 320 px: "over 3 times" lay on "from a loss" under the quarter beside it. The smaller letters are the theme's own; the touch keeps the full words."""
    small = 'style="font-size:var(--pic-word)">'
    for before, now, full, tight in ((-2.0, 4.0, "from a loss", "from a loss"), (20.0, 90.0, "over 3 times", "over 3\u00d7")):
        q = [quarter(e, v) for e, v in zip(ENDS[-8:], [before] * 4 + [now] * 4)]
        for w, words in ((320, small + tight), (390, ">" + full)):
            got = page(share(q), f"what='share';by='q';pairs();return seen('c-quarters',{w},16)")
            assert got["svg"].count(words + "<") == 4 and (w == 320 or small not in got["svg"]), (w, full)
            assert full in str(got["tip"])


def test_a_fall_in_a_month_is_written_inside_the_narrowest_phone():
    """40 pages at 320 px: the minus of the first figure stood left of the screen."""
    got = page(share([quarter(ENDS[-1], 2.0)], bars=[["1 month", "2026-11-30", -.7, -.9, .4], ["3 months", "2026-09-30", 5.0, 2.0, 1.0], ["6 months", "2026-06-30", 5.0, 2.0, 1.0], ["12 months", "2025-12-31", 5.0, 2.0, 1.0]]),
               "three();return seen('c-three',320,0)")
    assert min(b[1] for b in _boxes(got)) >= 0


def test_two_years_that_all_went_to_lenders_have_room_for_both_figures():
    """INDOCO, UFBL on a phone: of two figures over full columns the upper one stood outside the picture."""
    y = [{"e": f"Mar {n}", "sales": 1, "net": 1, "x": 1, "eps": 1, "ex": 1, "m": 1, "mx": 1, "asfiled": False, "lend": v} for n, v in zip(range(2017, 2027), (20, 20, 20, 30, 20, 10, 9, 8, 763, 120))]
    got = page(share([quarter(ENDS[-1], 2.0)], y), "lend();return seen('c-lend',390,16)")
    assert min(b[3] for b in _boxes(got)) >= -1 and {"\u20b9763", "\u20b9120"} <= {b[0] for b in _boxes(got)}


@pytest.mark.parametrize("w", [320, 390])
@pytest.mark.parametrize("at", [20, 90, 125, 150, 180, 215, 240])
def test_the_words_at_the_highest_close_are_read_whole_on_a_phone(w, at):
    """102 pages at 320 px: "22 Sep 2026, the all-time high" ran out over the edge. PRAKASH: the average's words stood over the upper edge."""
    px = [[i, 1800 - 3 * abs(i - at), 1700, 1790 - 2 * abs(i - at), 100, 5] for i in range(250)]
    top = str(date(2026, 4, 26) + timedelta(days=at))
    f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2026-04-26", ath=[1800, top], hi=[1800, top], first="2026-12-25")
    got = page(f, f"span='365';over='none';life();return seen('c-life',{w})")
    said = [b for b in _boxes(got) if "highest close" in b[0] or "all-time high" in b[0] or "average" in b[0]]
    assert len(said) >= 2 and all(b[1] >= -1 and b[2] <= w + 1 and b[3] >= -2 for b in said), said
