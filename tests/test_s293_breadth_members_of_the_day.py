"""S293 (a), S289 item 22: the Nifty 500 breadth counts each session's members after the long file ends.

`nifty500_breadth` (Dashboard signals, Market's long chart, S270) read data/breadth_history.csv to its last date
and today's members after it, so a stock that left the index in that stretch dropped out of the days it was still
a member (survivorship; Palomar, Portfolio Optimization §8.2, Sin #1). Here B leaves and C joins after the file
ends: B falls and C rises, so today's members read 100% on the sessions B was still in and the members of the day
read 50%. The first test fails on the code before the fix."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine import index_universe, pit_breadth
from src.ui.views import dashboard_home_view as dhv

DAYS = pd.bdate_range("2025-01-01", periods=260)
FILE_END, CHANGE = DAYS[229], DAYS[244]
STEP = np.arange(1, 261, dtype=float)
PRICES = pd.DataFrame({"A": 100 + STEP, "B": 400 - STEP, "C": 50 + STEP}, index=DAYS)
FILE = pd.DataFrame({"above_50": 77.0, "above_200": 66.0}, index=DAYS[:230])


def _history(start):
    return {"baseline": {"date": str(start.date()), "symbols": ["A", "B"]},
            "changes": [{"date": str(CHANGE.date()), "added": ["C"], "removed": ["B"]}]}


def _run(monkeypatch, file, start=DAYS[0]):
    monkeypatch.setattr(pit_breadth, "load", lambda universe: file)
    monkeypatch.setattr(index_universe, "index_history", lambda key: _history(start))
    return dhv.nifty500_breadth(PRICES, DAYS[-1])


def test_sessions_after_the_file_count_that_session_s_members(monkeypatch):
    got = _run(monkeypatch, FILE)
    for span in (50, 200):
        s = got[f"above_{span}"]
        assert (s.loc[:FILE_END] == FILE[f"above_{span}"]).all()               # the file as it is
        assert (s.loc[DAYS[230]:DAYS[243]] == 50.0).all()                      # A and B, B still a member
        assert (s.loc[CHANGE:] == 100.0).all()                                 # A and C
        assert s.index[-1] == DAYS[-1]


def test_without_the_file_the_record_starts_with_the_timeline(monkeypatch):
    got = _run(monkeypatch, None, start=DAYS[200])["above_50"]
    assert got.loc[:DAYS[199]].isna().all()                                    # unknown is not today's list
    assert (got.loc[DAYS[200]:DAYS[243]] == 50.0).all()
    assert (got.loc[CHANGE:] == 100.0).all()
