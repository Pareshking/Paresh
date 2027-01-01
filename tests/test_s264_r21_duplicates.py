"""S264 round 21: six duplicates made one (C02-001, C02-004, C08-015, C08-023, C11-007, C11-008).

Each test fails on the code before the round and passes after it."""
from __future__ import annotations

import importlib.util
import inspect
import re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"r21_{name}", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- C02-001: data/benchmarks.csv has one reader in the app, behind the pack -------------------------------------
def test_benchmarks_csv_has_one_reader_behind_the_pack():
    assert importlib.util.find_spec("src.loaders.index_levels") is None
    # The file's name is written in one module of the app; the pack's list and the dataset register name its path.
    named = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "src").rglob("*.py")
                   if '"benchmarks.csv"' in p.read_text(encoding="utf-8") and p != ROOT / "src/newlook/lib/version.py")    # hashes it, reads no row
    assert named == ["src/loaders/benchmark_store.py"]
    from src.loaders import benchmark_store
    assert "_pack(path)" in inspect.getsource(benchmark_store.read)
    from src.ui.views import dashboard_home_view, market_view
    assert "from src.loaders.index_levels" not in inspect.getsource(market_view)
    assert "fetch_benchmark_history(period=\"max\")" in inspect.getsource(market_view.render_market_view)
    assert "bench" not in dashboard_home_view.FILES
    assert "benchmark_store.read()" in inspect.getsource(dashboard_home_view)


# ---- C02-004: one window return ----------------------------------------------------------------------------------
def test_one_window_return_in_one_module():
    from src.engine import dashboard_insights as di
    from src.engine import peer_index as pi
    from src.loaders import benchmark_indices as bi
    assert di.window_return is pi.window_return and bi.window_return is pi.window_return
    for mod in (di, bi):
        assert "def window_return" not in inspect.getsource(mod)


def test_window_return_reads_an_unsorted_series_with_holes():
    from src.engine.peer_index import window_return
    s = pd.Series([100.0, np.nan, 110.0, 121.0],
                  index=pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06", "2026-01-07"]))
    shuffled = s.iloc[[3, 0, 2, 1]]
    start, end = pd.Timestamp("2026-01-05"), pd.Timestamp("2026-01-07")
    # On or before 5 Jan is 2 Jan's 100 (5 Jan has no close); 7 Jan is 121.
    assert window_return(shuffled, start, end) == pytest.approx(0.21)
    assert window_return(shuffled, start, end, as_percent=True) == pytest.approx(21.0)
    assert window_return(None, start, end) is None
    assert window_return(s, pd.Timestamp("2025-12-31"), end) is None            # before the first close
    assert window_return(s * 0, start, end) is None                              # a zero start


# ---- C08-015: Actions and the Dashboard count sessions with datasets.sessions_between ------------------------------
@pytest.mark.parametrize("a, b, n", [
    ("2026-10-12", "2026-10-30", 13),          # over Dussehra, 20 Oct
    ("2026-10-12 15:40", "2026-10-30", 13),    # an as_of with a time of day
    ("2026-10-19", "2026-10-21", 1),
    ("2026-11-06", "2026-11-11", 3),           # Diwali-Balipratipada, 10 Nov, and 8 Nov's Muhurat (S264 C02-017)
    ("2026-12-24", "2026-12-28", 1),           # Christmas and a weekend
    ("2026-12-03", "2026-12-03", 0),
    ("2026-12-30", "2026-12-03", 0),
])
def test_actions_and_dashboard_count_sessions_with_one_rule(a, b, n):
    from src.core.datasets import sessions_between
    from src.ui.views import actions_page, actions_view, dashboard_home_view
    assert not hasattr(actions_view, "_sessions_between") and not hasattr(actions_view, "_session")
    for mod in (actions_page, dashboard_home_view):
        src = inspect.getsource(mod)
        assert "from src.core.datasets import sessions_between" in src and "_sessions_between" not in src
    assert sessions_between(pd.Timestamp(a), pd.Timestamp(b)) == n


# ---- C08-023: the month grid's Year cells are section 3's figures --------------------------------------------------
def _year_cells(grid: str) -> list[str]:
    return re.findall(r"<b>([^<]*)</b></td></tr>", grid)


def test_month_grid_year_cells_come_from_the_years_table():
    from src.ui import formats as fmt
    from src.ui.views import backtest_view as bv
    # June is missing, as backtest_page.months drops a month the benchmark has no close for; the year does not.
    idx = pd.period_range("2025-01", "2025-12", freq="M").to_timestamp(how="end").normalize()
    m = pd.DataFrame({"rule": 0.01, "bench": 0.005}, index=idx).drop(pd.Timestamp("2025-06-30"))
    yt = pd.DataFrame([{"year": 2025, "months": 12, "first_month": 1, "last_month": 12, "rule": 0.30, "n500": 0.10,
                        "uidx": 0.05}])
    assert _year_cells(bv.months_grid(m, "Nifty 500", years=yt, bench_col="n500")) == ["+30.0%", "+10.0%", "+20.0"]
    assert _year_cells(bv.months_grid(m, "Nifty 100", years=yt, bench_col="uidx")) == ["+30.0%", "+5.0%", "+25.0"]
    assert _year_cells(bv.months_grid(m, years=yt.iloc[0:0])) == [fmt.DASH] * 3
    assert 'months_grid(f["monthly"], bm, years=yt, bench_col=bc)' in inspect.getsource(bv.section_years)


# ---- C11-007: the Total Market collector asks only for days NSE can have traded, and a failed day is a warning ----
def test_total_market_collector_skips_holidays_and_the_days_before_launch(tmp_path):
    c = _script("collect_nse_total_market")
    assert date(2021, 10, 14) == c.FIRST
    f = pd.read_csv(ROOT / "data" / "nse_total_market.csv", parse_dates=["date"])
    assert f["date"].min() == pd.Timestamp(c.FIRST)
    none = tmp_path / "missing.parquet"
    days = c.sessions_to_try(date(2026, 10, 19), date(2026, 10, 23), none)
    assert days == list(pd.to_datetime(["2026-10-19", "2026-10-21", "2026-10-22", "2026-10-23"]))   # not Dussehra
    days = c.sessions_to_try(date(2025, 8, 14), date(2025, 12, 26), none)
    assert pd.Timestamp("2025-08-15") not in days and pd.Timestamp("2025-12-25") not in days   # fixed holidays
    # A day NSE's index history holds is asked for whatever a list says.
    hist = tmp_path / "h.parquet"
    pd.DataFrame({"date": pd.to_datetime(["2026-10-20"]), "key": "nifty_50", "close": 1.0}).to_parquet(hist)
    assert pd.Timestamp("2026-10-20") in c.sessions_to_try(date(2026, 10, 19), date(2026, 10, 23), hist)


def _ntm_file(d: pd.Timestamp) -> bytes:
    head = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
            "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")
    rows = "".join(f"Nifty Other {i},{d:%d-%m-%Y},1,1,1,100,1,1,1,1,1,1,1\n" for i in range(20))
    return (head + rows + f"Nifty Total Market,{d:%d-%m-%Y},1,1,1,{14000 + d.day}.5,1,1,1,1,21.6,3.77,1.41\n").encode()


def test_one_failed_day_is_a_warning_and_the_rest_are_written(tmp_path, monkeypatch, capsys):
    import requests

    c = _script("collect_nse_total_market")
    days = list(pd.to_datetime(["2026-10-19", "2026-10-21", "2026-10-22", "2026-10-23"]))
    out = tmp_path / "nse_total_market.csv"
    monkeypatch.setattr(c, "OUT", out)
    monkeypatch.setattr(c, "sessions_to_try", lambda first, last, *a, **k: days)
    monkeypatch.setattr(c, "check", lambda frame: [])
    monkeypatch.setattr(c.time, "sleep", lambda s: None)

    class Answer:
        status_code = 200

        def __init__(self, content: bytes):
            self.content = content

    def get(url, **kw):
        d = next(x for x in days if f"{x:%d%m%Y}" in url)
        if d == days[1]:
            raise requests.Timeout("read timed out")
        if d == days[2]:
            return Answer(b"not,a,file\n" * 200)          # a page that is not NSE's file
        return Answer(_ntm_file(d))

    monkeypatch.setattr(requests, "get", get)
    assert c.main([]) == 0                            # the other days were written: daily_sync must not say "NOT updated"
    said = capsys.readouterr().out
    assert "::warning::Nifty Total Market: 21 Oct 2026 not fetched (Timeout" in said
    assert "::warning::Nifty Total Market: 22 Oct 2026 not fetched (KeyError" in said
    got = pd.read_csv(out, parse_dates=["date"])
    assert list(got["date"]) == [days[0], days[3]] and list(got["close"]) == [14019.5, 14023.5]
    # Days failed and nothing new to write: exit 2, and the workflow's "NOT updated" is true.
    monkeypatch.setattr(requests, "get", lambda url, **kw: (_ for _ in ()).throw(requests.Timeout("read timed out")))
    assert c.main([]) == 2
    # Every day answered: exit 0.
    monkeypatch.setattr(requests, "get", lambda url, **kw: Answer(
        _ntm_file(next(x for x in days if f"{x:%d%m%Y}" in url))))
    assert c.main([]) == 0
    assert len(pd.read_csv(out)) == 4


# ---- C11-008: the results calendar's date is the app's IST date --------------------------------------------------
def test_results_calendar_uses_the_apps_ist_today():
    from src.core import market_time
    crc = _script("collect_results_calendar")
    assert crc.ist_today is market_time.ist_today
    before = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    got = crc.ist_today()
    after = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    assert type(got) is date and got in (before, after)
