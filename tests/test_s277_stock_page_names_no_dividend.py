"""S277: the stock page names only actions that rescale the history; a dividend is not one.

Found 5 Dec 2026 when main's V1 Full Validation (run 47462451679, STOCK_REQUIREMENTS row 11) failed on SANSERA:
the monthly run of 4 Dec was the first to write dividend rows to the two-year store's action list (S264 C02-024),
and the page read every row, so it said "2 corporate actions in NSE's lists since October 2024, the latest a
dividend ex 17 Sep 2026; prices before it are rescaled". Nothing rescales an ordinary dividend.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.ui import stock_lines as sl

DAY = pd.Timestamp("2026-12-04")
COMMITTED = Path(__file__).resolve().parents[1] / "data" / "nse_prices" / "actions.parquet"


def _row(**kw):
    base = {"Data Gap": "", "FFill %": 0.0, "Short History": "No", "Horizons Scored": 5, "ATH Source": "snapshot"}
    return pd.Series({**base, **kw})


def _acts(rows):
    return pd.DataFrame(rows, columns=["symbol", "series", "kind", "ex_date", "purpose", "price_factor"]).assign(
        ex_date=lambda d: pd.to_datetime(d["ex_date"]))


SANSERA = _acts([["SANSERA", "EQ", "dividend", "2026-09-17", "Dividend - Rs 4 Per Share", None],
                 ["SANSERA", "EQ", "dividend", "2025-09-19", "Dividend - Rs 3.25 Per Share", None],
                 ["SANSERA", "BE", "dividend", "2026-09-17", "DIV - RS 4 PER SH", None]])


def test_a_stock_with_only_dividends_has_nothing_to_correct():
    assert sl.nse_actions(SANSERA, "SANSERA") == []
    dc = sl.data_checks(_row(), DAY, sl.nse_actions(SANSERA, "SANSERA"), pd.Timestamp("2024-10-04"))
    assert "No split, bonus, rights issue or demerger in NSE’s lists since October 2024" in [t for _, t in dc.items]
    assert sl.data_heading(dc).startswith("Nothing to correct")


def test_a_later_dividend_does_not_displace_the_split():
    acts = pd.concat([SANSERA, _acts([["SANSERA", "EQ", "split", "2025-03-03", "Face Value Split", 0.5],
                                      ["SANSERA", "EQ", "consolidation", "2025-06-02", "Consolidation", 10.0]])])
    named = sl.nse_actions(acts, "SANSERA")
    assert [a.kind for a in named] == ["split", "consolidation"]
    heading = sl.data_heading(sl.data_checks(_row(), DAY, named, pd.Timestamp("2024-10-04")))
    assert heading.startswith("2 corporate actions in NSE’s lists since October 2024, the latest a consolidation ex 2 Jun 2025")
    assert "dividend" not in heading


def test_the_since_date_is_taken_over_the_named_kinds():
    acts = pd.concat([_acts([["X", "EQ", "dividend", "2024-08-01", "Dividend - Rs 1", None]]),
                      _acts([["Y", "EQ", "bonus", "2024-10-07", "Bonus 1:1", 0.5]])])
    named = sl.named_actions(acts)
    assert list(named["kind"]) == ["bonus"] and named["ex_date"].min() == pd.Timestamp("2024-10-07")
    assert sl.named_actions(None) is None


def test_the_committed_list_names_no_dividend_on_any_stock_page():
    acts = pd.read_parquet(COMMITTED)
    assert (acts["kind"] == "dividend").any()        # the case this test is for: dividends are in the file
    for sym in acts.loc[acts["kind"] == "dividend", "symbol"].drop_duplicates():
        assert all(a.kind in sl.NAMED_KINDS for a in sl.nse_actions(acts, str(sym)))
