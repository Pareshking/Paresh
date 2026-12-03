"""Portfolio QA checks the record's start against the track record's inception, not a literal year (S264 C11-037).

It read `"2022" in body`, which failed a correct page showing any 2022 (a year in a note, a 4-digit figure) and passed a
pre-inception month dated otherwise, and `"+42.4%" in body`, which would have failed a real +42.4%. It now reads
the inception from data/track_record.json: the header's "Since <date>" and the Calendar returns grid's first year.
"""
import importlib.util
import json
import sys
import types
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "src/ui/views/portfolio_page.py").read_text(encoding="utf-8")


@pytest.fixture
def pqa(monkeypatch):
    # The script imports Playwright and its sibling probe at load; neither is needed here.
    sync_api = types.ModuleType("playwright.sync_api")
    sync_api.sync_playwright = None
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("pqa_record_start", ROOT / "scripts/portfolio_production_qa.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.live_data
def test_the_start_is_the_track_records_inception_and_the_pages(pqa):
    from src.engine.extra_universe import SYSTEM_750
    from src.engine.systems import inception
    from src.ui import formats

    stored = json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))["inception"]
    start = pqa.record_start()
    assert start == date(int(stored[:4]), int(stored[5:7]), 1)
    # The page's header and tile write the 750's start with formats.since; the QA must look for the same words.
    assert pd.Period(start, "M") == inception(SYSTEM_750)
    page_says = formats.since(inception(SYSTEM_750).start_time).casefold()
    assert pqa.record_checks(page_says + ", after costs", [start.year], start)["record_start_stated"]


def test_a_correct_page_that_shows_2022_or_42_4_passes(pqa):
    body = "the book is up 42.4% since 1 jan 2026 · since 1 jan 2026, after costs +42.4% · qty 2022 · high of oct 2022"
    checks = pqa.record_checks(body, [2026], date(2026, 1, 1))
    assert checks["record_start_stated"] and checks["calendar_starts_at_inception"]


@pytest.mark.parametrize("body, years", [
    ("since 1 jan 2025, after costs", [2026]),     # the header states a start before the inception
    ("since 1 dec 2025, after costs", [2026]),
    ("since 1 jan 2026, after costs", [2025, 2026]),   # a pre-inception year in the grid
    ("since 1 jan 2026, after costs", [2027]),          # the grid lost the first year
    ("since 1 jan 2026, after costs", []),              # no grid read at all
])
def test_a_record_that_starts_elsewhere_fails(pqa, body, years):
    checks = pqa.record_checks(body, years, date(2026, 1, 1))
    assert not (checks["record_start_stated"] and checks["calendar_starts_at_inception"])


def test_the_grid_years_are_read_without_next_years_row(pqa):
    asked = []

    class Loc:
        def all_inner_texts(self):
            return ["2026 · Dec so far", "2027 · next year"] if ":not(.pf-ghost)" not in asked[-1] else ["2026 · Dec so far"]

    class Frame:
        def locator(self, sel):
            asked.append(sel)
            return Loc()

    assert pqa.calendar_years(Frame()) == [2026]
    # The selector follows the classes the page writes: the grid, a year row, and next year's ghost row.
    assert 'class="dh-tab pf-grid pf-nw"' in PAGE
    assert "<tr class=\"pf-yr\"><th scope=\"rowgroup\" colspan=\"18\">{y}" in PAGE
    assert '<tr class="pf-yr pf-ghost">' in PAGE
