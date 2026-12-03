"""S171: the weekly Screener earnings build (scripts/screener_earnings.py) against the committed data it reads and
writes: index membership history, today's Nifty 1000 list and data/reference/screener_earnings.csv.

Data checks, kept apart from test_screener_earnings.py (S264 T04-003) so the conftest marks only these `live_data`
and the code-path tests there run without them. The nightly sync and the weekly build rewrite these files: assert
dated facts and invariants, never the newest value. The same rules are tested on fixtures in
test_screener_earnings.py (test_members_..., test_the_quarter_coming_in_...).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location("screener_earnings", ROOT / "scripts" / "screener_earnings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_tata_motors_out_of_the_demerger_quarters_and_their_year_after():
    m = _script()
    for qe in ("2025-09-30", "2025-12-31", "2026-09-30"):
        assert not ({"TMPV", "TMCV", "TATAMOTORS"} & m.members("nifty_500", qe))
    assert "TMPV" in m.members("nifty_50", "2026-06-30")


def test_rajesh_exports_is_left_out_of_every_index_sum():
    m = _script()
    assert "RAJESHEXPO" in m.LEFT_OUT
    for key in m.research.INDICES:
        assert "RAJESHEXPO" not in m.members(key, "2025-09-30")


def test_the_built_file_holds_complete_quarters_for_eight_indices():
    """The committed file against the build's own rules (screener_earnings.COMPLETE_SHARE, PARTIAL_SHARE, read from
    the script): a complete quarter has COMPLETE_SHARE of the Nifty 500 reporting sales both years; the one quarter
    after them may be published "so far" from PARTIAL_SHARE (publishable). S264 T04-001: the 0.9 check ran on every
    row, so the first partial quarter published (about mid-January 2027) would have failed correct data."""
    m = _script()
    df = pd.read_csv(ROOT / "data" / "reference" / "screener_earnings.csv")
    df["complete"] = df["complete"].astype(str).str.lower().isin(("true", "1"))
    assert set(df["index"]) == {"Nifty 50", "Nifty Next 50", "Nifty Midcap 150", "Nifty Smallcap 250",
                                "Nifty Microcap 250", "Nifty 500", "Nifty Total Market", "Nifty 1000"}   # S230
    n500 = df[(df["index"] == "Nifty 500") & (df["measure"] == "sales_agg_yoy") & (df["scope"] == "all")]
    done = n500[n500["complete"]]
    assert len(done) and (done["used"] >= m.COMPLETE_SHARE * done["members"]).all()
    partial = n500[~n500["complete"]]
    assert partial["quarter_end"].nunique() <= 1 and (partial["quarter_end"] > done["quarter_end"].max()).all()
    assert (partial["used"] >= m.PARTIAL_SHARE * partial["size"]).all()
    assert {"pat_agg_yoy", "pat_xoi_agg_yoy", "sales_median_yoy"} <= set(df["measure"])


def test_the_nifty_1000_is_in_the_latest_quarter_only():
    # S230 (owner, 25 Nov 2026: "Latest quarter only"): only today's list is stored, right for the newest quarter.
    from src.engine import earnings_review as er
    df = pd.read_csv(ROOT / "data" / "reference" / "screener_earnings.csv")
    k = df[df["index"] == "Nifty 1000"]
    newest = df[df["complete"].astype(str).str.lower().isin(("true", "1"))]["quarter_end"].max()
    assert len(k) and (k["quarter_end"] >= newest).all()
    assert "Nifty 1000" in er.LATEST_INDICES and "Nifty 1000" not in er.OUR_INDICES
    assert er.ours().values["Nifty 1000"]["pat_agg_yoy"] is not None
    assert er.ours_history("Nifty Total Market", "pat_agg_yoy").size >= 8
