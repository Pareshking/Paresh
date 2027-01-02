"""Market after the eye check of 2 January 2027: people who had never seen the site read it on a phone (rows M1 to M32). Each test holds one thing that could come back."""
from __future__ import annotations

import re
from pathlib import Path

from tests.test_s409_missing_files_b import market, words_of_market, world  # noqa: F401  (the fixture)

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "market"
JS, HTML, CSS = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html", "css"))
plain = lambda t: " ".join(t.replace("\u2060", "").split())  # noqa: E731


def flow(to="2026-12-31", now=("2026-12", 29155, 25927), last=("2026-11", 162177, -57114), record=(-389000, 1335000)):
    part = lambda f, i: {"foreign": f, "exchange": f - 10000, "new": 10000, "indian": i}  # noqa: E731
    return {"to": to, "rows": [["2026-10", 1, 2, 3, 4], [last[0], 1, 2, last[1], last[2]], [now[0], 1, 2, now[1], None]], "now": {"month": now[0], **part(*now[1:]), "indian_to": "2026-12-30", "whole": to[8:] > "29"},
            "last": {"month": last[0], **part(*last[1:])}, "twelve": part(-147632, 576000), "record": {**part(*record), "from": "2024-10"}, "indian_since": {"from": "2021-01", "foreign": -220000, "indian": 2025000},
            "largest": False, "times_the_next": 1, "sold_before": None, "all": part(5000, None), "opposite": 9, "of_value": None, "by_report": 28400, "twenty_one": {"from": "2026-12-02"}}


def test_who_bought_has_one_unit_in_the_whole_column(world):  # noqa: F811
    """December stood as "+₹29,200 Cr, exchange +12,800" over November's "+₹1.62 lakh Cr, exchange +1.52" (M9): the unit stands once, in the head."""
    table, month = words_of_market({**market(world), "flow": flow()}, "moneyTable", "flowMonthSay")
    assert "Cr" not in table and "," not in re.sub(r", new shares|, in part", "", table), table
    assert "December+0.29exchange +0.19, new shares +0.10+0.26to the 30th, in part" in plain(table) and "November+1.62" in plain(table) and "+20.25" in plain(table), table
    assert "net, in ₹ lakh crore</h3>" in HTML and "₹0.29 lakh Cr" in month


def test_a_month_or_a_year_that_has_only_begun_is_no_answer(world):  # noqa: F811
    """"In January, to the 1st, it did 0.2 points worse" was the answer to "month by month?" (M19)."""
    fifth = {"part": True, "late": False, "month": "2026-11", "lo": -2.3, "hi": 2.9, "usual": .9, "led": 43, "of": 62, "windows": {"1": 4.66, "3": 4.56, "12": 17.2}, "rows": [["2026-10", .2], ["2026-11", 4.66], ["2026-12", -.28]]}
    d = {**market(world), "fifth": fifth}
    answer, lately = words_of_market(d, "fifthAnswer", "fifthLately")
    assert answer == "In November it did 4.7 points better than the average share, over 12 months 17.2 better."
    assert lately.endswith("December, to the 31st: 0.3 points worse.")                       # a month of 15 trading days or more may be told, after the whole one
    young = {**d, "as_of": "2026-12-04", "wait": {**d["wait"], "rows": [r for r in d["wait"]["rows"] if r[0] <= "2026-12-04"]}}
    assert words_of_market(young, "fifthLately")[0].endswith("bring −2.3 to +2.9.")
    assert "R=G.part?grown(G.rows):G.rows" in JS


def test_a_sign_says_what_its_figures_are(world):  # noqa: F811
    """"A jump in the shares above their 50-day average: by 15 of 100 ...: 16, 60, 37, no": 37 is how many are above (M28)."""
    row = lambda *was: {"was": list(was), "there": 1, "lower": 40, "of": "days", "since": 2009, "to": None}  # noqa: E731
    signs = {"rows": {k: row(16.4, 60, 37) for k in ("above200", "above10", "few200", "fewpass", "foreign", "jump", "rebound")}, "on": ["2026-10-01", "2026-12-01", "2026-12-31"],
             "cut": {"few": 40, "jump": 15, "up": 5, "near": 3, "pass": 27.4, "flow": 14748}}
    got = words_of_market({**market(world), "signs": signs}, "sevenSigns")[0]
    for name in ("how far above it: now", "how many are above: now", "how many pass: now", "₹ lakh Cr: now", "how many are above, not the jump: now", "how far from the high, not the rebound: now"):
        assert name in got, name
    assert "The sign1 Oct1 DecNowsign there?" in got
    assert "in the second half</td>" not in HTML and HTML.count(">the opposite</td>") == 7
