"""S437, S438, S441, S442 on the stock page: spans as figures in heads and under bars, readings that say what they count, the selling rule in the
words of every page, years that are named, and words that send the reader elsewhere as links. And the finds of 2 January 2027 (T1 to T7)."""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import stock
from src.newlook.lib import rule_numbers, stock_words
from tests.test_s404_stock_page import ENDS, PAGE, page, quarter, share

BARS = [["1 month", "2026-11-30", 5.0, -3.0, 1.0], ["3 months", "2026-09-30", 9.0, -4.0, 2.0], ["6 months", "2026-06-30", -9.0, 4.0, 2.0], ["12 months", "2025-12-31", 12.0, 8.0, 7.0]]


def line(first: str = "2023-01-02", n: int = 200, step: int = 7, **data) -> dict:
    px = [[i * step, 100 + i % 7, None, None, 50 + i / 10, 3.0] for i in range(n)]
    return share([quarter(e, 2.0) for e in ENDS], bars=BARS, px=px, d0=first, mk=5.0, hi=[106, first], ordinary=None, ch=4.0, c0=100, **data)


def test_spans_stand_as_figures_under_the_bars_in_the_reading_and_in_the_table():
    got = page(line(), "three();return seen('c-three',390)")
    words = [t["t"] for t in got["texts"]]
    assert [w for w in words if w in ("1M", "3M", "6M", "1Y")] == ["1M", "3M", "6M", "1Y"] and not [w for w in words if "month" in w or "year" in w]
    assert [t["h"].split(",")[0] for t in got["tip"]] == ["1M", "3M", "6M", "1Y"]
    assert got["table"]["head"][0] == "Over" and [r[0].split(",")[0] for r in got["table"]["rows"]] == ["1M", "3M", "6M", "1Y"]


def test_the_places_before_stand_in_a_table_with_the_spans_in_its_head():
    assert 'id="wasplace"' in PAGE and "['6M','3M','2M','1M'][i],ord(v)" in PAGE and "six months','three months" not in PAGE


def test_the_rule_that_sells_has_the_words_of_every_page():
    words = open(stock_words.__file__, encoding="utf-8").read()
    assert "unless it is above" not in words and "not above its 50-day one" not in words       # S438: the short rule
    at = {"high": 90.0, "averages": 95.0, "e50": 95.0, "e200": 101.0}
    now = rule_numbers.rule_figures(pd.Timestamp("2027-01-01"))
    assert stock_words.average_line(at, 100.0, now) == (50, ", which keeps it while it is below its 200-day one")      # the one exception, where it holds
    assert stock_words.average_line(at, 102.0, now) == (50, "") and stock_words.average_line(at | {"e50": 120.0, "averages": 101.0}, 110.0, now) == (200, "")
    assert not re.search(r"under both its averages|Below both averages", words) and "both its averages" not in PAGE


def test_another_list_s_first_day_of_an_older_year_has_its_year():
    one, x = {"since": "2026-11-02"}, {"k": "small", "of": 469, "since": "2026-11-02"}
    assert stock_words._too(x, "2027-01-28", one).endswith("since 2 November 2026") and stock_words._too(x, "2026-12-31", one).endswith("since 2 November")


def test_readings_say_what_they_count():
    assert "'in that quarter'" in PAGE and "shares the rule counts" in PAGE and "'on the trading day after the result of '" in PAGE and "'traded on a usual day'" in PAGE


def test_the_money_of_a_week_is_no_day_s():
    """TCS, 26 September 2025: "5,544 crore traded that day", the money of the whole week."""
    days = pd.bdate_range("2025-09-01", "2025-09-26")
    r = pd.DataFrame(np.nan, index=days, columns=["OLD", "TWO"])
    r.loc["2025-09-05"], r.loc["2025-09-12"] = 50.0, 100.0
    for d in days[10:15]:                                       # a week with its days, its last one still the total
        r.loc[d, ["OLD", "TWO"]] = 10.0
    r.loc["2025-09-19", ["OLD", "TWO"]] = 52.0
    r.loc[days[15]:days[18], ["OLD", "TWO"]] = 10.0
    r.loc["2025-09-26", ["OLD", "TWO"]] = 11.0
    got, until = stock.day_by_day(r, days)
    assert got["OLD"]["2025-09-08":"2025-09-12"].tolist() == [20.0] * 5 and until == {"OLD": "2025-09-12", "TWO": "2025-09-12"}
    assert got["OLD"]["2025-09-15":"2025-09-19"].tolist() == [10.0] * 4 + [12.0] and got["OLD"]["2025-09-26"] == 11.0
    assert got["OLD"][:"2025-09-05"].isna().all()               # of its first week nobody knows how many days it traded
    daily = pd.DataFrame(7.0, index=days, columns=["AAA"])
    assert stock.day_by_day(daily, days)[0] is daily and stock.day_by_day(pd.DataFrame(), days)[1] == {}


def test_a_share_listed_after_those_weeks_keeps_its_first_day():
    days = pd.bdate_range("2025-09-01", "2025-10-17")
    r = pd.DataFrame(np.nan, index=days, columns=["OLD", "NEW"])
    r.loc[["2025-09-05", "2025-09-12"], "OLD"] = 50.0
    r.loc[days[10:14], "OLD"], r.loc["2025-09-19", "OLD"], r.loc[days[15:], "OLD"] = 10.0, 52.0, 10.0
    r.loc["2025-10-17", "NEW"] = 7.0
    got, until = stock.day_by_day(r, days)
    assert got["NEW"].dropna().tolist() == [7.0] and "NEW" not in until


@pytest.mark.parametrize("last,said", [("2025-12-31", "traded a day, average of that week"), (None, "traded that day")])
def test_the_reading_of_money_traded_says_where_it_is_a_week_s_average(last, said):
    got = page(line(**({"tw": last} if last else {})), "over='traded';life();return[PIC['c-life'].tip(3),PIC['c-life'].turns]")
    assert said in str(got[0]) and ("the average of its week" in str(got[1])) is bool(last)


def test_years_are_counted_from_the_years_held():
    """Dhoot Transmission: three years drawn, "We have one year of its results" told."""
    y = [{"e": e, "sales": 4000, "net": 99, "x": 99, "eps": 9., "ex": 9., "m": 9, "mx": 9, "lend": None, "asfiled": True, "odd": False, "like": True} for e in ("Mar 2024", "Mar 2025", "Mar 2026")]
    how = page(share([quarter(e, 2.5) for e in ENDS[-5:]], y), "what='share';by='y';pairs();return PIC['c-quarters'].how")
    assert "We have three years of its results." in how


def test_the_line_over_the_pairs_keeps_the_room_of_the_longest_choice():
    got = page(share([quarter(e, 2.5) for e in ENDS]), "what='sales';by='q';pairs();return PIC['c-quarters'].also.map(t=>t.r.length)")
    assert len(got) == 3 * len(ENDS) and max(got) > 1


def test_words_that_send_elsewhere_are_links():
    assert '<a href="screener#find">the search of the Screener</a>' in PAGE and '<a href="#c-quarters">the picture below</a>' in PAGE and '<a href="#pairs">' in PAGE
