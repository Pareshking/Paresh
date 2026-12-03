"""S264 C10-014: the page bench says it opens each page of the menu, but its typed list missed the Screener page,
and its idle wait needed to see state "running", so a page whose run ended before the first read waited the full
timeout and recorded NaN."""

import math

from scripts import audit_page_bench as bench


def test_the_bench_opens_every_page_of_the_menu():
    assert bench.PAGES[0] == ""
    assert "screener" in bench.PAGES
    assert bench.PAGES[-1] == "?stock=RELIANCE"
    assert len(bench.PAGES) == len(set(bench.PAGES))


def test_a_url_path_that_is_not_a_literal_is_not_a_menu_page(tmp_path):
    app = tmp_path / "app.py"
    app.write_text('import streamlit as st\n'
                   'st.Page(a, title="Home", default=True)\n'
                   'st.Page(b, title="B", url_path="b")\n'
                   'st.Page(go, title=t, url_path=path)\n', encoding="utf-8")
    assert bench.menu_pages(app) == ["", "b"]


class _QuietPage:
    """A page whose run was over before the first read: it reads notRunning from the start."""

    def wait_for_selector(self, *_a, **_k):
        return None

    def get_attribute(self, *_a):
        return "notRunning"


def test_a_run_over_before_the_first_read_still_settles(monkeypatch):
    import time

    monkeypatch.setattr(bench, "SETTLE_S", 0.2)
    monkeypatch.setattr(bench, "PAGE_TIMEOUT_S", 3)
    seconds = bench._wait_idle(_QuietPage(), time.perf_counter())
    assert not math.isnan(seconds)
    assert seconds < 1
