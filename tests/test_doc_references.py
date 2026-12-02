"""S264 X00-004: a living doc names no repository path that is not there.

Sessions read these docs first (CLAUDE.md); a deleted or renamed path in them costs a
search or a wrong conclusion. The rule and its exemptions are scripts/doc_refs_audit.py.
"""
import subprocess
from pathlib import Path

from scripts import doc_refs_audit as dra


def test_no_living_doc_names_a_path_that_is_not_there():
    bad = dra.broken_refs()
    assert not bad, "\n".join(f"{d}:{i}: `{p}`" for d, i, p in bad)


def test_the_check_finds_a_missing_path_and_spares_a_line_that_says_why(tmp_path):
    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    git("init", "-q")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "here.py").write_text("def kept():\n    pass\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "GUIDE.md").write_text(
        "Read `src/here.py` and `src/here.kept`.\n"
        "Then `src/gone.py`.\n"
        "`src/old.py` was removed in S1.\n")
    (tmp_path / "docs" / "NOTES_2026-11-21.md").write_text("`src/gone.py`\n")
    (tmp_path / "CHANGELOG.md").write_text("`src/gone.py`\n")
    git("add", "-A")
    assert dra.broken_refs(Path(tmp_path)) == [("docs/GUIDE.md", 2, "src/gone.py")]
