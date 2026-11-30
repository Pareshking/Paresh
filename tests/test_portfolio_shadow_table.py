"""Portfolio's shadow systems (owner, 30 Nov 2026: their returns on the page; PORTFOLIO_REQUIREMENTS #17: on one line
until they have a record). A shadow with a frozen month gets a row against the Nifty 750 record over the same months;
the breadth book counts its overlay's return, not the engine's; a shadow with none stays on the line."""
import pandas as pd

from src.engine.track_record import SHADOWS
from src.ui.views import portfolio_page as pp


def _led(months: dict) -> dict:
    return {"months": months}


def test_a_shadow_with_months_is_set_against_the_live_record_over_the_same_months():
    live = {pd.Period("2026-11", "M"): 2.0, pd.Period("2026-12", "M"): -1.0, pd.Period("2027-01", "M"): 5.0}
    ledgers = {SHADOWS["recommendation"]: _led({"2026-11": {"strategy": 0.03}, "2026-12": {"strategy": 0.01}}),
               SHADOWS["skip5"]: _led({})}
    rows, waiting = pp.shadow_rows(live, ledgers)
    assert len(rows) == 1
    name, note, k, first, mine, theirs, lead = rows[0]
    assert name == "Recommendation" and k == 2 and first == "Nov 2026"
    assert abs(mine - ((1.03 * 1.01 - 1) * 100)) < 1e-9
    assert abs(theirs - ((1.02 * 0.99 - 1) * 100)) < 1e-9          # January is not one of the shadow's months
    assert abs(lead - (mine - theirs)) < 1e-9
    assert waiting == ["Skip 5 days (from Dec 2026)"]


def test_the_breadth_book_counts_its_overlay_and_a_missing_live_month_leaves_no_lead():
    live = {pd.Period("2026-12", "M"): 1.0}
    led = _led({"2026-12": {"strategy": 0.04, "overlay": {"strategy": 0.02}},
                "2027-01": {"strategy": 0.01, "overlay": {"strategy": 0.005}}})
    rows, _ = pp.shadow_rows(live, {SHADOWS["breadth_long"]: led})
    _n, _note, k, _f, mine, theirs, lead = rows[0]
    assert k == 2 and abs(mine - ((1.02 * 1.005 - 1) * 100)) < 1e-9
    assert theirs is None and lead is None                            # January not frozen live: no half comparison


def test_the_table_reads_and_the_line_stays_until_a_shadow_has_a_month():
    rows = [("Loose exits", "note", 2, "Dec 2026", 4.0, 1.0, 3.0), ("Skip 5 days", "note", 2, "Dec 2026", -1.0, 1.0, -2.0)]
    html = pp.shadow_table(rows, ["Near-high 90% (from Dec 2026)"])
    assert "1 of 2 shadow systems is ahead of the Nifty 750 book so far" in html
    assert "+3.0 pts" in html and "Not yet recorded: Near-high 90% (from Dec 2026)." in html
    one = pp.shadow_table(rows[1:], [])
    assert "The Skip 5 days shadow is behind the Nifty 750 book so far" in one
    src = open(pp.__file__, encoding="utf-8").read()
    assert "recorded but not traded: {e(\", \".join(waiting))}" in src        # the one line while none has a month
