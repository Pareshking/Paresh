"""S446: no job begins the Nifty 500's record by itself (account A, 2 January 2027).

The monthly job runs by its clock on the 2nd to the 5th. With the Nifty 500 in its loop the first of these runs would have
written the twelve months of 2026 with their evidence files: the step that waits for the user's yes and is made by hand.
`claude/b-nifty500-record` brings the loop, its stops and the first write together, and takes this test out.
"""
import json
import pathlib
import re
import subprocess

import scripts.track_record_r2_copy as trc

ROOT = pathlib.Path(__file__).resolve().parents[1]
RECORD = "data/track_record_500.json"


def test_no_job_writes_the_nifty_500_s_record():
    for path in sorted((ROOT / ".github" / "workflows").glob("*.y*ml")):
        text = path.read_text(encoding="utf-8")
        for loop in re.finditer(r"for \w+ in ([^;\n]+); do\n(?:.*\n){0,3}?.*update_track_record", text):
            assert "500" not in loop[1].split(), f"{path.name}: {loop[0]}"
        assert not re.search(r"update_track_record\.py[^\n]*--system[ =]\"?500", text), path.name
        assert RECORD not in text, path.name


def test_the_record_is_not_in_git():
    assert subprocess.run(["git", "ls-files", "--", RECORD], cwd=ROOT, capture_output=True, text=True, check=True).stdout == ""


def test_the_nightly_copy_passes_without_it_and_warns_only_for_a_record_that_had_begun(tmp_path, capsys):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "track_record.json").write_text(json.dumps({"months": {}}))

    class Nothing:
        def resolve_current(self, dataset):
            raise FileNotFoundError(dataset)
    asked = ["data/track_record_500.json", "data/track_record_nano.json"]
    assert trc.run(Nothing(), None, asked, tmp_path) == []
    said = capsys.readouterr().out.splitlines()
    assert said == ["data/track_record_500.json: this record has not begun; nothing to copy.",
                    "::warning::data/track_record_nano.json is not in the checkout; nothing to copy."]
