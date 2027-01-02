"""S446: the Nifty 500 on Dashboard, Actions and Portfolio. This site's record of it begins in February 2027; the months before are counted from past prices.
Prices and months are made up here."""
from __future__ import annotations

from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.engine.extra_universe import RECORDED_FROM, SYSTEM_500, SYSTEM_750, SYSTEM_1000
from src.newlook.figures import dashboard, portfolio
from src.newlook.lib import book_figures as bf
from src.newlook.lib import everybody, record, systems, yardstick

T = pd.Timestamp
DAYS = pd.bdate_range("2026-10-01", "2027-02-26")
BUYS = ("2026-10-01", "2026-11-02", "2026-12-01", "2026-12-31", "2027-01-29")
FROM = {"2026-10-01": "2026-10", "2026-11-02": "2026-11", "2026-12-01": "2026-12", "2026-12-31": "2027-01", "2027-01-29": "2027-02"}


def a_list(system: str, to: str, first: str = "2026-10-01", backfill: tuple = (), recorded: tuple = ()) -> NS:
    """A list of two shares, bought anew at each of BUYS from `first` to `to`, without costs: its months are what the two made."""
    days = DAYS[to >= DAYS]
    px = pd.DataFrame(100 * np.exp(np.random.default_rng(5).normal(.001, .01, (len(days), 2)).cumsum(axis=0)), index=days, columns=["A", "B"])
    worth = (px["A"] / px["A"][first])[first:]
    buys = [d for d in BUYS if first <= d <= to]
    ends = {m: T(d) for d, m in FROM.items()}
    months = {m: {"strategy": float(worth[min(ends.get(str(pd.Period(m, "M") + 1), days[-1]), days[-1])] / worth[ends[m]] - 1), "benchmark": .01, "origin": o}
              for group, o in ((backfill, "backfill"), (recorded, "recorded")) for m in group}
    book = [{"Period Start": T(d), "Symbol": s, "Action": "BUY", "Weight %": 50.0, "Price": 100.0, "Reason / Signal": ""} for d in buys for s in "AB"]
    return NS(system=system, deep=px, prices=px, volume=None, as_of=days[-1], unread=None, emptied=None, ledger={"months": months}, series=NS(equity=worth, marks=px, history={}),
              record={"tradebook": pd.DataFrame(book), "monthly": None, "live_meta": {}, "equity_gross": worth * 1.1})


JANUARY = {"to": "2027-01-15", "backfill": ("2026-10", "2026-11", "2026-12")}
FEBRUARY = {"to": "2027-02-10", "backfill": (*JANUARY["backfill"], "2027-01")}


def test_until_its_record_begins_it_is_measured_over_all_its_months():
    y = a_list(SYSTEM_500, **JANUARY)
    assert bf.record_from(y) == "2027-02" and bf.live_start(y) == (T("2026-10-01"), 1.0)
    told = bf.months(y)
    assert [str(m["month"]) for m in told] == ["2027-01", "2026-12", "2026-11", "2026-10"] and sum(m["finished"] for m in told) == 3
    since = bf.results(y, y.deep["B"], dict.fromkeys(bf.MOMENTUM, y.deep["B"]))[0]
    assert since["from"] == "2026-10-01" and since["a"] == bf.number((float(np.prod([1 + m["list"] / 100 for m in told])) - 1) * 100)        # the months, one after another


def test_its_record_then_begins_where_the_total_markets_did_at_the_close_before_its_first_month():
    y = a_list(SYSTEM_500, **FEBRUARY)
    assert bf.live_start(y)[0] == T("2027-01-29")
    kept = a_list(SYSTEM_500, "2027-02-26", backfill=FEBRUARY["backfill"], recorded=("2027-02",))
    assert bf.live_start(kept)[0] == T("2027-01-29") and bf.record_from(kept) == "2027-02"


def test_one_word_settles_what_january_is(monkeypatch):
    monkeypatch.setitem(RECORDED_FROM, SYSTEM_500, "2027-01")
    y = a_list(SYSTEM_500, **JANUARY)
    assert bf.record_from(y) == "2027-01" and bf.live_start(y)[0] == T("2026-12-31")


def test_the_other_lists_are_measured_as_before():
    tm = a_list(SYSTEM_750, "2027-01-15", backfill=("2026-10",), recorded=("2026-11", "2026-12"))
    assert bf.live_start(tm)[0] == T("2026-10-30") and bf.record_from(tm) == "2026-11"
    young = a_list(SYSTEM_1000, "2027-01-15", first="2026-11-02", recorded=("2026-11", "2026-12"))
    assert bf.live_start(young) == (T("2026-11-02"), 1.0)
    new = a_list(SYSTEM_1000, "2026-11-20", first="2026-11-02")         # its first month runs: nothing is in the ledger
    assert bf.live_start(new)[0] == T("2026-11-02") and bf.record_from(new) is None


@pytest.mark.parametrize("when,finished", [(JANUARY, 3), (FEBRUARY, 0)])
def test_beside_the_others_it_moves_no_date_and_its_months_are_those_its_own_result_covers(when, finished):
    to = when["to"]
    lists = {"total_market": a_list(SYSTEM_750, to, backfill=("2026-10",), recorded=("2026-11", "2026-12")), "nifty_1000": a_list(SYSTEM_1000, to, first="2026-11-02", recorded=("2026-11", "2026-12")),
             "nifty_500": a_list(SYSTEM_500, **when)}
    none = pd.Series(dtype=float)
    months = {k: record.shown(record.months(y, none, none, none)) for k, y in lists.items()}
    out = {"months": months["total_market"], "young": {k: {"months": months[k], "same": 1} for k in ("nifty_1000", "nifty_500")}}
    side = portfolio.beside_index(lists, lists["total_market"].as_of, none, out)
    assert side["from"] == "2026-11-02" and [r[0] for r in side["rows"]] == ["total_market", "nifty_1000", "nifty_500"]
    waits = to > "2027-01-31"                                            # January is over and not in the two ledgers made here
    assert [r[3] for r in side["rows"]] == [2 + waits, 2 + waits, finished]


def test_a_month_that_was_never_recorded_is_not_called_another_than_recorded():
    y = a_list(SYSTEM_500, **JANUARY)
    y.record["equity_gross"] = y.series.equity ** 2
    assert dashboard.restated(y) is None
    for row in y.ledger["months"].values():
        row["origin"] = "recorded"
    assert dashboard.restated(y)["at"] == "2026-12"


def test_it_stands_beside_its_own_index_from_the_first_day_and_last_where_a_share_has_one_place():
    day = pd.DatetimeIndex(["2026-12-30", "2027-01-04"])
    beside = yardstick.of("nifty_500", pd.DataFrame({"nifty_500": [1.0, 2], yardstick.MARKET: [5.0, 6]}, index=day), day[-1])
    assert beside.name == bf.KEPT_BESIDE and list(beside.levels) == [1, 2] and beside.words(day[0]) == {"index": "Nifty 500"}
    assert set(portfolio.YOUNG) | {"total_market"} == set(systems.LISTS) == set(everybody.LISTS) and everybody.ORDER[-1] == "nifty_500"
