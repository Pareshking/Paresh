"""S264 round 15: the open group 1 and 6 findings off the freeze path (C08-024, C01-003, C07-007, C09-015).

Each test fails on the code before the fix.
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

from tests.test_backtest_page import _fake_run


def _run(monkeypatch, dy: pd.Series, default: bool):
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv

    res, bench = _fake_run()
    idx = res["equity_curve"].index

    class Store:
        close = pd.DataFrame()
        dy = {"nifty_500": None}
        as_of = idx[-1]

    Store.dy = {"nifty_500": dy}
    monkeypatch.setattr(bv, "_store", lambda: Store())
    monkeypatch.setattr(bv.total_return, "over", lambda *a: None)      # the estimate stands in for the measured index
    close = pd.DataFrame({"A": np.ones(len(idx))}, index=idx)
    h = {"key": "nifty_500", "name": "Nifty 500", "close": close, "start": pd.Period("2010-01", "M"),
         "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"), "latest": pd.Period("2013-04", "M"),
         "floor": 0.0, "unlabelled": 0, "priced": 1429, "to_latest": True, "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 40, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": None, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    return bv.gather(res, s, h, bench, default), idx


def _note(f) -> str:
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of

    text = re.sub(r"<[^>]+>", "", html_of(bv.section_lead(f)))
    return text[text.index("Price returns, both sides."):].split("A year, compounded is")[0]


def test_c08_024_the_index_yield_is_the_mean_over_the_runs_months(monkeypatch):
    # 5% a year before the run and after it, 1% during it: the run was given the file's whole mean.
    days = pd.bdate_range("2006-01-02", "2020-12-31")
    _, idx = _run(monkeypatch, pd.Series(1.0, index=days[:1]), True)
    dy = pd.Series(np.where((days >= idx[0]) & (days <= idx[-1]), 1.0, 5.0), index=days)
    f, idx = _run(monkeypatch, dy, True)
    assert f["div_yield"] == 1.0
    assert f["div_yield_from"] == idx[0] and f["div_yield_to"] == idx[-1]


def test_c08_024_the_books_yield_is_subtracted_on_the_run_it_was_measured_on_only(monkeypatch):
    """That run sold by the rules to December 2026. It was the default run until the page opened on the live rules (S329),
    whose own yield nobody has measured."""
    days = pd.bdate_range("2006-01-02", "2020-12-31")
    dy = pd.Series(1.3, index=days)
    f, _ = _run(monkeypatch, dy, False)
    assert f["to_december"] and "the lead is about 0.8 points a year smaller than shown" in _note(f)
    f, _ = _run(monkeypatch, dy, True)
    assert not f["to_december"]
    note = _note(f)
    assert "about 0.8" not in note
    assert "the lead is up to 1.3 points a year smaller than shown" in note
    assert "these rules’ own dividends were not measured" in note


def test_c08_024_a_run_that_ends_early_names_its_last_month(monkeypatch):
    days = pd.bdate_range("2006-01-02", "2020-12-31")
    f, idx = _run(monkeypatch, pd.Series(1.3, index=days), False)
    f["h"]["to_latest"] = False
    assert f"on average from {idx[0]:%b %Y} to {idx[-1]:%b %Y}" in _note(f)
    f["h"]["to_latest"] = True
    assert f"on average since {idx[0]:%b %Y}" in _note(f)


# ── C07-007: one table style, set once ──

def _rules(css: str) -> list[tuple[str, str, str]]:
    """(scope, selector, property) for each declaration; scope is the @media query or ''."""
    out, scope = [], ""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for m in re.finditer(r"(@media[^{]+)\{|([^{}]+)\{([^{}]*)\}|\}", css):
        if m.group(1):
            scope = m.group(1).strip()
        elif m.group(2) is not None:
            for sel in (x.strip() for x in m.group(2).split(",")):
                for decl in m.group(3).split(";"):
                    if ":" in decl:
                        out.append((scope, sel, decl.split(":", 1)[0].strip()))
        else:
            scope = ""
    return out


def test_c07_007_each_property_of_the_table_style_is_set_once():
    from src.ui import theme
    css = theme._saas_css(300).split("<style>", 1)[1].split(theme.WARN_ICON_CSS)[0]
    seen, twice = set(), []
    for key in _rules(css):
        (twice.append(key) if key in seen else seen.add(key))
    assert twice == []


def test_c07_007_the_frame_counts_the_rows_the_stylesheet_draws(monkeypatch):
    from src.ui import theme
    css = theme._saas_css(300)
    td = re.search(r"\.saas-table td \{([^}]*)\}", css).group(1)
    assert f"height: {theme._ROW_PX}px" in td
    heights = []
    monkeypatch.setattr(theme.st, "iframe", lambda html, height: heights.append(height))
    theme.render_saas_table(pd.DataFrame({"Rank": [1, 2, 3, 4], "Symbol": list("ABCD")}))
    assert heights == [4 * theme._ROW_PX + 48 + 10]


def test_c07_007_a_phones_cell_padding_comes_after_the_rule_it_narrows():
    # The 8 px phone padding sat before the 10 px base rule, which won by order: headings stood 2 px off the
    # figures under them on a phone.
    from src.ui import theme
    css = theme._saas_css(300)
    base = css.index(".saas-table td {")
    phone = css.index("@media (max-width: 640px)")
    assert phone > base
    assert ".saas-table td { padding: 0 8px; }" in css[phone:]


# ── C09-015: the book's accounting is the engine's, the page lays it out ──

def test_c09_015_shares_are_sized_on_the_account_at_the_fill():
    from src.engine import book_accounting as ba
    # The curve's last point (30 Nov, after the 2 Nov fill) is ₹11 lakh; at 50/50 the book grew 12.5% since the fill
    # (A +10%, B +15%), so the account at the fill was ₹9,77,778: 4,888 and 2,444 whole shares, not ₹20 lakh's.
    # (Off the integer boundary on purpose: 1.1e6 / 1.1 floors to 4,999 shares, not 5,000; S264 C09-015b, owner.)
    curve = ba.account_curve(pd.Series([1.0e6, 1.1e6], index=pd.to_datetime(["2026-10-30", "2026-11-30"])))
    fill = pd.Timestamp("2026-11-02")
    w = pd.Series([50.0, 50.0])
    shares, basis = ba.size_shares(w, w, pd.Series([90.0, 180.0]), pd.Series([110.0, 230.0]),
                                   pd.Series([1e6, 1e6]), pd.Series([100.0, 200.0]), curve, 2e6, fill)
    assert shares.tolist() == [4888, 2444] and basis.tolist() == [100.0, 200.0]
    # No fill price: sized at entry, on the account before entry.
    shares, basis = ba.size_shares(w, pd.Series([10.0, 5.0]), pd.Series([90.0, 0.0]), pd.Series([110.0, 220.0]),
                                   pd.Series([1e6, 1e6]), pd.Series([np.nan, np.nan]), curve, 2e6, fill)
    assert shares.tolist() == [1111, 0] and basis.tolist() == [90.0, 0.0]


def test_c09_015_the_days_pnl_is_todays_shares_across_the_last_two_sessions():
    from src.engine import book_accounting as ba
    days = pd.to_datetime(["2026-12-01", "2026-12-02"])
    prices = pd.DataFrame({"A": [100.0, 103.0], "B": [50.0, np.nan], "C": [20.0, 21.0]}, index=days)
    entry = pd.to_datetime(pd.Series(["2026-11-02", "2026-11-02", "2026-12-02", "2026-11-02"]))
    d = ba.day_pnl(pd.Series(["A", "B", "C", "D"]), pd.Series([10, 4, 7, 3]), entry, days[-1], prices)
    assert d.loc[0, "Day P&L (₹)"] == 30.0 and d.loc[0, "Day P&L %"] == 3.0
    assert d.loc[1, "Day P&L (₹)"] == 0.0 and d.loc[1, "Previous Value (₹)"] == 200.0   # no close today: carried
    assert d.loc[2, "Day P&L (₹)"] == 0.0 and d.loc[2, "Day P&L %"] == 0.0             # bought at today's close
    assert d.loc[2, "Previous Value (₹)"] == 140.0
    assert d.loc[3].isna().all()                                                       # no prices at all
    one = ba.day_pnl(pd.Series(["A"]), pd.Series([10]), entry[:1], days[-1], prices.iloc[-1:])
    assert one.isna().all().all()


def test_c09_015_the_tracker_draws_its_figures_from_the_engine():
    import inspect

    from src.ui.views import portfolio_view as pv
    src = inspect.getsource(pv.build_portfolio_tracker)
    for call in ("ba.size_shares(", "ba.valuation(", "ba.account_weights(", "ba.day_pnl("):
        assert call in src
    assert ".apply(lambda" not in src and "np.floor" not in src
