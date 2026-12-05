"""S280: Portfolio's "Four systems, side by side" prices another system's leavers as that system's own page does.

The table built a system it was not showing from every member it ever had, out of the Screener store. The store
stops a leaver on its last listed day, and former_members.with_former_members adds only the columns a frame
lacks, so the former-member file's NSE closes after that day never reached the row. Seen 5 Dec 2026: viewed from
the 750, the > ₹2,000 Cr row sold PASHUPATI at its 30 Nov close (34.60) instead of 1 Dec's fill (32.87; BSE
settlement 32.72) and read +1.4% for December, against +1.3% on its own page.
"""
from __future__ import annotations

import pandas as pd

from src.loaders import former_members, price_source
from src.ui.views import track_record_view as tv

IDX = pd.to_datetime(["2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02"])
HISTORY = {"baseline": {"date": "2026-10-30", "symbols": ["KEEP", "LEAVER"]},
           "changes": [{"date": "2026-11-30", "added": ["JOINER"], "removed": ["LEAVER"]}]}
# The store: the leaver's series stops on 30 Nov, the night it left the list.
STORE = pd.DataFrame({"KEEP": [10.0, 10.5, 11.0, 11.2],
                      "LEAVER": [34.0, 34.6, float("nan"), float("nan")],
                      "JOINER": [5.0, 5.1, 5.2, 5.3],
                      "OTHER": [1.0, 1.0, 1.0, 1.0]}, index=IDX)
# The former-member file: Screener's closes, carried on by NSE's after Screener stops (S263 C-F1).
FILE = pd.DataFrame({"LEAVER": [34.0, 34.6, 32.87, 31.23]}, index=IDX)


def _comparison(monkeypatch) -> pd.DataFrame:
    class _Chosen:
        close = STORE
    monkeypatch.setattr(tv, "membership_for", lambda system: HISTORY)
    monkeypatch.setattr(price_source, "from_screener", lambda store: _Chosen)
    fn = getattr(tv._system_prices, "__wrapped__", tv._system_prices)
    return fn("nano", "rev-s280", None)


def test_the_comparison_takes_the_current_members_only(monkeypatch):
    frame = _comparison(monkeypatch)
    assert sorted(frame.columns) == ["JOINER", "KEEP"]


def test_a_leaver_is_priced_from_the_file_as_on_its_own_page(monkeypatch):
    comparison = former_members.with_former_members(_comparison(monkeypatch), HISTORY, stored=FILE)
    page = former_members.with_former_members(STORE[["KEEP", "JOINER"]], HISTORY, stored=FILE)
    pd.testing.assert_frame_equal(comparison[sorted(comparison.columns)], page[sorted(page.columns)],
                                  check_dtype=False)
    assert comparison.loc["2026-12-01", "LEAVER"] == FILE.loc["2026-12-01", "LEAVER"].astype("float32")


def test_no_history_gives_no_frame(monkeypatch):
    class _Chosen:
        close = STORE
    monkeypatch.setattr(tv, "membership_for", lambda system: {"baseline": {}, "changes": []})
    monkeypatch.setattr(price_source, "from_screener", lambda store: _Chosen)
    fn = getattr(tv._system_prices, "__wrapped__", tv._system_prices)
    assert fn("nano", "rev-s280-empty", None).empty
