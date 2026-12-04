"""S264, the 4 Dec check of "fixed" P2 findings: remainders found on main and fixed here.

Each test fails on main at 93bad5a.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pandas as pd

from src.ui import formats as _fmt


# ── C08-017: a share goes to the formatter whole; ×100 in binary first loses the half ──

def test_no_page_multiplies_a_share_by_100_before_formatting_it():
    assert _fmt.pct(0.0185) == "+1.9%"                      # the formatter's exact ×100
    assert _fmt.pct(0.0185 * 100, fraction=False) == "+1.8%"  # what the pages did
    hits = []
    for path in Path("src/ui").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and getattr(node.func, "attr", None) == "pct"
                    and any(k.arg == "fraction" and isinstance(k.value, ast.Constant) and k.value.value is False
                            for k in node.keywords)
                    and any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult)
                            and isinstance(n.right, ast.Constant) and n.right.value == 100 for a in node.args
                            for n in ast.walk(a))):
                hits.append(f"{path}:{node.lineno}")
    assert not hits, hits


def test_the_dashboard_book_figures_are_percent_exactly():
    src = Path("src/ui/views/dashboard_home_view.py").read_text(encoding="utf-8")
    assert "float(book_mtd) * 100" not in src and "float(since) * 100" not in src
    assert float(_fmt._percent(0.0185, True)) == 1.85


# ── C08-022: the Backtest's words follow the run, not the record ─────────────────

def _run():
    from tests.test_backtest_research_options import _form_defaults
    h = {"name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2026-10", "M"), "floor": 0.0,
         "close": pd.DataFrame(index=pd.to_datetime(["2008-01-01"]))}
    return _form_defaults(), h


def test_a_monthly_run_names_its_own_weights():
    from src.ui.views import backtest_view as bv
    s, h = _run()
    inv = bv.tested_items({**s, "rule": "monthly", "top_n": 30, "weight_method": "Inverse Volatility"}, h)
    assert "monthly reset to inverse volatility weights" in inv and not any("5%" in i for i in inv)
    assert "monthly reset to equal weights" in bv.tested_items({**s, "rule": "monthly"}, h)
    assert "six-monthly reset, winners run to 15%" in bv.tested_items(s, h)   # the default run reads as before


def test_a_run_charged_less_than_the_statutory_charges_says_so():
    from src.core.config import STATUTORY_COST_BPS
    from src.ui.views import backtest_view as bv
    low = bv.cost_words(10)
    assert low.startswith("10 bps a round trip, less than the statutory charges alone")
    assert f"about {STATUTORY_COST_BPS} statutory" not in low
    assert bv.cost_words(50) == (f"50 bps a round trip: about {STATUTORY_COST_BPS} statutory, the rest for the spread, "
                                 "which has not been measured. The last book’s sale is not charged.")


# ── C05-041: a chart that prints a series to 1 dp is sent it unrounded (4 dp), not at 2 dp ──

def test_chart_series_printed_to_one_place_are_not_rounded_to_two_first():
    # Sectors' pairs print each level and their gap to 1 dp; Indices' style lines print rel and dd to 1 dp;
    # the Portfolio gap bars say "dp": 1. At 2 dp first, 105.046 against 100.00 read a gap of +5.1, not +5.0.
    keys = {"ours", "nse", "rel", "dd", "values"}
    hits = []
    for name in ("src/engine/sectors_page.py", "src/ui/views/indices_view.py", "src/ui/views/portfolio_page.py"):
        for node in ast.walk(ast.parse(Path(name).read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Dict):
                continue
            ks = {k.value for k in node.keys if isinstance(k, ast.Constant)}
            for k, v in zip(node.keys, node.values):
                if not (isinstance(k, ast.Constant) and k.value in keys and isinstance(v, ast.ListComp)):
                    continue
                if k.value == "values" and "dp" not in ks:
                    continue      # a line without printed values (record and valuation lines)
                e = v.elt
                if (isinstance(e, ast.Call) and getattr(e.func, "id", None) == "round" and len(e.args) == 2
                        and isinstance(e.args[1], ast.Constant) and e.args[1].value < 4):
                    hits.append(f"{name}:{node.lineno} {k.value}")
    assert hits == []


# ── C06-031: exactly 126 sessions passes the rule (momentum: short is `< 126`); a missing FFill is not "none" ──

def test_the_stock_data_checks_say_at_least_126_and_not_checked():
    from src.engine.momentum import SHORT_HISTORY_SESSIONS
    from src.ui import stock_lines as sl
    from tests.test_s203_stock_guide import DAY, _row
    texts = [t for _, t in sl.data_checks(_row(), DAY, [], None).items]
    assert f"At least {SHORT_HISTORY_SESSIONS} sessions of prices, so the 52-week high counts" in texts
    dc = sl.data_checks(_row(**{"FFill %": None}), DAY, [], None)
    assert (False, "Carried-forward closes in the last 12 months not checked") in dc.items
    assert not any("none carried forward" in t for _, t in dc.items)


# ── C06-024: the 0.5–95% limits of the high rules are typed once ──

def test_the_high_rule_limits_are_typed_once():
    from src.ui import rule_settings as rs
    for k in ("cfg_r_52w", "cfg_r_exit_52w", "cfg_r_ath", "cfg_r_exit_ath"):
        assert rs.RULES[k][1:] == rs.HIGH_OFF_RANGE
    src = Path("src/ui/views/backtest_view.py").read_text(encoding="utf-8")
    assert "95.0" not in src and "min_value=0.5" not in src


# ── C06-001: pandas' NA is a missing date ──

def test_a_pandas_na_date_reads_a_dash():
    assert _fmt.date(pd.NA) == _fmt.DASH
    assert _fmt.date(pd.Series([pd.NA], dtype="string")[0]) == _fmt.DASH
    assert _fmt.date("2026-11-20") == "20 Nov 2026"


# ── C05-045: a trade whose month is over but could not be measured is named on Actions ──

def test_an_unmeasured_trade_is_named_on_actions():
    from src.engine.swap_evidence import SwapEvidence
    from src.ui.views import actions_page as ap
    ev = SwapEvidence(4, 3, 1.0, -0.5, None, None, 0, pd.Timestamp("2026-01-30"), pd.Timestamp("2026-10-30"),
                      unpriced=("A",), unmeasured=("A", "B"))
    said = ap.swaps_sentences(ev)
    assert said[-2:] == ["A has no price here and is left out.",
                         "B could not be measured over the month after the trade and is left out."]
    assert not any("measured" in t for t in ap.swaps_sentences(SwapEvidence(4, 3, 1.0, -0.5, None, None, 0,
                                                                             ev.first, ev.last)))
