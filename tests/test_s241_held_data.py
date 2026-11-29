"""S241 (owner approved 29 Nov 2026): data we held and no page showed. The flows record's 12-month sums, the
valuation history's basis breaks and heading, and the long breadth heading."""
import pandas as pd

from src.ui.views import dashboard_home_view as dh
from src.ui.views import indices_view as iv
from src.ui.views import market_questions_view as mv


def _nsdl(months=30):
    days = pd.date_range("2024-01-01", periods=months * 2, freq="SMS")   # two rows a month
    return pd.DataFrame({"date": days, "exchange_net": [-100.0] * len(days), "primary_net": [10.0] * len(days)})


def test_flows_record_sums_twelve_finished_months():
    r = dh.flows_record(_nsdl(), None)
    # 24 rows a year of -100 each: -2,400 over 12 months; 240 into new issues
    assert r["exchange_net"].iloc[-1] == -2400.0 and r["primary_net"].iloc[-1] == 240.0
    assert r.index[-1] < pd.Timestamp("2026-06-01")                     # the month in progress is left out
    assert r.index[0] == pd.Timestamp("2024-12-31")                     # the first full 12 months


def test_flows_record_needs_both_columns():
    assert dh.flows_record(_nsdl().drop(columns="primary_net"), None) is None
    assert dh.flows_record(None, None) is None
    assert dh.flows_record_parts(None) == []


def test_flows_record_heading_says_who_sold_and_who_bought():
    html = "".join(p for p in dh.flows_record_parts(dh.flows_record(_nsdl(), None)) if isinstance(p, str))
    assert "foreign investors sold" in html and "bought" in html and "of new issues" in html
    assert "12-month" not in html


def test_a_basis_change_is_a_gap_not_a_fall():
    s = pd.Series(range(10), index=pd.date_range("2023-09-25", periods=10), dtype=float)
    segs = iv._segments(s, (pd.Timestamp("2023-09-29"),), ["old", "new"])
    old, new = segs[0]["values"], segs[1]["values"]
    assert all((a is None) != (b is None) for a, b in zip(old, new))   # each day on exactly one basis
    assert old[3] == 3.0 and old[4] is None and new[4] == 4.0          # the break falls on its date
    assert segs[1]["color"] == "ink" and segs[0]["color"] == "faint"


def test_value_heading_gives_the_three_readings_and_the_place():
    h = iv.value_history_head("Nifty 500", 22.4, 22.0, 3.35, 1.19)
    assert h.startswith("Nifty 500: P/E 22.4, P/B 3.35, dividend yield 1.2%; its P/E is higher than on 22% of days since")
    assert iv.value_history_head("X", None, None, 2.0, None) == "X: P/B 2.00"


def test_long_breadth_heading():
    h = mv.long_breadth_head({"since": pd.Timestamp("2009-12-01"), "now": 47.2,
                              "series": pd.Series([10.0, 50.0, 60.0, 47.2])})
    assert h.startswith("The Nifty 500 since 2009: 47% are above their 200D EMA")
