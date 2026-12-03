"""The classification history is built from the repository's own snapshots.

This used to build a frame by hand and assert on that frame, never running the
builder. It now runs scripts/build_classification_history.py against a small git
repository written here, with dated commits (S264 T01-019: running it on this
checkout's history made the result depend on how deep the clone was).
"""
import os
import subprocess

import pandas as pd

import scripts.build_classification_history as bch
from scripts.build_classification_history import build

HEADER = "Symbol,TV_Sector,TV_Industry\n"


def _git(repo, *args: str, date: str | None = None) -> str:
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
           "PATH": os.environ.get("PATH", "")}
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{date}T12:00:00+0000"
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True, env=env).stdout.strip()


def _repo(tmp_path, monkeypatch, versions: list[tuple[str, str]]) -> tuple:
    """A repository whose data/nse_tv_classification.csv was committed once per (date, text)."""
    repo = tmp_path / "repo"
    (repo / "data").mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "main")
    csv = repo / "data" / "nse_tv_classification.csv"
    commits = []
    for date, body in versions:
        csv.write_text(body, encoding="utf-8")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "--allow-empty", "-m", date, date=date)
        commits.append(_git(repo, "rev-parse", "HEAD"))
    monkeypatch.setattr(bch, "ROOT", repo)
    return csv, commits


def test_the_builder_produces_the_classification_contract(tmp_path, monkeypatch):
    csv, commits = _repo(tmp_path, monkeypatch, [
        ("2026-09-01", HEADER + "TCS,Tech,IT Services\nINFY,Tech,IT Services\nDUMMYTRVN,Capital Goods,Dummy\n"),
        # Reordered, a placeholder row dropped and a stray space: the file changed, its classification did not.
        ("2026-09-02", HEADER + "INFY,Tech,IT Services \nTCS,Tech,IT Services\n"),
        ("2026-09-03", HEADER + "TCS,Tech,Software\nINFY,Tech,IT Services\n"),
        ("2026-09-04", "Symbol,Sector\nTCS,Tech\n"),          # the columns renamed: unusable
        # Put back the next day, unchanged. An unusable NEWEST snapshot fails the build instead of ending the
        # history a commit early (S264 C10-025, tests/test_s264_r12_group7_scripts.py).
        ("2026-09-05", HEADER + "TCS,Tech,Software\nINFY,Tech,IT Services\n"),
    ])
    out = tmp_path / "classification.parquet"
    summary = build(out, csv)
    frame = pd.read_parquet(out)

    # An unchanged classification adds no snapshot, and a file without the columns is skipped, not fatal.
    assert summary["snapshot_count"] == 2 and summary["skipped"] == 1
    assert list(frame["effective_from"].dt.strftime("%Y-%m-%d").unique()) == ["2026-09-01", "2026-09-03"]
    assert set(frame["evidence_commit"]) == {commits[0], commits[2]}
    tcs = frame[frame["symbol"] == "TCS"]
    tcs = tcs.set_index(tcs["effective_from"].dt.strftime("%Y-%m-%d"))
    assert tcs.loc["2026-09-01", "industry"] == "IT Services" and tcs.loc["2026-09-03", "industry"] == "Software"

    assert {"symbol", "sector", "industry", "effective_from", "evidence_date",
            "evidence_commit", "source", "as_of"} <= set(frame.columns)
    assert summary["snapshot_count"] >= 1 and summary["row_count"] == len(frame)
    # One row per symbol within each snapshot, never a blank classification.
    assert not frame.duplicated(["effective_from", "symbol"]).any()
    assert frame["sector"].notna().all() and frame["industry"].notna().all()
    assert frame["evidence_commit"].str.fullmatch(r"[0-9a-f]{40}").all()
    assert not frame["symbol"].str.startswith("DUMMY").any()
