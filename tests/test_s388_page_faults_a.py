"""S388, faults found by fresh eyes on Market, Indices, Sectors and the Guide before they went live: days and files other than the ones they were
built on. One test per fault, each on figures made for it."""
from __future__ import annotations


import pandas as pd

T = pd.Timestamp


# ── the first results of the next quarter ─────────────────────────────────────

def _ahead(monkeypatch, *rows):
    from src.engine import results_calendar as rc
    from src.newlook.figures import market
    cal = pd.DataFrame([(f"S{i}", T(d), 1, told) for i, (d, told) in enumerate(rows)], columns=["symbol", "date", "results", "detail"])
    monkeypatch.setattr(rc, "load", lambda: cal)
    return market.results_ahead(T("2026-12-31"), T("2026-09-30"))


def test_the_first_results_are_of_the_quarter_their_notice_names(monkeypatch):
    """The calendar of 31 December 2026, notices as they stand there, cut at 140 letters."""
    late = [("2027-01-01", "To consider and approve the financial results for the period ended September 30, 2026"),
            ("2027-01-07", "To consider and approve the Unaudited Financial Results of the Company for the quarter and half year ended Septe")]
    first = ("2027-01-06", "To consider and approve the unaudited financial results for the quarter ended December 31, 2026")
    other = [("2027-01-07", "results of the Company for the Third quart"), ("2027-01-11", "Limited has informed the Exchange about Board Meeting to be held on January 11, 2027")]
    assert _ahead(monkeypatch, *late, first, *other) == "2027-01-06"
    assert _ahead(monkeypatch, *late, ("2027-01-08", "for the quarter and nine months ended 31st Decem"), *other) == "2027-01-08"
    # one that names no quarter counts from the tenth day on, and one that names an earlier one never
    assert _ahead(monkeypatch, *late, *other) == "2027-01-11"
    assert _ahead(monkeypatch, *late, ("2027-01-20", "for the year ended December 31, 2025"), ("2027-01-25", None)) == "2027-01-25"
    assert _ahead(monkeypatch, *late) is None
