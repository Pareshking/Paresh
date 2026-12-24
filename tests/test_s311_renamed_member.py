"""S311 (a lead of the 23 Dec 2026 audit): a past member NSE renames keeps its two-year series.

BAJAJNIV (MAHSCOOTER until 7 Dec 2026) left the 750 on 30 Sep, so needed() names it by its old ticker only, and the
January append would have ended its series at the rename."""
from __future__ import annotations

import pandas as pd
import pytest

from scripts import sync_nse_prices as sp
from src.loaders import nse_identity, nse_prices as npx

OLD, NEW = "MAHSCOOTER", "BAJAJNIV"
FILE = pd.DatetimeIndex(["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04"])
NONE = pd.DataFrame(columns=npx.ACTION_COLS)


def _rows(day: str, **closes) -> pd.DataFrame:
    return pd.DataFrame([{"date": pd.Timestamp(day), "series": "EQ", "symbol": s, "close": c, "prev_close": c, "high": c,
                          "low": c, "volume": 1.0, "value": c} for s, c in closes.items()])


@pytest.fixture(autouse=True)
def _identity(monkeypatch):
    monkeypatch.setattr(sp, "needed", lambda notes, nifty_1000=False: ["AAA", OLD])
    monkeypatch.setattr(nse_identity, "auto_renames", lambda present=None, **k: (
        {OLD: {"new_symbol": NEW, "evidence": "test", "auto": True}} if present is None or OLD in present else {}))


def _closes() -> pd.DataFrame:
    return pd.DataFrame({"AAA": 10.0, OLD: [100.0, 101.0, 102.0, 103.0]}, index=FILE)


def test_a_stock_renamed_since_the_last_append_goes_on_under_its_new_ticker():
    read = pd.concat([_rows("2026-12-04", AAA=10.0, **{OLD: 103.0}), _rows("2026-12-07", AAA=10.0, **{OLD: 104.0}),
                      _rows("2026-12-08", AAA=10.0, **{NEW: 105.0}), _rows("2026-12-09", AAA=10.0, **{NEW: 106.0, "XYZ": 1.0})])
    merged, _, added = sp.merge_sessions(_closes(), NONE, read, pd.DataFrame(), {})
    assert added == 3 and list(merged.columns) == ["AAA", NEW, OLD]          # XYZ, in no list, is still not taken
    joined, report = npx.adjusted_close(merged, NONE, [NEW], notes={})
    assert joined[NEW].tolist() == [100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0]
    assert report["unpriced"] == []


def test_a_rename_older_than_the_read_or_a_series_that_does_not_meet_is_left_alone():
    # In force before the first session read: its new column would start with a hole.
    old_one = pd.concat([_rows("2026-12-04", AAA=10.0, **{NEW: 103.0}), _rows("2026-12-07", AAA=10.0, **{NEW: 104.0})])
    assert NEW not in sp.merge_sessions(_closes(), NONE, old_one, pd.DataFrame(), {})[0]
    # A price that jumps across the join is not this company's series (nse_prices.continuous).
    apart = pd.concat([_rows("2026-12-04", AAA=10.0, **{OLD: 103.0}), _rows("2026-12-07", AAA=10.0, **{NEW: 300.0})])
    assert NEW not in sp.merge_sessions(_closes(), NONE, apart, pd.DataFrame(), {})[0]
