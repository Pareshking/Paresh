"""S163: a file staged by a whole-`data/` `git add` gets its writer from git, not a guess."""
from pathlib import Path

from scripts import data_dictionary as dd

ROOT = Path(__file__).resolve().parents[1]


def test_bot_commits_name_their_workflow_and_prs_are_counted():
    log = ("github-actions[bot]|chore(data): automated daily NSE index & classification sync [skip ci]\n"
           "github-actions[bot]|chore(data): automated daily NSE index & classification sync [skip ci]\n"
           "Someone|S99: a fix (#700)\n")
    assert dd.history_writer("x", log) == "daily_sync (2 commits); also 1 by pull request"


def test_a_file_no_job_touched_is_kept_by_hand():
    assert dd.history_writer("x", "Someone|S1 (#1)\nSomeone|S2 (#2)\n").startswith("pull requests only (2")


def test_no_history_keeps_the_workflow_answer():
    assert dd.history_writer("x", "") is None


def test_the_subjects_are_read_from_the_workflows():
    assert dd.BOT_SUBJECTS["automated daily NSE index & classification sync"] == "daily_sync"
    assert dd.BOT_SUBJECTS["Screener earnings, weekly"] == "screener_earnings"
    assert dd.BOT_SUBJECTS["freeze closed month(s)"] == "monthly_track_record"
    assert len(dd.BOT_SUBJECTS) >= 14       # 15 until weekly_full_sync.yml was retired, 4 Dec 2026 (S264 T04-018)


def test_every_bot_subject_is_one_a_workflow_commits():
    texts = {p.stem: p.read_text() for p in (ROOT / ".github" / "workflows").glob("*.yml")}
    for subject, wf in dd.BOT_SUBJECTS.items():
        assert subject in texts[wf], (subject, wf)


def test_a_glob_in_git_add_names_its_workflow():
    table = {"data": ["daily_sync"], "data/momentum_health_*.csv": ["momentum_health"]}
    assert dd.writer_of("data/momentum_health_750.csv", table) == "momentum_health"


# ── S264 C11-013 (4 Dec): camel-case dates, files nobody changed, a clone too shallow ─────────────

def test_a_camel_case_date_column_keeps_its_range():
    import pandas as pd
    df = pd.DataFrame({"Symbol": ["A", "B"], "ATHDate": ["2017-02-23", "2026-11-26"], "Holiday": ["x", "y"]})
    assert dd.span_of(df, list(df.columns)) == "`ATHDate` 2017-02-23 to 2026-11-26"
    assert not dd.CAMEL_DATE.search("Holiday") and not dd.CAMEL_DATE.search("monthly_return")


def test_a_file_nobody_changed_in_the_window_says_so(monkeypatch):
    monkeypatch.setattr(dd, "history_covers_window", lambda: True)
    monkeypatch.setattr(dd, "_git", lambda *a: "")
    assert dd.writer_of("data/reference/tejhq_actions.csv", {"data": ["daily_sync", "weekly_full_sync"]}) == \
        "not changed in 60 days (daily_sync, weekly_full_sync stage all of `data/`)"


def test_a_clone_too_shallow_keeps_the_workflow_answer(monkeypatch):
    def boom(*a):
        raise AssertionError("git log must not be read: its first commit looks as if it wrote every file")
    monkeypatch.setattr(dd, "history_covers_window", lambda: False)
    monkeypatch.setattr(dd, "_git", boom)
    assert dd.writer_of("data/x.csv", {"data": ["daily_sync"]}) == \
        "daily_sync (stages all of `data/`; writer not named)"


def test_a_shallow_boundary_inside_the_window_is_not_covered(monkeypatch, tmp_path):
    import time
    shallow = tmp_path / "shallow"
    shallow.write_text("abc\n")
    answers = {("rev-parse", "--is-shallow-repository"): "true",
               ("rev-parse", "--git-path", "shallow"): str(shallow),
               ("log", "-1", "--format=%ct", "abc"): str(int(time.time()) - 5 * 86400)}
    monkeypatch.setattr(dd, "_git", lambda *a: answers[a])
    dd.history_covers_window.cache_clear()
    try:
        assert dd.history_covers_window() is False
        answers[("log", "-1", "--format=%ct", "abc")] = str(int(time.time()) - 90 * 86400)
        dd.history_covers_window.cache_clear()
        assert dd.history_covers_window() is True
    finally:
        dd.history_covers_window.cache_clear()


def test_a_boundary_the_clone_no_longer_holds_is_skipped(monkeypatch, tmp_path):
    import subprocess
    import time
    shallow = tmp_path / "shallow"
    shallow.write_text("old\ngone\n")

    def git(*a):
        if a[-1] == "gone":
            raise subprocess.CalledProcessError(128, "git", "fatal: bad object")
        return {("rev-parse", "--is-shallow-repository"): "true", ("rev-parse", "--git-path", "shallow"): str(shallow),
                ("log", "-1", "--format=%ct", "old"): str(int(time.time()) - 90 * 86400)}[a]
    monkeypatch.setattr(dd, "_git", git)
    dd.history_covers_window.cache_clear()
    try:
        assert dd.history_covers_window() is True
    finally:
        dd.history_covers_window.cache_clear()


def test_every_committed_data_file_has_a_row_and_every_row_a_file():
    """S264 C11-013 (owner, 4 Dec 2026: "Test: every file listed"): the dictionary missed the three record
    files committed on 2 Dec because nothing reran it. Row counts and dates may age between reruns; the list
    of files may not."""
    files = {p.relative_to(ROOT).as_posix() for p in dd.data_files()}
    listed = dd.listed_files()
    fix = ("rerun `python scripts/data_dictionary.py` from a clone with 60 days of history "
           "(git fetch --shallow-since=<a date 70 days back> origin main) and commit docs/DATA_DICTIONARY.md")
    assert not files - listed, f"no row for {sorted(files - listed)}: {fix}"
    # A shadow ledger the freeze has not written yet keeps its row (S309, U08-01): the night the freeze commits it,
    # this test stays green.
    gone = listed - files - set(dd.due_files())
    assert not gone, f"a row for a file that is gone: {sorted(gone)}: {fix}"


def test_every_shadow_ledger_has_a_row_before_the_freeze_writes_it():
    """S309 (U08-01): the 1-5 Jan 2027 freeze commits five new shadow ledgers and February's two more; with no row
    for them, every CI run was red from that night. A shadow added to track_record.SHADOWS needs its row now."""
    due = set(dd.due_files())
    assert "data/track_record_shadow_high90.json" in due and "data/track_record_shadow_mid25.json" in due
    # The fourth list's ledger (S446): played in a copy on 2 Jan 2027, its first write left every later CI run red here.
    assert "data/track_record_500.json" in due
    missing = due - dd.listed_files()
    assert not missing, f"no row for {sorted(missing)}: rerun `python scripts/data_dictionary.py`"


def test_a_ledger_not_written_yet_gets_a_row_naming_its_first_freeze():
    rows = dd.due_rows(set())
    row = next(r for r in rows if "track_record_shadow_mid25.json" in r)
    assert row == ("| `data/track_record_shadow_mid25.json` | not yet written |  |  | monthly_track_record, first in "
                   "the freeze of Feb 2027 (its first month, Jan 2027) |")
    assert dd.listed_files(row + "\n") == {"data/track_record_shadow_mid25.json"}
    assert not any("mid25" in r for r in dd.due_rows({"data/track_record_shadow_mid25.json"}))


def test_the_listing_reads_the_dictionarys_rows():
    text = "| File | Rows |\n|---|---|\n| `data/a.csv` | 3 |\n| `data/b/c.json` | 2 keys |\nnot `data/d.csv`\n"
    assert dd.listed_files(text) == {"data/a.csv", "data/b/c.json"}


def test_a_retired_workflows_commits_keep_its_name():
    """S264 T04-018 (4 Dec): weekly_full_sync.yml is gone, but its commits are still in the 60-day window."""
    assert "weekly_full_sync" not in dd.BOT_SUBJECTS.values()
    log = "github-actions[bot]|chore(data): weekly full sync findings [skip ci]\n"
    assert dd.history_writer("data/indices_sync_meta.json", log) == "the retired weekly_full_sync (1 commits)"


def test_a_column_with_several_days_in_one_cell_does_not_stop_the_dictionary():
    """results_days.csv, first written on 1 January 2027: "2026-01-24 2026-05-22 ..." was read as times of several zones and the program stopped."""
    import pandas as pd
    table = pd.DataFrame({"symbol": ["A", "B"], "days": ["2026-01-24 2026-05-22 2026-07-31 2026-10-28", "2026-02-05 2026-05-27 2026-08-13 2026-10-29"]})
    assert dd.span_of(table, ["symbol", "days"]) == ""
    assert dd.span_of(table.assign(date=["2026-01-24", "2026-05-22"]), ["symbol", "days", "date"]) == "`date` 2026-01-24 to 2026-05-22"
