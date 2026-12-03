"""S264 C12-031: the app and the S226 measurement group stocks by one rule (actions.system_industry).

app.py built the Nano Cap / Combined grouping inline from tv_loader's map; scripts/s226_measure.py typed the rule
again and read the TradingView file itself, so S226's "what would move" could measure a rule the app had left.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import extra_universe as xu
from src.engine.actions import system_industry

ROOT = Path(__file__).resolve().parents[1]


def _calls(tree: ast.AST) -> set[str]:
    return {ast.unparse(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}


def test_app_and_the_measurement_call_the_one_rule():
    app = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    assert "system_industry" in _calls(app)
    blanks = [ast.unparse(n) for n in ast.walk(app) if isinstance(n, ast.Compare)
              and "TV_Sector" in ast.unparse(n) and "fillna" in ast.unparse(n)]
    assert not blanks, f"app.py fills the TradingView sector itself again: {blanks}"
    text = (ROOT / "scripts" / "s226_measure.py").read_text(encoding="utf-8")
    fn = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == "live_plan_labels")
    assert "system_industry" in _calls(fn)
    assert "nse_tv_classification" not in text, "the measurement reads the TradingView file itself again"


def test_the_rule():
    ind = pd.Series(["Fin", np.nan, "IT", "Auto"], index=list("ABCD"))
    tv = pd.Series(["Tech", "", np.nan, "Energy"], index=list("ABCD"))
    for system in (xu.SYSTEM_NANO, xu.SYSTEM_COMBINED):
        got = system_industry(ind, tv, system)
        assert got.tolist()[0] == "Tech" and pd.isna(got["B"]) and got["C"] == "IT" and got["D"] == "Energy"
    for system in (xu.SYSTEM_750, xu.SYSTEM_1000):
        assert system_industry(ind, tv, system) is ind
