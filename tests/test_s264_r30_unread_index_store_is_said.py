"""A Backtest drawn without the index store says what it leaves out (S264 C08-025, round 30).

#763 logged a failed store and named a universe run's missing own index. Three more things still
dropped without a word when the store could not be read: section 3's Nifty Total Market column,
section 4's comparison windows (Nifty200 Momentum 30, Nifty Total Market) and the dividend note's
yield. Each now says so in one line where it would have been; with the store read, none of the
lines shows.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from src.engine import backtest_page as bp
from tests._synthetic import index_walk
from tests.test_backtest_page import _fake_run

TM_LINE = "Nifty Total Market’s closes could not be read for this run, so its column is not shown."
WINDOWS_LINE = ("NSE’s index closes could not be read for this run, so the comparison with Nifty200 Momentum 30 and "
                "Nifty Total Market is not shown.")
DY_LINE = "The Nifty 500’s dividend yield in NSE’s file could not be read for this run, so what it takes off the lead is not shown."
WHY_LINE = "Nifty Total Market’s closes could not be read for this run, so it is not shown by year or beside what you could buy."


def _page(monkeypatch, frames):
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of

    monkeypatch.setattr("src.ui.indices_data.frames", frames)
    monkeypatch.setattr("src.loaders.index_total_return.over", lambda *a: None)      # else the measured lead takes its line
    res, bench = _fake_run()
    idx = res["equity_curve"].index
    h = {"key": "nifty_500", "name": "Nifty 500", "close": pd.DataFrame({"A": np.ones(len(idx))}, index=idx),
         "start": pd.Period("2010-01", "M"), "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"),
         "latest": pd.Period("2013-04", "M"), "floor": 0.0, "unlabelled": 0, "priced": 1429, "to_latest": True,
         "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 40, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": None, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    f = bv.gather(res, s, h, bench, False)
    return f, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"</?(span|b)[^>]*>", "", html_of(bv.page_parts(f)))))


def test_a_store_that_cannot_be_read_is_said_in_sections_1_3_and_4(monkeypatch):
    def broken():
        raise OSError("R2 unreachable")

    f, text = _page(monkeypatch, broken)
    for line in (TM_LINE, WINDOWS_LINE, DY_LINE, WHY_LINE):
        assert line in text, line
    assert f.get("indices_unread") and f["alternatives"] == [] and f["div_yield"] is None
    # Nothing claims a column or a window that is not there.
    assert "Nifty Total Market is beside it" not in text
    assert "Nifty Total Market is NSE’s index" not in text


def test_with_the_store_read_none_of_the_lines_shows(monkeypatch):
    res, _ = _fake_run()
    idx = res["equity_curve"].index
    tm = index_walk(idx, 3, drift=0.0004, vol=0.01, level=8000)
    mom = index_walk(idx, 4, drift=0.0007, vol=0.012, level=20000)

    class Store:
        # The fake run ends in 2013: both indices start inside it, so section 4 has its windows.
        close = pd.DataFrame({bp.TOTAL_MARKET: tm[tm.index >= "2012-06-01"], bp.MOMENTUM_INDEX: mom[mom.index >= "2011-06-01"]})
        dy = {"nifty_500": pd.Series(1.2, index=idx[::21])}
        as_of = idx[-1]

    f, text = _page(monkeypatch, lambda: Store())
    assert not f.get("indices_unread") and f["alternatives"] and f["div_yield"] is not None
    for line in (TM_LINE, WINDOWS_LINE, DY_LINE, WHY_LINE):
        assert line not in text, line
    assert "Nifty Total Market is beside it" in text
