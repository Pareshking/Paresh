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
from src.engine.track_record import TRACK_RECORD_CONFIG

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
    from scripts.research import lookback_sweep as ls
    from scripts.research import regime_sweep as rs
    for k, v in ls.LIVE.items():
        want = (inspect.signature(run_backtest).parameters["score_method"].default if k == "score_method"
                else TRACK_RECORD_CONFIG[k])
        assert v == want, k
    assert tuple(TRACK_RECORD_CONFIG["config_weights"]) == ls.LIVE_WEIGHTS
    assert rs.settings(rs.LIVE_COMBO) == ls.LIVE
