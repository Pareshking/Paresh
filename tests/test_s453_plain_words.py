"""S453 (the user, 2 January 2027): "live", "worked out afterwards" and the old and new rules for selling leave the pages; periods have their dates instead. One line on
Portfolio tells the two kinds of months apart, and the Guide has the whole answer. Here the other nine pages: Dashboard, Actions, the stock page, Screener, Guide, Data,
Indices, Sectors and Market. What left and where it still stands: docs/archive/S453/OTHER_PAGES.md."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import guide
from src.newlook.lib import stock_words
from tests.test_s388_stock import share

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("dashboard", "actions", "stock", "screener", "guide", "data", "indices", "sectors", "market")
LEFT = (r"\blive (?:record|rules?|months?|since|from|result|list|portfolio)|(?:went|goes|is|are|was|not) live\b|(?<![-\w.])Live\b(?!\w)|, live\b|worked[ -]out(?:\b)|afterwards|\b(?:old|older|new|earlier) rules?\b"
        r"|rules? (?:for selling )?(?:from|until|since|before) (?:January|December)|(?:tested|tried|counted) on old prices|[Hh]atched|[Ss]tripes")
PLAIN = ("How an amount is worked out", "The rule’s lines are not worked out for it yet", "Worked out for the 750 only",      # a sum is done
         "Hatched: the year is not over.")                                                                                    # Market: another meaning, said beside the picture


def text(page: str, kind: str) -> str:
    """What a reader can see or hear of a file: no comment, no word the Guide's search listens to, no old address."""
    t = re.sub(r"<!--.*?-->|/\*.*?\*/|(?<![:'\"])//[^\n]*", "", (ROOT / "static" / "newlook" / "pages" / page / f"page.{kind}").read_text(encoding="utf-8"), flags=re.S)
    if page == "guide" and kind == "js":
        t, gone = re.subn(r"\bk:'[^']*'|const MORE=\{.*?\};|const OLD=\{.*?\}|(?<=,)\w+:'[^']*'(?=[,}])", "", t, flags=re.S)
        assert gone > 10
    for plain in PLAIN:
        t = t.replace(plain, "")
    return t


def strings(path: Path) -> str:
    """The texts of a Python file that can reach a page: not its explanations and not what it writes into the log."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    quiet = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and getattr(n.func.value, "id", "") == "logger":
            quiet |= {id(x) for x in ast.walk(n)}
    return "\n".join(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in quiet)


def found(t: str) -> list[str]:
    return [t[max(0, m.start() - 50):m.end() + 40] for m in re.finditer(LEFT, t)]


@pytest.mark.parametrize("page", PAGES)
def test_no_page_says_live_worked_out_or_old_and_new_rules(page):
    assert not found(text(page, "html")) and not found(text(page, "js"))
    assert not found(strings(ROOT / "src" / "newlook" / "figures" / f"{page}.py").replace("Live rules\nUntil December 2026\n", ""))          # two names in Backtest's file by which the Guide finds its figures


def test_the_words_looked_for_are_found_where_they_stand():
    for t in ("Worked out afterwards from past prices", "it went live in October", "<b>Live:</b> recorded", "the old rules for selling", "the rules from January 2027", "Hatched: 2026", "a live record of three months"):
        assert found(t), t
    assert not found("f.live, '.plot.live', c-live, aria-live: no word of ours; alive") and not found(strings(ROOT / "src" / "newlook" / "lib" / "stock_words.py"))


@pytest.mark.parametrize("page", PAGES)
def test_the_marks_of_those_words_are_gone(page):
    """A full line, a dashed and a hatched one stood for live, tried and worked out. Actions keeps its dashes: not decided, or a day to come."""
    both = text(page, "html") + text(page, "js")
    assert "k-live" not in both and "k-after" not in both and "line replay" not in both.replace("line replay not", "")
    assert ("k-replay" in both) is (page == "actions") and (page != "actions" or "<b>Dashed:</b> not decided, or a day " in both)


# ── the sentence beside the orange bar, in every state ────────────────────────

OFF = {"on": False, "list__held": False}
SOLD = {"day": "2026-12-31", "price__last": "2026-12-31", "decided": False, "fill": None, **OFF, "list__among": None, "list__plan": None, "fails": ["high"]}
N1000 = share().lists[0] | {"k": "n1000", "of": 1000, "since": "2026-12-01"}
GONE = {"k": "small", "of": 464, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": "sell"}
out = lambda k, why: {"k": k, "of": 467, "why": why}  # noqa: E731
HOLDS = "<b>In the paper portfolio since 2 November:</b> bought at ₹1,542, now <b>+45%.</b> "
LIMITS = "It is sold if it is below <b>₹1,800</b> at the next check, on 28 January, or past 90th place; it is 2nd now."
FREE = "Free places go to the strongest shares above their 50-day average and within 20% of their one-year high, at most 8 of the 20 in one sector. "
STATES = {
    "held": ({"decided": False}, HOLDS + LIMITS),
    "stayed at the check": ({}, HOLDS + "It stayed at the check of 30 December. " + LIMITS),
    "bought before the record begins": ({"day": "2027-01-01", "decided": False, "list__since": "2026-09-01"}, HOLDS.replace("2 November", "1 September 2026") + LIMITS),
    "no purchase price": ({"decided": False, "list__bought": None}, "<b>In the paper portfolio since 2 November.</b> " + LIMITS),
    "level": ({"decided": False, "list__bought": [2230.0, .2]}, "<b>In the paper portfolio since 2 November:</b> bought at ₹2,230, now level. " + LIMITS),
    "at a loss": ({"decided": False, "list__bought": [2600.0, -14.9]}, "<b>In the paper portfolio since 2 November:</b> bought at ₹2,600, now <b>−15%.</b> " + LIMITS),
    "past a limit": ({"decided": False, "list__at": {"high": 2300.0, "averages": 1489.0, "e50": 1900.0, "e200": 1489.0}},
                     HOLDS + "At ₹2,230 it is below its selling limit of <b>₹2,300.</b> If it still is at the next check, on 28 January, it is sold."),
    "sold at the check": ({"list__plan": "sell"}, HOLDS + "It did not pass the check of 30 December and is sold at the close of 31 December."),
    "no close on the day of the check": ({"list__plan": "sell", "price__last": "2026-12-24"}, HOLDS + "It had no close on 30 December, the day of the check, and is sold at the close of 31 December."),
    "bought today": ({"day": "2026-12-31", "decided": False, "fill": None, "list__since": "2026-12-31", "list__bought": [2230.0, 0.0]},
                     "<b>Bought for the paper portfolio at the close of 31 December</b>, at ₹2,230. " + LIMITS),
    "held by two": ({"decided": False, "lists": [share().lists[0], N1000]}, HOLDS + LIMITS + " The Nifty 1000 portfolio holds it too."),
    "held by the Nifty 1000 alone": ({"decided": False, "lists": [share().lists[0] | {"held": False}, N1000]},
                                     "<b>In the Nifty 1000 paper portfolio since 1 December:</b> bought at ₹1,542, now <b>+45%.</b> " + LIMITS),
    "out of its group": ({**OFF, "left": [GONE]}, "<b>In the paper portfolio of smaller companies since 2 November:</b> bought at ₹100, now <b>+12%.</b> It is no longer one of the smaller companies, "
                         "so it is sold at the close of 31 December. The Total Market portfolio does not hold it."),
    "not held": ({**OFF, "decided": False}, "<b>Not in the paper portfolio.</b> " + FREE + "Sai Life passes and is 2nd of the 200 shares counted; the next check is on 28 January."),
    "it is bought": ({**OFF, "list__plan": "buy"}, "<b>Not in the paper portfolio yet.</b> " + FREE + "At the check of 30 December Sai Life was among the best that pass: it is bought at the close of 31 December."),
    "too far below its high": ({**OFF, "list__among": None, "fails": ["high"]}, "<b>Not in the paper portfolio.</b> " + FREE + "For Sai Life that high sets a line of <b>₹1,800</b>; it closed at ₹2,230."),
    "below its average": ({**OFF, "list__among": None, "fails": ["average"]}, "<b>Not in the paper portfolio.</b> " + FREE + "For Sai Life the average is <b>₹1,899</b>; it closed at ₹2,230."),
    "fails both": ({**OFF, "list__among": None, "fails": ["average", "high"]},
                   "<b>Not in the paper portfolio.</b> " + FREE + "Sai Life fails both: its average is <b>₹1,899</b>, 20% under its high is <b>₹1,800</b>; it closed at ₹2,230."),
    "too new": ({**OFF, "price__sessions": 101, "first_check": pd.Timestamp("2027-02-25")}, "<b>Not in the paper portfolio, and it cannot be bought yet:</b> that takes a one-year high of at least 126 trading "
                "days, and this share has 101. The first check it can pass is at the end of February 2027."),
    "just sold": ({**SOLD, "sold": [out("tm", "more than 20% below its one-year high"), out("n1000", "more than 20% below its one-year high")]},
                  "<b>Sold from the paper portfolio at the close of 31 December:</b> at the check it was more than 20% below its one-year high. The Nifty 1000 portfolio sold it too, for the same reason. "
                  + FREE + "For Sai Life that high sets a line of <b>₹1,800</b>; it closed at ₹2,230."),
    "in no group": ({"lists": [], "on": False}, "<b>Not in the paper portfolio, and it cannot be bought:</b> Sai Life is in none of our three groups of companies."),
    "not known": ({**OFF, "list__known": False, "decided": False}, "<b>The paper portfolio could not be read just now,</b> so whether it holds this share is not known. " + FREE
                  + "Sai Life passes and is 2nd of the 200 shares counted; the next check is on 28 January."),
}


@pytest.mark.parametrize("state", STATES)
def test_the_sentence_of_the_stock_page_in_each_state(state):
    k, whole = STATES[state]
    w, _ = stock_words.words(share(**k))
    assert w["rule"].replace("\u00a0", " ") == whole


def test_a_held_share_s_sentence_is_short_and_both_prices_stay_in_the_fold():
    w, r = stock_words.words(share(decided=False))
    assert len(re.sub(r"<[^>]+>", "", w["rule"]).split()) <= 36
    assert [row[1] for row in r["sell"]] == ["₹1,800", "₹1,490", "90th"]


# ── the Guide has the whole answer ────────────────────────────────────────────

def test_the_guide_tells_what_changed_and_the_pages_lead_there():
    js = text("guide", "js")
    assert "['changed','Have the rules changed?'," in js and "Both were chosen by people who had already seen part of the years 2022 to 2025." in js
    answer = js[js.index("['changed',"):js.index("The record, on Portfolio'", js.index("['changed',"))]
    for part in ("Selling.", "Which limits did better?", "Buying.", "Parts of the money.", "Counting.", "Smaller companies.", "sameYears()"):
        assert part in answer, part
    assert 'href="guide#changed"' in text("dashboard", "js") + text("dashboard", "html") and "guide?from=actions#changed" in text("actions", "js")


def test_the_guide_counts_the_same_years_for_both_rules_and_the_market():
    """The table left Portfolio; its figures of 2 January 2027 (docs/archive/S453/RULES_CHANGED.md), from the same count."""
    got = {(r["from"], r["to"]): (r["old"], r["new"], r["index"]) for r in guide.same_years(pd.Timestamp("2027-01-01"))}
    if not got:
        pytest.skip("the record's months or the Sunday job's file are not in this checkout")
    near = lambda a, b: all(abs(x - y) < .6 for p, q in zip(a, b, strict=True) for x, y in zip(p, q, strict=True))  # noqa: E731
    assert near(got["2021-12-31", "2025-12-31"], ([6.3, 27.7], [15.0, 75.1], [12.6, 60.6])) and near(got["2021-10-29", "2026-11-30"], ([17.2, 124], [23.8, 196.3], [10.2, 63.8]))


def test_the_record_s_answer_gives_both_figures_and_their_dates():
    js = text("guide", "js")
    said = js[js.index("{id:'record'"):js.index("{id:'deep'")]
    assert "Only on paper, no real money. This site’s record begins in ${BEGAN}" in said and "Earlier months were calculated from past prices." in said
    assert "${cap(CALC(RB.from,RB.to))}: ${p1(RB.list_pct)}, that index ${p1(RB.index_pct)}. " in said and "real portfolio" not in js
