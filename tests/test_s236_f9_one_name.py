"""S236 F9: one sector, one name on a page (PAGE_DESIGN §8 "one name, one thing"; SCREENER_REQUIREMENTS 18).

The site audit (28 Nov 2026) found NSE's full name beside the short one on three pages: the Actions qualified list's
"Where they come from" ("Automobile and Auto Components" above "Auto" in the table), the Dashboard's holdings
("Financial Services" under a stock, "Financials" in the sector weights) and the Sectors "left out with fewer" list.
"""
from __future__ import annotations

import inspect

import pandas as pd

from src.ui.industry_names import INDUSTRY_SHORT
from src.ui.views import dashboard_home_view, qualified_view, sector_view


def test_f9_qualified_counts_in_short_names():
    df = pd.DataFrame({"Industry": ["Automobile and Auto Components"] * 3 + ["Financial Services"] * 2
                       + ["Healthcare", None]})
    rows = qualified_view.industry_rows(df)
    names = [r[0] for r in rows]
    assert names[:2] == ["Auto", "Financials"]
    assert "Unclassified" in names
    assert not any(n in INDUSTRY_SHORT and INDUSTRY_SHORT[n] != n for n in names)
    assert qualified_view.concentration_line(df).startswith("Auto and Financials hold")


def test_f9_dashboard_holding_line_short():
    src = inspect.getsource(dashboard_home_view)
    assert '<span class="dh-sub">{e(SHORT.get(ind, ind))}' in src
    assert '<span class="dh-sub">{e(ind)}' not in src


def test_f9_sectors_left_out_short():
    src = inspect.getsource(sector_view)
    assert 'f"{e(sh(k))} ({v})" for k, v in sorted(ld.left_out.items()' in src
