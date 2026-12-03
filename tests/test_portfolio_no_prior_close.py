"""1 Dec 2026: a Nano Cap holding with no close the session before gave "Day P&L %" NaN, the
holdings chart's JSON refused it ("Out of range float values are not JSON compliant: nan") and
the live Portfolio page stopped at Current book. The cell reads "–" instead."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from src.ui import dash_charts
from src.ui.views import portfolio_page


def _holding(sym: str, day_pct: float) -> dict:
    return {"Symbol": sym, "Sector / Industry": "Banks", "Company": f"{sym} Ltd", "Entry Date": "2026-11-03",
            "Holding Days": 20, "Shares": 10, "Entry Price": 100.0, "Current Price": 110.0, "Current Value (₹)": 1100.0,
            "Weight %": 5.0, "Day P&L %": day_pct, "P&L since Rebalance (₹)": 100.0, "Return since Entry %": 10.0,
            "Previous Value (₹)": 1099.0, "Value at Rebalance (₹)": 1000.0, "Day P&L (₹)": 1.0}


def _page() -> SimpleNamespace:
    """The fields holdings_spec reads: one holding that traded the session before, one that did not."""
    rank = pd.DataFrame([{"Symbol": s, "Rank": i + 1, "% 50 EMA": 5.0, "% High": -3.0, "Above 50 EMA": True,
                          "Near 52W High": True, "CMP": 110.0, "Industry": "Banks", "Short History": "No",
                          "Data Gap": ""} for i, s in enumerate(("TRADED", "NOPRIOR"))])
    table = pd.DataFrame([_holding("TRADED", 0.1), _holding("NOPRIOR", np.nan)])
    return SimpleNamespace(table=table, rank_df=rank, cfg={"high_pct": 0.80, "buffer_n": 40},
                           industry_state={}, trails={}, sizes={}, meta={})


def test_the_day_figure_is_none_not_nan():
    """holdings_spec is called with a holding whose Day P&L % is NaN, and the chart's JSON is built from
    what it returns (S264 T02-017: this grepped holdings_spec's source for the fixed line)."""
    spec = portfolio_page.holdings_spec(_page())
    day = {r["s"]: r["dayp"] for r in spec["rows"]}
    assert day == {"TRADED": 0.1, "NOPRIOR": None}
    back = json.loads(dash_charts._json(spec))          # allow_nan=False: a NaN anywhere raises here
    assert [r["dayp"] for r in back["rows"]] == [0.1, None]


def test_the_chart_json_takes_none_and_the_cell_shows_a_dash():
    assert dash_charts._json({"dayp": None}) == '{"dayp":null}'
    js = (Path(__file__).resolve().parents[1] / "static" / "dash_charts.js").read_text(encoding="utf-8")
    assert "${h.dayp == null ? '–' : sg(h.dayp) + '%'}" in js
