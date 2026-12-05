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


# ── A large dividend the adjuster took out, on a stock priced on NSE's series (decided by rule, owner to confirm) ──

VERDICTS = pd.DataFrame({
    "symbol": ["JAGRAN", "JAGRAN", "PTCX"],
    "date": pd.to_datetime(["2026-06-05", "2025-05-30", "2026-08-10"]),
    "kind": ["dividend"] * 3, "bc_factor": [0.869775, 0.95, 0.885566],
    "verdict": ["large dividend", "no move", "large dividend"],
    "purpose": ["Interim Dividend - Rs 7 Per Share & Special Dividend Rs 3 Per Share", "Interim Dividend - Rs 6", "x"]})


def test_a_large_dividend_on_nses_series_is_named_with_its_factor():
    (a,) = sl.large_dividends(VERDICTS, "JAGRAN")                      # the "no move" row is not named
    assert sl.action_line(a) == ("Dividend, ex 5 Jun 2026: Interim Dividend - Rs 7 Per Share & Special Dividend "
                                 "Rs 3 Per Share; prices before it are scaled by 0.8698")
    heading = sl.data_heading(sl.data_checks(_row(), DAY, [a], pd.Timestamp("2024-10-04")))
    assert heading.startswith("1 corporate action in NSE’s lists since October 2024, the latest a dividend ex 5 Jun "
                              "2026; prices before it are rescaled.")
    assert sl.large_dividends(None, "JAGRAN") == [] and sl.large_dividends(VERDICTS.iloc[:0], "JAGRAN") == []


def test_only_stocks_without_a_screener_price_get_verdicts(monkeypatch):
    from src.loaders import nse_identity
    from src.loaders import nse_prices as npx
    from src.ui.views import stock_view

    days = pd.bdate_range("2026-06-01", periods=6)
    closes = pd.DataFrame({"NSEONLY": [78.0, 78.1, 78.2, 66.8, 66.0, 65.0],      # Rs 10 ex 4 Jun, -14.6%
                           "ONSCREENER": [78.0, 78.1, 78.2, 66.8, 66.0, 65.0]}, index=days)
    acts = _acts([["NSEONLY", "EQ", "dividend", "2026-06-04", "Special Dividend Rs 10 Per Share", None],
                  ["NSEONLY", "BE", "dividend", "2026-06-04", "SPL DIV RS 10", None],
                  ["ONSCREENER", "EQ", "dividend", "2026-06-04", "Special Dividend Rs 10 Per Share", None]])
    monkeypatch.setattr(npx, "load", lambda directory=None: {"closes": closes, "actions": acts, "notes": {}})
    monkeypatch.setattr(nse_identity, "_screener_ids", lambda ids_path=None: {"ONSCREENER": "1"})
    stock_view._nse_large_dividends.clear()
    try:
        v = stock_view._nse_large_dividends()
    finally:
        stock_view._nse_large_dividends.clear()
    assert set(v["symbol"]) == {"NSEONLY"}
    (a,) = sl.large_dividends(v, "NSEONLY")
    assert a.terms == "Special Dividend Rs 10 Per Share" and a.ex == pd.Timestamp("2026-06-04")
    assert sl.large_dividends(v, "ONSCREENER") == []
