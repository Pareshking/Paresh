"""The Dashboard's chart frames (S151, v8)."""

import math
from pathlib import Path

import pytest

from src.ui import dash_charts as dc


def test_every_kind_writes_a_frame_with_the_theme_written_in():
    for kind in dc.KINDS:
        html = dc.frame_html(kind, {"x": 1}, label="L", note="N", n=10, step=2)
        assert "var(--c-" not in html, kind            # a frame cannot see the page's variables
        assert "app/static/dash_charts.js?v=" in html and f'DashCharts.render("{kind}"' in html


def test_unknown_kind_and_bad_numbers_are_refused():
    with pytest.raises(ValueError):
        dc.frame_html("pie", {})
    with pytest.raises(ValueError):
        dc.frame_html("bars", {"values": [math.nan]})


def test_the_spec_cannot_close_its_script():
    html = dc.frame_html("bars", {"labels": ["</script><b>x"]}, label="L")
    assert "</script><b>" not in html


def test_the_kit_draws_every_kind():
    js = (Path(__file__).resolve().parents[1] / "static" / "dash_charts.js").read_text(encoding="utf-8")
    for kind in dc.KINDS:
        assert f"R.{kind} = " in js
    assert "window.DashCharts" in js


def _month_readout(values: list, hover: int | None) -> str:
    """Draw R.month in node on a stub page and return the readout's text, at rest or with one row under the pointer."""
    import json
    import re
    import shutil
    import subprocess

    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    kit = (Path(__file__).resolve().parents[1] / "static" / "dash_charts.js").read_text(encoding="utf-8")
    spec = {"lo": -10, "hi": 10, "step": 2.5, "periods": [{"key": "m", "label": "December"}],
            "values": {"m": values}, "axis": [-10, 0, 10], "book": 0, "market": 1,
            "rows": [{"name": "The book", "sub": ""}, {"name": "Nifty Total Market", "sub": ""},
                     {"name": "Nifty 500", "sub": ""}]}
    stub = """
globalThis.window = globalThis;
const el = () => ({innerHTML: '', style: {}, classList: {toggle(){}, remove(){}}, querySelectorAll: () => [], on: {},
  addEventListener(t, f){ this.on[t] = f; }});
const parts = {'.chips': el(), '.seg-rows': el(), '.seg-axis div': el(), '.readout': Object.assign(el(), {clientWidth: 300, offsetHeight: 10})};
const rows = [el(), el(), el()];
const card = {querySelector: s => parts[s] || null, querySelectorAll: s => s === '.trow' ? rows : []};
globalThis.document = {documentElement: {}, getElementById: () => card};
"""
    go = f"\nwindow.DashCharts.render('month', {json.dumps(spec)});\n"
    if hover is not None:
        go += f"rows[{hover}].on.focus();\n"
    go += "console.log(parts['.readout'].innerHTML);"
    out = subprocess.run([node, "-e", stub + kit + go], capture_output=True, text=True, check=True).stdout
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", out)).strip()


def test_the_months_readout_prints_no_gap_against_a_missing_row():
    """S264 C07-017: on the fill night the book's month is null. `null - 5.2` is -5.2 in JavaScript, so the readout
    printed "−5.2 pts against Nifty Total Market" (the market's own month, sign flipped) beside "–%"."""
    rest = _month_readout([None, 5.2, 7.0], None)
    assert "−5.2" not in rest and "–%" not in rest
    assert rest == "Latest · December – The book – against Nifty Total Market"
    hover = _month_readout([None, 5.2, 7.0], 2)       # another row under the pointer: its gaps against both
    assert "+7.0% Nifty 500" in hover and "+1.8 pts against Nifty Total Market" in hover
    assert "– the book against it" in hover and "−7.0" not in hover


def test_the_months_readout_still_reads_every_gap_when_all_rows_have_figures():
    hover = _month_readout([3.0, 5.2, 7.0], 2)
    assert "+7.0% Nifty 500" in hover and "+1.8 pts against Nifty Total Market" in hover
    assert "−4.0 pts the book against it" in hover
    assert "−2.2 pts against Nifty Total Market" in _month_readout([3.0, 5.2, 7.0], None)
