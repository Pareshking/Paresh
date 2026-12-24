"""S311 (audit U15-04): the real app.py draws the pages with a model book on them, at the turn of the year.

The Dashboard, Actions and Portfolio change on 30 Dec (the signal), 31 Dec (the fill) and 1 Jan (the new month), and
no pytest run had a book: conftest.offline_market_data's symbols are in no index list. Synthetic prices, so this says
nothing of a figure; it says the pages draw, with the book in them, on those three nights.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
NO_BOOK = "No model book yet"


def _text(at) -> str:
    """Everything on the page, components' HTML included (AppTest's own lists leave st.html and iframes out)."""
    return "\n".join(str(e.proto) for e in at.main if getattr(e, "proto", None) is not None)


@pytest.mark.parametrize("end", ["2026-12-30", "2026-12-31", "2027-01-01"])
def test_the_book_pages_draw_with_a_book_on_the_nights_of_the_turn(offline_book_market, end):
    from src.engine.model_record import record_run
    from src.loaders import price_loader, price_source

    market = offline_book_market(end)
    at = AppTest.from_file(APP, default_timeout=180).run()
    pages = {info.get("url_pathname"): h for h, info in at._registered_pages.items()}
    assert not at.exception, ("dashboard", [e.value[:600] for e in at.exception])
    seen = {"dashboard": _text(at)}
    for page in ("actions", "portfolio"):
        at._page_hash = pages[page]
        at.run()
        assert not at.exception, (page, [e.value[:600] for e in at.exception])
        seen[page] = _text(at)

    closes = price_source.from_screener(market["store"]).close
    record = record_run(closes, price_loader.fetch_benchmark_history(), "750")
    book = record["live_book"]["Symbol"].tolist()
    # The January book is signalled on 30 Dec and filled at the 31 Dec close.
    assert str(record["live_meta"]["fill_date"].date()) == ("2026-12-01" if end == "2026-12-30" else "2026-12-31")
    assert len(book) >= 5, book
    for page, text in seen.items():
        assert NO_BOOK not in text, page
        missing = [s for s in book if s not in text]
        # The Dashboard shows part of the book; Actions and Portfolio all of it.
        assert missing == [] if page != "dashboard" else len(missing) < len(book), (page, missing)
