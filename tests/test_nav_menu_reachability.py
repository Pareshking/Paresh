"""missing_pages reports a page the opened menu does not list.

It used to return [] whenever the hamburger button existed, whether or not the
menu had been opened and read, so a page dropped from the menu passed
reachability on every narrow viewport.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import _streamlit_nav as nav  # noqa: E402


class _Loc:
    def __init__(self, texts, visible=True):
        self._texts, self._visible = list(texts), visible

    def count(self):
        return len(self._texts)

    @property
    def first(self):
        return _Loc(self._texts[:1], self._visible)

    def nth(self, i):
        return _Loc([self._texts[i]], self._visible)

    def is_visible(self):
        return self._visible and bool(self._texts)

    def inner_text(self, timeout=None):
        return self._texts[0]

    def click(self, timeout=None):
        pass

    def filter(self, has_text=None):
        return _Loc([t for t in self._texts if has_text in t], self._visible)


class _Frame:
    """A menu that is (or is not) openable and lists `listed` page names."""

    def __init__(self, listed, opens=True):
        self.listed, self.opens = listed, opens

    def locator(self, sel):
        if "stPopoverBody" in sel and "stPageLink" in sel:
            return _Loc(self.listed if self.opens else [], self.opens)
        if sel == '[data-testid="stPageLink"]':
            return _Loc(self.listed if self.opens else [])
        if sel in ('[data-testid="stPopoverButton"]', '[data-testid="stPopover"] button'):
            return _Loc(["☰"])
        return _Loc([])

    def get_by_role(self, role, name=None, exact=None):
        return _Loc([])


PAGES = ["Screener", "Sectors", "Guide"]


def test_a_page_missing_from_an_opened_menu_is_reported(monkeypatch):
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    assert nav.missing_pages(_Frame(["Screener", "Guide"]), PAGES) == ["Sectors"]


def test_a_complete_menu_reports_nothing(monkeypatch):
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    assert nav.missing_pages(_Frame(PAGES), PAGES) == []


def _no_waiting(monkeypatch):
    """Each 5 s wait for the menu ends at once: for menus that never open."""
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    t = iter(range(0, 10**6, 10))
    monkeypatch.setattr(nav.time, "perf_counter", lambda: next(t))


def test_a_menu_that_will_not_open_is_reported_with_its_reason(monkeypatch):
    """S264 C10-004: this returned [] (every page reachable) whenever the button
    existed, and the reason the menu did not open was read by nothing."""
    _no_waiting(monkeypatch)
    missing = nav.missing_pages(_Frame(PAGES, opens=False), PAGES)
    assert missing[0] == nav.MENU_DID_NOT_OPEN
    assert nav.LAST_OPEN_DIAGNOSIS and nav.LAST_OPEN_DIAGNOSIS != [nav.NO_MENU_BUTTON]
    assert "menu not open" in "; ".join(nav.LAST_OPEN_DIAGNOSIS)


class _Links:
    """A locator over (text, visible) pairs. Hidden text is still read, as
    `inner_text` reads a display:none element's text in a browser."""

    def __init__(self, items):
        self._items = list(items)

    def count(self):
        return len(self._items)

    def nth(self, i):
        return type(self)(self._items[i:i + 1])

    @property
    def first(self):
        return type(self)(self._items[:1])

    def is_visible(self):
        return bool(self._items) and self._items[0][1]

    def inner_text(self, timeout=None):
        return self._items[0][0]

    def get_attribute(self, name):
        return None

    def click(self, timeout=None):
        pass

    def filter(self, has_text=None):
        return type(self)([x for x in self._items if has_text in x[0]])


class _App:
    """The live header (2 Dec 2026): a brand link, the desktop link row (hidden by
    CSS below 1024 px but still in the DOM), and the menu button (hidden on a
    desktop) whose popover lists the pages once it is open."""

    def __init__(self, bar, menu, phone, opens=True):
        self.bar, self.menu, self.phone, self.opens = bar, menu, phone, opens
        self.open = False

    def locator(self, sel):
        app = self
        if sel in ('[data-testid="stPopoverButton"]', '[data-testid="stPopover"] button'):
            class _Button(_Links):
                def click(self, timeout=None):
                    if app.opens:
                        app.open = not app.open
            return _Button([("menu", self.phone)])
        menu = [(t, True) for t in self.menu] if self.open else []
        if "stPopoverBody" in sel and "stPageLink" in sel:
            return _Links(menu)
        if sel == '[data-testid="stPopoverBody"]':
            return _Links([("", True)] if self.open else [])
        if sel == '[data-testid="stPageLink"]':
            return _Links([("Paresh Patel", True)]
                          + [(t, not self.phone) for t in self.bar] + menu)
        return _Links([])

    def get_by_role(self, role, name=None, exact=None):
        return _Links([])


def test_the_hidden_desktop_row_does_not_stand_in_for_the_phone_menu(monkeypatch):
    """On a phone the desktop row is hidden but in the DOM; reading it called every
    page reachable whatever the menu held (live app, 2 Dec 2026)."""
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    phone = _App(bar=PAGES, menu=["Screener", "Guide"], phone=True)
    assert nav.missing_pages(phone, PAGES) == ["Sectors"]


def test_a_phone_menu_that_will_not_open_is_not_rescued_by_the_hidden_row(monkeypatch):
    _no_waiting(monkeypatch)
    phone = _App(bar=PAGES, menu=PAGES, phone=True, opens=False)
    assert nav.missing_pages(phone, PAGES) == [nav.MENU_DID_NOT_OPEN, *PAGES]


def test_a_desktop_bar_missing_a_page_is_reported(monkeypatch):
    """No menu button on screen is the desktop design, not a menu that did not
    open; the old fallback found the hidden button in the DOM and returned []."""
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    desktop = _App(bar=["Screener", "Sectors"], menu=PAGES, phone=False)
    assert nav.missing_pages(desktop, PAGES) == ["Guide"]
    assert nav.LAST_OPEN_DIAGNOSIS == [nav.NO_MENU_BUTTON]


@pytest.mark.parametrize("phone", [True, False])
def test_the_live_header_reports_nothing_missing(monkeypatch, phone):
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    assert nav.missing_pages(_App(bar=PAGES, menu=PAGES, phone=phone), PAGES) == []


class _ToggleMenu:
    """A ☰ that toggles on click and shows its links a few polls later."""

    def __init__(self, links_after_polls=3):
        self.expanded = False
        self.clicks = 0
        self.polls = 0
        self.links_after = links_after_polls

    def locator(self, sel):
        menu = self
        if sel == '[data-testid="stPopoverButton"]':
            class _Btn(_Loc):
                def click(self, timeout=None):
                    menu.clicks += 1
                    menu.expanded = not menu.expanded
                    menu.polls = 0

                def get_attribute(self, name):
                    return "true" if menu.expanded else "false"

                @property
                def first(self):
                    return self

                def nth(self, i):
                    return self
            return _Btn(["☰"])
        if "stPopoverBody" in sel and "stPageLink" in sel:
            self.polls += 1
            ready = self.expanded and self.polls > self.links_after
            return _Loc(["Screener"] if ready else [], ready)
        return _Loc([])

    def get_by_role(self, *a, **k):
        return _Loc([])


def test_a_menu_that_is_still_opening_is_not_clicked_shut(monkeypatch):
    """Run 577: the second click closed a menu whose links were on their way."""
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    menu = _ToggleMenu(links_after_polls=3)
    assert nav._open_custom_popover(menu) is True
    assert menu.clicks == 1 and menu.expanded


class _TwinButtonMenu:
    """Streamlit 1.63 draws the ☰ twice in a horizontal row: hidden, then real."""

    def __init__(self):
        self.clicked = []
        self.open = False

    def locator(self, sel):
        menu = self
        if sel == '[data-testid="stPopoverButton"]':
            class _Twins:
                def count(self):
                    return 2

                def nth(self, i):
                    class _B(_Loc):
                        def click(self, timeout=None):
                            menu.clicked.append(i)
                            if i == 0:
                                raise TimeoutError("element is not visible")
                            menu.open = True

                        def get_attribute(self, name):
                            return "false"
                    return _B(["☰"], visible=(i == 1))

                @property
                def first(self):
                    return self.nth(0)
            return _Twins()
        if "stPopoverBody" in sel and "stPageLink" in sel:
            return _Loc(["Screener"] if self.open else [], self.open)
        return _Loc([])

    def get_by_role(self, *a, **k):
        return _Loc([])


def test_the_hidden_twin_of_the_menu_button_is_never_clicked(monkeypatch):
    """Production QA on f1ffd61 clicked the hidden copy on every page."""
    monkeypatch.setattr(nav.time, "sleep", lambda s: None)
    menu = _TwinButtonMenu()
    assert nav._open_custom_popover(menu) is True
    assert menu.clicked == [1]
