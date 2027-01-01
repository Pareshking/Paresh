"""S415, the second look at the new pages (2 January 2027): each test fails on the code the five helpers looked at."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
T = pd.Timestamp


def test_each_of_the_nine_falls_runs_from_the_indexs_own_high_to_its_own_low():
    """"2018-19" ran from a high to a low a year apart with a higher high between them: -11.0%, where the index had fallen by 15.8%."""
    from scripts.build_backtest_page_figures import FALLS
    ix = pd.read_csv(ROOT / "data" / "benchmarks.csv", index_col=0, parse_dates=True)["nifty500"].dropna()
    for name, a, b in FALLS:
        a, b = T(a), T(b)
        assert ix[a:b].idxmax() == a and ix[a:b + pd.DateOffset(months=3)].idxmin() == b and ix[a - pd.DateOffset(months=3):b].idxmax() == a, name
    page = (ROOT / "static" / "newlook" / "pages" / "backtest" / "page.js").read_text(encoding="utf-8")
    assert all(f"'{a}':'" in page for _, a, _ in FALLS)           # each has its short name on the page


def test_a_change_that_made_more_on_paper_is_not_denied():
    page = (ROOT / "static" / "newlook" / "pages" / "backtest" / "page.js").read_text(encoding="utf-8")
    assert "better by more than luck" in page and "'was'} better on paper" not in page        # 38 of the 165 made more a year on paper
