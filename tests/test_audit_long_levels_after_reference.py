"""The levels audit compares a stock split after a reference's snapshot on the split's ratio.

1 Dec 2026: the Saturday breach that held the long file back (S225 (1)) was TECHM's 1:1 bonus
(ex 30 Nov 2026) and CCAVENUE's Re 1 -> Rs 10 consolidation (13 Oct 2026), both correctly
adjusted (Screener.in, 1 Dec: TECHM 906.95 on 27 Nov, CCAVENUE 149.00 on 9 Oct, ours the same),
against reference snapshots that end 1 Oct 2026.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from audit_long_prices import levels  # noqa: E402

DAYS = pd.bdate_range("2025-01-01", periods=300)


def _frame(**cols):
    return pd.DataFrame(cols, index=DAYS)


def test_a_clean_ratio_over_the_whole_overlap_is_compared_on_it():
    rng = np.random.default_rng(3)
    ref = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(DAYS)))), index=DAYS)
    ours = _frame(BONUS=ref * 0.5, CONSOL=ref * 10, SAME=ref)
    out = levels(ours, _frame(BONUS=ref, CONSOL=ref, SAME=ref))
    assert out.loc["BONUS", "within_2pct"] == 1.0 and out.loc["BONUS", "after_reference"] == "1:2 split or 1:1 bonus"
    assert out.loc["CONSOL", "within_2pct"] == 1.0 and out.loc["CONSOL", "after_reference"] == "10:1 reverse split"
    assert out.loc["SAME", "after_reference"] == ""


def test_a_level_that_is_off_without_a_clean_ratio_still_fails():
    rng = np.random.default_rng(4)
    ref = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(DAYS)))), index=DAYS)
    off = ref * 1.3                                   # no split looks like x1.3
    half = ref.copy()
    half.iloc[150:] *= 0.5                            # a step inside the overlap is a break, not a snapshot
    out = levels(_frame(OFF=off, STEP=half), _frame(OFF=ref, STEP=ref))
    assert out.loc["OFF", "within_2pct"] == 0.0 and out.loc["OFF", "after_reference"] == ""
    assert out.loc["STEP", "after_reference"] == "" and out.loc["STEP", "within_2pct"] < 0.6
