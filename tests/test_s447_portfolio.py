"""S447 on Portfolio: what the page says of its own rules, of the day it went live and of the 750 it counts by is what the code does, and every number of the
rule in a sentence comes from the settings the record runs on."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from src.engine import track_record as tr
from src.newlook import pages
from src.newlook.figures import portfolio
from tests.test_s388_second_reader import cut, said

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
RULES = {"place": 90, "price": 20, "average": 200, "sector": 40, **portfolio.rule_figures(pd.Timestamp("2027-01-28"))}
DATES = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],longDay=s=>+s.slice(8)+' '+MN(s),LD=longDay,dt=s=>new Date(s+'T00:00:00Z'),list3=a=>a.join(' and '),inIN=v=>v.toLocaleString('en-IN'),END='2027-01-01',LIVE0=F.start;\n"
SAID = cut("portfolio", "const RU=F.rules", "\nconst NEWDAY")


def words(rules: dict = RULES, **f) -> dict:
    lists = [["2026-09-01"], ["2026-10-01"], ["2026-11-02"]]
    return said(SAID + ";const out={RESET,RANKED,CHANGED,LIVEDAY,YEAR1,first:MY4(later(LIVE0,11))};", [dict(F=dict(rules=rules, start="2026-09-30", lists=lists) | f)], DATES)[0]


# ── one: the costs are the same in every month, the rules are not ─────────────

def test_what_changed_and_when_is_what_the_record_is_run_on():
    cfg, got = tr.RECORD_CONFIG, portfolio.rule_figures(pd.Timestamp("2027-01-28"))
    assert got["since"] == {"reset": cfg["hold_cap_from"], "members": cfg["members_only_scoring_from"], "average": cfg["ema_warmup_from"], "high": cfg["high_rule_from"], "closes": 30, "days": 365}
    assert len({got["since"][k] for k in ("reset", "members", "average", "high")}) == 1, "one sentence tells all four, by one date"
    assert (got["n"], got["part"], got["top"], got["back"]) == (cfg["top_n"], cfg["buy_size"] * 100, cfg["hold_cap"] * 100, cfg["weight_reset_months"])
    assert got["old"] == {"place": tr.TRACK_RECORD_CONFIG["buffer_n"], "price": 20, "average": tr.TRACK_RECORD_CONFIG["ema_period"]}


def test_no_place_says_that_the_rules_were_the_same_to_december():
    assert "same rules" not in PAGE and PAGE.count("${CHANGED}") == 2
    told = words()
    assert told["CHANGED"].startswith("The costs are the same throughout") and 'href="#made"' in told["CHANGED"]
    assert PAGE.count("${RESET} ${RANKED}") == 1 and "ask('made'" in PAGE


def test_the_shares_are_set_back_every_month_until_november_and_twice_a_year_since():
    told = words()
    assert told["RESET"] == "Until November 2026 every share was set back to 5% of the money each month; since then only in March and September, and at the other checks none may pass 15%."
    assert told["RANKED"] == "Since the ranking of 30 November 2026 only companies of the 750 are scored, an average counts from 30 closes on, and the one-year high is that of 365 days."
    other = {**RULES, "part": 4, "top": 12, "back": [6, 12]}
    assert words(other)["RESET"] == "Until November 2026 every share was set back to 4% of the money each month; since then only in June and December, and at the other checks none may pass 12%."


# ── two: the first live portfolio was bought on 1 October ─────────────────────

def test_the_first_live_portfolio_was_bought_a_day_after_the_live_count_begins():
    books = json.loads(tr.LEDGER_PATH.read_text(encoding="utf-8"))["months"]
    assert min(m for m, r in books.items() if r["origin"] == "recorded") == "2026-10"
    told = words()
    assert told["LIVEDAY"] == "The first live portfolio was bought on 1 October; what that day made is still September’s."
    assert words(lists=[["2026-09-01"]])["LIVEDAY"] == ""
    assert told["YEAR1"] == "2027-10-01" and told["first"] == "September 2027"
    assert not re.search(r"[Ll]ive since \$\{LD\(LIVE0\)\}|All live, before costs|the value, all live", PAGE)
    assert PAGE.count("LIVEDAY") >= 4


# ── three: the 750 of which day ───────────────────────────────────────────────

def test_a_sectors_lead_names_the_day_whose_750_it_is_counted_by():
    days = pd.bdate_range("2026-05-01", "2027-01-01")
    prices, day = pd.DataFrame({"A": range(1, len(days) + 1)}, index=days, dtype=float), pd.Timestamp("2027-01-01")
    assert portfolio.counted_from(prices, day, 6) == pd.Timestamp("2026-07-01") and portfolio.counted_from(prices, day, 1) == pd.Timestamp("2026-12-01")
    asked = []
    portfolio.strength(pd.Series({"A": "X"}), prices, lambda d: asked.append(d) or {"A"}, day)
    assert asked == [pd.Timestamp("2026-07-01"), pd.Timestamp("2026-12-01")]
    assert "the middle one of the 750 of that day" in PAGE and "the middle one of all 750" not in PAGE and "F.sectors.since[0]" in PAGE


# ── four: a place ─────────────────────────────────────────────────────────────

def test_a_share_held_keeps_its_place_by_every_other_selling_line_not_by_the_average_alone():
    assert "keeps its place while above" not in PAGE
    assert "Place: among the shares that pass both filters that day, and those of the portfolio that are past no other selling line" in PAGE


# ── six: no number of the rule is typed ───────────────────────────────────────

def test_the_numbers_in_the_sentences_come_from_the_settings():
    assert RULES["floor"] == [2000, 1000] and RULES["thin"] == 10 and RULES["link"] == 90 and RULES["n1000"] == ["2026-11-12", "2026-11-16"]
    script = re.sub(r"/\*.*?\*/", "", re.sub(r"const PRNAME=.*", "", PAGE), flags=re.S)        # the practice portfolios' names say their own rules
    for typed in (r"₹[12],000", r"1[26] November", r"October 2027", r"₹10 Cr", r"\b90 (trading )?days", r"\b20 shares", r"\b20 equal", r"to 5%", r"15%", r"\b40th place", r"200-day", r"50-day", r"\b0\.3%"):
        assert not re.search(typed, script), typed


# ── the random portfolios, and the years that overlap ─────────────────────────

def test_what_the_sixty_one_of_a_hundred_hangs_on_is_told_from_the_strips():
    code, before = cut("portfolio", "const RESTS=", "\nconst LUCKM") + "const out=RESTS;", ""
    strip = lambda name, rule, middle, beat, kind="worked out before 2026": [name, kind, rule, 0, 0, middle, 0, 0, beat]      # noqa: E731
    years = [strip("2022", -1.7, 6.2, 15.0), strip("2023", 54.1, 50.0, 62.85), strip("2024", 14.9, 28.9, 6.75), strip("2025", -27.9, -3.0, .3)]
    nine = strip("January to September 2026", 44.4, 5.0, 100.0, "worked out")
    told = lambda *s: said(code, [dict(B=dict(strips=list(s), all_months=61.4))], before)[0]        # noqa: E731
    assert told(*years, nine) == "That hangs on January to September 2026 alone, when it beat all of them: in the years before, it beat between almost none and 63 of 100. "
    assert told(*[[*y[:2], 60.0, *y[3:]] for y in years], nine) == "", "the years before stand ahead of the middle one too: nothing hangs on the nine months"
    assert said(code, [dict(B=None)], before) == [""]
    assert "one-year stretches, which overlap, the rules" in PAGE


# ── one word for one thing ────────────────────────────────────────────────────

WORD = re.compile(r"(?<![\w.$#?=])(?<!-)[Ll]ists?\b(?![\w(=.)\]])|\b(?:the|a|this|that|its|random|paper|each|every|these|those|both|two|three|one|other) lists?\b|\b[Mm]odel (?:portfolio|book)\b|\b[Tt]he book\b|[Oo]n paper, no real")
KEYS = ("'t-lists'", '"get-lists"', "'get-lists'", '"t-lists"', "portfolio_lists.csv", "name=list", '"list"')        # addresses, ids and file names stay


def test_no_list_and_no_book_stands_in_a_sentence_of_the_page():
    """The table of docs/archive/S447_ONE_WORD_2027-01-02.md, over every word of the page's script, its downloads and its words for a screen reader, and over
    the names its figures bring along; the disclaimer at the foot stays word for word."""
    script = re.sub(r"/\*.*?\*/", "", PAGE, flags=re.S)
    for k in KEYS:
        script = script.replace(k, "")
    found = [script[max(0, m.start() - 30):m.end() + 30] for m in WORD.finditer(script) if "`" not in m[0]]
    assert not found, found
    html = (pages.STATIC / "pages/portfolio/page.html").read_text(encoding="utf-8")
    seen = re.sub(r"<[^>]+>", " ", html[:html.index('<p class="fine legal">')])
    assert not WORD.search(seen) and "The ranks, the lists, the model book and every" in html
    figures = Path(portfolio.__file__).read_text(encoding="utf-8")
    assert '["The portfolio", number(own), "y"]' in figures and "the list\\u2019s own" not in figures


def test_the_first_words_name_the_paper_portfolio():
    assert PAGE.count("<b>The paper portfolio") == 2 and PAGE.count("<b>A paper portfolio: no real money.</b>") == 2
    assert "'kind','portfolio %','Nifty" in PAGE and ">Portfolios ${ico2('file')}" in PAGE
