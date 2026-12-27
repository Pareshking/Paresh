"""A failed download of the prices before 2010 is tried again after a minute, not kept for the cache's hour (S334)."""
from __future__ import annotations

import pandas as pd

from src.ui.views import backtest_view as bv


def _reader(answers: list):
    cache = []

    def read():
        if not cache:
            cache.append(answers.pop(0))
        return cache[0]
    read.clear = cache.clear
    return read


def test_a_failed_download_is_tried_again_after_a_minute(monkeypatch):
    answers, now = [None, pd.DataFrame({"A": [1.0]})], [0.0]
    read = _reader(answers)
    monkeypatch.setattr(bv, "_early_failed", {})
    monkeypatch.setattr(bv.time, "monotonic", lambda: now[0])
    assert bv._kept_only_if_read(read) is None
    now[0] = 30.0
    assert bv._kept_only_if_read(read) is None and len(answers) == 1     # not on every redraw
    now[0] = 61.0
    assert bv._kept_only_if_read(read) is not None and not bv._early_failed


def test_two_readers_may_find_the_minute_over_together(monkeypatch):
    """The second one finds the note already gone: that is no error."""
    read = _reader([pd.DataFrame({"A": [1.0]})])

    class Shared(dict):
        def get(self, name, default=None):
            return 0.0              # both read it before either took it out
    monkeypatch.setattr(bv, "_early_failed", Shared())
    monkeypatch.setattr(bv.time, "monotonic", lambda: 61.0)
    assert bv._kept_only_if_read(read) is not None
