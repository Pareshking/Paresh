"""S264 round 14 (group 4): the views use formats' helpers instead of their own copies.

C09-001/C09-002: Portfolio's local `pct` (percent in, same name as formats.pct which takes a fraction) and its
`inr` re-wrapper are gone. C08-012: Actions takes its number helpers from formats, not from two other views,
and `tone` is defined once (formats.tone), so Portfolio's (NaN-safe) and the Dashboard's (not) cannot drift.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ui import formats as fmt

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ROOT / "src/ui/views"


def _defs(rel: str) -> set[str]:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    return {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}


def _imports_from(rel: str, module: str) -> set[str]:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    return {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == module for a in n.names}


def test_tone_is_defined_once_in_formats():
    hits = [str(p.relative_to(ROOT)) for p in sorted((ROOT / "src").rglob("*.py")) if "tone" in _defs(str(p.relative_to(ROOT)))]
    assert hits == ["src/ui/formats.py"]
    from src.ui.views import actions_page, dashboard_home_view, indices_view, portfolio_page

    for mod in (actions_page, dashboard_home_view, indices_view, portfolio_page):
        assert mod.tone is fmt.tone, mod.__name__


@pytest.mark.parametrize("v, want", [(0.3, "dh-up"), (-2, "dh-down"), (0.0, ""), (None, ""), (float("nan"), ""),
                                     (np.float32("nan"), ""), (pd.NA, ""), (float("inf"), ""), (np.int64(4), "dh-up")])
def test_one_tone_rule_for_every_value(v, want):
    assert fmt.tone(v) == want


def test_portfolio_has_no_pct_or_inr_of_its_own():
    assert not {"pct", "inr", "tone"} & _defs("src/ui/views/portfolio_page.py")


def test_actions_takes_no_number_helper_from_another_view():
    assert not {"pct", "inr", "tone", "sg"} & _imports_from("src/ui/views/actions_page.py", "src.ui.views.portfolio_page")
    assert not {"pct", "inr", "tone", "sg"} & _imports_from("src/ui/views/actions_page.py", "src.ui.views.dashboard_home_view")
    assert "sg_pts" not in _defs("src/ui/views/actions_page.py")


@pytest.mark.parametrize("v", [0.0, 0.04, -0.04, 0.05, -0.05, 1.25, -12.349, 0.15])
def test_the_removed_sg_pts_read_exactly_as_formats_signed(v):
    # sg_pts was "0.0" if |v| < 0.05 else sg(v); formats.signed rounds first and leaves a zero unsigned.
    old = "0.0" if abs(v) < 0.05 else fmt.signed(fmt._percent(float(v), False), 1)
    assert fmt.signed(v) == old


@pytest.mark.parametrize("v, want", [(5.2, "+5.2%"), (-0.04, "0.0%"), (None, "–"), (float("nan"), "–"),
                                     (pd.NA, "–"), (np.float32("nan"), "–")])
def test_percent_input_goes_through_formats_pct(v, want):
    # Portfolio's figures are already in percent: fraction=False, one NaN/NA rule.
    assert fmt.pct(v, fraction=False) == want
