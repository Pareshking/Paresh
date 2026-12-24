"""S264 C04-031: from 1 Dec 2026 the Sharpe's volatility reads the move across a hole, as its numerator does.

The numerator of a window's Sharpe is the move from its anchor to the last close, so a stock that missed sessions
(NSE did not deal in it, or a print is missing) still earns the move it made over the hole. The volatility summed
daily log returns, and a return whose previous close is missing is NaN, so the move across the hole was in the
numerator and never in the volatility: the stock looked steadier than it was. The owner approved the fix on 4 Dec
2026 for "rankings from then on": a signal before GAP_RETURNS_FROM keeps the old returns, so every frozen month
replays as it was struck (the record's last frozen signal is 30 Nov 2026).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import calendar_momentum as cm
from src.engine.backtester import _composite_z_score, _signal_scores


def _walk(seed: int, cols: list[str], end: str = "2026-12-04", n: int = 420) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(end=end, periods=n)
    return pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, n))) for c in cols}, index=dates)


def test_the_rule_starts_the_day_after_the_last_frozen_signal():
    assert pd.Timestamp(cm.GAP_RETURNS_FROM) == pd.Timestamp("2026-12-01")


def test_the_record_names_the_rule_and_runs_on_it():
    """S309 (U03_record-06): the rule moved January's scores but not its fingerprint, so December and January read as
    struck under the same returns. It is in the record's settings now, from the one constant the engine reads, and
    reaches run_backtest as an argument; nothing the record runs changes, as the engine's default is the same date."""
    import inspect

    from src.engine.backtester import run_backtest
    from src.engine.track_record import (TRACK_RECORD_CONFIG as cfg, config_fingerprint_for_month as fp,
                                         config_for_month, run_backtest_kwargs)
    fn = inspect.unwrap(run_backtest)
    assert (cfg["gap_returns_from"] == run_backtest_kwargs(cfg)["gap_returns_from"] == cm.GAP_RETURNS_FROM
            == inspect.signature(fn).parameters["gap_returns_from"].default)
    bare = {k: v for k, v in cfg.items() if k != "gap_returns_from"}
    assert run_backtest_kwargs(bare) == run_backtest_kwargs(cfg)
    for month in pd.period_range("2026-01", "2026-12", freq="M"):      # frozen, or struck on 30 Nov
        assert "gap_returns_from" not in config_for_month(cfg, month) and fp(cfg, month) == fp(bare, month), month
    for month in ("2027-01", "2027-02"):
        assert config_for_month(cfg, month)["gap_returns_from"] == cm.GAP_RETURNS_FROM
        assert fp(cfg, month) != fp(bare, month)


def test_every_frozen_month_keeps_the_fingerprint_in_its_ledger():
    """Each record's stored months, the shadows' included, against the settings that govern them today."""
    import json

    from src.engine import track_record as tr
    from src.engine.systems import ledger_path
    books = {ledger_path(s): tr.TRACK_RECORD_CONFIG for s in ("750", "1000", "nano", "combined")}
    books.update({s.ledger_path: s.config for s in tr.SHADOWS.values()})
    seen = 0
    for path, cfg in books.items():
        if path.exists():
            for month, row in json.loads(path.read_text(encoding="utf-8"))["months"].items():
                assert row["config"] == tr.config_fingerprint_for_month(cfg, month), (path.name, month)
                seen += 1
    assert seen >= 17          # 11, 1, 2, 2 and the Recommendation's 1 on 24 Dec 2026


def test_a_hole_gives_one_return_over_the_whole_gap_on_the_next_close():
    idx = pd.bdate_range("2026-11-23", periods=8)
    px = pd.DataFrame({"X": [100, 101, np.nan, np.nan, 110, 111, 112, 113]}, index=idx, dtype=float)
    gap = cm.gap_log_returns(px)["X"]
    daily = cm.daily_log_returns(px)["X"]
    assert np.isnan(gap.iloc[2]) and np.isnan(gap.iloc[3])
    assert gap.iloc[4] == pytest.approx(np.log(110 / 101))
    assert np.isnan(daily.iloc[4]), "the daily return across the hole is the one the volatility used to lose"
    pd.testing.assert_series_equal(gap.iloc[5:], daily.iloc[5:])


def test_with_no_hole_the_two_returns_are_the_same():
    px = _walk(1, ["A", "B"], n=60)
    pd.testing.assert_frame_equal(cm.gap_log_returns(px), cm.daily_log_returns(px))


def test_a_hole_longer_than_the_anchor_limit_is_not_bridged():
    n = cm.ANCHOR_STALENESS_LIMIT + 1
    idx = pd.bdate_range("2026-11-02", periods=n + 3)
    px = pd.DataFrame({"X": [100.0, 101.0] + [np.nan] * n + [120.0]}, index=idx)
    assert np.isnan(cm.gap_log_returns(px)["X"].iloc[-1])


def test_the_returns_follow_the_signal_date():
    px = _walk(2, ["A"], n=40)
    px.iloc[-10:-8] = np.nan
    before = cm.score_log_returns(px, "2026-11-30")
    after = cm.score_log_returns(px, "2026-12-01")
    pd.testing.assert_frame_equal(before, cm.daily_log_returns(px))
    pd.testing.assert_frame_equal(after, cm.gap_log_returns(px))
    pd.testing.assert_frame_equal(cm.score_log_returns(px, "2026-12-04", gap_from=None), cm.daily_log_returns(px))


def test_the_live_engine_scores_on_the_gap_returns_from_december():
    from src.engine.momentum import MomentumEngine

    px = _walk(3, ["A", "B", "C"])
    px.iloc[-30:-27, 1] = np.nan
    december = MomentumEngine(px)
    pd.testing.assert_frame_equal(december.score_ret, cm.gap_log_returns(december.prices))
    pd.testing.assert_frame_equal(december.log_ret, cm.daily_log_returns(december.prices))
    november = MomentumEngine(px.loc[:"2026-11-30"])
    pd.testing.assert_frame_equal(november.score_ret, cm.daily_log_returns(november.prices))


@pytest.mark.parametrize("on, gap", [("2026-11-30", False), ("2026-12-04", True)])
def test_the_backtester_scores_each_signal_on_the_returns_of_its_date(on, gap):
    cols = [f"S{i:02d}" for i in range(12)]
    px = _walk(4, cols, end=on)
    px.iloc[-40:-37, 3] = np.nan
    px.iloc[-15:-14, 7] = np.nan
    end = len(px) - 1
    windows, weights = [1, 3, 6, 9, 12], [0.10, 0.30, 0.30, 0.20, 0.10]
    anchor = cm.anchor_frame(px)
    daily, bridged = cm.daily_log_returns(px), cm.gap_log_returns(px)
    got = _signal_scores(px, daily, end, windows, weights, anchor=anchor, metric="sharpe", members=None,
                         on=px.index[end], members_from=None, gap_ret=bridged, gap_from=cm.GAP_RETURNS_FROM)
    want = _composite_z_score(px, bridged if gap else daily, end, windows, weights, prices_anchor=anchor)
    pd.testing.assert_series_equal(got, want)
    other = _composite_z_score(px, daily if gap else bridged, end, windows, weights, prices_anchor=anchor)
    assert not np.allclose(got[["S03", "S07"]], other[["S03", "S07"]]), "the holes must move the two stocks' scores"


def test_live_and_backtester_agree_at_the_latest_december_date():
    """The parity gate's rule: the Screener and the backtester give the same score at the latest date."""
    from src.engine.calendar_momentum import _calendar_period_metrics, latest_as_of_date
    from src.engine.momentum import MomentumEngine

    px = _walk(5, ["A", "B", "C", "D"])
    px.iloc[-25:-22, 2] = np.nan
    calc = MomentumEngine(px)
    as_of = latest_as_of_date(pd.DatetimeIndex(calc.prices.index))
    end = len(calc.prices) - 1
    for months in (1, 3, 6):
        live, _, _, _ = _calendar_period_metrics(calc.prices, calc.score_ret, months, latest_as_of=as_of)
        from src.engine.backtester import _calendar_period_sharpe

        bt, _ = _calendar_period_sharpe(calc.prices, cm.gap_log_returns(calc.prices), end, months)
        pd.testing.assert_series_equal(live.iloc[end].astype(float), bt.astype(float), check_names=False,
                                       rtol=1e-9, atol=1e-12)


def test_a_table_ranked_before_the_rule_is_not_served_after_it(monkeypatch):
    from src.engine import pipeline

    before = pipeline.pipeline_version()
    monkeypatch.setattr(cm, "GAP_RETURNS_FROM", "2027-01-01")
    assert pipeline.pipeline_version() != before
