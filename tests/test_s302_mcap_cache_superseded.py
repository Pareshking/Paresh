"""S302 (11 Dec 2026): a market caps disk cache does not outlive a newer committed day.

The live app read 9 Dec's caps from its own disk cache (`mcap_path` pr_disk_cache, `mcap_as_of` 2026-12-09)
at 01:50 IST on 11 Dec, while the pack and main held 10 Dec's: the cache counts as fresh for 22 hours from when
it was written, and it was read before the pack's copy, so the ribbon read "Late: Market caps · 9 Dec" until the
22 hours ran out. A newer AsOf in the committed snapshot now sets the cache aside.
"""
from datetime import datetime

import pandas as pd
import pytest


@pytest.fixture
def loader(tmp_path, monkeypatch):
    from src.loaders import mcap_loader

    cache = tmp_path / "mcap_nse.parquet"
    snap = tmp_path / "nse_market_caps.csv"
    monkeypatch.setattr(mcap_loader, "MCAP_PR_FILE", str(cache))
    monkeypatch.setattr(mcap_loader, "REPO_MCAP_FILE", str(snap))
    monkeypatch.setattr(mcap_loader, "_pack", lambda path: path)
    monkeypatch.setattr(mcap_loader, "_is_mcap_cache_fresh", lambda: True)

    def blocked(td):
        raise mcap_loader._NSEBlocked("403 in the test")

    monkeypatch.setattr(mcap_loader, "_fetch_mcap_from_pr_zip", blocked)
    return mcap_loader, cache, snap


def _cache(path, day, cap):
    pd.DataFrame({"Symbol": ["RELIANCE", "TCS"], "MarketCap": [cap, cap], "TradeDate": [day, day],
                  "LastUpdated": [datetime.now()] * 2}).to_parquet(path)


def _snapshot(path, day, cap):
    pd.DataFrame({"Symbol": ["RELIANCE", "TCS"], "MarketCap": [cap, cap], "AsOf": [day, day],
                  "Source": ["pr_live_zip"] * 2}).to_csv(path, index=False)


def _facts():
    from src.core import startup_metrics as metrics

    return metrics.snapshot()["facts"]


def test_a_newer_snapshot_sets_the_cache_aside(loader):
    mcap_loader, cache, snap = loader
    _cache(cache, "2026-12-09", 1.0e13)
    _snapshot(snap, "2026-12-10", 2.0e13)

    caps = mcap_loader.fetch_market_caps(["RELIANCE", "TCS"])

    assert caps["RELIANCE"] == 2.0e13
    facts = _facts()
    assert facts["mcap_path"] == "repo_snapshot"
    assert facts["mcap_as_of"] == "2026-12-10"
    assert facts["mcap_pr_cache_superseded"] == "2026-12-09<2026-12-10"


@pytest.mark.parametrize("snapshot_day", ["2026-12-10", "2026-12-09"])
def test_a_cache_as_new_or_newer_is_still_used(loader, snapshot_day):
    """The nightly sync writes the cache before it commits the snapshot: there the cache is the newer one."""
    mcap_loader, cache, snap = loader
    _cache(cache, "2026-12-10", 1.0e13)
    _snapshot(snap, snapshot_day, 2.0e13)

    caps = mcap_loader.fetch_market_caps(["RELIANCE", "TCS"])

    assert caps["RELIANCE"] == 1.0e13
    assert _facts()["mcap_path"] == "pr_disk_cache"
    assert _facts()["mcap_as_of"] == "2026-12-10"


def test_the_snapshot_day_is_its_newest_asof(loader, tmp_path):
    """A stock the day's file lacked keeps its older AsOf (S224 (g)); the snapshot's day is the newest."""
    mcap_loader, _, snap = loader
    pd.DataFrame({"Symbol": ["A", "B"], "MarketCap": [1.0, 2.0], "AsOf": ["2026-12-07", "2026-12-10"],
                  "Source": ["pr_live_zip"] * 2}).to_csv(snap, index=False)
    assert mcap_loader._snapshot_as_of() == "2026-12-10"


def test_no_snapshot_keeps_the_cache(loader):
    mcap_loader, cache, _ = loader
    _cache(cache, "2026-12-09", 1.0e13)
    assert mcap_loader._snapshot_as_of() == ""
    assert mcap_loader.fetch_market_caps(["RELIANCE", "TCS"])["RELIANCE"] == 1.0e13
