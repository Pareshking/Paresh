"""Probe app that renders ONE Configuration section per run, chosen by `probe_section`.

It modelled the Configuration tab's old CONDITIONAL left-nav (session key
`nav_section`). The page has no such nav now: render_config_view renders all five
sections every run. The probe keeps the one-section-per-run shape because it is
the harshest case for the eviction below: the weight sliders are absent from a
run and then back (S264 T01-001; driving the real render_config_view instead is
left open).

`_config_probe_app.py` calls every section function directly, so its widgets are
always rendered and never evicted. Streamlit discards widget state for keys whose
widget was not rendered on the previous run.

This probe reproduces app.py in the respects that matter:
  1. nothing is seeded into session state -- app.py resolves each setting
     through src/ui/widget_state.py rather than writing it, because writing a
     widget key is what evicts, warns, and in one branch crashed the tab;
  2. the weights are read at the TOP of the script, before any section renders,
     by app.py's own statements: the block from `raw_w = [` to `weights = ...` is
     read out of app.py and executed here. Until 3 Dec 2026 it was a retyped copy
     that had drifted (it still labelled the removed equal-weight fallback and had
     no warning; S264 T01-002);
  3. exactly ONE section renders per run, chosen by session state (unlike the
     page today, which renders all five).
"""

import ast
from pathlib import Path

import streamlit as st

from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
from src.ui.views.config_view import (
    _section_momentum_signal,
    _section_portfolio_risk,
)
from src.ui.widget_state import resolve

APP = Path(__file__).resolve().parents[1] / "app.py"


def _app_weight_block() -> ast.Module:
    """app.py's module-level statements from the first `raw_w = ...` to `weights = ...`."""
    body = ast.parse(APP.read_text(encoding="utf-8")).body

    def assigns(node: ast.stmt, name: str) -> bool:
        return isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets)

    start = next(i for i, n in enumerate(body) if assigns(n, "raw_w"))
    end = next(i for i, n in enumerate(body) if i > start and assigns(n, "weights"))
    return ast.Module(body=body[start:end + 1], type_ignores=[])


# ── what the ENGINE is handed, read before any section body runs ─────────────
ns = {"st": st, "resolve": resolve, "DEFAULT_LOOKBACK_WEIGHTS": DEFAULT_LOOKBACK_WEIGHTS}
exec(compile(_app_weight_block(), str(APP), "exec"), ns)
st.text(f"ENGINE_WEIGHTS={[round(w, 4) for w in ns['weights']]}")

# ── one section per run, as config_view's old left-nav did it ────────────────
section = st.session_state.get("probe_section", "Momentum Signal")
if section == "Momentum Signal":
    _section_momentum_signal()
elif section == "Portfolio Risk":
    _section_portfolio_risk()
