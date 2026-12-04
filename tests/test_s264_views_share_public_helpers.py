"""S264 C09-031: a view that borrows another view's helper borrows a public one.

The audit found pages importing each other's private helpers (`_head`, `_kpis`, `_sec`, `_record_mtd`,
`_comparison_price_frame`, `_breadth_spec`, `_daily_with_live`), so a rename inside one page broke another with
nothing to say the name was shared. They are public now; this keeps it so.
"""
from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"


def test_no_private_name_is_imported_from_a_view():
    hits = []
    for path in sorted(SRC.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("src.ui.views"):
                hits += [f"{path.relative_to(SRC.parent)}:{node.lineno} {node.module}.{a.name}"
                         for a in node.names if a.name.startswith("_")]
    assert not hits, "make the helper public where it is defined:\n" + "\n".join(hits)
