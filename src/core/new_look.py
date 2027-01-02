"""The switch of the new look (S388), and the only door to src/newlook.

NEW_LOOK, a line in the app's secrets or an environment value, has three positions:

    off     everybody sees today's site. No file of src/newlook is imported. Also when it is missing or odd.
    owner   only a visitor who came with the owner's key (?owner=, as the owner's buttons) sees the new pages.
    on      everybody does.

A page is new only when it has been built (static/newlook/pages/<page>/page.json); every other page stays today's.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import importlib
import os
import sys
from collections.abc import Callable
from typing import Any
from urllib.parse import urlencode

import streamlit as st

from src.core.logger import logger

NAME = "NEW_LOOK"
OFF, OWNER, ON = "off", "owner", "on"
COOKIE = "newlook"             # holds owner_mark(), never the key
EARLIER = ("look", "today")    # ?look=today: this tab shows the site in its earlier form (S452)
_EARLIER = "new_look_earlier"  # the same in the session: a page chosen in the menu comes without an address of its own
TODAY = "_newlook_today"       # in the session: it last drew one of today's pages, so a new one is loaded afresh
_SAID = "_paresh_new_look_said"   # on `sys`: the log line is written once a process, and again when the switch moves


def _secret(name: str) -> str:
    try:
        return str(st.secrets.get(name, "") or "")
    except Exception:  # noqa: BLE001 - no secrets file
        return ""


def position() -> str:
    """Where the switch stands: "off", "owner" or "on"."""
    value = (_secret(NAME) or os.environ.get(NAME, "")).strip().lower()
    return value if value in (OWNER, ON) else OFF


def _say(where: str) -> None:
    if getattr(sys, _SAID, None) != where:
        setattr(sys, _SAID, where)
        logger.info("The new look is %s.", {OFF: "off: today's pages for everybody",
                                            OWNER: "shown to the owner only",
                                            ON: "on for everybody"}[where])


def owner_mark() -> str:
    """What the owner's browser keeps so that a reload still shows the new pages: made from the key, not the key.
    It opens nothing else; the owner's buttons ask for the key itself. "" when no key is set."""
    key = _secret("OWNER_KEY")
    return hmac.new(key.encode(), b"sees the new look", hashlib.sha256).hexdigest() if key else ""


def asks_earlier() -> bool:
    """Whether this tab asked for the earlier form, now or before; from then on every page of it comes so. Asked only while the switch is on."""
    if st.query_params.get(EARLIER[0]) == EARLIER[1]:
        st.session_state[_EARLIER] = True
    return in_earlier()


def in_earlier() -> bool:
    return bool(st.session_state.get(_EARLIER))


def say_earlier() -> None:
    """One line over a page shown in its earlier form, with the way to the new one: the same address without ?look=."""
    if in_earlier():
        query = urlencode({k: v for k, v in st.query_params.to_dict().items() if k != EARLIER[0]})
        other = " It has no portfolio of the Nifty 500: what stands here is the Total Market's." if st.query_params.get("list") == "nifty500" else ""          # S446
        st.html('<p class="pg-cap">This is the site in its earlier form. Its figures come in every evening, but its words are no longer '
                f'mended: where the two differ, the new page is right.{other} <a href="?{html.escape(query)}" target="_self">Open the new page →</a></p>')


def _is_owner(owner_mode: Callable[[], bool]) -> bool:
    if owner_mode():
        return True
    mark = owner_mark()
    try:
        kept = str(st.context.cookies.get(COOKIE) or "")
    except Exception:  # noqa: BLE001 - no browser (tests, a bare run)
        kept = ""
    return bool(mark) and hmac.compare_digest(kept.encode(), mark.encode())


def _todays() -> None:
    """Today's page is due. The switch may move to "on" while this tab is open: without this mark the new page starts
    while the address bar still names the page the reader came from, draws nothing, and only a reload helps."""
    st.session_state[TODAY] = True


def begin(owner_mode: Callable[[], bool]) -> Any | None:
    """The new look of the page now asked for, already showing its loading picture; None when today's page is due.

    Called once a run, before today's CSS. A fault in here shows today's page."""
    where = position()
    _say(where)
    if where == OFF or (where == OWNER and not _is_owner(owner_mode)):
        return _todays()
    try:
        from src.core.code_reload import app_import_guard, mark_loaded

        with app_import_guard():        # as app.py's own imports: a pull must not drop src/ in between
            frame = importlib.import_module("src.newlook.frame")
            mark_loaded(sys.modules)
        return frame.begin(owner_mark() if where == OWNER else "")
    except Exception:  # noqa: BLE001 - today's page is always there
        logger.exception("The new look could not start; today's page is shown.")
        return _todays()
