"""Portfolio's shadow systems with their returns (S243; user, 24 Dec 2026: "Add a table of practice-book returns to
Portfolio approved"). A shadow with a frozen month is set beside the Nifty 750 record over the same months; one with
none is named with its first month, as before."""
from __future__ import annotations

import html
import re

import pandas as pd

from src.engine.track_record import SHADOWS
from src.ui.views import portfolio_page as pp


def _months(**m) -> dict:
    return {"months": {k.replace("_", "-").lstrip("m"): v for k, v in m.items()}}


def _text(markup: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup)))


def test_a_shadow_is_set_beside_the_750_record_over_its_own_months():
    live = {pd.Period("2026-11", "M"): 2.0, pd.Period("2026-12", "M"): -1.0, pd.Period("2027-01", "M"): 5.0}
    rows, waiting = pp.shadow_rows(live, {
        SHADOWS["recommendation"]: _months(m2026_11={"strategy": 0.03}, m2026_12={"strategy": 0.01}),
        SHADOWS["skip5"]: _months()})
    (name, _note, k, first, mine, theirs, lead), = rows
    assert (name, k, first) == ("Recommendation", 2, "Nov 2026")
    assert abs(mine - (1.03 * 1.01 - 1) * 100) < 1e-9
    assert abs(theirs - (1.02 * 0.99 - 1) * 100) < 1e-9                # January is not one of the shadow's months
    assert abs(lead - (mine - theirs)) < 1e-9
    assert waiting == ["Skip 5 days (from Dec 2026)"]


def test_the_breadth_book_reads_its_overlay():
    rows, _ = pp.shadow_rows({pd.Period("2026-12", "M"): 1.0}, {
        SHADOWS["breadth_long"]: _months(m2026_12={"strategy": 0.04, "overlay": {"strategy": 0.02}})})
    assert abs(rows[0][4] - 2.0) < 1e-9


def test_a_month_missing_on_either_side_is_a_blank_not_a_shorter_window():
    both = _months(m2026_12={"strategy": 0.04}, m2027_01={"strategy": 0.01})
    rows, _ = pp.shadow_rows({pd.Period("2026-12", "M"): 1.0}, {SHADOWS["skip5"]: both})
    assert abs(rows[0][4] - (1.04 * 1.01 - 1) * 100) < 1e-9 and rows[0][5] is None and rows[0][6] is None
    hole = _months(m2026_12={"strategy": None}, m2027_01={"strategy": 0.01})
    rows, _ = pp.shadow_rows({pd.Period("2026-12", "M"): 1.0, pd.Period("2027-01", "M"): 1.0}, {SHADOWS["skip5"]: hole})
    assert rows[0][2] == 2 and rows[0][4] is None and rows[0][6] is None


def test_the_table_makes_no_claim_about_who_is_ahead():
    rows = [("Loose exits", "note", 1, "Dec 2026", 4.0, 1.0, 3.0), ("Skip 5 days", "note", 2, "Dec 2026", -1.0, 1.0, -2.0)]
    text = _text(pp.shadow_table(rows, ["Mid lookback, 25 names (from Jan 2027)"]))
    assert "1 month, from Dec 2026: note" in text and "2 months, from Dec 2026: note" in text
    assert "+3.0 pts" in text and "-2.0 pts" in text.replace("−", "-")
    assert "No finished month yet: Mid lookback, 25 names (from Jan 2027)." in text
    assert " of 2" not in text and "ahead" not in text


def test_every_shadow_is_named_whatever_its_ledger_holds():
    """None drops off the page: before this table all of them were on one line."""
    text = _text(pp.shadow_table(*pp._shadows()))
    for book in SHADOWS.values():
        assert book.name.replace(" (shadow)", "") in text, book.name
    none_yet = _text(pp.shadow_table([], ["Skip 5 days (from Dec 2026)"]))
    assert "None has a finished month yet: Skip 5 days (from Dec 2026)." in none_yet


def test_the_live_november_row_reads_the_two_ledgers():
    rows, _ = pp._shadows()
    rec = next(r for r in rows if r[0] == "Recommendation")
    assert rec[3] == "Nov 2026"
    if rec[2] == 1:                                   # until December is frozen: +4.88% against +8.47%
        assert (round(rec[4], 2), round(rec[5], 2)) == (4.88, 8.47)
