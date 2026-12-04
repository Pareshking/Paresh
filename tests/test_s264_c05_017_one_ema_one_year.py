"""S264 C05-017: one "above its 50D EMA" and one 52-week window, on the Screener, Market and Sectors.

Market's and Sectors' share above the 50D EMA asked 40 prints (four fifths of the span) where the Screener's
"above the 50D EMA" asks EMA_MIN_PRINTS (30; owner, 10 Nov 2026), so a stock with 30-39 prints was above its
EMA on the Screener and not counted on Market. Market's question panels found the 52-week high with
`rolling("365D")`, which leaves out the session a year back, where the engine, the stock pages and Market's chart
open the window on the last session on or before that date (`year_window_start`). Measured on the long NSE file
(to 2 Dec 2026): today's readings on the members of the day are unchanged; history moves by at most 1.6 pts of
net new highs, and the Dashboard's signal tests (month-end shares above the EMAs, Nifty 500) not at all.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import market_questions as mq
from src.engine.backtester import EMA_MIN_PRINTS, _rolling_high_at
from src.engine.breadth import _rolling_extremes, ema_warmup, ma_warmup
from src.engine.calendar_momentum import rolling_year, year_window_start

ROOT = Path(__file__).resolve().parents[1]


def test_the_50d_ema_asks_the_rankings_prints_and_other_spans_four_fifths():
    assert ema_warmup(50) == EMA_MIN_PRINTS == 30
    assert (ema_warmup(20), ema_warmup(100), ema_warmup(200)) == (ma_warmup(20), ma_warmup(100), ma_warmup(200))


def test_a_stock_with_35_prints_is_above_its_50d_ema_on_market_as_on_the_screener():
    idx = pd.bdate_range("2026-09-01", periods=120)
    rising = pd.Series(np.nan, index=idx)
    rising.iloc[-35:] = np.linspace(100, 140, 35)
    others = {f"S{i}": 100 + np.arange(120) * 0.1 for i in range(120)}     # enough stocks for a reading
    px = pd.DataFrame({"NEW": rising, **others}, index=idx)
    ema = px["NEW"].ewm(span=50, min_periods=ema_warmup(50)).mean()
    assert np.isfinite(ema.iloc[-1]) and px["NEW"].iloc[-1] > ema.iloc[-1], "the Screener's test passes"
    with_new = mq._share_above_ema(px, 50).iloc[-1]
    without = mq._share_above_ema(px.drop(columns="NEW"), 50).iloc[-1]
    assert with_new == pytest.approx((without * 120 / 100 + 1) / 121 * 100), "and Market counts it"


def _holed(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2023-03-01", "2026-12-02")
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (len(idx), 5)), axis=0)), index=idx,
                      columns=list("ABCDE"))
    px.iloc[::9, 1] = np.nan
    px.iloc[:200, 2] = np.nan
    px.iloc[300, 3] = np.inf
    return px


def test_rolling_year_is_the_engines_52_week_high_at_every_session():
    px = _holed()
    want = rolling_year(px, 126).max()
    for i in range(0, len(px), 37):
        pd.testing.assert_series_equal(want.iloc[i], _rolling_high_at(px, i), check_names=False)


def test_markets_chart_extremes_are_the_same_window():
    px = _holed()
    hi, lo = _rolling_extremes(px, 252, 151)
    for i in (150, 400, len(px) - 1):
        w = px.iloc[year_window_start(px.index, i):i + 1].replace([np.inf, -np.inf], np.nan)
        enough = w.notna().sum() >= 151
        pd.testing.assert_series_equal(hi.iloc[i], w.max().where(enough), check_names=False)
        pd.testing.assert_series_equal(lo.iloc[i], w.min().where(enough), check_names=False)
    tail_hi, _ = _rolling_extremes(px, 252, 151, tail=5)
    assert tail_hi.iloc[:-5].isna().all().all()
    pd.testing.assert_frame_equal(tail_hi.iloc[-5:], hi.iloc[-5:])


def test_a_high_on_the_session_a_year_back_is_still_in_the_window():
    idx = pd.bdate_range("2025-01-01", "2026-12-02")
    px = pd.DataFrame({f"S{i}": np.full(len(idx), 100.0) for i in range(120)}, index=idx)
    year_back = pd.Timestamp("2025-12-02")
    assert year_back in idx
    px.loc[year_back, "S0"] = 200.0
    px.loc[year_back + pd.Timedelta(days=1):, "S0"] = np.linspace(110, 150, int((idx > year_back).sum()))
    is_hi, _, can = mq._hl_flags(px)
    assert can.iloc[-1]["S0"]
    assert not is_hi.iloc[-1]["S0"], "200 a year back is the high; 150 is not a new one"


def test_no_page_finds_a_52_week_extreme_with_a_365_day_rolling():
    offenders = []
    for path in (ROOT / "src").rglob("*.py"):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"rolling\(\s*[\"']365D[\"']", line.split("#", 1)[0]):
                offenders.append(f"{path.relative_to(ROOT)}:{n}")
    assert not offenders, offenders
