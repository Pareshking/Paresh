"""S272, owner 4 Dec 2026, "Mark + count": a stock priced at an earlier close because the day has none for it
carries the Screener's ⏸ on Actions and Portfolio, with the date of the close used on hover, and the footers count
it ("1 on an old close"). S264 C06-011: a holding with no price at all reads "–" and is left out of the total,
never ₹0 or a stopped page."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from src.engine.momentum import CARRIED_MARK
from src.ui import dash_charts
from src.ui import formats as fmt
from src.ui.views import portfolio_page

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.to_datetime(["2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"])


def _prices() -> pd.DataFrame:
    """FULL trades every day; OLD's last close is 30 Nov; NONE has no close at all."""
    return pd.DataFrame({"FULL": [10, 11, 12, 13, 14.0], "OLD": [99.0, 99.99, np.nan, np.nan, np.nan],
                         "NONE": [np.nan] * 5}, index=DAYS)


def _rank(marks: list[str]) -> pd.DataFrame:
    return pd.DataFrame({"Symbol": [f"S{i}" for i in range(len(marks))], "Data Gap": marks,
                         "Short History": ["No"] * len(marks)})


# ── the count in the ranked pages' footers ─────────────────────────────────────────────────────────────────────

def test_the_approved_sentence_is_unchanged_on_a_day_with_no_old_close():
    assert fmt.ranked_counts(_rank(["", "", ""])) == "3 stocks ranked; 0 with a price gap, 0 with a short history."


def test_a_carried_stock_is_counted_in_the_footer():
    rank = _rank(["", CARRIED_MARK, ""])
    assert fmt.carried_count(rank) == 1
    assert "1 on an old close, " in fmt.ranked_counts(rank)
    assert fmt.ranked_counts(rank).endswith("1 on an old close, 0 with a short history.")


def test_carried_count_with_no_table_or_no_column_is_zero():
    assert fmt.carried_count(None) == 0
    assert fmt.carried_count(pd.DataFrame({"Symbol": ["A"]})) == 0


# ── which stocks carry the mark ────────────────────────────────────────────────────────────────────────────────

def test_only_a_stock_with_no_close_on_the_day_is_marked_with_its_last_close_date():
    got = fmt.old_closes(_prices(), ["FULL", "OLD", "NONE", "ABSENT", "OLD"], DAYS[-1])
    assert got == {"OLD": pd.Timestamp("2026-11-30")}


def test_a_day_before_every_close_or_no_prices_marks_nothing():
    assert fmt.old_closes(_prices(), ["OLD"], "2026-11-01") == {}
    assert fmt.old_closes(None, ["OLD"], DAYS[-1]) == {}
    assert fmt.old_closes(_prices(), ["OLD"], None) == {}
    assert fmt.old_closes(_prices().iloc[0:0], ["OLD"], DAYS[-1]) == {}


def test_on_the_last_close_itself_the_stock_is_not_marked():
    assert fmt.old_closes(_prices(), ["OLD"], "2026-11-30") == {}


def test_the_mark_says_both_dates_for_hover_and_screen_reader():
    title = fmt.old_close_title(DAYS[-1], pd.Timestamp("2026-11-30"))
    assert title == "No close on 3 Dec 2026; priced at its 30 Nov 2026 close."
    mark = fmt.old_close_mark(DAYS[-1], pd.Timestamp("2026-11-30"))
    assert mark == (f'<span class="old-close dh-watch" role="img" aria-label="{title}" title="{title}">{CARRIED_MARK}</span>')


def test_the_marks_on_both_pages_use_the_screeners_glyph_the_warning_colour_and_normal_weight():
    """One glyph on every page; the caution colour through the pages' own warning classes (dh-watch, watch), so
    caution stays on its allowlist (S193 G, owner 23 Nov: stale data, warnings and watch states only); normal
    weight, or the bold stock name turns the glyph into one block."""
    actions = (ROOT / "src/ui/views/actions_page.py").read_text(encoding="utf-8")
    assert ".old-close{margin-left:4px;font-weight:400;cursor:help}" in actions
    css = (ROOT / "src/ui/dash_charts.py").read_text(encoding="utf-8")
    assert ".ht .old-close{margin-left:4px;font-weight:400;cursor:help}" in css
    js = (ROOT / "static/dash_charts.js").read_text(encoding="utf-8")
    assert (f'<span class="old-close watch" role="img" aria-label="${{esc(h.old)}}" title="${{esc(h.old)}}">'
            f'{CARRIED_MARK}</span>') in js


# ── Portfolio ──────────────────────────────────────────────────────────────────────────────────────────────────

def _holding(sym: str, px: float, val: float, pnl: float, ret: float) -> dict:
    return {"Symbol": sym, "Sector / Industry": "Banks", "Company": f"{sym} Ltd", "Entry Date": "2026-11-03",
            "Holding Days": 20, "Shares": 10, "Entry Price": 100.0, "Current Price": px, "Current Value (₹)": val,
            "Weight %": 5.0, "Day P&L %": 0.0, "P&L since Rebalance (₹)": pnl, "Return since Entry %": ret,
            "Previous Value (₹)": 1000.0, "Value at Rebalance (₹)": 1000.0, "Day P&L (₹)": 0.0}


def _page() -> SimpleNamespace:
    syms = ("FULL", "OLD", "NONE")
    rank = pd.DataFrame([{"Symbol": s, "Rank": i + 1, "% 50 EMA": 5.0, "% High": -3.0, "Short History": "No",
                          "Data Gap": CARRIED_MARK if s == "OLD" else ""} for i, s in enumerate(syms)])
    table = pd.DataFrame([_holding("FULL", 14.0, 140.0, 40.0, 40.0), _holding("OLD", 99.99, 999.9, 0.0, 0.0),
                          _holding("NONE", np.nan, np.nan, np.nan, np.nan)])
    return SimpleNamespace(table=table, rank_df=rank, cfg={"high_pct": 0.80, "buffer_n": 40}, industry_state={},
                           trails={}, sizes={}, meta={}, prices=_prices(), as_of=DAYS[-1])


def test_portfolio_marks_the_old_close_and_counts_it():
    spec = portfolio_page.holdings_spec(_page())
    old = {r["s"]: r["old"] for r in spec["rows"]}
    assert old == {"FULL": "", "OLD": "No close on 3 Dec 2026; priced at its 30 Nov 2026 close.", "NONE": ""}
    assert spec["text"]["holdings"] == "3 holdings, 1 on an old close"


def test_a_holding_with_no_price_reads_a_dash_and_is_left_out_of_the_total():
    """S264 C06-011: NaN went to round() and stopped the page, or to the JSON, which refuses it."""
    spec = portfolio_page.holdings_spec(_page())
    none = next(r for r in spec["rows"] if r["s"] == "NONE")
    assert (none["px"], none["val"], none["pnl"], none["ret"]) == (None, None, None, None)
    assert spec["foot"]["val"] == 140 + 1000          # 999.9 rounds to 1000; NONE is not a ₹0 in the sum
    assert spec["foot"]["pnl"] == 40.0
    json.loads(dash_charts._json(spec))                # allow_nan=False: a NaN anywhere raises here


def test_holdings_count_reads_as_before_with_no_old_close():
    assert portfolio_page.holdings_count([{"old": ""}] * 12) == "12 holdings"
    assert portfolio_page.holdings_count([{"old": ""}]) == "1 holding"
    assert portfolio_page.holdings_count([{"old": ""}, {"old": "x"}]) == "2 holdings, 1 on an old close"


def test_a_page_without_prices_marks_nothing():
    p = _page()
    del p.prices
    spec = portfolio_page.holdings_spec(p)
    assert all(r["old"] == "" for r in spec["rows"]) and spec["text"]["holdings"] == "3 holdings"


# ── Actions ────────────────────────────────────────────────────────────────────────────────────────────────────

def test_actions_marks_the_stock_name_only_when_it_has_an_old_close():
    from src.ui.views import actions_page

    p = SimpleNamespace(as_of=DAYS[-1], old={"OLD": pd.Timestamp("2026-11-30")},
                        rank_df=pd.DataFrame({"Symbol": ["OLD", "FULL"], "Industry": ["Banks", "Banks"]}))
    marked, plain = actions_page._name(p, "OLD"), actions_page._name(p, "FULL")
    assert f">OLD</a>{fmt.old_close_mark(DAYS[-1], pd.Timestamp('2026-11-30'))}<span" in marked
    assert "old-close" not in plain and ">FULL</a><span" in plain


def test_a_share_scored_on_three_or_four_periods_is_counted_as_short_history():
    """S351 row 17: the foot read "0 with a short history" while 17 of the 750 were scored on fewer than five."""
    rank = _rank(["", "", ""]).assign(**{"Horizons Scored": [5, 4, 3], "Short History": ["No", "Yes", "No"]})
    assert fmt.short_history_count(rank) == 2
    assert fmt.ranked_counts(rank).endswith("2 with a short history.")
