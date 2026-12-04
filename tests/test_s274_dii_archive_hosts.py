"""S274: NSE's DII workbook is asked of each archive host in turn, and only a real .xls is read.

From 4 Dec 2026 nsearchives.nseindia.com answers the category-wise turnover workbooks with HTTP 200 and an 18,590-byte
"This site is not accessible in your region" page. The old check ("200 and over 10,000 bytes") passed it, pandas was
handed HTML, and the FII/DII job's DII step stopped with a traceback (run 47435844242); data/nse_dii.csv had no day
after 30 Nov. nsearchives.nseindia.in and archives.nseindia.com serve the same file.
"""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("collect_nse_dii_s274", ROOT / "scripts" / "collect_nse_dii.py")
cd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cd)

WORKBOOK = cd.XLS + b"\x00" * 60_000
REGION = b"\n<!DOCTYPE html><title>Service Temporarily Unavailable</title>This site is not accessible in your region" \
         + b" " * 18_000
NOT_POSTED = b"<!DOCTYPE html>404" + b" " * 3_400


class _Resp:
    def __init__(self, status: int, body: bytes):
        self.status_code, self.content = status, body


def _hosts(monkeypatch, answers: dict[str, object]) -> list[str]:
    """requests.get answers per host; an exception instance is raised. Returns the hosts asked, in order."""
    asked = []

    def get(url, headers=None, timeout=None):
        host = next(h for h in cd.HOSTS if url.startswith(h))
        asked.append(host)
        a = answers[host]
        if isinstance(a, Exception):
            raise a
        return _Resp(*a)

    monkeypatch.setattr(requests, "get", get)
    return asked


IN, ARCH, COM = cd.HOSTS


def test_the_url_names_the_session_day_month_and_two_digit_year():
    assert cd.URL.format(host=IN, d=date(2026, 12, 1)).endswith("/archives/equities/cat/cat_turnover_011226.xls")


def test_the_region_page_is_passed_over_for_the_next_host(monkeypatch, capsys):
    asked = _hosts(monkeypatch, {IN: (200, REGION), ARCH: (200, WORKBOOK), COM: (200, REGION)})
    assert cd._get(date(2026, 12, 1)) == WORKBOOK
    assert asked == [IN, ARCH]
    assert f"answered by {ARCH}" in capsys.readouterr().out


def test_the_first_host_is_asked_first_and_alone_when_it_serves(monkeypatch):
    asked = _hosts(monkeypatch, {IN: (200, WORKBOOK), ARCH: (200, WORKBOOK), COM: (200, REGION)})
    assert cd._get(date(2026, 12, 1)) == WORKBOOK
    assert asked == [IN]


def test_a_404_is_a_session_not_yet_posted(monkeypatch):
    _hosts(monkeypatch, {IN: (404, NOT_POSTED), ARCH: (200, WORKBOOK), COM: (200, REGION)})
    assert cd._get(date(2026, 12, 4)) is None


def test_a_big_html_page_is_not_a_workbook(monkeypatch):
    """The old test let any 200 over 10,000 bytes through; a page without the region words is passed over too."""
    _hosts(monkeypatch, {IN: (200, b"<html>" + b"x" * 20_000), ARCH: (503, b"busy"), COM: (200, REGION)})
    with pytest.raises(cd.Unreachable) as e:
        cd._get(date(2026, 12, 1))
    msg = str(e.value)
    assert "01 Dec 2026" in msg and "not a workbook" in msg and "HTTP 503" in msg and "not accessible in your region" in msg


def test_no_answer_from_one_host_is_passed_over(monkeypatch):
    _hosts(monkeypatch, {IN: requests.ConnectionError("reset"), ARCH: (200, WORKBOOK), COM: (200, REGION)})
    assert cd._get(date(2026, 12, 1)) == WORKBOOK


def test_every_host_refusing_fails_the_run_loudly(monkeypatch, tmp_path, capsys):
    """Not "No new session published": the job turns red and its failure alert fires; nothing is written."""
    out = tmp_path / "nse_dii.csv"
    out.write_text("kind,period,buy,sell,net,scope\n", encoding="utf-8")
    monkeypatch.setattr(cd, "OUT", out)
    monkeypatch.setattr(cd.time, "sleep", lambda s: None)
    _hosts(monkeypatch, {IN: (200, REGION), ARCH: requests.Timeout("slow"), COM: (200, REGION)})
    assert cd.main() == 1
    assert "::error::NSE DII: no archive host serves the workbook" in capsys.readouterr().out
    assert out.read_text(encoding="utf-8") == "kind,period,buy,sell,net,scope\n"
