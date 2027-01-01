"""The owner's three buttons on Data (S383; Configuration rows 20 to 24): read the exchange's lists of companies again, start the nightly jobs whose files
are behind, and clear the site's cached files.

A press is a message of a browser, and a browser can send any message. So the server asks its own question first, on every run of the page:
has this visitor come with the owner's key (config_view.owner_mode, the check of the buttons on Configuration)? For anybody else this module
mounts nothing, sends nothing and does nothing, whatever the message says. Of the message only the name of one of the three buttons and its
number are read. What goes back is the state of the buttons: nothing of the key, which is not kept, sent or logged here.

A press does what the same button on Configuration does, and the two pages share its rest: 15 minutes for
the lists and the cached files together (config_view._claim_global_refresh), ten for the nightly jobs (src/core/sync_all.py). The start key of those
jobs is read there and goes to the job service only."""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import time
from typing import Any

import streamlit as st

from src.core.logger import logger
from src.core.market_time import INDIA_TZ

TOOLS = ("lists", "all", "clear")
_SAID = "_newlook_owner_said"       # this visit's last press: {"do", "how", "at", ...}; it stays until the next one
_HEARD = "_newlook_owner_heard"     # its number, so that a run again does not do it again


def _clock(seconds: float = 0) -> str:
    return f"{dt.datetime.now(INDIA_TZ) + dt.timedelta(seconds=seconds):%H:%M}"


def _rest() -> float:
    """Seconds until either button may be pressed again, for everybody who has the key; it counts nothing as a press."""
    from src.ui.views import config_view as cv
    return max(0.0, cv._last_global_refresh[0] + cv.GLOBAL_REFRESH_COOLDOWN_S - time.monotonic())


def _load_afresh() -> None:
    st.session_state["force_refresh"] = True
    st.session_state.pop("data_loaded_key", None)
    st.cache_data.clear()
    st.cache_resource.clear()


def _lists() -> dict:
    from src.loaders.indices_loader import sync_official_nse_indices
    got = sync_official_nse_indices(force=True)
    _load_afresh()
    if got.get("last_attempt_ok"):
        return {"how": "done", "n": int(got["total_stocks"])}
    return {"how": "part", "n": int(got.get("last_attempt_fetched") or 0), "failed": len(got.get("last_attempt_errors") or {})}


def _clear() -> dict:
    from src.core import disk_memo
    _load_afresh()
    disk_memo.clear("resolved_prices", "daily_history")
    return {"how": "done"}


def _all() -> dict:
    """The nightly check, started once: it starts what is behind. What the service says is not passed on word for word: its number is enough."""
    from src.core import sync_all
    from src.core.config import PRICE_SNAPSHOT_REPO
    key = sync_all.key_of_app()
    if not key:
        return {"how": "nokey"}
    if sync_all.claim():
        return {"how": "wait"}
    ok, said = sync_all.start(key, PRICE_SNAPSHOT_REPO)
    if ok:
        return {"how": "done", "see": sync_all.RUNS_URL.format(repo=PRICE_SNAPSHOT_REPO)}
    logger.warning("New look: the nightly check could not be started: %s", said)
    code = re.search(r"refused \((\d{3})", said)
    return {"how": "refused", "code": int(code.group(1))} if code else {"how": "offline"}


def press(do: str) -> dict:
    """What came of the press of one button. Only after owner_mode() has said yes (`answer`)."""
    from src.ui.views import config_view as cv
    if do == "all":
        return {"do": do, **_all(), "at": _clock()}
    if cv._claim_global_refresh():
        return {"do": do, "how": "wait", "at": _clock()}
    try:
        said = {"lists": _lists, "clear": _clear}[do]()
    except Exception:  # noqa: BLE001 - the page says so, the log has the reason
        logger.exception("New look: the owner's button %s did not finish.", do)
        said = {"how": "fault"}
    return {"do": do, **said, "at": _clock()}


def answer() -> None:
    """Called at every run of the page (figures/data.py, `kept`), before its figures: does what the owner has pressed and sends the buttons' state."""
    from src.ui.views.config_view import owner_mode
    if not owner_mode():
        return
    from src.newlook import frame
    asked = getattr(st.session_state.get("newlook_test"), "ask", None)
    do, n = (asked.get("do"), str(asked.get("n"))[:40]) if isinstance(asked, dict) else (None, None)
    if do in TOOLS and st.session_state.get(_HEARD) != n:
        st.session_state[_HEARD] = n                    # both are kept before anything is sent: a second message may end this run there
        st.session_state[_SAID] = press(do)
    from src.core import sync_all
    # "ask" is the number of the message answered: without it the answer to "how do things stand?" would be the one sent before the page listened,
    # and Streamlit sends nothing twice
    rest, other = _rest(), sync_all.rest()
    try:
        frame._send("test", {"test": {"owner": 1, "ask": n, "n": st.session_state.get(_HEARD), "said": st.session_state.get(_SAID), "again": _clock(rest + 59) if rest else None,
                                      "rest": int(rest) + 1 if rest else 0,
                                      "all": {"key": bool(sync_all.key_of_app()), "again": _clock(other + 59) if other else None, "rest": int(other) + 1 if other else 0}}})
    except st.errors.StreamlitDuplicateElementKey:      # the page asked for its figures twice in this run: the state is sent already
        return


def on_disk() -> dict[str, Any]:
    """The six lists of companies as they lie here, for every reader: {"at": the last complete reading, "rows": [name, rows, size in KB, the places
    kept for a company still to be listed, when it was read from the exchange]}; rows None where the file is missing. Indian time."""
    from src.core.config import INDICES_LOCAL
    from src.loaders.indices_loader import LOCAL_FETCH_KEY
    from src.newlook.lib import version
    from src.ui.views.config_view import sync_time_ist
    try:
        meta = json.loads(version.held("indices_sync_meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    when = lambda *a: None if (t := sync_time_ist(*a)) is None else f"{t:%Y-%m-%dT%H:%M}"  # noqa: E731
    rows = []
    for name in INDICES_LOCAL:
        path = version.held("indices/" + INDICES_LOCAL[name].replace("\\", "/").rsplit("/", 1)[1])
        try:
            text = path.read_text(encoding="utf-8")
            lines = list(csv.reader(ln for ln in text.splitlines()[1:] if ln.strip()))      # as CSV: a quoted name can hold a comma
            rows.append([name.title(), len(lines), round(len(text.encode()) / 1024, 1), [r[2] for r in lines if len(r) > 2 and r[2].upper().startswith("DUMMY")],
                         when((meta.get(LOCAL_FETCH_KEY) or {}).get(name), None)])
        except OSError:
            rows.append([name.title(), None, None, [], None])
    return {"at": when(meta.get("timestamp"), meta.get("last_synced")), "rows": rows}
