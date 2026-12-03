"""S264 C10-039: the parity check's research run and the audit baseline read their settings, not typed copies.

Check 6 ("research defaults reproduce the account") typed top_n 20, a 21-session rebalance, equal weight, a 2x keep
band and the cost beside the record's hold-cap keys; audit_baseline.py typed the same. Both now take
backtest_export.research_kwargs (the record's run_backtest_kwargs with the research caps).
"""
from __future__ import annotations

import ast
from pathlib import Path

from src.core.config import DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP
from src.engine import backtest_export as bx
from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs

ROOT = Path(__file__).resolve().parents[1]


def _call(rel: str, label: str) -> ast.Call:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    return next(n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "run_backtest"
                and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value == label)


def test_neither_call_types_a_setting():
    for rel, label in (("scripts/canonical_parity_check.py", "parity_research_default"),
                       ("scripts/audit_baseline.py", "audit_baseline")):
        call = _call(rel, label)
        typed = [f"{k.arg}={ast.unparse(k.value)}" for k in call.keywords if k.arg
                 and k.arg not in ("backtest_months", "stateful_history")
                 and any(isinstance(c, ast.Constant) and c.value is not None for c in ast.walk(k.value))]
        assert not typed, f"{rel} types {typed}"
        names = {k.arg for k in call.keywords if k.arg}
        assert not names & {"top_n", "rebal_freq", "weight_method", "cost_bps", "buffer_n", "stock_cap", "sector_cap",
                            "hold_cap", "buy_size"}, f"{rel} passes a setting beside research_kwargs: {sorted(names)}"
        assert "research_kwargs" in ast.unparse(call) or "BASELINE_SETTINGS" in ast.unparse(call), rel


def test_the_research_settings_are_the_records_with_the_research_caps():
    kw = bx.research_kwargs()
    rec = run_backtest_kwargs(TRACK_RECORD_CONFIG)
    assert kw.keys() == rec.keys()
    assert {k: v for k, v in kw.items() if k not in ("stock_cap", "sector_cap")} == {
        k: v for k, v in rec.items() if k not in ("stock_cap", "sector_cap")}
    assert (kw["stock_cap"], kw["sector_cap"]) == (DEFAULT_STOCK_CAP, DEFAULT_SECTOR_CAP)
    assert set(bx.BASELINE_SETTINGS) <= kw.keys() and len(bx.BASELINE_SETTINGS) == 8
