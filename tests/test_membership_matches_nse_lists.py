"""Each index's latest point-in-time membership equals NSE's own list file (audit,
8 Nov 2026: the Nifty 500 history kept ICICIPRULI after NSE renamed it ICICILIFE on
23 Oct; nothing compared the two). DUMMY* placeholders are left out, and a stock in
NSE's file that is a fresh listing above the index count (a demerged company NSE keeps
until its exclusion notice) is allowed, as docs/DATA_CORRECTNESS.md explains.

S264 T02-009: a missing history or list file failed nothing (both skipped), up to three
NSE names could be absent from our history in any index, and the Nifty 500 (the
Backtest's default index), the Nifty 100 and the Nifty 1000 were not compared at all.
Now a missing file fails, and an absent name is allowed only for the stocks NSE carries
above the index's size: a 50-stock index whose file lists 50 names must match exactly."""
from pathlib import Path

import pandas as pd
import pytest

from src.engine import index_universe as iu
from src.engine.membership import members_on

ROOT = Path(__file__).resolve().parents[1]
LISTS = ROOT / "data" / "indices"
FILES = {
    "nifty_50": "ind_nifty50list.csv",
    "nifty_next_50": "ind_niftynext50list.csv",
    "nifty_midcap_150": "ind_niftymidcap150list.csv",
    "nifty_smallcap_250": "ind_niftysmallcap250list.csv",
    "nifty_microcap_250": "ind_niftymicrocap250_list.csv",
    "nifty_total_market": "ind_niftytotalmarket_list.csv",
    "nifty_1000": "ind_nifty1000_list.csv",
}
# The sync does not download NSE's own Nifty 100 and Nifty 500 files. NSE defines both by their
# parts (index methodology: the Nifty 100 is the Nifty 50 and the Next 50; the Nifty 500 is the
# Nifty 100, the Midcap 150 and the Smallcap 250), so NSE's part files give their lists. On
# 1 Dec 2026 NSE's own ind_nifty500list.csv on both its hosts held 501 names, these parts' 501
# with HEGRAPHITE among them (data/reference/nse/anchor_checks.jsonl).
PARTS = {
    "nifty_100": ("nifty_50", "nifty_next_50"),
    "nifty_500": ("nifty_50", "nifty_next_50", "nifty_midcap_150", "nifty_smallcap_250"),
}
# Each index's size by NSE's methodology; a file longer than this carries a fresh listing.
SIZE = {"nifty_50": 50, "nifty_next_50": 50, "nifty_100": 100, "nifty_midcap_150": 150,
        "nifty_smallcap_250": 250, "nifty_microcap_250": 250, "nifty_500": 500,
        "nifty_total_market": 750, "nifty_1000": 1000}


def _latest(key: str) -> set[str]:
    hist = iu.index_history(key)
    assert hist is not None, f"no stored history for {key} in data/membership_history.json"
    dates = [c["date"] for c in hist.get("changes", [])] + [hist["baseline"]["date"]]
    return set(members_on(hist, pd.Timestamp(max(dates))))


def _nse_list(key: str) -> set[str]:
    if key in PARTS:
        return set().union(*(_nse_list(part) for part in PARTS[key]))
    path = LISTS / FILES[key]
    assert path.exists(), f"{path.name} is not in the checkout (the sync commits it)"
    return {s for s in pd.read_csv(path)["Symbol"].astype(str).str.strip() if not s.startswith("DUMMY")}


@pytest.mark.parametrize("key", sorted({*FILES, *PARTS}))
def test_latest_membership_equals_nses_list(key):
    listed = _nse_list(key)
    ours = _latest(key)
    missing = sorted(ours - listed)          # we hold a name NSE no longer lists: a missed exit or rename
    assert not missing, f"{key}: in our history but not NSE's list: {missing}"
    extra = sorted(listed - ours)
    above_size = max(len(listed) - SIZE[key], 0)
    assert len(extra) <= above_size, (
        f"{key}: in NSE's list but not our history: {extra}; NSE lists {len(listed)} for an index of "
        f"{SIZE[key]}, so at most {above_size} can be a fresh listing carried above its size")


def test_every_index_the_backtest_offers_is_compared_and_has_a_size():
    """An index added to the Backtest's picker without a list to compare fails here."""
    assert set(iu.INDICES) <= {*FILES, *PARTS}
    assert set(SIZE) == {*FILES, *PARTS}
