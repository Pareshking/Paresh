"""The one way the builders read Git (S264 C10-028).

`build_classification_history`, `build_membership_history`, `data_dictionary` and `replay_frozen_month` each had
their own copy of `git(*args)` and their own way of writing the path in `git show <commit>:<path>`: one used
`as_posix()` ("git's <commit>:<path> takes forward slashes"), another `str(path)`, which on Windows gives
backslashes that git does not find. This module is the one copy; it lives in scripts/ because the app itself runs
no subprocess (src/core/build_info.py).
"""

from __future__ import annotations

import subprocess
from pathlib import Path, PurePath

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str, cwd: Path | str = ROOT) -> str:
    """`git <args>` in `cwd`; its stdout. A failing command raises CalledProcessError."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def repo_path(path: Path | str, root: Path | str = ROOT) -> str:
    """`path` as `git show` takes it: relative to the repository, with forward slashes on every system."""
    if not isinstance(path, PurePath):
        path = Path(str(path).replace("\\", "/"))
    if path.is_absolute():
        path = path.relative_to(root)
    return path.as_posix()


def show_spec(commit: str, path: Path | str, root: Path | str = ROOT) -> str:
    """The `<commit>:<path>` argument of `git show`."""
    return f"{commit}:{repo_path(path, root)}"


def git_show(commit: str, path: Path | str, root: Path | str = ROOT) -> str:
    """The file at `path` as it was at `commit`. A path or commit git does not know raises CalledProcessError."""
    return git("show", show_spec(commit, path, root), cwd=root)
