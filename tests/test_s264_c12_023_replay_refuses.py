"""C12-023, the stronger test (not committed: scripts/replay_frozen_month.py is a freeze-run script).

A replay whose ledger row names no freeze_revision, or whose month has no stored book in
data/record_books.json, must not report a clean pass: check 2 and check 4 then test nothing.
"""
import hashlib

from tests.test_freeze_bundle import _load_script, frozen  # noqa: F401  (the fixture)


def _ledger(bundle, revision):
    s, b = bundle["strategy"], bundle["benchmark"]
    row = {"strategy": round(s, 6), "benchmark": round(b, 6), "alpha": round(s - b, 6)}
    if revision is not None:
        row["freeze_revision"] = revision
    return {"months": {bundle["month"]: row}}


def _book(bundle):
    from src.engine import freeze_bundle as fb
    return {"750": {bundle["month"]: {"book": fb.read(bundle["data"])["meta"]["book"]}}}


def test_a_ledger_row_without_a_freeze_revision_is_not_a_pass(frozen):  # noqa: F811
    mod = _load_script("replay_frozen_month")
    failures = mod.check(frozen["data"], ledger=_ledger(frozen, None), books=_book(frozen))
    assert any("freeze_revision" in f for f in failures), failures


def test_a_month_without_a_stored_book_is_not_a_pass(frozen):  # noqa: F811
    mod = _load_script("replay_frozen_month")
    revision = hashlib.sha256(frozen["data"]).hexdigest()
    failures = mod.check(frozen["data"], ledger=_ledger(frozen, revision), books={})
    assert any("stored book" in f for f in failures), failures


def test_the_complete_case_still_passes(frozen):  # noqa: F811
    mod = _load_script("replay_frozen_month")
    revision = hashlib.sha256(frozen["data"]).hexdigest()
    assert mod.check(frozen["data"], ledger=_ledger(frozen, revision), books=_book(frozen)) == []
