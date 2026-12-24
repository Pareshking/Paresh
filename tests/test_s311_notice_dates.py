"""S311, audit U06-06: a notice's effective date is its own, not the first one its text quotes."""
from __future__ import annotations

import hashlib
from datetime import date

from scripts import nifty1000_notices as nn

# ind_prs03122026.pdf as pdftotext -layout reads it, its first paragraphs and the start of its table.
HEG = """PRESS RELEASE
Mumbai, December 03, 2026
       Exclusion of HEG Ltd. (formerly known as HEG Graphite Ltd.) from
                                  Nifty indices
     NSE Indices Limited vide its press release dated September 03, 2026 had announced inclusion of HEG
     Ltd. (formerly known as HEG Graphite Ltd.) with a dummy symbol "DUMMYHEG" on account of
     demerger of company's Graphite business from HEG Advanced Materials Ltd.'s (formerly known as
     HEG Ltd.) in various indices effective from September 07, 2026 (close of September 04, 2026). After
     the demerger, HEG Ltd. (HEGRAPHITE) was listed on November 27, 2026 at the National Stock
     Exchange of India Ltd. (NSE).
     Sub-Committee (Equity) of NSE Indices Ltd. has decided to exclude HEGRAPHITE from various
     indices as listed hereunder effective from December 07, 2026 (close of December 04, 2026).
       Sr. No.                           Index Name
          1      Nifty 500
"""
TITLE = "Exclusion of HEG Ltd. (formerly known as HEG Graphite Ltd.) w.e.f. December 07, 2026"


def test_an_earlier_notices_date_in_the_text_is_not_this_ones():
    assert nn.read(HEG, TITLE)["effective"] == "2026-12-07"
    assert nn.read(HEG)["effective"] == "2026-12-07"                      # without a title: not before it was issued


def test_the_title_decides_between_two_later_dates_only_when_the_text_names_its_date():
    text = HEG.replace("September 07, 2026", "December 31, 2026").replace("effective from December 07", "effective from January 05")
    text = text.replace("January 05, 2026", "January 05, 2027")
    assert nn.effective(text, "Exclusion of HEG Ltd. w.e.f. January 05, 2027") == date(2027, 1, 5)
    assert nn.effective(HEG, "Exclusion of HEG Ltd. w.e.f. November 07, 2026") == date(2026, 12, 7)     # a mistyped title


def test_no_date_in_the_text_takes_the_titles_and_none_stays_none():
    # ind_prs07122026.pdf: "the following index shall mature on December 31,2026".
    assert nn.effective("Mumbai, December 07, 2026\nshall mature on December 31,2026",
                        "Maturity of Nifty Fixed Income indices w.e.f. December 31, 2026") == date(2026, 12, 31)
    assert nn.read("Mumbai, November 12, 2026\nNSE Indices launches Nifty 1000")["effective"] is None
    # A text that names past dates only keeps the first of them, as before.
    assert nn.effective("Mumbai, December 03, 2026\nindices effective from September 07, 2026") == date(2026, 9, 7)


def test_the_recorded_ledger_is_read_again_with_each_notices_title(monkeypatch):
    monkeypatch.setattr(nn, "_text", lambda pdf: HEG)
    pdf = b"%PDF"
    ledger = {"parser": 2, "notices": [{"issued": "2026-12-03", "notice": "ind_prs03122026.pdf", "title": TITLE,
                                        "url": nn.PDF.format("ind_prs03122026.pdf"), "effective": "2026-09-07",
                                        "sha256": hashlib.sha256(pdf).hexdigest(), "mentions": False,
                                        "included": [], "excluded": []}]}

    class Session:
        def get(self, url, **_kw):
            return type("R", (), {"status_code": 200, "content": pdf})()
    assert nn.PARSER >= 3 and nn.reread(ledger, Session()) == 1
    assert ledger["notices"][0]["effective"] == "2026-12-07" and ledger["parser"] == nn.PARSER
