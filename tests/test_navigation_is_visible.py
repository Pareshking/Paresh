"""The app must draw its own compact navigation trigger in the header, where it is visible.

`st.navigation(position="top")` renders the nav inside Streamlit's header, and
this app hides that header outright (src/ui/theme.py):

    header, [data-testid="stHeader"], .stApp > header { display: none !important; }

so the navigation shipped to production in the DOM with `display: none`. A
reader had no way to reach ten of the eleven pages. Hidden elements contribute
no text, so the QA probe saw a healthy app shell with no navigation and no page
names anywhere and reported readiness "unknown" -- an accurate observation of a
real defect, which I misread as a probe fault for one round.

Neither half of that pair is wrong on its own. Hiding the Streamlit chrome is a
deliberate design choice, and `position="top"` is a legitimate API. Together
they are a broken app, and nothing in the test suite or the type system
connected them. These tests connect them.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path


from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")


def _app_src() -> str:
    return (ROOT / "app.py").read_text(encoding="utf-8")


def _page_titles() -> list[str]:
    tree = ast.parse(_app_src())
    return [
        kw.value.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "Page"
        for kw in node.keywords
        if kw.arg == "title" and isinstance(kw.value, ast.Constant)
    ]


def test_the_theme_still_hides_the_streamlit_header():
    """The premise. If this ever stops being true, revisit the rest."""
    theme = (ROOT / "src" / "ui" / "theme.py").read_text(encoding="utf-8") + (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert re.search(r'\[data-testid="stHeader"\]', theme), (
        "the header is no longer hidden; `position=\"top\"` may be usable again, "
        "but re-check it against the live app before trusting it"
    )


def _navigation_position() -> str | None:
    """The `position=` actually PASSED to st.navigation.

    Read from the call, not from the file's text: the first version of this
    test grepped for the string and failed on the comment above the call that
    explains why that value is wrong. A test that cannot tell a comment from
    code is not testing the code.
    """
    tree = ast.parse(_app_src())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "navigation"
        ):
            for kw in node.keywords:
                if kw.arg == "position" and isinstance(kw.value, ast.Constant):
                    return kw.value.value
            return "sidebar"        # Streamlit's default
    return None


def test_navigation_is_not_placed_in_the_hidden_header():
    position = _navigation_position()
    assert position is not None, "app.py does not call st.navigation"
    assert position != "top", (
        "st.navigation(position='top') renders inside the header this app "
        "hides with display:none, which leaves the app with no navigation"
    )
    assert position == "hidden", (
        f"position={position!r}: the app must suppress Streamlit's own nav and "
        f"draw its own compact popover trigger inside the custom header"
    )


def test_the_app_renders_one_page_link_per_page():
    src = _app_src()
    components = (ROOT / "src" / "ui" / "components.py").read_text(encoding="utf-8")
    assert "st.popover(" in components, "no compact navigation trigger is rendered"
    # Keyed per page (app_nav_menu_<page>) so choosing a page closes the menu;
    # theme.py styles it by that prefix.
    assert 'key=f"app_nav_menu_{' in components, "navigation popover is not keyed per page"
    assert "render_header_kpi_bar(" in src, "the app does not render the custom header"
    assert "nav_pages=_PAGES" in src, "the hamburger is not attached to the header renderer"


def test_every_page_is_reachable_from_the_rendered_navigation(offline_market_data):
    """The end-to-end guarantee, against the real app rather than its source."""
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception, [e.value[:300] for e in at.exception]

    labels = [
        e.proto.label
        for e in at.main
        if getattr(e, "proto", None) is not None
        and e.proto.__class__.__name__ == "PageLink"
    ]
    expected = _page_titles()
    assert expected, "app.py declares no pages"
    # The ☰ menu is the complete list and renders last; the desktop link row
    # before it is a shortcut to some of the same pages, never a different one.
    menu = labels[-len(expected):]
    assert menu == expected, (
        f"the menu does not offer every page in order: rendered {menu}, "
        f"declared {expected}"
    )
    shortcuts = labels[:-len(expected)]
    # The brand, "Paresh Patel", is the link home and comes first.
    assert shortcuts and shortcuts[0] == "Paresh Patel", shortcuts
    assert set(shortcuts[1:]) <= set(expected), f"the link row offers unknown pages: {shortcuts}"


def test_the_navigation_survives_being_on_a_different_page(offline_market_data):
    """The nav is drawn by the entrypoint, so it must not depend on the page.

    The app is moved to the Guide and the menu read there (S264 T02-011: this ran the
    Dashboard only and counted at least five links). AppTest.switch_page takes file pages
    only and this app's pages are functions, so the run is pointed at the Guide's page hash,
    which is what switch_page itself sets; the Guide's own active marker then proves the
    switch happened, so a Streamlit that ignored the hash fails here rather than passing."""
    at = AppTest.from_file(APP, default_timeout=120).run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    guide = [h for h, info in at._registered_pages.items() if info.get("url_pathname") == "guide"]
    assert len(guide) == 1, at._registered_pages
    at._page_hash = guide[0]
    at.run()
    assert not at.exception, [e.value[:300] for e in at.exception]

    keys = [e.proto.id for e in at.main if e.proto.__class__.__name__ == "Block" and e.proto.id]
    active = [k.rsplit("-", 1)[-1] for k in keys if "-navon_" in k]
    assert active == ["navon_quick_guide", "navon_menu_guide"], active
    assert any(k.endswith("-app_nav_menu_guide") for k in keys), "the menu is not the Guide page's"
    labels = [e.proto.label for e in at.main if e.proto.__class__.__name__ == "PageLink"]
    expected = _page_titles()
    assert labels[-len(expected):] == expected, labels
    assert labels[0] == "Paresh Patel" and set(labels[1:-len(expected)]) <= set(expected), labels


def test_navigation_marks_the_current_page_inside_the_popover():
    """The active pill is marked from Python, so assert Python marks it.

    Streamlit styles the current page link through an emotion prop with no
    stable attribute -- no aria-current, no meaningful class -- so the only CSS
    hook would be a generated class hash that changes between versions. The app
    therefore sets its own st-key-navon_* / st-key-navoff_* keys, and this
    checks the invariant those keys must satisfy.
    """
    src = _app_src()
    components = (ROOT / "src" / "ui" / "components.py").read_text(encoding="utf-8")
    assert "navon" in components and "navoff" in components, (
        "the navigation no longer marks an active item"
    )
    assert "_p is active_page" in components, (
        "active detection must use identity: st.navigation returns one of the "
        "page objects it was passed, and attribute access on a page raises "
        "outside a script run"
    )

    theme = (ROOT / "src" / "ui" / "theme.py").read_text(encoding="utf-8") + (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert 'st-key-navon_' in theme, "nothing styles the active item"
    assert ".st-key-app_header_shell" in theme, "the header navigation shell is unstyled"
    assert "nav_pages=_PAGES" in src, "the hamburger is not attached to the header renderer"
    assert "active_page=_nav" in src, "the header renderer does not know the active page"


def test_mobile_header_menu_is_anchored_to_the_right_and_date_line_removed():
    components = (ROOT / "src" / "ui" / "components.py").read_text(encoding="utf-8")
    theme = (ROOT / "src" / "ui" / "theme.py").read_text(encoding="utf-8") + (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert "📅 {as_of_text}" not in components, "the snapshot date line is still rendered in the header"
    assert "position: absolute !important;" in theme, "hamburger is still participating in mobile layout flow"
    assert "right: 7px !important;" in theme, "hamburger is not anchored to the right edge"


def test_the_navigation_row_is_not_styled_by_a_generated_class_hash():
    """Emotion class names are build artefacts, not an API. The whole stylesheet is read: the test sliced from
    `.st-key-app_nav` to a "Command Bar" marker that page.css no longer has, so it read the whole file anyway
    (S264 C06-022, 2 Dec 2026)."""
    theme = (ROOT / "src" / "ui" / "theme.py").read_text(encoding="utf-8") + (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    assert "st-key-app_nav_menu_" in theme, "the navigation menu's rules have moved: point this test at them"
    assert "st-emotion-cache" not in theme, (
        "the styling depends on a generated emotion class, which changes between Streamlit builds"
    )
