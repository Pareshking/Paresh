"""S264 C04-037: one "on or before" date rule and one percent window return on the Dashboard and Sectors.

Sectors had its own on_or_before that read the first close for a date before the prices; the Dashboard's typical
stock put peer_index's fraction (x 100) beside its own percent. The copies left in files frozen 1-5 Dec
(dashboard_insights, market_questions, peer_index, sector_breadth) became peer_index.on_or_before after the
freeze (S264 batch b): the two homes are listed here, and a new one fails.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import dashboard_insights as di
from src.engine import peer_index as pi
from src.engine import sectors_page as sp

ROOT = Path(__file__).resolve().parents[1]
# Where a date-on-or-before helper may be defined. indices_page's takes a series with holes (same None rule);
# peer_index's _on_or_before is the value at peer_index.on_or_before, on the same position.
HOMES = {"src/engine/peer_index.py:on_or_before", "src/engine/indices_page.py:on_or_before",
         "src/engine/peer_index.py:_on_or_before"}


def test_no_new_home_for_the_on_or_before_rule():
    found = set()
    for path in sorted([*(ROOT / "src").rglob("*.py"), ROOT / "app.py"]):
        for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(n, ast.FunctionDef) and n.name.lstrip("_") == "on_or_before":
                found.add(f"{path.relative_to(ROOT).as_posix()}:{n.name}")
    assert found == HOMES, sorted(found ^ HOMES)


def test_sectors_reads_the_dashboard_rule():
    assert sp.on_or_before is di.on_or_before


def test_typical_stock_works_in_one_unit():
    text = (ROOT / "src/engine/dashboard_insights.py").read_text(encoding="utf-8")
    fn = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == "typical_stock")
    calls = {ast.unparse(c.func) for c in ast.walk(fn) if isinstance(c, ast.Call)}
    assert "pi.window_return" not in calls and "window_return" in calls, calls


def _prices(days: int) -> tuple[pd.DataFrame, pd.Series]:
    idx = pd.bdate_range(end="2026-11-30", periods=days)
    rng = np.random.default_rng(4)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (days, 6)), axis=0)), index=idx,
                      columns=[f"S{i}" for i in range(6)])
    return px, pd.Series({"S0": "A", "S1": "A", "S2": "A", "S3": "B", "S4": "B", "S5": "B"})


def test_a_date_before_the_prices_is_no_reading():
    px, groups = _prices(40)       # under three months: three months ago is before the first close
    assert di.on_or_before(px.index, px.index[0] - pd.Timedelta(days=1)) is None
    assert sp.leads(px, groups, None) is None
    px, groups = _prices(400)
    ld = sp.leads(px, groups, None)
    assert ld.d3 == di.on_or_before(px.index, ld.when - pd.DateOffset(months=3))


def test_typical_stock_equal_weight_is_percent_like_the_market():
    px, _ = _prices(400)
    market = px.mean(axis=1)
    got = di.typical_stock(px, market, px.index[-1], windows=(3,))
    frac = pi.window_return(pi.equal_weight_level(px), px.index[-1] - pd.DateOffset(months=3), px.index[-1])
    assert abs(got["equal_weight"][0] - frac * 100) < 1e-9 and abs(frac) > 0.005
