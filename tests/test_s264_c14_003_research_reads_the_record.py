"""S264 C14-003: the research scripts run the record's settings (owner, 4 Dec 2026: "Research reads the record").

They typed the record's run_backtest arguments out by hand and left out every setting added after they were
written, high_rule_from among them, so a "baseline = the record's rules" read the rolling 365 days for months the
record reads the last 252 sessions. Each script's engine call is caught here with the engine swapped for a stub:
every one of the record's arguments must reach it, at the record's value unless the script declares an override
(the rule or setting it studies). The Backtest page is not the record and keeps its own settings: the weekly
reference build, through after_tax.run without `settings`, passes no high_rule_from.

Nothing here reads the price files or runs a backtest: the frame is made up and the membership monkeypatched.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

from src.engine.track_record import TRACK_RECORD_CONFIG as CFG
from src.engine.track_record import run_backtest_kwargs
from tests._synthetic import mixed_walk

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "scripts" / "research"
RECORD = run_backtest_kwargs(CFG)
NOT_PASSED = "<not passed>"
# A rebalancing rule for the whole run: none of the record's forward-dated hold settings.
MONTHLY = {"hold_cap": None, "hold_cap_from": None, "buy_size": None, "weight_reset_months": None}
SIX_MONTHLY = {"hold_cap": CFG["hold_cap"], "hold_cap_from": None, "buy_size": CFG["buy_size"],
               "weight_reset_months": tuple(CFG["weight_reset_months"])}


def _load(name: str):
    if str(RESEARCH) not in sys.path:
        sys.path.insert(0, str(RESEARCH))
    spec = importlib.util.spec_from_file_location(f"c14_003_{name}", RESEARCH / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _Reached(Exception):
    """The engine was called; the run stops there with the arguments it was given."""

    def __init__(self, kwargs: dict):
        super().__init__("engine reached")
        self.kwargs = kwargs


def _engine(label, frame, **kwargs):
    raise _Reached(kwargs)


def _caught(call) -> dict:
    with pytest.raises(_Reached) as e:
        call()
    return e.value.kwargs


def _runs_the_record(kwargs: dict, **overrides) -> None:
    want = {**RECORD, **overrides}
    assert {k: kwargs.get(k, NOT_PASSED) for k in want} == want


@pytest.fixture
def market(monkeypatch):
    """A made-up frame and benchmark, every column a member, no sectors, and the backtester's engine stubbed."""
    import src.engine.backtester as bt
    import src.engine.model_record as mr
    from src.engine import index_universe as iu

    frame = mixed_walk(300, 12, 5)
    bench = pd.Series(100.0, index=frame.index)
    hist = {"baseline": {"date": "2022-01-03", "symbols": list(frame.columns)}, "changes": [], "aliases": {}}
    monkeypatch.setattr(iu, "index_history", lambda key, full=None: hist)
    monkeypatch.setattr(mr, "record_sector_map", lambda cols: {})
    monkeypatch.setattr(bt, "run_backtest", _engine)
    return frame, bench


def _stub_own(monkeypatch, mod) -> None:
    """For a script that bound the engine and the sector map at import."""
    monkeypatch.setattr(mod, "run_backtest", _engine)
    monkeypatch.setattr(mod, "record_sector_map", lambda cols: {})


# ── the helper ──────────────────────────────────────────────────────────────


def test_record_kwargs_is_the_records_settings_with_overrides_on_top():
    er = _load("_engine_run")
    assert er.record_kwargs() == RECORD
    assert er.record_kwargs()["high_rule_from"] == CFG["high_rule_from"]
    assert er.record_kwargs(top_n=30, score_skip=5) == {**RECORD, "top_n": 30, "score_skip": 5}
    with pytest.raises(TypeError, match="topn"):
        er.record_kwargs(topn=30)                         # a slip the engine would never see


def test_hold_rule_gives_all_four_settings_for_the_whole_run():
    er = _load("_engine_run")
    assert er.hold_rule() == MONTHLY
    assert er.hold_rule(hold_cap=0.15, buy_size=0.05) == {**MONTHLY, "hold_cap": 0.15, "buy_size": 0.05}
    assert er.record_kwargs(**er.hold_rule(hold_cap=0.15))["hold_cap_from"] is None
    with pytest.raises(TypeError, match="top_n"):
        er.hold_rule(top_n=20)


# ── each script's engine call ───────────────────────────────────────────────


def test_rs_supertrend_baseline_is_the_record(market, monkeypatch):
    frame, bench = market
    rs = _load("rs_supertrend")
    _stub_own(monkeypatch, rs)
    kw = _caught(lambda: rs.run(frame, bench))
    _runs_the_record(kw)
    assert kw["high_rule_from"] == CFG["high_rule_from"]
    # a caller's research setting goes on top of the record's
    _runs_the_record(_caught(lambda: rs.run(frame, bench, top_n=30, exit_ema_period=200)),
                     top_n=30, exit_ema_period=200)


def test_let_winners_run_tests_its_rule_on_the_record(market, monkeypatch):
    frame, bench = market
    lwr = _load("let_winners_run")
    _stub_own(monkeypatch, lwr)
    _runs_the_record(_caught(lambda: lwr.run(frame, bench, "nifty_500", "2022-06-01", None)), **MONTHLY)
    _runs_the_record(_caught(lambda: lwr.run(frame, bench, "nifty_500", "2022-06-01", 0.15)),
                     **{**MONTHLY, "hold_cap": 0.15})


def test_fixed_buys_tests_its_rule_on_the_record(market, monkeypatch):
    import src.engine.backtester as bt

    frame, bench = market
    fb = _load("fixed_buys")
    monkeypatch.setattr(fb, "record_sector_map", lambda cols: {})
    orig = bt._fixed_buys
    _runs_the_record(_caught(lambda: fb.run(frame, bench, "nifty_500", "2022-06-01", 0.15, 0.05)),
                     **{**MONTHLY, "hold_cap": 0.15, "buy_size": 0.05})
    assert bt._fixed_buys is orig


def test_loose_exit_checks_test_their_books_on_the_record(market, monkeypatch):
    import src.engine.backtester as bt

    frame, bench = market
    lec = _load("loose_exit_checks")
    monkeypatch.setattr(lec, "record_sector_map", lambda cols: {})
    hooks = bt._drift_holdings, bt._step_portfolio_allocation
    loose = {"buffer_n": 90, "exit_ema_period": 200}
    assert lec.BOOKS["loose"] == loose
    for name, rule in (("monthly reset", MONTHLY), ("six-monthly reset", SIX_MONTHLY)):
        _runs_the_record(_caught(lambda n=name: lec.run(frame, bench, lec.RULES[n], lec.BOOKS["loose"])),
                         **rule, **loose)
    # the no-industry-cap runs: the monthly reset throughout, not the record's dated rule
    _runs_the_record(_caught(lambda: lec.run(frame, bench, lec.RULES["monthly reset"], lec.BOOKS["today"],
                                             sector_cap=1.0)), **MONTHLY, sector_cap=1.0)
    assert (bt._drift_holdings, bt._step_portfolio_allocation) == hooks


def test_rebalance_rules_after_tax_tests_its_rules_on_the_record(market, monkeypatch):
    from src.engine import after_tax

    frame, bench = market
    rr = _load("rebalance_rules_after_tax")
    want = {"1 monthly_reset": MONTHLY,
            "2 owner": {**MONTHLY, "hold_cap": 0.15, "buy_size": 0.05},
            "3 annual_reset": {**MONTHLY, "hold_cap": 0.15, "buy_size": 0.05, "weight_reset_months": (3,)},
            "4 semi_reset": dict(after_tax.LIVE_RULE)}
    assert set(rr.RULES) == set(want)
    for rule, overrides in want.items():
        _runs_the_record(_caught(lambda r=rule: rr.run(frame, bench, "nifty_500", "2022-06-01", r)), **overrides)
    _runs_the_record(_caught(lambda: rr.run(frame, bench, "nifty_500", "2022-06-01", "4 semi_reset", cost_bps=60)),
                     **want["4 semi_reset"], cost_bps=60)


def test_score_skip_scripts_vary_only_the_skip(market, monkeypatch):
    frame, bench = market
    sse = _load("score_skip_engine")
    _stub_own(monkeypatch, sse)
    _runs_the_record(_caught(lambda: sse.run(frame, bench, 5)), score_skip=5)
    ssu = _load("score_skip_universes")
    _stub_own(monkeypatch, ssu)
    _runs_the_record(_caught(lambda: ssu.run(frame, bench, "nifty_500", 5, start=pd.Period("2022-06", "M"))),
                     score_skip=5)


def test_no_research_script_types_the_records_settings():
    """A setting read out of the config one by one is how high_rule_from was left out; the record's settings come
    from _engine_run.record_kwargs (the Backtest page's mirror, backtest_mockup_numbers.py, types the page's own)."""
    keys = "|".join(sorted(set(RECORD) - {"score_skip", "exit_ema_period"}))
    typed = re.compile(rf"\b({keys})\s*=\s*(cfg|CFG|TRACK_RECORD_CONFIG)\s*(\[|\.get\()")
    found = [f"{p.name}:{i}" for p in sorted(RESEARCH.glob("*.py"))
             for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if typed.search(line)]
    assert not found, found


# ── the Backtest page's path stays the page's ──────────────────────────────


PAGE_SETTINGS = ("top_n", "ema_period", "high_pct", "weight_method", "config_weights", "cost_bps", "buffer_n",
                 "stock_cap", "sector_cap")
RUN_ARGS = {"sector_map", "_benchmark_close", "backtest_months", "_membership", "stateful_history", "history_start",
            "_actions"}


def test_after_tax_run_without_settings_passes_the_pages_settings(market):
    """The weekly reference build (scripts/build_backtest_reference.py) gives after_tax.run `cfg`, not `settings`:
    the page's selection settings and the rule, no high_rule_from (the rolling 365 days for every month)."""
    from src.engine import after_tax

    frame, bench = market
    kw = _caught(lambda: after_tax.run(frame, bench, "nifty_500", "2022-06-01", after_tax.LIVE_RULE,
                                       sector_map=lambda cols: {}))
    assert set(kw) == set(PAGE_SETTINGS) | {"rebal_freq"} | set(after_tax.LIVE_RULE) | RUN_ARGS
    assert {k: kw[k] for k in PAGE_SETTINGS} == {k: CFG[k] for k in PAGE_SETTINGS}
    assert kw["rebal_freq"] == 21
    assert {k: kw[k] for k in after_tax.LIVE_RULE} == dict(after_tax.LIVE_RULE)


def test_the_reference_build_does_not_read_the_record_helper():
    text = (ROOT / "scripts" / "build_backtest_reference.py").read_text(encoding="utf-8")
    assert "_engine_run" not in text and "record_kwargs" not in text and "high_rule_from" not in text
    assert "settings=" not in text
