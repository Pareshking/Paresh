"""S264 X00-013: Screener's prints before a gap of more than a year are another listing's, and are
dropped before the ranking, the counts and the stock page read them.

Store of 1 Dec 2026: PIRAMALFIN's 247 prints of 2016-2021 equal NSE's DHFL closes to the paisa
(median and largest difference 0.0), then nothing until Piramal Finance listed on 7 Nov 2025."""

from __future__ import annotations

import numpy as np
import pandas as pd
from src.loaders import price_source as ps

DAYS = pd.bdate_range("2021-01-01", "2026-12-03")


def _frame(**cols) -> pd.DataFrame:
    return pd.DataFrame(cols, index=DAYS, dtype=float)


def _gap(start: str, end: str, value: float = 100.0) -> np.ndarray:
    """A close every day except from `start` to `end`."""
    s = pd.Series(value, index=DAYS)
    s.loc[start:end] = np.nan
    return s.to_numpy()


def test_prints_before_a_gap_of_over_a_year_are_dropped_with_their_volume():
    close = _frame(OTHER=_gap("2021-06-12", "2025-11-06"), FULL=np.full(len(DAYS), 50.0))
    volume = close.notna().astype(float) * 10
    cut = ps.drop_before_relisting(close, volume)
    assert cut == {"OTHER": pd.Timestamp("2025-11-07")}
    assert close["OTHER"].first_valid_index() == pd.Timestamp("2025-11-07")
    assert volume.loc[volume.index < "2025-11-07", "OTHER"].isna().all()
    assert close["FULL"].notna().all() and volume["FULL"].eq(10).all()


def test_a_halt_shorter_than_a_year_is_kept():
    close = _frame(HALT=_gap("2024-01-01", "2024-11-30"))
    assert ps.drop_before_relisting(close, None) == {}
    assert close["HALT"].first_valid_index() == DAYS[0]


def test_only_the_last_long_gap_starts_the_listing():
    s = pd.Series(_gap("2021-03-01", "2022-06-30"), index=DAYS)
    s.loc["2023-01-01":"2024-03-31"] = np.nan
    close = _frame(TWICE=s.to_numpy())
    assert ps.drop_before_relisting(close, None) == {"TWICE": pd.Timestamp("2024-04-01")}


def test_a_column_with_one_print_or_none_and_an_empty_frame_are_left_alone():
    one = np.full(len(DAYS), np.nan)
    one[5] = 10.0
    close = _frame(ONE=one, NONE=np.full(len(DAYS), np.nan))
    assert ps.drop_before_relisting(close, None) == {}
    assert ps.drop_before_relisting(pd.DataFrame(), None) == {}


def test_from_screener_drops_them_and_leaves_the_shared_store_as_it_was(monkeypatch):
    monkeypatch.setattr(ps, "_aliased_tickers", lambda: set())
    old = _gap("2021-06-12", "2025-11-06")
    store = pd.DataFrame({("PIRAMALFIN", "Close"): old, ("PIRAMALFIN", "Volume"): np.where(np.isnan(old), np.nan, 5.0),
                          ("ANY", "Close"): np.linspace(50, 60, len(DAYS)), ("ANY", "Volume"): np.full(len(DAYS), 5.0)},
                         index=DAYS)
    before = store.copy()
    frames = ps.from_screener(store)
    assert frames is not None
    assert frames.close["PIRAMALFIN"].first_valid_index() == pd.Timestamp("2025-11-07")
    assert frames.volume["PIRAMALFIN"].first_valid_index() == pd.Timestamp("2025-11-07")
    assert frames.close["ANY"].notna().all()
    pd.testing.assert_frame_equal(store, before)


def test_the_rule_is_more_than_a_year():
    assert ps.NEW_LISTING_GAP_DAYS == 365
