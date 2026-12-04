"""S264 D2-003 (owner, 4 Dec 2026: "the ranking's way"): the stock chart's EMA lines on the session calendar.

The ranking takes its 50D EMA on the ranking frame with a stock's missing sessions left in as NaN rows
(`momentum.py`, pandas' `ignore_na=False`: the older weights decay across the hole). The chart took it on the
stock's own closes, which closes the hole up, so for a stock with a hole the line and the "% 50 EMA" above it
were two numbers. Market's "above their 200D EMA" (`market_questions._share_above_ema`) reads the daily frame
the same way. Both lines now come from one helper, `stock_chart.ema`, on the ranking frame's sessions.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import market_questions as mq
from src.engine import pipeline
from src.ui import stock_chart
from src.ui import stock_lines as sl
from tests._synthetic import walk

ROOT = Path(__file__).resolve().parents[1]


def _holed_frame(n: int = 320, hole: slice = slice(-40, -25)) -> pd.DataFrame:
    """Three stocks on one session calendar; S0 has no close on a run of sessions inside the 50D EMA's memory
    and on one session earlier, the others trade every day."""
    px = walk(n, 3, 11, end="2026-12-01", drift=0.002)
    px.iloc[hole, 0] = np.nan
    px.iloc[-120, 0] = np.nan
    return px


def _last_point(panes, name):
    (s,) = [s for p in panes for s in p["series"] if s.get("name") == name]
    return pd.Timestamp(s["data"][-1][0]), float(s["data"][-1][1])


def test_the_charts_50d_ema_is_the_rankings_across_a_hole():
    px = _holed_frame()
    info = pd.DataFrame({"Symbol": list(px.columns), "Industry": ["X"] * 3, "Indices": ["NIFTY 500"] * 3})
    calc = pipeline.build_engine(px, None, None, px, None, info, pd.Series(dtype=float))
    sig = calc._static_signals
    ranking = float(sig.at["S0", "CMP"] / (1 + sig.at["S0", "% 50 EMA"] / 100))   # the ladder's EMA level

    close = px["S0"].dropna()              # the chart's close: the stock's own sessions only
    old = float(close.ewm(span=50, min_periods=30).mean().iloc[-1])
    assert abs(old / ranking - 1) > 1e-4, "the fixture's hole must move the EMA, or this test proves nothing"

    panes, _, _ = stock_chart.chart_panes_all(close, None, None, sessions=px.index)
    day, drawn = _last_point(panes, "50D EMA")
    assert day == px.index[-1] and drawn == pytest.approx(ranking, rel=1e-12)
    assert float(stock_chart.ranking_ema(close, px.index).iloc[-1]) == pytest.approx(ranking, rel=1e-12)


def test_the_sessions_above_count_reads_the_stocks_own_sessions():
    px = _holed_frame()
    close = px["S0"].dropna()
    line = stock_chart.ranking_ema(close, px.index)
    above, of = sl.sessions_above(close, line)
    assert of == 60                        # 60 sessions it closed on, not 60 calendar rows
    tail = close.iloc[-60:]
    assert above == int((tail > line.reindex(tail.index)).sum())


def test_the_charts_200d_ema_is_the_one_market_counts_across_a_hole():
    # A close that keeps crossing its line, so a line in the wrong place reads the wrong side somewhere.
    t = np.arange(700)
    px = pd.DataFrame({"S0": 100 + 10 * np.sin(2 * np.pi * t / 60) + 20 * (t >= 580)},
                      index=pd.bdate_range(end="2026-12-01", periods=700))
    px.iloc[-200:-120, 0] = np.nan       # four months without a close, inside the 200D EMA's memory
    share = mq._share_above_ema(px, 200).dropna()     # 100 where Market counts the stock above, 0 below
    close = px["S0"].dropna()

    def disagree(line: pd.Series) -> int:
        on = share.index.intersection(close.index)
        return int(((close[on] > line.reindex(on)) != (share[on] == 100)).sum())

    assert disagree(stock_chart.long_ema(close)) > 0, "the holes closed up must put the line elsewhere"
    assert disagree(stock_chart.long_ema(close, px.index)) == 0
    panes, _, _ = stock_chart.chart_panes_all(close, None, None, sessions=px.index)
    rule = px["S0"].ewm(span=200, min_periods=160).mean().iloc[-1]
    assert _last_point(panes, "200D EMA")[1] == pytest.approx(float(rule), rel=1e-12)


def test_one_ema_helper_on_a_frame_or_a_series_with_its_calendar():
    px = _holed_frame()
    whole = stock_chart.ema(px, 50, 30)                     # a frame: its own rows are the calendar
    one = stock_chart.ema(px["S0"].dropna(), 50, 30, px.index)
    pd.testing.assert_series_equal(one, whole["S0"], check_names=False, rtol=1e-12)
    # No calendar: the series as it is, a NaN row kept, the same as on the frame.
    pd.testing.assert_series_equal(stock_chart.ema(px["S0"], 50, 30), whole["S0"], rtol=1e-12)


def test_the_stock_page_hands_the_ranking_frames_sessions_to_both_lines():
    text = (ROOT / "src" / "ui" / "views" / "stock_view.py").read_text(encoding="utf-8")
    assert "sessions = adj_close.index[adj_close.index <= as_of]" in text
    assert "ranking_ema(chart_close, sessions)" in text and "sessions=sessions)" in text
    chart = (ROOT / "src" / "ui" / "stock_chart.py").read_text(encoding="utf-8")
    assert ".dropna().ewm(" not in chart, "an EMA on the stock's own closes closes its holes up (S264 D2-003)"
