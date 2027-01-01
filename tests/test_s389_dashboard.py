"""S389: the fear index beside a usual day, a company cut into more slices, and the words that stay when their files are not there."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import fear, slices

T = pd.Timestamp
DAYS = pd.bdate_range("2012-01-02", "2026-12-30")
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "dashboard"


def test_the_fear_index_beside_its_past():
    vix = pd.Series(np.where(np.arange(len(DAYS)) % 2, 20., 12.), index=DAYS)
    level = pd.Series(100., index=DAYS)
    f = fear.figures(vix, level, DAYS[-1])
    assert f["now"] in (12, 20) and f["held_of_10"] == 10 and f["since"] == "2012-01-02" and f["range_pct"] == round(f["now"] / 12 ** .5)
    wild = pd.Series(100. * (1.1 ** (np.arange(len(DAYS)) // 21 % 2)), index=DAYS)       # 10% up or down in every month
    assert fear.figures(vix, wild, DAYS[-1])["held_of_10"] == 0
    assert fear.figures(vix[:"2026-12-30"], level, T("2027-01-04"))["now"] == f["now"]        # a holiday or a late file: a week at most
    assert fear.figures(vix[:"2026-12-10"], level, DAYS[-1]) is None and fear.figures(vix[:0], level, DAYS[-1]) is None


def test_slices():
    held = [(T("2018-06-01"), 873.5), (T("2025-04-30"), 10834.3)]
    assert slices.figures(10.83, T("2026-12-24"), held) == {"price_then": 37.75, "price_now": 10.83, "shares_crore_then": 874, "shares_crore_now": 10834, "value_times": pytest.approx(3.6)}
    assert slices.figures(None, T("2026-12-24"), held) is None and slices.figures(10., T("2026-12-24"), []) is None and slices.figures(10., T("2026-12-24"), held[:1]) is None


def test_the_page_still_says_what_is_not_here():
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    for words in ("${LATER}the fear index", "${LATER}which of them stood a whole day at the lowest allowed price", "${LATER}a company to show it by", "The fear index: not here yet"):
        assert words in js
    node = shutil.which("node")
    assert node is None or subprocess.run([node, "--check", str(PAGE / "page.js")], capture_output=True).returncode == 0
