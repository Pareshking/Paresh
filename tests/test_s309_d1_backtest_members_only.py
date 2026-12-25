"""The Backtest scores a stock only against the index's members of that date (audit D1, U02-06; user, 24 Dec 2026).

Before, a signal earlier than 30 Nov 2026 was scored across every stock the index ever listed, so stocks that joined
years later moved the scores of 2012. The record keeps its own forward-dated rule: its frozen months must replay.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import rebalance_calendar
from src.engine.backtester import run_backtest
from src.engine.membership import empty_history, record_snapshot
from src.engine.track_record import TRACK_RECORD_CONFIG as CFG
from src.engine.track_record import run_backtest_kwargs
from src.ui.views import backtest_view as bv
from tests._synthetic import index_walk, walk

ROOT = Path(__file__).resolve().parents[1]
JOINS = "2026-06-01"
SETTINGS = {"top_n": 6, "rebal_freq": 21, "weight_method": "Equal Weight", "weights": tuple(CFG["config_weights"]),
            "cost_bps": 30.0, "buffer_n": 9, "ema_period": 20, "high_pct": 0.0, "score_method": "sharpe", "ath_pct": None,
            "ath_min_years": 3.0, "exit_ema_period": None, "exit_high_pct": None, "exit_ath_pct": None, "rule": "live"}


@pytest.fixture(scope="module")
def index_with_later_joiners():
    """30 members throughout, and 12 stocks that rise steeply for a year and join only on 1 Jun 2026."""
    days = pd.bdate_range("2024-01-01", "2026-06-30")
    rng = np.random.default_rng(11)
    base = walk(len(days), 30, rng, index=days, drift=0.0004)
    later = walk(len(days), 12, rng, index=days, drift=0.006, vol=0.012, names=[f"NEW{i}" for i in range(12)])
    history, _ = record_snapshot(empty_history(), "2024-01-01", list(base.columns))
    history, _ = record_snapshot(history, JOINS, [*base.columns, *later.columns])
    return base, pd.concat([base, later], axis=1), history, index_walk(days, 12, drift=0.0002, vol=0.01, level=1000)


def _books(tag, frame, history, bench, **kw):
    res = run_backtest(tag, frame, _benchmark_close=bench, _membership=history, stateful_history=True,
                       history_start=pd.Timestamp("2025-06-01"), backtest_months=11, _actions=[], stock_cap=0.2,
                       sector_cap=1.0, **kw)
    t = res["tradebook"]
    t = t[t["Weight %"].astype(float) > 0]
    return {pd.Timestamp(d): sorted(g["Symbol"]) for d, g in t.groupby("Period Start") if pd.Timestamp(d) < pd.Timestamp("2026-05-01")}


def test_stocks_that_join_later_do_not_move_an_earlier_book(index_with_later_joiners):
    base, everyone, history, bench = index_with_later_joiners
    kw = bv.engine_kwargs(SETTINGS)
    with_them = _books("d1_with", everyone, history, bench, **kw)
    without = _books("d1_without", base, history, bench, **kw)
    assert len(with_them) >= 8 and with_them == without


def test_the_old_scoring_did_let_them(index_with_later_joiners):
    """The control: with the record's date, as the page ran before, the same frame gives other books."""
    base, everyone, history, bench = index_with_later_joiners
    kw = {**bv.engine_kwargs(SETTINGS), "members_only_scoring_from": CFG["members_only_scoring_from"]}
    assert _books("d1_old_with", everyone, history, bench, **kw) != _books("d1_old_without", base, history, bench, **kw)


def test_the_weekly_stored_tests_run_the_pages_own_rules(monkeypatch):
    """The stored rows stand beside the page's own figure, so both must score the same field and fill the same day."""
    spec = importlib.util.spec_from_file_location("d1_reference", ROOT / "scripts" / "build_backtest_reference.py")
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    seen = {}
    monkeypatch.setattr(ref, "run_backtest", lambda _tag, _frame, **kw: seen.update(kw))
    days = pd.bdate_range("2024-01-01", "2026-06-30")
    monkeypatch.setattr(ref.bp, "frame_for", lambda *a, **k: walk(len(days), 3, 1, index=days))
    ref._run(walk(len(days), 3, 1, index=days), ref.bp.DEFAULT_INDEX, None, pd.Period("2025-01", "M"), ref.LIVE_RULE, 30.0)
    live = bv.bp.DEFAULT_CONFIG          # the page opens on the live rules, the selling rule of January 2027 with them (S329)
    page = bv.engine_kwargs({**SETTINGS, "top_n": live["top_n"], "buffer_n": live["buffer_n"], "exit_ema_period": live["exit_ema_period"],
                             "rule": bv.bp.DEFAULT_RULE})
    for key in ("members_only_scoring_from", "fill_rule_from", "top_n", "buffer_n", "exit_ema_period", "hold_cap", "buy_size", "weight_reset_months"):
        assert seen[key] == page[key], key
    assert page["members_only_scoring_from"] == rebalance_calendar.THROUGHOUT


def test_the_record_keeps_its_own_date():
    assert run_backtest_kwargs(CFG)["members_only_scoring_from"] == "2026-11-30"


def test_the_after_tax_replay_takes_the_callers_field(monkeypatch):
    from src.engine import after_tax
    import src.engine.backtester as bt
    seen = {}

    def caught(_tag, _frame, **kw):
        seen.update(kw)
        raise RuntimeError("stop here")

    days = pd.bdate_range("2024-01-01", "2026-06-30")
    frame = walk(len(days), 3, 1, index=days)
    monkeypatch.setattr(after_tax.iu, "index_history", lambda key: {})
    monkeypatch.setattr(after_tax.iu, "ever_members", lambda m: set(frame.columns))
    monkeypatch.setattr(bt, "run_backtest", caught)
    with pytest.raises(RuntimeError, match="stop here"):
        after_tax.run(frame, None, "nifty_500", "2025-01-01", after_tax.LIVE_RULE, sector_map=lambda c: {},
                      fill_rule_from=rebalance_calendar.THROUGHOUT, members_only_scoring_from=rebalance_calendar.THROUGHOUT)
    assert seen["members_only_scoring_from"] == seen["fill_rule_from"] == rebalance_calendar.THROUGHOUT


def test_the_page_and_the_download_say_so():
    assert "a stock is scored only against that date’s members" in Path(bv.__file__).read_text(encoding="utf-8")
