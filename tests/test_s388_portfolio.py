"""S388: Portfolio of the new look: the record's months, falls and trades, counted once and never across the start of the live record.
Prices and months are made up here."""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import portfolio
from src.newlook.lib import record

T = pd.Timestamp
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "portfolio"
DAYS = pd.bdate_range("2026-07-01", "2026-12-18")


def book(month: str, symbols: tuple[str, ...]) -> list[dict]:
    d = DAYS[month <= DAYS][0]
    return [{"Period Start": d, "Symbol": s, "Action": "BUY", "Weight %": 100 / len(symbols), "Price": 100.0, "Reason / Signal": ""} for s in symbols]


@pytest.fixture
def made(monkeypatch):
    """A list of two shares: A and B bought on 1 July, B sold for C on 1 October. July to September worked out, October recorded; November not
    recorded yet, December running."""
    rng = np.random.default_rng(1)
    px = pd.DataFrame(100 * np.exp(rng.normal(0, .01, (len(DAYS), 3)).cumsum(axis=0)), index=DAYS, columns=list("ABC"))
    b0, b1 = DAYS[0], DAYS[DAYS >= "2026-10-01"][0]
    eq = px.loc[:b1, ["A", "B"]].div(px.loc[b0, ["A", "B"]]).mean(axis=1)
    later = px.loc[b1:, ["A", "C"]].div(px.loc[b1, ["A", "C"]]).mean(axis=1) * eq.iloc[-1]
    equity = pd.concat([eq.iloc[:-1], later])
    kept = {m: {"strategy": .05, "benchmark": .02, "origin": o, "finalized_on": "2026-10-01"} for m, o in
            (("2026-07", "backfill"), ("2026-08", "backfill"), ("2026-09", "backfill"), ("2026-10", "recorded"))}
    y = NS(deep=px, prices=px, volume=None, as_of=DAYS[-1], ledger={"months": kept}, series=NS(equity=equity, marks=px, history={}),
           record={"tradebook": pd.DataFrame(book("2026-07-01", ("A", "B")) + book("2026-10-01", ("A", "C"))), "monthly": None, "live_meta": {}})
    monkeypatch.setattr(record.bf, "months", lambda y: [{"month": m, "list": 1.5} for m in ("2026-11", "2026-12")])
    return y


def test_a_recorded_month_is_printed_as_the_ledger_holds_it_and_the_others_say_what_they_are(made):
    index = pd.Series(np.linspace(100, 110, len(DAYS)), index=DAYS)
    rows = record.months(made, index, index, index)
    assert [(r["m"][5:], r["k"]) for r in rows] == [("07", record.OUT), ("08", record.OUT), ("09", record.OUT), ("10", record.LIVE), ("11", record.WAITING), ("12", record.RUNNING)]
    assert [round(r["a"], 6) for r in rows] == [5, 5, 5, 5, 1.5, 1.5]
    assert rows[3]["n"] == 2 and rows[0]["from"] == DAYS[0]              # the index of a recorded month as recorded; July from the purchase on


def test_no_quarter_joins_the_two_kinds(made):
    rows = [{"m": m, "k": k, "a": 10.0, "b": 0.0, "n": None, "o": 1.0} for m, k in
            (("2026-08", record.OUT), ("2026-09", record.LIVE), ("2026-10", record.LIVE), ("2026-11", record.RUNNING))]
    q = record.quarters(rows)
    assert [(r[0], r[1], r[2], r[-1]) for r in q] == [("2026Q3", record.OUT, 10, False), ("2026Q3", record.LIVE, 10, False), ("2026Q4", record.LIVE, 21, True)]
    assert q[2][5] is None and q[2][6] is None                           # a missing index stays missing, no figure is made of half of it


def test_the_deepest_fall_counts_its_days_from_the_old_high():
    v = [100, 104, 90, 95, 104, 106]
    rows = [[str(d.date()), x, 100] for d, x in zip(DAYS, v)]
    index = pd.Series([100, 100, 99, 99, 99, 99], index=DAYS[:6])
    assert record.fall(rows, index) == {"from": str(DAYS[1].date()), "low": str(DAYS[2].date()), "a": -13.5, "b": -1.0, "back": str(DAYS[4].date()), "days": 3}
    assert record.fall(rows[:4], index)["back"] is None and record.fall(rows[:2], index) is None
    assert record.below(rows)[2][1] == pytest.approx(-13.4615, abs=1e-3)


def test_what_the_shares_brought_adds_up_to_what_the_list_made(made):
    px = record.frame(made)
    for a, b in ((DAYS[0], DAYS[-1]), (T("2026-09-30"), DAYS[-1])):
        points, fee = record.brought(made, px, a, b)
        eq = made.series.equity
        assert fee == 0 and points.iloc[-1].sum() == pytest.approx((eq[b] / eq[a] - 1) * 100)
        assert set(points.columns) == set("ABC")                         # the sold share keeps what it brought


@pytest.mark.parametrize("reason,said", [
    ("Trend Breakdown (Price < 50 EMA)", "below its 50-day average"), ("Rank Dropped to #59 (> Buffer 40)", "out of the best 40, place 59"),
    ("Below 80% of 52W High", "more than 20% below its one-year high"), ("Not in the index any more", "left the companies it chooses from")])
def test_a_sale_says_its_rule_in_words(reason, said):
    assert record.because(reason) == said


def test_the_first_months_as_they_were_counted_each_time():
    ledger = {"months": {"2026-01": {"strategy": .10}, "2026-02": {"strategy": .10}, "2026-03": {"strategy": .5}},
              "rebuilds": [{"previous_values": {"2026-01": .0, "2026-02": {"strategy": .10}}}, {"previous_values": {"2026-02": .3}}, {"reason": "words only"}]}
    assert portfolio.versions(ledger) == {"from": "2026-01", "to": "2026-02", "all": [10, 21]}     # a later count of one month only is no count of all
    assert portfolio.versions({"months": {}, "rebuilds": []}) is None


def test_the_years_before_are_said_to_be_missing_until_the_file_has_them(monkeypatch, tmp_path):
    f, day = tmp_path / "rule_on_past_prices.json", pd.Timestamp("2026-12-30")
    monkeypatch.setattr(portfolio.past_prices, "WEEKLY", f)
    from src.loaders import app_pack
    monkeypatch.setattr(app_pack, "resolve", lambda p: p)
    assert portfolio.before(day) is None
    f.write_text("{}")
    assert portfolio.before(day) is None
    f.write_text(json.dumps({"prices_to": "2026-12-24", "record_rule": {"all_months": 62}}))
    assert portfolio.before(day) == {"all_months": 62} and portfolio.before(pd.Timestamp("2027-02-10")) is None         # older than 45 days: not shown
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    assert "Not here yet" in js and not re.search(r"\b(?:24\.6%|18\.5%|57 of 59)", js)               # no figure of the drawing stands in for one


def test_the_page_joins_nothing_across_the_start_of_the_live_record():
    """But the one year that holds both, 2026: its total is its months multiplied, and says so (S441). The lines of the two parts each begin at zero (S453)."""
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    assert "A year is its months multiplied, never added" in js and "Each of the two parts begins at 0%" in js and not re.search(r"per year|p\.a\.|annuali", js)          # no yearly rate before October 2027


@pytest.mark.parametrize("how", ["sold", "unread", "held"])
def test_in_a_month_without_a_share_the_two_other_lists_are_told(monkeypatch, how):
    """S411: the page lost its way to them when the Total Market list held nothing."""
    day = DAYS[-1]
    held = pd.DataFrame({"Symbol": ["A"]})
    tm = NS(as_of=day, unread="a file" if how == "unread" else None, book=held if how == "held" else held.iloc[:0])
    other = NS(as_of=day, unread=None, book=held, emptied=None, record={"live_meta": {"fill_date": day}})
    index = NS(close={portfolio.MARKET: pd.Series(1.0, index=DAYS)})
    monkeypatch.setattr(portfolio, "young", lambda y, beside, market, mom, n500, tm, volume: {"volume": volume, "mom": len(mom)})
    monkeypatch.setattr(portfolio.yardstick, "of", lambda *a: None)
    told = portfolio.young_lists({"total_market": tm, "smaller_companies": other, "nifty_1000": None, "nifty_500": other}, day, index, lambda k: k)
    assert told == {"smaller_companies": {"volume": "smaller_companies", "mom": 0}, "nifty_1000": None, "nifty_500": {"volume": "nifty_500", "mom": 0}}


def test_the_page_keeps_its_buttons_when_another_list_is_there():
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    stops = [line for line in js.split("\n") if line.startswith("if(F.none")]
    assert len(stops) == 2 and "some(Boolean)" in stops[0] and "'.pick,#kinds" in stops[0]                    # no list at all: nothing to choose from
    assert ".pick" not in stops[1] and "['small','n1000','n500'].map(young)" in stops[1]
