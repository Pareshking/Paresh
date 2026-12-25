"""S284: rehearsal 0's four wording faults (docs/archive/S278_REHEARSAL_0_2026-12-05.md), each pinned on its new
wording and on the old one where the old state still applies.

(a) the check evening: the data's last session is the check day, so the list is set and only the fill is ahead;
(b) "checked at month-end", wrong from the January 2027 book (the check is the month's second-last session, S245);
(c) a finished month read "so far";
(d) Portfolio's "rough guide until the book has a year" on a 252-session count (NSE holds about 247 a year).

The check is named by its date, never "today's close": on the fill day, before its close, the data still ends at the
check and readers are placing orders (S245).
"""
from __future__ import annotations

import html as html_lib
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.engine import portfolio_report as pr
from src.engine import rebalance_calendar as rcal
from src.engine.exit_watch import SELL
from src.ui import stock_lines as sl
from src.ui import watchlist_lines as wl
from src.ui.views import actions_page as ap
from src.ui.views import dashboard_home_view as dh
from src.ui.views import portfolio_page as pp
from tests.test_s203_actions import _clean, _plan

CHECK = pd.Timestamp("2026-12-30")     # the January 2027 book's check: December's second-last session (S245)
FILL = pd.Timestamp("2026-12-31")


def _text(html: str) -> str:
    return re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", "", html))).strip()


# ── The calendar ─────────────────────────────────────────────────────────────

def test_closes_month_is_the_months_last_session():
    assert rcal.closes_month(pd.Timestamp("2026-12-31"))
    assert not rcal.closes_month(pd.Timestamp("2026-12-30"))
    assert rcal.closes_month(pd.Timestamp("2026-11-30"))      # a Monday, November's last session
    assert rcal.closes_month(pd.Timestamp("2026-10-30"))      # Friday; 31 Oct is a Saturday
    assert not rcal.closes_month(None)


def test_the_next_check_is_the_second_last_session_from_january():
    assert rcal.next_rebalance(pd.Timestamp("2026-12-05")) == (CHECK, FILL)
    assert rcal.next_rebalance(CHECK) == (CHECK, FILL)        # on the check day it is the check itself


# ── (a) Actions ──────────────────────────────────────────────────────────────

def _checked_plan(**kw):
    base = dict(as_of=CHECK, check=CHECK, fill=FILL, sessions=0, events_note=ap.events_note(None, None, FILL))
    base.update(kw)
    return _plan(**base)


def test_actions_before_the_check_keeps_the_approved_words():
    p = _plan()
    assert not ap.checked(p)
    assert ap.subtitle(p) == "What the model book would trade at the next rebalance, if today's prices hold."
    assert ap.next_label(p) == "Next in line"
    assert ap.close_words(p) == "today's close"
    sec = _text("".join(ap.section_change(p)))
    assert "Holdings close to a sell rule" in sec and "Next in line" in sec


def test_actions_on_the_check_evening_reads_final():
    p = _checked_plan()
    assert ap.checked(p)
    assert ap.subtitle(p) == "What the model book trades at the 31 Dec close, ranked at the 30 Dec close."
    assert ap.subtitle(_checked_plan(source="My holdings")) == (
        "Your holdings under the record's rules, ranked at the 30 Dec close.")
    assert _clean(ap.checked_line(p)) == (
        "The list is set: it was ranked at the 30 Dec close. Only the prices change before the trades fill at the "
        "31 Dec close. Results and corporate actions before then are below.")
    assert ap.next_label(p) == "Ranked next, not bought"
    assert ap.close_words(p) == "the 30 Dec close"
    head = _text("".join(ap.header(p)))
    assert "checked at the 30 Dec close · fills Thu 31 Dec" in head
    assert "0 sessions away" not in head and "today's close" not in head
    sec = _text("".join(ap.section_change(p)))
    assert "before the 31 Dec fill" in sec
    assert "could still change to a sale" not in sec and "would come in if a buy drops out" not in sec
    assert "Results and corporate actions before the fill" in sec     # the corporate actions stay


def test_actions_with_no_trade_on_the_check_evening_still_names_who_ranked_next():
    """ACTIONS_REQUIREMENTS row 9. "What could still change" gives way to one sentence that evening, so with no buy the names
    went from the page and CI's check failed on the 30 Dec sandbox (rehearsal, 25 Dec 2026)."""
    p = _checked_plan(sells=[], buys=[])
    assert p.next_in_line, "the plan under test has names ranked next"
    sec = _text("".join(ap.section_buy(p)))
    assert "Ranked next, not bought" in sec and p.next_in_line[0] in sec
    assert "Next in line" not in _text("".join(ap.section_buy(_plan(sells=[], buys=[]))))   # before the check it is in "What could still change"


def test_actions_no_sells_on_the_check_evening_names_the_check():
    assert "none at the 30 Dec close" in _text("".join(ap.section_sell(_checked_plan(sells=[]))))
    assert "none at today's close" in _text("".join(ap.section_sell(_plan(sells=[]))))
    sec = _text("".join(ap.section_sell(_checked_plan())))   # with sells: the head names the check too
    assert "at the 30 Dec close" in sec and "today's close" not in sec


# ── (a) Dashboard ────────────────────────────────────────────────────────────

def test_dashboard_rebalance_head():
    assert _text(dh.rebalance_head(2, 3, 4, CHECK, 6)) == (
        "2 sells and 3 buys at the 30 Dec check, 6 sessions away. 4 more holdings are on the edge.")
    assert _text(dh.rebalance_head(2, 3, 4, CHECK, 0, FILL)) == (
        "2 sells and 3 buys at the 30 Dec check; they fill at the 31 Dec close.")
    assert dh.rebalance_head(0, 0, 1, CHECK, 0, FILL) == "No change at the 30 Dec check."


def test_dashboard_churn_results_and_sales():
    assert dh.churn_line(3, 20, []) == "3 of 20 holdings would change."
    assert dh.churn_line(3, 20, [], final=True) == "3 of 20 holdings change."
    assert dh.churn_line(0, 20, [], final=True) == "No holding changes."
    assert dh.results_due_line([], FILL, "fill") == "No holding or buy has results announced before the 31 Dec fill."
    assert dh.results_due_line([], CHECK) == "No holding or buy has results announced before the 30 Dec check."
    assert dh.sold_at(2, CHECK) == "would be sold at the 30 Dec check"
    assert dh.sold_at(1, CHECK, FILL) == "is sold at the 31 Dec close"
    assert dh.sold_at(2, CHECK, FILL) == "are sold at the 31 Dec close"


# ── (a) and (b) the stock page ───────────────────────────────────────────────

def test_stock_rules_heading_on_the_check_evening():
    a = {"status": SELL, "why": "below its 50D EMA"}
    assert sl.rules_heading(a, CHECK, 20.0, True, checked_fill=FILL) == (
        "It is sold", " at the 31 Dec close: at the 30 Dec check it was below its 50D EMA.")
    assert sl.rules_heading(a, CHECK, 20.0, False, checked_fill=FILL)[0] == "It would be sold if held"
    assert sl.rules_heading(a, CHECK, 20.0, True)[0] == "It would be sold"


def test_stock_calendar_sentence():
    assert sl.calendar_sentence(None, [], None) == "The rules are checked once a month."
    assert sl.calendar_sentence(CHECK, [], None, FILL).startswith(
        "The rules are checked once a month, next at the 30 Dec 2026 close. ")
    assert sl.calendar_sentence(CHECK, [], None, FILL, checked=True).startswith(
        "The rules were checked at the 30 Dec 2026 close. ")
    assert "month-end" not in sl.calendar_sentence(CHECK, [], None, FILL)


# ── (a) the watchlist ────────────────────────────────────────────────────────

def _wplan(as_of, sells=(), buys=(), nxt=(), book=()):
    return wl.BookPlan(as_of, CHECK, FILL, sells=list(sells), buys=list(buys), holds=[], next_in_line=list(nxt),
                       book=list(book))


def _table(ranks: dict) -> pd.DataFrame:
    return pd.DataFrame({"Symbol": list(ranks), "Qualified Rank": list(ranks.values())})


LN = wl.Lines(buy=20, keep=40, high_gap=20)


def test_watchlist_before_the_check_unchanged():
    t = _table({"A": 1, "B": 2, "C": 21})
    plan = _wplan(pd.Timestamp("2026-12-24"), sells=["B"], buys=["A"], nxt=["C"], book=["B"])
    assert not wl.is_checked(plan)
    assert wl.plan_sentence(t, plan) == (
        "If today's prices hold, the model book would buy A and sell B at the 30 Dec check. C is next in line.")
    assert _text(wl.title(t, 3, plan, LN)).endswith("The book holds one of them, B, and would sell it at the 30 Dec check.")


def test_watchlist_on_the_check_evening():
    t = _table({"A": 1, "B": 2, "C": 21})
    plan = _wplan(CHECK, sells=["B"], buys=["A"], nxt=["C"], book=["B"])
    assert wl.is_checked(plan)
    assert wl.plan_sentence(t, plan) == (
        "The model book buys A and sells B at the 31 Dec fill, ranked at the 30 Dec close. C is ranked next, not bought.")
    assert _text(wl.title(t, 3, plan, LN)).endswith("The book holds one of them, B, and sells it at the 31 Dec fill.")
    two = _wplan(CHECK, sells=["A"], book=["A", "B"])
    assert _text(wl.title(t, 3, two, LN)).endswith("The book holds 2 of them; 1 is sold at the 31 Dec fill.")
    none = _wplan(CHECK, book=["A", "B"])
    assert _text(wl.title(t, 3, none, LN)).endswith("The book holds 2 of them; none is sold at the 31 Dec fill.")
    assert wl.plan_sentence(_table({"Z": 30}), none) == (
        "The model book does not trade any of your stocks at the 31 Dec fill, ranked at the 30 Dec close.")
    assert not wl.is_checked(SimpleNamespace(check=CHECK))     # a stand-in without as_of reads as before


# ── (b) Portfolio ────────────────────────────────────────────────────────────

def test_portfolio_names_the_next_check():
    assert pp.rules_checked(pd.Timestamp("2026-12-04")) == (
        "next checked at the 30 Dec close", "the rules are next checked at the 30 Dec close")
    assert pp.rules_checked(CHECK) == (
        "checked at the 30 Dec close (the trades fill at the 31 Dec close)",
        "the rules were checked at the 30 Dec close; Actions has the trades")
    # Before January the check was the month's last session, and the same words still hold.
    assert pp.rules_checked(pd.Timestamp("2026-11-20"))[0] == "next checked at the 30 Nov close"


# ── (c) a finished month ─────────────────────────────────────────────────────

def test_brief_head_on_a_closed_month():
    bm = SimpleNamespace(book_mtd=0.9, market_mtd=-1.0)
    assert _text(dh.brief_head(bm, "December")) == "The book is up 0.9% so far in December, 1.9 points ahead of Nifty Total Market."
    assert _text(dh.brief_head(bm, "December", closed=True)) == (
        "The book was up 0.9% in December, 1.9 points ahead of Nifty Total Market.")


def _flows(as_of, mtd=5000.0, before=-20000.0):
    return SimpleNamespace(as_of=pd.Timestamp(as_of), mtd=mtd, month_rank=3, before=before)


def test_flows_on_a_closed_month():
    assert "have bought" in _text(dh.flows_head(_flows("2026-12-24"))) and "so far in December" in _text(
        dh.flows_head(_flows("2026-12-24")))
    closed = _text(dh.flows_head(_flows("2026-12-31"), closed=True))
    assert closed.startswith("Foreign investors bought") and "in December" in closed and "so far" not in closed
    sold = _text(dh.flows_head(_flows("2026-12-31", mtd=-300.0), closed=True))
    assert sold.startswith("Foreign investors sold") and "so far" not in sold
    assert "were net sellers in December" in _text(dh.flows_head(_flows("2026-12-31"), (0, 0, -5.0), closed=True))


def test_flows_closed_on_the_last_day_or_a_later_month():
    assert dh.flows_closed(_flows("2026-12-31"))
    assert not dh.flows_closed(_flows("2026-12-30"), pd.Timestamp("2026-12-31"))   # NSDL a day behind, same month
    assert dh.flows_closed(_flows("2026-12-30"), pd.Timestamp("2027-01-01"))       # the month has turned


# ── (d) the year note, and the risk table's year ─────────────────────────────

def _book(start: str, end: str) -> pd.Series:
    """A book on NSE's sessions (its holiday list; weekdays for a year the list lacks)."""
    months = pd.period_range(start, end, freq="M")
    idx = pd.DatetimeIndex([d for m in months for d in rcal._calendar_sessions(m)
                            if pd.Timestamp(start) <= d <= pd.Timestamp(end)])
    return pd.Series(np.linspace(100, 110, len(idx)), index=idx)


def test_the_book_has_a_year_by_the_calendar():
    assert not pr.has_year(_book("2026-01-01", "2026-12-31"))
    a_year = _book("2026-01-01", "2027-01-01")
    assert pr.has_year(a_year)
    assert len(a_year) < pr.YEAR             # under 252 sessions, yet a year: the old test kept the note


def test_a_closed_year_is_not_so_far():
    book = _book("2025-06-02", "2026-12-31")
    market = book * 0.99
    labels = [r.label for r in pr.risk(book, market)]
    assert "2026" in labels and "2026, so far" not in labels
    labels = [r.label for r in pr.risk(book.loc[:"2026-12-30"], market.loc[:"2026-12-30"])]
    assert "2026, so far" in labels



# ── item 4, option B (owner, 6 Dec 2026): identical risk rows say why ─────────

def test_launch_day_risk_rows_say_they_cover_the_same_sessions():
    # The 750's record: money in on 31 Dec 2025. On the 31 Dec 2026 close all three windows run 1 Jan to 31 Dec 2026.
    book = _book("2025-12-31", "2026-12-31")
    market = book * 0.99
    risks = pr.risk(book, market)
    assert [r.label for r in risks] == ["Since 1 Jan 2026", "Last 12 months", "2026"]
    assert len({(r.sessions, r.vol, r.beta) for r in risks}) == 1
    assert pr.same_sessions(risks) == "Today these windows cover the same sessions (1 Jan to 31 Dec 2026), so they read the same."


def test_no_line_when_the_windows_differ():
    book = _book("2025-12-31", "2027-01-01")      # the next session: "Since" and the 12 months move on, 2026 stays
    assert pr.same_sessions(pr.risk(book, book * 0.99)) == ""
    book = _book("2025-12-31", "2026-12-30")      # before the year: one row, no table
    assert pr.same_sessions(pr.risk(book, book * 0.99)) == ""


def test_a_later_year_end_names_the_two_rows_that_match():
    book = _book("2025-12-31", "2027-12-31")
    risks = pr.risk(book, book * 0.99)
    assert pr.same_sessions(risks) == ("Today the rows “Last 12 months” and “2027” cover the same sessions "
                                       f"({risks[1].first:%-d %b} to 31 Dec 2027), so they read the same.")


def test_the_line_sits_under_the_risk_table():
    src = Path(pp.__file__).read_text(encoding="utf-8")
    table = src.index("for r in risks) + \"</tbody></table></div>\")")
    assert src.index("pr.same_sessions(risks)", table) - table < 300


# ── (c) the month's labels and tense once it has closed ──────────────────────

def test_month_tile_label_follows_the_month():
    from src.ui import formats
    assert formats.month_tile(pd.Timestamp("2026-12-30")) == "Month so far · Dec"
    assert formats.month_tile(pd.Timestamp("2026-12-31")) == "Whole month · Dec"
    assert formats.month_tile(pd.Timestamp("2026-12-31"), lower=True) == "whole month · Dec"


def test_production_qa_reads_both_month_labels():
    # Read as text, as tests/test_portfolio_qa_gap_line.py does: the script imports Playwright at the top.
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "scripts/portfolio_production_qa.py").read_text(encoding="utf-8")
    tile = re.compile(re.search(r'MONTH_TILE = re\.compile\(r"([^"]+)", re\.S\)', src).group(1), re.S)
    for label in ("month so far · dec", "whole month · dec"):
        assert tile.search(f"{label} ... data to 31 dec 2026")
    assert src.count("(?:month so far|whole month) · [a-z]{3}") == 2   # the tile check and the equity-month check


def test_momentum_tile_names_a_closed_month():
    from src.engine import system_momentum as sm
    assert sm.tiles(None, 1.0)[-1][0] == "Month so far"
    assert sm.tiles(None, 1.0, "December")[-1][0] == "December"
    assert dh._month_tile_note(sm.tiles(None, 1.0)) == "The month so far"
    assert dh._month_tile_note(sm.tiles(None, 1.0, "December")) == "December"


def test_momentum_range_in_the_past_once_closed():
    mom = {"a": -1.0, "b": 2.0}
    assert dh._momentum_range(mom) == "NSE’s 2 momentum indices range from −1.0% to +2.0%."
    assert dh._momentum_range(mom, past=True) == "NSE’s 2 momentum indices ranged from −1.0% to +2.0%."
    assert "were up" in dh._momentum_range({"a": 1.0, "b": 2.0}, past=True)


def _marker(doc: str, row: int) -> str:
    text = (Path(__file__).resolve().parents[1] / "docs" / doc).read_text(encoding="utf-8")
    line = next(ln for ln in text.splitlines() if ln.startswith(f"| {row} |"))
    return [c.strip() for c in line.strip().strip("|").split(" | ")][4]


# Each widened requirement row passes on the everyday wording and on the S284 wording. The 04:53 IST scheduled
# validation (v1-full-validation, cron 23 23 * * *) runs on the 31 Dec check morning and the 1 Jan closed month.
WIDENED = [
    ("ACTIONS_REQUIREMENTS.md", 1, "actions … if today's prices hold.", "actions … ranked at the 30 dec close."),
    ("ACTIONS_REQUIREMENTS.md", 5, "next rebalance 3 sessions away · fills thu 31 dec",
     "next rebalance checked at the 30 dec close · fills thu 31 dec"),
    ("ACTIONS_REQUIREMENTS.md", 9, "next in line", "ranked next, not bought"),
    ("DASHBOARD_REQUIREMENTS.md", 1, "the book, month so far · dec", "the book, whole month · dec"),
    ("DASHBOARD_REQUIREMENTS.md", 15, "next in line", "ranked next, not bought"),
    ("DASHBOARD_REQUIREMENTS.md", 11, "would be bought", "to be bought"),
    # The flows heading in all four forms: a selling month read "have sold" and failed the old marker before S284.
    ("DASHBOARD_REQUIREMENTS.md", 24, "foreign investors have bought ₹1,200 cr so far in december",
     "foreign investors sold ₹900 cr in december"),
    ("DASHBOARD_REQUIREMENTS.md", 24, "foreign investors have sold ₹900 cr so far in december",
     "foreign investors bought ₹1,200 cr in december"),
    ("PORTFOLIO_REQUIREMENTS.md", 21, "month so far · dec", "whole month · dec"),
    # The risk caption promises the 12-month window until the book has a calendar year, then the table carries it:
    # from the 31 Dec 2026 close for the 750 (S284 d), so the 1 Jan scheduled run reads the table.
    ("PORTFOLIO_REQUIREMENTS.md", 32,
     "volatility tracking error since 1 jan 2026, 230 sessions · from january 2027 also the last 12 months and each year",
     "volatility tracking error since 1 jan 2026, 252 sessions <th>window</th> last 12 months"),
    ("PORTFOLIO_REQUIREMENTS.md", 45, "from january 2027 also the last 12 months and each year", "last 12 months"),
    # S311 (audit of 23 Dec 2026, U13-06): two rows named today's figures, so the book's next deeper fall, or a fifth
    # ranked stock in Utilities, would have failed every pull request.
    ("PORTFOLIO_REQUIREMENTS.md", 5, "max drawdown 29 jan → 23 mar, recovered 22 apr worst day",
     "max drawdown 12 nov → 4 jan, not yet recovered worst day"),
    ("SECTORS_REQUIREMENTS.md", 15, "19 have five or more ranked stocks and are shown", "20 have five or more ranked stocks"),
]


def test_dashboard_order_reads_both_month_kickers():
    text = (Path(__file__).resolve().parents[1] / "docs" / "DASHBOARD_REQUIREMENTS.md").read_text(encoding="utf-8")
    first = next(ln for ln in text.splitlines() if ln.startswith("Order:"))[6:].split("→")[0].strip().lower()
    assert first in "1 · the book, month so far · dec" and first in "1 · the book, whole month · dec"


@pytest.mark.parametrize("doc,row,everyday,s284", WIDENED)
def test_widened_requirement_rows_pass_in_both_states(doc, row, everyday, s284):
    from scripts.headless_smoke import marker_found

    marker = _marker(doc, row)
    assert marker_found(marker, everyday), (doc, row, marker)
    assert marker_found(marker, s284), (doc, row, marker)
    assert not marker_found(marker, "nothing of the kind"), (doc, row, marker)


def test_smoke_reads_an_escaped_bar_as_an_alternative():
    from scripts.headless_smoke import marker_found

    assert marker_found(r"a + b\|c", "a … b")
    assert marker_found(r"a + b\|c", "a … c")
    assert not marker_found(r"a + b\|c", "b … c")
