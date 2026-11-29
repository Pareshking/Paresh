"""S237 full-page redesign of Indices and Market (owner, 29 Nov 2026: "Approved")."""
from dataclasses import replace
from pathlib import Path

import pandas as pd

from src.engine import market_questions as mq
from src.ui import record_line

SRC = Path(__file__).resolve().parents[1] / "src" / "ui" / "views"


def test_spark_is_an_image_with_band_and_point():
    out = record_line.spark_svg([1.0, 2.0, 1.5], (1.2, 1.8), now_cls="up", aria="x")
    assert out.startswith('<img class="sp"') and "data:image/svg+xml," in out and 'alt="x"' in out
    assert record_line.spark_svg([1.0]) == "" and record_line.spark_svg([None, 2.0]) == ""


def test_measure_keeps_its_series_for_the_line_without_changing_equality():
    s = pd.Series([1.0, 2.0, None], index=pd.date_range("2026-01-01", periods=3))
    m = mq._measure("m", "%", (2.0, 1.0, 1.0), 60, 40, "rule", history=s)
    assert list(m.series) == [1.0, 2.0]
    assert replace(m, series=None) == m   # display only, not compared


def test_tick_strips_stay_and_no_heat_colours():
    ix = (SRC / "indices_view.py").read_text()
    assert "_pe_card" in ix and "VALUE_KICK" in ix
    assert "ix-heat" not in ix and "_tint" not in ix   # INDICES_REQUIREMENTS #11: sign colour only, no heat colours
    mk = (SRC / "market_questions_view.py").read_text()
    assert '<details class="qp-ev"><summary>Show the table' in mk


def test_no_source_lines():
    for f in ("indices_view.py", "market_questions_view.py"):
        assert "Source:" not in (SRC / f).read_text()
