"""S397: the exchange's announcements with their hours, read once."""
from __future__ import annotations

from datetime import date

import pytest

from scripts import collect_announcements as ca

ROW = {"symbol": "greavescot", "sm_isin": "INE224A01026", "an_dt": "29-Oct-2026 14:42:07", "exchdisstime": "29-Oct-2026 14:42:09", "desc": "Outcome of Board  Meeting",
       "attchmntText": "has submitted to the Exchange, the\nfinancial results", "attchmntFile": "https://nsearchives.nseindia.in/corporate/GREAVESCOT_29102026144207_x.pdf"}


def test_the_windows_cover_every_day_once():
    w = ca.windows(date(2026, 1, 1), date(2026, 1, 12))
    assert w == [(date(2026, 1, 1), date(2026, 1, 5)), (date(2026, 1, 6), date(2026, 1, 10)), (date(2026, 1, 11), date(2026, 1, 12))]


def test_a_row_keeps_its_hour_and_the_end_of_its_address():
    d = ca.frame(ca.rows_of([ROW, ROW, {**ROW, "an_dt": "", "symbol": "X"}, {**ROW, "an_dt": "06-Aug-2002 00:00:00", "exchdisstime": None}]))
    assert list(d["at"].dt.year) == [2002, 2026] and d["out"].isna().tolist() == [True, False]
    r = d.iloc[1]
    assert (r["symbol"], r["type"], r["text"], r["file"]) == ("GREAVESCOT", "Outcome of Board Meeting", "has submitted to the Exchange, the financial results", "GREAVESCOT_29102026144207_x.pdf")


def test_an_answer_that_could_be_cut_short_is_asked_again_day_by_day(monkeypatch):
    from scripts import collect_results_calendar as crc
    asked = []
    monkeypatch.setattr(crc, "_get_json", lambda s, url, p: asked.append((p["from_date"], p["to_date"])) or [ROW] * (1000 if p["from_date"] != p["to_date"] else 7))
    monkeypatch.setattr(ca.time, "sleep", lambda s: None)
    assert len(ca.read(None, date(2026, 10, 26), date(2026, 10, 30))) == 35 and len(asked) == 6
    monkeypatch.setattr(crc, "_get_json", lambda s, url, p: {"error": "no"})
    with pytest.raises(ValueError):
        ca.read(None, date(2026, 10, 26), date(2026, 10, 30))
