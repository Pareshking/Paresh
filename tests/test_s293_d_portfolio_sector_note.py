"""S293 (d) on Portfolio: the "Sector & size" note says which systems' sector history is kept.

Only the 750's rebalance weights are kept (data/book_exposure.csv, first written 21 Nov 2026); the other systems'
are worked out on each visit from today's labels, so their note must not say "kept".
"""
from src.engine.extra_universe import SYSTEM_750, SYSTEM_NANO
from src.ui.views import portfolio_page as pp


def test_the_750_note_says_kept_and_names_the_first_write():
    note = pp.exposure_note(SYSTEM_750)
    assert "kept once the month is frozen" in note
    assert "21 Nov 2026" in note


def test_another_system_reads_todays_labels_for_every_month():
    note = pp.exposure_note(SYSTEM_NANO)
    assert "kept" not in note
    assert "today’s labels for every month" in note
    assert "4 Dec 2026" in note


def test_the_section_uses_the_note():
    import inspect

    assert "exposure_note(p.system)" in inspect.getsource(pp.section_exposure)
