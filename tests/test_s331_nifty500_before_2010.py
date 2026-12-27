"""S331: the Nifty 500 from its founding list to 2010, from NSE's own table."""
import csv
import importlib.util
from datetime import date
from pathlib import Path

import pytest

PRE = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "pre2010"


def _load(name):
    spec = importlib.util.spec_from_file_location(f"s331_{name}", PRE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def b():
    return _load("build")


@pytest.fixture(scope="module")
def lists(b):
    return b.timeline(b.events())  # raises when a row does not fit, or a list is not 500


def test_it_starts_on_the_founding_list_and_joins_ours_in_2010(b, lists):
    assert min(lists) == "1998-08-01"
    assert b.join_2010(lists, b.names()) == (set(), set())


def test_the_changes_are_the_workbooks(b):
    pytest.importorskip("xlrd")  # not in CI's packages; run by hand after --read-workbook
    assert b.events() == b.workbook_events()


def test_companies_that_failed_are_in_the_lists_of_their_day(b, lists):
    assert "Modiluft Ltd." in b.members_on("1999-01-29", lists)
    assert "Modiluft Ltd." not in b.members_on("2001-01-31", lists)
    assert b.members_on("1998-07-31", lists) is None
    assert b.members_on("2010-01-04", lists) is None


def test_no_ticker_serves_two_members_on_one_day(b, lists):
    table = b.names()
    for day, members in lists.items():
        # a company that changed ticker lists several; two members may never share their whole set
        own = [table[n]["nse_tickers"] for n in members if table[n]["nse_tickers"]]
        assert len(own) == len(set(own)), day


def test_a_row_that_does_not_fit_is_refused(b):
    rows = b.events()
    with pytest.raises(ValueError):
        b.timeline([*rows, ("2005-01-05", "OUT", "Never A Member Ltd.")])


def test_every_fall_is_settled_and_says_by_what():
    with open(PRE / "falls_to_explain.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert {r["status"] for r in rows} == {"action", "real", "within_limit", "wrong_line", "thin_print"}
    assert all(r["source"] for r in rows)
    assert all(r["action"] for r in rows if r["status"] == "action")
    # A fall inside the 25% daily limit needs no action; one beyond it does.
    assert all(float(r["move"]) >= 0.745 and r["date"] < "2002" for r in rows if r["status"] == "within_limit")


def test_an_actions_size_fits_the_fall_it_explains():
    with open(PRE / "falls_to_explain.csv", encoding="utf-8", newline="") as f:
        sized = [r for r in csv.DictReader(f) if r["factor"]]
    # The day's own move sits on top of the action, so a few differ by more; three demergers have no size yet.
    assert sum(abs(float(r["move"]) / float(r["factor"]) - 1) < 0.18 for r in sized) / len(sized) > 0.94


def test_the_price_file_address():
    assert _load("fetch_prices").url(date(1994, 11, 3)).endswith("/1994/NOV/cm03NOV1994bhav.csv.zip")


def test_the_september_2000_review_is_on_the_notices_day(b):
    """NSE's notice says 1 September 2000; its workbook says the 3rd, a Sunday (F99)."""
    days = [day for day, _, _ in b.events()]
    assert days.count("2000-09-01") == 16 and "2000-09-03" not in days
