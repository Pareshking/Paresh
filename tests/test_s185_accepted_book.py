"""S185, 1 January 2027: the freeze refuses a book that moved since the freeze before formed it, unless it is the one
book the owner accepted for that record and month. December's Ultra Nano and Combined moved with one close (SHUKRAMED)."""
import json

import pandas as pd
import pytest

from src.engine import freeze_bundle, parity_audit
from tests.test_s185_phase2_pins import _clean, bench, formed, frame  # noqa: F401 - the fixtures of the gate's own tests

DECEMBER = json.loads(parity_audit.ACCEPTED_DRIFT_PATH.read_text(encoding="utf-8"))["systems"]


@pytest.fixture
def moved(formed, monkeypatch, tmp_path):  # noqa: F811
    """Today's run with one weight of its new book half a point higher, and a way to accept a book."""
    today, _then, data = formed
    tb = today["tradebook"].copy()
    row = tb.index[(pd.to_datetime(tb["Period Start"]) == "2024-07-31") & tb["Action"].str.contains("BUY|HOLD")][0]
    tb.loc[row, "Weight %"] += 0.5
    run = dict(today, tradebook=tb)
    book = freeze_bundle.held_books(run)["2024-08"]

    def accept(names=book, system="750", month="2024-08", **more):
        entry = {"book": names, "reason": "one close was not known then", "decided": "the owner's words"} | more
        path = tmp_path / "accepted.json"
        path.write_text(json.dumps({"systems": {system: {"books": {month: entry}}}}), encoding="utf-8")
        monkeypatch.setattr(parity_audit, "ACCEPTED_DRIFT_PATH", path)
        return _clean(run, data)
    return accept, book, tb.loc[row, "Symbol"], today, data


def test_the_accepted_book_passes_and_the_log_says_why(moved, capsys):
    accept, *_ = moved
    assert accept() is None
    out = capsys.readouterr().out
    assert "the 2024-08 book moved since 2024-07's freeze formed it (" in out
    assert "it is the book accepted (the owner's words): one close was not known then" in out


def test_any_other_move_is_refused_as_before(moved):
    accept, book, name, *_ = moved
    other = next(k for k in book if k != name)
    near, far = freeze_bundle.GATE_WEIGHT_TOL * 0.5, freeze_bundle.GATE_WEIGHT_TOL * 1.5
    assert accept(book | {other: book[other] + near}) is None
    refused = {
        "one other weight": accept(book | {other: book[other] + far}),
        "one other name": accept({("ZZZ" if k == other else k): v for k, v in book.items()}),
        "one name less": accept({k: v for k, v in book.items() if k != other}),
        "another month": accept(month="2024-09"),
        "another record": accept(system="nano"),
        "not decided": accept(decided=""),
        "no reason": accept(reason=""),
    }
    for case, why in refused.items():
        assert why and "the 2024-08 book moved since 2024-07's freeze formed it (" in why, case


def test_a_book_that_did_not_move_needs_no_entry(moved, capsys):
    accept, _book, _name, today, data = moved
    accept()
    capsys.readouterr()
    assert _clean(today, data) is None
    assert "accepted" not in capsys.readouterr().out


@pytest.mark.parametrize("system", ["nano", "combined"])
def test_the_december_entries_are_whole_books(system):
    assert sorted(DECEMBER[system]["books"]) == ["2026-12"]
    entry = DECEMBER[system]["books"]["2026-12"]
    assert len(entry["book"]) == 20 and sum(entry["book"].values()) == pytest.approx(1, abs=1e-9)
    assert "SHUKRAMED" in entry["book"] and "104.97" in entry["reason"]
    # An entry counts from the day the owner's words are in it, and only for its own record.
    assert bool(parity_audit.load_accepted_book(system, "2026-12")) is bool(entry["decided"])
    assert parity_audit.load_accepted_book("750", "2026-12") is None
