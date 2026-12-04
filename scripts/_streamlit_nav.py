"""Driving the app's navigation from a browser, for both QA probes.

The shell moved from `st.tabs` to `st.navigation(position="top")` so that only
the active page's script executes. That changes the DOM the probes drive:

    st.tabs                 role="tab"
    st.navigation(top)      [data-testid="stTopNavLink"], and whatever does not
                            fit collapses into [data-testid="stTopNavSection"]
                            -> [data-testid="stTopNavPopover"]
                            -> [data-testid="stTopNavDropdownLink"]
    st.navigation(sidebar)  [data-testid="stSidebarNavLink"]

Eleven pages do not fit a 360px phone, so the dropdown path is the NORMAL path
on the mobile viewports, not an edge case. A probe that only clicked visible
links would report every mobile viewport broken.

This lives in one module because the two probes drifting apart is not
hypothetical: production QA spent from 20 Aug onward reporting the app broken
over a "Multi-Strategy" tab that had been deliberately deleted, because only
one place was updated. `tests/test_qa_probes_share_one_navigator.py` keeps them
on this implementation.
"""
from __future__ import annotations

import time

# The User-Agent both probes send our own site, over HTTP and from the browser (S264 X00-001). It is a
# browser's, Chrome 136, kept apart from the fetchers' src/core/http_headers.BROWSER_UA (Chrome 140) because
# what our own site's checks send was not changed without a run against the site to show it answers the same.
# http_headers.py's docstring says these checks "name themselves"; they never did (that file is frozen 1-5 Dec
# 2026, so its wording is corrected after). Nothing in the app reads the User-Agent.
QA_USER_AGENT = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                 "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36")

# Every selector here is a test id VERIFIED to exist in the pinned Streamlit
# build -- see tests/test_qa_probes_share_one_navigator.py, which greps the
# installed frontend for each one.
#
# `stTopNav` was used here and does NOT exist. It was taken from a substring
# grep that matched the prefix of `stTopNavLink`, so the readiness check waited
# out its full 420s budget on an element that could never appear and reported a
# healthy app as state "unknown" (run 301). Infer a selector, verify a selector.
NAV_CONTAINERS = (
    '[data-testid="stPageLink"]',
    '[data-testid="stTabs"]',
    '[data-testid="stTopNavLink"]',
    '[data-testid="stTopNavSection"]',
    '[data-testid="stSidebarNav"]',
    '[data-testid="stSidebarNavLink"]',
)

# Counted and reported when NAV_CONTAINERS finds nothing, so a failure says
# what the DOM actually contains instead of only what it lacks.
NAV_DIAGNOSTIC_SELECTORS = NAV_CONTAINERS + (
    '[data-testid="stHeader"]',
    '[data-testid="stMain"]',
    '[data-testid="stSidebar"]',
    '[data-testid="stToolbar"]',
    '[data-testid="stAppViewContainer"]',
    "header",
    "nav",
    'a[href*="/screener"]',
    'a[href*="/configuration"]',
)



# Why the last _open_custom_popover call could not open the menu, for the
# report. Empty when it opened. Mutated in place, never rebound, so a probe that
# imported the name reads the current value (production_qa.py prints it).
LAST_OPEN_DIAGNOSIS: list[str] = []
# The diagnosis when no menu button is on screen. That is the design on a
# desktop (every page is in the bar since 21 Nov 2026, and the button is
# hidden), so it is not a menu that "did not open".
NO_MENU_BUTTON = "no menu button found"
# The first entry missing_pages returns when the menu button IS on screen but
# would not open: a reader there cannot reach any page from the menu. Not a
# page name, so it cannot be mistaken for one (S264 C10-004).
MENU_DID_NOT_OPEN = "(the navigation menu did not open)"

_MENU_BUTTONS = (
    '[data-testid="stPopoverButton"]',
    '[data-testid="stPopover"] button',
    'button[aria-label="Open navigation"]',
    'button:has-text("☰")',
)


def _menu_is_open(frame) -> bool:
    """At least one page link in the popover is visible.

    Not aria-expanded: the button flips to expanded a moment BEFORE the
    links render, so trusting it reported an empty menu as open.
    """
    links = frame.locator('[data-testid="stPopoverBody"] [data-testid="stPageLink"]')
    try:
        for i in range(min(links.count(), 12)):
            if links.nth(i).is_visible():
                return True
    except Exception:
        pass
    return False


def _button_expanded(button) -> bool:
    try:
        return button.get_attribute("aria-expanded") == "true"
    except Exception:
        return False


def _open_custom_popover(frame) -> bool:
    """Open the custom hamburger and wait until the menu is open.

    One button, clicked at most twice. This used to try four selectors in
    turn and click each one -- but they are the SAME button, and a popover
    button toggles, so every "it did not open in time" guess closed the menu
    again. Harmless while the menu stayed open across pages; once choosing a
    page started closing it (#177), every mobile page cost ~25s of toggling
    (run 577) and a desktop click landed on a menu that was mid-toggle.
    """
    LAST_OPEN_DIAGNOSIS.clear()
    if _menu_is_open(frame):
        return True

    # The first VISIBLE match. Inside the header's horizontal row Streamlit
    # 1.63 draws the popover button twice -- a copy wrapped in its tooltip
    # that is display:none, then the real one -- and `.first` clicked the
    # hidden copy until the 8s timeout, twice, on every page (production QA
    # on f1ffd61). The header's ☰ still comes before any page popover.
    button = None
    for selector in _MENU_BUTTONS:
        try:
            matches = frame.locator(selector)
            for i in range(min(matches.count(), 8)):
                if matches.nth(i).is_visible():
                    button = matches.nth(i)
                    break
            if button is not None:
                break
        except Exception:
            continue
    if button is None:
        try:
            candidate = frame.get_by_role("button", name="☰", exact=True).first
            if not candidate.count():
                # Since 7 Nov 2026 the button is the Material "menu" icon,
                # announced as "menu" (pre-launch audit F23).
                candidate = frame.get_by_role("button", name="menu").first
            # Visible only: on a desktop the button is hidden (every page is in
            # the bar since 21 Nov 2026), and clicking a hidden one waits 8 s twice.
            if candidate.count() and candidate.is_visible():
                button = candidate
        except Exception:
            pass
    if button is None:
        LAST_OPEN_DIAGNOSIS.append(NO_MENU_BUTTON)
        return False

    # A second click only if the first one did not take: a rerun that lands
    # while the click is in flight can swallow it.
    for attempt in (1, 2):
        # Already expanded: the links are on their way. Clicking now would
        # CLOSE the menu, so wait for them instead.
        if _button_expanded(button):
            deadline = time.perf_counter() + 5.0
            while time.perf_counter() < deadline:
                if _menu_is_open(frame):
                    LAST_OPEN_DIAGNOSIS.clear()
                    return True
                time.sleep(0.1)
            LAST_OPEN_DIAGNOSIS.append(f"attempt {attempt}: expanded but no links after 5s")
            continue
        try:
            button.click(timeout=8_000)
        except Exception as exc:
            # Playwright names the element that intercepted the click, which
            # is exactly what a reader-facing overlap would look like.
            LAST_OPEN_DIAGNOSIS.append(
                f"click {attempt}: {str(exc).splitlines()[0][:200]}")
            continue
        deadline = time.perf_counter() + 5.0
        while time.perf_counter() < deadline:
            if _menu_is_open(frame):
                LAST_OPEN_DIAGNOSIS.clear()
                return True
            time.sleep(0.1)
        LAST_OPEN_DIAGNOSIS.append(f"click {attempt}: menu not open after 5s")
    return False


def _click_with_retry(frame, locator_fn, attempts: int = 3) -> None:
    """Click a menu link, reopening the menu if a rerun detached it."""
    last: Exception | None = None
    for _ in range(attempts):
        try:
            locator_fn().click(timeout=15_000)
            return
        except Exception as exc:  # detached / not stable while rerendering
            last = exc
            time.sleep(0.5)
            _open_custom_popover(frame)
    assert last is not None
    raise last


def _close_custom_popover(frame) -> None:
    try:
        if not frame.locator('[data-testid="stPopoverBody"]').count():
            return
        buttons = frame.locator('[data-testid="stPopoverButton"]')
        for i in range(min(buttons.count(), 8)):
            if buttons.nth(i).is_visible():
                buttons.nth(i).click(timeout=5_000)
                break
    except Exception:
        pass


def nav_count(frame) -> int:
    """How many of the app's own navigation containers are on screen.

    Readiness means "the app's nav is rendered", not "stTabs exists". Counting
    every shape keeps the readiness classifier working across the migration in
    either direction.
    """
    total = 0
    for sel in NAV_CONTAINERS:
        try:
            total += frame.locator(sel).count()
        except Exception:
            continue
    if total == 0 and _open_custom_popover(frame):
        for sel in NAV_CONTAINERS:
            try:
                total += frame.locator(sel).count()
            except Exception:
                continue
    return total


def nav_diagnostics(frame) -> dict:
    """What nav-ish elements the DOM actually holds, for when nothing matches.

    A readiness failure that only says "no navigation found" cannot distinguish
    "the app did not render" from "the probe is looking for the wrong element".
    Run 301 was the second of those and cost a full run to find out.
    """
    found = {}
    for sel in NAV_DIAGNOSTIC_SELECTORS:
        try:
            found[sel] = frame.locator(sel).count()
        except Exception:
            found[sel] = -1
    return {k: v for k, v in found.items() if v}


def open_page(frame, name: str, page=None) -> str:
    """Open one page through the real custom navigation."""
    _open_custom_popover(frame)

    # A VISIBLE link, the menu's own first. The header also has a desktop link
    # row, hidden on a phone; `.first` over every page link picked that hidden
    # copy whenever the menu had not opened yet, and timed out clicking it
    # (production QA on f1ffd61, mobile RRG/Portfolio/Watchlist).
    def _visible(loc):
        try:
            for i in range(min(loc.count(), 12)):
                if loc.nth(i).is_visible():
                    return loc.nth(i)
        except Exception:
            pass
        return None

    def page_link():
        for sel in ('[data-testid="stPopoverBody"] [data-testid="stPageLink"]',
                    '[data-testid="stPageLink"]'):
            hit = _visible(frame.locator(sel).filter(has_text=name))
            if hit is not None:
                return hit
        # Nothing visible: the menu is closed. Open it and take its link.
        _open_custom_popover(frame)
        hit = _visible(frame.locator(
            '[data-testid="stPopoverBody"] [data-testid="stPageLink"]').filter(has_text=name))
        return hit if hit is not None else frame.locator(
            '[data-testid="stPageLink"]').filter(has_text=name).first

    if page_link().count():
        _click_with_retry(frame, page_link)
        return "page_link"

    link = frame.locator('[data-testid="stTopNavLink"]').filter(has_text=name).first
    if link.count():
        link.click(timeout=15_000)
        return "top_nav_link"

    sections = frame.locator('[data-testid="stTopNavSection"]')
    for i in range(sections.count()):
        try:
            sections.nth(i).click(timeout=8_000)
            if page is not None:
                page.wait_for_timeout(400)
            item = frame.locator(
                '[data-testid="stTopNavDropdownLink"]').filter(has_text=name).first
            if item.count():
                item.click(timeout=15_000)
                return "top_nav_dropdown"
            sections.nth(i).click(timeout=4_000)
        except Exception:
            continue

    tab = frame.get_by_role("tab", name=name, exact=True).first
    if tab.count():
        tab.click(timeout=20_000)
        return "tab"

    side = frame.locator('[data-testid="stSidebarNavLink"]').filter(has_text=name).first
    if side.count():
        side.click(timeout=15_000)
        return "sidebar_nav_link"

    if page is not None:
        routes = {
            "Dashboard": "dashboard",
            "Screener": "screener",
            "Actions": "actions",
            "Sectors": "sectors",
            "Portfolio": "portfolio",
            "Watchlist": "watchlist",
            "Market": "market",
            "Indices": "indices",
            "Backtest": "backtest",
            "Configuration": "configuration",
            "Guide": "guide",
        }
        route = routes.get(name)
        if route:
            _close_custom_popover(frame)
            from urllib.parse import urlsplit
            parts = urlsplit(page.url)
            page.goto(
                f"{parts.scheme}://{parts.netloc}/{route}",
                wait_until="domcontentloaded",
                timeout=120_000,
            )
            return "direct_route"

    raise LookupError(f"no navigation control found for page {name!r}")


def _visible_texts(items) -> list[str]:
    """The text of each item a reader can see; hidden ones are skipped."""
    out = []
    for i in range(items.count()):
        item = items.nth(i)
        if item.is_visible():
            out.append(item.inner_text(timeout=3_000).strip())
    return out


def missing_pages(frame, names, page=None) -> list[str]:
    """Which of `names` a reader cannot reach from what is on screen.

    A page hidden inside the overflow dropdown is PRESENT, so this opens each
    dropdown before concluding anything is missing -- the check it replaces
    counted only visible controls and would have called eight of eleven pages
    missing on a phone.

    Only VISIBLE controls count. Below 1024 px the desktop link row is hidden
    by CSS but still in the DOM, and `inner_text` reads hidden text, so reading
    every link called all eleven pages reachable on a phone whatever the menu
    held (measured on the live app, 2 Dec 2026: 11 hidden links read at 390,
    375 and 360 px).

    When the menu button is on screen but the menu would not open, the list
    starts with MENU_DID_NOT_OPEN, and LAST_OPEN_DIAGNOSIS says why; any page
    names after it were not on screen anywhere else either. It used to return
    [] there whenever the button existed, so a phone whose menu would not open
    passed reachability (S264 C10-004). No menu button at all is the desktop
    design, and then the bar's own links are what is read.
    """
    reachable: set[str] = set()

    menu_opened = _open_custom_popover(frame)
    button_would_not_open = not menu_opened and LAST_OPEN_DIAGNOSIS != [NO_MENU_BUTTON]

    for sel in ('[data-testid="stPageLink"]',
                '[data-testid="stTopNavLink"]',
                '[data-testid="stSidebarNavLink"]'):
        try:
            reachable.update(_visible_texts(frame.locator(sel)))
        except Exception:
            pass

    # One try per section: a section that would not open used to end the walk,
    # so every later section's pages read as missing (S264 C10-005).
    sections = frame.locator('[data-testid="stTopNavSection"]')
    try:
        n_sections = sections.count()
    except Exception:
        n_sections = 0
    for i in range(n_sections):
        try:
            sections.nth(i).click(timeout=8_000)
            if page is not None:
                page.wait_for_timeout(400)
            reachable.update(_visible_texts(
                frame.locator('[data-testid="stTopNavDropdownLink"]')))
            sections.nth(i).click(timeout=4_000)
        except Exception:
            continue

    try:
        reachable.update(_visible_texts(frame.get_by_role("tab")))
    except Exception:
        pass

    # The link's own text, whitespace aside: a page counted as reachable when its
    # name was part of any link's text ("Indices" inside "Sector Indices"), so a
    # dropped page could pass on a neighbour's link (S264 C10-005).
    shown = {" ".join(r.split()) for r in reachable}
    missing = [n for n in names if n not in shown]
    _close_custom_popover(frame)
    # The full walk cannot catch a page dropped from the menu either: open_page
    # falls back to the page's direct URL, which works whether or not the menu
    # links to it.
    if button_would_not_open:
        return [MENU_DID_NOT_OPEN, *missing]
    return missing
