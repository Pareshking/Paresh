"""The one-stock-a-second trial (S326) stores nothing, stops at a refusal and asks for nothing before 2 or after 15 Jan 2027."""
import datetime as dt
from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts import screener_pace_trial as trial
from src.core import startup_metrics as metrics
from src.loaders import screener_loader as sl

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "screener_pace_trial.yml"
DAY = pd.date_range("2026-12-23", periods=2)


def _frame(stocks, close=100.0):
    return pd.concat({s: pd.DataFrame({"Close": [close, close], "Volume": [1.0, 1.0]}, index=DAY) for s in stocks}, axis=1)


@pytest.fixture
def walk(monkeypatch):
    """The fetch replaced: `walk.refuse_after` ends it as a 429 does. Holds what it was asked."""
    class Walk:
        refuse_after, asked = None, []

    def fetch(stocks, delay_s):
        Walk.asked.append((list(stocks), delay_s))
        got = stocks[:Walk.refuse_after]
        metrics.note("screener_run_complete", "no" if Walk.refuse_after is not None else "yes")
        metrics.note("screener_blocked_after", len(got))
        return _frame(got), {}, []
    Walk.asked = []
    monkeypatch.setattr(sl, "fetch_universe", fetch)
    monkeypatch.setattr(trial, "nightly_list", lambda: ["AAA", "BBB", "CCC"])
    monkeypatch.setattr(trial, "ist_now", lambda: dt.datetime(2027, 1, 2, 12))
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    return Walk


def test_a_full_walk_passes_and_reports_closes_that_differ(walk, tmp_path, capsys):
    store = _frame(["AAA", "BBB"])
    store.loc[DAY[0], ("BBB", "Close")] = 90.0
    store.to_parquet(tmp_path / "store.parquet")
    assert trial.main(["--against", str(tmp_path / "store.parquet")]) == 0
    out = capsys.readouterr().out
    assert "not refused; 3 of 3 stocks" in out and "1 of 4 closes differ ['BBB']" in out
    assert walk.asked == [(["AAA", "BBB", "CCC"], trial.PAUSE_S)]


def test_a_refusal_fails_the_run_and_says_where(walk, capsys):
    walk.refuse_after = 1
    assert trial.main([]) == 1
    assert "It stopped us after 1 stocks" in capsys.readouterr().out


@pytest.mark.parametrize("now", [dt.datetime(2026, 12, 26, 9), dt.datetime(2027, 1, 1, 23, 55), dt.datetime(2027, 1, 16, 0, 5)])
def test_nothing_is_asked_before_the_first_day_or_after_the_last(walk, monkeypatch, now):
    monkeypatch.setattr(trial, "ist_now", lambda: now)
    assert trial.main([]) == 0
    assert walk.asked == []


def test_the_list_is_the_nightly_syncs_own():
    stocks = trial.nightly_list()
    assert len(stocks) == len(set(stocks)) > 1400


def test_the_job_reads_only_asks_for_all_and_keeps_away_from_other_screener_jobs():
    wf = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    assert wf["permissions"] == {"contents": "read", "actions": "read"}
    assert list(wf[True]) == ["pull_request"]
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "secrets." not in text and "--stocks" not in text
    assert "screener_sync.yml screener_earnings.yml" in text and "-lt 10800" in text
