"""Which commit is actually serving this process.

The production QA workflow fires on push and connects to the app before
Streamlit Cloud has finished swapping builds, so it could test the PREVIOUS
commit and report the new one red. That happened to c151597, whose QA started
two seconds after the push.

A timeout would only hide it. Publishing the revision the app is really
running lets the probe verify it is looking at the build it means to test,
and say so plainly when it is not.

The revision is read straight from the git metadata on disk. No subprocess:
the security audit established this codebase shells out nowhere, and reading
two small files keeps it that way.
"""

from __future__ import annotations

import os

from src.core.config import BASE_DIR


def _read(path: str) -> str | None:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return None


def deployed_revision(base_dir: str | None = None) -> str | None:
    """Full commit SHA this checkout is on, or None if it cannot be determined.

    Returns None rather than guessing. A wrong revision is worse than an
    absent one, because the probe would then trust a mismatch it invented.
    """
    root = base_dir or BASE_DIR
    git_dir = os.path.join(root, ".git")

    # A worktree or submodule stores a pointer file instead of a directory.
    if os.path.isfile(git_dir):
        pointer = _read(git_dir) or ""
        if pointer.startswith("gitdir:"):
            # Git writes a relative path when asked to (`worktree.useRelativePaths`, a moved
            # submodule); it is relative to the folder holding the pointer, not to the process's
            # working directory (S264 C01-014).
            git_dir = os.path.normpath(os.path.join(root, pointer.split(":", 1)[1].strip()))

    head = _read(os.path.join(git_dir, "HEAD"))
    if not head:
        return None

    if not head.startswith("ref:"):
        return head or None  # detached HEAD already holds the SHA

    ref = head.split(":", 1)[1].strip()

    # A linked worktree keeps its own HEAD but NOT its own branch refs: those
    # live in the common directory, named by a `commondir` file beside HEAD.
    # Without this, every lookup below missed and the function returned None
    # for a perfectly ordinary checkout -- which the footer reads as "revision
    # unknown", and which made tests/test_build_info.py fail in any worktree.
    # Three separate agents reported that failure as "known and not mine"
    # before anyone looked at why (11 Nov 2026).
    search_dirs = [git_dir]
    common = _read(os.path.join(git_dir, "commondir"))
    if common:
        resolved = common if os.path.isabs(common) else os.path.join(git_dir, common)
        search_dirs.append(os.path.normpath(resolved))

    for where in search_dirs:
        direct = _read(os.path.join(where, ref))
        if direct:
            return direct

    # Fall back to packed-refs, which is how a fresh clone often stores them.
    for where in search_dirs:
        packed = _read(os.path.join(where, "packed-refs"))
        if not packed:
            continue
        for line in packed.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            parts = line.split()
            if len(parts) == 2 and parts[1] == ref:
                return parts[0]
    return None

