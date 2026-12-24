"""The disclaimer under every page (S328; user, 24 Dec 2026: "Add proper disclaimer at bottom, saying I am not SEBI
registered and this is just testing of quant strategy, do not consider as buy or sell")."""
from __future__ import annotations

import ast
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.ui import page_kit

APP = Path(__file__).resolve().parents[1] / "app.py"


def test_every_page_ends_with_it(offline_market_data):
    """On each page of the app: once, and nothing a reader sees comes after it."""
    at = AppTest.from_file(str(APP), default_timeout=120).run()
    pages = {h: info["url_pathname"] for h, info in at._registered_pages.items()}
    assert len(pages) >= 11, pages
    for page_hash, name in pages.items():
        at._page_hash = page_hash
        at.run()
        assert not at.exception, (name, [e.value[:300] for e in at.exception])
        seen = [t for e in at.main if (t := getattr(e.proto, "body", "")) and "umiya-startup-metrics" not in t]
        assert sum("pg-legal" in t for t in seen) == 1, name
        assert "pg-legal" in seen[-1], (name, seen[-1][:200])


def test_a_page_that_cannot_be_shown_has_it_too():
    """Each st.stop() in app.py's body, reached when no price or rank could be loaded, comes after the disclaimer."""
    def called(node):
        return ast.unparse(node.value.func) if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) else ""

    stops = 0
    for node in ast.walk(ast.parse(APP.read_text(encoding="utf-8"))):
        for body in (getattr(node, "body", None), getattr(node, "orelse", None)):
            names = [called(n) for n in body] if isinstance(body, list) else []
            if "st.stop" in names:
                stops += 1
                assert "kit.disclaimer" in names[:names.index("st.stop")], ast.unparse(body)[:200]
    assert stops == 2


def test_it_says_what_the_owner_asked_for():
    text = f"{page_kit.DISCLAIMER_LEAD} {page_kit.DISCLAIMER}"
    for words in ("Not investment advice", "personal website", "not registered with SEBI", "test of a rule-based (quant) strategy",
                  "do not use them to buy, sell or hold", "past returns do not promise future ones"):
        assert words in text, words
    # SEBI, 8 May 2026: "engaged solely in education" means no prices of the last 30 days; the pages show the last close's.
    assert "education" not in text.lower()
    assert "education" not in (APP.parent / "README.md").read_text(encoding="utf-8").lower()
