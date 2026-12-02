"""Backticked repository paths in the living docs that do not exist (S264 X00-004).

Every session reads these docs first (CLAUDE.md), so a path that was deleted or renamed
costs a search or leads to a wrong conclusion. History is not checked: CHANGELOG.md,
docs/archive/ and docs/PENDING_DELETIONS.md name old files on purpose. A living doc may
still name a file that is not there on a line that says why ("deleted", "removed", "went",
"no longer", "never on main", "written from" ...). Dated snapshots (a name ending in a date,
like STALENESS_AUDIT_2026-11-21.md) and docs marked "Superseded" at the top are records too.

    python scripts/doc_refs_audit.py        # prints each broken reference; exit 1 if any
"""
from __future__ import annotations

import fnmatch
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPS = ("src/", "scripts/", "tests/", "data/", "docs/", "static/", ".github/", ".claude/", "r2/", "research/",
        "nse_index_rebuild/", "reports/", "app.py")
HISTORY = ("CHANGELOG.md", "docs/PENDING_DELETIONS.md")
HISTORY_DIRS = ("docs/archive/",)
SAYS_WHY = re.compile(r"\b(deleted|removed|retired|renamed|superseded|no longer|gone|went|was named|formerly"
                      r"|never on main|written from|not yet)\b", re.I)
DATED = re.compile(r"_\d{4}-\d{2}-\d{2}\.md$")
TICKED = re.compile(r"`([^`\n]{2,200})`")


def _tracked(root: Path) -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def _ignored(root: Path) -> list[str]:
    p = root / ".gitignore"
    if not p.exists():
        return []
    return [g.strip().strip("/") for g in p.read_text().splitlines() if g.strip() and not g.startswith("#")]


def _defines(py: Path, name: str) -> bool:
    try:
        text = py.read_text(errors="replace")
    except OSError:
        return False
    return bool(re.search(rf"(?m)^\s*(?:async\s+)?(?:def|class)\s+{re.escape(name)}\b|^{re.escape(name)}\s*[:=]", text))


def _superseded(path: Path) -> bool:
    try:
        head = path.read_text(errors="replace").splitlines()[:6]
    except OSError:
        return False
    return any("superseded" in line.lower() for line in head)


def living_docs(files: list[str], root: Path = ROOT) -> list[str]:
    return [f for f in files if f.endswith(".md") and f not in HISTORY and not f.startswith(HISTORY_DIRS)
            and not DATED.search(f) and not _superseded(root / f)]


def broken_refs(root: Path = ROOT) -> list[tuple[str, int, str]]:
    """(doc, line, path) for every backticked repository path in a living doc that is not there."""
    files = _tracked(root)
    have = set(files)
    dirs = {str(Path(f).parent) for f in files}
    dirs |= {str(p) for f in files for p in Path(f).parents}
    ignored = _ignored(root)
    out = []
    for doc in living_docs(files, root):
        for i, line in enumerate((root / doc).read_text(errors="replace").splitlines(), 1):
            if SAYS_WHY.search(TICKED.sub("", line)):     # the prose, not the paths it names
                continue
            for tok in TICKED.findall(line):
                p = re.split(r"[\s:(#]", tok.strip())[0].rstrip(".,;").rstrip("/")
                if not p.startswith(TOPS) or ("/" not in p and p != "app.py"):
                    continue
                if any(c in p for c in "*<{[$"):
                    continue
                if p in have or p in dirs:
                    continue
                mod, _, sym = p.rpartition(".")
                if mod and (root / f"{mod}.py").exists() and _defines(root / f"{mod}.py", sym):
                    continue
                if any(fnmatch.fnmatch(p, g) or p.startswith(g + "/") or p == g for g in ignored):
                    continue
                out.append((doc, i, p))
    return out


def main() -> int:
    bad = broken_refs()
    for doc, i, p in bad:
        print(f"{doc}:{i}: `{p}` does not exist")
    print(f"{len(bad)} broken reference(s) in the living docs")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
