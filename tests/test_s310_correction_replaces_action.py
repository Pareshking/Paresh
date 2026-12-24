"""S310 F21 (audit 23 Dec 2026, U05a-01): a notes.json correction steps aside only for an applied factor it matches.

`uncovered()` dropped a correction whenever any factor sat within 3 days of it, without comparing the two (written
for SHRIRAMFIN 2025, a split in notes.json and later in NSE's list, which applied twice). CCAVENUE's (ex-INFIBEAM)
rights of 26 Jun 2025 is priced x0.979 in the two-year file (the row's stale Rs 10 face value: an issue at Rs 19,
where it was Rs 10 on the Re 1 face value since 2017) and the correction's x0.8933 (MarketLens, Yahoo and source B
flat) was dropped, so its earlier closes stood ~9.6% high and 26 Jun read -15.7% where MarketLens and SS read -7.6%.
Now a correction that matches the applied factor (|log ratio| < CORRECTION_MATCH) steps aside, and one that does
not replaces it.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.loaders import nse_prices as npx

IDX = pd.bdate_range("2025-06-02", "2025-07-15")
# NSE's raw closes for INFIBEAM (CCAVENUE since Feb 2026), 19 Jun to 1 Jul 2025, from the two-year file.
REAL = {"2025-06-19": 21.45, "2025-06-20": 20.97, "2025-06-23": 20.09, "2025-06-24": 20.40, "2025-06-25": 21.20,
        "2025-06-26": 17.49, "2025-06-27": 16.79, "2025-06-30": 16.55, "2025-07-01": 16.76}
# The row in data/nse_prices/actions.parquet, and the correction in data/nse_prices/notes.json.
RIGHTS = {"symbol": "CCAVENUE", "series": "EQ", "kind": "rights", "ex_date": pd.Timestamp("2025-06-26"),
          "purpose": "Rights 67:267 @ Premium Rs 9/-", "price_factor": np.nan, "face_value": 10.0}
CORRECTION = {"symbol": "CCAVENUE", "before": "2025-06-26", "factor": 0.8933, "evidence": "test"}


def _closes() -> pd.DataFrame:
    s = pd.Series(np.nan, index=IDX)
    for d, v in REAL.items():
        s[pd.Timestamp(d)] = v
    return pd.DataFrame({"CCAVENUE": s.bfill().ffill(), "FLAT": 10.0}, index=IDX)


def _step(series: pd.Series, day: str) -> float:
    d = pd.Timestamp(day)
    return float(series[series.index >= d].iloc[0] / series[series.index < d].iloc[-1])


def test_ccavenues_correction_replaces_the_rights_factor_it_disagrees_with():
    closes, actions = _closes(), pd.DataFrame([RIGHTS])
    before, _ = npx.adjusted_close(closes, actions, ["CCAVENUE"])
    assert np.isclose(_step(before["CCAVENUE"], "2025-06-26"), 17.49 / (21.20 * 0.9792), atol=1e-3)   # x0.979 applied
    out, rep = npx.adjusted_close(closes, actions, ["CCAVENUE"], notes={"corrections": [CORRECTION]})
    assert rep["corrections_replacing_an_action"] == ["CCAVENUE 2025-06-26"]
    assert rep["corrections_superseded_by_an_action"] == []
    s = out["CCAVENUE"]
    assert np.isclose(_step(s, "2025-06-26"), 17.49 / (21.20 * 0.8933), atol=1e-4)   # -7.6%, as MarketLens and SS
    # Every earlier close times the correction alone, not the correction on top of x0.979.
    early = s[s.index < pd.Timestamp("2025-06-26")]
    assert np.allclose(early, closes["CCAVENUE"][early.index] * 0.8933, rtol=1e-5)
    assert (s[s.index >= pd.Timestamp("2025-06-26")] == closes["CCAVENUE"][s.index >= pd.Timestamp("2025-06-26")]
            .astype("float32")).all()


def test_a_correction_that_matches_the_applied_factor_still_steps_aside():
    # SHRIRAMFIN's case: the same action in notes.json and in NSE's list must not apply twice.
    closes, actions = _closes(), pd.DataFrame([RIGHTS])
    out, rep = npx.adjusted_close(closes, actions, ["CCAVENUE"],
                                  notes={"corrections": [{**CORRECTION, "factor": 0.979}]})
    assert rep["corrections_superseded_by_an_action"] == ["CCAVENUE 2025-06-26"]
    assert rep["corrections_replacing_an_action"] == []
    assert np.isclose(_step(out["CCAVENUE"], "2025-06-26"), 17.49 / (21.20 * 0.9792), atol=1e-3)


def test_uncovered_compares_the_factors_in_its_window():
    factors = pd.DataFrame(1.0, index=IDX, columns=["A", "B", "C"])
    factors.loc[pd.Timestamp("2025-06-26"), ["A", "B", "C"]] = 0.5
    factors.loc[pd.Timestamp("2025-06-27"), "C"] = 0.9                       # a second action two days on
    corrections = [{"symbol": "A", "before": "2025-06-27", "factor": 0.505},   # matches 0.5: steps aside
                   {"symbol": "B", "before": "2025-06-26", "factor": 0.25},    # does not: replaces it
                   {"symbol": "C", "before": "2025-06-26", "factor": 0.5},     # matches one of the two: aside
                   {"symbol": "FAR", "before": "2025-06-26", "factor": 0.8}]   # nothing applied: kept
    keep, skipped, replaced = npx.uncovered(corrections, factors, None)
    assert skipped == ["A 2025-06-27", "C 2025-06-26"] and replaced == ["B 2025-06-26"]
    assert [c["symbol"] for c in keep] == ["B", "FAR"]
    assert factors["B"].eq(1.0).all() and factors.loc[pd.Timestamp("2025-06-26"), "A"] == 0.5
    assert factors["C"].prod() == 0.45                                         # both left as applied
