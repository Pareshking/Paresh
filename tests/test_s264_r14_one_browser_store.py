"""S264 C06-017 / C07-016: the watchlist and the holdings share one localStorage bridge.

The JS component, the write/expect/seen handshake and `save` were copied between src/ui/watchlist_store.py
and src/ui/holdings_store.py, had drifted (only the watchlist could merge a ?wl= link), and both hid every
component failure. src/ui/browser_store.BrowserStore is the one copy; a failure in a served app is logged
once a session.
"""
from __future__ import annotations

import ast
import logging
from pathlib import Path

import pytest

from src.ui import browser_store, holdings_store, watchlist_store

ROOT = Path(__file__).resolve().parents[1]


class _State(dict):
    def __getattr__(self, k):
        return self[k]


@pytest.fixture
def session(monkeypatch):
    ss = _State()
    monkeypatch.setattr(browser_store.st, "session_state", ss)
    monkeypatch.setattr(browser_store.st, "query_params", {})
    return ss


def test_only_browser_store_mounts_a_bridge_or_runs_the_handshake():
    for rel in ("src/ui/watchlist_store.py", "src/ui/holdings_store.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(text)
        defs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert "_bridge" not in defs, f"{rel} keeps its own bridge"
        for copy in ("components.v2.component(", "window.localStorage", "_EXPECT", "except Exception"):
            assert copy not in text, f"{rel} keeps its own copy of the bridge: {copy}"
    assert isinstance(watchlist_store._STORE, browser_store.BrowserStore)
    assert isinstance(holdings_store._STORE, browser_store.BrowserStore)
    # The keys the pages and the browser already hold are kept.
    assert (watchlist_store._STORE.storage_key, watchlist_store._STORE.text_key) == ("mt_watchlist_v1", "wl_text")
    assert (holdings_store._STORE.storage_key, holdings_store._STORE.text_key) == ("mt_holdings_v1", "hl_text")
    # The widget keys too: page.css hides `.st-key-wl_store`, the class Streamlit gives the bridge mounted as "wl_store".
    assert (watchlist_store._STORE.widget_key, holdings_store._STORE.widget_key) == ("wl_store", "hl_store")
    assert (watchlist_store._STORE.pending_key, holdings_store._STORE.seen_key) == ("_wl_write", "_hl_seen")
    assert holdings_store._STORE.js == browser_store._JS % repr("mt_holdings_v1")


def test_the_holdings_handshake_ignores_a_stale_report_as_the_watchlist_does(session, monkeypatch):
    reports = iter(["OLD@1", "OLD@1", "NEW@2"])
    monkeypatch.setattr(holdings_store._STORE, "bridge",
                        lambda: (lambda **k: type("R", (), {"stored": next(reports)})()))
    session["_hl_seen"] = "OLD@1"
    holdings_store.save([("NEW", 2.0)])
    assert session["_hl_write"] == "NEW@2"
    for _ in range(3):
        holdings_store.sync()
        assert holdings_store.items() == [("NEW", 2.0)]
    assert "_hl_expect" not in session and session["_hl_seen"] == "NEW@2"


def test_a_report_is_cleaned_by_each_lists_own_rule(session, monkeypatch):
    monkeypatch.setattr(holdings_store._STORE, "bridge",
                        lambda: (lambda **k: type("R", (), {"stored": "hfcl 126.5, QUESS@340; TCS"})()))
    holdings_store.sync()
    assert session["hl_text"] == "HFCL@126.5,QUESS@340,TCS"
    sent = {}
    monkeypatch.setattr(watchlist_store._STORE, "bridge",
                        lambda: (lambda **k: sent.update(k["data"]) or type("R", (), {"stored": "abb; tcs abb"})()))
    watchlist_store.sync()
    assert session["wl_text"] == "ABB,TCS" and sent["merge"] == ""


def _failing(**_k):
    raise RuntimeError("components.v2 changed")


def test_a_bridge_failure_in_a_served_app_is_logged_once_a_session(session, monkeypatch, caplog):
    monkeypatch.setattr(holdings_store._STORE, "bridge", lambda: _failing)
    monkeypatch.setattr(browser_store.st.runtime, "exists", lambda: True)
    with caplog.at_level(logging.WARNING, logger="src.ui.browser_store"):
        holdings_store.save([("ABB", 10.0)])
        holdings_store.sync()
        holdings_store.sync()
    warned = [r for r in caplog.records if "holdings_store" in r.getMessage()]
    assert len(warned) == 1 and "RuntimeError" in warned[0].getMessage()
    assert holdings_store.items() == [("ABB", 10.0)]            # the session copy is still the list


def test_no_browser_in_tests_or_bare_mode_stays_quiet(session, monkeypatch, caplog):
    monkeypatch.setattr(watchlist_store._STORE, "bridge", lambda: _failing)
    monkeypatch.setattr(browser_store.st.runtime, "exists", lambda: False)
    with caplog.at_level(logging.WARNING, logger="src.ui.browser_store"):
        watchlist_store.save(["abb"])
        watchlist_store.sync()
    assert not caplog.records and watchlist_store.symbols() == ["ABB"]
