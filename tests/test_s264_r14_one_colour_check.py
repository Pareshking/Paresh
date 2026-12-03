"""S264 T03-018, T04-015: one contrast helper for the palette tests, and one reading of the code per theme rule.

A luminance copy coming back in a test file, the shared one leaving the standard's form, or test_theme_tokens.py
scanning the code again in a test of its own (or in the locale's encoding) fails here.
"""
from __future__ import annotations

import ast
from pathlib import Path

from tests import _colour

TESTS = Path(__file__).resolve().parent


def test_no_test_file_types_its_own_luminance():
    homes = []
    for path in sorted(set(TESTS.glob("test_*.py")) - {Path(__file__).resolve()}):
        for fn in (n for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))) if isinstance(n, ast.FunctionDef)):
            if 12.92 in {c.value for c in ast.walk(fn) if isinstance(c, ast.Constant)}:
                homes.append(f"{path.name}:{fn.name}")
    assert not homes, homes


def test_the_two_knees_agree_on_every_8_bit_channel():
    # 0.04045 (sRGB) and 0.03928 (WCAG 2.0): no byte value lies between them, so a hex colour reads the same.
    def lin(c, knee):
        return c / 12.92 if c <= knee else ((c + 0.055) / 1.055) ** 2.4
    assert all(lin(b / 255, 0.04045) == lin(b / 255, 0.03928) for b in range(256))
    assert _colour.luminance("#FFFFFF") == _colour.luminance("ffffff") and _colour.luminance("#000000") == 0
    assert round(_colour.contrast("#000000", "#FFFFFF"), 6) == 21.0
    assert _colour.contrast("#767676", "#FFFFFF") == _colour.contrast("#FFFFFF", "#767676")
    assert round(_colour.contrast("#767676", "#FFFFFF"), 2) == 4.54   # WCAG's own example of the AA grey


def test_theme_tokens_reads_the_code_once_per_rule():
    path = TESTS / "test_theme_tokens.py"
    text = path.read_text(encoding="utf-8")
    assert ".read_text()" not in text, "a scan in the locale's encoding"
    tree = ast.parse(text)
    scanners = {}
    for fn in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
        seg = ast.get_source_segment(text, fn)
        for pattern in (r"#[0-9A-Fa-f]{6}\b", r"var\(--(c|fs|sp|r|sh)-", r"var\(--c-([A-Za-z0-9_-]+)"):
            if pattern in seg:
                scanners.setdefault(pattern, []).append(fn.name)
    assert scanners == {r"#[0-9A-Fa-f]{6}\b": ["_hex_literals"], r"var\(--(c|fs|sp|r|sh)-": ["_theme_vars"]}, scanners
