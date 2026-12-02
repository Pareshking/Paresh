"""S264 C01-005: the deep history goes through the corporate-action pass, as the ranking's frames do.

`deep_adj_close` (Screener's whole store) feeds the Portfolio's periods, drawdown and risk and the
Dashboard's book risk directly. It skipped `adjust_ohlc`, while its fallback was the adjusted frame,
so a split Screener had not restated would have read there as a real loss. On 2 Dec 2026 Screener
had restated all 37 logged events, so the pass applies none and no figure moves; this guards the
next one.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.engine.corporate_actions import adjust_ohlc

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "app.py").read_text(encoding="utf-8")


def _split_series() -> pd.DataFrame:
    # A 1:2 split on the fourth session that the vendor has not restated: 100 -> 50.
    idx = pd.date_range("2026-08-03", periods=6, freq="B")
    return pd.DataFrame({"PGIL": [98.0, 99.0, 100.0, 50.5, 51.0, 51.5]}, index=idx)


def _event() -> dict:
    return {"symbol": "PGIL", "date": "2026-08-06", "ratio": 0.505, "kind": "split/bonus",
            "looks_like": "1:2 split or 1:1 bonus", "close": 50.5, "prev_close": 100.0,
            "move": -0.495, "first_seen": "2026-08-06"}


def test_the_pass_neutralises_an_unrestated_step_in_the_deep_history():
    adjusted, applied = adjust_ohlc({"close": _split_series()}, [_event()])
    assert len(applied) == 1
    r = adjusted["close"]["PGIL"].pct_change().dropna()
    assert r.abs().max() < 0.05, r


def test_a_second_pass_does_nothing():
    # run_backtest runs the pass again on what the pages hand it: it must not adjust twice.
    once, _ = adjust_ohlc({"close": _split_series()}, [_event()])
    twice, applied = adjust_ohlc({"close": once["close"]}, [_event()])
    assert applied == []
    pd.testing.assert_frame_equal(twice["close"], once["close"])


def test_the_app_adjusts_the_deep_history_apart_from_the_ranking_frames():
    stage = APP[APP.index('with metrics.stage("corporate_actions"):'):]
    stage = stage[:stage.index("if _src.intraday:")]
    assert "_adjusted_deep_shared(" in stage
    assert "_deep_adj_close = _shared(_deep_out)" in stage
    # The ranking cache is keyed on the events applied to the ranking's frames; the deep pass must not touch it.
    assert stage.index("_ca_key = actions_digest(_ca_applied)") < stage.index("_adjusted_deep_shared(")
    body = APP[APP.index("def _adjusted_deep_shared("):APP.index("def _adjust_for_corporate_actions(")]
    assert 'adjust_ohlc({"close": _deep}, _events)' in body
