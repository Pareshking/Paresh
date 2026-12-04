"""S264 C05-035 (found again in the 4 Dec check of fixed rows): the Portfolio page's systems table
compounded each system's months with the skipped or empty ones dropped first, so `chain` never saw the
hole and joined the months either side of it. `since` keeps them, as the Portfolio calendar does."""
import pandas as pd
import pytest

from src.ui.views.portfolio_page import since

M = lambda s: pd.Period(s, "M")  # noqa: E731


def test_a_full_record_compounds_as_before():
    months = {M("2026-09"): 10.0, M("2026-10"): -5.0, M("2026-11"): 2.0}
    assert since(months, None, M("2026-11")) == pytest.approx((1.1 * 0.95 * 1.02 - 1) * 100)
    assert since(months, M("2026-10"), M("2026-11")) == pytest.approx((0.95 * 1.02 - 1) * 100)


def test_a_skipped_month_leaves_no_figure_rather_than_the_months_either_side():
    absent = {M("2026-09"): 10.0, M("2026-11"): 2.0}            # October missing from the ledger
    empty = {M("2026-09"): 10.0, M("2026-10"): None, M("2026-11"): 2.0}   # October frozen with no figure
    for months in (absent, empty):
        assert since(months, None, M("2026-11")) is None
        assert since(months, M("2026-09"), M("2026-11")) is None
    # A window that starts after the hole still has its figure.
    assert since(absent, M("2026-11"), M("2026-11")) == pytest.approx(2.0)


def test_the_month_in_progress_counts_and_nothing_before_the_record():
    months = {M("2026-10"): 4.0, M("2026-11"): 1.0, M("2026-12"): 0.5}
    assert since(months, M("2026-09"), M("2026-12")) == pytest.approx((1.04 * 1.01 * 1.005 - 1) * 100)
    assert since({}, None, M("2026-12")) is None
