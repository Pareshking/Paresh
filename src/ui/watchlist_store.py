"""The reader's watchlist, kept in their own browser.

It used to live only in the address bar (?wl=...). That kept it private, but
every link inside the app -- a ticker in the table, a peer on the stock page
-- would have had to carry it along, and one that did not would silently empty
the list. Browser storage is still per reader and per device, survives a
refresh and a new visit, and needs nothing from the links. The bridge to it is
src/ui/browser_store.py, shared with the holdings.

An old ?wl= link still works: its symbols are merged into the stored list once
and the parameter is dropped from the address.
"""
from __future__ import annotations

import re

import streamlit as st

from src.core.tickers import normalise_symbol
from src.ui.browser_store import BrowserStore

STORAGE_KEY = "mt_watchlist_v1"


def parse(text: str | None) -> list[str]:
    """Symbols from free text, cleaned to ticker characters, order kept, no repeats."""
    out: list[str] = []
    for part in re.split(r"[,;\s]+", str(text or "")):
        sym = re.sub(r"[^A-Z0-9&._-]", "", normalise_symbol(part).upper())[:20]
        if sym and sym not in out:
            out.append(sym)
    return out[:200]


_STORE = BrowserStore("watchlist_store", STORAGE_KEY, lambda text: ",".join(parse(text)), key="wl_store")


def sync() -> None:
    """Mount the bridge once per run, before any page reads the list."""
    # A shared ?wl= link: the browser merges it into its saved list (see
    # browser_store's JS), and it leaves the address so a refresh does not merge it again.
    merge = ""
    url_wl = st.query_params.get("wl")
    if url_wl:
        merge = ",".join(parse(str(url_wl)))
        st.session_state[_STORE.text_key] = ",".join(parse(",".join([_STORE.text(), merge])))
        st.query_params.pop("wl", None)
    _STORE.sync(merge)


def symbols() -> list[str]:
    return parse(_STORE.text())


def save(syms: list[str]) -> None:
    """Replace the list; the next run writes it to the browser."""
    _STORE.save_text(",".join(parse(",".join(syms))))


def toggle(sym: str) -> bool:
    """Add or remove one symbol; returns whether it is now on the list."""
    cur = symbols()
    s = parse(sym)
    if not s:
        return False
    if s[0] in cur:
        cur.remove(s[0])
        on = False
    else:
        cur.append(s[0])
        on = True
    save(cur)
    return on
