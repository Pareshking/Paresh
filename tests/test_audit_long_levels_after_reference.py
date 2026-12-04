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
    # The reference is a snapshot that ends before ours, as the ones ending 1 Oct 2026 did.
    out = levels(ours, _frame(BONUS=ref, CONSOL=ref, SAME=ref).iloc[:250])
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


def test_a_reference_that_runs_to_our_last_close_gets_no_ratio():
    # S264 C10-013 (a): a wrong 1:1 bonus applied to our whole history scored as a match against a
    # reference that covers every day we do, so no action can have fallen after it.
    rng = np.random.default_rng(5)
    ref = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(DAYS)))), index=DAYS)
    out = levels(_frame(WRONG=ref * 0.5), _frame(WRONG=ref))
    assert out.loc["WRONG", "after_reference"] == "" and out.loc["WRONG", "within_2pct"] == 0.0


def test_one_level_step_is_one_break():
    # S264 C10-013 (b): a 1:2 step in ours on day 150 with a noisy day after it read as two breaks.
    from audit_long_prices import breaks

    rng = np.random.default_rng(6)
    ref = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.005, len(DAYS)))), index=DAYS)
    ours = ref.copy()
    ours.iloc[150:] *= 0.5
    ours.iloc[153] *= 1.08                            # one bad print three days after the step
    out = breaks(_frame(X=ours), _frame(X=ref), "ref")
    assert len(out) == 1 and out.iloc[0]["date"] == DAYS[150].date() and out.iloc[0]["who"] == "ours"


def _snapshot_case():
    """ours: WRONG carries a 1:1 bonus over its whole history that NSE's raw closes never had; REAL had a real
    1:1 bonus on day 280; RENAMED trades under this ticker only from day 270. The reference ends on day 249."""
    rng = np.random.default_rng(8)
    px = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(DAYS)))), index=DAYS)
    ours = _frame(WRONG=px * 0.5, REAL=px * 0.5, RENAMED=px * 0.5)
    day = np.arange(len(DAYS))
    raw = _frame(WRONG=px * 0.5, REAL=px.where(day < 280, px * 0.5), RENAMED=px * 0.5)
    raw.loc[day < 270, "RENAMED"] = np.nan
    ref = _frame(WRONG=px, REAL=px, RENAMED=px).iloc[:250]
    return ours, raw, ref


def test_a_clean_ratio_with_no_action_after_the_snapshot_is_a_fault():
    # S264 C10-013 (a): the ratio is given only where the reference ends before the stock's last action.
    from audit_long_prices import last_actions

    ours, raw, ref = _snapshot_case()
    act = last_actions(ours, raw)
    assert pd.isna(act.loc["WRONG", "last_action"]) and act.loc["REAL", "last_action"] == DAYS[280]
    assert act.loc["RENAMED", "raw_first"] == DAYS[270]
    out = levels(ours, ref, act)
    assert out.loc["WRONG", "after_reference"] == "" and out.loc["WRONG", "within_2pct"] == 0.0
    assert out.loc["WRONG", "action_checked"]
    assert out.loc["REAL", "after_reference"] == "1:2 split or 1:1 bonus" and out.loc["REAL", "within_2pct"] == 1.0
    assert out.loc["REAL", "action_checked"]
    # Raw closes that start after the snapshot cannot tell: the ratio is given, and named unchecked.
    assert out.loc["RENAMED", "after_reference"] == "1:2 split or 1:1 bonus"
    assert not out.loc["RENAMED", "action_checked"]
    # Without the raw pack, as before.
    assert (levels(ours, ref)["after_reference"] != "").all()


def test_main_finds_the_raw_pack_next_to_the_long_file(tmp_path):
    import json

    from audit_long_prices import main

    ours, raw, ref = _snapshot_case()
    ours.to_parquet(tmp_path / "nse_long_close.parquet")
    ref.to_parquet(tmp_path / "ref.parquet")
    pack = raw.stack().rename("close").rename_axis(["date", "symbol"]).reset_index()
    pack = pack.assign(series="EQ", prev_close=pack["close"], high=pack["close"], low=pack["close"],
                       volume=1.0, value=pack["close"])
    pack.to_parquet(tmp_path / "nse_raw_pack.parquet", index=False)
    assert main(["--ours", str(tmp_path / "nse_long_close.parquet"), "--ref", f"r={tmp_path / 'ref.parquet'}",
                 "--out", str(tmp_path / "audit")]) == 0
    s = json.loads((tmp_path / "audit" / "summary.json").read_text())
    assert s["raw_pack"] and s["r_levels"]["after_reference"] == {"REAL": "1:2 split or 1:1 bonus",
                                                                   "RENAMED": "1:2 split or 1:1 bonus"}
    assert s["r_levels"]["after_reference_unchecked"] == ["RENAMED"]
