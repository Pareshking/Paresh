"""Portfolio's "Sectors, each rebalance" reads the labels each book was capped under (S226 with S198 (e)).

From the January 2027 book Nano Cap's cap reads NSE's sector (model_record.record_cap); the books before it keep the
labels they were struck with. The page and the 750's kept file (scripts/update_track_record._keep_exposure) used
today's record labels for every book, so from January the heat table would have named sectors the cap never read.
"""
from __future__ import annotations

import ast
import inspect
import textwrap

import pandas as pd
import pytest

from src.engine import book_exposure as bx
from src.engine import model_record as mr
from src.engine.extra_universe import SYSTEM_750, SYSTEM_NANO

OLD = {"A": "Finance", "B": "Finance", "C": "Pharma"}
NSE = {"A": "Financial Services", "B": "Capital Goods", "C": "Healthcare"}


def _tradebook():
    """The December 2026 book (signal 30 Nov, fill 1 Dec) and the January 2027 book (signal 30 Dec, fill 31 Dec)."""
    rows = []
    for period, lines in {"01 Dec 2026 → 31 Dec 2026": [("A", "🟢 BUY (Entry)"), ("B", "🟢 BUY (Entry)")],
                          "31 Dec 2026 → 29 Jan 2027": [("A", "⚪ HOLD (Retained)"), ("C", "🟢 BUY (Entry)"),
                                                        ("B", "🔴 SELL (Exit)")]}.items():
        for s, a in lines:
            rows.append({"Period": period, "Action": a, "Symbol": s, "Weight %": 0.0 if "SELL" in a else 50.0})
    return pd.DataFrame(rows)


SESSIONS = pd.bdate_range("2026-11-02", "2027-01-29")


def _industry(frame, day):
    f = frame[(frame["kind"] == "industry") & (frame["date"] == pd.Timestamp(day))]
    return dict(zip(f["name"], f["weight"]))


@pytest.fixture
def labels(monkeypatch):
    monkeypatch.setattr(mr, "record_sector_map", lambda syms, system=None: {s: OLD[s] for s in syms})
    monkeypatch.setattr(mr, "record_sector_history", lambda syms, system=None, now=None: {})
    from src.loaders import nse_classification
    monkeypatch.setattr(nse_classification, "sector_map", lambda: dict(NSE))


def test_a_book_reads_the_labels_its_signal_capped_under():
    before = {"2026-12-01": dict(OLD)}
    assert bx.cap_labels(NSE, before, "2026-11-30") == OLD
    assert bx.cap_labels(NSE, before, "2026-12-30") == NSE
    # The earliest change after the signal answers, over today's map (backtester._cap_map's rule).
    two = {"2026-10-15": {"A": "Banks"}, "2026-12-01": dict(OLD)}
    assert bx.cap_labels(NSE, two, "2026-10-01") == {**NSE, "A": "Banks"}
    assert bx.cap_labels(NSE, two, "2026-10-15") == OLD
    assert bx.cap_labels({}, before, "2026-11-30") == {}
    assert bx.cap_labels(NSE, {}, "2026-11-30") == NSE


def test_the_signal_is_the_session_before_the_fill():
    assert bx.signal_of("2026-12-01", SESSIONS) == pd.Timestamp("2026-11-30")
    assert bx.signal_of("2026-12-07", SESSIONS) == pd.Timestamp("2026-12-04")          # Monday's fill: Friday
    holiday = SESSIONS.drop(pd.Timestamp("2026-12-04"))
    assert bx.signal_of("2026-12-07", holiday) == pd.Timestamp("2026-12-03")           # a closed Friday skipped
    assert bx.signal_of("2026-12-07") == pd.Timestamp("2026-12-04")                    # no sessions: the weekday
    assert bx.signal_of("2026-11-02", SESSIONS) == pd.Timestamp("2026-10-30")


def test_nanos_january_book_reads_nses_sector_and_december_keeps_its_labels(labels):
    tb = _tradebook()
    now, before = mr.record_cap(["A", "B", "C"], SYSTEM_NANO)
    f = bx.exposure(tb, now, {}, before=before, sessions=SESSIONS)
    assert _industry(f, "2026-12-01") == {"Finance": 100.0}
    assert _industry(f, "2026-12-31") == {"Financial Services": 50.0, "Healthcare": 50.0}
    # Without the history (the page before S226) the December book read NSE's sector it was never capped under.
    assert _industry(bx.exposure(tb, now, {}), "2026-12-01") == {"Financial Services": 50.0, "Capital Goods": 50.0}


def test_the_750_reads_as_before(labels):
    tb = _tradebook()
    now, before = mr.record_cap(["A", "B", "C"], SYSTEM_750)
    assert before == {}
    assert bx.exposure(tb, now, {}, before=before, sessions=SESSIONS).equals(bx.exposure(tb, now, {}))


def _calls(func, name):
    tree = ast.parse(textwrap.dedent(inspect.getsource(func)))
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith(name)]


def test_portfolio_and_the_kept_file_pass_the_caps_maps():
    from scripts import update_track_record as utr
    from src.ui.views import portfolio_page

    (page,) = _calls(portfolio_page.gather, "bx.exposure")
    assert {k.arg for k in page.keywords} >= {"before", "sessions"}
    assert _calls(portfolio_page.gather, "record_cap")
    (kept,) = _calls(utr._keep_exposure, "bx.exposure")
    assert [ast.unparse(a) for a in kept.args[:2]] == ["tradebook", "sector_map"]
    assert {ast.unparse(k.value) for k in kept.keywords} == {"sector_before", "sessions"}
    (call,) = _calls(utr.main, "_keep_exposure")
    assert [ast.unparse(a) for a in call.args] == ['result.get(\'tradebook\')', "sector_map", "sector_before",
                                                   "adj_close.index"]


def test_the_note_names_the_switch_for_nano_only():
    from src.ui.views.portfolio_page import exposure_note

    assert "January 2027" in exposure_note(SYSTEM_NANO)
    assert "January 2027" not in exposure_note(SYSTEM_750) and "January 2027" not in exposure_note("1000")
