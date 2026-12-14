"""S293 (d) on Portfolio: the "Sector & size" note says which systems' sector history is kept.

Only the 750's rebalance weights are kept (data/book_exposure.csv, first written 21 Nov 2026); the other systems'
are worked out on each visit, so their note must not say "kept". Nano Cap's reads each book's own labels (S226).
"""
from src.engine.extra_universe import SYSTEM_1000, SYSTEM_750, SYSTEM_NANO
from src.ui.views import portfolio_page as pp


def test_the_750_note_says_kept_and_names_the_first_write():
    note = pp.exposure_note(SYSTEM_750)
    assert "kept once the month is frozen" in note
    assert "21 Nov 2026" in note


def test_another_system_reads_todays_labels_for_every_month():
    note = pp.exposure_note(SYSTEM_1000)
    assert "kept" not in note
    assert "today’s labels for every month" in note
    assert "4 Dec 2026" in note


def test_nano_names_each_books_own_labels_and_the_january_switch():
    # S226: Nano Cap's books cap on NSE's sector from the January 2027 book, so its note says each book reads the
    # labels it was capped under, not today's for every month (tests/test_s226_exposure_labels.py).
    note = pp.exposure_note(SYSTEM_NANO)
    assert "kept" not in note
    assert "today’s labels for every month" not in note
    assert "NSE’s sectors from the January 2027 book" in note
    assert "4 Dec 2026" in note


def test_the_section_uses_the_note():
    import inspect

    assert "exposure_note(p.system)" in inspect.getsource(pp.section_exposure)
