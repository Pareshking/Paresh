"""S282: the Dashboard's "Where the book is strong and weak" opens its readout on the largest sector.

The segments run Strong, Turning, Weak, and the readout's resting "Latest · the largest" took the first of them, so on
5 Dec Nano read "15.0% Textiles" while Capital Goods (Turning) held 33%, and Combined "13.6% Textiles" while Capital
Goods held 26%. It now opens on the heaviest segment, whatever its status.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pandas as pd
import pytest

from src.ui.views import dashboard_home_view as hv


def _segs() -> list:
    weights = pd.DataFrame({"Industry": ["Textiles", "Capital Goods", "Chemicals"], "Weight": [15.0, 32.6, 5.2],
                            "Holdings": [3, 6, 1]})
    sectors = pd.DataFrame({"Industry": ["Textiles", "Capital Goods", "Chemicals"], "rel_6m": [15.8, 15.9, -12.0],
                            "rel_1m": [1.7, -3.0, -1.4]})
    (chart,) = [p for p in hv.section_strong_weak(weights, sectors) if isinstance(p, hv.Chart)]
    return chart.spec["segs"]


def _segbar_js() -> str:
    js = (hv.ROOT / "static/dash_charts.js").read_text(encoding="utf-8")
    return js[js.index("R.segbar = "):]


def test_the_segments_run_by_status_so_the_first_is_not_always_the_largest():
    segs = _segs()
    assert [(x[0], x[6]) for x in segs] == [("Textiles", "strong"), ("Capital Goods", "turning"), ("Chemicals", "weak")]


def test_the_resting_readout_takes_the_heaviest_segment():
    seg = _segbar_js()
    assert "s.segs[i ?? big]" in seg and "s.segs[i ?? 0]" not in seg
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    line = re.search(r"const big = [^\n]+;", seg).group(0)
    for segs, want in ((_segs(), "Capital Goods"), ([["Healthcare", 4, 21.4, 0, 0, "", "strong"],
                                                     ["Capital Goods", 3, 14.0, 0, 0, "", "turning"]], "Healthcare")):
        out = subprocess.run([node, "-e", f"const s = {json.dumps({'segs': segs})}; {line} console.log(s.segs[big][0]);"],
                             capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        assert out.stdout.strip() == want
