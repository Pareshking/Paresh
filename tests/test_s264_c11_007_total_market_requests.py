"""S264 C11-007 (round 30): the Total Market collector no longer asks NSE every night for the 2021-2025 holidays its
holiday list does not cover. A weekday in such a year that neither NSE's index history nor data/benchmarks.csv holds
is not asked for; a day either holds still is."""
import importlib.util
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _collector():
    spec = importlib.util.spec_from_file_location("collect_ntm_r30", ROOT / "scripts" / "collect_nse_total_market.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    return c


def test_the_committed_file_leaves_nothing_to_ask_for_before_2026():
    c = _collector()
    have = set(pd.read_csv(ROOT / "data" / "nse_total_market.csv", parse_dates=["date"])["date"])
    asked = [d for d in c.sessions_to_try(c.FIRST, date(2025, 12, 31)) if d not in have]
    assert asked == [], f"{len(asked)} day(s) still asked for every night: {asked[:10]}"


def _records(tmp_path, history_days, benchmark_days):
    hist, bench = tmp_path / "h.parquet", tmp_path / "b.csv"
    pd.DataFrame({"date": pd.to_datetime(history_days), "key": "nifty_50", "close": 1.0}).to_parquet(hist)
    pd.DataFrame({"date": benchmark_days, "nifty500": 1.0, "nifty50": 1.0, "source": "ss"}).to_csv(bench, index=False)
    return hist, bench


def test_a_day_no_record_holds_is_skipped_only_in_a_year_the_holiday_list_does_not_cover(tmp_path):
    c = _collector()
    # 2023: NSE's history holds Mon, Wed, Fri; another source holds Tue as well (a gap in NSE's history on a real
    # session). Thursday is in neither: not asked.
    hist, bench = _records(tmp_path, ["2023-01-02", "2023-01-04", "2023-01-06"],
                           ["2023-01-02", "2023-01-03", "2023-01-04", "2023-01-06"])
    days = c.sessions_to_try(date(2023, 1, 2), date(2023, 1, 6), hist, bench)
    assert days == list(pd.to_datetime(["2023-01-02", "2023-01-03", "2023-01-04", "2023-01-06"]))
    # 2026 is on NSE's list: a day no record holds yet (a session still to collect) is asked for.
    hist, bench = _records(tmp_path, ["2026-10-19", "2026-10-23"], ["2026-10-19", "2026-10-23"])
    days = c.sessions_to_try(date(2026, 10, 19), date(2026, 10, 23), hist, bench)
    assert pd.Timestamp("2026-10-22") in days and pd.Timestamp("2026-10-20") not in days   # 20 Oct: Dussehra
    # Without the second record nothing is skipped on a guess.
    hist, _ = _records(tmp_path, ["2023-01-02", "2023-01-06"], ["2023-01-02"])
    days = c.sessions_to_try(date(2023, 1, 2), date(2023, 1, 6), hist, tmp_path / "missing.csv")
    assert len(days) == 5
