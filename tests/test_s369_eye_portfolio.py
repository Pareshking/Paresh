"""What readers who saw Portfolio for the first time did not understand, 2 January 2027 (S369, the eye check): each test holds one of the mends."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import rule_past
from src.newlook import pages
from src.newlook.figures import portfolio
from src.newlook.lib import past_prices
from tests.test_s388_second_reader import cut, said

ROOT = Path(__file__).resolve().parents[1]
PAGE = (pages.STATIC / "pages/portfolio/page.js").read_text(encoding="utf-8")
SMALL = ("const YR4=s=>s.slice(0,4),MN=s=>MON[+s.slice(5,7)-1],dt=s=>new Date(s+'T00:00:00Z'),flat=v=>Math.abs(v).toFixed(1),pc=(v,p=1)=>(v<0?'\\u2212':'+')+Math.abs(v).toFixed(p)+'%',"
         "LD=s=>+s.slice(8)+' '+MN(s),cap=t=>t[0].toUpperCase()+t.slice(1),num=n=>['none','one','two','three','four'][n],list3=a=>a.length<2?a[0]:a.slice(0,-1).join(', ')+' and '+a.at(-1);\n")
PLAIN = ".replace(/<small>/g,' | ').replace(/<[^>]+>/g,'')"


# ── the card "Live" names the deepest fall (P1) ───────────────────────────────

def test_the_card_names_the_deepest_live_fall_with_its_days():
    """It stood eleven screens lower; the only fall in the card was how far it is below its high now, 5.5% instead of 12.7%."""
    code = cut("portfolio", "const inAll=", ";\n") + ";" + cut("portfolio", "const spell=", "\n/* the last day") + "const out=record3(...A)" + PLAIN + ";"
    fall = {"a": -12.7, "from": "2026-10-07", "low": "2026-10-23"}
    got = said(code, [{"A": a} for a in ([3, 1, "January", -.4, fall], [3, 1, "January", -.4, None], [0, 0, "January", -.4, fall], [3, 1, "January", -.4, {**fall, "low": "2026-11-02"}])], SMALL)
    assert got == ["Ahead in one of three finished months. Too short to judge. Deepest fall: 12.7%, 7 to 23 October.",
                   "Ahead in one of three finished months. In January so far it is behind. Too short to judge.",
                   "No finished month yet. In January so far it is behind. Too short to judge. Deepest fall: 12.7%, 7 to 23 October.",
                   "Ahead in one of three finished months. Too short to judge. Deepest fall: 12.7%, 7 October to 2 November."]
    assert "LAST[4],F.falls&&F.falls.live)" in PAGE and PAGE.count("y.fall)") == 2, "the two younger portfolios name theirs too"


def test_the_younger_portfolios_bring_their_deepest_fall_along():
    source = Path(portfolio.__file__).read_text(encoding="utf-8")
    assert '"fall": record.fall(record.days(y, index, mom, start, y.as_of), index)' in source


# ── both rules and the market over the same years (P12) ───────────────────────

def held_rows() -> list[dict]:
    months = json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))["months"]
    return [{"m": m, "k": "live" if r["origin"] == "recorded" else "worked out", "a": r["strategy"] * 100} for m, r in months.items()]


def test_both_rules_stand_over_the_same_years_and_the_older_ones_are_the_record():
    day = pd.Timestamp("2027-01-01")
    before = portfolio.before(pd.Timestamp(json.loads(past_prices.WEEKLY.read_text(encoding="utf-8"))["prices_to"]))
    got = portfolio.same_years(held_rows(), before, day)
    assert [r["whole"] for r in got] == [True, False]
    assert got[0]["old"][1] == pytest.approx(before["four_years"][0], abs=.06) and got[0]["index"][1] == pytest.approx(before["four_years"][1], abs=.06)
    months = {r[0]: r[1] for r in before["months"]} | {r["m"]: r["a"] for r in held_rows()}
    whole = np.prod([1 + v / 100 for m, v in months.items() if m <= got[1]["to"][:7]])
    years = (pd.Timestamp(got[1]["to"]) - pd.Timestamp(got[1]["from"])).days / 365.25
    assert got[1]["old"] == [pytest.approx((whole ** (1 / years) - 1) * 100, abs=.06), pytest.approx((whole - 1) * 100, abs=.06)]
    run = json.loads(past_prices.FILE.read_text(encoding="utf-8"))["total_market_universe"]
    if run["to"] == got[1]["to"]:
        assert got[1]["new"][0] == pytest.approx(run["rule"][0] * 100, abs=.06) and got[1]["index"][0] == pytest.approx(run["total_market"][0] * 100, abs=.06), "Dashboard's 23.8% and 10.2%"


def test_a_span_the_older_rules_do_not_fill_is_not_set_beside_them(monkeypatch):
    rows = [{"m": str(m), "k": "live", "a": 1.0} for m in pd.period_range("2021-11", "2027-02", freq="M")]
    held = lambda *spans: monkeypatch.setattr(past_prices, "counted", lambda *a, **k: {"same_years": [[*s, 10.0, 5.0] for s in spans]})      # noqa: E731
    held(("2021-10-29", "2026-12-31"), ("2021-10-29", "2027-01-29"), ("2021-08-31", "2026-12-31"))
    assert [(r["from"], r["to"]) for r in portfolio.same_years(rows, None)] == [("2021-10-29", "2026-12-31")], "from January 2027 on the record is made by the newer rules"
    assert portfolio.same_years([{**r, "a": None} if r["m"] == "2023-05" else r for r in rows], None) == []


def test_the_years_counted_once_go_when_the_job_has_written_its_own(monkeypatch):
    rows = [{"m": str(m), "k": "live", "a": 1.0} for m in pd.period_range("2021-11", "2026-12", freq="M")]
    monkeypatch.setattr(past_prices, "counted", lambda *a, **k: None)
    assert [r["new"][1] for r in portfolio.same_years(rows, None, pd.Timestamp("2027-01-04"))] == [75.1, 196.3]
    assert portfolio.same_years(rows, None, pd.Timestamp("2027-03-10")) == [], "not for ever: the prices behind it may be corrected"


def test_the_sunday_job_counts_the_years_of_the_older_rules():
    days = pd.DatetimeIndex(["2021-10-29", "2021-12-31", "2025-12-31", "2026-12-31"])
    got = rule_past.over(pd.Series([1.0, 1.2, 2.1, 3.0], days), pd.Series([100.0, 110.0, 165.0, 160.0], days), [("2021-12-31", "2025-12-31"), (days[0], days[-1])])
    assert got == [["2021-12-31", "2025-12-31", 75.0, 50.0], ["2021-10-29", "2026-12-31", 200.0, 60.0]]
    sys.path.insert(0, str(ROOT / "scripts"))
    source = (ROOT / "scripts" / "build_rule_past.py").read_text(encoding="utf-8")
    assert '"same_years": rp.over(g.eq, g.market, spans)' in source and 'pd.Timestamp(f"{RECORD}-12-31")' in source


def test_the_table_of_the_years_tells_a_year_and_in_all():
    code = cut("portfolio", "const RP=F.rule", "\n/* the worked-out gain") + cut("portfolio", "const table=(head", "\nconst two=") + "\nconst out=sameTable()" + \
        ".replace(/<\\/(td|th)>/g,' ; ').replace(/<small>/g,' | ').replace(/<[^>]+>/g,'');"
    rows = [{"from": "2021-12-31", "to": "2025-12-31", "whole": True, "old": [6.3, 27.8], "new": [15.0, 75.1], "index": [12.6, 60.6]},
            {"from": "2021-10-29", "to": "2026-11-30", "whole": False, "old": [17.2, 124.1], "new": [23.8, 196.3], "index": [10.2, 63.8]}]
    got = said(code, [{"F": {"rule": {}, "same": s}, "B": None, "IX": "the market"} for s in (rows, None)], SMALL)
    assert got[0] == ("% a year ; Rules until Dec 2026 ; Rules from Jan 2027 ; The market ; 2022 to 2025 ; +6.3% | +28% in all ; +15.0% | +75% in all ; +12.6% | +61% in all ; "
                      "Nov 2021 to Nov 2026 ; +17.2% | +124% in all ; +23.8% | +196% in all ; +10.2% | +64% in all ; ")
    assert got[1] == "" and "it would have made" not in PAGE, "the sentences that told it by other years are gone"


# ── the deepest falls: one table, and a heading that is no riddle (P11, P11b) ─

def test_the_heading_of_the_falls_tells_the_falls():
    code = cut("portfolio", "const fallsHead=", "\nconst fellOf=") + ";const out=fallsHead()" + PLAIN + ";"
    live, old, before = {"a": -12.7, "b": -3.1}, {"a": -13.4, "b": -10.6}, {"fall": {"a": -41.0, "b": -13.5}}
    got = said(code, [{"FL": live, "FO": old, "B": before}, {"FL": live, "FO": None, "B": None}], SMALL)
    assert got == ["Three deep falls: 12.7%, 13.4% and 41.0%. The market fell 3.1%, 10.6% and 13.5%.", "It fell 12.7%. The market fell 3.1%."]
    assert "Once with" not in PAGE and "mostly its own" not in PAGE


def test_the_deepest_fall_since_1999_is_backtests_own():
    held, got = json.loads(past_prices.TESTED.read_text(encoding="utf-8")), portfolio.on_backtest()["deep"]
    assert got["pct"] == pytest.approx(held["own"]["sets"][0]["fall"], abs=.06) and got["low"] == held["R"]["jan"]["deep"]["low"] and got["since"] < "1999-08"


def test_the_sizes_carry_the_names_of_the_exchange():
    """A reader looked for the Smallcap 250 and read "250 small": NSE's name always stands, a plain word at most before it."""
    import re

    old = re.compile(r"150 middle|250 (?:small|micro)\b|100 largest")
    for f in ("static/newlook/pages/portfolio/page.js", "static/newlook/pages/portfolio/page.html", "src/newlook/figures/portfolio.py"):
        assert not old.findall((ROOT / f).read_text(encoding="utf-8")), f
    assert {n for n, k in portfolio.OTHERS if k.endswith("250") or k.endswith("150")} == {"Nifty Midcap 150", "Nifty Smallcap 250", "Nifty Microcap 250"}


def test_the_months_of_the_market_are_nobodys_reckoning():
    """Under "The market" the months to September stood hatched and "worked out", though the exchange itself keeps that index."""
    piece = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8").split("function monthly(){")[1].split("\n}\n")[0]
    assert "ours=see!=='b'" in piece and "!ours?{...o,k:'B'}:o" in piece
    for words in ("kinds=[['A'", "without a frame, are worked out too", "worked-out and ${num(BOTH.live)} live months", "${CHANGED}", "KIND[o.k]"):
        before = piece.split(words)[0].rsplit("\n", 1)[-1] + piece.split(words)[1].split("\n")[0]
        assert "ours" in before, words


def test_each_name_in_the_picture_of_the_shares_opens_its_page():
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    piece = js.split("function hold(){")[1].split("\n}\n")[0]
    assert "data-share=" in piece and "a.href=toShare(r.k)" in piece and "': its own page'" in piece
    assert ".toshare{position:absolute;z-index:3" in (ROOT / "static/newlook/pages/portfolio/page.css").read_text(encoding="utf-8")      # above the slider, which takes every press


def test_the_kind_of_a_trade_stands_once_above_the_trades():
    """Twenty rows ended in "still held", and the table was cut at 1440 px in just that column."""
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    piece = js.split("tb('t-trades',")[1].split("\n")[0]
    assert "'Kind'" not in piece and "held:'Still held'" in piece and 'colspan="8"' in piece
    assert "[null,V(d[3]),'Momentum 50']" in js and "[I2,V(d[3])" not in js and "[I2,z(d[3])" not in js      # no sign in the key for a line that is not drawn


def test_each_practice_portfolio_says_what_it_does_otherwise():
    """Under three portfolios nine more names stood, and nobody said what they are. A new one in the engine needs its line here."""
    import re

    from src.engine.track_record import SHADOWS

    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    line = next(r for r in js.split("\n") if r.startswith("const PRDIFF={"))
    told = dict(re.findall(r"(?:'([^']+)'|(?<=\{)\w+):'([^']+)'", line)) | {"Recommendation": re.search(r"\{Recommendation:'([^']+)'", line)[1]}
    assert {s.name.removesuffix(" (shadow)") for s in SHADOWS.values()} <= set(told)
    c = {k: s.config for k, s in SHADOWS.items()}
    assert c["recommendation"]["ema_period"] == 200 and "200-day" in told["Recommendation"]
    assert c["high90"]["high_pct"] == .9 and "10%" in told["Near-high 90%"] and SHADOWS["breadth_long"].breadth_rule == (.6, .5)
    assert c["mid25"]["buffer_n"] == 75 and "75th" in told["Mid lookback, 25 names"] and c["long20"]["buffer_n"] == 60 and "60th" in told["Long lookback, 20 names"]
    assert c["best_mix"]["no_buy_index"] == "nifty_100" and all(c[k]["score_skip"] == 5 for k in ("skip5", "loose_exit_skip5", "best_mix"))


def test_the_smallest_sum_comes_before_the_crores():
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    part = js.split('<div class="part" id="sell">')[1].split("</div>\n")[0]
    assert part.index("lakh1(F.whole.all)") < part.index("Cr could be sold in one day") < part.index("wholeLine(F.whole)") < part.index("a usual day")


def test_the_year_stands_once_above_its_rows():
    """ "2026" broke every month over two lines, and "worked out" with one date stood nine times under each other."""
    piece = "const OUTK='worked out',YR4=s=>s.slice(0,4),longDay=s=>s;" + cut("portfolio", "const byHead=", ";\n") + ";" + cut("portfolio", "const madeHead=", ";\n") + \
        ";const out=byHead(L,madeHead,5,r=>r[0]+' ').replace(/<[^>]+>/g,'|').replace(/\\|+/g,'|');"
    L = [["2026-08", "worked out", 0, "2026-10-01"], ["2026-09", "worked out", 0, "2026-10-01"], ["2026-10", "live", 0, "2026-11-03"], ["2027-01", "running", 0, None]]
    assert said(piece, [dict(L=L)]) == ["|2026: worked out on 2026-10-01|2026-08 2026-09 |2026: live|2026-10 |2027: live|2027-01 "]
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    assert all(f"byHead({x}" in js for x in ("F.quarters,", "M0,", "F.made,")) and "'Month','Kind'" not in js


def test_how_long_a_good_rule_can_be_behind_is_said_in_plain_words():
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    assert "Even a rule 5 points a year better, before tax, is behind after one year ${P(N(1))}, after five ${P(N(5))}." in js and " cases, after five in " not in js
    assert " in 10 random portfolios" not in js and "`beat about ${10*(Math.round(r[8]/10)||1)} of 100`" in js      # one way of counting in one column


def test_what_ahead_and_lost_mean_stands_above_the_sectors():
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    fold = js.split("ask('sectors',")[1].split("'full')")[0]
    assert fold.index("the first word is for six months, the second for the last one") < fold.index('id="t-str"')


def test_a_recorded_month_says_on_which_sunday_it_joins_the_count():
    """ "Not in this count yet" stood beside "three finished months", and nobody knew until when."""
    piece = "const out=days.map(END=>{const SUNDAY=" + cut("portfolio", "const SUNDAY=", ";\n").removeprefix("const SUNDAY=") + ";return SUNDAY});"
    dt = "const dt=s=>{const[y,m,d]=s.split('-').map(Number);return new Date(Date.UTC(y,m-1,d))};"
    assert said(piece, [dict(days=["2027-01-01", "2027-01-02", "2027-01-04", "2027-01-31", "2026-12-31"])], dt) == [["2027-01-03", "2027-01-03", "2027-01-10", "2027-02-07", "2027-01-03"]]


def test_a_place_is_passed_and_the_falls_begin_with_the_rules_in_use():
    """ "Below 90th place" was read as 1st to 89th."""
    js = (ROOT / "static/newlook/pages/portfolio/page.js").read_text(encoding="utf-8")
    assert "below ${ord(" not in js and js.count("past ${ord(") >= 4
    rows = js.split("FALLS=(()=>{")[1].split("return R})()")[0]
    assert rows.index("From Jan 2027, in use now") < rows.index("Until Dec 2026") < rows.index("No rules: the market")
    assert "Momentum 50: '+POINT" not in js
