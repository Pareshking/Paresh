"""A Midcap or Smallcap run whose own index cannot be read says so (S264 C08-025).

With the index store down, gather() found no closes for the universe's index and the
headline quietly measured the run against the Nifty 500, the size premium included,
with no word on the page.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from tests.test_backtest_page import _fake_run


def test_a_universe_run_without_its_index_names_what_is_missing(monkeypatch):
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of

    def broken():
        raise OSError("R2 unreachable")

    monkeypatch.setattr("src.ui.indices_data.frames", broken)
    res, bench = _fake_run()
    idx = res["equity_curve"].index
    h = {"key": "nifty_midcap_150", "name": "Nifty Midcap 150", "close": pd.DataFrame({"A": np.ones(len(idx))}, index=idx),
         "start": pd.Period("2010-01", "M"), "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"),
         "latest": pd.Period("2013-04", "M"), "floor": 0.0, "unlabelled": 0, "priced": 700, "to_latest": True,
         "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 40, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": None, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    f = bv.gather(res, s, h, bench, False)
    assert f["bm_col"] == "n500" and f["uidx_missing"] == "Nifty Midcap 150"
    text = re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", "", html_of(bv.page_parts(f))))
    assert "The Nifty Midcap 150’s closes could not be read for this run" in text
