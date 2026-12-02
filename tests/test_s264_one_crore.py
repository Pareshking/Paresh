"""S264 X00-002: the crore scale is defined once, in src/core/config.py, and imported.

It was retyped as `CRORE = 1e7` / `10_000_000` in four modules (one of them never read it).
"""
from __future__ import annotations

import re
from pathlib import Path

from src.core import config

ROOT = Path(__file__).resolve().parents[1]
DEFINES = re.compile(r"^\s*CRORE\s*(:[^=]+)?=", re.M)


def test_one_definition_of_the_crore():
    assert config.CRORE == 10_000_000
    found = [str(p.relative_to(ROOT)) for d in ("src", "scripts") for p in (ROOT / d).rglob("*.py")
             if DEFINES.search(p.read_text(encoding="utf-8"))]
    found += ["app.py"] if DEFINES.search((ROOT / "app.py").read_text(encoding="utf-8")) else []
    assert found == ["src/core/config.py"], found


def test_the_importers_read_the_same_value():
    from scripts import build_nse_long_prices as long_file
    from src.engine import extra_universe as xu
    from src.engine import ultra_nano

    # liquidity no longer divides by a crore: its input is the long file's value column, already in ₹ Cr (C04-013).
    for mod in (ultra_nano, long_file):
        assert mod.CRORE is config.CRORE, mod.__name__
    assert xu.FLOOR_RUPEES == 2_000 * 10_000_000
    assert ultra_nano.TODAY_FLOOR_CR == 2_000
