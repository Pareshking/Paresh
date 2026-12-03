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


def test_c08_024_the_books_yield_is_subtracted_on_the_default_run_only(monkeypatch):
    days = pd.bdate_range("2006-01-02", "2020-12-31")
    dy = pd.Series(1.3, index=days)
    f, _ = _run(monkeypatch, dy, True)
    assert "the lead is about 0.8 points a year smaller than shown" in _note(f)
    f, _ = _run(monkeypatch, dy, False)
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
