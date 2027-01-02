"""S389: the night's new steps ride in workflows that exist, and none of them can stop or delay what ran before."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
NEW = {"nse_long_prices.yml": ["Price limits, numbers of shares and gold (S389)", "Closes beside the long file, and the highest close ever (S389)", "Commit the price limits, numbers of shares and gold",
                               "The days at a price limit, for a reader's own test (S395)"],
       "nse_indices.yml": ["Fear index, bonds and overnight money (S389)"],
       "nse_reference_sync.yml": ["Index weights at the month's end, and the founders' part (S389)", "The shares each company says it has (S461)"],
       "backtest_reference.yml": ["The rule on past prices (S389)", "Commit the rule on past prices"],
       "results_calendar.yml": ["The days results came a year ago (S389)", "Commit the days results came a year ago",
                            "The hour results became known (S397)", "Commit the hour results became known"],
       "momentum_health.yml": ["The strongest shares inside each size (S389)", "Commit the strongest shares inside each size"]}
OUTPUTS = {"nse_long_prices.yml": ["price_limits.json", "at_limit.csv", "at_limit_history.parquet", "at_limit_study.json", "share_changes.csv", "gold.csv", "closes_beside.csv", "highest_close.json", "index_funds.json"],
           "nse_indices.yml": ["data/fear_bonds_cash.csv"], "backtest_reference.yml": ["data/rule_on_past_prices.json"],
           "momentum_health.yml": ["data/strong_by_size.csv"], "results_calendar.yml": ["data/results_days.csv", "data/results_told.csv"]}
OWN_WORK = {"nse_long_prices.yml": "Commit breadth", "nse_indices.yml": "Commit the app's copy",
            "nse_reference_sync.yml": "Read NSE's notices for the Nifty 1000", "backtest_reference.yml": "Commit", "momentum_health.yml": "Commit",
            "results_calendar.yml": "Commit and push"}


def steps(name):
    return next(iter(yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))["jobs"].values()))["steps"]


@pytest.mark.parametrize("name", NEW)
def test_a_fault_stops_nothing(name):
    all_ = steps(name)
    names = [s.get("name") for s in all_]
    for n in NEW[name]:
        s = all_[names.index(n)]
        assert s["continue-on-error"] is True and s.get("if"), n
        assert "steps." + (s.get("id") or "-") not in "".join(str(x.get("if")) for x in all_), "no other step waits for it"
    first = all_[names.index(NEW[name][0])]
    assert first["timeout-minutes"] <= 15
    # after the job's own work was published and committed
    assert names.index(OWN_WORK[name]) < names.index(NEW[name][0])


@pytest.mark.parametrize("name", OUTPUTS)
def test_what_is_written_is_committed(name):
    text = "\n".join(s.get("run", "") for s in steps(name) if s.get("name") in NEW[name])
    assert all(f in text for f in OUTPUTS[name]) and "[skip ci]" in text and "commit_and_push.sh" in text


def test_git_takes_every_new_file():
    """A file .gitignore names cannot be added: the step would stop there and commit none of them."""
    import subprocess
    files = [f"data/{f.removeprefix('data/')}" for v in OUTPUTS.values() for f in v] + ["data/reference/nse/index_weights.csv", "data/reference/nse/founders.csv", "data/reference/nse/shares_filed.csv"]
    r = subprocess.run(["git", "check-ignore", *files], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode in (1, 128) and not r.stdout, r.stdout
