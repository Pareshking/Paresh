"""The Backtest page (S174, mock-up v1 approved 21 Nov 2026; docs/BACKTEST_REQUIREMENTS.md)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import backtest_page as bp
from src.engine.metrics import max_drawdown
from tests._synthetic import index_walk, walk

ROOT = Path(__file__).resolve().parents[1]
VIEW = ROOT / "src" / "ui" / "views" / "backtest_view.py"


def _curve(values, start="2020-01-01", freq="B"):
    idx = pd.date_range(start, periods=len(values), freq=freq)
    return pd.Series(values, index=idx, dtype=float)


# ── "A year" is calendar time (decision D) ────────────────────────────────────

def test_a_year_compounds_over_calendar_days():
    idx = pd.DatetimeIndex(["2020-01-01", "2022-01-01"])
    c = pd.Series([100.0, 121.0], index=idx)
    assert bp.a_year(c) == pytest.approx(1.21 ** (365.25 / 731) - 1)
    assert bp.a_year(c.iloc[:1]) is None
    assert bp.a_year(pd.Series([100.0, 110.0], index=pd.DatetimeIndex(["2020-01-01", "2020-07-01"]))) is None


def test_the_engine_annualises_over_calendar_time_too():
    from src.engine.backtester import run_backtest

    px = walk(900, 30, 3, start="2018-01-01", drift=0.0004, vol=0.015)
    bench = px.mean(axis=1)
    res = run_backtest("calendar_year_test", px, top_n=10, _benchmark_close=bench, backtest_months=24,
                       stateful_history=True)
    eq, st = res["equity_curve"], res["stats"]
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    assert st["window_years"] == pytest.approx(years)
    assert st["ann_return"] == pytest.approx((1 + st["total_return"]) ** (1 / years) - 1)
    assert st["ann_return"] == pytest.approx(bp.a_year(eq))


# ── Falls go through metrics.drawdown ─────────────────────────────────────────

def test_falls_are_separate_and_dated():
    c = _curve([100, 110, 99, 105, 111, 120, 90, 96, 100])
    f = bp.falls(c, 3)
    assert f[0].depth == pytest.approx(90 / 120 - 1) and f[0].recovered is None
    assert f[0].peak == c.index[5] and f[0].low == c.index[6]
    assert f[1].depth == pytest.approx(99 / 110 - 1) and f[1].recovered == c.index[4]
    assert f[0].depth == pytest.approx(max_drawdown(c))
    assert bp.below_peak_now(c) == pytest.approx(100 / 120 - 1)


def test_no_drawdown_formula_is_written_out_on_the_page():
    """A ban on writing the formula anywhere in the two files, so it stays a scan of their source; the falls'
    figures themselves are checked against metrics.max_drawdown above."""
    for path in (VIEW, ROOT / "src" / "engine" / "backtest_page.py"):
        assert "cummax" not in path.read_text(encoding="utf-8")


# ── The year table and the windows ────────────────────────────────────────────

def test_years_start_at_the_first_fill_and_an_index_at_its_first_whole_year():
    idx = pd.bdate_range("2020-03-02", "2022-06-30")
    c = pd.Series(np.linspace(100, 150, len(idx)), index=idx)
    late = pd.Series(np.linspace(50, 60, len(idx)), index=idx)
    yt = bp.years_table(c, {"late": late}, {"late": 2021})
    first = yt.iloc[0]
    assert first["year"] == 2020 and first["first_month"] == 3 and first["months"] == 10
    assert np.isnan(first["late"]) and np.isfinite(yt.iloc[1]["late"])
    assert yt.iloc[-1]["last_month"] == 6
    assert (1 + yt["rule"]).prod() == pytest.approx(150 / 100)


def test_summary_counts_calendar_months_against_the_benchmark():
    idx = pd.bdate_range("2020-01-01", "2021-12-31")
    c = pd.Series(np.linspace(100, 130, len(idx)), index=idx)
    b = pd.Series(np.linspace(100, 110, len(idx)), index=idx)
    s = bp.summary(c, b)
    assert s.months == 24 and s.ahead == 24 and s.up == 24
    assert s.lead == pytest.approx(s.a_year - s.bench_a_year)


def test_a_fill_on_the_last_session_of_a_month_is_not_a_month_of_its_own():
    """S264 C04-021: the default run fills on 31 Dec 2009, the month's last session. Before the fix the page counted
    Dec 2009 as a month at 0.0% (204 months, not 203) and showed a one-day "2009" year at 0.0%."""
    idx = pd.DatetimeIndex([pd.Timestamp("2009-12-31")]).append(pd.bdate_range("2010-01-01", "2011-12-31"))
    c = pd.Series(np.linspace(100, 130, len(idx)), index=idx)
    b = pd.Series(np.linspace(100, 110, len(idx)), index=idx)
    m = bp.months(c, b)
    assert m.index[0] == pd.Timestamp("2010-01-31") and len(m) == 24
    assert m["rule"].iloc[0] == pytest.approx(c.loc["2010-01"].iloc[-1] / 100 - 1)   # January from the fill
    s = bp.summary(c, b)
    assert s.months == 24 and s.up == 24 and s.ahead == 24
    yt = bp.years_table(c, {"b": b})
    assert list(yt["year"]) == [2010, 2011] and yt.iloc[0]["first_month"] == 1 and yt.iloc[0]["months"] == 12
    assert (1 + yt["rule"]).prod() == pytest.approx(130 / 100)
    assert yt.iloc[0]["b"] == pytest.approx(b[b.index.year == 2010].iloc[-1] / 100 - 1)   # the index from the fill too
    # a fill mid-month still counts its own month, from the fill
    mid = c[c.index >= pd.Timestamp("2010-01-15")]
    assert bp.months(mid, b).index[0] == pd.Timestamp("2010-01-31")
    assert list(bp.years_table(mid, {})["year"]) == [2010, 2011]


def test_trade_stats_weight_each_trade_by_its_size():
    ct = pd.DataFrame({"Status": ["Closed", "Closed", "Open"], "Return %": [0.10, -0.05, 0.2],
                       "Entry Weight %": [5.0, 10.0, 5.0], "Holding (Days)": [30, 60, 10]})
    t = bp.trade_stats(ct)
    assert t["closed"] == 2 and t["open"] == 1 and t["won"] == 0.5
    assert t["profit_factor"] == pytest.approx(0.5 / 0.5)
    assert bp.trade_stats(ct.iloc[:1])["profit_factor"] is None      # no loss: no ratio, not thousands


def test_short_books_are_counted_as_too_few_stocks_not_caps():
    m = pd.DataFrame({"Period Start": pd.to_datetime(["2020-03-02", "2020-04-01"]), "Holdings": [20, 10]})
    assert bp.short_books(m, 20) == [(pd.Timestamp("2020-04-01"), 10)]


# ── The page ──────────────────────────────────────────────────────────────────

_BANNED = ("Largest fall", "largest fall", "Annualised", '"Alpha', "Alpha vs", "CAGR", "Strategy Net", "Ahead of the index",
           "Worst fall", "Calmar", "Live system", "Personal closes", "Recommendation: 30", "@st.fragment",
           "render_data_quality_footer", "Zero Look-Ahead")


def test_one_name_one_unit_on_the_page():
    """S173: the names the page used to mix are gone from its source; glossary 8 (owner, 23 Nov 2026): "Max drawdown",
    not "largest fall". A ban covers every branch of the page and two entries are code (a fragment, the old footer),
    so it stays a scan of the source; the rendered pages are checked for the words too (the markers tests). The names
    the page uses instead are read from the rendered page (S264 T01-014), not from the source."""
    src = VIEW.read_text(encoding="utf-8")
    for banned in _BANNED:
        assert banned not in src, banned


def test_rebalance_line_reasons_in_plain_words():
    from src.ui.views.backtest_view import _reason

    assert _reason("New Momentum Leader (Rank #12)") == "Rank 12, new"
    assert _reason("Buffer Zone Retention (Rank #31)") == "Rank 31, kept"
    assert _reason("Trend Breakdown") == "Trend Breakdown"


def _fake_run(n=900):
    idx = pd.bdate_range("2010-01-04", periods=n)
    rng = np.random.default_rng(5)          # one generator: the benchmark draws after the book
    eq = index_walk(idx, rng, drift=0.0006, vol=0.012, level=1.0)
    eq.iloc[0] = 1.0
    bench = index_walk(idx, rng, drift=0.0003, vol=0.01, level=5000)
    monthly = pd.DataFrame({"Period Start": idx[::21], "Holdings": [20] * len(idx[::21])})
    monthly.loc[3, "Holdings"] = 10
    trades = pd.DataFrame({"Status": ["Closed"] * 3, "Symbol": ["A", "B", "C"], "Return %": [0.1, -0.02, 0.05],
                           "Entry Weight %": [5.0, 5.0, 5.0], "Holding (Days)": [30, 40, 50],
                           "Exit Date": [f"{idx[100]:%d %b %Y}"] * 3})
    res = {"equity_curve": eq, "stats": {"pit_periods": 40, "current_universe_periods": 0, "cagr_gross": 0.2,
                                         "volatility": 0.19, "sharpe": 0.7, "sharpe_stderr_iid": 0.2, "sortino": 0.9,
                                         "avg_turnover": 36.0},
           "monthly": monthly, "closed_trades": trades, "live_meta": {}}
    return res, bench


def charts_of(parts) -> list:
    """The charts in a list of parts, those inside two columns included."""
    out = []
    for p in parts:
        out += charts_of(p.left + p.right) if hasattr(p, "ratio") else [p] if hasattr(p, "kind") else []
    return out


def test_the_page_parts_carry_the_requirements_markers(monkeypatch):
    # The page opens on the live rules from the January 2027 book: keep 90, sell below the 200D EMA (S329; it was 40 and 50).
    from src.engine.backtest_page import DEFAULT_CONFIG as cfg
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of

    monkeypatch.setattr(bv, "_store", lambda: None)
    res, bench = _fake_run()
    close = pd.DataFrame({"A": np.ones(900)}, index=res["equity_curve"].index)
    h = {"key": "nifty_500", "name": "Nifty 500", "close": close, "start": pd.Period("2010-01", "M"),
         "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"), "latest": pd.Period("2013-04", "M"),
         "floor": 0.0, "unlabelled": 0, "priced": 1429, "to_latest": True, "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 90, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": 200, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    assert bv.is_default(s, h, cfg["stock_cap"], cfg["sector_cap"])
    f = bv.gather(res, s, h, bench, True)
    # Inline spans (the headline's verdict colour, S219 2) join their text; other tags break it.
    text = re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", "", html_of(bv.page_parts(f))))
    for marker in ("Backtest", "for the Nifty 500, before tax", "Price returns on both sides", "What was tested",
                   "A year, compounded", "Lead over the Nifty 500", "Months ahead of the Nifty 500",
                   "points a year", "calendar time",
                   "Why the Nifty 500 and not Nifty Total Market", "Below its peak", "Show the table",
                   "Below its peak now", "Max DD", "Days below its peak", "Back at the peak",
                   "Month by month", "Survivorship", "Look-ahead", "Not checked", "Rules chosen after looking",
                   "only 10 stocks passed the rules", "Trades closed", "Median trade", "Portfolio", "Data to", "prices to"):
        assert marker.lower() in text.lower(), marker
    for banned in _BANNED:
        assert banned.strip('"') not in text, banned
    # The growth chart beside the answer, the falls chart in section 2, the years, then the rolling pair beside them (S342).
    charts = charts_of(bv.page_parts(f))
    assert [p.kind for p in charts[:5]] == ["btgrowth", "btgrowth", "trows", "lines", "lines"]
    assert [p.spec["pane"] for p in charts[:2]] == ["growth", "falls"]
    assert "the two halves differ" in text.lower() or "in both halves" in text.lower()


def test_the_stored_reference_is_one_whole_run():
    """The committed file, whichever rules it was made with: the page shows it only when they are the default run's
    (tests/test_s329_backtest_default.py)."""
    ref = json.loads((ROOT / "data" / "backtest_reference.json").read_text(encoding="utf-8"))
    assert set(ref["rows"]) >= {"as_tested", "monthly_reset", "cost_60", "cost_100", "nifty_500"}
    assert ref["after_tax"]["replay_gap_pts"] <= 0.5
    assert ref["rows"]["cost_100"] < ref["rows"]["cost_60"] < ref["rows"]["as_tested"]
    assert ref["after_tax"]["rule"] < ref["rows"]["as_tested"]


# ── A universe's own index as the headline benchmark (owner, 28 Nov 2026) ──

def _universe_page(monkeypatch, key, name, index_from):
    from src.engine import backtest_page as bp
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of

    res, bench = _fake_run()
    idx = res["equity_curve"].index
    ikey = bp.UNIVERSE_INDEX[key][0]
    u = index_walk(idx, 9, drift=0.0008, vol=0.011, level=9000)
    u = u[u.index >= pd.Timestamp(index_from)]

    class Store:
        close = pd.DataFrame({ikey: u})
        dy = {ikey: pd.Series(0.6, index=u.index[::21]), "nifty_500": pd.Series(1.2, index=idx[::21])}
        as_of = idx[-1]

    monkeypatch.setattr(bv, "_store", lambda: Store())
    close = pd.DataFrame({"A": np.ones(len(idx))}, index=idx)
    h = {"key": key, "name": name, "close": close, "start": pd.Period("2010-01", "M"),
         "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"), "latest": pd.Period("2013-04", "M"),
         "floor": 0.0, "unlabelled": 0, "priced": 700, "to_latest": True, "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 40, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": None, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    f = bv.gather(res, s, h, bench, False)
    text = re.sub(r"<[^>]+>", " ", re.sub(r"</?span[^>]*>", "", html_of(bv.page_parts(f))))
    return f, text, u, bench


def test_a_universe_run_is_measured_against_its_own_index_with_the_nifty_500_beside(monkeypatch):
    from src.engine import backtest_page as bp

    f, text, u, bench = _universe_page(monkeypatch, "nifty_smallcap_250", "Nifty Smallcap 250", "2009-01-01")
    assert f["bm_col"] == "uidx" and f["bm_name"] == "Nifty Smallcap 250"
    for marker in ("for the Nifty Smallcap 250", "Lead over the Nifty Smallcap 250", "Ahead of the Nifty Smallcap 250",
                   "Why the Nifty Smallcap 250", "Months ahead of the Nifty Smallcap 250", "The Nifty 500 is the second line",
                   "Nifty 500"):
        assert marker.lower() in text.lower(), marker
    assert "Lead over the Nifty 500" not in text
    for banned in _BANNED:
        assert banned.strip('"') not in text, banned
    # The figures are the universe index's, not the Nifty 500's.
    eq = f["summary"]
    want = bp.summary(pd.Series(_fake_run()[0]["equity_curve"]), u)
    assert eq.bench_a_year == want.bench_a_year and eq.lead == want.lead
    assert f["summary_n500"].bench_a_year == bp.summary(pd.Series(_fake_run()[0]["equity_curve"]), bench).bench_a_year
    names = [x["name"] for x in _chart_spec(f)["series"]]
    assert names == ["This rule", "Nifty Smallcap 250", "Nifty 500"]
    assert f["bm_risk"] is not None and all(np.isfinite(v) for v in f["bm_risk"])


def test_an_index_that_starts_after_the_run_leaves_the_nifty_500_as_the_headline_and_says_why(monkeypatch):
    f, text, _u, _b = _universe_page(monkeypatch, "nifty_100", "Nifty 100", "2012-02-21")
    assert f["bm_col"] == "n500" and f["bm_late"] == pd.Timestamp("2012-02-21")
    assert "for the Nifty 500" in text and "Lead over the Nifty 500" in text
    assert "Nifty 100’s closes in NSE’s file start on" in text


def _chart_spec(f):
    from src.ui.views import backtest_view as bv
    part = next(p for p in charts_of(bv.head(f)) if p.kind == "btgrowth")
    return part.spec


def test_a_short_book_is_dated_by_its_book_month_under_either_fill_rule():
    """S245: the April 2020 book was bought on 1 Apr (old rule) or 31 Mar (new); both read April 2020."""
    for start in ("2020-04-01", "2020-03-31"):
        m = pd.DataFrame({"Period Start": pd.to_datetime([start]), "Holdings": [7]})
        assert bp.short_books(m, 20) == [(pd.Timestamp("2020-04-01"), 7)]
