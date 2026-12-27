"""S342: what the Backtest redesign adds. The trade histogram counts every closed trade once, a named low is on its line, the
12-month lead's range and ends are the series' own, and every section of the page before it is still on it."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest

from src.engine import backtest_page as bp
from src.ui.views import backtest_rules_view as rv
from src.ui.views import backtest_view as bv
from src.ui.views.dashboard_home_view import html_of
from tests.test_backtest_page import _universe_page, charts_of


def _closed(returns, status=None):
    return pd.DataFrame({"Return %": returns, "Status": status or ["Closed"] * len(returns)})


def test_the_trade_histogram_counts_every_closed_trade_once():
    h = bp.trade_histogram(_closed([-0.12, -0.05, 0.0, 0.049, 0.05, 1.99, 2.0, 7.5, np.nan, 0.3], ["Closed"] * 9 + ["Open"]))
    assert (h["lo"], h["hi"], h["step"]) == (-15.0, 200.0, 5.0)
    assert h["total"] == sum(h["counts"]) == 8 and h["past"] == h["counts"][-1] == 2      # 200% and 750%: one bar
    assert h["counts"][0] == 1 and h["counts"][2] == 1 and h["counts"][3] == 2 and h["counts"][4] == 1


@pytest.mark.parametrize("trades", [None, pd.DataFrame(), _closed([0.1], ["Open"]), _closed([np.nan])])
def test_no_closed_trade_draws_no_histogram(trades):
    assert bp.trade_histogram(trades) is None


def test_a_named_low_between_two_fridays_is_on_the_line():
    days = pd.bdate_range("2020-01-01", periods=60)
    curve = pd.Series(100.0, index=days)
    low = next(d for d in days[20:] if d.weekday() == 1)
    curve[low] = 70.0
    assert f"{low:%Y-%m-%d}" not in bp.weekly_chart(curve, {})["dates"]
    drawn = bp.weekly_chart(curve, {}, also=[low, pd.Timestamp("2031-01-01")])
    assert drawn["dates"] == sorted(drawn["dates"]) and drawn["dd"]["rule"][drawn["dates"].index(f"{low:%Y-%m-%d}")] == -30.0


def test_the_lead_line_shades_and_names_its_own_range():
    idx = pd.date_range("2015-01-31", periods=60, freq="ME")
    lead = pd.Series(np.linspace(-0.10, 0.30, 60), index=idx)
    parts = rv.lead_line(pd.DataFrame({"rule": lead + 0.1, "index": 0.1}, index=idx), "Nifty 500")
    text = re.sub(r"<[^>]+>", "", html_of(parts))
    assert "Its lead over the Nifty 500 in those 12 months" in text
    assert "Now +30.0 pts, above its usual range of 0.0 pts to +20.0 pts, the middle half of 60 readings." in text
    chart, = charts_of(parts)
    assert chart.spec["range"] == {"default": "all", "why": "record"} and len(chart.spec["dates"]) == 60
    assert rv.lead_line(pd.DataFrame({"rule": [0.1], "index": [0.1]}, index=idx[:1]), "Nifty 500") == []


def test_no_section_of_the_page_before_is_gone(monkeypatch):
    """The ten sections' anchors, and one figure name of each, on the seven-section page."""
    f, _text, _u, _b = _universe_page(monkeypatch, "nifty_smallcap_250", "Nifty Smallcap 250", "2009-01-01")
    markup = html_of(bv.page_parts(f))
    ids = re.findall(r'id="s-(\w+)"', markup)
    assert len(ids) == len(set(ids)) and set(ids) >= {"top", "lead", "falls", "years", "depends", "trust", "trades", "rolling", "days", "compare"}
    text = re.sub(r"<[^>]+>", " ", markup)
    for name in ("Total return", "A year before costs", "Volatility", "Sharpe", "Sortino", "Turnover, one way", "Below its peak now", "Days below its peak",
                 "Recovered", "Deepest drawdowns", "Month by month", "Survivorship", "Look-ahead", "Trades closed", "Won", "Median holding", "Median trade",
                 "Gains over losses", "Average win", "Average loss", "Best trade", "Worst trade", "Data to"):
        assert name.lower() in text.lower(), name
    assert not re.search(r"\(owner, |metrics\.drawdown|Rs \d", text)      # no reference to our own notes or code on the page
