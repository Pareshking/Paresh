"""BSE's API is asked the way its own page asks it (S335)."""
import pytest

from scripts import bse_api
from src.core.http_headers import BSE_API


class _Session:
    def __init__(self, status, body):
        self.status_code, self.content, self.asked = status, body, []

    def get(self, url, params, timeout):
        self.asked.append((url, params))
        return self


def test_the_headers_bse_checks_are_sent():
    assert BSE_API["Origin"] == "https://www.bseindia.com" and BSE_API["Referer"].startswith("https://www.bseindia.com")
    assert BSE_API["Sec-Fetch-Site"] == "same-site"
    assert "Chrome/140" not in BSE_API["User-Agent"]     # refused on 27 Dec 2026; 153 was answered


def test_prices_are_asked_from_the_first_day_and_checked():
    s = _Session(200, b"Date,Open Price\n")
    assert bse_api.fetch(s, "prices", pause=(0, 0), code="500004").startswith(b"Date")
    assert s.asked[0][1]["FDates"] == "01/01/1990" and s.asked[0][1]["Scode"] == "500004"
    with pytest.raises(SystemExit):
        bse_api.fetch(_Session(200, b"<html>"), "prices", pause=(0, 0), code="500004")


def test_a_refusal_ends_the_run():
    s = _Session(403, b"")
    with pytest.raises(SystemExit):
        bse_api.fetch(s, "reports", pause=(0, 0), code="500004")
    assert len(s.asked) == 1


def test_every_change_of_name_is_one_call():
    s = _Session(200, b'{"Table":[]}')
    bse_api.fetch(s, "names", pause=(0, 0))
    assert s.asked[0][0].endswith("GetNameChanges_ng/w")
