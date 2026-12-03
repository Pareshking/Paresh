"""S264 C01-006: the Backtest's caps and floor have one table of defaults and ranges.

app.py used to clamp with its own `lo=15, hi=50`, `lo=2, hi=15`, `lo=1, hi=500` beside the Configuration
view's table, and its weight loop assumed five horizons (`range(1, 6)`). Both now read one definition:
risk_settings.RISK for the caps and floor, DEFAULT_LOOKBACK_WEIGHTS for the horizons.
"""
from __future__ import annotations

import ast
from pathlib import Path

from src.core.config import DEFAULT_LOOKBACK_WEIGHTS, DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP
from src.engine.liquidity import DEFAULT_FLOOR_CR
from src.ui import risk_settings as rs

ROOT = Path(__file__).resolve().parents[1]


def _tree(rel: str) -> ast.Module:
    return ast.parse((ROOT / rel).read_text(encoding="utf-8"))


def test_the_one_table_holds_the_ranges_app_py_used_to_retype():
    want = {
        "cfg_sc": (round(DEFAULT_SECTOR_CAP * 100), 15, 50),
        "cfg_stc": (round(DEFAULT_STOCK_CAP * 100), 2, 15),
        "cfg_lf": (False, None, None),
        "cfg_lfv": (DEFAULT_FLOOR_CR, 1, 500),
    }
    assert want == rs.RISK


def test_app_py_resolves_no_cap_or_floor_with_its_own_bounds():
    offenders = []
    for node in ast.walk(_tree("app.py")):
        if not (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)):
            continue
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        if node.args[0].value in rs.RISK and name != "risk":
            offenders.append(f"app.py:{node.lineno} {name}({node.args[0].value!r})")
    assert not offenders, "app.py resolves a cap or floor outside risk_settings.risk: " + "; ".join(offenders)


def test_app_py_counts_the_horizons_from_the_default_weights():
    loops = [n for n in ast.walk(_tree("app.py")) if isinstance(n, ast.Call)
             and getattr(n.func, "id", "") == "range" and len(n.args) == 2
             and all(isinstance(a, ast.Constant) for a in n.args) and (n.args[0].value, n.args[1].value) == (1, 6)]
    assert not loops, "app.py iterates five horizons by a literal range(1, 6)"
    assert len(DEFAULT_LOOKBACK_WEIGHTS) == 5


def test_the_configuration_widgets_take_their_ranges_from_the_table():
    seen = {}
    for node in ast.walk(_tree("src/ui/views/config_view.py")):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        kw = {k.arg: k.value for k in node.keywords if k.arg}
        key = kw.get("key")
        if not (isinstance(key, ast.Constant) and key.value in rs.RISK and "min_value" in kw):
            continue
        seen[key.value] = [isinstance(kw[k], ast.Constant) for k in ("min_value", "max_value")]
    assert seen == {"cfg_sc": [False, False], "cfg_stc": [False, False], "cfg_lfv": [False, False]}, (
        "a Configuration widget types its own range instead of reading risk_settings.RISK")
    from src.ui.views import config_view
    assert config_view._risk is rs.risk
    assert (config_view._SC, config_view._STC, config_view._LFV) == ((15, 50), (2, 15), (1, 500))


def test_risk_reads_the_stored_value_and_rejects_one_out_of_range(monkeypatch):
    import streamlit as st

    from src.ui.widget_state import mirror_key
    state = {"cfg_sc": 35, mirror_key("cfg_stc"): 99, "cfg_lf": True, "cfg_lfv": 40}
    monkeypatch.setattr(st, "session_state", state)
    assert rs.risk("cfg_sc") == 35
    assert rs.risk("cfg_stc") == round(DEFAULT_STOCK_CAP * 100)      # 99 is past the 15 ceiling: the default
    assert rs.risk("cfg_lf") is True and rs.risk("cfg_lfv") == 40


def test_the_caps_table_is_defined_once_and_outside_the_rules_module():
    """app.py may read the caps but not the Backtest's starting rules (rule_settings, owner 29 Nov 2026)."""
    homes = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "src").rglob("*.py")
                   for n in ast.parse(p.read_text(encoding="utf-8")).body
                   if isinstance(n, (ast.Assign, ast.AnnAssign))
                   and any(isinstance(t, ast.Name) and t.id == "RISK"
                           for t in (n.targets if isinstance(n, ast.Assign) else [n.target])))
    assert homes == ["src/ui/risk_settings.py"]
