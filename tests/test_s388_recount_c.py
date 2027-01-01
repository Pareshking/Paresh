"""The second count of the new pages (1 January 2027, task 6, second half): the figures that were not the site's own rule."""
import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import market_figures as mf
from src.newlook.lib import share_past as sp


def _a_year() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """300 weekdays. OLD_TOP closed at 130 more than a year before the last day but within its last 252 sessions (holidays make it so);
    LISTED has 150 closes and stands 30% below its first; NEW has 100."""
    d = pd.bdate_range(end="2026-12-31", periods=330)
    d = d.delete(np.arange(100, 130))                                   # 30 days on which the market was shut
    px = pd.DataFrame({"FLAT": 100.0, "OLD_TOP": 100.0, "LISTED": np.nan, "NEW": np.nan}, index=d)
    top = d[d < pd.Timestamp("2025-12-31")][-3]
    px.loc[top, "OLD_TOP"] = 130.0
    px.iloc[-150:, 2], px.iloc[-100:, 3] = 70.0, 60.0
    px.iloc[-150, 2], px.iloc[-100, 3] = 100.0, 100.0
    assert (d > top).sum() < 252
    return px, pd.DataFrame(True, index=d[-20:], columns=px.columns), pd.Series(100.0, index=d)


def test_the_dashboard_takes_the_one_year_high_by_the_sites_rule():
    """A year is the last 365 days, never 252 rows, and a high counts from 126 closes (docs/DATA_CORRECTNESS.md, section 4)."""
    px, members, index = _a_year()
    got = mf.below_highs(px, members, index)["values"]
    assert got["measured"] == 3 and got["of"] == 4                       # LISTED is counted, NEW is not yet
    assert got["down_20_or_more"] == 1                                   # LISTED; OLD_TOP's 130 is more than a year old


def test_the_market_page_reads_the_same_high():
    px, members, index = _a_year()
    day = sp.gap_by_day(px, members, index)
    assert float(day["middle"].iloc[-1]) == pytest.approx(-mf.below_highs(px, members, index)["values"]["middle"], abs=.01) == 0


def test_a_list_is_counted_from_its_own_trades_and_not_from_the_older_file(monkeypatch):
    """data/book_exposure.csv holds January 2026 for a list with one other name (Micro 10); the page's own list has 15."""
    from src.engine import book_exposure as bx
    from src.engine import model_record
    from src.newlook.figures import portfolio

    def rows(**dates):
        return pd.DataFrame([{"date": pd.Timestamp(d.replace("_", "-")[1:]), "kind": "size", "name": "Micro", "weight": w} for d, w in dates.items()])
    monkeypatch.setattr(bx, "load", lambda: rows(d2025_12_01=5.0, d2026_01_01=10.0))
    monkeypatch.setattr(bx, "exposure", lambda *a, **k: rows(d2026_01_01=15.0, d2026_02_01=20.0))
    monkeypatch.setattr(model_record, "record_cap", lambda symbols, system: ({}, None))

    class Y:
        record, system = {"tradebook": pd.DataFrame({"Symbol": ["ANURAS"]})}, None

        class series:
            prices = pd.DataFrame(index=pd.bdate_range("2025-12-01", "2026-02-02"))
    got = portfolio.exposures(Y, {}).set_index("date")["weight"].to_dict()
    assert got == {pd.Timestamp("2025-12-01"): 5.0, pd.Timestamp("2026-01-01"): 15.0, pd.Timestamp("2026-02-01"): 20.0}
