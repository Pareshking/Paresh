"""S264 X00-004: a living doc names no repository path that is not there.

Sessions read these docs first (CLAUDE.md); a deleted or renamed path in them costs a
search or a wrong conclusion. The rule and its exemptions are scripts/doc_refs_audit.py.
"""
import re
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


# S312 (24 Dec 2026): the docs every session reads had grown to 224 KB in HANDOVER and DATA_CORRECTNESS alone. Over a limit, move text to
# docs/archive/ or docs/DATA_FINDINGS.md; do not raise it. Here because V1 Full Validation runs this file on a
# Markdown-only pull request too.
LIMITS_KB = {"docs/HANDOVER.md": 30, "docs/DATA_CORRECTNESS.md": 40, "docs/PRICE_PIPELINE.md": 15,
             "docs/MEMBERSHIP_FROM_NOTICES.md": 8, "docs/THREE_SYSTEMS.md": 8}


def test_the_docs_every_session_reads_stay_short():
    over = {f: size for f, kb in LIMITS_KB.items() if (size := (dra.ROOT / f).stat().st_size) > kb * 1024}
    assert not over, f"over the limit in bytes, move text out (CLAUDE.md, Saving resources): {over}"


def test_every_explained_finding_is_in_the_index():
    full = (dra.ROOT / "docs/DATA_FINDINGS.md").read_text(encoding="utf-8")
    doc = (dra.ROOT / "docs/DATA_CORRECTNESS.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| F(\d+) \|", full, flags=re.M)
    index = re.findall(r"\bF(\d+)\b", doc.split("\n## 5. ")[1].split("\n## 6. ")[0])
    assert rows and len(rows) == len(set(rows)), "an F-number is used twice"
    assert set(rows) == set(index)
