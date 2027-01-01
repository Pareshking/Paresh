"""S408: the new pages Market, Indices, Sectors, Guide and Data with a file that is missing, a week old or empty. A page may say less, never something wrong,
and it never stops. Each test takes one file away from made-up data."""
from __future__ import annotations

import pandas as pd
import pytest

QUARTERS = "symbol,quarter_end,basis,sales_label,sales,operating_profit,pbt,net_profit,other_income,tax_pct,eps,fetched\n"


# ── the companies' results ────────────────────────────────────────────────────

@pytest.mark.parametrize("held", [None, "", QUARTERS])
def test_without_the_results_no_quarter_is_known_and_nothing_stops(tmp_path, held, caplog):
    from src.newlook.lib import profits
    path = tmp_path / "screener_quarters.csv"
    if held is not None:
        path.write_text(held)
    q = profits.read(path)
    assert len(q) == 0 and profits.quarter_of(q, pd.Timestamp("2026-12-31")) is None
    assert len(profits.growth(q, None)) == 0
    assert len(profits.without_other_income(q)) == 0
    assert q.pivot(index="quarter_end", columns="symbol", values="sales").rolling(4, min_periods=4).sum().empty


def test_results_that_are_here_are_read_as_before(tmp_path):
    from src.newlook.lib import profits
    path = tmp_path / "screener_quarters.csv"
    path.write_text(QUARTERS + "BBB,2026-09-30,c,Sales,10,2,2,1.5,0.1,25,1,2026-10-20\nAAA,2026-09-30,c,Sales,10,2,2,1.5,0.1,25,1,2026-10-20\n")
    assert list(profits.read(path)["symbol"]) == ["AAA", "BBB"]
