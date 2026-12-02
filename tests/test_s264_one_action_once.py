"""S264 C02-012: one corporate action is applied once, though NSE's Bc file and yearly list date it differently.

Measured on the yearly lists to 2 Oct 2026 and the Bc files to 30 Nov 2026 (NSE's raw closes): AJOONI's
and MARSHALL's rights issues were each applied on two sessions, and TEXRAIL's and VIKASECO's were priced
from the Bc file's truncated premium.
"""
import numpy as np
import pandas as pd

from src.loaders import nse_adjusted as na


def _closes(index, **cols):
    return pd.DataFrame(cols, index=pd.DatetimeIndex(index))


def test_a_large_dividend_dated_on_a_holiday_and_the_next_session_is_applied_once():
    """Rs 20 on a Rs 100 stock, listed 26 Jan 2024 (Republic Day) and 29 Jan 2024: one session, one factor."""
    close = _closes(["2024-01-24", "2024-01-25", "2024-01-29", "2024-01-30"], X=[100.0, 100.0, 80.0, 80.0])
    acts = pd.DataFrame({"symbol": ["X", "X"], "kind": ["dividend"] * 2, "price_factor": [np.nan] * 2,
                         "ex_date": [pd.Timestamp("2024-01-26"), pd.Timestamp("2024-01-29")],
                         "purpose": ["Dividend - Rs 20 Per Share", "DIV - RS 20 PER SH"]})
    f, v = na.action_factors(close, acts)
    assert np.isclose(f.at[pd.Timestamp("2024-01-29"), "X"], 0.8)
    adj = close["X"] * na.factor_after(f)["X"]
    assert np.allclose(adj.tolist(), [80.0, 80.0, 80.0, 80.0])          # the holder's return is 0.0%
    assert sorted(v["verdict"]) == ["duplicate", "large dividend"]


def test_the_larger_reading_of_one_session_is_the_one_applied():
    close = _closes(["2024-01-24", "2024-01-25", "2024-01-29", "2024-01-30"], X=[100.0, 100.0, 75.0, 75.0])
    acts = pd.DataFrame({"symbol": ["X", "X"], "kind": ["dividend"] * 2, "price_factor": [np.nan] * 2,
                         "ex_date": [pd.Timestamp("2024-01-26"), pd.Timestamp("2024-01-29")],
                         "purpose": ["DIV - RS 15 PER SH", "Dividend - Rs 15 Per Share / Special Dividend - Rs 10"]})
    f, _v = na.action_factors(close, acts)
    assert np.isclose(f.at[pd.Timestamp("2024-01-29"), "X"], 0.75 / (0.75 + 0.25))


def _ajooni():
    days = ["2024-04-29", "2024-04-30", "2024-05-02", "2024-05-03", "2024-05-06", "2024-05-07", "2024-05-08"]
    return _closes(days, AJOONI=[6.55, 6.55, 6.35, 6.30, 6.55, 6.30, 6.20])


def test_one_rights_issue_dated_twice_is_applied_once_on_the_yearly_lists_date():
    """AJOONI, Rights 1:1 at a Rs 3 premium (face Rs 2): the Bc file of 29 Apr 2024 dated it 2 May,
    the yearly list and the Bc file of 7 May dated it 7 May. Both were applied before S264."""
    close = _ajooni()
    acts = pd.DataFrame({
        "symbol": ["AJOONI"] * 3, "kind": ["rights"] * 3, "price_factor": [np.nan] * 3,
        "date": pd.to_datetime(["2024-04-29", "2024-05-07", "2024-05-07"]),
        "ex_date": pd.to_datetime(["2024-05-02", "2024-05-07", "2024-05-07"]),
        "purpose": ["RIGHTS 1:1 @ PRM RS 3/-", "Rights 1:1 @ Premium Rs 3/-", "RIGHTS 1:1 @ PRM RS 3/-"],
        "source": ["bc", "list", "bc"], "face_value": [np.nan, 2.0, np.nan]})
    f, v = na.action_factors(close, acts)
    moved = f["AJOONI"][f["AJOONI"] != 1.0]
    assert list(moved.index) == [pd.Timestamp("2024-05-07")]
    assert np.isclose(moved.iloc[0], (6.55 + 5.0) / (2 * 6.55))
    assert v["verdict"].tolist() == ["rights"]


def test_a_rights_issue_on_one_date_takes_the_yearly_lists_terms():
    """TEXRAIL, ex 24 Sep 2019: the list's "Premium Rs 45.70", the Bc file's "PRM RS 45". The old rule kept
    the lowest issue price, the Bc file's truncated one."""
    acts = pd.DataFrame({
        "symbol": ["TEXRAIL"] * 2, "kind": ["rights"] * 2,
        "date": pd.to_datetime(["2019-09-24", "2019-09-24"]), "ex_date": pd.to_datetime(["2019-09-24"] * 2),
        "purpose": ["Rights 19:100 @ Premium Rs 45.70/-", "RIGHTS 19:100 @ PRM RS 45"],
        "source": ["list", "bc"], "face_value": [1.0, np.nan]})
    r = na._rights(acts)
    assert len(r) == 1 and np.isclose(r["issue_price"].iloc[0], 46.70)


def test_two_rights_issues_on_the_same_terms_months_apart_are_both_kept():
    acts = pd.DataFrame({
        "symbol": ["X"] * 2, "kind": ["rights"] * 2,
        "ex_date": pd.to_datetime(["2024-01-10", "2024-06-10"]),
        "purpose": ["Rights 1:4 @ Premium Rs 8/-"] * 2, "source": ["list"] * 2, "face_value": [2.0, 2.0]})
    assert len(na._rights(acts)) == 2


def test_a_small_bonus_listed_month_first_is_applied_once():
    """1:10 on 1 Dec 2025, also listed as 2025-01-12 (day and month exchanged): the product is 10/11, not (10/11)^2."""
    days = pd.bdate_range("2024-12-20", "2025-12-10")
    close = pd.DataFrame({"X": 100.0}, index=days)
    acts = pd.DataFrame({"symbol": ["X", "X"], "kind": ["bonus"] * 2, "price_factor": [10 / 11] * 2,
                         "ex_date": [pd.Timestamp("2025-12-01"), pd.Timestamp("2025-01-12")]})
    f, v = na.action_factors(close, acts)
    assert np.isclose(f["X"].prod(), 10 / 11)
    assert sorted(v["verdict"]) == ["duplicate", "small, applied"]
