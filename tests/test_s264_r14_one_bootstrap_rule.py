"""S264 C12-033: the Screener bootstrap keeps a session by the nightly's settle rule and checks before it writes.

Its own `_drop_unsettled` kept a session at the 15:30 bell where the nightly waits for Screener's 22:30 IST settle (a
kept row is never overwritten: the intraday trap), and it merged into the store before its refusal checks, so a
"refusing bootstrap" exit still left the store changed.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from scripts import screener_bootstrap_10y as boot
from scripts import sync_screener

ROOT = Path(__file__).resolve().parents[1]


def test_the_bootstrap_has_no_settle_rule_of_its_own():
    tree = ast.parse((ROOT / "scripts" / "screener_bootstrap_10y.py").read_text(encoding="utf-8"))
    assert not [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_drop_unsettled"]
    assert boot._drop_unsettled is sync_screener._drop_unsettled


def _store(dates, symbols=("AAA", "BBB")) -> pd.DataFrame:
    cols = pd.MultiIndex.from_product([list(symbols), ["Close", "Volume"]])
    return pd.DataFrame(np.arange(len(dates) * len(cols), dtype=float).reshape(len(dates), len(cols)) + 1,
                        index=pd.DatetimeIndex(dates), columns=cols)


def _wire(monkeypatch, tmp_path, fetched: pd.DataFrame, complete: str = "yes") -> Path:
    store = tmp_path / "screener_prices.parquet"
    _store(pd.bdate_range("2026-01-05", "2026-01-30")).to_parquet(store)
    monkeypatch.setattr(boot.sl, "SCREENER_PRICES_FILE", str(store))
    monkeypatch.setattr(boot, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": ["AAA", "BBB"]}))
    monkeypatch.setattr(boot.sl, "load_ids", lambda: {})
    monkeypatch.setattr(boot.sl, "save_ids", lambda ids: None)
    monkeypatch.setattr(boot.sl, "fetch_universe", lambda *a, **k: (fetched, {}, []))
    monkeypatch.setattr(boot.metrics, "snapshot", lambda: {"facts": {"screener_run_complete": complete}})
    return store


def test_a_refusing_run_leaves_the_store_as_it_was(monkeypatch, tmp_path):
    # Ten weeks of history: short of the 400 sessions older than 370 days the check wants.
    store = _wire(monkeypatch, tmp_path, _store(pd.bdate_range("2025-11-03", "2026-01-09")))
    before = store.read_bytes()
    assert boot.run() == 1
    assert store.read_bytes() == before
    assert not (tmp_path / "screener_prices.parquet.bootstrap").exists()


def test_a_partial_fetch_is_refused_before_any_merge(monkeypatch, tmp_path):
    store = _wire(monkeypatch, tmp_path, _store(pd.bdate_range("2016-01-04", "2026-01-09")), complete="no")
    before = store.read_bytes()
    assert boot.run() == 1
    assert store.read_bytes() == before


def test_a_passing_run_replaces_the_store(monkeypatch, tmp_path):
    store = _wire(monkeypatch, tmp_path, _store(pd.bdate_range("2016-01-04", "2026-01-09")))
    assert boot.run() == 0
    merged = pd.read_parquet(store)
    assert merged.index.min() == pd.Timestamp("2016-01-04") and merged.index.max() == pd.Timestamp("2026-01-30")
    assert not (tmp_path / "screener_prices.parquet.bootstrap").exists()
