"""S264 C09-004: Portfolio says where the record's prices come from in one wording, read from the ledger, with no
vendor named (PAGE_DESIGN rule 7; owner, 2 Dec 2026: "No vendor"). Before, the trade history said "Prices are NSE’s
closes, so each trade can be checked against NSE’s own files" while every ledger is `screener_primary`, and the
provenance box beside it named Screener.in."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.ui.views import portfolio_page as pp

ROOT = Path(__file__).resolve().parents[1]
LEDGERS = sorted((ROOT / "data").glob("track_record*.json"))
VENDORS = ("Screener", "screener", "TradingView", "Yahoo", "yfinance")


@pytest.mark.parametrize("path", LEDGERS, ids=lambda p: p.name)
def test_every_committed_ledgers_basis_has_one_wording_with_no_vendor(path):
    ledger = json.loads(path.read_text(encoding="utf-8"))
    words = pp.price_basis(ledger)
    assert words, f"{path.name}: price_basis {ledger.get('price_basis')!r} has no wording on the page"
    note = pp.history_note(ledger)
    assert note.endswith(f"Prices are {words}.")
    assert not any(v in words or v in note for v in VENDORS)
    assert "NSE’s closes, so each trade" not in note


def test_the_wording_the_owner_approved():
    words = pp.price_basis({"price_basis": "screener_primary"})
    assert words == "the closes the live ranking uses, with NSE’s published close where those have none"


def test_a_basis_with_no_wording_says_nothing_rather_than_guess():
    assert pp.price_basis({"price_basis": "something_new"}) == "" and pp.price_basis(None) == ""
    assert pp.history_note({}) == pp.HISTORY_NOTE and "Prices are" not in pp.HISTORY_NOTE


def test_the_provenance_box_and_the_history_read_the_same_function():
    src = (ROOT / "src" / "ui" / "views" / "portfolio_page.py").read_text(encoding="utf-8")
    box = src[src.index("def provenance_parts("):src.index("\n\n\n", src.index("def provenance_parts("))]
    assert "price_basis(p.ledger)" in box and "Screener" not in box
    assert '"note": history_note(p.ledger)' in src and '"note": HISTORY_NOTE' not in src
