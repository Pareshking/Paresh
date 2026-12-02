"""A corrupt membership file is said and refused, never a quiet switch to today's list (S264 C05-020).

load_history_or_none swallowed the error and returned None, which the backtester reads
as "no point-in-time history": the record writer printed "months will use the current
universe" and would have frozen a month scored on today's Nifty Total Market.
"""
from __future__ import annotations

import json
import logging

from src.engine import membership
from tests.test_s92_guards import _run_freeze


def test_a_corrupt_file_is_logged_as_an_error(tmp_path, caplog):
    bad = tmp_path / "membership_history.json"
    bad.write_text('{"baseline": {"date": "2025-12-31", "symbols": ["A"]}, "chan', encoding="utf-8")
    with caplog.at_level(logging.ERROR):
        assert membership.load_history_or_none(bad) is None
    assert any("cannot be read" in r.getMessage() and r.levelno == logging.ERROR for r in caplog.records)
    assert membership.unreadable_reason(bad).startswith("JSONDecodeError")
    assert membership.unreadable_reason(tmp_path / "absent.json") is None      # missing: reported elsewhere
    assert membership.unreadable_reason() is None                               # the committed file reads


def test_the_record_writer_refuses_on_a_corrupt_file_and_writes_nothing(monkeypatch, tmp_path, capsys):
    bad = tmp_path / "membership_history.json"
    bad.write_text("[1, 2", encoding="utf-8")
    monkeypatch.setattr(membership, "HISTORY_PATH", bad)
    # A clean replay (0.02, as stored), so only the membership file can stop the freeze.
    code, before, after = _run_freeze(monkeypatch, tmp_path, 0.02, {})
    assert code == 1
    assert after == json.loads(before)
    out = capsys.readouterr().out
    assert "membership_history.json cannot be read" in out and "refusing to freeze" in out
