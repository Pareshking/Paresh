"""S270: Market's long breadth record reaches the page's session.

On 3 Dec 2026 `data/breadth_history.csv` ended on 2 Dec (the long build at 16:39 UTC ran before NSE's close settles
at 22:30 IST, S262) while the page read 3 Dec's closes, so the chart "Nifty 500 above their 200D EMA" read
"Latest · 2 Dec 2026" and CI's date rule (S164) failed on main and every PR (#776 run 47200210601). The file's
rule (src/core/datasets.py) is that the pages add the sessions since from today's prices; the Dashboard did
(nifty500_breadth), the long chart did not. The first test fails on the code before the fix."""
from __future__ import annotations

import pandas as pd

from src.engine import pit_breadth
from src.ui.views import dashboard_home_view as dhv
from src.ui.views import market_questions_view as mv

DAYS = pd.to_datetime(["2026-12-01", "2026-12-02", "2026-12-03"])
FILE = pd.DataFrame({"above_200": [41.0, 42.0]}, index=DAYS[:2])
PRICES = pd.DataFrame({"A": [1.0, 2.0, 3.0]}, index=DAYS)


def _fake(monkeypatch, calls):
    monkeypatch.setattr(pit_breadth, "load", lambda universe: FILE)

    def spliced(adj_close, as_of):
        calls.append((adj_close.index.max(), as_of))
        return {"above_50": pd.Series(dtype=float),
                "above_200": pd.concat([FILE["above_200"], pd.Series([43.5], index=DAYS[2:])])}

    monkeypatch.setattr(dhv, "nifty500_breadth", spliced)


def test_the_record_adds_the_sessions_after_the_file_from_today_s_prices(monkeypatch):
    calls = []
    _fake(monkeypatch, calls)
    got = mv.long_breadth_share(PRICES, DAYS[2])
    assert got.index[-1] == DAYS[2] and got.iloc[-1] == 43.5
    assert calls == [(DAYS[2], DAYS[2])]


def test_a_file_on_the_session_is_read_as_it_is(monkeypatch):
    calls = []
    _fake(monkeypatch, calls)
    got = mv.long_breadth_share(PRICES, DAYS[1])
    assert list(got) == [41.0, 42.0] and calls == []          # nothing computed when the file is current


def test_prices_after_the_session_are_not_read(monkeypatch):
    calls = []
    _fake(monkeypatch, calls)
    later = pd.concat([PRICES, pd.DataFrame({"A": [4.0]}, index=pd.to_datetime(["2026-12-04"]))])
    mv.long_breadth_share(later, DAYS[2])
    assert calls == [(DAYS[2], DAYS[2])]


def test_no_file_no_chart(monkeypatch):
    monkeypatch.setattr(pit_breadth, "load", lambda universe: None)
    assert mv.long_breadth_share(PRICES, DAYS[2]) is None
