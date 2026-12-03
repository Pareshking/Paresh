"""S264 C14-006, C14-016: the research scripts share one copy of their helpers (scripts/research/research_common.py).

`curve` was the same body in four scripts, the period-end parse of the tradebook label in four, the pass rule
("+0.5 pts in the run and both halves, worst fall no deeper") typed in five, and "the session N months back" in
two with different edges: indicator_screen's clamped a missing base to the file's first row.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "scripts" / "research"
HELPERS = {"curve", "period_bounds", "gains", "beats", "months_back", "back"}


def test_no_script_keeps_its_own_copy():
    copies, typed = [], []
    for p in sorted(RESEARCH.glob("*.py")):
        if p.name == "research_common.py":
            continue
        text = p.read_text(encoding="utf-8")
        copies += [f"{p.name}:{n.lineno} {n.name}" for n in ast.parse(text).body
                   if isinstance(n, ast.FunctionDef) and n.name in HELPERS]
        typed += [f"{p.name}: {s}" for s in ('>= 0.5 for v in d.values()', '["Period"].str.split("→")') if s in text]
    assert not copies, f"a research script defines a shared helper again: {copies}"
    assert not typed, f"a research script types a shared rule again: {typed}"


def test_the_helpers():
    sys.path.insert(0, str(RESEARCH))
    import research_common as rc
    idx = pd.bdate_range("2024-01-01", "2024-06-28")
    pos = rc.months_back(idx, 1)
    assert pos[0] == -1 and idx[pos[-1]] <= idx[-1] - pd.DateOffset(months=1) < idx[pos[-1] + 1]
    from indicator_screen import months_ret
    r = months_ret(pd.DataFrame({"A": np.linspace(100, 160, len(idx))}, index=idx), 1)
    assert r["A"][pos < 0].isna().all() and r["A"][pos >= 0].notna().all()   # no return against the first row
    base = {"a year %": 10.0, "2010-17 %": 8.0, "2018-26 %": 12.0, "worst fall %": -20.0}
    edge = {"a year %": 10.5, "2010-17 %": 8.5, "2018-26 %": 12.5, "worst fall %": -20.0}
    assert rc.beats(edge, base) and not rc.beats({**edge, "2018-26 %": 12.49}, base)
    assert not rc.beats({**edge, "worst fall %": -20.01}, base)
