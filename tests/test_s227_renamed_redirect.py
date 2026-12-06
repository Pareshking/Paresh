"""S227: a ticker NSE changed opens the stock's page under the one the ranking holds, either way round.

Owner, 25 Nov 2026: "Redirect now" (SHUKRAMED opened SHUKRAPHAR's page); 6 Dec 2026: "let's do it
now only" (the ranking holds SHUKRAMED, and SHUKRAPHAR opens it). Display only."""
from __future__ import annotations

import pandas as pd
import pytest

from src.ui import stock_lines as sl


def _fake(monkeypatch, renames, changes):
    import src.loaders.nse_identity as ni
    monkeypatch.setattr(ni, "auto_renames", lambda present=None, **k: {
        o: {"new_symbol": n} for o, n in renames.items() if present is None or o in present})
    monkeypatch.setattr(ni, "symbol_changes", lambda *a, **k: changes)
    sl.renamed_on_nse.cache_clear()
    sl.renamed_from_nse.cache_clear()


SHUKRA = pd.DataFrame({"old": ["SHUKRAPHAR"], "new": ["SHUKRAMED"], "date": [pd.Timestamp("2026-11-20")]})
SINCE = pd.Timestamp("2025-12-06")


def test_a_renamed_ranked_stock_is_found_under_its_new_ticker(monkeypatch):
    _fake(monkeypatch, {"SHUKRAPHAR": "SHUKRAMED"},
          pd.DataFrame({"old": ["SHUKRAPHAR"], "new": ["SHUKRAMED"], "date": [pd.Timestamp("2026-11-20")]}))
    assert sl.renamed_on_nse(frozenset({"SHUKRAPHAR", "TCS"})) == {"SHUKRAMED": ("SHUKRAPHAR", "20 Nov 2026")}


def test_no_redirect_when_the_new_ticker_is_already_ranked(monkeypatch):
    # The 750's renames are already followed (aliases): HEGAM is ranked, so HEG needs nothing.
    _fake(monkeypatch, {"HEG": "HEGAM"}, pd.DataFrame(columns=["old", "new", "date"]))
    assert sl.renamed_on_nse(frozenset({"HEG", "HEGAM"})) == {}


def test_a_missing_reference_file_gives_no_redirect(monkeypatch):
    import src.loaders.nse_identity as ni

    def broken(*a, **k):
        raise OSError("no symbolchange.csv")
    monkeypatch.setattr(ni, "auto_renames", broken)
    sl.renamed_on_nse.cache_clear()
    assert sl.renamed_on_nse(frozenset({"SHUKRAPHAR"})) == {}


def test_the_old_ticker_opens_a_stock_ranked_under_its_new_one(monkeypatch):
    _fake(monkeypatch, {"SHUKRAPHAR": "SHUKRAMED"}, SHUKRA)
    ranked = frozenset({"SHUKRAMED", "TCS"})
    assert sl.renamed_on_nse(ranked) == {}
    assert sl.renamed_from_nse(ranked, SINCE) == {"SHUKRAPHAR": ("SHUKRAMED", "20 Nov 2026")}
    # A change older than the window is not offered: a ranked stock's tickers of years ago stay out.
    assert sl.renamed_from_nse(ranked, pd.Timestamp("2026-11-21")) == {}
    assert sl.renamed_from_nse(frozenset({"SHUKRAMED", "SHUKRAPHAR"}), SINCE) == {}


def test_the_page_line_names_the_change_and_only_an_old_filing(monkeypatch):
    assert sl.rename_words("SHUKRAPHAR", "SHUKRAMED", "20 Nov 2026", "SHUKRAMED") == \
        "NSE changed the symbol from SHUKRAPHAR to SHUKRAMED on 20 Nov 2026."
    assert sl.rename_words("SHUKRAPHAR", "SHUKRAMED", "", "SHUKRAPHAR") == \
        "NSE changed the symbol from SHUKRAPHAR to SHUKRAMED; the ranking files it under SHUKRAPHAR."


def test_renamed_to_reads_both_ways(monkeypatch):
    _fake(monkeypatch, {"SHUKRAPHAR": "SHUKRAMED"}, SHUKRA)
    monkeypatch.setattr(sl, "rename_window", lambda: SINCE)
    assert sl.renamed_to("shukraphar", frozenset({"SHUKRAMED"})) == ("SHUKRAPHAR", "SHUKRAMED", "20 Nov 2026")
    assert sl.renamed_to("SHUKRAMED", frozenset({"SHUKRAPHAR"})) == ("SHUKRAPHAR", "SHUKRAMED", "20 Nov 2026")
    assert sl.renamed_to("TCS", frozenset({"SHUKRAMED"})) is None


@pytest.mark.live_data
def test_the_committed_files_open_shukramed_from_shukraphar():
    # Reads the committed list and NSE's symbol-change file (data/): since 6 Dec 2026 the list is read under
    # SHUKRAMED (test_s227_price_ticker.py), so the old ticker is the one redirected.
    sl.renamed_on_nse.cache_clear()
    sl.renamed_from_nse.cache_clear()
    from src.loaders import extra_universe_loader as eul
    ranked = frozenset(eul.members()["Symbol"])
    assert sl.renamed_on_nse(ranked).get("SHUKRAMED") is None
    assert sl.renamed_from_nse(ranked, SINCE).get("SHUKRAPHAR", ("",))[0] == "SHUKRAMED"


def test_another_systems_old_ticker_is_found_from_the_750(monkeypatch):
    # S236: on the 750, SHUKRAMED read "in none of the systems' lists" while > ₹2,000 Cr ranked SHUKRAPHAR 1st.
    _fake(monkeypatch, {"SHUKRAPHAR": "SHUKRAMED"}, SHUKRA)
    others = {"> ₹2,000 Cr": pd.DataFrame({"Symbol": ["SHUKRAPHAR", "TCSX"], "Rank": [1, 2]})}
    old, new, when, hits = sl.renamed_elsewhere("SHUKRAMED", others)
    assert (old, new, when) == ("SHUKRAPHAR", "SHUKRAMED", "20 Nov 2026")
    assert hits == [("> ₹2,000 Cr", 1, 2)]
    assert sl.renamed_elsewhere("TCS", others) is None


def test_another_systems_new_ticker_is_found_from_its_old_one(monkeypatch):
    # S227 the other way: Nano ranks SHUKRAMED; a link to SHUKRAPHAR from the 750 still finds it.
    _fake(monkeypatch, {"SHUKRAPHAR": "SHUKRAMED"}, SHUKRA)
    monkeypatch.setattr(sl, "rename_window", lambda: SINCE)
    others = {"Nano Cap": pd.DataFrame({"Symbol": ["SHUKRAMED", "TCSX"], "Rank": [3, 2]})}
    old, new, when, hits = sl.renamed_elsewhere("SHUKRAPHAR", others)
    assert (old, new, when) == ("SHUKRAPHAR", "SHUKRAMED", "20 Nov 2026")
    assert hits == [("Nano Cap", 3, 2)]
