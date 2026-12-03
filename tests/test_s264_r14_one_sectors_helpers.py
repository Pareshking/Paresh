"""S264 C07-028: the Sectors mock-up script reads the page's helpers instead of keeping its own copies.

Its copies had drifted: on_or_before had no guard before the first session (it read the last one), from_high took
a strict calendar year where the page takes the session on or before a year back (owner, 24 Nov 2026), and the
EMA's warm-up was typed.
"""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "sectors_mockup_figures.py"


def test_the_mockup_script_defines_none_of_the_page_helpers():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    defs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    assert not defs & {"on_or_before", "ew_return", "from_high"}, defs
    imported = {(n.module, a.name) for n in tree.body if isinstance(n, ast.ImportFrom) for a in n.names}
    assert {("src.engine.dashboard_insights", "on_or_before"), ("src.engine.sectors_page", "ew_return"),
            ("src.engine.sectors_page", "from_high"), ("src.engine.breadth", "ma_warmup")} <= imported, imported


def test_the_mockup_script_types_no_warm_up():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith(".ewm")):
        kw = {k.arg: k.value for k in call.keywords}
        assert "min_periods" in kw and not isinstance(kw["min_periods"], ast.Constant), ast.unparse(call)
