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


@pytest.mark.parametrize(("listed", "day", "says", "of_a_split"), [
    ([("2026-01-01", 10.0), ("2026-09-29", 20.0)], "2026-09-30", 10.0, True),        # free shares on the 29th: the old number, a day after
    ([("2026-01-01", 20.0), ("2026-10-06", 40.0)], "2026-09-30", 40.0, True),        # a split on 6 October: the new number, sent with the filing of the 30th
    ([("2026-01-01", 10.0), ("2026-09-01", 11.0)], "2026-09-30", 10.0, True),        # one free share for ten
    ([("2026-01-01", 100.0), ("2026-10-06", 20.0)], "2026-09-30", 20.0, True),       # five shares put together
    ([("2026-01-01", 10.0), ("2026-10-20", 12.43)], "2026-09-30", 12.43, False),     # new shares, admitted three weeks later
    ([("2026-01-01", 10.0), ("2026-04-01", 20.0)], "2026-09-30", 10.0, False),       # half the shares half a year after a split is something else
    ([("2026-01-01", 18.08)], "2026-09-30", 29.89, False),                           # Ashika
])
def test_a_filing_from_the_other_side_of_a_split_does_not_count(listed, day, says, of_a_split, files, monkeypatch):
    """Free shares on 29 September and a filing that still gave the old number: the company was worth half, and its founders held "fewer shares"."""
    monkeypatch.setattr(sc, "split_days", lambda: {"X": [T(listed[-1][0])]})
    held = [(T(d), n) for d, n in listed]
    assert sc.joined(held, [(T(day), says, says)]) == held if of_a_split else sc.on(sc.joined(held, [(T(day), says, says)]), day) == says
    files["by_hand"].write_text("ticker,from,shares\n" + "".join(f"X,{d},{n * 1e7:.0f}\n" for d, n in listed), encoding="utf-8")
    files["filed"].write_text(f"symbol,date,shares,paid,filed\nX,{day},{says * 1e7:.0f},{says * 1e7:.0f},2026-10-20\n", encoding="utf-8")
    assert bool(sc.totals(files["filed"], by_hand=files["by_hand"], changes=files["changes"])["X"]) is not of_a_split
    assert bool(sc.times_the_list("2027-01-01" if of_a_split else day, **files)) is not of_a_split


def test_new_shares_for_money_that_look_like_a_split_count(files, monkeypatch):
    """Capri Global: 112.124 crore filed for 17 December, 96.164 in the list. The ratio is 7/6 to a thousandth, so the filing was thrown away, and its
    founders read as holding fewer shares than a year ago (49.4 crore of 57.7); they hold as many. There was no split."""
    listed, filing = [(T("2025-06-30"), 96.164), (T("2026-12-30"), 112.226)], [(T("2026-12-17"), 112.124, 112.124)]
    assert sc._split(112.226, 96.164) and sc.on(sc.joined(listed, filing), "2026-12-20") == 96.164          # the days of splits not known: told by the ratio
    assert sc.on(sc.joined(listed, filing, splits=[]), "2026-12-20") == 112.124
    files["by_hand"].write_text("ticker,from,shares\n" + "".join(f"CGCL,{d:%Y-%m-%d},{n * 1e7:.0f}\n" for d, n in listed), encoding="utf-8")
    files["filed"].write_text("symbol,date,shares,paid,filed\nCGCL,2026-12-17,1121240000,1121240000,2026-12-24\n", encoding="utf-8")
    monkeypatch.setattr(sc, "split_days", lambda: {})
    assert sc.totals(files["filed"], by_hand=files["by_hand"], changes=files["changes"])["CGCL"] == {T("2026-12-17"): 112.124}


def test_the_days_of_splits_are_the_exchange_s(tmp_path):
    a = tmp_path / "actions.parquet"
    pd.DataFrame({"symbol": ["IRB", "IRB", "CGCL"], "kind": ["bonus", "dividend", "demerger"], "ex_date": ["2026-03-30", "2026-08-01", "2026-12-01"]}).to_parquet(a)
    log = tmp_path / "log.json"
    log.write_text('{"announced": {"rows": [{"symbol": "GNRL", "ex_date": "2026-11-05", "kinds": ["split"]}, {"symbol": "TCS", "ex_date": "2026-11-05", "kinds": ["rights"]}]}}', encoding="utf-8")
    assert sc.split_days(a, log) == {"IRB": [T("2026-03-30")], "GNRL": [T("2026-11-05")]}
    assert sc.split_days(tmp_path / "none.parquet", log) is None
    assert T("2026-03-30") in sc.split_days()["IRB"] and "CGCL" not in sc.split_days()


def test_shares_behind_receipts_abroad_are_in_the_exchange_s_value():
    """ICICI Bank: 16 of 100 of its shares stand behind receipts traded abroad. They are in the exchange's list and not among a filing's fully paid ones,
    so after a small issue its value would have been multiplied by 0.85 and not by 1.006."""
    def bank(*own):
        return list(sc._both([(T("2026-03-30"), 100.0)], list(own)))[-1][2]
    assert bank((T("2026-09-30"), 100.0, 84.0), (T("2026-12-20"), 100.6, 84.6)) == (100.6, 84.6, 100.6)
    assert bank((T("2026-09-30"), 104.0, 100.0), (T("2026-12-20"), 110.0, 106.0)) == (110.0, 106.0, 106.0)      # partly paid ones are not in the list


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


def test_a_filing_whose_own_note_takes_it_back_counts_for_nothing(files):
    """HMT files 120.41 crore shares and says beside it that the cut of 84.85 crore is not in them: its value would be two and a half times too large."""
    with open(files["by_hand"], "a", encoding="utf-8") as f:
        f.write("HMT,2025-09-30,470670740,2025-08-29,nse_daily\n")
    with open(files["filed"], "a", encoding="utf-8") as f:
        f.write("HMT,2026-09-30,1204091640,1204091640,2026-10-16\n")
    assert sc.by_company(**files)["HMT"][-1][1] == pytest.approx(47.067074)
    assert "HMT" not in sc.totals(files["filed"]) and "HMT" not in sc.times_the_list("2027-01-01", **files)
    assert sc.by_company(**files)["GRANULES"][-1][1] == 27.28


def test_a_list_has_each_value_by_the_company_s_own_number(monkeypatch):
    from src.newlook.lib import systems
    monkeypatch.setattr(sc, "beside_the_list", lambda day: {"GRANULES": (24.78, 27.258)})
    r = pd.DataFrame({"Symbol": ["TCS", "GRANULES"], "Market Cap (Cr)": [1000.0, 20274.0], "Rank": [1, 2]})
    px = pd.DataFrame({"TCS": [1.0], "GRANULES": [20274 / 24.78]}, index=[T("2027-01-01")])
    got = systems.own_values(r, px)
    assert got["Market Cap (Cr)"].tolist() == [1000.0, pytest.approx(22301.4)] and got["Rank"].tolist() == [1, 2]
    assert r["Market Cap (Cr)"].tolist() == [1000.0, 20274.0]                      # app.py's own list is not written into: the earlier pages read it
    assert systems.own_values(r, None) is r
    # the evening the exchange takes up the missing shares: its value has them, our copy of its list not yet
    that = r.assign(**{"Market Cap (Cr)": [1000.0, 27.258 * 20274 / 24.78]})
    assert systems.own_values(that, px) is that
    assert systems.own_values(r, px[["TCS"]])["Market Cap (Cr)"].tolist() == [1000.0, pytest.approx(22301.4)]          # no close of that day: as before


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
    assert job.total([*everybody, line("NumberOfShares", job.ALL, "9")]) is None and job.total([*everybody, everybody[0]]) == (272779827.0, 272779827.0)
    assert job.total(everybody[2:]) is None and job.total([line("NumberOfShares", job.ALL, "none")]) is None


def test_the_last_filing_of_a_day_counts():
    d = job.tidy(pd.DataFrame([["A", "2026-09-30", 10, 10, "2026-10-20"], ["A", "2026-09-30", 11, 11, "2026-11-02"], ["B", "", 5, 5, "2026-10-20"]], columns=job.COLUMNS))
    assert d.values.tolist() == [["A", "2026-09-30", 11, 11, "2026-11-02"]]


def test_a_quarter_nobody_has_filed_for_yet_is_empty():
    """31 December on 2 January: the read ended with a KeyError there, and the quarters before it were not asked for."""
    assert job.of_day([{"symbol": "A", "date": "30-SEP-2026"}], "2026-12-31") == [] == job.of_day([], "2026-12-31")


def test_a_second_start_keeps_what_the_first_had_read(monkeypatch, tmp_path):
    """Its first act was to write the kept filings over the file."""
    row = lambda s, d: [s, d, 10, 10, "2026-10-20"]  # noqa: E731
    first = job.tidy(pd.DataFrame([row("A", "2026-09-30"), row("B", "2026-09-30")], columns=job.COLUMNS))
    out, asked = tmp_path / "shares_filed.csv", []
    job.tidy(pd.DataFrame([row("A", "2025-09-30"), row("B", "2025-09-30"), row("C", "2025-09-30")], columns=job.COLUMNS)).to_csv(out, index=False)
    monkeypatch.setattr("src.core.nse_web.session_for", lambda page: (None, ""))
    monkeypatch.setattr(job, "kept", lambda path: first)
    monkeypatch.setattr(job, "listing", lambda s, base, since, to: asked.append(since) or [])
    monkeypatch.setattr("src.core.market_time.ist_today", lambda: T("2027-01-02"))
    assert job.main(["--kept", "x", "--since", "2026-06-30", "--out", str(out)]) == 0
    assert asked == [T("2025-10-01"), T("2027-01-01"), T("2026-10-01"), T("2026-07-01")], "the year-ago quarter is that of the kept filings, whatever the file has most of"
    assert len(pd.read_csv(out)) == 5 and [p.name for p in tmp_path.iterdir()] == ["shares_filed.csv"]


def test_what_is_in_hand_goes_in_without_a_request(monkeypatch, tmp_path):
    """The newest filings of the companies that file with BSE alone: on 1 January the list had 4.47 crore shares of Ashika, its own filing 7.39."""
    had, more = ([[s, d, n, n, "2026-10-20"] for s, d, n in x] for x in ([("A", "2026-09-30", 10)], [("A", "2026-06-30", 9), ("ASHIKAG", "2026-09-30", 73925567)]))
    out = tmp_path / "shares_filed.csv"
    pd.DataFrame(had, columns=job.COLUMNS).to_csv(out, index=False)
    monkeypatch.setattr("src.core.nse_web.session_for", lambda page: pytest.fail("nobody is asked"))
    monkeypatch.setattr(job, "kept", lambda path: job.tidy(pd.DataFrame(more, columns=job.COLUMNS)))
    assert job.main(["--kept", "x", "--ask-nothing", "--out", str(out)]) == 0
    assert pd.read_csv(out)[["symbol", "date", "shares"]].values.tolist() == [["A", "2026-06-30", 9], ["A", "2026-09-30", 10], ["ASHIKAG", "2026-09-30", 73925567]]


@pytest.mark.parametrize("answer,asked,whole", [(404, 5, True), (403, 3, False)])
def test_a_file_that_is_not_there_is_no_refusal(monkeypatch, answer, asked, whole):
    """Three filings of June 2025 that the list names and that are not there ended the read at the same place each time, and the quarters before were never asked for."""
    seen = []
    monkeypatch.setattr(job.time, "sleep", lambda n: None)
    monkeypatch.setattr(job.files, "lines", lambda content: [("NumberOfShares", "", "", job.ALL, "10")])
    site = SimpleNamespace(get=lambda url, timeout: seen.append(url) or SimpleNamespace(status_code=200 if url == "E" else answer, content=b""))
    got, all_asked = job.read(site, [{"symbol": x, "quarter": "2025-06-30", "sent": "2025-07-20", "url": x} for x in "ABCDE"], 5)
    assert (len(seen), all_asked) == (asked, whole) and list(got["symbol"]) == (["E"] if whole else [])


def test_whose_filings_between_are_worth_reading():
    held = {"SAME": [(T("2020-01-01"), 1.0)], "LATE": [(T("2020-01-01"), 1.0)], "MOVED": [(T("2020-01-01"), 1.0), (T("2026-06-30"), 1.2)]}
    row = lambda s, d, n: [s, d, n, n, "2026-10-20"]  # noqa: E731
    d = job.tidy(pd.DataFrame([row("SAME", "2025-09-30", 1e7), row("SAME", "2026-09-30", 1e7), row("LATE", "2025-09-30", 1e7), row("LATE", "2026-09-30", 1.1e7),
                               row("MOVED", "2025-09-30", 1e7), row("MOVED", "2026-09-30", 1.2e7), row("NEW", "2026-09-30", 1e7)], columns=job.COLUMNS))
    assert job.unsure(d, held) == {"LATE", "MOVED", "NEW"}


def test_every_page_with_a_list_names_the_file():
    from src.newlook.lib import version
    assert {"reference/nse/shares_filed.csv", "share_changes.csv"} <= set(version.LISTS)
