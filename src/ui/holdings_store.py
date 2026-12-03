"""The reader's own holdings, kept in their own browser.

Same arrangement as the watchlist, through the same bridge (src/ui/browser_store.py): the public
deployment is shared, so a list saved on the server would be every visitor's list. Here it lives in the
reader's localStorage, private to them and to that device, and Python keeps a working copy in session state.

The stored text is "SYMBOL" or "SYMBOL@price" entries separated by commas.
"""
from __future__ import annotations

from src.engine.exit_watch import parse_holdings
from src.ui.browser_store import BrowserStore

STORAGE_KEY = "mt_holdings_v1"


def to_text(items: list[tuple[str, float | None]]) -> str:
    return ",".join(s if p is None else f"{s}@{p:g}" for s, p in items)


_STORE = BrowserStore("holdings_store", STORAGE_KEY, lambda text: to_text(parse_holdings(text)), key="hl_store")


def sync() -> None:
    """Mount the bridge; call once on the page that reads the holdings."""
    _STORE.sync()


def items() -> list[tuple[str, float | None]]:
    return parse_holdings(_STORE.text())


def save(entries: list[tuple[str, float | None]]) -> None:
    _STORE.save_text(to_text(entries))
