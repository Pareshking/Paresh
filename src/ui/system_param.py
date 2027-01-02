"""The chosen system, carried in the address as ?sys= so a reload keeps it.

A stock link (?stock=X) reloads the page, and a reload is a new Streamlit
session: whatever the session held is gone. The system is the one choice
every page depends on, so it rides in the URL whenever it is not the default
(owner, 2026-09-27: "coming back from stock page to screener it is reverting
to default view").
"""

from __future__ import annotations

from urllib.parse import quote

import streamlit as st

from src.core import new_look
from src.engine.extra_universe import SYSTEM_750, SYSTEMS

PARAM = "sys"
KEY = "cfg_system"
RETIRED_KEY = "cfg_system_retired"   # the ended system the address or session asked for, read once by app.py


def current() -> str:
    """The session's system, adopting ?sys= when the session has none yet. A system that has ended (Combined from
    January 2027, S198 (e) D4) gives the 750, and RETIRED_KEY keeps which one was asked for, for one line."""
    if KEY not in st.session_state:
        from_url = str(st.query_params.get(PARAM) or "")
        st.session_state[KEY] = from_url if from_url in SYSTEMS else SYSTEM_750
    system = st.session_state[KEY]
    system = system if system in SYSTEMS else SYSTEM_750
    from src.engine.systems import retired   # systems reads the ledgers' paths; imported when asked
    if system != SYSTEM_750 and retired(system):
        st.session_state[KEY] = SYSTEM_750
        st.session_state[RETIRED_KEY] = system
        return SYSTEM_750
    return system


def retired_choice() -> str:
    """The ended system the session asked for, once ("" after it is read or when none was)."""
    return str(st.session_state.pop(RETIRED_KEY, "") or "")


def sync_url(system: str) -> None:
    """Write ?sys= for a non-default system, drop it for the default; ?look=today where the tab shows the earlier pages (S452)."""
    if new_look.in_earlier() and st.query_params.get(new_look.EARLIER[0]) != new_look.EARLIER[1]:
        st.query_params[new_look.EARLIER[0]] = new_look.EARLIER[1]
    want = None if system == SYSTEM_750 else system
    if st.query_params.get(PARAM) != want:
        if want is None:
            st.query_params.pop(PARAM, None)
        else:
            st.query_params[PARAM] = want


def suffix(system: str | None = None) -> str:
    """"&sys=<system>" for a link, or "" for the default; by default the session's system, read through
    current() so a value that is not a system never reaches a link. With "&look=today" in a tab that shows the
    site in its earlier form, or the next page would be a new one (S452)."""
    system = current() if system is None else system
    return (("" if system == SYSTEM_750 else f"&{PARAM}={quote(system, safe='')}")
            + ("&{}={}".format(*new_look.EARLIER) if new_look.in_earlier() else ""))


def page_href(path: str) -> str:
    """A page's relative address, keeping the system ("actions", "actions?sys=nano")."""
    tail = suffix()
    return path + (f"?{tail[1:]}" if tail else "")


def stock_href(sym: str) -> str:
    """The link to a stock's page, keeping the system.

    Straight to the Screener's own address ("screener?stock=X", relative so
    Streamlit Cloud's /~/+/ prefix is kept). A bare "?stock=X" from Sectors,
    Actions or the Dashboard landed on that page first and app.py redirected
    it, and the Back button replayed the redirect: three Backs stayed on the
    stock (pre-launch audit U1, 7 Nov 2026).
    """
    return f"screener?stock={quote(str(sym), safe='')}{suffix()}"


def url_params() -> dict[str, str]:
    """{sys: ...} for a non-default system, else nothing; and {look: today} in the earlier form."""
    system = current()
    return ({} if system == SYSTEM_750 else {PARAM: system}) | (dict([new_look.EARLIER]) if new_look.in_earlier() else {})


def keep_system_only() -> None:
    """Drop every parameter but ?sys= -- the Back button's clear().

    Always a write, so the host's address bar follows (see ranking_view).
    """
    st.query_params.from_dict(url_params())
