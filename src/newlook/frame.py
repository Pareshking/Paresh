"""Shows a new page in this app: its loading picture at once, then its figures, or a plain sentence.

Small st.components.v2 components, drawn by static/newlook/frame.js, in the page itself (no frame of their own):

    the frame     mounted first thing in the run. Theme, menu, header, tabs, grey places. It stays from page to page.
    the figures   mounted right after it when they stand ready ("early"), else last. Packed JSON under a version: the same figures
                  again change nothing on the screen.

The browser loads the theme, the letters and each page's files from static/, so they come over the wire once.
"""
from __future__ import annotations

import gzip
import hashlib
import importlib
import json
import threading
from collections import OrderedDict
from types import SimpleNamespace
from typing import Any
from urllib.parse import urlencode

import streamlit as st

from src.core import code_reload
from src.core import startup_metrics as metrics
from src.core.logger import logger
from src.core.new_look import COOKIE
from src.newlook import pages, route
from src.newlook.lib import ahead, systems

_TODAY = "_newlook_today"       # this session last drew one of today's pages
TODAY_PARAM = "look"            # ?look=today opens a page in today's form

_COMPONENTS: dict[str, Any] = {}
_GOOD: dict[str, tuple[bytes, dict]] = code_reload.PERSISTENT.setdefault("newlook_good", {})   # the last good figures
_PACKED: OrderedDict[str, bytes] = OrderedDict()
_PACKING = threading.Lock()

# Only this much is sent with every session; the rest is a file the browser keeps. If that file does not come, the
# reader gets a sentence and two ways on, not an empty page.
_LOADER = """export default c => import(new URL(%s, document.baseURI)).then(m => m.default(c)).catch(e => {
  console.error(e);
  if (!document.getElementById('nl')) c.parentElement.innerHTML =
    '<p style="padding:2rem;font:1.1rem/1.5 sans-serif">This page could not be loaded just now. ' +
    '<a href="">Load it again</a>, or see <a href="?look=today">the page in its earlier form</a>.</p>';
})"""


def _component(kind: str) -> Any:
    """The component, registered once for each state of its files."""
    url = pages.file_url(pages.STATIC / "frame.js")
    css = (pages.STATIC / "frame.css").read_text(encoding="utf-8") if kind == "frame" else None
    mark = hashlib.sha256(f"{url}{css}".encode()).hexdigest()
    held = _COMPONENTS.get(kind)
    if held is None or held[0] != mark:
        held = (mark, st.components.v2.component(f"newlook_{kind}", js=_LOADER % json.dumps(url), css=css,
                                                 isolate_styles=False))
        _COMPONENTS[kind] = held
    return held[1]


def _fault() -> None:
    """A page's script failed in a reader's browser: one line in the log. The reader has his sentence already."""
    told = str(getattr(st.session_state.get("newlook_frame"), "fault", "") or "")
    logger.error("New look: a page's script failed in a browser: %s", " ".join(told.split())[:300])


def _asked() -> None:
    """A page sent a message (frame.js, `told`): the lines that answer it, those that sent the component "test", run next."""


def _send(kind: str, data: dict | bytes) -> None:
    try:
        _component(kind)(key=f"newlook_{kind}", data=data, **({"on_fault_change": _fault} if kind == "frame" else {"on_ask_change": _asked} if kind == "test" else {}))
    except Exception:  # noqa: BLE001
        if st.runtime.exists():
            raise
        # no browser to draw in: a test or a bare run


def begin(mark: str = "") -> Look | None:
    """The page this address asks for, with its loading picture up; None when today's page is due. A page whose figures stand ready ends the
    run here (route.py).

    `mark`: what the owner's browser is to keep, in the switch's "owner" position."""
    have, lost = pages.built(), pages.lost()
    page = have.get(pages.asked())
    if page is None or st.query_params.get(TODAY_PARAM) == "today":
        st.session_state[_TODAY] = True
        return None
    # From one of today's pages the browser opens this address afresh: their CSS and the new one never share a page.
    query = urlencode(st.query_params.to_dict())
    afresh = pages.address(page.name) + (f"?{query}" if query else "") if st.session_state.pop(_TODAY, False) else ""
    _send("frame", {
        "page": page.name, "afresh": afresh, "keep": {"name": COOKIE, "mark": mark} if mark else None,
        "theme": {"css": pages.file_url(pages.STATIC / "theme.css"), "js": pages.file_url(pages.STATIC / "theme.js"),
                  "letters": pages.LETTERS},
        "pages": {n: {"title": p.title, "what": p.what, "asks": p.asks, "files": pages.files(p)}
                  for n, p in have.items()},
        "menu": [[n, have[n].title if n in have else n.capitalize(), pages.address(n)] for n in pages.MENU],
        "moved": pages.MOVED, "part": pages.PART, **({"lost": lost} if lost else {}),
    })
    look = Look(page)
    ahead.served()             # the thread of a run before this one may be this one's
    look.early()
    if page.prices and not look.shown:
        ahead.waits(page.name)
        look.state = systems.state()
    ahead.begin()              # the other pages, while nobody waits (S440)
    return route.go(look)      # ends the run when nothing more is needed


def _plain(value: Any) -> Any:
    """numpy's numbers as numbers, days as text."""
    return value.item() if hasattr(value, "item") else str(value)


def text(data: dict) -> bytes:
    """Figures as they travel, to a reader or from the nightly job (lib/night.py). A figure that is not a number (NaN) is refused here: a page
    says None for what is missing."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=_plain, allow_nan=False).encode()


def _pack(data: dict) -> tuple[str, bytes]:
    """The version of these figures, and the figures packed. The same figures are packed once."""
    packed = text(data)
    version = hashlib.sha256(packed).hexdigest()[:16]
    sent = _PACKED.get(version) or gzip.compress(packed, compresslevel=6, mtime=0)
    with _PACKING:                      # two readers at once: one must not push out what the other is about to move
        _PACKED[version] = sent
        _PACKED.move_to_end(version)
        while len(_PACKED) > 24:
            _PACKED.popitem(last=False)
    return version, sent


def _figures(page: pages.Page, head: dict, packed: bytes = b"", kind: str = "figures") -> None:
    head = {"page": page.name, "asked": {k: str(st.query_params.get(k, "")) for k in page.asks}, **head}
    _send(kind, json.dumps(head).encode() + b"\n" + packed)


def mount(page: str | pages.Page, data: dict, *, kind: str = "figures", busy: str = "", shown: str = "") -> str:
    """Hand a page its figures. `data["_main"]`, if given, is the HTML of <main> with its sentences already written;
    `data["as_of"]` (2026-12-24) is the day the figures are of. `shown`: the version this run has sent already; the same one is not sent
    twice. `busy`: "old" or "part", for a line that newer figures, or the rest of them, are on their way. Returns the version."""
    page = pages.built()[page] if isinstance(page, str) else page
    version, packed = _pack(data)
    head = {"v": version, "as_of": str(data.get("as_of") or "")}
    if busy != "part" and not page.asks and "_own" not in data:        # a first part is not the last good figures; figures that hang on the address, or were made for one visitor, are nobody else's
        _GOOD[page.name] = (packed, head)
    if version != shown:
        _figures(page, {**head, "busy": busy} if busy else head, packed, kind)
    return version


class Look:
    """The new form of the page now asked for."""

    def __init__(self, page: pages.Page):
        self.page, self.shown, self.stands = page, "", False     # the version already sent; whether the reader has figures
        self.state: tuple | None = None         # what the lists were made from before app.py read its prices

    def tab(self, title: str | None) -> str | None:
        """The name for the browser's tab until the page's own script has one: the stock page names its share, not "Stock link"."""
        return str(st.query_params.get("stock", "") or "").strip().upper()[:20] or "Stock" if self.page.name == "stock" else title

    def _module(self) -> Any:
        return importlib.import_module(f"src.newlook.figures.{self.page.name}")

    def early(self) -> None:
        """What stands ready goes to the reader before app.py reads its prices: the figures of what the site holds now, or the last ones
        under their date, with a line that newer ones are on their way. A page whose figures module has no `kept` waits, as before."""
        try:
            held = getattr(self._module(), "kept", lambda: None)()
            if held:
                version = mount(self.page, held[0], kind="early", busy="" if held[1] else "old")
                self.shown, self.stands = version if held[1] else "", True
                if not held[1]:
                    self._newer(version)
        except Exception:  # noqa: BLE001 - only the head start is lost
            logger.exception("New look: the last figures of %s could not be shown early.", self.page.name)

    def _newer(self, version: str) -> None:
        """The last figures stand. The nightly job's for tonight's data take their place when they have come (lib/night.py); while they can still
        be on their way nothing is made here, and `version`, the last ones, is all this run shows."""
        m = self._module()
        ask = getattr(m, "newer", None) or getattr(getattr(m, "KEPT", None), "newer", None)
        said = ask() if ask else ""
        if said == "here" and (held := m.kept()) and held[1]:
            self.shown = mount(self.page, held[0])
        elif said == "coming":
            self.shown = version
            metrics.note(f"newlook_{self.page.name}", "of last evening, the night's is awaited")

    def draw(self, **site: Any) -> None:
        """Work the page's figures out from what app.py loaded, and show them."""
        try:
            # a page that takes long can show its first part under a line that the rest is on its way; not over a whole earlier page
            part = None if self.stands else lambda data: mount(self.page, data, kind="early", busy="part")
            asked = SimpleNamespace(**site, show=part, state=self.state, indices=st.session_state.get("cfg_indices"))
            mount(self.page, self._module().figures(asked), shown=self.shown)
        except Exception:  # noqa: BLE001 - the log has the traceback, the reader a sentence
            logger.exception("New look: the figures of %s could not be made.", self.page.name)
            self.failed()
        finally:
            ahead.served()
        if beside := getattr(self._module(), "beside", None):      # what a page mounts beside its figures: Backtest, a reader's own test
            beside()

    def failed(self, _today: str = "") -> None:
        """No figures: the last good ones under their date, or the page's own sentence. `_today` is what today's page
        would have said; the new page has its own words."""
        packed, head = _GOOD.get(self.page.name, (b"", {"v": "", "as_of": ""}))
        _figures(self.page, {**head, "sorry": self.page.sorry}, packed)
