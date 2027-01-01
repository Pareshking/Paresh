"""The Configuration page's "Sync everything behind" (S249, owner 1 Dec 2026).

Owner, 1 Dec 2026: "let's add sync everything button which will sync everything one after another or together in
config page. Keep it small and add at bottom so people don't misuse it".

The button starts the night catch-up (`screener_catchup.yml`: S221's price step, then S248's every-file step) with
`page: true`, not each job by itself:

  - one after another, never together: the catch-up starts the most upstream job that is behind (the Screener
    sync, which the daily sync and breadth follow; the index closes; FII/DII; ...) and leaves a running one to finish;
    started together, the chain's jobs would race to commit and read each other's half-written files;
  - only what is behind: a file current by its rule starts nothing, so a press on a good day costs a one-minute check;
  - never the track record or the model book; the long price file only as its nightly build, which publishes
    nothing while held (src/core/datasets.WRITERS);
  - `page: true` also retries a job the night found "not published" (its run was green and the file still behind),
    the usual reason to press it: the source posted after the night's run.

Only the owner sees it (`?owner=<OWNER_KEY>`, as the other site-wide buttons); hiding it at the foot of the page
would not stop a visitor. It needs `GITHUB_DISPATCH_TOKEN` in the app's secrets: a fine-grained token for this one
repository with Actions read and write, and nothing else. GitHub's own concurrency group (`price-catchup`) keeps at
most one run going and one waiting, whatever the number of presses.
"""

from __future__ import annotations

import threading
import time

WORKFLOW = "screener_catchup.yml"
COOLDOWN_S = 10 * 60
RUNS_URL = "https://github.com/{repo}/actions/workflows/" + WORKFLOW

_lock = threading.Lock()
_last = [float("-inf")]


def key_of_app() -> str:
    """The start key from the app's secrets, '' without one. It goes to GitHub and nowhere else."""
    import streamlit as st
    try:
        return str(st.secrets.get("GITHUB_DISPATCH_TOKEN", "") or "")
    except Exception:  # noqa: BLE001 - no secrets file
        return ""


def rest(now: float | None = None) -> float:
    """Seconds until the next press may go ahead; it records nothing."""
    return max(0.0, _last[0] + COOLDOWN_S - (time.monotonic() if now is None else now))


def claim(now: float | None = None) -> float:
    """0 when a press may go ahead (and records it), else the seconds left; one press per COOLDOWN_S, app-wide."""
    now = time.monotonic() if now is None else now
    with _lock:
        wait = _last[0] + COOLDOWN_S - now
        if wait > 0:
            return wait
        _last[0] = now
        return 0.0


def release() -> None:
    """Give back the press `claim` recorded: nothing started, so the owner may try again at once (S264 C01-026).
    A refused or unreachable dispatch used to hold the button for the full ten minutes."""
    with _lock:
        _last[0] = float("-inf")


def _failed(message: str) -> tuple[bool, str]:
    release()
    return False, message


def start(token: str, repo: str, post=None) -> tuple[bool, str]:
    """Dispatch the catch-up on main with page=true. (started, what to tell the owner). Never raises.
    When nothing started, the press `claim` recorded is given back."""
    if not token:
        return _failed("Needs GITHUB_DISPATCH_TOKEN in the app's secrets (this repository, Actions read and write).")
    if post is None:
        import requests
        post = requests.post
    try:
        r = post(f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW}/dispatches",
                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                          "X-GitHub-Api-Version": "2022-11-28"},
                 json={"ref": "main", "inputs": {"page": "true"}}, timeout=15)
    except Exception as exc:  # noqa: BLE001 - a page must never fail on the button
        return _failed(f"GitHub could not be reached ({type(exc).__name__}).")
    if r.status_code == 204:
        return True, "Each job whose files are behind runs in turn; a page shows its new data about 15 minutes after its job ends."
    try:
        said = r.json().get("message", "")
    except Exception:  # noqa: BLE001
        said = ""
    hint = " The token lacks Actions write on this repository." if r.status_code in (401, 403, 404) else ""
    return _failed(f"GitHub refused ({r.status_code}{': ' + said if said else ''}).{hint}")
