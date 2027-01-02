"""S436, Market: what was left of the trial of the four blind checkers (2 January 2027)."""
from __future__ import annotations

import pandas as pd
import pytest

from src.newlook.lib import market_figures as mf
from tests.test_s409_missing_files_b import market, words_of_market, world  # noqa: F401  (the fixture)
from tests.test_s448_market import HTML, SCRIPT


def test_a_month_the_file_has_without_the_index_is_filled_from_the_index_itself():
    """The job of 1 January had December's shares and no index for it: the page stopped in November while the part below had December."""
    days = pd.bdate_range("2026-09-01", "2027-01-01")
    close = pd.Series(range(1000, 1000 + len(days)), index=days, dtype=float)
    health = pd.DataFrame({"month": ["2026-10", "2026-11", "2026-12", "2027-01"], "top": [1., 2, 3, 4], "nifty500": [7.5, None, None, None]})
    got = mf.with_the_index(health, close)["nifty500"]
    ends = [close[:d].iloc[-1] for d in ("2026-10-31", "2026-11-30", "2026-12-31")]
    assert got[0] == 7.5 and got[1] == pytest.approx((ends[1] / ends[0] - 1) * 100) and got[2] == pytest.approx((ends[2] / ends[1] - 1) * 100)
    assert pd.isna(got[3]) and health["nifty500"].isna().sum() == 3          # a month that still runs stays empty, the file as it was
    assert pd.isna(mf.with_the_index(health, close[:"2026-12-30"])["nifty500"][2])
    assert mf.with_the_index(None, close) is None and mf.with_the_index(health, close[:0]) is health


def test_december_is_told_beside_the_month_that_both_files_have(world):  # noqa: F811
    d = market(world)
    row = {"foreign": 29155, "exchange": 9000, "new": 20155, "indian": 26000}
    flow = {"to": "2026-12-31", "rows": [], "now": {"month": "2026-12", **row, "indian_to": "2026-12-30", "whole": True}, "last": {"month": "2026-11", **row, "foreign": 162177, "indian": -57114},
            "twelve": row, "record": {**row, "foreign": -390000, "indian": 1330000, "from": "2024-10"}, "indian_since": {"from": "2016-01", **row}, "all": {"from": "2016-01", **row}, "opposite": 9,
            "times_the_next": 2.3, "largest": True, "sold_before": "2023-07", "twenty_one": {"now": 29155, "from": "2026-12-02"}, "by_report": 27000}
    head = words_of_market({**d, "flow": flow}, "moneyHead")[0]
    assert head == "Foreigners sold since the record, but bought in November and December. Indian institutions bought, but sold in November."
    flow["now"] = {**flow["now"], "foreign": -5000, "indian_to": None, "whole": False}
    assert words_of_market({**d, "flow": flow}, "moneyHead")[0] == "Foreigners sold since the record, but bought in November. Indian institutions bought, but sold in November."


def test_money_has_one_unit_and_the_spans_their_first_day():
    assert "thousand Cr" not in SCRIPT and SCRIPT.count("21 trading days, ${R$} lakh Cr") == 1
    assert "', from '+longDay(D.windows[[1,3,6,12][i%4]].since)" in SCRIPT and "the prices above are counted from" in SCRIPT
    assert "<h2>If a share fell 25% in the last 12 months</h2>" in HTML and "what their shares became after that is not counted" in HTML


def test_a_year_of_a_few_days_is_not_told(world):  # noqa: F811
    assert "+END.slice(5,7)<2&&!deepRun?''" in SCRIPT
    assert "More new ${v<0?'lows than highs':'highs than lows'}: by ${n} of 100 shares" in SCRIPT
