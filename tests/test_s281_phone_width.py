"""S281: no page drags sideways on a phone (390 px, iPhone 13).

Measured 5 Dec 2026: Configuration's `stMain` scrolled 12 px sideways and Portfolio's 1 px, on every system.
- Configuration: the 44 px touch area round each label's "?" reached past the column's right edge, because the
  padding and negative margin that make it were equal on both sides.
- Portfolio: the sector list's heading "Over / under" was held to one line by `.dh-num` and ran 17 px past its 50 px
  column; on a computer "The > ₹2,000 Cr list" and "The combined universe" ran into the next heading.
After the fix both pages measured scrollWidth 390 = clientWidth 390 on all four systems.
"""
from __future__ import annotations

import re
from pathlib import Path

from src.ui.views.portfolio_page import PF_CSS

ROOT = Path(__file__).resolve().parents[1]


def _coarse_block() -> str:
    css = (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")
    start = css.index("@media (pointer: coarse)")
    return css[start:css.index("[data-testid=\"stExpander\"] summary", start)]


def _rule(css: str, selector_start: str) -> str:
    m = re.search(re.escape(selector_start) + r"[^{]*\{([^}]*)\}", css)
    assert m, selector_start
    return m.group(1)


def _sides(value: str) -> list[str]:
    """A CSS margin or padding shorthand as [top, right, bottom, left]."""
    v = value.replace("!important", "").split()
    return {1: v * 4, 2: v + v, 3: v + v[1:2], 4: v}[len(v)]


def _prop(body: str, name: str) -> str:
    m = re.search(rf"(?<![-\w]){name}\s*:\s*([^;]+)", body)
    assert m, name
    return m.group(1).strip()


def test_the_question_marks_touch_area_grows_to_the_left_only():
    block = _coarse_block()
    icon = _rule(block, '[data-testid="stTooltipIcon"]')
    target = _rule(block, '[data-testid="stTooltipHoverTarget"], [data-testid="stTooltipHoverTarget"] button')
    assert _sides(_prop(icon, "padding"))[1] == "0"
    assert _sides(_prop(icon, "margin"))[1] == "0"
    assert _sides(_prop(target, "margin"))[1] == "0"
    # The area stays as large: what was taken from the right is added on the left.
    assert _sides(_prop(icon, "padding"))[3] == "24px" and _sides(_prop(icon, "margin"))[3] == "-24px"
    assert "min-width: 44px" in target and "justify-content: flex-end" in target


def test_the_sector_lists_headings_wrap_inside_their_columns():
    body = _rule(PF_CSS, ".pf-ihead .dh-num")
    assert _prop(body, "white-space") == "normal"
    # A wrapped heading sits on the rule under the headings, as the table headings do.
    head = re.search(r"(?m)^\.pf-ihead\{([^}]*)\}", PF_CSS)
    assert head and _prop(head.group(1), "align-items") == "end"
