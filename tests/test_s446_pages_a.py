"""S446: the Nifty 500 on Dashboard, Actions and Portfolio. This site's record of it begins in January 2027; the months before are counted from past prices.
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
FEBRUARY = {"to": "2027-02-10", "backfill": JANUARY["backfill"], "recorded": ("2027-01",)}


def test_its_first_figure_covers_the_months_since_october():
    y = a_list(SYSTEM_500, **JANUARY)
    assert bf.record_from(y) == "2027-01" and bf.live_start(y) == (T("2026-10-01"), 1.0)
    told = bf.months(y)
    assert [str(m["month"]) for m in told] == ["2027-01", "2026-12", "2026-11", "2026-10"] and sum(m["finished"] for m in told) == 3
    since = bf.results(y, y.deep["B"], dict.fromkeys(bf.MOMENTUM, y.deep["B"]))[0]
    assert since["from"] == "2026-10-01" and since["a"] == bf.number((float(np.prod([1 + m["list"] / 100 for m in told])) - 1) * 100)        # the months, one after another


def test_nothing_jumps_when_its_first_month_is_recorded():
    assert bf.live_start(a_list(SYSTEM_500, **FEBRUARY)) == (T("2026-10-01"), 1.0)
    kept = a_list(SYSTEM_500, "2027-02-26", backfill=FEBRUARY["backfill"], recorded=("2027-01", "2027-02"))
    assert bf.live_start(kept)[0] == T("2026-10-01") and bf.record_from(kept) == "2027-01"


def test_the_dashboard_says_until_when_its_months_come_from_past_prices(monkeypatch):
    assert bf.from_past(a_list(SYSTEM_500, **JANUARY)) == bf.from_past(a_list(SYSTEM_500, **FEBRUARY)) == {"past": ["2026-12"]}
    monkeypatch.setitem(RECORDED_FROM, SYSTEM_500, "2027-02")
    assert bf.from_past(a_list(SYSTEM_500, **JANUARY)) == {"past": []}
    assert bf.from_past(a_list(SYSTEM_750, "2027-01-15", backfill=("2026-10",), recorded=("2026-11", "2026-12"))) == {}


def test_one_word_settles_what_january_is(monkeypatch):
    monkeypatch.setitem(RECORDED_FROM, SYSTEM_500, "2027-02")
    assert bf.record_from(a_list(SYSTEM_500, **JANUARY)) == "2027-02"


def test_the_months_before_october_are_a_figure_of_their_own():
    """+24.6% since January stood beside the Total Market's +2.2% since October, and read as the better list."""
    days = pd.bdate_range("2026-01-01", "2027-01-15")
    worth = pd.Series(np.linspace(1.0, 1.5, len(days)), index=days)
    months = {str(m): {"strategy": .01, "benchmark": .01, "origin": "backfill"} for m in pd.period_range("2026-01", "2026-12", freq="M")}
    y = NS(system=SYSTEM_500, deep=worth.to_frame("A"), as_of=days[-1], ledger={"months": months}, series=NS(equity=worth), record={"tradebook": pd.DataFrame([{"Period Start": days[0], "Symbol": "A", "Action": "BUY", "Weight %": 100.0, "Price": 1.0, "Reason / Signal": ""}])})
    assert bf.live_start(y) == (T("2026-09-30"), worth["2026-09-30"]) and portfolio.first_month(y) == "2026-10"
    old = portfolio.before_it(y, worth * 2, worth)["old"]
    assert old["from"] == "2026-01-01" and old["a"] == old["b"] == bf.number((worth["2026-09-30"] - 1) * 100)
    young = a_list(SYSTEM_1000, "2027-01-15", first="2026-11-02", recorded=("2026-11", "2026-12"))
    assert portfolio.before_it(young, worth, worth) == {} and portfolio.first_month(young) == "2026-11"


def test_the_other_lists_are_measured_as_before():
    tm = a_list(SYSTEM_750, "2027-01-15", backfill=("2026-10",), recorded=("2026-11", "2026-12"))
    assert bf.live_start(tm)[0] == T("2026-10-30") and bf.record_from(tm) == "2026-11"
    young = a_list(SYSTEM_1000, "2027-01-15", first="2026-11-02", recorded=("2026-11", "2026-12"))
    assert bf.live_start(young) == (T("2026-11-02"), 1.0)
    new = a_list(SYSTEM_1000, "2026-11-20", first="2026-11-02")         # its first month runs: nothing is in the ledger
    assert bf.live_start(new)[0] == T("2026-11-02") and bf.record_from(new) is None


@pytest.mark.parametrize("when,finished", [(JANUARY, 3), (FEBRUARY, 4)])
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
