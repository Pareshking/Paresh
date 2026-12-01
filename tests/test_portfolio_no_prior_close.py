"""1 Dec 2026: a Nano Cap holding with no close the session before gave "Day P&L %" NaN, the
holdings chart's JSON refused it ("Out of range float values are not JSON compliant: nan") and
the live Portfolio page stopped at Current book. The cell reads "–" instead."""
from __future__ import annotations

import inspect
from pathlib import Path

from src.ui import dash_charts
from src.ui.views import portfolio_page


def test_the_day_figure_is_none_not_nan():
    src = inspect.getsource(portfolio_page.holdings_spec)
    assert '"dayp": None if pd.isna(h.get("Day P&L %"))' in src
    assert '"dayp": float(h.get("Day P&L %") or 0)' not in src   # NaN is truthy: `or 0` kept it


def test_the_chart_json_takes_none_and_the_cell_shows_a_dash():
    assert dash_charts._json({"dayp": None}) == '{"dayp":null}'
    js = (Path(__file__).resolve().parents[1] / "static" / "dash_charts.js").read_text(encoding="utf-8")
    assert "${h.dayp == null ? '–' : sg(h.dayp) + '%'}" in js
