"""S264 T01-015, T01-018: the tests' made-up prices and BSE-gap frames are typed once, in tests/_synthetic.py.

Twenty-two files each had their own random walk (thirteen moved in the first round, the nine other backtest files in
the second) and two their own BSE-gap fixtures. A copy coming back, or the shared walk drawing differently, fails here.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from tests import _synthetic as sy

TESTS = Path(__file__).resolve().parent


def _generators(tree: ast.AST) -> list[str]:
    """Module helpers (not tests) that draw from a seeded generator and build a frame or a series from the draws."""
    out = []
    for fn in (n for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("test_")):
        src = ast.unparse(fn)
        if "default_rng(" in src and "cumsum(" in src and ("DataFrame(" in src or "Series(" in src):
            out.append(fn.name)
    return out


def test_no_test_file_types_its_own_random_walk():
    homes = {p.name: names for p in sorted(TESTS.glob("test_*.py"))
             if (names := _generators(ast.parse(p.read_text(encoding="utf-8"))))}
    # Files the rounds did not reach keep theirs for now; none of these may grow one back.
    moved = {"test_backtest_warmup_units.py", "test_long_backtest_window.py", "test_let_winners_run.py",
             "test_point_in_time_membership.py", "test_engines.py", "test_shared_price_cache.py",
             "test_live_month_from_month_end.py", "test_s245_last_session_fill.py", "test_backtest_page.py",
             "test_backtest_buy_and_hold_accrual.py", "test_backtest_export.py", "test_backtest_research_options.py",
             "test_freeze_bundle.py", "test_adversarial_audit_2026_09.py", "test_backtest_trade_returns.py",
             "test_benchmark_consistency.py", "test_benchmark_holes_and_footer.py",
             "test_completed_month_backtest_window.py", "test_current_book_and_month_changes.py",
             "test_first_month_book.py", "test_engine_audit_2026_09_25.py", "test_engine_numerical_robustness.py"}
    assert not moved & set(homes), {k: homes[k] for k in moved & set(homes)}


def test_the_bse_gap_fixtures_are_typed_once():
    for name in ("test_bse_fill.py", "test_audit_gaps_against_bse.py"):
        tree = ast.parse((TESTS / name).read_text(encoding="utf-8"))
        assigned = {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
        defs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert not assigned & {"DAYS", "GAP"} and not defs & {"_bse", "_nse", "_nse_close"}, name


def test_the_walk_draws_what_the_files_drew():
    # The first file's generator, as it was typed (tests/test_backtest_buy_and_hold_accrual.py before S264 T01-015).
    rng = np.random.default_rng(5)
    old = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0006, 0.02, (900, 12)), axis=0)),
                       index=pd.bdate_range(end="2026-08-18", periods=900), columns=[f"S{i}" for i in range(12)])
    pd.testing.assert_frame_equal(sy.walk(900, 12, 5, end="2026-08-18"), old, check_exact=True)
    # Column by column (tests/test_adversarial_audit_2026_09.py's frame) is the same as by_stock.
    rng = np.random.default_rng(42)
    drift = np.linspace(0.0012, -0.0004, 12)
    old = pd.DataFrame({f"S{i}": 100 * np.exp(np.cumsum(rng.normal(drift[i], 0.018, 420))) for i in range(12)},
                       index=pd.bdate_range("2023-06-01", periods=420))
    got = sy.walk(420, 12, 42, start="2023-06-01", drift=drift, vol=0.018, by_stock=True)
    pd.testing.assert_frame_equal(got, old, check_exact=True)
    # Unit steps added to 100 (the completed-month and current-book files).
    rng = np.random.default_rng(7)
    old = 100 + np.cumsum(rng.normal(0, 1, (200, 40)), axis=0)
    assert np.array_equal(sy.walk(200, 40, 7, end="2026-08-18", drift=0, vol=1, additive=True).to_numpy(), old)
    assert list(sy.walk(3, 12, 1, end="2026-08-18", width=2).columns)[:2] == ["S00", "S01"]


def test_the_index_walk_and_a_shared_generator_draw_what_the_files_drew():
    # A frame at another level, named stocks, from a given index (tests/test_engines.py's fixture before T01-015).
    rng = np.random.default_rng(20260818)
    names = ["TCS", "INFY", "RELIANCE"]
    drift = np.linspace(0.0008, -0.0002, 3)
    days = pd.date_range("2022-01-01", periods=300, freq="B")
    old = pd.DataFrame(50.0 * np.exp(np.cumsum(rng.normal(drift, 0.012, (300, 3)), axis=0)), index=days, columns=names)
    got = sy.walk(300, 3, 20260818, index=days, drift=drift, vol=0.012, level=50.0, names=names)
    pd.testing.assert_frame_equal(got, old, check_exact=True)
    # Stocks then the index from one generator (tests/test_live_month_from_month_end.py's _market).
    rng = np.random.default_rng(11)
    old_px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0004, 0.02, (300, 8)), axis=0)), index=days,
                          columns=[f"S{i}" for i in range(8)])
    old_bench = pd.Series(1000 * np.exp(np.cumsum(rng.normal(0.0002, 0.01, 300))), index=days)
    rng = np.random.default_rng(11)
    pd.testing.assert_frame_equal(sy.walk(300, 8, rng, index=days, drift=0.0004), old_px, check_exact=True)
    pd.testing.assert_series_equal(sy.index_walk(days, rng, drift=0.0002, vol=0.01, level=1000), old_bench,
                                   check_exact=True)
    # An index's own walk, the level written after (tests/test_backtest_page.py's _universe_page).
    rng = np.random.default_rng(9)
    old = pd.Series(np.exp(np.cumsum(rng.normal(0.0008, 0.011, 300))) * 9000, index=days)
    pd.testing.assert_series_equal(sy.index_walk(days, 9, drift=0.0008, vol=0.011, level=9000), old, check_exact=True)


def test_the_bse_rows_keep_each_files_rule():
    rows = sy.bse_rows(500001, after_offset=1.05, gap_shares=3.0)
    assert len(rows) == len(sy.DAYS) == 40 and len(sy.GAP) == 15
    assert rows["name"].eq("CO500001").all() and sy.bse_rows(name="X")["name"].eq("X").all()
    gap = rows["date"].isin(sy.GAP)
    assert rows.loc[gap, "shares"].eq(3.0).all() and rows.loc[~gap, "shares"].eq(100.0).all()
    last = rows["date"] == sy.GAP[-1]
    assert rows.loc[last, "close"].item() == round(100.0 * 1.01 ** 24 * 1.05, 4)
    assert sy.nse_close()[sy.GAP].isna().all() and sy.nse_close().notna().sum() == 25
