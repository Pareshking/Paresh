"""S461, 2 January 2027: the exchange's list has a new share only once it is admitted to trading. Granules had 27.28 crore shares in its filing of 30
September 2026 and 24.78 in the list of 1 January 2027: its page said that its founders hold fewer shares than a year ago, and its value was a tenth short."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest

from scripts import collect_filed_shares as job
from src.loaders import share_counts as sc

T = pd.Timestamp
LIST = [(T("2023-12-29"), 24.24), (T("2026-03-30"), 24.78)]
OWN = [(T("2025-09-30"), 24.24, 24.24), (T("2026-09-30"), 27.28, 27.28)]


@pytest.fixture
def files(tmp_path):
    hand, seen, filed = tmp_path / "counts.csv", tmp_path / "share_changes.csv", tmp_path / "shares_filed.csv"
    hand.write_text("ticker,from,shares,not_before,source\nGRANULES,2023-12-29,242400000,2023-03-31,nse_cap_file\nGRANULES,2026-03-30,247800000,2026-02-27,nse_daily\n"
                    "TCS,2026-03-30,3618087518,2026-02-27,nse_daily\n", encoding="utf-8")
    seen.write_text("date,symbol,shares,before\n", encoding="utf-8")
    filed.write_text("symbol,date,shares,paid,filed\nGRANULES,2025-09-30,242400000,242400000,2025-10-06\nGRANULES,2026-09-30,272800000,272800000,2026-10-09\n"
                     "TCS,2026-09-30,3618087518,3618087518,2026-10-10\nNOBODY,2026-09-30,5,5,2026-10-10\n", encoding="utf-8")
    return {"by_hand": hand, "changes": seen, "filed": filed}


def test_the_company_s_own_number_counts_from_its_filing_on():
    assert sc.joined(LIST, OWN) == [*LIST, (T("2026-09-30"), 27.28)]
    assert sc.joined(LIST, OWN[:1]) == LIST                      # a filing that agrees changes nothing


@pytest.mark.parametrize(("later", "now"), [
    (25.3, 27.28),          # a part of the new shares is admitted: that is not the number of all
    (27.28, 27.28),         # all of them
    (27.9, 27.9),           # more new shares
    (136.4, 136.4),         # one share became five
    (4.96, 4.96),           # five shares became one
])
def test_when_the_list_takes_over_again(later, now):
    assert sc.on(sc.joined([*LIST, (T("2026-12-30"), later)], OWN), "2027-01-01") == now


def test_shares_bought_back_and_a_later_filing_that_agrees_with_the_list():
    fewer = [(T("2026-09-30"), 24.0, 24.0)]
    assert sc.on(sc.joined(LIST, fewer), "2027-01-01") == 24.0
    assert sc.on(sc.joined([*LIST, (T("2026-11-30"), 23.9)], fewer), "2027-01-01") == 23.9
    assert sc.on(sc.joined(LIST, [*OWN, (T("2026-12-31"), 24.78, 24.78)]), "2027-01-01") == 24.78


def test_partly_paid_shares_are_no_difference_and_a_slip_counts_for_nothing():
    """The list has the fully paid ones alone (Spandana); a filing of ten times the list is of another size of share."""
    assert sc.joined(LIST, [(T("2026-09-30"), 26.0, 24.78)]) == LIST
    assert sc.joined(LIST, [(T("2026-09-30"), 247.8, 247.8)]) == LIST
    assert sc.joined([], OWN) == []


def test_by_company_and_the_value(files):
    assert sc.by_company(**files)["GRANULES"][-1] == (T("2026-09-30"), 27.28)
    assert set(sc.by_company(**files)) == {"GRANULES", "TCS"}
    assert sc.by_company(until="2026-09-29", **files)["GRANULES"][-1][1] == 24.78
    assert sc.times_the_list("2027-01-01", **files) == {"GRANULES": pytest.approx(27.28 / 24.78)}
    assert sc.times_the_list("2026-09-29", **files) == {}
    assert sc.totals(files["filed"])["GRANULES"][T("2025-09-30")] == 24.24


def test_without_the_file_the_list_counts_alone(files, tmp_path, caplog):
    files["filed"] = tmp_path / "not_there.csv"
    assert sc.by_company(**files)["GRANULES"][-1][1] == 24.78 and sc.times_the_list("2027-01-01", **files) == {} and sc.totals(files["filed"]) == {}


def test_a_list_has_each_value_by_the_company_s_own_number(monkeypatch):
    from src.newlook.lib import systems
    monkeypatch.setattr(sc, "times_the_list", lambda day: {"GRANULES": 1.1})
    r = pd.DataFrame({"Symbol": ["TCS", "GRANULES"], "Market Cap (Cr)": [1000.0, 20274.0], "Rank": [1, 2]})
    px = pd.DataFrame({"TCS": [1.0]}, index=[T("2027-01-01")])
    got = systems.own_values(r, px)
    assert got["Market Cap (Cr)"].tolist() == [1000.0, pytest.approx(22301.4)] and got["Rank"].tolist() == [1, 2]
    assert r["Market Cap (Cr)"].tolist() == [1000.0, 20274.0]                      # app.py's own list is not written into: the earlier pages read it
    assert systems.own_values(r, None) is r


def _ground(**x):
    return SimpleNamespace(**{"inputs": SimpleNamespace(counts={"GRANULES": sc.joined(LIST, OWN)}, steps={}, shares_now={"GRANULES": 24.78}), "totals": {"GRANULES": {T("2026-09-30"): 27.28}},
                              "all": SimpleNamespace(day=T("2027-01-01")), **x})


def _owners(then: float, now: float) -> dict:
    each = [{"on": T(d), "of": (v, 14.0, 17.0, 100 - v - 31), "holders": 1} for d, v in (("2025-09-30", then), ("2026-09-30", now))]
    return {"each": each, "was": each[0], "now": each[1], "year": True}


def test_granules_founders_hold_more_shares_not_fewer():
    from src.newlook.figures import stock
    many = stock._owners_of(_ground(), "GRANULES", _owners(38.81, 37.39))
    assert many == pytest.approx([24.24, 27.28])
    assert many[1] * .3739 > many[0] * .3881 * 1.05          # 10.20 crore after 9.41
    # by the list alone: 9.27 after 9.41
    ground = _ground(totals={})
    ground.inputs.counts = {"GRANULES": LIST}
    was = stock._owners_of(ground, "GRANULES", _owners(38.81, 37.39))
    assert was[1] * .3739 < was[0] * .3881


def test_a_filing_far_from_the_list_still_has_its_number():
    """Ashika: 1,808 crore by the exchange, 2,989 by the company; the guard for a company just listed took its number away."""
    from src.newlook.figures import stock
    ground = _ground()
    ground.inputs.counts, ground.totals = {"GRANULES": [(T("2023-12-29"), 24.24), (T("2026-09-30"), 40.0)]}, {"GRANULES": {T("2026-09-30"): 40.0}}
    assert stock._owners_of(ground, "GRANULES", _owners(38.81, 30.0)) == pytest.approx([24.24, 40.0])


def test_the_totals_of_a_filing():
    line = lambda what, part, v: (what, "", "", part, v)  # noqa: E731
    everybody = [line("NumberOfShares", job.ALL, "272779827"), line("NumberOfFullyPaidUpEquityShares", job.ALL, "272779827"), line("NumberOfShares", "IndianMember", "101139553")]
    assert job.total(everybody) == (272779827.0, 272779827.0)
    assert job.total(everybody[:1]) == (272779827.0, 272779827.0)
    assert job.total(everybody[2:]) is None and job.total([line("NumberOfShares", job.ALL, "none")]) is None


def test_the_last_filing_of_a_day_counts():
    d = job.tidy(pd.DataFrame([["A", "2026-09-30", 10, 10, "2026-10-20"], ["A", "2026-09-30", 11, 11, "2026-11-02"], ["B", "", 5, 5, "2026-10-20"]], columns=job.COLUMNS))
    assert d.values.tolist() == [["A", "2026-09-30", 11, 11, "2026-11-02"]]


def test_whose_filings_between_are_worth_reading():
    held = {"SAME": [(T("2020-01-01"), 1.0)], "LATE": [(T("2020-01-01"), 1.0)], "MOVED": [(T("2020-01-01"), 1.0), (T("2026-06-30"), 1.2)]}
    row = lambda s, d, n: [s, d, n, n, "2026-10-20"]  # noqa: E731
    d = job.tidy(pd.DataFrame([row("SAME", "2025-09-30", 1e7), row("SAME", "2026-09-30", 1e7), row("LATE", "2025-09-30", 1e7), row("LATE", "2026-09-30", 1.1e7),
                               row("MOVED", "2025-09-30", 1e7), row("MOVED", "2026-09-30", 1.2e7), row("NEW", "2026-09-30", 1e7)], columns=job.COLUMNS))
    assert job.unsure(d, held) == {"LATE", "MOVED", "NEW"}


def test_every_page_with_a_list_names_the_file():
    from src.newlook.lib import version
    assert {"reference/nse/shares_filed.csv", "share_changes.csv"} <= set(version.LISTS)
