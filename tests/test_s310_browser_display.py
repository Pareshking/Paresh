"""S310 F10 (audit 23 Dec 2026, U07-02): the browser fallback works for every call in a process, not only the first.

With no DISPLAY (a GitHub runner) `_playwright` starts Xvfb :99 and sets DISPLAY=:99; closing the browser killed
Xvfb and left DISPLAY set, so the next launch started no Xvfb and Chrome found no X server. `_browser_get` closes
its session before trying the next host, so on a runner the .com attempt, and every later browser call in the same
process (nse_backfill asks once per index and year), failed. Playwright, Chrome and Xvfb are mocked here.
"""

from __future__ import annotations

import sys
import types

from src.core import nse_web


class _Xvfb:
    running: list = []

    def __init__(self, args, **_):
        self.display = args[1]
        _Xvfb.running.append(self)

    def terminate(self):
        _Xvfb.running.remove(self)


def _fake_playwright(monkeypatch, launches: list):
    """A sync_playwright whose Chrome needs a live X server named by DISPLAY, as the real one does."""
    import os

    class Page:
        url = ""

        def goto(self, url, **_):
            self.url = url

        def wait_for_timeout(self, _ms):
            pass

        def evaluate(self, _script, args):
            return 200, '{"ok": true}'

    class Browser:
        def new_context(self, **_):
            return types.SimpleNamespace(new_page=Page)

        def close(self):
            pass

    class Chromium:
        def launch(self, **_):
            shown = os.environ.get("DISPLAY")
            launches.append(shown)
            if not any(x.display == shown for x in _Xvfb.running):
                raise RuntimeError(f"Missing X server or $DISPLAY (DISPLAY={shown!r})")
            return Browser()

    class Playwright:
        chromium = Chromium()

        def start(self):
            return self

        def stop(self):
            pass

    module = types.ModuleType("playwright.sync_api")
    module.sync_playwright = Playwright
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", module)
    import shutil
    import subprocess
    import time

    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/Xvfb" if name == "Xvfb" else None)
    monkeypatch.setattr(subprocess, "Popen", _Xvfb)
    monkeypatch.setattr(time, "sleep", lambda _s: None)


def test_two_fallback_fetches_in_one_process_each_start_their_own_display(monkeypatch):
    monkeypatch.delenv("DISPLAY", raising=False)
    _Xvfb.running.clear()
    launches: list = []
    _fake_playwright(monkeypatch, launches)
    for _ in range(2):
        got = nse_web._browser_get("/api/x", page="/p", params=None, timeout=5)
        assert got is not None and got[0].status_code == 200
        assert "DISPLAY" not in nse_web.os.environ and _Xvfb.running == []   # closed: no display, no Xvfb
    assert launches == [":99", ":99"]


def test_a_display_the_process_already_had_is_left_alone(monkeypatch):
    monkeypatch.setenv("DISPLAY", ":0")
    _Xvfb.running.clear()
    _Xvfb.running.append(types.SimpleNamespace(display=":0"))         # the desktop's own X server
    launches: list = []
    _fake_playwright(monkeypatch, launches)
    assert nse_web._browser_get("/api/x", page="/p", params=None, timeout=5) is not None
    assert nse_web.os.environ["DISPLAY"] == ":0" and launches == [":0"]
    _Xvfb.running.clear()
