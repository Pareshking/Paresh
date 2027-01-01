"""The Backtest page opens on the newest live rules by itself, and a failed download is not kept for an hour (S334)."""
from __future__ import annotations

import importlib

import pandas as pd
import pytest

from src.engine import backtest_page as bp
from src.engine import track_record as tr
from src.ui.views import backtest_view as bv


@pytest.fixture
def reload_page():
    yield lambda: importlib.reload(bp)
    importlib.reload(bp)


def test_a_later_live_rule_moves_the_page(monkeypatch, reload_page):
    june = pd.Period("2027-06", "M")
    before = tr.live_config("2027-05")
    with monkeypatch.context() as m:
        m.setattr(tr, "LIVE_RULE_CHANGES", (*tr.LIVE_RULE_CHANGES, (june, {"buffer_n": 70})))
        assert tr.live_config("2027-05") == before                      # the months before it do not move
        page = reload_page()
        assert {**before, "buffer_n": 70} == page.DEFAULT_CONFIG and page.default_run()["buffer_n"] == 70
        assert tr.newest_rules_from() == june
    assert tr.live_config(tr.LATER_FROM) == reload_page().DEFAULT_CONFIG


def test_the_changes_are_in_date_order():
    months = [since for since, _ in tr.LIVE_RULE_CHANGES]
    assert months == sorted(set(months))


def test_a_failed_download_is_tried_again_after_a_minute(monkeypatch):
    answers, now, cache = [None, pd.DataFrame({"A": [1.0]})], [0.0], []

    def read():
        if not cache:
            cache.append(answers.pop(0))
        return cache[0]
    read.clear = cache.clear
    monkeypatch.setattr(bv, "_early_failed", {})
    monkeypatch.setattr(bv.time, "monotonic", lambda: now[0])
    assert bv._kept_only_if_read(read) is None
    now[0] = 30.0
    assert bv._kept_only_if_read(read) is None and len(answers) == 1     # not on every redraw
    now[0] = 61.0
    assert bv._kept_only_if_read(read) is not None and not bv._early_failed
