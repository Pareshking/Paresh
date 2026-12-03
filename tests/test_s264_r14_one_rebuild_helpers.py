"""S264 C14-029: the index rebuild's scripts share one canon and one KEY map (nse_index_rebuild/common.py).

cross_check.py and wayback_check.py each had `canon`, validate_history.py and merge_into_history.py each had `KEY`,
and parse_events.py typed its month list twice beside MON. The three alias resolvers (export_pit, validate_history,
merge_into_history) still differ on purpose: the last two keep a ticker the history holds under its old name.
"""
from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REBUILD = ROOT / "nse_index_rebuild"


def test_no_script_keeps_its_own_copy():
    found = []
    for p in sorted(REBUILD.glob("*.py")):
        if p.name == "common.py":
            continue
        for n in ast.parse(p.read_text(encoding="utf-8")).body:
            if isinstance(n, ast.FunctionDef) and n.name == "canon":
                found.append(f"{p.name}:{n.lineno} def canon")
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "KEY" for t in n.targets):
                found.append(f"{p.name}:{n.lineno} KEY =")
    assert not found, f"a rebuild script keeps its own copy: {found}"
    events = (REBUILD / "parse_events.py").read_text(encoding="utf-8")
    assert events.count('"January"') + events.count("'January'") == 1, "parse_events types its month list again"


def test_canon_follows_an_alias_both_ways():
    spec = importlib.util.spec_from_file_location("rebuild_common", REBUILD / "common.py")
    common = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    al = [{"old_symbol": "OLD", "new_symbol": "MID", "first_new_date": "2020-01-01"},
          {"old_symbol": "MID", "new_symbol": "NEW", "first_new_date": "2022-01-01"}]
    assert common.canon("NEW", "2019-06-30", al) == "OLD"
    assert common.canon("OLD", "2023-01-01", al) == "NEW"
    assert common.canon("MID", "2021-01-01", al) == "MID"
    assert common.KEY["NIFTY_500"] == "nifty_500" and len(common.KEY) == 7
