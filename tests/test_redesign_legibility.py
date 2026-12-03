"""The light redesign's two legibility promises, checked where they live.

The audit that started the redesign measured 8.3px card labels in #94A3B8 on
white (2.6:1). The design promised no text under 11px and 4.5:1 contrast for
every text colour on the backgrounds it sits on. These tests hold the CSS the
redesign added to that, so a later tweak cannot quietly undo it.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.ui import screener_table, tokens

ROOT = Path(__file__).resolve().parents[1]
THEME = (ROOT / "src" / "ui" / "theme.py").read_text(encoding="utf-8") + (ROOT / "src" / "ui" / "page.css").read_text(encoding="utf-8")


def _block(start: str, end: str) -> str:
    a = THEME.index(start)
    return THEME[a:THEME.index(end, a)]


REDESIGN_CSS = {
    "top bar": _block(".st-key-app_header_shell {", "/* Keep the Streamlit popover"),
    "screener": _block("/* ── Screener page (redesign phase 2)", "/* ── Stock page (redesign phase 3)"),
    # The stock page's styles live with the page since mock-up v2 (S182).
    "stock page": __import__("src.ui.views.stock_view", fromlist=["SP_CSS"]).SP_CSS,
    "screener table": screener_table._CSS,
}


@pytest.mark.parametrize("name", REDESIGN_CSS)
def test_no_redesigned_text_is_smaller_than_11px(name):
    # Sizes are theme tokens now (src/ui/tokens.py is the one theme file), so
    # the guard resolves them to px before measuring.
    css = tokens.resolve(REDESIGN_CSS[name])
    sizes = [float(n) for n in re.findall(r"font-size:\s*([\d.]+)px", css)]
    assert sizes, f"no font sizes found in the {name} CSS; the guard lost its target"
    small = [s for s in sizes if s < 11]
    assert not small, f"{name}: font sizes under 11px: {small}"


def _luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    chans = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(fg: str, bg: str) -> float:
    a, b = sorted((_luminance(fg), _luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


# Every colour the redesign sets text in, and the surfaces it sets it on, read from the palette
# (src/ui/tokens.py), so a token change is what gets measured (S264 T03-014: these were retyped hex
# values, which stayed green when a token moved). Paper B · Ledger, white ground (owner, 7 Nov 2026).
TEXT_COLOURS = ("ink", "ink_2", "text_2", "muted", "muted_2", "faint",
                "up", "up_dark", "down", "down_dark", "caution", "caution_ink")
SURFACES = ("ground", "subtle", "fill", "fill_soft")
# A chip's text on its own tint.
CHIPS = (("up", "up_tint"), ("down", "down_tint"), ("ink", "fill"),
         ("up_dark", "up_tint"), ("caution_ink", "caution_tint"))


@pytest.mark.parametrize("fg", TEXT_COLOURS)
@pytest.mark.parametrize("bg", SURFACES)
def test_every_text_colour_meets_4_5_to_1(fg, bg):
    ratio = _contrast(tokens.PALETTE[fg], tokens.PALETTE[bg])
    assert ratio >= 4.5, f"{fg} on {bg}: {ratio:.2f}:1"


@pytest.mark.parametrize("fg,bg", CHIPS)
def test_the_chips_keep_their_contrast_on_their_tints(fg, bg):
    ratio = _contrast(tokens.PALETTE[fg], tokens.PALETTE[bg])
    assert ratio >= 4.5, f"{fg} on {bg}: {ratio:.2f}:1"
