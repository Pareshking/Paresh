"""S264 C04-005: how a return "a year" is worked out (owner, 11 Dec 2026: "Months, as now").

No method changes. Every rate a year a page shows counts calendar days (365.25 to a year) and appears only once
more than a year has passed: the Portfolio page's "A year, since start" (portfolio_report.periods) and the
Backtest's (metrics.a_year_rate). The record's own month count (track_record.summary_stats, 12/n) is read by no
page. The Guide names the method the pages use.
"""
from __future__ import annotations

import html as _html
import re

import pandas as pd
import pytest

from src.core.config import DAYS_PER_YEAR
from src.engine import metrics, portfolio_report
from src.ui.views import guide_view as gv


def _text(s: str) -> str:
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def test_the_guide_says_how_a_year_is_worked_out():
    body = gv._body()
    assert "<dt>How is a return \"a year\" worked out?</dt>" in body
    assert f"(1 + return)<sup>{float(DAYS_PER_YEAR):g} ÷ days</sup> − 1" in body
    text = _text(body)
    assert ("show it only once more than a year has passed, so a return over a few months is never scaled up to a "
            "year.") in text
    assert "Portfolio page's \"A year\" row and the Backtest's rate a year" in text


def _book(start: str, days: int, total: float) -> pd.Series:
    idx = pd.DatetimeIndex([pd.Timestamp(start), pd.Timestamp(start) + pd.Timedelta(days=days)])
    return pd.Series([100.0, 100.0 * (1 + total)], index=idx)


def _a_year_row(book: pd.Series):
    rows = portfolio_report.periods(book, book, book, book.index[-1])
    return next((r for r in rows if r[0] == "A year, since start"), None)


@pytest.mark.parametrize("days", [364, 365])
def test_no_rate_a_year_until_more_than_a_year_on_both_pages(days):
    """A record begun 1 Jan 2026 (the 750's fill) shows no rate on 1 Jan 2027: 365 days is under 365.25."""
    book = _book("2026-01-01", days, 0.20)
    assert _a_year_row(book) is None
    assert pd.isna(metrics.a_year_rate(0.20, metrics.calendar_years(book.index[0], book.index[-1])))


def test_both_pages_give_the_same_rate_by_calendar_days():
    """Mon 4 Jan 2027, 368 days after the fill: 20.0% since start reads about 19.84% a year on both pages."""
    book = _book("2026-01-01", 368, 0.20)
    row = _a_year_row(book)
    want = (1.20 ** (DAYS_PER_YEAR / 368) - 1) * 100
    assert row is not None and row[1] == pytest.approx(want, abs=1e-9)
    years = metrics.calendar_years(book.index[0], book.index[-1])
    assert metrics.a_year_rate(0.20, years) * 100 == pytest.approx(want, abs=1e-9)
    assert want == pytest.approx(19.84, abs=0.01)
