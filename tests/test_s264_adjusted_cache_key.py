"""S264 C01-001: the corporate-action cache is keyed on the data state, not the last row alone.

`_adjusted_frames_shared` returns the whole-history fingerprint of the adjusted closes
(owner decision 3B, S208). Keyed on `frame_memo_key` alone (shape, last date, last row), a
restatement of older rows was a cache hit, and it handed back the old frames and the old
whole-history fingerprint, so the ranking's validity check passed on stale history.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.engine import pipeline
from src.loaders.price_source import PriceFrames

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "app.py").read_text(encoding="utf-8")


def _frames(first: float) -> pd.DataFrame:
    return pd.DataFrame({"A": [first, 11.0, 12.0]}, index=pd.date_range("2026-11-27", periods=3, freq="B"))


def test_the_last_row_key_is_blind_to_a_restated_older_row():
    # The reason for the fix: a restated first row leaves frame_memo_key unchanged.
    assert pipeline.frame_memo_key(_frames(10.0)) == pipeline.frame_memo_key(_frames(5.0))
    assert pipeline.price_fingerprint(_frames(10.0)) != pipeline.price_fingerprint(_frames(5.0))


def test_price_frames_carry_a_data_state():
    pf = PriceFrames(adj_close=_frames(1.0), close=_frames(1.0), high=None, low=None,
                     volume=_frames(1.0), source="screener", intraday=False)
    assert pf.data_state == ""


def test_the_resolver_sets_the_state_from_every_input():
    body = APP[APP.index("def _resolve_price_source("):APP.index("def _load_tv_cached(")]
    assert "src.data_state = " in body
    state = body[body.index("src.data_state = "):]
    state = state[:state.index("if src.weekly_fill")]
    for part in ("store_revision", "symbols_key", "inputs_key"):
        assert part in state, part


def test_the_corporate_action_key_includes_the_state():
    line = next(x for x in APP.splitlines() if x.strip().startswith("p_hash_raw ="))
    assert "_src.data_state" in line and "frame_memo_key(adj_close)" in line
