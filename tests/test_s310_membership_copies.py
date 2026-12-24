"""S310 F18 (audit 23 Dec 2026, U06-03): the two copies of the Total Market timeline must agree, and the night says so.

build_membership_history.py writes the top-level baseline and changes, which the 750's record, Actions' sells and
Portfolio read (systems.membership_for("750")); update_membership_history.py writes indices.nifty_total_market,
which the S295 bound, the acceptance file, the freeze hash and the NSE-list test guard. Nothing compared them, and a
change one writer refuses and the other records splits them. The copies stay two (not merged); this checks them.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
import yaml

from scripts import build_membership_history as bmh
from src.engine.membership import load_history

ROOT = Path(__file__).resolve().parents[1]


def test_the_committed_copies_agree_on_every_date():
    assert bmh.copies_differ(load_history(ROOT / "data" / "membership_history.json")) == ([], [])


BASE = ["AAA", "BBB", "CCC", "DDD"]
TODAY = date(2026, 12, 24)


def _history(top_changes, nested_changes) -> dict:
    """A history whose two Total Market copies share a baseline and carry the changes given."""
    return {"baseline": {"date": "2026-11-02", "symbols": BASE}, "changes": top_changes,
            "indices": {"nifty_total_market": {"baseline": {"date": "2026-11-02", "symbols": BASE},
                                               "changes": nested_changes}}}


def _change(day, added, removed):
    return {"date": day, "added": added, "removed": removed}


def _check(tmp_path, history, capsys) -> tuple[int, str]:
    p = tmp_path / "membership_history.json"
    p.write_text(json.dumps(history))
    code = bmh.main(["--check-copies", "--history", str(p)])
    return code, capsys.readouterr().out


def test_one_change_dated_a_day_apart_passes_with_a_warning(tmp_path, capsys):
    """The nested writer (sync_data.py) ran before midnight IST, the top-level one (Record index membership) after."""
    history = _history([_change("2026-12-01", ["NEWCO"], ["AAA"]), _change("2026-12-24", ["NEXT"], ["BBB"])],
                       [_change("2026-12-01", ["NEWCO"], ["AAA"]), _change("2026-12-23", ["NEXT"], ["BBB"])])
    problems, skews = bmh.copies_differ(history, today=TODAY)
    assert problems == [] and skews == ["from 2026-12-23 until 2026-12-24 (1 day): only the top level has 1 (BBB), "
                                        "only indices.nifty_total_market has 1 (NEXT)"]
    code, out = _check(tmp_path, history, capsys)
    assert code == 0 and "::warning::" in out and "2026-12-23" in out and "::error::" not in out


@pytest.mark.parametrize("merged", ["top", "nested"])
def test_two_nights_merged_into_one_entry_in_one_copy_pass_with_a_warning(tmp_path, capsys, merged):
    """One writer recorded d1 +x and d2 +y; the other refused d1 and recorded both on d2. The members agree from d2."""
    split = [_change("2026-12-22", ["XCO"], []), _change("2026-12-23", ["YCO"], [])]
    folded = [_change("2026-12-23", ["XCO", "YCO"], [])]
    history = _history(split, folded) if merged == "nested" else _history(folded, split)
    problems, skews = bmh.copies_differ(history, today=TODAY)
    assert problems == [] and len(skews) == 1
    assert skews[0].startswith("from 2026-12-22 until 2026-12-23 (1 day): ") and "1 (XCO)" in skews[0]
    code, out = _check(tmp_path, history, capsys)
    assert code == 0 and out.count("::warning::") == 1 and "::error::" not in out


def test_a_change_missing_from_one_copy_fails(tmp_path, capsys):
    """A change the nested writer recorded and the top-level one refused (or a held-back change accepted)."""
    history = _history([_change("2026-12-01", ["NEWCO"], ["AAA"])],
                       [_change("2026-12-01", ["NEWCO"], ["AAA"]), _change("2026-12-23", ["NEXT"], ["BBB"])])
    problems, skews = bmh.copies_differ(history, today=TODAY)
    assert skews == [] and problems == ["from 2026-12-23 to 2026-12-24, the latest date: only the top level has "
                                        "1 (BBB), only indices.nifty_total_market has 1 (NEXT)"]
    code, out = _check(tmp_path, history, capsys)
    assert code == 1 and "::error::" in out


def test_different_names_that_leave_the_members_different_fail(tmp_path, capsys):
    history = _history([_change("2026-12-23", ["NEXT"], ["BBB"])], [_change("2026-12-23", ["OTHER"], ["BBB"])])
    problems, skews = bmh.copies_differ(history, today=TODAY)
    assert skews == [] and len(problems) == 1 and problems[0].startswith("from 2026-12-23 to 2026-12-24, the latest")
    assert "1 (NEXT)" in problems[0] and "1 (OTHER)" in problems[0]
    assert _check(tmp_path, history, capsys)[0] == 1


def test_the_same_names_further_apart_than_the_window_fail(tmp_path, capsys):
    """Five days apart: the members differ from 23 to 28 Dec, past the three days allowed, though they agree after."""
    history = _history([_change("2026-12-28", ["NEXT"], ["BBB"])], [_change("2026-12-23", ["NEXT"], ["BBB"])])
    problems, skews = bmh.copies_differ(history, today=date(2026, 12, 29))
    assert skews == [] and problems == ["from 2026-12-23 until 2026-12-28 (5 days): only the top level has 1 (BBB), "
                                        "only indices.nifty_total_market has 1 (NEXT)"]
    assert _check(tmp_path, history, capsys)[0] == 1


def test_an_unrelated_change_between_does_not_stretch_the_window():
    """The allowance runs from where the members split, not from any change near it: five days still fails."""
    both = _change("2026-12-25", ["ZCO"], [])
    history = _history([_change("2026-12-22", ["XCO"], []), both], [both, _change("2026-12-27", ["XCO"], [])])
    problems, skews = bmh.copies_differ(history, today=date(2026, 12, 29))
    assert skews == [] and len(problems) == 1 and problems[0].startswith("from 2026-12-22 until 2026-12-27 (5 days)")


def test_a_missing_copy_fails(tmp_path, capsys):
    history = _history([], [])
    del history["indices"]["nifty_total_market"]
    problems, _ = bmh.copies_differ(history)
    assert problems and "missing" in problems[0]
    assert _check(tmp_path, history, capsys)[0] == 1


def test_the_nightly_checks_the_copies_after_recording_and_fails_last():
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "daily_sync.yml").read_text())["jobs"]["sync"]["steps"]
    names = [s.get("name", "") for s in steps]
    record, check = names.index("Record index membership"), names.index("The two Total Market timelines agree")
    commit = names.index("Commit and Push Updated Index & Classification Files")
    assert record < check < commit
    run = steps[check]["run"]
    assert "build_membership_history.py --check-copies" in run and 'rm -f "$M"' in run
    assert "membership_copies_differ.txt" in run and "if" not in steps[check]
    last = steps[names.index("Fail when a ranking was not precomputed")]["run"]
    assert "membership_copies_differ.txt" in last and '[ -s "$M" ] && exit 1' in last
