"""S264 C12-026: the research sweeps read the live settings from TRACK_RECORD_CONFIG instead of typing them.

Only the two caps were checked against config; a change to the record's top_n, EMA or cost would have left the
sweeps measuring a "live" system that no longer ran. The sweeps' own Sharpe (ddof=1) stays until metrics.py has
the one Sharpe (C05-005, frozen 1-5 Dec).
"""
from __future__ import annotations

import ast
import inspect
from pathlib import Path

from src.engine.backtester import run_backtest
from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs

ROOT = Path(__file__).resolve().parents[1]


def _assigned(rel: str, name: str) -> ast.AST:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    return next(n.value for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))


def test_no_live_setting_is_typed():
    for rel, name in (("scripts/research/lookback_sweep.py", "LIVE"), ("scripts/research/lookback_sweep.py",
                      "LIVE_WEIGHTS"), ("scripts/research/regime_sweep.py", "LIVE_COMBO")):
        typed = [ast.unparse(c) for c in ast.walk(_assigned(rel, name))
                 if isinstance(c, ast.Constant) and isinstance(c.value, (int, float)) and not isinstance(c.value, bool)]
        assert not typed, f"{rel} {name} types {typed}"


def test_the_sweeps_live_settings_are_the_records():
    """LIVE is the record's run_backtest arguments in full, the weights apart (S264 C14-003: nine picked by name
    left out the record's forward-dated rules, high_rule_from among them)."""
    from scripts.research import lookback_sweep as ls
    from scripts.research import regime_sweep as rs
    want = {k: v for k, v in run_backtest_kwargs(TRACK_RECORD_CONFIG).items() if k != "config_weights"}
    want["score_method"] = inspect.signature(run_backtest).parameters["score_method"].default
    assert want == ls.LIVE
    assert ls.LIVE["high_rule_from"] == TRACK_RECORD_CONFIG["high_rule_from"]
    assert tuple(TRACK_RECORD_CONFIG["config_weights"]) == ls.LIVE_WEIGHTS
    assert rs.settings(rs.LIVE_COMBO) == ls.LIVE


def test_the_edge_grid_holds_the_others_at_live():
    """The edge grid varies holdings, keep and EMA; weights, high and score are LIVE_COMBO's, not typed."""
    tree = ast.parse((ROOT / "scripts/research/regime_sweep.py").read_text(encoding="utf-8"))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "grid")
    edge = next(n for n in ast.walk(fn) if isinstance(n, ast.If))
    product = next(n for n in ast.walk(edge) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("product"))
    keys = {id(s.slice) for a in product.args for s in ast.walk(a) if isinstance(s, ast.Subscript)}
    typed = [ast.unparse(c) for a in product.args for c in ast.walk(a)
             if isinstance(c, ast.Constant) and id(c) not in keys]
    assert not typed, f"the edge grid types {typed}"
    from scripts.research import regime_sweep as rs
    rows = rs.grid("edge")
    assert rows[-1] == rs.LIVE_COMBO
    for c in rows:
        assert {k: c[k] for k in ("weights", "high", "score")} == {k: rs.LIVE_COMBO[k] for k in
                                                                   ("weights", "high", "score")}
