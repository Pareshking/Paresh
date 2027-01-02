"""S447 and S448: one word for one thing on the six pages of the new look that are read first, the selling rule in short, its numbers from the code,
and one way of counting one company's profit."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.lib import profits, rule_numbers

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("screener", "stock", "guide", "watchlist")
# "the list" in its plain sense: what the exchange or a file holds, what a reader pastes. A new one is added here with its reason, or written anew.
PLAIN = ("exchange’s list", "exchange’s main list", "list of splits", "list of holidays", "list of companies", "main list")


def text(page: str) -> str:
    """What of a page's script and frame can be read on the screen: the notes of the programmers and the attributes that nobody sees are gone. The
    disclaimer at the foot stays as the user approved it."""
    folder = ROOT / "static/newlook/pages" / page
    js = re.sub(r"/\*.*?\*/|^\s*//.*$|\s//\s.*$", " ", (folder / "page.js").read_text(encoding="utf-8"), flags=re.S | re.M)
    frame = re.sub(r"<!--.*?-->", " ", (folder / "page.html").read_text(encoding="utf-8"), flags=re.S)
    frame = re.sub(r"(?s)Not investment advice.*?</p>", " ", frame)
    out = js + frame
    for plain in PLAIN:
        out = out.replace(plain, " ")
    return out


@pytest.mark.parametrize("page", PAGES)
def test_the_twenty_shares_are_a_portfolio(page):
    found = re.findall(r".{0,60}\b(?:[Oo]n|off|[Ii]n) (?:the|this|its|that) lists?\b(?![-=.(\[]).{0,40}|.{0,60}\b(?:[Tt]he|[Tt]his|[Ii]ts|paper|our|three) lists?\b(?![-=.(\[]).{0,40}", text(page))
    assert not found, found


@pytest.mark.parametrize("page", PAGES)
def test_the_selling_rule_is_told_in_short(page):
    found = re.findall(r".{0,80}(?:unless it is above|not above its (?:50|\$)|lower of its (?:two )?averages).{0,60}", text(page))
    assert not found, found


@pytest.mark.parametrize("page", PAGES)
def test_the_averages_of_the_rule_are_not_typed(page):
    found = re.findall(r".{0,60}\b(?:50|200)[- ]days?\b.{0,40}", text(page))
    assert not found, found


def test_the_numbers_are_those_of_the_record():
    from src.engine.track_record import live_config_at
    now, cfg = rule_numbers.rule_figures(pd.Timestamp("2027-01-01")), live_config_at(pd.Timestamp("2027-01-28"))
    assert (now["n"], now["line"], now["buy"], now["keep"]) == (cfg["top_n"], cfg["buffer_n"], cfg["ema_period"], cfg["exit_ema_period"])
    assert (now["each"], now["sector"], now["back"], now["side"]) == (round(cfg["buy_size"] * 100), round(cfg["sector_cap"] * 100), list(cfg["weight_reset_months"]), cfg["cost_bps"] / 200)


def test_an_insurer_and_a_holding_company_count_as_filed():
    """HDFC Life on one row of the Screener: profit +0.3%, profit a share +15.4%. The first left its other income out, the second did not."""
    q = profits.read()
    assert profits.as_reported(q[q["symbol"].isin(["HDFCLIFE", "GICRE", "LICI", "BAJAJHLDNG", "HDFCBANK"])]).all()
    assert not profits.as_reported(q[q["symbol"].isin(["TCS", "RELIANCE", "BSE", "JMFINANCIL"])]).any()
    g = profits.growth(q, pd.Timestamp("2026-09-30"))
    assert g.at["HDFCLIFE", "growth"] == pytest.approx(16.5, abs=.1)
    # a frame that does not come from the file is told by the heading of its sales, as before
    assert profits.as_reported(pd.DataFrame({"sales_label": ["Revenue", "Sales"]})).tolist() == [True, False]


@pytest.mark.parametrize("page", ("screener", "guide", "watchlist", "dashboard", "actions", "portfolio"))
def test_a_share_is_past_its_selling_limit(page):
    """One thing had three names: "past its selling limit", "meets a selling rule", "past a selling line". A line is what a picture draws (the Stock page's)."""
    found = re.findall(r".{0,60}(?:selling lines?|meets? a selling rule)\b.{0,40}", text(page))
    assert not found, found


# ── the second look at four pages and the menu (2 January 2027) ──────────────

NODE = shutil.which("node")


def page_js(page: str) -> str:
    return (ROOT / f"static/newlook/pages/{page}/page.js").read_text(encoding="utf-8")


def node(js: str):
    return json.loads(subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, encoding="utf-8", check=True).stdout)


def test_every_page_of_the_menu_says_what_it_holds_in_five_words():
    """Twelve bare names, and no word on what "Actions", "Data" or "Market" hold."""
    from src.newlook import pages
    js = (ROOT / "static/newlook/frame.js").read_text(encoding="utf-8")
    holds = dict(re.findall(r"(\w+): '([^']+)'", js[js.index("const HOLDS = {"):js.index("};", js.index("const HOLDS = {"))]))
    assert set(holds) == set(pages.MENU) and all(len(v.split()) <= 5 and not re.search(r"\d", v) for v in holds.values()), holds
    assert '<small class="slim">' in js          # the row of a wide screen has the names alone


@pytest.mark.skipif(not NODE, reason="needs node")
def test_the_guide_finds_a_word_by_what_readers_call_it():
    """"pe" opened 'A return "a year"', because "per year" begins with it; "trading limited" opened the page of the Bombay Burmah Trading Corporation."""
    js = page_js("guide")
    words = re.sub(r"\$\{[^{}]*\}", "20", js[js.index("const WORDS=["):js.index("put('wordh'")])
    tell = js[js.index("const MORE={"):js.index("const BOTH=")]
    bare = js[js.index("const bare="):js.index(",FQ=FOLD")]
    asked = ["pe", "trading limited", "check", "stop loss", "sharpe", "usual", "dividend yield", "room", "selling limit", "bonus"]
    got = node(f"""const RU={{}},D={{}},N=750,DA='data',inr=String,cap=s=>s,ico=()=>'',safe=s=>s,fullName=k=>k,noLtd=s=>s,nm=s=>s,hunt=()=>[{{k:'BBTC'}}],NM={{BBTC:1}},T2={{}},NAMES={{n:[['BBTC']]}},BOTH=()=>[],T10=[],
      FQ=[['counting','How are the indices counted?','',''],['profit','Which profit?','',''],['formula','The sum','','']];
      {bare};{words}
      {tell};console.log(JSON.stringify({json.dumps(asked)}.map(q=>find(q,q)[0].k||'a company')))""")
    assert got == ["ptp", "delivery", "checkday", "limit", "sharpe", "usual", "divy", "room", "limit", "splitword"]


def test_the_guide_names_the_evening_of_the_check():
    """It said "the last close of a month"; since December 2026 the check is the evening before the last trading day, as Actions tells it."""
    assert "'one evening a month, before its last trading day: the rule then decides" in page_js("guide")
    assert "It falls on the evening before the month’s last trading day." in page_js("actions")


def test_data_says_a_fault_before_the_picture_only_where_it_stands_under_it():
    js = page_js("data")
    assert "F.n&&!tw&&phone.matches&&!LATE?" in js and "known: told under the picture.</b>" in js
    assert "const ph=phone.matches&&!LATE" in js          # the same two things decide where the fault stands
    assert "A[1]==='dividend'?'It paid a very large dividend':'A part was split off'" in js        # PTC India, 10 August 2026: "A part was split off"


def test_the_price_picture_says_that_its_scale_is_cut():
    js = page_js("stock")
    assert "The scale starts above \\u20B90, so a fall looks larger than it is." in js and "['starts above \\u20B90']" in js


@pytest.mark.skipif(not NODE, reason="needs node")
def test_the_guide_answers_a_whole_question_with_a_question():
    """"how do I sell" opened the word "Room", because "how far a share can still fall" has a "how" in it; the right answer stood third."""
    js = page_js("guide")
    words = re.sub(r"\$\{[^{}]*\}", "20", js[js.index("const WORDS=["):js.index("put('wordh'")])
    tell, bare = js[js.index("const MORE={"):js.index("const BOTH=")], js[js.index("const bare="):js.index(",FQ=FOLD")]
    asked = ["how do I sell", "when does it sell", "what is a split", "what is momentum", "sell", "what is ITC"]
    got = node(f"""const RU={{}},D={{}},N=750,DA='data',inr=String,cap=s=>s,ico=()=>'',safe=s=>s,fullName=k=>k,noLtd=s=>s,nm=s=>s,hunt=q=>q.toLowerCase()==='itc'?[{{k:'ITC'}}]:[],NM={{ITC:1}},T2={{}},NAMES={{n:[['ITC']]}},BOTH=()=>[],
      T10=[{{id:'leave',q:'When does the rule sell a share?',k:'',a:'',b:''}}],FQ=[['sell','Can I always sell at the price shown?','',''],['others','How is this different from other momentum indices?','','']];
      {bare};{words}
      {tell};console.log(JSON.stringify({json.dumps(asked)}.map(q=>{{const o=find(q,q)[0];return o.k||o.co}})))""")
    assert got == ["leave", "leave", "splitword", "momentum", "limit", "ITC"]          # one word alone still opens the word


def test_the_years_by_the_older_rules_are_counted_from_the_records_own_months(tmp_path, monkeypatch):
    """"The new rule made 25.3% a year, the older 23.8%" beside a record of 17.2% in the same years: the Guide says both, the second from Portfolio's own months."""
    from src.newlook.figures import guide
    held = tmp_path / "track_record.json"
    held.write_text(json.dumps({"months": {"2025-12": {"strategy": .5}, "2026-01": {"strategy": .21}, "2026-12": {"strategy": .9}}}), encoding="utf-8")
    monkeypatch.setattr(guide.past_prices, "counted", lambda *a: {"months": [["2025-11", 10.0], ["2025-12", -10.0]]})
    monkeypatch.setattr(guide.version, "held", lambda name: held)
    got = guide.kept_months(pd.Timestamp("2027-01-01"))          # a month that stands in both is counted once; December 2026 has the new rules
    assert (got["from"], got["to"]) == ("2025-11", "2026-01") and got["a_year"] == pytest.approx(((1.1 * .9 * 1.21) ** 4 - 1) * 100, abs=.06)
    monkeypatch.setattr(guide.past_prices, "counted", lambda *a: None)
    assert guide.kept_months(pd.Timestamp("2027-01-01")) is None and "D.kept?" in page_js("guide")


def test_a_limit_past_the_last_share_that_is_counted_says_that_it_sells_none():
    """Aryaman Financial: "past 90th of the 85 shares it counts" can never come."""
    from tests.test_s388_stock import said
    few, many = (json.dumps(said(list__ranked=85, list__among=13, list__buffer=b), ensure_ascii=False) for b in (90, 40))
    assert "Past 90th place it is sold too, but only 85 shares are counted now, so that limit sells none" in few and "13th of only 85: it sells none now" in few
    assert "sells none" not in many and "27 places away" in many


def test_a_company_with_years_only_is_told_by_its_years():
    from types import SimpleNamespace as NS

    from src.newlook.lib import stock_words
    f = lambda *nets: NS(lists=[1], young=None, filed=None, later=None, next_result=None, unread=[], d={"group": False, "y": [{"e": f"Mar {2027 - len(nets) + i}", "net": n} for i, n in enumerate(nets)]})  # noqa: E731
    w: dict = {}
    stock_words._no_quarters(w, f(45, 38))
    w = {k: v.replace("\u00a0", " ") for k, v in w.items()}
    assert w["k2"] == "A profit of \u20b938 Cr in its last year" and w["l2"] == "To March 2026, after \u20b945 Cr the year before. We have its years, not its quarters."
    stock_words._no_quarters(w, f(-40, -70))
    w = {k: v.replace("\u00a0", " ") for k, v in w.items()}
    assert w["k2"] == "A loss of \u20b970 Cr in its last year" and "after a loss of \u20b940 Cr" in w["l2"]
    stock_words._no_quarters(w, f(None))
    assert w["k2"] == "No quarters here"
    js = page_js("stock")
    assert "$('#byset').hidden=" in js and "unit=lakh_?'\\u20B9 lakh':'\\u20B9 Cr'" in js          # the years as a picture; small sums in lakh, not as 0.03


def test_the_stock_page_chooses_over_the_picture_and_reads_the_change():
    """The choice of what lies over the price stood 800 px under the first one; and no place said how much a share made in the chosen time."""
    html, js = (ROOT / "static/newlook/pages/stock/page.html").read_text(encoding="utf-8"), page_js("stock")
    assert html.index('class="chips span"') < html.index('class="chips over"') < html.index('id="c-life"')
    assert "if(ov!=='market'&&P[0].c>0)x.push(['',tm(p.c/P[0].c),'since '+day(P[0].t,{y:1})])" in js
    assert re.search(r'id="backto"[^>]*>.{0,120}hidden', html, re.S), "the way to the Screener has no arrow back unless one came from a page"


def test_the_watchlist_begins_with_the_field_and_its_table_says_what_it_is_for():
    js = page_js("watchlist")
    assert "$('#first .lead-band').append($('#add'))" in js and "cmp.textContent='Compare them in figures'" in js
    assert "None moved more than ${mk}%:</b> that would be a large move." in js and "$('.stops').append" not in js


def test_the_line_about_the_figures_lies_over_nothing_that_can_be_pressed():
    """"The rest of this page is still being read." lay over the button "Add these" of the Watchlist for two seconds."""
    from tests.test_s388_newlook_frame import _node
    got = _node("""{
      const box = (top, h, left = 0, w = 300) => ({left, right: left + w, top, bottom: top + h, width: w, height: h}), at = r => ({getBoundingClientRect: () => r});
      globalThis.innerHeight = 800; const out = [];
      for (const [press, read] of [[[], []], [[box(690, 44)], []], [[box(690, 44), box(640, 44)], []], [[box(690, 44, 500)], []], [[box(690, 44)], [box(300, 380)]], [[box(690, 44)], [box(60, 620)]], [[box(60, 740)], []]]) {
        const line = {hidden: false, style: {insetBlockEnd: ''}, contains: () => false, getBoundingClientRect: () => box(676, 40)};
        S.root = {className: '', querySelector: q => q === '#ld-line' ? line : at(box(0, 50)), querySelectorAll: q => [...press, ...(q.includes('tabindex') ? read : [])].map(at)};
        aside(); const y = line.style.insetBlockEnd ? 800 - parseFloat(line.style.insetBlockEnd) - 40 : 676;
        out.push([y, press.some(b => b.left < 300 && b.bottom > y && b.top < y + 40)]);
      }
      console.log(JSON.stringify(out))}""")
    # free already; over one button; over two; a button beside it; over the picture too where there is room; else over the picture, never the button; a full screen: it stays, and a press goes through
    assert got == [[676, False], [643, False], [593, False], [676, False], [253, False], [643, False], [676, True]]
    assert "#ld-line{pointer-events:none}#ld-line :is(a,button){pointer-events:auto}" in (ROOT / "static/newlook/frame.css").read_text(encoding="utf-8")


def test_a_size_has_the_exchanges_own_name_on_the_guide():
    from src.newlook.figures import guide
    assert [n for n, _ in guide.GROUPS] == ["Nifty 50", "Next 50", "Midcap 150", "Smallcap 250", "Microcap 250"]
    assert not any(re.search(r"\d+ (?:middle-sized|small|micro|largest)\b", text(page)) for page in (*PAGES, "data"))
