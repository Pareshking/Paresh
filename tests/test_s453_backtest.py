"""S453 and S454 on Backtest (the user, 2 January 2027): one rule on the page and no switch beside it, the old rules as a ready set of the reader's own test, plain words,
and the Nifty 1000 in "Chosen from", which opens by itself once its list is a year old."""
from __future__ import annotations

import copy
import html as htm
import json
import re

from src.engine.owntest import settings as st
from tests.test_s388_backtest_page import HTML, PAGE, SCRIPT, WHOLE, sentences
from tests.test_s434_backtest_finds import ALL, page

CSS = (PAGE / "page.css").read_text(encoding="utf-8")
CODE = re.sub(r"/\*.*?\*/", "", SCRIPT, flags=re.S)
OLD_RULES = "Old rules, until December 2026"


def words(text: str) -> str:
    return " ".join(htm.unescape(re.sub(r"<!--.*?-->|<[^>]+>", " ", text, flags=re.S)).replace("\u00a0", " ").split())


def later(months: int) -> dict:
    """The file of this page as it stands so many months after December 2026, whatever its own last month (S457): every line of months ends there,
    nothing else is another one."""
    whole = copy.deepcopy(WHOLE)
    n = [m[0] for m in whole["months"]].index("2026-12") + 2 + months           # the line begins a month before the first
    for s in whole["own"]["sets"]:
        s["me"] = (s["me"] + s["me"][-1:] * months)[:n]
    return whole


# ── one rule, no switch ───────────────────────────────────────────────────────

def test_the_switch_and_its_second_state_are_gone():
    for gone in ('id="whose"', 'name="whose"', "data-only", 'class="ofjan', "Rule until"):
        assert gone not in HTML + SCRIPT, gone
    assert not re.search(r"\b(OLD|CAME|RJ|RO|SO)\b|(?<!!)\bonly\(\d", CODE) and ".ofjan" not in CSS and "[data-only" not in CSS


def test_the_pictures_of_the_page_hold_the_rule_and_the_index_only():
    line, years, drawn, tables = page("[...['#c-line','#c-years'].map(k=>DREW[k].tip(DREW[k].n-1).r.filter(r=>r[0]).map(r=>[r[0],r[2]])),DREW['#c-line'].draw(1280,0).svg+DREW['#c-tax'].draw(1280,0).svg,Object.values(DREW).filter(o=>o.table).map(o=>o.table)]")
    assert [r[0] for r in line] == [r[0] for r in years] == ["var(--yours)", "var(--mkt)"]
    r = WHOLE["R"]
    assert "orange old" not in drawn and f"{r['jan']['pairs'][0][0]:.1f}%" in words(drawn) and f"{r['old']['pairs'][0][0]:.1f}%" not in words(drawn)
    heads = [t["head"] for t in tables]
    assert ["Year", "The rule", "Nifty 500", "Gap, points", "Nifty Total Market"] in heads and ["% a year", "The rule", "Nifty 500"] in heads
    assert not [h for h in heads if re.search(r"old|December|January", " ".join(h), re.I)] and all(len(r) == len(t["head"]) for t in tables for r in t["rows"])


def test_no_word_of_the_second_rule_and_no_word_he_did_not_want():
    """“live”, “worked out”, “afterwards”, “rules from January 2027”: on no part of the page, in no reading of a picture, in no setting."""
    told = page(f"[{ALL},Object.values(DREW).map(o=>[o.how,o.draw?o.draw(390,16).svg:'']),$('#pairs').innerHTML,$('#years-t').innerHTML,$('#exl').outerHTML,$('#found').innerHTML,RS.map(r=>setName(r.n)+' '+SW[r.n]),SX.map(s=>[s.n,s.w,s.o.map(o=>[o[1],o[3]])])]")
    shown = words(HTML) + " " + words(" ".join(sentences(WHOLE).values())) + " " + words(json.dumps(told, ensure_ascii=False))
    shown = shown.replace(OLD_RULES, "")                    # the one place where the month is the name of something
    assert len(shown) > 60_000
    wrong = r"\blive\b|worked out|afterwards|(rules?|from|since) January 2027|until December|older rule|other rules, dashed"
    assert not [shown[max(0, m.start() - 60):m.end() + 40] for m in re.finditer(wrong, shown, re.I)]


def test_the_warnings_stand_at_the_top_and_once():
    top = words(HTML[:HTML.index('id="pairs"')]) + words(SCRIPT[:SCRIPT.index("put('deep'")])
    for said in ("Tested on past prices: nobody held it.", "On paper, no real money.", "The selling rule was chosen after seeing these same years, which flatters the result."):
        assert top.count(said) == 1, said
    assert words(HTML + CODE).count("nobody held it") == 1
    deep = sentences(WHOLE)["deep"]                         # the one place where the same ranking failed, on the shares the paper portfolio picks from
    assert "750 shares" in deep and "was behind" in deep and "See Portfolio." in deep


# ── the old rules are a ready set ─────────────────────────────────────────────

def test_the_old_rules_stand_second_among_the_ready_sets():
    got = page("RS.map(r=>[r.id,setName(r.n),SW[r.n]])")
    assert [g[0] for g in got] == list(st.PRESETS) or {g[0] for g in got} == set(st.PRESETS)
    assert got[0][:2] == ["live", "Today’s rule"] and got[1] == ["december", OLD_RULES, "sold past place 40, or below its 50-day average"]
    assert len({g[1] for g in got}) == len(got) and not [g for g in got if g[1].startswith(("Live", "Until"))]
    rules = st.make({}, "december").rules
    assert rules.place == 40 and rules.shares == 20


def test_an_address_and_a_saved_test_with_the_old_rules_still_open():
    assert page("[unpack('1~set_december'),pack({set:'december',ch:{}}),chipsOf({set:'december',ch:{}}).map(c=>c[1]),nameOf({set:'december',ch:{}})]") == \
        [{"d": {"set": "december", "ch": {}}, "gone": []}, "1~set_december", [OLD_RULES], OLD_RULES]
    want = next(s for s in WHOLE["own"]["sets"] if s["n"] == "Until December 2026")
    got = page("(R=>[R.kind,R.you.y,R.live.y])(solve({set:'december',ch:{}}))")
    assert got == ["set", want["y"], WHOLE["own"]["sets"][0]["y"]] and got[1] < got[2]


# ── the Nifty 1000, before its first year is over and after it ────────────────

ROW = "[setRow(SB.list),SB.list.o.map(o=>o[0]),SB.fidx.o.map(o=>o[0]),unpack('1~list_n1000~shares_20')]"


def test_today_the_nifty_1000_is_named_and_cannot_be_chosen():
    row, lists, index, asked = page(ROW, whole=later(0))
    group, after = row[row.index('role="radiogroup"'):row.index('class="oo notyet"')], row[row.index('class="oo notyet"'):]
    assert "n1000" not in lists and lists[-1] == "n750" and "Nifty 1000" not in words(group) and "<input" not in after and "<label" not in after
    assert words(after[after.index(">") + 1:]).startswith("Nifty 1000 From November 2026, when its list begins. A test needs twelve months: the first can run in November 2027.")
    assert "n1000" not in index and asked["d"]["ch"] == {"shares": "20"} and asked["gone"] == ["“Chosen from” at n1000"]
    find = re.search(r'data-find="([^"]*)"', row)[1]
    assert "nifty 1000" in find


def test_the_row_opens_by_itself_when_twelve_months_are_there():
    assert "n1000" not in page(ROW, whole=later(9))[1]
    row, lists, index, asked = page(ROW, whole=later(10))           # the file ends in October 2027: the first test can run in November
    assert lists[-1] == "n1000" and "notyet" not in row and row.count('value="n1000"') == 1 and "From November 2026, with 20 shares." in words(row)
    assert "n1000" not in index and asked == {"d": {"set": None, "ch": {"list": "n1000"}}, "gone": []}


def test_a_test_on_the_nifty_1000_keeps_the_twenty_shares_of_the_portfolio():
    ask = "(d=>[heldN(d),brings(d),chipsOf(d).map(c=>c[1]),pack(d),keyOf(d),keyOf(unpack(pack(d)).d),shown(SB.list,d)])({set:null,ch:{list:'n1000'}})"
    assert page(ask, whole=later(12)) == [20, False, ["Nifty 1000"], "1~list_n1000~shares_20", "list=n1000", "list=n1000", "Nifty 1000"]
    read = st.read("1~list_n1000~shares_20")
    assert read.rules.shares == 20 == st.make({"list": "n1000"}, "live").rules.shares and read.rules.list == "nifty_1000"
