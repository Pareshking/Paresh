"""WCAG relative luminance and contrast, for the tests that check the palette (S264 T03-018).

Four test files typed their own; two used the sRGB standard's 0.04045 knee and two the 0.03928 of the WCAG 2.0 text.
No 8-bit channel falls between the two (10/255 = 0.0392 sits below both, 11/255 = 0.0431 above both), so for a hex
colour they agree exactly; this is the standard's form.
"""
from __future__ import annotations


def luminance(hex_colour: str) -> float:
    """Relative luminance of "#RRGGBB" (or "RRGGBB"), 0 for black to 1 for white."""
    h = hex_colour.lstrip("#")
    chans = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(fg: str, bg: str) -> float:
    """WCAG contrast ratio of two colours, 1 to 21, whichever is lighter."""
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)
