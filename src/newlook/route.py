"""Opens a new page without app.py's prices (S391).

app.py reads the prices, ranks and loads before it names the page. A new page whose figures stand ready for what the site holds now needs
none of that: the figures are on the screen already (frame.py, `early`). `go` then does what the rest of app.py still does for a new page
(the router, the page's name in the tab, the address, the start's timings) and ends the run.

    figures kept for tonight's data     the run ends here
    kept, but of an earlier evening     they stand under their date. While the nightly job's can still be on their way (S393, lib/night.py: 45
                                        minutes at most) the run ends here; else app.py goes on: this visitor's run makes the new ones
    none kept, or a fault in here       app.py goes on, as before
    page.json says "prices": false      the page never needs them: its figures are drawn and the run ends here, whatever they say

"Tonight's data" is a comparison of stamps (lib/version.py): the revision of the store, the size and time of the files, the code. A run with
kept figures looks at no other source, so ending it earlier shows nothing older than before. app.py itself is unchanged: with the switch
off no line of this file is read.
"""
from __future__ import annotations

from typing import Any

import streamlit as st

from src.core.logger import logger

# app.py's `_PAGES` and `_MOVED`, by address and name. Streamlit knows a page by its address alone, so these are the same pages to it and to
# the browser; tests/test_s391_route.py holds the two lists together.
PAGES = (("", "Dashboard"), ("actions", "Actions"), ("screener", "Screener"), ("portfolio", "Portfolio"), ("market", "Market"),
         ("indices", "Indices"), ("sectors", "Sectors"), ("watchlist", "Watchlist"), ("backtest", "Backtest"),
         ("configuration", "Configuration"), ("data", "Data"), ("guide", "Guide"))
MOVED = (("qualified", "Qualified"), ("exit-watch", "Exit Watch"), ("track-record", "Track Record"), ("dashboard", "Dashboard link"),
         ("home", "Home link"), ("breadth", "Breadth link"), ("stock", "Stock link"))


def _never() -> None:
    """A page of the router here is only named, never run."""


def _router() -> Any:
    first, *rest = PAGES
    return st.navigation([st.Page(_never, title=first[1], default=True), *(st.Page(_never, title=t, url_path=u) for u, t in (*rest, *MOVED))],
                         position="hidden")


def _rest(look: Any) -> None:
    """What app.py does for a new page after its prices, in app.py's order."""
    from src.core import memory
    from src.core import startup_metrics as metrics
    from src.ui import host_history, system_param
    from src.ui.page_kit import safe_json
    system_param.sync_url(system_param.current())
    here = _router()
    st.set_page_config(page_title=f"{look.tab(here.title)} · Paresh Patel")
    host_history.mount()
    if not look.page.prices:
        look.draw()
    metrics.memory_checkpoint(f"page:{here.url_path or 'dashboard'}")
    memory.release_freed_memory()
    metrics.note("script_outcome", "ok")
    metrics.note("script_run_completed_at_s", metrics.since_start())
    # st.html, not st.markdown: its one hidden line would fetch 440 kB more of Streamlit's Markdown reader on a first visit (S422)
    st.html(f'<div id="umiya-startup-metrics" style="display:none">{safe_json(metrics.public_snapshot())}</div>')


def go(look: Any) -> Any:
    """Ends the run when `look` needs nothing more; else hands it back for app.py to go on with."""
    if look.page.prices and not look.shown:
        return look
    try:
        _rest(look)
    except Exception:  # noqa: BLE001 - the longer way is always there
        logger.exception("New look: %s could not be opened the short way; the run goes on.", look.page.name)
        return look
    st.stop()
