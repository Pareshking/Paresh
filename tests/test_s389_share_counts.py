"""S389: how many shares each company has: the numbers collected by hand, the changes seen since, and what the new pages count with them."""
import dataclasses

import pandas as pd
import pytest

from scripts import build_price_limits as job
from src.loaders import share_counts as sc
from src.newlook.lib import price_to_profit, shares

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py

T = pd.Timestamp


@pytest.fixture
def files(tmp_path):
    (tmp_path / "c.csv").write_text("ticker,from,shares,not_before,source\nCUPID,2024-04-04,268354980,2024-04-04,split_or_bonus\nCUPID,2026-03-09,1342335700,2026-03-09,split_or_bonus\n"
                                    "ITC,2025-09-30,12526662922,2025-08-29,nse_daily\nOLD,1998-03-31,100,1998-03-31,yearly_table\n")
    (tmp_path / "n.csv").write_text("date,symbol,shares,before\n2026-12-30,ITC,12532969382,\n2026-12-30,NEW,50000000,\n")
    return dict(by_hand=tmp_path / "c.csv", changes=tmp_path / "n.csv")


def test_both_files_make_one_history(files):
    h = sc.by_company(["CUPID", "ITC", "NEW"], **files)
    assert [round(n, 2) for _, n in h["ITC"]] == [1252.67, 1253.3] and set(h) == {"CUPID", "ITC", "NEW"}
    assert sc.on(h["ITC"], "2026-12-29") == pytest.approx(1252.6662922) and sc.on(h["ITC"], "2020-01-01") is None and sc.on(None, "2026-12-29") is None
    assert "ITC" in sc.by_company(["ITC"], until="2026-12-29", **files) and len(sc.by_company(["ITC"], until="2026-12-29", **files)["ITC"]) == 1
    # one share of Cupid became five on 9 March 2026: no more shares than before
    five = [(T("2026-03-09"), 5.0)]
    assert sc.more(h["CUPID"], "2026-12-30", "2025-12-30", five) == pytest.approx(.0422, abs=1e-3)
    assert sc.more(h["CUPID"], "2026-12-30", "2025-12-30") > 390 and sc.more(h["NEW"], "2026-12-30", "2025-12-30") is None


def test_missing_and_damaged(files, tmp_path, caplog):
    assert sc.by_company(by_hand=tmp_path / "no.csv", changes=tmp_path / "no2.csv") == {} and not caplog.records
    files["changes"].write_text("something else\n1\n")
    assert list(sc.by_company(**files)) == ["CUPID", "ITC", "OLD"] and "could not be read" in caplog.text
    files["changes"].write_text("date,symbol,shares,before\nnot a day,ITC,5,\n2026-12-31,ITC,nought,\n")
    assert len(sc.by_company(["ITC"], **files)["ITC"]) == 1


def test_a_change_gets_a_row_and_a_file_gone_wrong_none(files, monkeypatch, capsys):
    monkeypatch.setattr(sc, "BY_HAND", files["by_hand"])
    monkeypatch.setattr(sc.rows, "__defaults__", (files["by_hand"], files["changes"]))
    now = {"ITC": ["EQ", 10, 12532969382, None], "CUPID": ["EQ", None, 1344660700, None], "NEW": ["EQ", 20, 50000000, None], "GOLDFUND": ["EQ", 20, 7, None], "SMALL": ["SM", 20, 9, None]}
    was = {"as_of": T("2026-12-30"), "shares": {"CUPID": {"shares": 1342335700}}}
    day, path, all_ = T("2026-12-31"), files["changes"], {"ITC", "CUPID", "NEW", "SMALL"}
    now |= {f"Q{i}": ["EQ", 20, 100, None] for i in range(20)}
    path.write_text(path.read_text() + "".join(f"2026-12-30,Q{i},100,\n" for i in range(20)))
    assert job.note_changes(path, day, now, was, all_ | {f"Q{i}" for i in range(20)}) == 1
    assert path.read_text().splitlines()[-1] == "2026-12-31,CUPID,1344660700,2026-12-30"
    assert job.note_changes(path, day, now, was, all_ | {f"Q{i}" for i in range(20)}) == 0         # the same evening again
    held = path.read_text()
    assert job.note_changes(path, T("2027-01-01"), {k: [v[0], v[1], v[2] * 10, v[3]] for k, v in now.items()}, was, all_) == 0
    assert path.read_text() == held and "changed at once" in capsys.readouterr().out
    # a month's end: the exchange enters a fifth of its numbers in one evening
    many = {k: [v[0], v[1], v[2] + 100 * (k in ("Q1", "Q2", "Q3", "Q4", "Q5")), v[3]] for k, v in now.items()}
    assert job.note_changes(path, T("2027-01-29"), many, was, all_ | {f"Q{i}" for i in range(20)}) == 5


def test_the_first_evening_writes_every_number_not_held(files, tmp_path, monkeypatch):
    monkeypatch.setattr(sc.rows, "__defaults__", (files["by_hand"], tmp_path / "first.csv"))
    n = job.note_changes(tmp_path / "first.csv", T("2026-12-30"), {"ITC": ["EQ", 10, 12526662922, None], "LISTEDTODAY": ["EQ", 5, 1000, None]}, {}, {"ITC", "LISTEDTODAY"})
    assert n == 1 and pd.read_csv(tmp_path / "first.csv")["symbol"].tolist() == ["LISTEDTODAY"]


def test_more_shares_are_said_for_a_company_with_outside_owners_too():
    """Its profit over its profit a share is no count of its shares, so nothing could be said before the numbers were held."""
    q = pd.DataFrame([dict(symbol="AAA", quarter_end=T(e), sales=1000., sales_label="Sales", net_profit=n, other_income=0., pbt=n / .75, tax_pct=25., eps=p, basis="Consolidated", fetched=T(e) + pd.Timedelta(days=30))
                      for e, n, p in [(f"{y}-{m}", 100. + 5 * i, (.8 * (100. + 5 * i)) / (10 if y < 2026 else 12)) for i, (y, m) in
                                      enumerate([(y, m) for y in (2024, 2025, 2026) for m in ("03-31", "06-30", "09-30", "12-31")][:11])]])
    sector = pd.DataFrame({"Sector": ["Healthcare"], "Industry": ["Pharmaceuticals"], "Basic_Industry": ["Pharmaceuticals"]}, index=["AAA"])
    x = price_to_profit.Inputs(day=T("2026-12-30"), quarters=q, price=pd.Series({"AAA": 500.}), shares_now=pd.Series({"AAA": 12.}), sector=sector, listed={"AAA": T("2010-01-01")})
    told = lambda i: shares.earned(["AAA"], q, T("2026-09-30"), i, set())["AAA"]["more"]  # noqa: E731
    assert told(x) is None
    with_counts = dataclasses.replace(x, counts={"AAA": [(T("2020-03-31"), 10.), (T("2026-02-27"), 12.)]})
    assert told(with_counts) == pytest.approx(20)
    assert told(dataclasses.replace(with_counts, listed={"AAA": T("2026-02-01")})) is None             # listed within the year: the number before was of another make
    assert told(dataclasses.replace(with_counts, steps={"AAA": [(T("2026-02-20"), 1.2)]})) == pytest.approx(0)


def test_the_end_of_each_quarter_in_todays_shares():
    held = [(T("2025-10-01"), 1.0), (T("2026-03-09"), 5.5)]
    q = sc.by_quarter(held, "2026-12-30", [(T("2026-03-09"), 5.0)], 5)
    assert [(f"{d:%b %Y}", n) for d, n in q] == [("Dec 2025", 5.0), ("Mar 2026", 5.5), ("Jun 2026", 5.5), ("Sep 2026", 5.5)]      # nothing is said of the quarter before the first number
    assert sc.by_quarter(None, "2026-12-30") == []
