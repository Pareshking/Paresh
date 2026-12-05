"""A Screener page that names no basis is a standalone-only company's (S264 C02-033, round 30).

Kept as it was, by evidence: /company/ABBOTINDIA/ reads "Figures in Rs. Crores" with no column
marked, and /company/ABBOTINDIA/consolidated/ the same with every column "(S)"; both are standalone
figures (read 5 Dec 2026). An unmarked quarter on such a page is filed "standalone", so the Stock
page's table keeps one basis and its year-on-year pairs; "" there would be read back from the CSV
as NaN, which never equals itself.
"""
from __future__ import annotations

import pandas as pd

from src.engine import earnings_review as er
from src.loaders.screener_quarters import parse_quarters

DATES = [f"{d:%Y-%m-%d}" for d in pd.date_range("2024-12-31", "2026-09-30", freq="QE")]   # eight quarters


def _page(marked: bool) -> str:
    head = "".join(f'<th data-date-key="{d}">{pd.Timestamp(d):%b %Y}{" (S)" if marked else ""}</th>' for d in DATES)
    sales = "".join(f"<td>{100 + i * 5}</td>" for i in range(len(DATES)))
    profit = "".join(f"<td>{10 + i}</td>" for i in range(len(DATES)))
    return ('<section id="quarters"><h2>Quarterly Results</h2><p class="sub">Figures in Rs. Crores</p>'
            f"<table><thead><tr><th></th>{head}</tr></thead><tbody><tr><td>Sales +</td>{sales}</tr>"
            f"<tr><td>Net Profit +</td>{profit}</tr></tbody></table></section>")


def test_both_pages_of_a_company_with_no_consolidated_accounts_read_standalone():
    for marked in (False, True):
        q = parse_quarters(_page(marked))
        assert q.basis == ""                       # the page names none
        assert {r["basis"] for r in q.rows.values()} == {"standalone"} and not q.mixed()


def test_the_stock_page_table_keeps_its_year_on_year_pairs_through_the_csv(tmp_path):
    q = parse_quarters(_page(False))
    rows = [{"symbol": "X", "quarter_end": d, "basis": r["basis"], "sales_label": q.sales_label, "sales": r["sales"],
             "operating_profit": None, "pbt": None, "net_profit": r["net_profit"], "eps": None, "fetched": "2026-12-05"}
            for d, r in q.rows.items()]
    path = tmp_path / "q.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    res = er.company("X", pd.read_csv(path))
    # Sep 2026 back to Dec 2025, each against the same quarter a year earlier, on one basis.
    assert res.basis == "standalone" and [q.label for q in res.quarters] == ["Q2 FY27", "Q1 FY27", "Q4 FY26", "Q3 FY26"]
    assert all(q.growth["sales"] is not None for q in res.quarters)
    # Why not "": a blank basis comes back from the CSV as NaN, and the table would hold no quarter at all.
    pd.DataFrame(rows).assign(basis="").to_csv(path, index=False)
    assert er.company("X", pd.read_csv(path)) is None
