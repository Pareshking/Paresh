"""S289 item 5 (S264 C08-043, option B): the Dashboard's foreign-buying row shows the month so far beside the cut
(owner, 7 Dec 2026: "I am with you for all 62 if you took standard practice"; preview approved 7 Dec). The sums
follow rule 2 of the number sheet (PAGE_DESIGN; owner, 22 Nov 2026): whole crore, "₹13,000 Cr", no ₹ decimals."""
import re

import pandas as pd


# ── Item 5, C08-043 option B: the month so far beside the cut (Few's bullet graph; Power BI's KPI visual) ─────────

def test_the_foreign_buying_cell_shows_the_figure_that_decides_it():
    from src.ui.views.dashboard_home_view import fpi_flip
    day = pd.Timestamp("2026-12-04")
    # 4 Dec 2026's data: December so far ₹12,733 Cr against the cut of ₹14,580 Cr (data/signal_tests.json).
    assert fpi_flip(12733, 14580.0, False, day) == "Dec so far +₹13,000 Cr; ₹15,000 Cr in the month turns it on"
    # In the month an "on" row can still go off: it says what does, never "settled" (S284 (c)).
    assert fpi_flip(16200, 14580.0, True, day) == "Dec so far +₹16,000 Cr; below ₹15,000 Cr turns it off"
    # Once the month has ended it is the whole month's figure, and settled; above a lakh crore, the lakh form.
    assert fpi_flip(156489, 14580.0, True, pd.Timestamp("2026-11-30"), closed=True) == \
        "Nov +₹1.56 lakh Cr against ₹15,000 Cr: settled for the month"
    assert fpi_flip(-3210, 14580.0, False, day).startswith("Dec so far −₹3,000 Cr;")


def test_an_off_row_shows_its_figure_apart_from_the_cut():
    from src.ui.views.dashboard_home_view import fpi_flip
    day = pd.Timestamp("2026-12-04")
    assert fpi_flip(14560, 14580.0, False, day) == "Dec so far +₹14,560 Cr; ₹14,580 Cr in the month turns it on"
    assert fpi_flip(15400, 14580.0, True, day) == "Dec so far +₹15,400 Cr; below ₹14,580 Cr turns it off"
    assert fpi_flip(20, 14580.0, False, day).startswith("Dec so far +₹20 Cr;")
    assert fpi_flip(0.4, 14580.0, False, day).startswith("Dec so far ₹0 Cr;")              # no sign on a zero


def test_no_rupee_decimals_below_a_lakh_crore():
    # The number-format audit's rule 1 (scripts/number_format_audit.mjs): a ₹ figure with decimals only before "lakh".
    from src.ui.views.dashboard_home_view import fpi_flip
    day = pd.Timestamp("2026-12-04")
    for mtd in (12733, 14560, 14579.6, 16200, -3210, 99_400, 20):
        for on in (False, True):
            text = fpi_flip(mtd, 14580.0, on, day)
            assert not re.search(r"₹\s?[\d,]*\d\.\d+(?!\d|\s?(?:lakh|crore))", text), text
