"""How much more a share moves on its results day (S389, row 18): the session that answers a filing, the count, and what the page is given."""
import json

import pandas as pd

from scripts.build_results_day_study import OUT, answered, study
from src.loaders.results_told import news_hours
from src.newlook.lib import past_prices

DAYS = pd.DatetimeIndex(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-05", "2024-01-08"])


def _filed(*rows):
    return pd.DataFrame(rows, columns=["symbol", "quarter", "filed"]).assign(quarter=lambda d: pd.to_datetime(d["quarter"]), filed=lambda d: pd.to_datetime(d["filed"]))


def test_a_result_is_answered_the_same_day_or_by_the_next_session():
    f = answered(_filed(("A", "2023-12-31", "2024-01-02 11:00"), ("B", "2023-12-31", "2024-01-02 15:30"), ("C", "2023-12-31", "2024-01-03 18:00"),
                        ("D", "2023-12-31", "2024-01-06 12:00"), ("E", "2023-12-31", "2024-01-08 16:00")), DAYS)
    assert dict(zip(f["symbol"], f["on"].dt.day)) == {"A": 2, "B": 3, "C": 5, "D": 8}        # E: no session has answered it yet


def test_the_hour_is_the_announcements_not_the_data_files():
    """Greaves, 29 October 2026: told at 14:42, the data file came at 19:47 (F107, S397)."""
    said = pd.DataFrame([
        ("GREAVESCOT", "2026-10-22 10:00", "Board Meeting Intimation", "to consider and approve the financial results for the period ended September 30, 2026"),
        ("GREAVESCOT", "2026-10-29 14:42:07", "Outcome of Board Meeting", "Greaves Cotton Limited has submitted to the Exchange, the financial results for the period ended September 30, 2026."),
        ("GREAVESCOT", "2026-10-29 15:10", "Press Release", "press release on the financial results for the quarter ended 30th September, 2026"),
        ("GREAVESCOT", "2026-10-01 09:00", "Updates", "revised financial results for the period ended June 30, 2026"),
        ("LATE", "2026-10-30 18:50", "Outcome of Board Meeting", "the financial results for the period ended September 30, 2026."),
        ("OTHER", "2026-10-15 12:00", "Outcome of Board Meeting", "financial results for the period ended June 30, 2026"),
        ("PLAIN", "2026-10-10 12:00", "Outcome of Board Meeting", "Outcome of Board Meeting held on October 10, 2026."),
        ("PLAIN", "2026-10-28 12:00", "Outcome of Board Meeting", "Outcome of Board Meeting held on October 28, 2026."),
        ("PAPER", "2026-10-29 09:00", "Copy of Newspaper Publication", "financial results for the period ended September 30, 2026")], columns=["symbol", "at", "type", "text"])
    said["at"] = pd.to_datetime(said["at"], format="mixed")
    filed = _filed(*((s, "2026-09-30", at) for s, at in (("GREAVESCOT", "2026-10-29 19:47"), ("LATE", "2026-10-30 18:39"), ("OTHER", "2026-10-29 19:00"), ("PLAIN", "2026-10-28 20:00"), ("PAPER", "2026-10-29 19:00"))))
    got = news_hours(filed, said).set_index("symbol")["news"]
    assert got["GREAVESCOT"] == pd.Timestamp("2026-10-29 14:42:07") and got["LATE"] == pd.Timestamp("2026-10-30 18:39")       # the file was the news
    assert got["PLAIN"] == pd.Timestamp("2026-10-28 12:00") and got[["OTHER", "PAPER"]].isna().all()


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
    assert 17.5 < told["moved"] < 21.5 and told["other"] < 5            # 19 and 3 of 100 by the hour the news came (S397); by the data files' hour it was 17
    assert past_prices.results_day(tmp_path / "missing.json") is None
