"""The stock chart: a dark close line (both sources are close-only), volume in its own pane, then RS."""
import numpy as np
import pandas as pd
import pytest

from src.ui import stock_chart as SC
from src.ui.stock_chart import ChartUnavailable, build_panes

N = 300
IDX = pd.bdate_range(end="2026-08-18", periods=N)
_RNG = np.random.default_rng(3)
CLOSE = pd.Series(100 * np.exp(np.cumsum(_RNG.normal(0.001, 0.015, N))), index=IDX)
VOL = pd.Series(_RNG.integers(1e5, 5e6, N).astype(float), index=IDX)


def test_price_volume_and_rs_are_separate_panes():
    panes, _ = build_panes(CLOSE, volume=VOL, rs=pd.Series(100.0, index=IDX))
    assert [p["series"][0]["name"] for p in panes] == ["Price", "Volume", "RS vs Nifty 500"]


def test_overlays_are_drawn_only_when_asked():
    plain, _ = build_panes(CLOSE, volume=VOL)
    assert [s["name"] for s in plain[0]["series"]] == ["Price"]
    withma, _ = build_panes(CLOSE, volume=VOL, overlays={"20 EMA": CLOSE.ewm(span=20).mean()})
    assert [s["name"] for s in withma[0]["series"]] == ["Price", "20 EMA"]


def test_volume_is_a_bar_series_coloured_by_the_session():
    panes, _ = build_panes(CLOSE, volume=VOL)
    vol = panes[1]["series"][0]
    assert vol["type"] == "histogram" and vol["volume"] is False and panes[1]["height"] == 90
    assert len(vol["colors"]) == len(vol["data"])
    assert len(set(vol["colors"])) == 2, "up and down sessions, against the previous close"


def test_absent_volume_is_stated_not_silently_dropped():
    panes, has_volume = build_panes(CLOSE)
    assert has_volume is False and len(panes) == 1
    _, zero = build_panes(CLOSE, volume=VOL * 0)
    assert zero is False


def test_empty_prices_raise_rather_than_render_nothing():
    with pytest.raises(ChartUnavailable):
        build_panes(pd.Series(dtype=float))


def test_a_close_only_source_draws_a_dark_line_not_a_column_of_dojis():
    panes, _ = build_panes(CLOSE, volume=VOL)
    price = panes[0]["series"][0]
    assert price["type"] == "line" and price["color"] == SC.INK
    assert len(price["data"]) == N and len(price["data"][0]) == 2


def test_the_price_line_outweighs_its_overlays():
    panes, _ = build_panes(CLOSE, volume=VOL, overlays={"20 EMA": CLOSE})
    s = panes[0]["series"]
    assert s[0]["width"] >= s[1]["width"]


def test_no_candle_path_is_left_behind():
    """No source carries an open, high or low, so the candle path went (S264 C06-029)."""
    for gone in ("_candles", "has_intraday_range", "MIN_INTRADAY_SHARE", "_series"):
        assert not hasattr(SC, gone), gone
