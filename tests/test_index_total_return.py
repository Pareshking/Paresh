"""The index with dividends on the Backtest (owner, 27 Dec 2026: "add the index with dividends")."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest

from scripts import sync_index_total_return as sync
from src.engine import backtest_page as bp
from src.loaders import index_total_return as tr
from src.ui.views import backtest_view as bv
from src.ui.views.dashboard_home_view import html_of
from tests.test_backtest_page import _chart_spec, _fake_run, _universe_page
from tests.test_s329_backtest_default import _h
from tests.test_s329_backtest_rules import SETTINGS


def test_the_committed_file_covers_every_session_and_every_universe():
    f = tr.read()
    price = pd.read_csv(tr.FILE.parents[2] / "benchmarks.csv", parse_dates=["date"]).set_index("date")
    # the two are written by different jobs, so only the days up to the older one's last are compared
    assert not price.index[price.index <= f.index[-1]].difference(f.index).size
    assert set(bp.UNIVERSE_INDEX) | {"nifty_500"} == set(tr.INDICES)
    sync.check(f, price)
    # NSE's own history page, read 27 Dec 2026
    assert f.at[pd.Timestamp("2026-12-24"), "nifty_500"] == 38102.76 and f.at[pd.Timestamp("2005-01-03"), "nifty_500"] == 2282.29


def test_it_gains_on_the_price_index_by_the_dividends():
    f, price = tr.read(), pd.read_csv(tr.FILE.parents[2] / "benchmarks.csv", parse_dates=["date"]).set_index("date")
    a, b = pd.Timestamp("2009-12-31"), pd.Timestamp("2026-11-30")
    y = (b - a).days / 365.25
    with_, without = ((s[b] / s[a]) ** (1 / y) - 1 for s in (f.nifty_500, price.nifty500))
    assert 100 * (with_ - without) == pytest.approx(1.25, abs=.15)     # NSE's own yield: 1.25% a year since Feb 2012


def test_a_series_that_does_not_cover_the_run_is_not_shown(monkeypatch):
    days = pd.bdate_range("2010-01-01", "2020-12-31")
    monkeypatch.setattr(tr, "read", lambda: pd.DataFrame({"nifty_500": 100.}, index=days))
    assert tr.over("nifty_500", days[5], days[-1] + pd.Timedelta(days=5)) is not None
    assert tr.over("nifty_500", days[5], days[-1] + pd.Timedelta(days=30)) is None
    assert tr.over("nifty_500", days[0] - pd.Timedelta(days=9), days[-1]) is None


def test_a_day_already_held_is_never_rewritten():
    held = pd.DataFrame({"nifty_500": [100., 101.]}, index=pd.to_datetime(["2026-12-23", "2026-12-24"]))
    new = pd.DataFrame({"nifty_500": [101., 102.]}, index=pd.to_datetime(["2026-12-24", "2026-12-28"]))
    assert sync.merged(held, new).nifty_500.tolist() == [100, 101, 102]
    with pytest.raises(ValueError, match="2026-12-24"):
        sync.merged(held, new * 1.01)


def test_a_level_that_leaves_the_price_index_is_refused():
    days = pd.bdate_range("2026-12-01", periods=5)
    price = pd.DataFrame({"nifty500": 100., "nifty50": 100.}, index=days)
    level = pd.DataFrame({"nifty_500": 200., "nifty_50": 200.}, index=days)
    sync.check(level, price)
    level.iloc[3, 0] = 210.
    with pytest.raises(ValueError, match="nifty_500"):
        sync.check(level, price)


def _text(f):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html_of(bv.section_lead(f))))


def test_the_page_shows_the_measured_lead_beside_the_price_one(monkeypatch):
    res, bench = _fake_run()
    with_ = bench * np.linspace(1, 1.2, len(bench))
    monkeypatch.setattr(bv.total_return, "over", lambda key, *a: with_ if key == "nifty_500" else None)
    monkeypatch.setattr(bv, "_store", lambda: None)
    f = bv.gather(res, dict(SETTINGS), _h(close=pd.DataFrame({"A": np.ones(len(bench))}, index=bench.index)), bench, True)
    sm, t = f["summary"], f["summary_tri"]
    assert t.a_year == sm.a_year and t.bench_a_year > sm.bench_a_year and t.lead < sm.lead
    text = _text(f)
    assert "With every dividend put back in" in text and "Nifty 500 with dividends" in text
    assert [x["name"] for x in _chart_spec(f)["series"]] == ["This rule", "Nifty 500", "Nifty 500 with dividends"]


def test_another_universe_is_shown_with_its_own_index_with_dividends(monkeypatch):
    monkeypatch.setattr(bv.total_return, "over", lambda key, first, last: pd.Series(
        np.linspace(100, 300, 900), index=pd.bdate_range("2010-01-04", periods=900)) if key == "nifty_smallcap_250" else None)
    f, text, _u, _b = _universe_page(monkeypatch, "nifty_smallcap_250", "Nifty Smallcap 250", "2010-01-01")
    assert f["summary_tri"] is not None and "Nifty Smallcap 250 with dividends" in text
    assert len(_chart_spec(f)["series"]) == 3          # a fourth line would not be read
