"""S388: the counts of Indices on closes made for them, and held together with Market's where both show one figure."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import earned
from src.newlook.lib import index_counts as ic
from src.newlook.lib.packed import SIGNS

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "indices"


def _daily(values, start="2021-04-01"):
    return pd.Series([float(v) for v in values], index=pd.bdate_range(start, periods=len(values)))


def test_a_line_of_letters_reads_back_and_keeps_its_gaps():
    lo, hi, s = ic.line([10, np.nan, 20, 15])
    back = [None if s[i] == " " else lo + (SIGNS.index(s[i]) * 90 + SIGNS.index(s[i + 1])) / 8099 * (hi - lo) for i in range(0, len(s), 2)]
    assert back[1] is None and back[0] == 10 and back[2] == 20 and back[3] == pytest.approx(15, abs=.01)


@pytest.mark.parametrize("nse,ours", [("NIFTY500 Value 50", "Nifty 500 Value 50"), ("Nifty IT", "IT"), ("Nifty Oil & Gas", "Oil and Gas"), ("Nifty Total Market", "Nifty Total Market"),
                                      ("NIFTY Alpha Low-Volatility 30", "Alpha Low Volatility 30")])
def test_an_index_is_named_as_a_reader_writes_it(nse, ours):
    assert ic.plain_name(nse) == ours


def test_companies_changed_only_when_book_value_moved_with_the_profit():
    close = _daily([100] * 60)
    pe = close / 5.0
    pb, dy = pe * 0 + 2.0, pe * 0 + 1.0
    alone = pe.copy()
    alone.iloc[40:] *= .7                                # a result came in: the profit jumps alone
    assert ic.marks(close, alone, pb, dy, close.index[10]) == [None, 1]
    both = pb.copy()
    both.iloc[40:] *= .9
    assert ic.marks(close, alone, both, dy, close.index[10]) == [str(close.index[40].date()), 1]
    assert ic.marks(close, pe, pb, dy, close.index[10]) is None


def test_the_place_of_today_among_its_own_days():
    pe = _daily([10] * 50 + [20] * 49 + [15])
    assert ic.place(pe, pe.index[-1], pe.index[10], None) == [50, 0, None, 50, 49]


def test_a_fall_ends_with_a_rise_of_as_much_and_the_last_may_run():
    s = _daily([100, 90, 85, 95, 110, 120, 100])
    assert ic.falls(s) == [(s.index[0], s.index[2]), (s.index[5], s.index[6])]


def test_the_ten_month_rule_leaves_a_month_that_is_not_over():
    s = _daily(np.linspace(100, 200, 1100), "2010-01-01")
    out = ic.ten_months(s[:"2013-12-17"])
    assert out["rows"][-1]["month_end"] == "2013-11-30" and out["of_100"] == 100.0
    assert out["rows"][-1]["money_rule"] == out["rows"][-1]["money_stay"] and out["fall"]["rule"] == 0


def test_the_best_of_a_year_are_set_beside_the_market_in_the_next():
    days = pd.to_datetime(["2012-12-31", "2013-12-31", "2014-12-31"])
    close = pd.DataFrame({"a": [100, 150, 150], "b": [100, 120, 180], "c": [100, 90, 90], "m": [100, 110, 132]}, index=days, dtype=float)
    (r,) = ic.best_then_next(close, {}, ["a", "b", "c"], "m", 2)
    assert r == {"led": 2013, "indices": 3, "five": ["a", "b"], "gain": 35.0, "market": 10.0, "next_year": 25.0, "market_next": 20.0}


def test_the_same_year_draws_the_same_lists():
    rng = np.random.default_rng(5)
    days = pd.bdate_range("2023-12-29", "2024-12-31")
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .02, (len(days), 150)), axis=0)), index=days, columns=[f"S{i}" for i in range(150)])
    ask = {2024: (days[0], days[-1], list(px.columns))}
    a, b = (ic.blind(px, ask, px.mean(axis=1), lists=200) for _ in range(2))
    assert a == b and 0 <= a["2024"]["lists_ahead_of_100"] <= 100


def test_what_lifts_the_sum_is_named_and_the_rest_is_counted_without_it():
    now, was = pd.Timestamp("2026-06-30"), pd.Timestamp("2025-06-30")
    core = pd.DataFrame({"oil": [100.0, 300], "metal": [100, 200], "bank": [500, 550], "car": [100, 110]}, index=[was, now])
    out = earned.why(core, {"oil": "Oil", "metal": "Metals", "bank": "Banks", "car": "Cars"}, set(core), now)
    assert out == {"sectors": ["Oil", "Metals"], "n": 2, "grew": 150.0, "part": 83.0, "rest": 10.0}
    g = earned.grown(core, core * 10, set(core), now)
    assert (g["sum"], g["middle"], g["n"], g["more"]) == (45.0, 55.0, 4, 100.0)


def test_the_middle_company_of_indices_is_markets():
    """Both pages say what the middle company of the Nifty Total Market earned: one count, the split of Tata Motors left out on both."""
    from src.engine.index_universe import index_history
    from src.engine.membership import members_on
    from src.newlook.figures.market import earning
    from src.newlook.lib import profits
    q, day = profits.read(), pd.Timestamp("2026-12-30")
    history = index_history("nifty_total_market")
    px = pd.DataFrame(1.0, index=pd.bdate_range("2024-09-02", day), columns=sorted(members_on(history, day, canonical=True)))
    m = earning(q, history, px, pd.Timestamp("2024-09-26"), day)
    core, sales = earned.wide(q)
    g = earned.grown(core, sales, members_on(history, m["quarter"], canonical=True), pd.Timestamp(m["quarter"]))
    assert m["rows"][-1][2] == round(g["middle"]) and m["rows"][-1][3] == g["n"] and m["rows"][-1][1] == round(g["more"])


def test_what_is_not_held_is_named_and_no_day_is_written_into_the_page():
    from src.newlook.figures import indices
    assert set(indices.NOT_HELD) == {"weights", "funds"} and all(len(v) > 60 for v in indices.NOT_HELD.values())
    text = "".join((PAGE / f).read_text(encoding="utf-8") for f in ("page.js", "page.html"))
    assert "24 December" not in text and "30 December" not in text and "not here yet" in text
    assert "approved" not in text and "?season" not in text and json.loads((PAGE / "page.json").read_text(encoding="utf-8"))["title"] == "Indices"
