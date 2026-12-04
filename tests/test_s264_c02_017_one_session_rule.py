"""S264 C02-017: one answer to "which days are sessions" for counting them, `nse_calendar.sessions`.

Two callers (the freshness count `datasets.sessions_between` and the Dashboard's DII month check) built
`CustomBusinessDay(holidays=published_holidays())`, which counted the Muhurat evening of 8 Nov 2026 as closed and
the Budget Sunday of 1 Feb 2026 as no session, where `not_a_session` (the collectors, the rebalance calendar)
counts both. The Nano/> Rs 2,000 Cr list took a month's last weekday with no holiday check.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pandas as pd

from src.core.datasets import sessions_between
from src.engine import extra_universe as xu
from src.loaders import nse_calendar as cal

ROOT = Path(__file__).resolve().parents[1]


def test_sessions_take_holidays_out_and_announced_sessions_in():
    nov = cal.sessions("2026-11-06", "2026-11-11")
    assert pd.Timestamp("2026-11-08") in nov, "the Muhurat evening is a session"
    assert pd.Timestamp("2026-11-07") not in nov
    assert pd.Timestamp("2026-02-01") in cal.sessions("2026-01-30", "2026-02-02"), "the Budget Sunday"
    assert pd.Timestamp("2026-03-03") not in cal.sessions("2026-03-02", "2026-03-04"), "Holi"
    assert all(not cal.not_a_session(d) for d in cal.sessions("2026-01-01", "2026-12-31"))


def test_the_freshness_count_is_the_calendars():
    assert sessions_between("2026-11-06", "2026-11-09") == 2, "the Muhurat Sunday and Monday"
    assert sessions_between("2026-01-30", "2026-02-02") == 2, "the Budget Sunday and Monday"
    assert sessions_between("2026-03-02", "2026-03-04") == 1, "Holi is not one"
    assert sessions_between("2026-03-04", "2026-03-04") == 0


def test_the_lists_month_end_is_its_last_session():
    assert xu._last_session(2026, 12) == date(2026, 12, 31)
    assert xu._last_session(2026, 10) == date(2026, 10, 30), "31 Oct 2026 is a Saturday"
    last = cal.sessions("2026-01-01", "2026-12-31")
    for m in range(1, 13):
        assert xu._last_session(2026, m) == max(d for d in last if d.month == m).date()


def test_no_page_builds_its_own_session_calendar():
    offenders = []
    for path in list((ROOT / "src").rglob("*.py")) + [ROOT / "app.py"]:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"CustomBusinessDay\(|published_holidays", line.split("#", 1)[0]):
                offenders.append(f"{path.relative_to(ROOT)}:{n}")
    assert not offenders, offenders
