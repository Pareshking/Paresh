"""S289 (owner, 7 Dec 2026: "I am with you for all 62 if you took standard practice followed in Industry, books etc"):
the rows where practice differed, built to practice. Item 59's check is in test_r2_session_continuity_audit.py."""
from __future__ import annotations

import pandas as pd

CHECK, FILL = pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31")


# ── Item 39, C09-034: a calendar that could not be read is said, never read as "none" ──────────────────────────
# GOV.UK and NN/g error messages: say what failed and what to do next.

def test_an_unread_calendar_says_so_and_what_to_do():
    from src.ui import stock_lines as sl
    text = sl.calendar_sentence(CHECK, None, None, FILL)
    assert text.endswith("The board-meeting calendar could not be read just now. Try again later.")
    assert "No board meeting" not in text and "announced" not in text
    assert sl.calendar_sentence(None, None, None) == (
        "The rules are checked once a month. The board-meeting calendar could not be read just now. Try again later.")
    # An empty list is still a calendar read with nothing in it.
    assert "No board meeting or ex-date is announced" in sl.calendar_sentence(CHECK, [], None, FILL)


def test_the_stock_page_passes_none_when_the_calendar_fails(monkeypatch):
    from src.ui.views import actions_page, stock_view

    def boom(*_a, **_k):
        raise OSError("calendar unreadable")

    monkeypatch.setattr(actions_page, "events_before_fill", boom)
    assert stock_view._calendar("TCS", CHECK, FILL) == (None, None)


# ── Item 39, C06-016: a skipped holding is named ──────────────────────────────────────────────────────────────

def test_unread_holdings_names_what_was_skipped_as_typed():
    from src.engine.exit_watch import parse_holdings, unread_holdings
    text = "HFCL 126.5, QUESS@abc, TCS, 12 34 56, RELIANCE@1.23457e+06"
    assert [s for s, _p in parse_holdings(text)] == ["HFCL", "TCS", "RELIANCE"]
    assert unread_holdings(text) == (["QUESS@abc", "12 34 56"], 0)
    assert unread_holdings("") == ([], 0)


def test_holdings_past_the_cap_are_counted():
    from src.engine.exit_watch import HOLDINGS_MAX, unread_holdings
    text = ", ".join(f"S{i}" for i in range(HOLDINGS_MAX + 3))
    assert unread_holdings(text) == ([], 3)


def test_the_note_after_a_save():
    from src.ui.views.actions_view import unread_words
    assert unread_words([], 0) is None
    lead, how = unread_words(["QUESS@abc"], 0)
    assert lead == "Not saved: “QUESS@abc”." and how.startswith("Write each as a symbol")
    lead, _ = unread_words([f"x{i}" for i in range(7)], 0)
    assert lead.endswith("“x4” and 2 more.")
    lead, how = unread_words([], 3)
    assert lead == "Only the first 200 holdings are kept; 3 more were not saved." and how == ""

