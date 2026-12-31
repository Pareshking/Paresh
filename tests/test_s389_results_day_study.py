"""How much more a share moves on its results day (S389, row 18): the session that answers a filing, the count, and what the page is given."""
import json

import pandas as pd

from scripts.build_results_day_study import OUT, answered, study
from src.newlook.lib import past_prices

DAYS = pd.DatetimeIndex(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-05", "2024-01-08"])


def _filed(*rows):
    return pd.DataFrame(rows, columns=["symbol", "quarter", "filed"]).assign(quarter=lambda d: pd.to_datetime(d["quarter"]), filed=lambda d: pd.to_datetime(d["filed"]))


def test_a_result_is_answered_the_same_day_or_by_the_next_session():
    f = answered(_filed(("A", "2023-12-31", "2024-01-02 11:00"), ("B", "2023-12-31", "2024-01-02 15:30"), ("C", "2023-12-31", "2024-01-03 18:00"),
                        ("D", "2023-12-31", "2024-01-06 12:00"), ("E", "2023-12-31", "2024-01-08 16:00")), DAYS)
    assert dict(zip(f["symbol"], f["on"].dt.day)) == {"A": 2, "B": 3, "C": 5, "D": 8}        # E: no session has answered it yet


def test_results_days_are_counted_apart_from_the_others():
    close = pd.DataFrame({"A": [100, 110, 110, 110, 110.0], "B": [100, 100, 100, 100, 100.0], "OUT": [100, 200, 100, 200, 100.0]}, index=DAYS)
    index = pd.Series(100.0, index=DAYS)
    member = pd.DataFrame({"A": True, "B": True, "OUT": False}, index=DAYS)
    out = study(close, index, member, _filed(("A", "2023-12-31", "2024-01-02 11:00"), ("B", "2023-12-31", "2024-01-05 16:00"), ("OUT", "2023-12-31", "2024-01-02 11:00")))
    assert (out["results"], out["moved_results_day"], out["moved_other_day"], out["from"], out["to"]) == (2, 50.0, 0.0, "2024-01-02", "2024-01-08")


def test_the_page_says_the_years_and_nothing_without_the_file(tmp_path):
    held = json.loads(OUT.read_text(encoding="utf-8"))
    told = past_prices.results_day()
    assert held["results"] > 10_000 and told["since"] == 2019 and told["to"] == held["to"]
    assert 15 < told["moved"] < 20 and told["other"] < 5            # as counted twice in December 2026: 17 and 3 of 100
    assert past_prices.results_day(tmp_path / "missing.json") is None
