"""The last look at the new pages before their opening (2 January 2027): each find a reader could see, on a few numbers checked by hand."""
from __future__ import annotations

from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.pages import STATIC
from src.newlook.lib import shares, stock_past, stock_words

WEEKS = ["2026-09-25", "2026-10-01", "2026-10-09", "2026-10-16"]
LIST = {"2026-08-31": ["OLD"], "2026-09-30": ["OLD", "NEW"]}


@pytest.fixture
def y(monkeypatch):
    """A list that OLD was on from its first day and that NEW joined on 30 September."""
    monkeypatch.setattr("src.engine.systems.membership_for", lambda system: LIST if system == "nano" else pytest.fail(system))
    monkeypatch.setattr("src.engine.membership.members_on", lambda history, day, canonical: [v for d, v in history.items() if pd.Timestamp(d) <= day][-1])
    return NS(system="nano")


@pytest.mark.parametrize("code, row, begun, said", [
    ("OLD", [12, 11, -3, 14], None, " We have this group only since September."),
    ("NEW", [-1, 9, 8, 7], ["joined", "2026-09-30"], " It is in this group only since September."),
    ("NEW", [-1, -2, 8, 7], ["joined", "2026-09-30"], " It is in this group only since September."),
    ("OLD", [-2, -2, 8, 7], ["young", "2026-10-09"], " It has enough prices for a place only since October."),
])
def test_a_share_that_came_later_does_not_make_its_group_younger(y, code, row, begun, said):
    """Three shares of one group said "We have this group only since" December, October and September."""
    got = stock_past.since({"days": WEEKS, "place": {code: row}}, code, y)
    assert got == begun and stock_words._counted_since(got, WEEKS[0]) == said


def test_a_share_without_a_row_says_nothing_of_itself(y):
    assert stock_past.since({"days": WEEKS, "place": {}}, "OLD", y) is None and stock_past.since({"days": [], "place": {}}, "OLD", y) is None


def test_a_day_without_a_close_is_no_day_on_which_the_price_stood_still():
    """UEL: 2.3% on the Screener, 2.8% on its own page."""
    days = pd.bdate_range("2026-01-01", periods=240)
    full = pd.Series(100 * np.cumprod(np.where(np.arange(240) % 2, 1.03, 1 / 1.03)), index=days)
    gaps = full.copy()
    gaps.iloc[5::3] = np.nan
    got = shares.ordinary_day(pd.DataFrame({"FULL": full, "GAPS": gaps}))
    own = gaps.dropna().pct_change().abs().median() * 100
    assert got["FULL"] == pytest.approx(full.pct_change().abs().median() * 100) and got["GAPS"] == pytest.approx(own) and own > 1


def page(name: str) -> str:
    return (STATIC / "pages" / name / "page.js").read_text(encoding="utf-8")


def test_the_words_a_reader_stumbled_over():
    assert "this describes, it does not predict." in page("market") and "this</span>" not in page("market")
    assert "'level with it'" in page("watchlist") and "?'at':" not in page("watchlist")
    assert "it is in this group only since " in page("stock") and "D().begun" in page("stock") and "D().since" not in page("stock")
