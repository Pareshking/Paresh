"""S264 C09-031 (and C08-055's ordinal): one ordinal, one emit, one kicker; the stock and watchlist pages no
longer borrow other views' private helpers.

There were seven ordinal copies (stock_view, watchlist_lines, screener_table, market_questions_view,
dashboard_home_view, indices_view, exit_watch) with one suffix rule and three input rules (truncate, half to
even, half up). formats.ordinal is the one, half up like every figure (glossary 12).
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from src.ui import formats

ROOT = Path(__file__).resolve().parents[1]
SRC = sorted((ROOT / "src").rglob("*.py"))


def _functions(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]


def test_formats_holds_the_only_ordinal_suffix_rule():
    homes = []
    for path in SRC:
        for fn in _functions(path):
            consts = {n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
            if {"st", "nd", "rd"} <= consts:
                homes.append(f"{path.relative_to(ROOT).as_posix()}:{fn.name}")
    assert homes == ["src/ui/formats.py:ordinal"], homes


@pytest.mark.parametrize("n, want", [
    (1, "1st"), (2, "2nd"), (3, "3rd"), (4, "4th"), (11, "11th"), (12, "12th"), (13, "13th"), (21, "21st"),
    (22, "22nd"), (101, "101st"), (111, "111th"), (697, "697th"),
    # A percentile, half up (glossary 12): the Dashboard's and Market's own copies took 12.5 to "12th".
    (12.5, "13th"), (79.5, "80th"), (80.4, "80th"), (2.4, "2nd"), (0.5, "1st"),
])
def test_ordinal(n, want):
    assert formats.ordinal(n) == want


def test_a_whole_number_reads_as_the_old_truncating_copies_read_it():
    import numpy as np
    for n in (1, 7, 40, 41, 290, 697, np.int64(12), 33.0):
        k = int(n)
        old = f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"
        assert formats.ordinal(n) == old


def test_every_page_that_wrote_an_ordinal_now_calls_the_one():
    from src.engine import exit_watch
    from src.ui import screener_table, stock_lines, watchlist_lines
    from src.ui.views import dashboard_home_view, indices_view, market_questions_view, stock_view
    for mod in (exit_watch, screener_table, stock_lines, watchlist_lines, dashboard_home_view, indices_view,
                market_questions_view, stock_view):
        names = {n.name for n in ast.parse(Path(mod.__file__).read_text(encoding="utf-8")).body
                 if isinstance(n, ast.FunctionDef)}
        assert not names & {"_ord", "_ordinal", "fmt_ordinal"}, (mod.__name__, names & {"_ord", "_ordinal"})


def test_stock_and_watchlist_share_one_emit_and_one_kicker():
    from src.ui import page_kit
    from src.ui.views import dashboard_home_view, stock_view, watchlist_view
    for view in (stock_view, watchlist_view):
        names = {n.name for n in ast.parse(Path(view.__file__).read_text(encoding="utf-8")).body
                 if isinstance(n, ast.FunctionDef)}
        assert not names & {"_emit", "_kick", "_system_names"}, (view.__name__, names)
        assert view.emit is dashboard_home_view.emit
        assert view.kit.kick is page_kit.kick
    # The class the stock page's requirements check reads ("kicker", rows 22 and 41) is on every kicker.
    assert page_kit.kick("Rank & place") == '<p class="dh-kick kicker">Rank &amp; place</p>'


def test_no_view_imports_the_private_helpers_the_stock_and_watchlist_pages_borrowed():
    borrowed = {"_month_ago", "_events", "_nse_lists", "_ord"}
    found = []
    for path in SRC:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("src.ui"):
                found += [f"{path.relative_to(ROOT).as_posix()}:{a.name}" for a in node.names if a.name in borrowed]
    assert not found, found
    from src.ui.views import actions_page, ranking_view, watchlist_view
    assert callable(ranking_view.month_ago) and callable(actions_page.events_before_fill)
    assert callable(watchlist_view.nse_lists)


def test_the_indices_page_uses_the_shared_date_percent_and_percentile():
    # S264 C08-055: indices_view kept _d/_dy (= formats.date), _pc (= formats.pct) and its own P/E percentile.
    from src.ui.views import indices_view as iv
    text = Path(iv.__file__).read_text(encoding="utf-8")
    tree = ast.parse(text)
    assert not {n.name for n in tree.body if isinstance(n, ast.FunctionDef)} & {"_d", "_dy", "_pc", "_ord"}
    assert "%-d" not in text  # a day-month date goes through _fmt.date (month-year labels have no helper)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "section_value_history")
    seg = ast.get_source_segment(text, fn)
    assert "ip.percentile(" in seg and ".mean() * 100" not in seg


def test_the_value_history_heading_prints_the_engines_percentile(monkeypatch):
    from src.engine import indices_page as ip
    from src.ui import indices_data
    from src.ui.views import indices_view as iv
    from src.ui.views.dashboard_home_view import html_of
    f = indices_data.frames()
    assert f is not None and "nifty_50" in f.pe, "the committed indices store did not load"
    monkeypatch.setattr(ip, "percentile", lambda history, value: 42.0)
    assert "higher than on 42% of days" in html_of(iv.section_value_history(f, "nifty_50"))
