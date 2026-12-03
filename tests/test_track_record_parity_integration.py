"""The month freeze reports frozen-ledger parity on both series, and a red parity refuses before anything is written.

Run through scripts/update_track_record.py's main with its data sources replaced (the harness of
tests/test_s92_guards.py), not read as text. S264 T04-016: these greps read the script from a cwd-relative path and
split it on a comment, so a reworded comment raised IndexError and broken logic under the same lines passed.
"""
from __future__ import annotations

import json

import pytest

import tests.test_s92_guards as s92
from tests.test_s92_guards import _run_freeze

# December 2025 lies before every replay curve the harness builds; January drifts on both series (stored strategy
# 2.00% and benchmark 1.50%, against the replay's 2.50% and 1.00%).
_RED_LEDGER = {"inception": "2025-12", "months": {
    "2025-12": {"strategy": 0.01, "benchmark": 0.0},
    "2026-01": {"strategy": 0.02, "benchmark": 0.015},
}}


@pytest.fixture
def red_ledger(monkeypatch):
    monkeypatch.setattr(s92, "LEDGER", _RED_LEDGER)


def test_track_record_updater_reports_strategy_and_benchmark_parity(red_ledger, monkeypatch, tmp_path, capsys):
    code, _before, _after = _run_freeze(monkeypatch, tmp_path, 0.025, {}, "--dry-run")
    out = capsys.readouterr().out.splitlines()
    assert "→ frozen-ledger parity: 0 match, 0 accepted, 1 drift, 1 missing periods, 0 not comparable " \
           "(tolerance ±0.0500%)" in out
    assert "  ! missing recomputed data for 2025-12: strategy, benchmark" in out
    drift = [line for line in out if line.startswith("  ! drift 2026-01: ")]
    assert len(drift) == 1, out
    assert "benchmark +1.50% → +1.00% (Δ -0.50%)" in drift[0]
    assert "strategy +2.00% → +2.50% (Δ +0.50%)" in drift[0]
    assert drift[0].endswith("— stored value stands")
    assert code == 1


def test_a_red_parity_refuses_the_freeze_before_anything_is_written(red_ledger, monkeypatch, tmp_path, capsys):
    # S92 (owner, 7 Nov 2026): parity was diagnostic only until October 2026 was
    # struck on a store carrying BSE closes. Now a red comparison refuses a new
    # month, before save_ledger, except in a deliberate --force rebuild.
    code, before, after = _run_freeze(monkeypatch, tmp_path, 0.025, {})
    out = capsys.readouterr().out
    assert code == 1
    assert after == json.loads(before)
    assert not (tmp_path / "record_books.json").exists()
    refusal = [line for line in out.splitlines() if line.startswith("✗ refusing to freeze 2026-02: ")]
    assert len(refusal) == 1 and "2025-12 (missing recomputed period)" in refusal[0], out
    assert "2026-01 (benchmark -0.500 pp, strategy +0.500 pp)" in refusal[0]


def test_a_dry_run_is_refused_too_so_it_previews_the_real_answer(red_ledger, monkeypatch, tmp_path, capsys):
    code, _before, _after = _run_freeze(monkeypatch, tmp_path, 0.025, {}, "--dry-run")
    out = capsys.readouterr().out
    assert code == 1
    assert "✗ refusing to freeze 2026-02" in out and "dry run; nothing written" not in out


def test_force_is_the_one_way_past_a_red_parity(red_ledger, monkeypatch, tmp_path, capsys):
    code, _before, _after = _run_freeze(monkeypatch, tmp_path, 0.025, {}, "--force", "--dry-run")
    out = capsys.readouterr().out
    assert code == 0
    assert "refusing to freeze" not in out and "→ dry run; nothing written" in out
