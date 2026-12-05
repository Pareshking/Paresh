"""S264 C04-034: a split on the first print after a missing session is flagged, when NSE's own file lists it.

detect compared each close with the previous row, so a vendor hole on the session before a split hid the
step: it never reached data/corporate_actions_log.json and the ranking read it as a -67% session. Comparing
across every hole instead would flag real moves too (63 on the Screener store, PSB's fall of April 2025
among them), and a flag is neutralised, so the hole check needs NSE's split, bonus or consolidation row.
"""
import inspect

import numpy as np
import pandas as pd

from scripts import check_corporate_actions as cc
from src.engine import corporate_actions as ca

DAYS = pd.bdate_range("2026-03-02", periods=8)


def _frame(**cols):
    return pd.DataFrame(cols, index=DAYS)


def _split(symbol, ex, factor, kind="split"):
    return pd.DataFrame([{"symbol": symbol, "series": "EQ", "kind": kind, "ex_date": pd.Timestamp(ex),
                          "purpose": "Bonus 2:1" if kind == "bonus" else "Face Value Split",
                          "price_factor": factor, "face_value": 1.0}])


def test_a_split_after_a_hole_is_flagged_on_nses_ex_date_with_nses_factor():
    """1:3 split ex 5 Mar; the vendor has no print on 4 or 5 Mar and 32.0 on 6 Mar after 100 on 3 Mar."""
    nan = np.nan
    prices = _frame(X=[100.0, 100.0, nan, nan, 32.0, 32.5, 33.0, 33.0], Y=[50.0] * 8)
    found = ca.detect(prices, actions=_split("X", "2026-03-05", 1 / 3))
    assert len(found) == 1
    row = found.iloc[0]
    assert (row["Symbol"], row["Date"], row["Kind"]) == ("X", pd.Timestamp("2026-03-05"), "split/bonus")
    assert np.isclose(row["Ratio"], 1 / 3) and np.isclose(row["Observed Ratio"], 0.32)
    assert row["Last Print"] == pd.Timestamp("2026-03-03")
    assert ca.detect(prices).empty                                 # the row test alone does not see it


def test_neutralising_it_removes_the_split_and_keeps_the_stocks_own_move():
    nan = np.nan
    prices = _frame(X=[100.0, 100.0, nan, nan, 32.0, 32.5, 33.0, 33.0])
    row = ca.detect(prices, actions=_split("X", "2026-03-05", 1 / 3)).iloc[0]
    event = {"date": f"{row['Date']:%Y-%m-%d}", "symbol": "X", "ratio": float(row["Ratio"])}
    out, applied = ca.adjust_prices(prices, [event])
    assert len(applied) == 1
    assert np.isclose(out["X"].dropna().iloc[2] / out["X"].dropna().iloc[1], 0.96)   # -4% over the hole, not -68%


def test_a_real_fall_across_a_hole_with_no_nse_action_is_not_flagged():
    """PSB, 4 Apr 2025: -36% over four sessions the Screener store did not print; NSE lists no action."""
    nan = np.nan
    prices = _frame(PSB=[43.58, 43.0, nan, nan, nan, 28.03, 28.5, 28.4])
    assert ca.detect(prices, actions=_split("OTHER", "2026-03-05", 0.5)).empty


def test_a_split_the_vendor_already_restated_is_not_flagged():
    nan = np.nan
    prices = _frame(X=[33.0, 33.2, nan, nan, 33.1, 33.0, 33.4, 33.0])
    assert ca.detect(prices, actions=_split("X", "2026-03-05", 1 / 3)).empty


def test_a_step_away_from_nses_factor_is_not_put_down_to_it():
    """A 1:2 split listed inside the hole, but the stock rose 40%: no split explains that."""
    nan = np.nan
    prices = _frame(X=[100.0, 100.0, nan, nan, 140.0, 141.0, 140.0, 139.0])
    assert ca.detect(prices, actions=_split("X", "2026-03-05", 0.5)).empty


def test_a_split_on_a_printed_session_is_flagged_once_by_the_row_test():
    prices = _frame(X=[100.0, 100.0, 100.0, 50.0, 50.5, 51.0, 51.0, 50.0])
    found = ca.detect(prices, actions=_split("X", "2026-03-05", 0.5))
    assert len(found) == 1 and found.iloc[0]["Date"] == pd.Timestamp("2026-03-05")
    assert pd.isna(found.iloc[0].get("Last Print"))


def test_two_actions_in_one_hole_take_their_product():
    nan = np.nan
    prices = _frame(X=[120.0, 120.0, nan, nan, nan, 20.5, 20.0, 20.0])
    acts = pd.concat([_split("X", "2026-03-04", 0.5), _split("X", "2026-03-06", 1 / 3, kind="bonus")])
    row = ca.detect(prices, actions=acts).iloc[0]
    assert np.isclose(row["Ratio"], 1 / 6) and row["Date"] == pd.Timestamp("2026-03-06")


def test_the_nightly_check_reads_nses_action_file_and_logs_the_hole():
    src = inspect.getsource(cc._scan)      # the scan main runs, then audits the log (S264 T01-021)
    assert "actions=nse_actions()" in src and '"last_print"' in src and '"observed_ratio"' in src
    acts = cc.nse_actions()
    assert acts is not None and {"symbol", "kind", "ex_date", "price_factor"} <= set(acts.columns)
