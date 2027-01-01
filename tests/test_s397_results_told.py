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


PLAIN = said(("M", "2022-10-28 14:01:57", "Outcome of Board Meeting", "Outcome of Board Meeting held on October 28, 2022"),                    # the news: a clear word a day later
             ("M", "2022-10-29 22:44:45", "General Updates", "approved the financial results for the quarter ended September 30, 2022"),
             ("N", "2022-11-10 15:20:00", "Outcome of Board Meeting", "Board meeting held on November 10, 2022"),                                # half an hour before the clear one: another matter
             ("N", "2022-11-10 15:50:00", "Outcome of Board Meeting", "financial results for the period ended September 30, 2022"),
             ("P", "2022-08-05 00:20:00", "Outcome of Board Meeting", "Board meeting held on August 4, 2022"),                                   # after midnight, and nothing clearer
             ("P", "2022-08-20 12:00:00", "Outcome of Board Meeting", "Board meeting held on August 20, 2022"),
             ("Q", "2022-08-05 12:00:00", "Outcome of Board Meeting", "Board Meeting held on 05-Aug-2022 to consider financial statements for the period ended June 2022"),
             ("R", "2022-08-05 12:06:14", "Outcome of Board Meeting", "Board meeting held on August 5, 2022 for adoption of Q1 results"))
TOLD = [("M", "28 14:01"), ("N", "10 15:50"), ("P", "05 00:20"), ("Q", "05 12:00"), ("R", "05 12:06")]


def test_a_bare_outcome_counts_where_a_meeting_on_results_is_known():
    """July to November 2022: two in three companies wrote only "Outcome of Board Meeting held on ..."."""
    met = pd.DataFrame({"symbol": ["M", "N", "P"], "day": pd.to_datetime(["2022-10-28", "2022-11-10", "2022-08-04"])})
    show = lambda d: [(r.symbol, f"{r.told:%d %H:%M}") for r in d.itertuples()]  # noqa: E731
    assert show(rt.by_quarter(PLAIN, met)) == TOLD
    assert show(rt.by_quarter(PLAIN)) == [("M", "29 22:44")] + [t for t in TOLD if t[0] in "NQR"]
    filed = pd.DataFrame([("M", "2022-09-30", "2022-10-29 10:00"), ("N", "2022-09-30", "2022-11-10 17:00"), ("P", "2022-06-30", "2022-08-05 11:00"), ("Q", "2022-06-30", "2022-08-05 11:30")],
                         columns=["symbol", "quarter", "filed"])
    filed[["quarter", "filed"]] = filed[["quarter", "filed"]].apply(pd.to_datetime)
    got = crt.packed(crt.behind(PLAIN, filed))
    assert got["told"].tolist() == ["2022-10-28 14:01", "2022-11-10 15:50", "2022-08-05 00:20", "2022-08-05 11:30", "2022-08-05 12:06"]       # Q: the data file came first


def test_the_calendar_says_which_meetings_were_on_results(tmp_path):
    f = tmp_path / "c.csv"
    f.write_text('symbol,date,purpose,results,detail,source\nA,2026-11-02,Financial Results,1,"x, y",held\nB,2026-11-03,Fund Raising,0,z,held\n', encoding="utf-8")
    assert crt.meetings(f).to_dict("list") == {"symbol": ["A"], "day": [pd.Timestamp("2026-11-02")]} and crt.meetings(tmp_path / "no.csv").empty


def test_no_quarter_of_the_years_behind_is_short():
    n = pd.read_csv(crt.OUT, dtype=str, keep_default_na=False).groupby("quarter").size()
    n = n[(n.index >= "2018-12") & (n.index <= "2026-09")]
    assert len(n) == 32 and (n > 1500).all() and (n / n.shift() > .9)[1:].all()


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
