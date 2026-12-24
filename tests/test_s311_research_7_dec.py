"""S311 (audit of 23 Dec 2026, U14-01 and U14-02): two faults S264 had fixed elsewhere, again in the 7 Dec scripts."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "scripts" / "research"


@pytest.fixture
def research(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    monkeypatch.syspath_prepend(str(RESEARCH))


DAYS = pd.bdate_range("2010-01-01", "2026-11-30")
# +10% in one session, 1 Jan 2018; a 1% fall in each half, so neither half's risk is nil.
MOVE = pd.Series(0.0, index=DAYS)
MOVE.loc[["2012-01-02", "2018-01-01", "2020-01-01"]] = [-0.01, 0.10, -0.01]


def test_the_search_counts_the_move_into_2018_in_its_second_half(research):
    from strategy_search import stats
    got = stats(MOVE)
    assert got["2010-17 %"] < 0 and got["2018-26 %"] > 0.9      # both were below nil


@pytest.mark.parametrize("name", ["pyramid_record", "pyramid_grid", "pyramid_design", "pyramid_reserve"])
def test_every_script_with_two_halves_does_too(research, name):
    import importlib
    got = importlib.import_module(name).stats((1 + MOVE).cumprod())
    first, second = next(v for k, v in got.items() if k.startswith("2010-17 / 2018-26"))
    assert first < 0 and second > 0.9


def test_no_script_cuts_a_curve_at_the_years_own_closes():
    cut = re.compile(r'a_year\(\w+\.loc\[')
    assert [p.name for p in sorted(RESEARCH.glob("*.py")) if cut.search(p.read_text(encoding="utf-8"))] == []


def test_the_after_tax_run_prints_the_backtests_turnover(research, monkeypatch, tmp_path, capsys):
    import candidates_tax
    monkeypatch.setattr(candidates_tax.pd, "read_parquet", lambda path: None)
    monkeypatch.setattr(candidates_tax.after_tax, "run",
                        lambda *a, **k: ({"stats": {"avg_turnover": 17.5}}, (20.0, 17.0)))
    candidates_tax.main("closes.parquet", [])
    assert '"avg_turnover": 17.5' in capsys.readouterr().out
    sys.modules.pop("candidates_tax", None)
