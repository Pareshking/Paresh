"""S438 (owner, 2 January 2027): a reading says what it counts, the rule for selling is told in the order it is used ("Are we using 50 days average also??"),
and a heading says what is so now before it says when it is decided ("We already have 1 Jan price"). Dashboard, Actions and Guide."""
import re

import pandas as pd
import pytest

from tests.test_s388_second_reader import PAGES, cut, said

MINE = ("dashboard", "actions", "guide")
PLAIN = ".replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ')"


def script(page: str) -> str:
    return (PAGES / page / "page.js").read_text(encoding="utf-8")


# ── the rule for selling ──────────────────────────────────────────────────────

@pytest.mark.parametrize("page", MINE)
def test_the_rule_is_never_told_as_both_averages(page):
    text = script(page)
    assert not re.search(r"below both|both (?:its )?averages|and 50-day averages|averages, of", text)
    if page == "guide":         # S448: the short rule, and here alone its one exception
        assert "stays while it is above its ${RU.buy}-day one" in text and "unless it is above" not in text
        return
    assert not re.search(r"unless (?:it is )?above its|not above its", text) and re.search(r"below its (?:<b>)?\$\{(?:Q|RULE)\.average\}-day average", text)


def test_the_rule_of_the_words_is_the_rule_of_the_code():
    """Between the two averages a share is kept; below both it is sold (exit_watch.assess, the rules from January 2027)."""
    from src.engine.exit_watch import assess, rules_at
    row = {"Close": 100.0, "% High": -5.0, "Near 52W High": "✅", "Rank": 1}
    at = lambda short, long: {**row, "Above 50 EMA": "✅" if short > 0 else "❌", "Above 200 EMA": "✅" if long > 0 else "❌", "% 50 EMA": short, "% 200 EMA": long}  # noqa: E731
    table = pd.DataFrame([{"Symbol": s, **at(*v)} for s, v in {"OVER": (3, 4), "FIFTY": (3, -4), "LONG": (-3, 4), "UNDER": (-3, -4)}.items()])
    got = assess(table, list(table["Symbol"]), rules_at(pd.Timestamp("2027-01-28"))).set_index("Symbol")["status"]
    assert {s: v == "sell" for s, v in got.items()} == {"OVER": False, "FIFTY": False, "LONG": False, "UNDER": True}


def test_why_a_share_left_is_told_in_the_same_order():
    """Said once, in the record: Actions, the stock page and the trades of Portfolio read it there."""
    from src.newlook.lib.record import because
    assert because("Trend Breakdown (< 200 EMA)") == "below its 200-day average and not above its 50-day one"


# ── what is so now, and when it is decided ────────────────────────────────────

DASH = ("const WD=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],shares=n=>`${num(n)} share${n===1?'':'s'}`,gone=(d,now)=>d<now.slice(0,10)||(d===now.slice(0,10)&&now.slice(11)>='15:30');")


def test_dashboard_says_who_is_past_a_limit_not_who_would_leave():
    piece = cut("dashboard", "const goneFrom=", "\n") + cut("dashboard", "const pastNow=", "/* of which closes that speaks") + f"const out=pastNow(L,{{asOf:'2027-01-01'}}){PLAIN};"
    L = lambda *g: dict(L=dict(leaving=[dict(s=str(i), off=o) for i, (o, _) in enumerate(g)], by={str(i): dict(rule=r) for i, (_, r) in enumerate(g)}))  # noqa: E731
    got = said(piece, [L(), L((None, "place")), L((None, "place"), (None, "price")), L((None, "close")), L(("x", "place")), L((None, "average"), (None, "close"), ("x", "place"), ("x", "place"))], DASH)
    assert got == ["No share is past its selling limit", "One share is past its selling limit", "Two shares are past their selling limits", "One share has no close of 1 January",
                   "One share is no longer in its index",
                   "One share is past its selling limit, one has no close of 1 January, two are no longer in their index"]


def test_dashboard_names_the_closes_that_decide():
    piece = cut("dashboard", "const decided=", "/* fewer than 20 pass") + f"const out=decided(v,known){PLAIN};"
    v = lambda now, **k: dict(known=False, v=dict(dict(next=["2027-01-28", "2027-01-29"], asOf="2027-01-01", now=now, wait=False, late=0), **k))  # noqa: E731
    got = said(piece, [v("2027-01-02T10:00"), v("2027-01-28T10:00", asOf="2027-01-27"), v("2027-01-28T17:00", asOf="2027-01-27", wait=True),
                       dict(v("2027-01-28T21:00", asOf="2027-01-28"), known=True)], DASH)
    assert got == ["By the closes of 1 January. Selling is decided on the closes of Thu 28 January", "By the closes of 27 January. Selling is decided on today’s closes, Thu 28 January",
                   "By the closes of 27 January. Selling was due to be decided on the closes of Thu 28 January, which are not here yet", "Decided on the closes of Thu 28 January"]


def test_dashboard_says_who_follows_without_a_would():
    piece = cut("dashboard", "const namesOf=", "function next(v,k,L){") + "const out=nextIn(come,n);"
    a, b = dict(z="Eternal", p=7), dict(z="Honasa", p=13)
    assert said(piece, [dict(come=[a], n=1), dict(come=[a, b], n=2), dict(come=[a], n=3), dict(come=[], n=2), dict(come=[b], n=0), dict(come=[], n=0)]) == [
        "If it leaves, Eternal (7th) takes its place.", "If both leave, Eternal (7th) and Honasa (13th) take their places.", "If all three leave, Eternal (7th) comes in.",
        "If both leave, no share comes in.", "First in line for the free place: Honasa (13th).", "None comes in unless one leaves."]
    assert not re.search(r"would leave\.|If it were decided today|would take (?:its|their)", script("dashboard"))


def test_the_head_of_actions_says_it_the_same_way():
    stub = ("const AV='200-day average',RULE={place:90,price:20,average:200},NOW='2027-01-04',EVE=false,AFTER=false,CHECK=false,L={check:'2027-01-28'},when=()=>'on 28 January',"
            "isPast=()=>late,nn=n=>n?num(n):'none',fn=x=>x,inn=x=>x;")
    piece = stub + cut("actions", "const headline=", "/* under it: of which closes") + f"const out=headline(){PLAIN};"
    q = lambda c, why="place 95, past the 90th": dict(c=c, why=why)  # noqa: E731
    P = lambda out, come, **k: dict(dict(OVER="", late=False, PLAN=dict(out=out, come=come, ins=[{}] * (20 - len(out)))), **k)  # noqa: E731
    got = said(piece, [P([q("A")], [q("X")]), P([q("A"), q("B")], [q("X")]), P([q("A"), q("B"), q("C")], [q("X"), q("Y"), q("Z")]), P([q("A", "no close on the day of the check")], []),
                       P([], [], OVER="late", late=True)])
    assert got == ["A is past its selling limit. X is next in line. It is decided on 28 January.", "A and B are past their selling limits. Only one is in line to come in. It is decided on 28 January.",
                   "Three are past their selling limits. Three are next in line. It is decided on 28 January.", "A is due to leave. None is in line to come in. It is decided on 28 January.",
                   "None of the 20 is past its selling limit. It was to be decided on 28 January."]


def test_a_long_reason_is_broken_into_lines_beside_its_name():
    piece = cut("actions", "const fitted=", "\nconst BANDS") + ";const out=fitted(t,28);"
    assert said(piece, [dict(t="below its 200-day average and not above its 50-day one"), dict(t="place 124, past the 90th")]) == [
        ["below its 200-day average", "and not above its 50-day one"], ["place 124, past the 90th"]]
