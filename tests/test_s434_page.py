"""S434: what the Result of a reader's own test says of planted runs: the sentence that answers, the small picture, the table and the folds. The sentences are
the page's own, run in node over what the server's own measures make of the planted lines."""
from __future__ import annotations

import json
import re

import numpy as np
import pytest

from src.engine.owntest import measures
from tests.test_s388_backtest_page import SCRIPT, WHOLE, own_words
from tests.test_s434_measures import ALIKE, BETTER, INDEX, LIVE, ends

FEW = "Would the lead be there without its five best months?"
FOLDS = ["What did ₹1 lakh become?", "How sure is it?", "How rough was the ride?", "Held for one, three or five years?", "How deep did it fall, and how long?", "In which years was it ahead?", "And in which months?", FEW]


@pytest.fixture(scope="module")
def whole() -> dict:
    return WHOLE


def one(x, cash=2.0) -> dict:
    ix = INDEX.reindex(x.index)
    f = lambda v: {"y": round(100 * (float(v.iloc[-1] / v.iloc[0]) ** (365.25 / (v.index[-1] - v.index[0]).days) - 1), 4), "t": 9.0, "fall": {"pct": round(100 * float((v / v.cummax() - 1).min()), 4)}, "l": float(v.iloc[-1]), "me": ends(v),
                   "st": measures.one(v, ix)}
    return {**f(x), "ah": [3, 5], "tr": 40, "cash": cash, "n": 20.0, "few": 20, "won": 50, "days": 90, "waits": {"known": False}, "ix": f(ix), "sure": measures.beside(x, ix)}


def answer(x, live=LIVE, cash=2.0) -> dict:
    """As run_one sends it."""
    yours, rule = one(x, cash), one(live)
    return json.loads(json.dumps({"yours": yours, "live": {k: v for k, v in rule.items() if k != "ix"},
                                  "beside": {**measures.beside(x, live), "cash": measures.with_cash(live, (cash - 2) / 100) if cash > 2 else None}}))


# what the sentences need beside the pieces own_words() takes: the table, the luck of it, the folds
LINE = lambda name: re.search(rf"^const {name}=.*$", SCRIPT, flags=re.M)[0]
BITS = "\n".join((*map(LINE, ("esc", "pm", "odd", "CLEAR")), SCRIPT[SCRIPT.index("const ABS=NA"):SCRIPT.index("function headline(R)")],
                  SCRIPT[SCRIPT.index("/* what one run tells beside"):SCRIPT.index("function ownResult()")]))
MIX = {"set": None, "ch": {"ever": "20", "sectors": "3"}}


def said(whole, got: dict, d: dict | None = None, nth: int = 1) -> dict:
    """The sentence, the notes, the table, and the folds with the rows of the small picture (None for an older answer)."""
    d = d or MIX
    got = own_words(whole, f"(()=>{{const d={json.dumps(d)},R=solve(d,{json.dumps(got)}),E=more(R,{nth});return{{kind:R.kind,head:headline(R),notes:notes(d,R),table:table(R,R.kind==='live'?null:[R.you]),folds:E&&E[0],small:E&&E[2],luck:luck(R,{nth}),sh:[R.you,R.live,R.ix].map(q=>[q.sh,sharpeOf(q.me)])}}}})()", BITS)
    for k in ("folds", "table"):
        assert got[k] is None or not re.search(r"NaN|undefined|null|\[object", got[k]), re.search(r".{80}(NaN|undefined|null|\[object)", got[k])
    return got


def heads(html: str) -> list[tuple[str, str]]:
    return re.findall(r"<summary><b>(.*?)</b><span>(.*?)</span></summary>", html)


def test_two_identical_runs(whole):
    got = said(whole, answer(LIVE))
    assert got["head"][0] == "The same as today’s rule." and "touched no trade" in got["head"][1]
    assert [r[0] for r in got["small"]] == ["the Nifty 500"] and "The same trades as today’s rule" in dict(heads(got["folds"]))["How sure is it?"]


def test_a_clearly_better_run_is_never_called_better(whole):
    """One run on one buying day: the page's “Better, on paper” needs five days and double costs."""
    got = said(whole, answer(BETTER), nth=12)
    n = answer(BETTER)["beside"]["all"]["ahead"]
    assert got["head"][0] == f"Perhaps more than luck: it was ahead of today’s rule in {n} of 100 reshuffled pasts, clearly ahead." and "run once, on one buying day and at one cost" in got["head"][1]
    assert not re.search(r"Better, on paper|>Better", " ".join(got["head"]) + got["folds"].split("What are reshuffled pasts")[0])
    assert "You have tried twelve changes. Were none of them truly better than today’s rule" in got["folds"]
    assert [r[0] for r in got["small"]] == ["today’s rule", "the Nifty 500"] and got["small"][0][4] > 0


def test_a_run_like_the_rule_is_a_coin_toss_or_not_clear(whole):
    a = answer(ALIKE)
    got = said(whole, a)
    n = a["beside"]["all"]["ahead"]
    assert got["head"][0] == f"Cannot tell whether it is better: it was ahead in {n} of 100 reshuffled pasts{', a coin toss' if 40 <= n <= 60 else ''}."
    assert [q for q, _ in heads(got["folds"])] == FOLDS


@pytest.mark.parametrize("n,word", [(3, ", clearly behind"), (10, ", just at the line"), (22, ""), (40, ", a coin toss"), (60, ", a coin toss"), (61, ""), (90, ", just at the line"), (96, ", clearly ahead")])
def test_the_word_for_how_often_it_was_ahead(whole, n, word):
    a = answer(ALIKE)
    a["beside"]["all"]["ahead"] = n
    assert said(whole, a)["head"][0] == f"{'Not better than today’s rule: it was ahead' if n <= 10 else 'Perhaps more than luck: it was ahead of today’s rule' if n >= 90 else 'Cannot tell whether it is better: it was ahead'} in {n} of 100 reshuffled pasts{word}."


def test_three_years_only_say_that_they_are_too_short(whole):
    a = answer(*(x["2023-11-30":] for x in (BETTER, LIVE)))
    got = said(whole, a, {"set": None, "ch": {"ever": "20", "sectors": "3", "from": "293"}})
    assert "run once, on one past and one buying day" in got["head"][1] and got["small"] == []
    told = dict(heads(got["folds"]))
    assert told["How sure is it?"] == "Too short to say: under five years" and told["Held for one, three or five years?"].startswith("Rolling three years: ")
    assert any("Under five years: too short" in t for t in got["notes"]) and "5 years" not in got["folds"] and "Made money, of 26 and 2 starts" in got["folds"]


def test_mostly_cash_is_set_beside_the_rule_with_as_much_cash(whole):
    half = (1 + .4 * LIVE.pct_change().fillna(0)).cumprod()
    a = answer(half, cash=60.0)
    got, told = said(whole, a), a["beside"]["cash"]
    note = next(t for t in got["notes"] if "stayed in cash" in t)
    assert "Much of this result is cash. Today’s rule with as much in cash all the time: " in note and f"{told['y']:.1f}% a year" in note and f"deepest fall −{abs(told['fall']):.1f}%" in note
    assert "Money in cash does not swing: yours held 60% in cash, today’s rule 2%." in got["folds"]


def test_another_list_has_no_part_before_2010(whole):
    a = answer(*(x["2016-03-31":] for x in (BETTER, LIVE)))
    got = said(whole, a, {"set": None, "ch": {"list": "mid150", "ever": "20"}})
    sure = got["folds"].split("How sure is it?")[1].split("How rough was the ride?")[0]
    assert "All months" in sure and '<span class="nm">Before 2010</span>' not in sure and '<span class="nm">Since 2010</span>' not in sure


def told_of(html: str, question: str) -> tuple[str, str]:
    """(the answer beside the question, the words of the fold) without their marks."""
    part = html.split(f"<b>{question}</b><span>")[1].split("</details>")[0]
    first, rest = part.split("</span></summary>", 1)
    return first, re.sub(r"<[^>]+>", " ", rest)


def test_the_five_best_months_are_told_with_the_five_worst(whole):
    a = answer(BETTER)
    few, by_index = a["beside"]["few"], a["yours"]["sure"]["few"]
    first, text = told_of(said(whole, a)["folds"], FEW)
    assert first == f"On today’s rule: yes, still {few['less'][0]:.1f} points a year. On the Nifty 500: yes, still {by_index['less'][0]:.1f} points a year"
    assert f"Without its five best months yours would still be {few['less'][0]:.1f} points a year ahead of today’s rule instead of {few['gap']:.1f}." in text
    assert f"Without its five worst it would be {few['less'][1]:.1f} points a year ahead." in text
    assert "With shares a few months always weigh much: the Nifty 500 itself made" in text and "How usual is that? Of the reshuffled pasts in which yours was ahead of today’s rule," in text
    assert "Today’s rule on the Nifty 500" in text and text.count("Fifth") == 2 and "better" not in text


def test_a_run_behind_the_rule_has_no_lead_to_carry(whole):
    a = answer(LIVE, live=BETTER)
    few = a["beside"]["few"]
    first, text = told_of(said(whole, a)["folds"], FEW)
    assert first.startswith("It has no lead on today’s rule. On the Nifty 500: yes, still ")
    assert f"Without its five worst months yours would still be {-few['less'][1]:.1f} points a year behind today’s rule instead of {-few['gap']:.1f}." in text and "were not behind without their own five worst months" in text


def test_the_five_months_where_there_is_nothing_to_tell(whole):
    """Two identical runs, only another cost, too few months, an answer from before it was counted."""
    first, text = told_of(said(whole, answer(LIVE))["folds"], FEW)
    assert "today’s rule" not in first and "Month by month it is the same as today’s rule." in text and "On today’s rule" not in text
    _, text = told_of(said(whole, answer(LIVE * np.exp(-np.linspace(0, .1, len(LIVE)))), {"set": None, "ch": {"cost": "0.6"}})["folds"], FEW)
    assert "only the cost is another, so no single month makes that gap" in text and "On today’s rule" not in text
    first, text = told_of(said(whole, answer(*(x["2025-04-30":] for x in (BETTER, LIVE))), {"set": None, "ch": {"ever": "20", "from": "310"}})["folds"], FEW)
    assert first == "Too short to say" and "Five months are too large a part of 20." in text
    a = answer(BETTER)
    for x in (a["yours"]["sure"], a["live"]["sure"], a["beside"]):
        x.pop("few")
    assert FEW not in dict(heads(said(whole, a)["folds"]))


def test_an_older_answer_keeps_the_old_words(whole):
    """Kept by the tab from before S434: no block, no fault, and the sentence, the table and the words on luck that stood there."""
    a = answer(BETTER)
    for k in ("yours", "live"):
        a[k].pop("st"), a[k].pop("sure", None)
    a["yours"]["ix"].pop("st")
    a.pop("beside")
    got = said(whole, a)
    assert got["folds"] is None and got["small"] is None and got["head"][0] in ("Higher, on paper.", "About the same, on paper.") and "What luck could do" in got["luck"]
    assert "Return for its swing (Sharpe ratio)" in got["table"]
    page = SCRIPT[SCRIPT.index("function ownResult()"):SCRIPT.index("let PICS=")]
    assert "What ₹1 lakh became</h3><figure class=\"viz\" id=\"o-line\"></figure>" in page and "else grow($('#o-line')" in page


def test_only_the_cost_or_the_tax_is_another(whole):
    cost = said(whole, answer(LIVE * np.exp(-np.linspace(0, .1, len(LIVE)))), {"set": None, "ch": {"cost": "0.6"}})
    assert cost["kind"] == "cost" and [r[0] for r in cost["small"]] == ["the Nifty 500"] and "That is arithmetic" in cost["folds"] and "Ahead of today’s rule in" not in cost["folds"]
    a = answer(LIVE)
    a["yours"]["t"] = 12.0
    tax = said(whole, a, {"set": None, "ch": {"taxs": "0"}})
    assert tax["kind"] == "tax" and tax["head"] == ["Only the tax is another one.", "The same shares on the same days: 12.0% a year after tax instead of 9.0%."]


def test_the_ratio_is_the_same_by_the_page_and_by_the_server(whole):
    """The page works it out from the month ends for a run without the block; the server from the daily line."""
    for kept, made in said(whole, answer(BETTER))["sh"]:
        assert kept == pytest.approx(made, abs=.005)


def test_a_check_on_another_day_begins_in_the_same_month_as_the_others(whole):
    """It fills its first order in June 1999, a month of its own: the lines stood one month apart in the picture."""
    lines = own_words(whole, "[since1([1,2,4,8],'1999-06',0),since1([1,2,4,8],'1999-07',0),since1([1,2,4,8],undefined,0),isoM(0),mIdx('1999-07'),isoM(126)]")
    assert lines == [[1, 2, 4], [1, 2, 4, 8], [1, 2, 4, 8], "1999-06", 1, "2009-12"]


def test_what_is_gone_for_good_stays_gone():
    """Approved on 30 December 2026: the words that went, among them a whole count said as “every”."""
    folds = SCRIPT[SCRIPT.index("/* THE FOLDS OF A RESULT (S434)"):SCRIPT.index("function ownResult()")]
    assert not re.search(r"right 5\d%|[Ee]very (3-year|three-year)|±|since 2012|you should|worth buying", folds)


def test_the_page_names_the_ratio_too():
    assert "['Sharpe ratio: average return divided by swing, no interest taken off',2],['Sortino ratio: the same by the swings downward only',2]" in SCRIPT


def test_a_picture_has_one_version():
    """The fall, the years, the months, the last twelve months and the lead are drawn by one function each, for the page and for the sheet."""
    for name, host in (("fallPic", "#c-fall"), ("yearsPic", "#c-years"), ("monthsPic", "#c-mgrid"), ("rollPic", "#c-roll"), ("leadPic", "#c-lead")):
        assert SCRIPT.count(f"const {name}=") == 1 and f"tf('{host}',{name}(" in SCRIPT and re.search(rf"inSheet\(h2?,{name}\(", SCRIPT), name
