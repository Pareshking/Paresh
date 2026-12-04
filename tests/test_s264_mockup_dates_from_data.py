"""S264 C14-001: the Backtest mock-up's numbers name their span from the data, not from dates typed in Oct 2026.

`tm_years["2026_to_oct"]` was cut at the literals "2026-10-30" / "2025-12-31" and the dividend-yield mean was
labelled "mean_2012_2026" whatever the store held, so a re-run after October quoted a stale window under a
right-looking name.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pandas as pd

from scripts.research.backtest_mockup_numbers import span_label, year_to_month

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "research" / "backtest_mockup_numbers.py"


def test_no_calendar_literal_is_left():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr)}
    code = {c.value for c in ast.walk(tree) if isinstance(c, ast.Constant) and isinstance(c.value, str)
            and id(c) not in docs}
    for lit in ("2026-10-30", "2025-12-31", "2026_to_oct", "mean_2012_2026"):
        assert lit not in code, lit


def test_year_to_month_reads_the_last_completed_month():
    idx = pd.bdate_range("2025-12-01", "2026-12-03")
    s = pd.Series(range(1, len(idx) + 1), index=idx, dtype="float64")
    # The mock-up's long file ended 16 Nov 2026: October is the last completed month, as the old literals said.
    key, v = year_to_month(s, pd.Timestamp("2026-11-16"))
    assert key == "2026_to_oct"
    assert v == s.loc[:"2026-10-30"].iloc[-1] / s.loc[:"2025-12-31"].iloc[-1] - 1
    # A file built into December reads to the end of November, not to the typed 30 Oct.
    key, v = year_to_month(s, pd.Timestamp("2026-12-03"))
    assert key == "2026_to_nov"
    assert v == s.loc[:"2026-11-30"].iloc[-1] / s.loc[:"2025-12-31"].iloc[-1] - 1
    # A January file reads the whole of the previous year.
    s2 = pd.Series(1.0, index=pd.bdate_range("2024-12-02", "2026-01-09"))
    assert year_to_month(s2, pd.Timestamp("2026-01-09"))[0] == "2025_to_dec"


def test_span_label_is_the_years_held():
    assert span_label("mean", pd.DatetimeIndex(["2012-02-21", "2026-11-20"])) == "mean_2012_2026"
    assert span_label("mean", pd.DatetimeIndex(["2014-01-01", "2025-06-30"])) == "mean_2014_2025"
