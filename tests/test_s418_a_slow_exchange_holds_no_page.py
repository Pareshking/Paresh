"""S418 (1 Jan 2027): the first page after a start stood for 126 seconds while NSE sent the market caps slowly, although the copy
beside it was of the same day. A visitor asks NSE only when the copy is older or lacks a symbol, and waits a few seconds in all."""
from __future__ import annotations

import time
from datetime import date, datetime

import pandas as pd
import pytest

from src.core import startup_metrics as metrics
from src.core.market_time import INDIA_TZ
from src.loaders import mcap_loader


@pytest.fixture
def copy(tmp_path, monkeypatch):
    """The committed copy of Friday 1 January 2027, read on that evening; no cache yet."""
    held = tmp_path / "caps.csv"
    pd.DataFrame({"Symbol": ["TCS", "INFY"], "MarketCap": [1.2e13, 6e12], "AsOf": "2027-01-01", "Source": "pr_live_zip"}).to_csv(held, index=False)
    monkeypatch.setattr(mcap_loader, "REPO_MCAP_FILE", str(held))
    monkeypatch.setattr(mcap_loader, "_pack", lambda p: p)
    monkeypatch.setattr(mcap_loader, "MCAP_PR_FILE", str(tmp_path / "cache" / "pr.parquet"))
    now = [datetime(2027, 1, 1, 21, 0, tzinfo=INDIA_TZ)]
    days, out = mcap_loader.recent_trading_days, mcap_loader.session_is_downloadable
    monkeypatch.setattr(mcap_loader, "recent_trading_days", lambda n, **k: days(n, as_of=now[0].date(), **k))
    monkeypatch.setattr(mcap_loader, "session_is_downloadable", lambda d: out(d, now=now[0]))
    return now


def _asked(monkeypatch, answer):
    asked = []
    monkeypatch.setattr(mcap_loader, "_fetch_mcap_from_pr_zip", lambda day: (asked.append(day), answer(day))[1])
    return asked


def test_a_copy_of_the_newest_session_is_taken_and_nse_is_not_asked(copy, monkeypatch):
    asked = _asked(monkeypatch, lambda d: {"TCS": 1.0})
    assert mcap_loader.fetch_market_caps(["TCS", "INFY"]).to_dict() == {"TCS": 1.2e13, "INFY": 6e12}
    assert asked == [] and metrics.snapshot()["facts"]["mcap_path"] == "repo_snapshot"


@pytest.mark.parametrize("why", ["older", "lacks"])
def test_nse_is_asked_when_the_copy_is_older_or_lacks_a_symbol(copy, monkeypatch, why):
    if why == "older":
        copy[0] = datetime(2027, 1, 5, 9, 0, tzinfo=INDIA_TZ)   # Tuesday morning: Monday's file is out
    asked = _asked(monkeypatch, lambda d: {"TCS": 2e13, "INFY": 7e12, "NEW": 1e10} if d >= date(2027, 1, 1) else {})
    got = mcap_loader.fetch_market_caps(["TCS", "NEW"])
    assert asked and got["TCS"] == 2e13 and got["NEW"] == 1e10
    assert metrics.snapshot()["facts"]["mcap_path"] == "pr_live_zip"
    assert pd.read_parquet(mcap_loader.MCAP_PR_FILE)["Symbol"].tolist() == ["TCS", "INFY", "NEW"]


def test_a_slow_exchange_holds_the_page_a_moment_only_and_its_file_serves_the_next(copy, monkeypatch):
    copy[0] = datetime(2027, 1, 5, 9, 0, tzinfo=INDIA_TZ)
    monkeypatch.setattr(mcap_loader, "VISITOR_WAIT_S", 0.2)
    _asked(monkeypatch, lambda d: (time.sleep(1.0), {"TCS": 2e13, "INFY": 7e12})[1])
    start = time.monotonic()
    first = mcap_loader.fetch_market_caps(["TCS", "INFY"])
    assert time.monotonic() - start < 0.9 and first["TCS"] == 1.2e13
    assert metrics.snapshot()["facts"]["mcap_path"] == "repo_snapshot" and metrics.snapshot()["facts"]["mcap_as_of"] == "2027-01-01"
    for _ in range(50):
        if mcap_loader._is_mcap_cache_fresh():
            break
        time.sleep(0.1)
    assert mcap_loader.fetch_market_caps(["TCS", "INFY"])["TCS"] == 2e13


def test_the_nightly_sync_always_asks_and_waits(copy, monkeypatch):
    monkeypatch.setattr(mcap_loader, "VISITOR_WAIT_S", 0.01)
    asked = _asked(monkeypatch, lambda d: (time.sleep(0.1), {"TCS": 3e13})[1])
    assert mcap_loader.fetch_market_caps(["TCS"], force_refresh=True)["TCS"] == 3e13 and asked
