"""S310 P5 (audit 23 Dec 2026, §6.1): page-load items in the shell pages; no page's text or figures change.

U11-06: Nano, the 1000 and Combined asked for the 750-only published daily history (~10 MB) and missed it; only the
750 on the default indices asks now (tests/test_daily_history_store.py checks the call).
U11-07: Indices computed its valuation, styles and every-index tables in both of its two calls a run.
U11-08: a reader's own "Indices to rank" took a fifth key in the systems' four-slot shared price frames.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from src.engine import indices_page as ip
from src.loaders import nse_indices as ni

ROOT = Path(__file__).resolve().parents[1]
APP = (ROOT / "app.py").read_text(encoding="utf-8")


def _function(name: str) -> str:
    node = next(n for n in ast.parse(APP).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(APP, node)


def _decorator(name: str) -> str:
    line = APP.splitlines()[APP.splitlines().index(next(x for x in APP.splitlines() if x.startswith(f"def {name}("))) - 1]
    return line


# ── U11-06 and U11-08: the systems' own universe ───────────────────────────────────────────────────────────────────

def test_a_system_on_the_default_indices_is_its_own_universe():
    space = {"SYSTEM_NANO": "nano", "DEFAULT_INDICES": ("NIFTY TOTAL MARKET",)}
    exec(_function("_default_universe"), space)  # noqa: S102
    own = space["_default_universe"]
    assert own("750", ["NIFTY TOTAL MARKET"]) and own("1000", ("NIFTY TOTAL MARKET",))
    assert own("nano", ["NIFTY 50"]), "Nano reads no index list"
    assert not own("750", ["NIFTY 50"]) and not own("combined", ["NIFTY TOTAL MARKET", "NIFTY 50"])
    from src.ui.views.config_view import DEFAULT_INDICES
    assert "from src.ui.views.config_view import DEFAULT_INDICES" in APP
    assert list(DEFAULT_INDICES) == ["NIFTY TOTAL MARKET"]
    assert 'st.session_state["cfg_indices"] = ["NIFTY TOTAL MARKET"]' in APP     # the app's own default agrees


def test_an_own_choice_of_indices_stays_out_of_the_systems_caches():
    resolve = _function("_resolve_price_source")
    assert re.search(r'if own_choice:.*_own_choice_shared\(\s*"prices".*else:.*_resolved_prices_shared\(', resolve, re.S)
    adjust = _function("_adjust_for_corporate_actions")
    assert re.search(r'if own_choice:.*_own_choice_shared\(\s*"adjusted".*else:.*_adjusted_frames_shared\(', adjust, re.S)
    load = _function("load_all_data")
    assert "own_choice = not _default_universe(system, indices)" in load
    assert "_resolve_price_source(symbols, own_choice=own_choice)" in load
    call = load[load.index("_adjust_for_corporate_actions("):]
    assert "own_choice=own_choice," in call[:call.index("_ca_key = ")]
    assert re.search(r'if own_choice:\s*_deep_out, _deep_n, _deep_hash = _own_choice_shared\(\s*"deep"', load)
    # The systems keep their four slots; an own choice has one (its three kinds), so a second choice replaces it.
    for name in ("_resolved_prices_shared", "_adjusted_frames_shared", "_adjusted_deep_shared"):
        assert "max_entries=4" in _decorator(name), name
    assert "max_entries=3" in _decorator("_own_choice_shared")
    # Same work either way: the shared builders call the plain ones the own choice calls.
    assert "return _adjusted_frames(_frames, _events)" in _function("_adjusted_frames_shared")
    assert "return _adjusted_deep(deep_hash, _deep, _events)" in _function("_adjusted_deep_shared")


def test_the_own_choice_cache_builds_once_per_key():
    """`_own_choice_shared` keyed on (kind, key), its builder unhashed: run it under Streamlit's cache_resource."""
    import streamlit as st

    space = {"st": st}
    exec(_decorator("_own_choice_shared") + "\n" + _function("_own_choice_shared"), space)  # noqa: S102
    shared = space["_own_choice_shared"]
    shared.clear()
    calls = []
    assert shared("prices", "k1", lambda: calls.append(1) or "frames") == "frames"
    assert shared("prices", "k1", lambda: calls.append(1) or "other") == "frames"
    assert shared("prices", "k2", lambda: calls.append(1) or "frames 2") == "frames 2"
    assert len(calls) == 2
    shared.clear()


# ── U11-07: Indices computes each table once a run ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def real():
    store = ni.read_compact()
    if store.empty:
        pytest.skip("no committed copy of NSE's index files")
    return ip.frames(store, ni.groups())


def test_the_indices_page_computes_each_table_once_and_draws_the_same(real, monkeypatch):
    from src.ui.views.indices_view import html_of, page_parts

    whole = html_of(page_parts(real, "750"))
    calls: dict[str, int] = {}
    for name in ("valuation", "styles", "every_index"):
        real_fn = getattr(ip, name)

        def counted(f, *a, _n=name, _fn=real_fn, **k):
            calls[_n] = calls.get(_n, 0) + 1
            return _fn(f, *a, **k)

        monkeypatch.setattr(ip, name, counted)
    pre, post = page_parts(real, "750", part="pre"), page_parts(real, "750", part="post")
    assert calls == {"valuation": 1, "styles": 1, "every_index": 1}
    assert html_of(pre + post) == whole
