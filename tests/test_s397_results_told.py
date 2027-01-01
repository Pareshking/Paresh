"""S397: the first hour each quarter's results were told, the file, and the night that carries it on."""
from __future__ import annotations

from datetime import date

import pandas as pd

from scripts import collect_results_told as crt
from src.loaders import results_told as rt


def said(*rows):
    d = pd.DataFrame(rows, columns=["symbol", "at", "type", "text"])
    d["at"] = pd.to_datetime(d["at"], format="mixed")
    return d


SAID = said(("A", "2026-10-29 14:42:07", "Outcome of Board Meeting", "has submitted to the Exchange, the financial results for the period ended September 30, 2026."),
            ("A", "2026-10-29 15:10:00", "Press Release", "press release on financial results"),
            ("A", "2026-11-20 10:00:00", "Updates", "financial results for the quarter ended 30th June, 2025"),
            ("A", "2026-11-25 10:00:00", "Updates", "financial results for the quarter ended 30th June, 2026"),
            ("B", "2010-10-29 20:31:57", "Financial Result Updates", "Limited has submitted to the Exchange the Standalone Financial Results for the period ended September 30,2010."),
            ("C", "2026-08-02 09:00:00", "Press Release", "Results for the quarter, a record"),
            ("D", "2026-11-02 09:00:00", "Trading Window", "closed until the financial results"),
            ("E", "2026-11-02 09:00:00", "Outcome of Board Meeting", "Outcome of Board Meeting held on November 2, 2026"))


def test_the_first_hour_of_each_quarter():
    d = rt.by_quarter(SAID)
    assert [(r.symbol, f"{r.quarter:%Y-%m}", f"{r.told:%d %H:%M}") for r in d.itertuples()] == [("A", "2026-06", "25 10:00"), ("A", "2026-09", "29 14:42"), ("B", "2010-09", "29 20:31"), ("C", "2026-06", "02 09:00")]


def test_a_night_adds_what_came_and_keeps_the_first_hour(tmp_path, capsys):
    f = tmp_path / "told.csv"
    f.write_text(crt.packed(rt.by_quarter(SAID)).to_csv(index=False), encoding="utf-8")
    assert f.read_text(encoding="utf-8").splitlines() == ["symbol,quarter,told", "A,2026-06,2026-11-25 10:00", "A,2026-09,2026-10-29 14:42", "C,2026-06,2026-08-02 09:00"]
    asked = []
    new = [{"symbol": "E", "isin": "", "at": "27-Nov-2026 16:00:00", "out": "", "type": "Outcome of Board Meeting", "text": "financial results for the period ended September 30, 2026", "file": ""},
           {"symbol": "A", "isin": "", "at": "27-Nov-2026 16:00:00", "out": "", "type": "Updates", "text": "financial results for the period ended September 30, 2026", "file": ""}]
    rows = crt.lately(crt.unpacked(f), date(2026, 11, 28), ask=lambda a, b: asked.append((a, b)) or new, wait=0)
    assert asked == [(date(2026, 11, 25), date(2026, 11, 28))] and crt.packed(rows)["told"].tolist() == ["2026-11-25 10:00", "2026-10-29 14:42", "2026-08-02 09:00", "2026-11-27 16:00"]

    def refuse(a, b):
        raise ValueError("no")
    assert crt.lately(crt.unpacked(f), date(2026, 11, 28), ask=refuse, wait=0) is None and crt.lately(crt.unpacked(f), date(2027, 6, 1), ask=refuse, wait=0) is None
    assert len(rt.read(pd.Timestamp("2026-12-31"), f)) == 3 and rt.read(pd.Timestamp("2027-12-31"), f).empty and rt.read(pd.Timestamp("2026-12-31"), tmp_path / "no.csv").empty
    assert rt.read(pd.Timestamp("2026-11-01"), f)["symbol"].tolist() == ["A", "C"]            # what came later is not known yet


def test_the_session_that_answers():
    days = pd.DatetimeIndex(["2026-10-28", "2026-10-29", "2026-10-30", "2026-11-02"])
    at = pd.Series(pd.to_datetime(["2026-10-29 15:29", "2026-10-29 15:30", "2026-10-31 12:00", "2026-11-02 16:00"]))
    assert [None if d != d else d.day for d in rt.answered(at, days)] == [29, 30, 2, None]
