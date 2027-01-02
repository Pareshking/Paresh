"""S447 on Portfolio: what the page says of its own rules, of the day it went live and of the 750 it counts by is what the code does, and every number of the
rule in a sentence comes from the settings the record runs on."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import pytest

from src.engine import track_record as tr
from src.newlook import pages
from src.newlook.figures import portfolio
from src.newlook.lib import past_prices
from tests.test_s388_second_reader import cut, said

PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
RULES = {"place": 90, "price": 20, "average": 200, "sector": 40, **portfolio.rule_figures(pd.Timestamp("2027-01-28"))}
DATES = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],longDay=s=>+s.slice(8)+' '+MN(s),LD=longDay,dt=s=>new Date(s+'T00:00:00Z'),list3=a=>a.join(' and '),inIN=v=>v.toLocaleString('en-IN'),END='2027-01-01',LIVE0=F.start;\n"
SAID = "const M1='2026-10',OUT=F.out||[],B=F.before||null;\n" + cut("portfolio", "const RU=F.rules", "\nconst NEWDAY")


def words(rules: dict = RULES, **f) -> dict:
    lists = [["2026-09-01"], ["2026-10-01"], ["2026-11-02"]]
    return said(SAID + ";const out={RESET,BEGINS,LIVEDAY,YEAR1,first:MY4(later(LIVE0,11))};", [dict(F=dict(rules=rules, start="2026-09-30", lists=lists) | f)], DATES)[0]


# ── one: the costs are the same in every month, the rules are not ─────────────

def test_what_changed_and_when_is_what_the_record_is_run_on():
    cfg, got = tr.RECORD_CONFIG, portfolio.rule_figures(pd.Timestamp("2027-01-28"))
    assert got["since"] == {"reset": cfg["hold_cap_from"], "members": cfg["members_only_scoring_from"], "average": cfg["ema_warmup_from"], "high": cfg["high_rule_from"], "closes": 30, "days": 365}
    assert len({got["since"][k] for k in ("reset", "members", "average", "high")}) == 1, "one sentence tells all four, by one date"
    assert (got["n"], got["part"], got["top"], got["back"]) == (cfg["top_n"], cfg["buy_size"] * 100, cfg["hold_cap"] * 100, cfg["weight_reset_months"])
    assert got["old"] == {"place": tr.TRACK_RECORD_CONFIG["buffer_n"], "price": 20, "average": tr.TRACK_RECORD_CONFIG["ema_period"]}


def test_what_changed_in_the_rules_is_told_by_the_guide():
    """S453 (the user, 2 January 2027): the page does not tell it any more; it says nothing that denies it, and its one link goes to the Guide. Each fact of the fold stands in the archive."""
    assert "same rules" not in PAGE and "ask('made'" not in PAGE and '#made' not in PAGE and PAGE.count('href="guide#changed"') == 1
    kept = (Path(portfolio.__file__).resolve().parents[3] / "docs/archive/S453/RULES_CHANGED.md").read_text(encoding="utf-8")
    got = portfolio.rule_figures(pd.Timestamp("2027-01-28"))
    for fact in ("The costs are the same in every month, the rules are not.", "Until November 2026 every share was set back to 5% of the money each month; since then only in March and September, and at the other checks none may pass 15%.",
                 "Since the ranking of 30 November 2026 only companies of the 750 are scored, an average counts from 30 closes on, and the one-year high is that of 365 days.",
                 f"a share was kept down to {got['old']['place']}th place, while it was above its {got['old']['average']}-day average and no more than {got['old']['price']}% below its one-year high.",
                 "October was recorded on 3 November 2026, November on 1 December 2026, December on 1 January 2027."):
        assert fact in kept, fact


def test_how_a_share_that_has_grown_is_cut_back():
    told = words()
    assert told["RESET"] == "A share that has grown is cut back: in March and September each is set to 5% of the money again, and at the other checks none may pass 15%."
    other = {**RULES, "part": 4, "top": 12, "back": [6, 12]}
    assert words(other)["RESET"] == "A share that has grown is cut back: in June and December each is set to 4% of the money again, and at the other checks none may pass 12%."


# ── two: the first live portfolio was bought on 1 October ─────────────────────

def test_the_first_live_portfolio_was_bought_a_day_after_the_live_count_begins():
    books = json.loads(tr.LEDGER_PATH.read_text(encoding="utf-8"))["months"]
    assert min(m for m, r in books.items() if r["origin"] == "recorded") == "2026-10"
    told = words()
    assert told["LIVEDAY"] == "October’s shares were bought at the close of 1 October: that day was still made by those of September."
    assert words(lists=[["2026-09-01"]])["LIVEDAY"] == ""
    assert told["YEAR1"] == "2027-10-01" and told["first"] == "September 2027"
    assert not re.search(r"[Ll]ive since \$\{LD\(LIVE0\)\}|All live, before costs|the value, all live", PAGE)
    assert "before costs. '+LIVEDAY+" in PAGE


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
    assert "Place: among the shares that pass both filters that day, and those of the portfolio that are past no other selling limit" in PAGE


# ── six: no number of the rule is typed ───────────────────────────────────────

def test_the_numbers_in_the_sentences_come_from_the_settings():
    assert RULES["floor"] == [2000, 1000] and RULES["thin"] == 10 and RULES["link"] == 90 and RULES["n1000"] == ["2026-11-12", "2026-11-16"]
    script = re.sub(r"/\*.*?\*/", "", re.sub(r"const PR(?:NAME|DIFF)=.*", "", PAGE), flags=re.S)        # the practice portfolios' names say their own rules
    for typed in (r"₹[12],000", r"1[26] November", r"October 2027", r"₹10 Cr", r"\b90 (trading )?days", r"\b20 shares", r"\b20 equal", r"to 5%", r"15%", r"\b40th place", r"200-day", r"50-day", r"\b0\.3%"):
        assert not re.search(typed, script), typed


# ── the random portfolios, and the years that overlap ─────────────────────────

def test_what_the_sixty_one_of_a_hundred_hangs_on_is_told_from_the_strips():
    code, before = cut("portfolio", "const RESTS=", "\nconst LUCKM") + "const out=RESTS;", "const OUTK='worked out';"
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
    assert "'period','portfolio %','Nifty" in PAGE and ">Portfolios ${ico2('file')}" in PAGE


# ── today's rules on the same 750, and the other pages' figures for the same fall and year ───────────────────────────────────────────────────────

ELSE = cut("portfolio", "const RP=F.rule", "\n/* the gain of the months before the record")
TELL = ELSE + "\nconst out=[FALLS.map(r=>r.map(c=>c.replace(/<small>/g,' | ').replace(/<[^>]+>/g,'')))][0];"
FLAT = "const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],dt=s=>new Date(s+'T00:00:00Z'),flat=v=>Math.abs(v).toFixed(1),pc=v=>(v<0?'\\u2212':'+')+flat(v),B=F.before;\n"
PAST = {"fell_pct": 36.8, "index_fell_pct": 19.0, "since": "2021-10-29", "to": "2026-11-30", "a_year_pct": 23.8, "index_a_year_pct": 10.2, "fell_from": "2024-07-09", "fell_low": "2026-03-23"}
BEFORE = {"fall": {"a": -41.0, "from": "2024-10-15", "low": "2026-03-23"}, "months": [["2021-11", 3.7]], "to": "2026-11-30"}
ELSEWHERE = {"fall": 29.2, "low": "2026-03-27", "deep": {"pct": -66.0, "from": "2000-03-07", "low": "2001-09-17", "since": "1999-06-30"}, "years": {"2025": [-14.5, -14.0]}}


def test_every_deepest_fall_stands_in_one_table_the_portfolio_first():
    """The portfolio, the market, and the deepest that the rule has had on Backtest: the smaller fall of the rules on the portfolio's own years is on Dashboard and Backtest (S453)."""
    told = lambda **f: said(TELL, [dict(F=dict(rule=PAST, before=BEFORE, elsewhere=ELSEWHERE) | f)], FLAT)[0]       # noqa: E731
    assert told() == [["The portfolio | Nov 2021 to Nov 2026", "41.0% | Oct 2024 to Mar 2026"], ["The market | the same years", "19.0%"],
                      ["The rule on Backtest | without the 250 smallest, since Jul 1999", "66.0% | Mar 2000 to Sep 2001"]]
    assert [r[1][:5] for r in told(rule={})] == ["41.0%", "66.0%"] and [r[1][:5] for r in told(elsewhere=None)] == ["41.0%", "19.0%"], "without a file its row is not there"
    other = told(before={**BEFORE, "to": "2026-12-31"})
    assert other[0][0] == "The portfolio | Nov 2021 to Dec 2026" and other[1][0] == "The market | Nov 2021 to Nov 2026", "other years are named, never called the same"


def test_the_yearly_rates_are_read_with_the_falls(tmp_path, monkeypatch):
    held = json.loads(past_prices.FILE.read_text(encoding="utf-8"))["total_market_universe"]
    got = portfolio.todays_rule(pd.Timestamp(held["to"]))
    assert got["a_year_pct"] == pytest.approx(held["rule"][0] * 100, abs=.06) and got["index_a_year_pct"] == pytest.approx(held["total_market"][0] * 100, abs=.06)
    assert got["fell_from"] < got["fell_low"] and "way" not in got and "since_1999" not in got
    monkeypatch.setattr(portfolio.past_prices, "rule_on_past_prices", lambda **_: {})
    assert portfolio.todays_rule(pd.Timestamp("2027-01-01")) == {}


def test_backtests_own_figures_are_read_from_its_file_and_not_without_it(tmp_path, monkeypatch):
    got, held = portfolio.on_backtest(), json.loads(past_prices.TESTED.read_text(encoding="utf-8"))
    assert got["fall"] == pytest.approx(held["R"]["jan"]["lastfall"]["pct"], abs=.06) and got["years"]["2025"][0] == pytest.approx(next(r[2] for r in held["years"] if r[0] == 2025), abs=.06)
    monkeypatch.setattr(past_prices, "TESTED", tmp_path / "none.json")
    assert portfolio.on_backtest() is None


# ── what the record left out, and what a place is counted in ─────────────────

def test_the_month_recorded_without_a_share_is_told_beside_the_record_and_dated():
    months = json.loads((Path(portfolio.__file__).resolve().parents[3] / "data" / "track_record_nano.json").read_text(encoding="utf-8"))["months"]
    rows = [[m, "live", round(r["strategy"] * 100, 1)] for m, r in months.items()]
    got = portfolio.left_out("smaller_companies", rows)
    assert got and got["recorded"] == round(months["2026-10"]["strategy"] * 100, 1), "the record itself is not changed"
    assert portfolio.left_out("nifty_1000", rows) is None and portfolio.left_out("smaller_companies", [["2026-10", "live", -6.6]]) is None
    line = cut("portfolio", "const leftOut=", "\nconst young=") + "\nconst out=[leftOut({left_out:F}),leftOut({left_out:null})];"
    told = said(line, [dict(F=got)], FLAT.replace(",B=F.before", "") + "const LD=longDay;")[0]
    assert told == ["October 2026 was counted without STL Networks, for which our files had no prices then; it fell 21%. With it the month would be \u22126.6 before costs; "
                    "the \u22125.7 here stays. Found on 2\u00a0January 2027.", ""]


def test_a_place_is_said_to_be_one_of_those_that_pass():
    """The Screener, a share's own page and Sectors count a place in all 750; here only what passes both filters is counted."""
    assert r"['Place now, of\u00a0those\u00a0that\u00a0pass'," in PAGE
    assert "place of those that pass both filters" in cut("portfolio", "const RULE=()=>", ",UNDER=")
    assert "A place is the one among the shares that passed both filters that day." in PAGE
