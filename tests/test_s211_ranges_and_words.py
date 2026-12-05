"""S211 after the merge (5 Dec 2026): the ranking opens each window on the last session on or before the same
date back, so the words and the chart ranges say and do the same (owner, 23 Nov 2026: "on or before, everywhere").

#812 moved the engine; the Guide's score section and the stock page's returns note still said "the first session on
or after", and a chart range (the stock chart's chips, the relative strength its heading prints, every frame's range
in `static/dash_charts.js`) still opened on or after. 20 Oct 2026 was Dussehra: a month back from 20 Nov is 19 Oct.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.ui import stock_chart as sc
from src.ui import stock_lines as sl

ROOT = Path(__file__).resolve().parents[1]
# NSE sessions around Dussehra 2026 (20 Oct shut), and the month to 20 Nov.
DAYS = pd.to_datetime(["2026-10-15", "2026-10-16", "2026-10-19", "2026-10-21", "2026-10-22", "2026-11-19", "2026-11-20"])


def test_a_stock_chart_range_opens_on_the_last_session_on_or_before_the_date_back():
    close = pd.Series(range(len(DAYS)), index=DAYS, dtype=float)
    assert sc.window(close, 1).index[0] == pd.Timestamp("2026-10-19")   # not 21 Oct
    assert sl.window_start(DAYS, 1) == pd.Timestamp("2026-10-19")       # the returns table's window: the same session


def test_a_range_longer_than_the_history_shows_all_of_it():
    close = pd.Series([1.0, 2.0], index=DAYS[-2:])
    assert list(sc.window(close, 12).index) == list(DAYS[-2:])
    assert list(sc.window(close, None).index) == list(DAYS[-2:])


def test_a_date_back_that_is_a_session_opens_on_it():
    close = pd.Series(range(len(DAYS)), index=DAYS, dtype=float)
    days = pd.to_datetime(["2026-10-19", "2026-10-21", "2026-11-21"])   # 21 Nov less a month is 21 Oct, a session
    assert sc.window(pd.Series([1.0, 2.0, 3.0], index=days), 1).index[0] == pd.Timestamp("2026-10-21")
    assert len(sc.window(close, 1)) == 5


def test_the_frames_range_opens_on_the_same_session_in_the_browser():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    js = (ROOT / "static" / "dash_charts.js").read_text()
    parts = [re.search(rf"^const {name} = .*?\}};\s*$", js, re.M | re.S) for name in ("monthsOf", "monthsBack", "startAt")]
    assert all(parts), "monthsOf, monthsBack and startAt are no longer one-statement consts"
    src = "\n".join(p.group(0) for p in parts)
    dates = [f"{d:%Y-%m-%d}" for d in DAYS]
    go = f"""
const at = (d, label) => d[startAt(d, label)];
const d = {json.dumps(dates)};
console.log(JSON.stringify([at(d, '1M'), at(d.slice(5), '12M'), at(d, 'all'), at(['2026-10-19', '2026-10-21', '2026-11-21'], '1M')]));"""
    got = json.loads(subprocess.run([node, "-e", src + go], capture_output=True, text=True, check=True).stdout)
    assert got == ["2026-10-19", "2026-11-19", "2026-10-15", "2026-10-21"]


def test_the_guide_and_the_stock_page_say_on_or_before():
    guide = (ROOT / "src" / "ui" / "views" / "guide_view.py").read_text()
    assert "opens on the last session on or before the same date <i>m</i> months" in guide
    assert guide.count("on or after") == 1
    assert "Until 5 Dec 2026 a window opened on the first session on or after the date" in guide   # the old rule, as such
    note = sl.returns_note(pd.Timestamp("2026-11-20"), sl.Universe("750", 750))
    assert "from the last session on or before the same date back" in note
    assert "on or after" not in note
