"""S264 K01-021: a day another run published while this one fetched it is not published again.

The daily sync and nse_collect.yml both run nse_collect.collect, in different concurrency groups, and GitHub
starts both late; on 4 Dec 2026 they ran in the same seconds. Readers follow the day's current.json, the last one
written, so a copy without the full file's rows could replace one with them. Owner, 11 Dec 2026: "Re-check first".
"""

from __future__ import annotations

import datetime as dt
import sys
import types
from datetime import date

from scripts import nse_collect as nc
from tests.test_nse_bundle import BUNDLE


def _publisher(published):
    def publish(path, **kw):
        published.append(kw["dataset"])
    return publish


def test_a_day_published_by_another_run_during_the_fetch_is_not_published_again(tmp_path):
    d1, d2 = date(2026, 9, 25), date(2026, 9, 24)
    on_r2: set[date] = set()

    def fetch(day):
        if day == d1:
            on_r2.add(d1)          # the other run publishes d1 while this one is fetching it
        return BUNDLE

    published, lines = [], []
    stats = nc.collect([d1, d2], fetch=fetch, publish=_publisher(published), workdir=tmp_path,
                       sleep=lambda s: None, log=lines.append, held=lambda d: d in on_r2)
    assert stats["held"] == [d1]
    assert stats["published"] == [d2]
    assert published.count("nse/prices_daily") == 1          # d2's only
    assert any(line.startswith(f"NSE_HELD {d1}") for line in lines)


def test_the_check_runs_after_the_full_file_is_read(tmp_path):
    """The window the re-check closes is the whole fetch, the full file's included."""
    day = date(2026, 9, 25)
    order = []

    def fetch_full(d):
        order.append("full")
        return None

    def held(d):
        order.append("held")
        return False

    nc.collect([day], fetch=lambda d: BUNDLE, publish=lambda *a, **k: None, workdir=tmp_path,
               sleep=lambda s: None, log=lambda *_: None, fetch_full=fetch_full, held=held)
    assert order == ["full", "held"]


def test_without_held_every_fetched_day_is_published_as_before(tmp_path):
    published = []
    stats = nc.collect([date(2026, 9, 25)], fetch=lambda d: BUNDLE, publish=_publisher(published),
                       workdir=tmp_path, sleep=lambda s: None, log=lambda *_: None)
    assert stats["published"] == [date(2026, 9, 25)] and stats["held"] == []
    assert "nse/prices_daily" in published


def test_the_run_asks_r2_for_the_days_prices_pointer(monkeypatch):
    asked_keys, seen = [], {}

    class Archive:
        def list_keys(self, prefix):
            return []

        def exists(self, key):
            asked_keys.append(key)
            return True

    r2 = types.SimpleNamespace(R2Archive=lambda cfg: Archive(),
                               R2Config=types.SimpleNamespace(from_env=lambda: None))
    monkeypatch.setitem(sys.modules, "src.storage.r2", r2)
    monkeypatch.setitem(sys.modules, "scripts.r2_publish", types.SimpleNamespace(publish=None))
    monkeypatch.setattr(nc, "ist_now", lambda: dt.datetime(2026, 11, 9, 9, 0))
    monkeypatch.setattr(nc.nse_calendar, "announced_sessions", lambda: [])

    def fake_collect(days, **kw):
        seen["held"] = kw["held"](date(2026, 11, 9))
        return {"published": [], "absent": [], "failed": [], "blocked": False,
                "closed": [], "out_of_time": False, "held": [date(2026, 11, 9)]}

    monkeypatch.setattr(nc, "collect", fake_collect)
    assert nc.main(["--recent", "1", "--delay", "0"]) == 0
    assert seen["held"] is True
    assert asked_keys == ["archive/manifests/nse/prices_daily/2026-11-09/current.json"]
