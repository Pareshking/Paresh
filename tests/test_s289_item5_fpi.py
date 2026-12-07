"""S289 item 5 (S264 C08-043, option B): the Dashboard's foreign-buying row shows the month so far beside the cut
(owner, 7 Dec 2026: "I am with you for all 62 if you took standard practice"; preview sent 7 Dec)."""
import pandas as pd


# ── Item 5, C08-043 option B: the month so far beside the cut (Few's bullet graph; Power BI's KPI visual) ─────────

def test_the_foreign_buying_cell_shows_the_figure_that_decides_it():
    from src.ui.views.dashboard_home_view import fpi_flip
    day = pd.Timestamp("2026-12-04")
    # 4 Dec 2026's data: December so far ₹12,733 Cr against the cut of ₹14,580 Cr (data/signal_tests.json).
    assert fpi_flip(12733, 14580.0, False, day) == "Dec so far +₹12.7 thousand Cr; ₹14.6 thousand Cr in the month turns it on"
    # In the month an "on" row can still go off: it says what does, never "settled" (S284 (c)).
    assert fpi_flip(16200, 14580.0, True, day) == "Dec so far +₹16.2 thousand Cr; below ₹14.6 thousand Cr turns it off"
    # Once the month has ended it is the whole month's figure, and settled.
    assert fpi_flip(16200, 14580.0, True, pd.Timestamp("2026-11-30"), closed=True) == \
        "Nov +₹16.2 thousand Cr against ₹14.6 thousand Cr: settled for the month"
    assert fpi_flip(-3210, 14580.0, False, day).startswith("Dec so far −₹3.2 thousand Cr;")


def test_an_off_row_never_shows_its_figure_equal_to_the_cut():
    from src.ui.views.dashboard_home_view import fpi_flip
    day = pd.Timestamp("2026-12-04")
    assert fpi_flip(14560, 14580.0, False, day) == "Dec so far +₹14,560 Cr; ₹14,580 Cr in the month turns it on"
    assert fpi_flip(20, 14580.0, False, day).startswith("Dec so far ₹0.0 thousand Cr;")      # no sign on a zero
