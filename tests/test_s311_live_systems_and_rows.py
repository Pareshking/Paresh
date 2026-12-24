"""S311 (audit of 23 Dec 2026, U13-05): Production QA opens the live site's Ultra Nano Cap and Nifty 1000 book pages."""
from __future__ import annotations

import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import production_qa as qa  # noqa: E402

BASE = "https://x/~/+/"


class _Frame:
    def __init__(self, body, exceptions=0):
        self.body, self.exceptions = body, exceptions

    def locator(self, sel):
        if sel == "body":
            return types.SimpleNamespace(inner_text=lambda timeout=None: self.body)
        return types.SimpleNamespace(count=lambda: self.exceptions if "stException" in sel else 0)


def _read(monkeypatch, frames=None, lands=None, idle=lambda page, t0, timeout_s=None, why=None: 1.0):
    """read_system_pages over fake pages: `frames` by address, `lands` the address a page settles on."""
    opened = []

    def new_page():
        page = types.SimpleNamespace(url="")

        def goto(url, **_):
            opened.append(url)
            page.url = (lands or {}).get(url, url)
            page.asked = url
        page.goto = goto
        return page

    browser = types.SimpleNamespace(
        new_context=lambda **_: types.SimpleNamespace(new_page=new_page, close=lambda: None))
    monkeypatch.setattr(qa, "time_to_idle", idle)
    monkeypatch.setattr(qa, "app_frame", lambda page: (frames or {}).get(page.asked, _Frame("Current book")))
    return qa.read_system_pages(browser, BASE), opened


def test_the_live_site_is_opened_on_ultra_nano_and_the_nifty_1000(monkeypatch):
    out, opened = _read(monkeypatch)
    assert opened == [BASE + p for p in ("?sys=nano", "portfolio?sys=nano", "actions?sys=nano",
                                         "?sys=1000", "portfolio?sys=1000", "actions?sys=1000")]
    assert set(out.values()) == {"ok"} and qa.judge_system_pages(out) == []


def test_the_system_keys_are_the_apps():
    from src.engine.extra_universe import SYSTEM_750, SYSTEMS
    keys = {key for _, key in qa.SYSTEM_PAGES.values()}
    assert keys == set(SYSTEMS) - {SYSTEM_750, "combined"}      # Combined ends with December 2026


def test_an_error_on_a_second_systems_page_fails_the_run_and_names_it(monkeypatch):
    out, _ = _read(monkeypatch, frames={BASE + "portfolio?sys=nano": _Frame("Portfolio\nKeyError: 'X'"),
                                        BASE + "actions?sys=1000": _Frame("Actions", exceptions=1)})
    found = qa.judge_system_pages(out)
    assert [f["detail"].split(":")[0] for f in found] == ["Portfolio, Ultra Nano Cap", "Actions, Nifty 1000"]
    assert {f["kind"] for f in found} == {"APPLICATION"}


def test_a_page_that_falls_back_to_the_750_is_not_a_reading_of_the_system(monkeypatch):
    out, _ = _read(monkeypatch, lands={BASE + "?sys=1000": BASE})
    assert out["Dashboard, Nifty 1000"] == [f"opened another system ({BASE})"]


def test_a_page_not_read_is_said_and_fails_nothing(monkeypatch):
    def slow(page, t0, timeout_s=None, why=None):
        why["reason"] = qa.TIMEOUT
        return None
    out, _ = _read(monkeypatch, idle=slow)
    assert set(out.values()) == {"not read (timeout)"} and qa.judge_system_pages(out) == []


def test_the_pages_stop_at_their_time(monkeypatch):
    monkeypatch.setattr(qa, "SYSTEM_PAGES_S", 0.0)
    out, opened = _read(monkeypatch)
    assert opened == [] and all(v.startswith("not read (the 0 s") for v in out.values())
