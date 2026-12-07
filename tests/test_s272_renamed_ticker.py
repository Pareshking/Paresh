"""S272: a renamed stock's two tickers are joined once Screener files it under both.

From 1 Dec 2026 Screener's id map carried SHUKRAMED as well as SHUKRAPHAR (one company, id
2733), so the sync wrote the company's prices under SHUKRAMED and SHUKRAPHAR, which the Nano
list still reads it under (S227), stopped at its 30 Nov close: the site ranked and valued it at
₹100 for three sessions while BSE closed it at 85.14 on 3 Dec. Owner, 4 Dec 2026: "Alias now".
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.loaders import nse_identity
from src.loaders import price_source as ps

DAYS = pd.bdate_range("2025-09-01", periods=320)


def _store(old_close, new_close, other=None) -> pd.DataFrame:
    cols = {("OLD", "Close"): old_close, ("OLD", "Volume"): np.where(np.isnan(old_close), np.nan, 10.0),
            ("NEW", "Close"): new_close, ("NEW", "Volume"): np.where(np.isnan(new_close), np.nan, 20.0),
            ("ANY", "Close"): other if other is not None else np.linspace(50, 60, len(DAYS)),
            ("ANY", "Volume"): np.full(len(DAYS), 5.0)}
    return pd.DataFrame(cols, index=DAYS)


def _series():
    price = np.linspace(100, 130, len(DAYS))
    old = price.copy()
    old[-3:] = np.nan                     # the old ticker stops three sessions before the end
    new = price.copy()
    new[:-60] = np.nan                    # the new ticker carries the last 60 sessions
    return old, new, price


@pytest.fixture
def renamed(monkeypatch):
    monkeypatch.setattr(nse_identity, "screener_renames", lambda present, **_: {"OLD": "NEW"})
    monkeypatch.setattr(ps, "_aliased_tickers", lambda: {"OLD"})


def test_the_old_ticker_is_read_from_the_new_one_after_its_last_print(renamed):
    old, new, price = _series()
    store = _store(old, new)
    before = store.copy()
    frames = ps.from_screener(store)
    assert frames is not None
    assert frames.close["OLD"].iloc[-3:].tolist() == pytest.approx(price[-3:].tolist())
    assert frames.volume["OLD"].iloc[-3:].tolist() == [20.0, 20.0, 20.0]
    assert frames.close["NEW"].equals(before[("NEW", "Close")].rename("NEW"))
    assert frames.close["ANY"].equals(before[("ANY", "Close")].rename("ANY"))
    pd.testing.assert_frame_equal(store, before)   # the shared store is never written


def test_a_gap_before_the_last_print_is_not_filled(renamed):
    old, new, _ = _series()
    old[-10] = np.nan
    frames = ps.from_screener(_store(old, new))
    assert np.isnan(frames.close["OLD"].iloc[-10])
    assert frames.close["OLD"].iloc[-3:].notna().all()


def test_a_pair_that_disagrees_is_left_as_it_is(renamed):
    old, new, _ = _series()
    new = new * 1.05                      # not the same prices: not read across
    frames = ps.from_screener(_store(old, new))
    assert frames.close["OLD"].iloc[-3:].isna().all()


def test_too_short_an_overlap_is_left_as_it_is(renamed):
    old, new, price = _series()
    new = np.full(len(DAYS), np.nan)
    new[-5:] = price[-5:]                 # two common sessions, fewer than ALIAS_MIN_OVERLAP
    frames = ps.from_screener(_store(old, new))
    assert frames.close["OLD"].iloc[-3:].isna().all()


def test_a_ticker_no_list_reads_is_not_filled(monkeypatch):
    monkeypatch.setattr(nse_identity, "screener_renames", lambda present, **_: {"OLD": "NEW"})
    monkeypatch.setattr(ps, "_aliased_tickers", lambda: set())
    old, new, _ = _series()
    frames = ps.from_screener(_store(old, new))
    assert frames.close["OLD"].iloc[-3:].isna().all()


def test_the_new_ticker_is_the_old_ones_history_then_its_own(monkeypatch):
    """S227, owner 6 Dec 2026 ("let's do it now only"): the list reads the stock under the new ticker. Its
    series is the old ticker's rows up to that one's last print, then its own: the same splice as S272's,
    so the rename moves no figure. On 28 Nov 2025 SHUKRAMED's row read 2,176,158 shares where BSE's
    bhavcopy and SHUKRAPHAR read 291,105 (close 38.68 on all three)."""
    monkeypatch.setattr(nse_identity, "screener_renames", lambda present, **_: {"OLD": "NEW"})
    monkeypatch.setattr(ps, "_aliased_tickers", lambda: {"NEW"})
    old, new, price = _series()
    new[-30] = np.nan                     # a hole inside the new ticker's own run
    store = _store(old, new)
    store.loc[DAYS[-20], ("NEW", "Volume")] = 999.0      # a common session whose volume disagrees
    before = store.copy()
    frames = ps.from_screener(store)
    assert frames.close["NEW"].tolist() == pytest.approx(price.tolist())
    assert frames.volume["NEW"].iloc[:-3].eq(10.0).all()        # the old ticker's rows, the 999 included
    assert frames.volume["NEW"].iloc[-3:].eq(20.0).all()        # its own after the old one's last print
    assert frames.close["OLD"].iloc[-3:].isna().all()           # the old ticker is left as it is
    pd.testing.assert_frame_equal(store, before)


def test_the_new_ticker_is_not_filled_from_a_pair_that_disagrees(monkeypatch):
    monkeypatch.setattr(nse_identity, "screener_renames", lambda present, **_: {"OLD": "NEW"})
    monkeypatch.setattr(ps, "_aliased_tickers", lambda: {"NEW"})
    old, new, _ = _series()
    frames = ps.from_screener(_store(old, new * 1.05))
    assert frames.close["NEW"].iloc[:-60].isna().all()


def test_screener_renames_needs_nse_rename_and_one_screener_id(tmp_path, monkeypatch):
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps({"ids": {"A": "1", "B": "1", "C": "2", "D": "3"}}), encoding="utf-8")
    renames = {"A": {"new_symbol": "B"}, "C": {"new_symbol": "D"}, "X": {"new_symbol": "B"}}
    assert nse_identity.screener_renames({"A", "B", "C", "D"}, ids_path=ids, renames=renames) == {"A": "B"}
    # No company under two tickers: the rename tables are not read at all.
    monkeypatch.setattr(nse_identity, "auto_renames", lambda *a, **k: pytest.fail("read the rename tables"))
    assert nse_identity.screener_renames({"A", "C", "D"}, ids_path=ids) == {}


def test_the_nano_alias_is_what_scopes_the_fill():
    """_aliased_tickers is price_tickers over Nano's lists: the S227 alias, nothing wider."""
    from src.engine import systems
    history = systems.nano_history() or {}
    assert ps._aliased_tickers() == {a["new_symbol"] for a in (history.get("aliases") or {}).values()}
