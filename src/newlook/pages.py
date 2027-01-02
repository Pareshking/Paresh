"""Which new pages there are, and which one an address asks for.

A page is there when its folder is: static/newlook/pages/<page>/ with page.json, page.html, page.css, page.js, and
src/newlook/figures/<page>.py. page.json:

    title      the page's name in the menu and on its loading picture
    what       what it says when loading takes longer than four seconds ("Reading the closing prices.")
    sorry      what it says when its figures cannot be read, in the page's own words
    prices     false for a page that never needs app.py's prices: its run ends before they are read (route.py)
    asks       names in the address that the figures depend on (the stock page: ["stock"]); [] for most pages
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

STATIC = Path(__file__).resolve().parents[2] / "static" / "newlook"
URL = "app/static/newlook"      # relative, so that Streamlit's cloud keeps its /~/+/ in front
LETTERS = ("app/static/fonts/anek-latin.woff2", "app/static/fonts/anek-rupee.woff2")      # as theme.css names them

# The site's menu: every page of the new look, built or not. The Dashboard is served at the root.
MENU = ("dashboard", "actions", "screener", "portfolio", "market", "indices", "sectors", "watchlist", "backtest",
        "data", "guide")
# Addresses that moved long ago (app.py, _MOVED): the page they open, so that its loading picture stands at once.
MOVED = {"": "dashboard", "home": "dashboard", "breadth": "market", "track-record": "portfolio",
         "qualified": "actions", "exit-watch": "actions", "configuration": "screener"}
# The part of its page an old address opens, its fold with it. Configuration (S366): its question, "what if the months counted
# otherwise?", is a fold on the Screener; its rules and limits are on the Backtest, its lists and files on Data.
PART = {"configuration": "f-order"}


@dataclass(frozen=True)
class Page:
    name: str
    title: str
    what: str = "Reading the figures."
    sorry: str = "The figures of this page could not be read just now, so none are shown."
    asks: tuple[str, ...] = ()
    prices: bool = True


def address(name: str) -> str:
    """A page's address from any page of the site."""
    return "./" if name == "dashboard" else name


@lru_cache(maxsize=256)
def _hash(path: Path, _stamp: tuple[int, int]) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def file_url(path: Path) -> str:
    """The file's address with its own mark, so that a browser keeps it until it changes. "" when it is not there."""
    try:
        s = path.stat()
    except OSError:
        return ""
    return f"{URL}/{path.relative_to(STATIC).as_posix()}?v={_hash(path, (s.st_mtime_ns, s.st_size))}"


def built() -> dict[str, Page]:
    """The pages that have been built, by name."""
    out = {}
    for path in sorted((STATIC / "pages").glob("*/page.json")):
        told = json.loads(path.read_text(encoding="utf-8"))
        told["asks"] = tuple(told.get("asks", ()))
        out[path.parent.name] = Page(name=path.parent.name, **told)
    return out


def files(page: Page) -> dict[str, str]:
    folder = STATIC / "pages" / page.name
    return {kind: file_url(folder / f"page.{kind}") for kind in ("html", "css", "js")} | {
        "shapes": file_url(folder / "shapes.json")}


def named(path: str, query: dict[str, str]) -> str:
    """The page an address means: its last word, a moved word's new page, or the stock page for any ?stock=."""
    return "stock" if query.get("stock") else MOVED.get(path, path)


def asked() -> str:
    """The page this run is for, before app.py has declared its pages."""
    import streamlit as st
    from streamlit.runtime.scriptrunner import get_script_run_ctx

    ctx = get_script_run_ctx()
    pages = ctx.pages_manager
    chosen = pages.intended_page_script_hash
    path = pages.get_pages().get(chosen, {}).get("url_pathname", "") if chosen else pages.intended_page_name
    return named(path or "", st.query_params.to_dict())


def lost() -> tuple[str, str] | None:
    """(the address that is no page of the site, the page it means), None for every other address. /Screener means the Screener; of /screner
    nobody knows, and the run goes on as the Dashboard's: Streamlit would show a box of its own over today's Dashboard, with other figures (S415)."""
    from streamlit.runtime.scriptrunner import get_script_run_ctx

    from src.newlook import route

    run = get_script_run_ctx()
    manager = run.pages_manager if run else None
    path = "" if manager is None or manager.intended_page_script_hash else manager.intended_page_name or ""
    there = {u for u, _ in (*route.PAGES, *route.MOVED)}
    if not path or path in there:
        return None
    meant = path.lower() if path.lower() in there else ""
    manager.set_script_intent("", meant)
    return path, meant
