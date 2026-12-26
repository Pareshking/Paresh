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


def test_every_unexplained_fall_carries_a_status():
    with open(PRE / "falls_to_explain.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows and {r["status"] for r in rows} <= {"confirmed_yahoo", "yahoo_same_fall", "open"}


def test_the_price_file_address():
    assert _load("fetch_prices").url(date(1994, 11, 3)).endswith("/1994/NOV/cm03NOV1994bhav.csv.zip")
