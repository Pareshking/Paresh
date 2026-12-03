"""S264 C08-042: the "Stocks that qualify" line is the one the signal test used (signal_tests.qualify_cut).

The Dashboard row took the bottom quarter itself, over the month-ends plus today's reading; the test took it over the
month-ends alone. Both now call qualify_cut, and the row takes it before today's reading joins the history.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pandas as pd

from src.engine import signal_tests as sgt

ROOT = Path(__file__).resolve().parents[1]


def _function(rel: str, name: str) -> tuple[str, ast.FunctionDef]:
    text = (ROOT / rel).read_text(encoding="utf-8")
    fn = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(text, fn), fn


def _calls(fn: ast.FunctionDef) -> list[str]:
    return [ast.unparse(n.func) for n in ast.walk(fn) if isinstance(n, ast.Call)]


def test_the_row_and_the_test_take_the_quarter_from_one_place():
    for rel, name, want in (("src/ui/views/dashboard_home_view.py", "_signals", "sgt.qualify_cut"),
                            ("src/engine/signal_tests.py", "all_tests", "qualify_cut")):
        _, fn = _function(rel, name)
        calls = _calls(fn)
        assert want in calls, (rel, name)
        if name == "_signals":
            assert not [c for c in calls if c.endswith(".quantile")], f"{name} takes a quantile of its own again"
        else:
            # all_tests keeps the FPI's top quarter (its own line, stored as fpi.threshold); the qualify line is not typed.
            seg, _ = _function(rel, name)
            assert "q.quantile(" not in seg, "all_tests types the qualify quarter again"


def test_the_row_takes_the_cut_before_todays_reading_is_added():
    seg, _ = _function("src/ui/views/dashboard_home_view.py", "_signals")
    assert seg.index("sgt.qualify_cut(q)") < seg.index('q.loc[pd.Timestamp(latest["date"])]')


def test_qualify_cut_is_the_bottom_quarter_of_the_readings_given():
    s = pd.Series([0.1, 0.2, None, 0.3, 0.4, 0.5])
    assert sgt.qualify_cut(s) == s.dropna().quantile(0.25) == 0.2
    assert sgt.QUALIFY_QUARTER == 0.25
