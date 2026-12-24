"""S303 F1: Production QA fails when the live site shows an older date than its own commit holds.

On 10-11 Dec 2026 (S302) the site served 9 Dec market caps while main held 10 Dec's: an old copy on the
app's disk was judged fresh by its age, and no check compared what the site showed with the commit.
"""
import importlib
import subprocess
import sys
import time
from pathlib import Path

import pytest

_SCRIPTS = str(Path(__file__).resolve().parents[1] / "scripts")


@pytest.fixture
def qa(monkeypatch):
    monkeypatch.setenv("UMIYA_EXPECTED_SHA", "")
    if _SCRIPTS not in sys.path:
        sys.path.insert(0, _SCRIPTS)
    import production_qa

    return importlib.reload(production_qa)


def _git(repo, *args) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def _commit_caps(repo: Path, as_of_rows: list[str]) -> str:
    (repo / "data").mkdir(exist_ok=True)
    body = "Symbol,MarketCap,AsOf\n" + "".join(f"S{i},1,{d}\n" for i, d in enumerate(as_of_rows))
    (repo / "data" / "nse_market_caps.csv").write_text(body, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "-m", "caps")
    return _git(repo, "rev-parse", "HEAD")


def test_committed_date_is_the_served_revisions_newest_asof(qa, tmp_path, monkeypatch):
    """Hermetic repo: the date comes from the served revision, not from a later commit on disk."""
    _git(tmp_path, "init", "-q")
    served = _commit_caps(tmp_path, ["2026-12-09", "2026-12-10", ""])
    _commit_caps(tmp_path, ["2026-12-11"])
    monkeypatch.setattr(qa, "_REPO_ROOT", tmp_path)
    assert qa.committed_as_of("data/nse_market_caps.csv", served) == ("2026-12-10", served[:7])


def test_unreadable_revision_falls_back_to_the_working_tree(qa, tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    _commit_caps(tmp_path, ["2026-12-10"])
    monkeypatch.setattr(qa, "_REPO_ROOT", tmp_path)
    assert qa.committed_as_of("data/nse_market_caps.csv", "0" * 40) == ("2026-12-10", "working tree")
    assert qa.committed_as_of("data/absent.csv", None) == ("", "working tree")


def test_the_s302_night_fails_as_an_application_fault(qa):
    facts = {"mcap_as_of": "2026-12-09", "mcap_path": "pr_disk_cache", "ath_as_of": "2026-12-10"}
    held = {"mcap_as_of": ("2026-12-10", "f3ffac8"), "ath_as_of": ("2026-12-10", "f3ffac8")}
    failures, rows = qa.judge_live_dates(facts, held)
    assert [f["kind"] for f in failures] == ["APPLICATION"]
    assert "2026-12-09" in failures[0]["detail"] and "2026-12-10" in failures[0]["detail"]
    assert "pr_disk_cache" in failures[0]["detail"]
    assert rows["Market caps"]["verdict"] == "behind"
    assert rows["All-time highs"]["verdict"] == "ok"


def test_behind_within_an_hour_of_the_commit_is_the_pack_window_not_a_fault(qa):
    """The pack is published after the commit and the app re-checks R2 every 15 minutes (S303 F2)."""
    facts, held = {"mcap_as_of": "2026-12-09"}, {"mcap_as_of": ("2026-12-10", "abc1234")}
    failures, rows = qa.judge_live_dates(facts, held, {"mcap_as_of": 10 * 60})
    assert failures == []
    assert rows["Market caps"]["verdict"].startswith("behind, 10 min after its commit")
    failures, rows = qa.judge_live_dates(facts, held, {"mcap_as_of": 2 * 3600})
    assert [f["kind"] for f in failures] == ["APPLICATION"]
    assert rows["Market caps"]["commit_age_min"] == 120


def test_the_commit_age_is_read_from_the_served_revision(qa, tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    # git reads the machine's clock, the age is counted on Python's: under a fake clock they differ (U15-05).
    monkeypatch.setenv("GIT_COMMITTER_DATE", f"@{int(time.time())} +0000")
    served = _commit_caps(tmp_path, ["2026-12-10"])
    monkeypatch.setattr(qa, "_REPO_ROOT", tmp_path)
    age = qa.committed_age_s("data/nse_market_caps.csv", served)
    assert age is not None and 0 <= age < 600
    assert qa.committed_age_s("data/nse_market_caps.csv", None) is None
    assert qa.committed_age_s("data/nse_market_caps.csv", "0" * 40) is None


@pytest.mark.parametrize("live", ["2026-12-10", "2026-12-11"])
def test_a_date_as_new_or_newer_than_the_commit_passes(qa, live):
    failures, rows = qa.judge_live_dates({"mcap_as_of": live}, {"mcap_as_of": ("2026-12-10", "abc1234")})
    assert failures == []
    assert rows["Market caps"]["verdict"] == "ok"


def test_an_ath_date_behind_is_reported_not_failed(qa):
    """A precompute hit does not re-read the ATH snapshot, so its fact can lag a data-only commit harmlessly."""
    failures, rows = qa.judge_live_dates({"ath_as_of": "2026-12-09"}, {"ath_as_of": ("2026-12-10", "abc1234")})
    assert failures == []
    assert rows["All-time highs"]["verdict"] == "behind (reported, not failed)"


def test_an_unreported_date_is_a_row_not_a_failure(qa):
    """The header pill already reads "Late: ... date unknown" to the reader in that case."""
    failures, rows = qa.judge_live_dates({}, {"mcap_as_of": ("2026-12-10", "abc1234")})
    assert failures == []
    assert rows["Market caps"]["verdict"] == "not reported"


def test_a_late_header_pill_fails_as_data(qa):
    failures = qa.judge_header_pill({"text": "Late: Market caps · 9 Dec", "late": True})
    assert [f["kind"] for f in failures] == ["DATA"]
    assert "Late: Market caps · 9 Dec" in failures[0]["detail"]


@pytest.mark.parametrize("pill", [None, {"text": "Prices · closes of 10 Dec", "late": False}])
def test_a_current_or_missing_pill_passes(qa, pill):
    assert qa.judge_header_pill(pill) == []


def test_the_files_checked_are_the_ones_the_app_seeds_from():
    """The same committed files app.py seeds the freshness dates from (config.REPO_MCAP_FILE / REPO_ATH_FILE)."""
    if _SCRIPTS not in sys.path:
        sys.path.insert(0, _SCRIPTS)
    import production_qa
    from src.core import config

    root = Path(__file__).resolve().parents[1]
    files = {key: path for key, _label, _p, path in production_qa.LIVE_DATE_FILES}
    assert Path(root / files["mcap_as_of"]).resolve() == Path(config.REPO_MCAP_FILE).resolve()
    assert Path(root / files["ath_as_of"]).resolve() == Path(config.REPO_ATH_FILE).resolve()


def test_the_ath_date_is_the_snapshots_newest_not_its_first_row(tmp_path):
    """S303 F3: a carried-forward first row no longer sets the header's date (the market caps file holds one)."""
    from src.core import startup_metrics as metrics
    from src.loaders.ath_loader import _read_ath_snapshot

    metrics.reset_for_tests()
    csv_path = tmp_path / "ath.csv"
    csv_path.write_text("Symbol,ATH,ATHDate,AsOf\nAAA,10,2020-01-01,2026-12-07\nBBB,20,2021-01-01,2026-12-10\n",
                        encoding="utf-8")
    _read_ath_snapshot(str(csv_path))
    assert metrics.snapshot()["facts"]["ath_as_of"] == "2026-12-10"
    metrics.reset_for_tests()
