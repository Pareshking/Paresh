"""S389, rows 17 and 19: the days results came a year ago, asked for once and carried on every night; when half the companies had reported."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import collect_results_calendar as crc  # noqa: E402
import collect_results_days as crd  # noqa: E402
from src.loaders import results_days as rd  # noqa: E402
from src.newlook.figures import indices, watchlist  # noqa: E402

T = pd.Timestamp
TODAY = date(2026, 12, 31)


def meeting(symbol, day, purpose="Financial Results", text="to approve the results"):
    return {"bm_symbol": symbol, "bm_date": f"{T(day):%d-%b-%Y}", "bm_purpose": purpose, "bm_desc": text}


def test_a_day_with_two_matters_keeps_the_one_on_results():
    d = crc.normalise([], [meeting("HERO", "2026-02-05", "Dividend", "3rd dividend"), meeting("HERO", "2026-02-05"), meeting("ONLY", "2026-02-05", "Dividend")])
    assert dict(zip(d["symbol"], d["results"])) == {"HERO": 1, "ONLY": 0} and len(d) == 2


def test_a_year_is_asked_for_a_month_at_a_time_and_whole_or_not_at_all():
    asked = []

    def get(a, b):
        asked.append((a, b))
        return [meeting(s, a) for s in "ABC"] + [meeting("LATE", b), meeting("FUNDS", a, "Fund Raising"), meeting("OUT", "2020-01-01")]
    got = crd.year_back(TODAY, get, 0)
    assert asked[0][0] == date(2025, 11, 26) and asked[-1][1] == TODAY and all((b - a).days <= 29 for a, b in asked) and len(asked) == 14
    assert all((y[0] - x[1]).days == 1 for x, y in zip(asked, asked[1:])) and set(got["symbol"]) == {"A", "B", "C", "LATE"}

    def refused(a, b):
        raise crc.CalendarError("HTTP 403")
    assert crd.year_back(TODAY, refused, 0) is None and crd.year_back(TODAY, lambda a, b: [], 0) is None


def test_the_file_goes_on_from_the_night_s_calendar(tmp_path, monkeypatch):
    out, cal = tmp_path / "results_days.csv", tmp_path / "results_calendar.csv"
    monkeypatch.setattr(crd, "OUT", out)
    monkeypatch.setattr(crc, "OUT", cal)
    monkeypatch.setattr(crd, "ist_today", lambda: TODAY)
    monkeypatch.setattr(crd, "LEAST_YEAR", 3)
    pd.DataFrame([["A", "2026-12-30", 1, "held"], ["A", "2027-01-29", 1, "calendar"], ["B", "2026-12-30", 0, "held"]], columns=["symbol", "date", "results", "source"]).to_csv(cal, index=False)
    monkeypatch.setattr(crd, "year_back", lambda today: None)
    assert crd.main() == 1 and not out.exists()                                             # the exchange did not answer: nothing is written
    year = pd.DataFrame([["A", "2025-12-01"], ["A", "2026-11-20"], ["B", "2026-01-31"], ["OLD", "2025-01-01"]], columns=["symbol", "date"])
    monkeypatch.setattr(crd, "year_back", lambda today: year)
    assert crd.main() == 0 and out.read_text() == "symbol,days\nA,2025-12-01 2026-11-20 2026-12-30\nB,2026-01-31\n"
    monkeypatch.setattr(crd, "year_back", lambda today: pytest.fail("asked again though the file is whole"))
    assert crd.main() == 0


@pytest.fixture
def file(tmp_path, monkeypatch):
    from src.loaders import app_pack
    monkeypatch.setattr(app_pack, "resolve", lambda p: p)
    f = tmp_path / "d.csv"
    f.write_text("symbol,days\nA,2025-12-01 2026-01-29 2026-04-20 2026-11-20\nB,2026-01-31 2026-02-06\nC,2026-02-07 2026-12-30\nLONG,2026-06-30\n")
    return f


def test_the_day_a_year_ago(file):
    held = rd.read(T("2026-12-31"), file)
    got = rd.a_year_ago(held, T("2026-12-31"))
    assert got == {"A": T("2026-01-29"), "B": T("2026-02-06"), "C": T("2026-02-07")}         # put off by a week: the later day; over 100 days on: none
    assert rd.a_year_ago(held, T("2027-02-01"))["A"] == T("2026-04-20")                      # this season's has gone by: the next one's
    assert rd.read(T("2026-12-31"), file.with_name("none.csv")) == {} and rd.read(T("2027-06-01"), file) == {}           # stopped
    assert rd.read(T("2026-10-01"), file) == {}                                              # does not reach a year back
    file.write_text("nonsense\n1\n")
    assert rd.read(T("2026-12-31"), file) == {}


def test_when_half_had_reported(file):
    held = rd.read(T("2026-12-31"), file)
    assert rd.pace(held, ["A", "B", "C"], T("2026-12-31")) == {"half": T("2026-02-06"), "most": T("2026-02-07"), "n": 3, "of": 3}
    assert rd.pace(held, ["A", *"QRSTU"], T("2026-12-31")) is None and rd.pace(held, [], T("2026-12-31")) is None


def test_who_reads_it_and_what_they_say_without_it():
    assert "results_days.csv" in watchlist.FILES and "results_days.csv" in indices.FILES and not watchlist.NOT_HELD
    pages = ROOT / "static" / "newlook" / "pages"
    assert "The days on which results came a year before are not here yet." in (pages / "watchlist" / "page.js").read_text(encoding="utf-8")
    assert "last year half the companies had reported by" in (pages / "indices" / "page.js").read_text(encoding="utf-8")
