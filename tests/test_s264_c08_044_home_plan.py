"""S264 C08-044: the Dashboard's inputs are read by `gather` into a `HomePlan` that draws nothing, and the
page is laid out from the plan alone (`page_parts`), as Actions' `gather` -> `Plan`."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "src/ui/views/dashboard_home_view.py"
# Every way a module draws: gather must reach none of them.
DRAWS = ("html", "markdown", "write", "caption", "spinner", "columns", "container", "empty", "expander",
         "plotly_chart", "vega_lite_chart", "altair_chart", "dataframe", "table", "metric", "info", "warning", "error")


def _drawing_raises(monkeypatch):
    import streamlit as st

    def draw(*_a, **_k):
        raise AssertionError("gather drew on the page")
    for name in DRAWS:
        monkeypatch.setattr(st, name, draw)


def _stub_book(monkeypatch, book):
    """The book, its record and its plan, as the Actions tests stub them (test_s264_figures_agree)."""
    import src.engine.track_record as tr
    import src.ui.book_series as bs
    import src.ui.canonical_book as cb
    import src.ui.model_plan as mp
    import src.ui.views.portfolio_view as pv
    from src.engine.actions import plan_rebalance

    monkeypatch.setattr(cb, "current_book", lambda *a, **k: (book, {}))
    monkeypatch.setattr(mp, "model_plan", lambda book, record, rank_df, *a: plan_rebalance(
        rank_df, book["Symbol"].tolist(), top_n=2, buffer_n=4))
    monkeypatch.setattr(tr, "load_ledger", lambda *a, **k: {})
    monkeypatch.setattr(bs, "book_series", lambda *a, **k: None)
    monkeypatch.setattr(pv, "build_portfolio_history", lambda *a, **k: {"strategy_mtd": 0.012,
                                                                         "strategy_total_return": 0.034})
    # Breadth's years from NSE's long file: the ranking frame itself here, no download.
    from src.ui import daily_history
    monkeypatch.setattr(daily_history, "frame", lambda prices: prices)


def _inputs():
    days = pd.bdate_range(end="2026-11-20", periods=320)
    syms = [f"S{i}" for i in range(1, 13)]
    rng = np.random.default_rng(44)
    prices = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.015, (len(days), len(syms))), axis=0)),
                          index=days, columns=syms)
    rank_df = pd.DataFrame({"Rank": range(1, len(syms) + 1), "Symbol": syms, "Above 50 EMA": True,
                            "Near 52W High": True, "% 50 EMA": 4.0, "% High": -3.0, "Industry": "Capital Goods"})
    book = pd.DataFrame({"Symbol": ["S2", "S5"], "Return %": 0.0, "Entry Date": "2026-11-02", "Weight %": 50.0})
    return rank_df, prices, book


def test_gather_builds_the_plan_without_drawing(monkeypatch):
    from src.ui.views import dashboard_home_view as dh

    rank_df, prices, book = _inputs()
    _stub_book(monkeypatch, book)
    _drawing_raises(monkeypatch)
    before = rank_df.copy()
    p = dh.gather(rank_df, prices, None, "750")
    assert isinstance(p, dh.HomePlan)
    pd.testing.assert_frame_equal(rank_df, before)          # rank_df is read, never written (S226)
    assert p.as_of == pd.Timestamp("2026-11-20") and p.symbols == ["S2", "S5"]
    assert p.idx_end <= p.as_of and p.uni == "750" and not p.borrowed
    assert p.bm.book_mtd == pytest.approx(1.2) and p.since == pytest.approx(3.4)
    assert set(p.assess["Symbol"]) == {"S2", "S5"}
    assert p.check > p.as_of and p.fill > p.check

    # The layout reads the plan alone: twice the same page, the sections in their order, drawing nothing.
    parts = dh.page_parts(p)
    page = dh.html_of(parts)
    assert page == dh.html_of(dh.page_parts(p))
    # Sections 1 to 6 and At a glance (s-flow only with NSDL's file), in the page's order.
    ids = [i for i in ("s-month", "s-next", "s-mom", "s-flow", "s-size", "s-book", "s-glance") if f'id="{i}"' in page]
    assert {"s-month", "s-next", "s-mom", "s-size", "s-book", "s-glance"} <= set(ids)
    assert [page.index(f'id="{i}"') for i in ids] == sorted(page.index(f'id="{i}"') for i in ids)
    assert parts[0].startswith('<section class="dh-brief') and 'aria-label="Today in brief"' in parts[0]   # the brief first
    assert parts[-1] == dh.foot_html(p.as_of)


def test_gather_is_none_without_a_book(monkeypatch):
    from src.ui.views import dashboard_home_view as dh

    rank_df, prices, _ = _inputs()
    _stub_book(monkeypatch, pd.DataFrame(columns=["Symbol", "Weight %"]))
    _drawing_raises(monkeypatch)
    assert dh.gather(rank_df, prices, None, "750") is None


def test_the_spinner_wraps_the_two_slow_reads(monkeypatch):
    """render_home_view passes st.spinner; the two texts the page showed while it read stay as they were."""
    import contextlib

    from src.ui.views import dashboard_home_view as dh

    rank_df, prices, book = _inputs()
    _stub_book(monkeypatch, book)
    said = []
    dh.gather(rank_df, prices, None, "750", spinner=lambda text: said.append(text) or contextlib.nullcontext())
    assert said == ["Loading the model book…", "Reading the trails…"]


def test_render_only_wires_gather_and_the_layout():
    tree = ast.parse(HOME.read_text())
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "render_home_view")
    calls = {ast.unparse(n.func) for n in ast.walk(fn) if isinstance(n, ast.Call)}
    assert {"gather", "page_parts", "emit"} <= calls
    gather = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "gather")
    # gather draws nothing: no st.* call and no section function in it.
    named = {ast.unparse(n.func) for n in ast.walk(gather) if isinstance(n, ast.Call)}
    assert not {c for c in named if c.startswith("st.") or c.startswith("section_") or c.startswith("home_")}


def test_money_flows_without_nsdl_keep_their_heading_and_say_why():
    """S264 C08-045: with no NSDL file the section was dropped without a word and the brief's "4 Money flows" pill
    pointed at nothing. S193 E rule R4 (owner, 23 Nov 2026): an h2 sentence and one note in place of the section."""
    from types import SimpleNamespace

    from src.ui.views import dashboard_home_view as dv
    out = "".join(dv.home_flows(SimpleNamespace(flows=None)))
    assert 'id="s-flow"' in out and "4 · Money flows" in out
    assert '<h2 id="s-flow" class="dh-h2">NSDL’s file is not in.</h2>' in out
    assert out.count('<p class="dh-note">') == 1 and "return with it" in out
