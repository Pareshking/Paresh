"""S264 C01-017, C05-029: different inputs never share a cache key.

`value_fingerprint` sent every frame through the price fingerprint, which gave any
symbol-indexed frame the constant "unknown" and read text cells as NaN: two industry maps
were one key for the Backtest's stored page. Both price-side fingerprints also returned
"unknown" on any error, so two frames that failed to hash matched each other.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core.disk_memo import value_fingerprint
from src.engine import pipeline


def test_two_industry_maps_are_two_keys():
    a = pd.Series({"TCS": "IT", "INFY": "IT"})
    b = pd.Series({"TCS": "Banks", "INFY": "IT"})
    assert value_fingerprint(a) != value_fingerprint(b)
    assert value_fingerprint(a) == value_fingerprint(a.copy())


def test_a_text_cell_changes_the_key():
    idx = pd.to_datetime(["2026-01-01", "2026-01-02"])
    d = pd.DataFrame({"Symbol": ["A", "B"], "r": [1.0, 2.0]}, index=idx)
    assert value_fingerprint(d) != value_fingerprint(d.assign(Symbol=["A", "C"]))


def test_a_price_frame_keeps_the_price_fingerprint():
    idx = pd.bdate_range("2026-01-01", periods=5)
    px = pd.DataFrame(np.arange(10, dtype="float64").reshape(5, 2), index=idx, columns=["A", "B"])
    assert value_fingerprint(px) == pipeline.price_fingerprint(px)
    # float32 and float64 copies of the same closes still match (the published snapshot's contract)
    assert pipeline.price_fingerprint(px.astype("float32")) == pipeline.price_fingerprint(px)


def test_a_frame_that_failed_to_hash_matches_nothing(monkeypatch):
    a, b = pd.DataFrame({"x": [1.0]}), pd.DataFrame({"x": [2.0]})
    a.index, b.index = ["not a date"], ["not a date either"]
    # A symbol-indexed numeric frame used to be "unknown" on the price side: both equal.
    ka, kb = pipeline.price_fingerprint(a), pipeline.price_fingerprint(b)
    assert "unknown" not in (ka, kb) and ka != kb
    assert pipeline.price_fingerprint(a) != ka  # a failure never repeats, so it never matches

    def boom(*_a, **_k):
        raise ValueError("cannot read")

    monkeypatch.setattr(pipeline.pd, "to_numeric", boom)
    m1, m2 = pipeline.frame_memo_key(a), pipeline.frame_memo_key(a)
    assert "unknown" not in (m1, m2) and m1 != m2
