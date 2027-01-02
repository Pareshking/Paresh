"""S448, Market: what its sentences say is what the data say (the finds of 2 January 2027, 18 of about 450 sentences)."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.figures import market as figures
from src.newlook.lib import index_past as ip
from tests.test_s409_missing_files_b import market, words_of_market, world  # noqa: F401  (the fixture)

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "market"
SCRIPT, HTML = ((PAGE / f).read_text(encoding="utf-8") for f in ("page.js", "page.html"))


def test_a_fall_is_set_beside_another_only_over_the_same_weeks():
    """Small companies fell 61% from a record of January 2018, the Nifty 100 38% from January 2020: side by side only from one day."""
    days = pd.bdate_range("2018-01-01", periods=6)
    small, large = pd.Series([100, 70, 80, 75, 40, 60.], index=days), pd.Series([90, 95, 100, 99, 62, 101.], index=days)
    worst = min(ip.waits(large, days=0), key=lambda w: w["deepest"])
    assert figures.same_weeks({"Nifty 100": large, "250 small": small}, worst) == {"from": "2018-01-03", "Nifty 100": pytest.approx(-38), "250 small": pytest.approx(-50)}
    assert figures.same_weeks({}, None) is None


def test_the_page_names_the_month_each_fall_is_counted_from(world):  # noqa: F811
    d = market(world)
    head, say = words_of_market(d, "smallHead", "smallDeep")
    assert d["deep_from"].keys() == d["deep_on"].keys() and "In the fall of" not in head and ", from " in say
    d = {**d, "deep_from": {**d["deep_from"], "Smallcap 250": "2018-01-15", "Nifty 100": "2020-01-17"}, "deep_same": {"from": "2020-01-17", "Nifty 100": -38.1, "Smallcap 250": -43.5}}
    say = words_of_market(d, "smallDeep")[0]
    assert "from January 2018 to" in say and re.search(r"the Nifty 100 \d+%, from January 2020\.", say), say
    assert "as the Nifty 100, ${sg(SAME[A[i][0]],0)}" in SCRIPT                 # the fall from the same day stands in the reading of the picture
    d["deep_from"]["Smallcap 250"] = "2020-01-17"
    assert "From the same day" not in words_of_market(d, "smallDeep")[0]


def test_what_was_half_true_says_its_span_and_its_kind(world):  # noqa: F811
    assert "58 of 100 after other months; from July 2021 to December 2026 in 9 of 18" in HTML and "since 2013 a day of −2% or worse" in HTML
    assert "and back after" not in SCRIPT and SCRIPT.count("from the best before it to the next best took") == 2
    assert "D.flat.spans" in SCRIPT and "In years since 2010 in which" not in SCRIPT
    assert "A rising index with few rising shares" not in HTML and "quarters we can compare" not in SCRIPT
    assert not re.search(r"over the last 200 trading days\.", HTML)


def test_the_first_years_of_the_usual_lines_come_from_the_data():
    assert "2016 (middle-sized, small), 2021 (micro)" not in SCRIPT and "C3.map(r=>r[7])" in SCRIPT


def test_the_sentence_on_the_middle_share_follows_its_figure():
    assert "bu<50?' A middle share behind the index is the usual case: since'" in SCRIPT
