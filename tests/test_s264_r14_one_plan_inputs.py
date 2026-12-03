"""S264 C06-021: the model book's plan reads its buy size as set and its equity from the ui layer, not a view.

`float(cfg.get("buy_size") or 0.05)` turned a buy size of 0 into 5%; `_book_equity` lived in actions_view, so the
plan every page calls reached into a view. backtester._hold_cap_on stays private: backtester.py is frozen 1-5 Dec.
"""
from __future__ import annotations

import ast
from pathlib import Path

from src.engine.track_record import TRACK_RECORD_CONFIG
from src.ui import book_series

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "src" / "ui" / "model_plan.py"


def test_the_plan_imports_no_view_and_types_no_buy_size():
    text = PLAN.read_text(encoding="utf-8")
    tree = ast.parse(text)
    mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert not {m for m in mods if m and m.startswith("src.ui.views")}, mods
    assert ("src.ui.book_series", "book_equity") in {(n.module, a.name) for n in ast.walk(tree)
                                                    if isinstance(n, ast.ImportFrom) for a in n.names}
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or)
                and "buy_size" in ast.unparse(n)], "a fallback for the buy size again"
    assert 'cfg["buy_size"]' in text


def test_book_equity_has_one_home():
    homes = []
    for path in sorted((ROOT / "src").rglob("*.py")):
        for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(n, ast.FunctionDef) and n.name.lstrip("_") == "book_equity":
                homes.append(path.relative_to(ROOT).as_posix())
    assert homes == ["src/ui/book_series.py"], homes
    assert callable(book_series.book_equity)


def test_the_record_sets_the_buy_size_it_used_to_fall_back_to():
    # Reading it without the fallback gives the record's 5%, so the plan's buy weights do not move.
    assert float(TRACK_RECORD_CONFIG["buy_size"]) == 0.05
