"""NSE's archive files: the .com host asked today first, nsearchives.nseindia.in when it does not serve the file."""
from __future__ import annotations

import io
import urllib.error
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import requests

from scripts import check_index_anchor, collect_nse_indices, collect_nse_total_market, fetch_nse_bhavcopy
from scripts import sync_fo_symbols, sync_nse_holidays, sync_nse_reference
from src.core import nse_web
from src.loaders import mcap_loader, nse_bundle

IN = "https://nsearchives.nseindia.in/"
REGION = b"<html><body>This site is not accessible in your region</body></html>"


def _zip(name: str, body: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, body)
    return buf.getvalue()


class _Resp:
    def __init__(self, status: int, content: bytes = b""):
        self.status_code, self.content = status, content

    @property
    def text(self):
        return self.content.decode("utf-8", "replace")

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code}")


class _Hosts:
    """A fake session: `com` for the address used before, `in_` for .in; a response or an exception to raise."""

    def __init__(self, com, in_=None):
        self.com, self.in_, self.urls = com, in_, []

    def get(self, url, **kwargs):
        self.urls.append(url)
        answer = self.in_ if url.startswith(IN) else self.com
        if isinstance(answer, Exception):
            raise answer
        return answer


BAD_FIRST = [_Resp(403), requests.Timeout("slow"), _Resp(200, REGION), _Resp(503)]


def test_the_in_address_is_the_same_path_and_only_for_nse_archives():
    for host in ("https://archives.nseindia.com", "https://nsearchives.nseindia.com"):
        assert nse_web.archive_urls(host + "/content/a.csv") == [host + "/content/a.csv", IN + "content/a.csv"]
    other = "https://www.niftyindices.com/IndexConstituent/ind_nifty50list.csv"
    assert nse_web.archive_urls(other) == [other]


# Each downloader as (call with a fake session, the file it wants, what it returns for that file).
BUNDLE_DAY = date(2026, 12, 23)
CSV = _zip("a.csv", "A,B\n1,2\n")


def _mcap(s, mp):
    mp.setattr(mcap_loader.requests, "get", s.get)
    return mcap_loader._fetch_mcap_from_pr_zip(BUNDLE_DAY)


def _indices(s, mp):
    def urlopen(req, timeout):
        r = s.get(req.full_url)
        if r.status_code != 200:
            raise urllib.error.HTTPError(req.full_url, r.status_code, "no", {}, None)
        return io.BytesIO(r.content)

    mp.setattr(collect_nse_indices.urllib.request, "urlopen", urlopen)
    mp.setattr(collect_nse_indices.time, "sleep", lambda s: None)
    return collect_nse_indices._fetch(pd.Timestamp(BUNDLE_DAY))


def _circular(s, mp):
    import subprocess

    mp.setattr(requests, "get", s.get)
    mp.setattr(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, Path(cmd[2]).read_text(), ""))
    return sync_nse_holidays.fetch_circular("CMTR78111")


INDEX_CSV = b"Index Name,Index Date,Closing Index Value\nNifty Total Market,23-12-2026,1\n"
CASES = {
    "bundle": (lambda s, mp: nse_bundle.fetch_bundle(BUNDLE_DAY, session=s), CSV, {"a.csv": b"A,B\n1,2\n"}),
    "full bhavcopy": (lambda s, mp: nse_bundle.fetch_full_bhavcopy(BUNDLE_DAY, session=s), CSV, b"A,B\n1,2\n"),
    "old full bhavcopy": (lambda s, mp: nse_bundle.fetch_full_bhavcopy(date(2020, 6, 15), session=s), CSV,
                          b"A,B\n1,2\n"),
    "market caps": (_mcap, _zip("mcap23122026.csv", "Symbol,Series,Market Cap\nTCS,EQ,5\n"), {"TCS": 5}),
    "old bhavcopy": (lambda s, mp: fetch_nse_bhavcopy.fetch(date(2020, 6, 15), s), CSV, b"A,B\n1,2\n"),
    "index closes": (_indices, INDEX_CSV, INDEX_CSV),
    "circular": (_circular, b"%PDF-1.7 text", "%PDF-1.7 text"),
}


@pytest.mark.parametrize("name", CASES)
def test_one_request_when_the_first_host_serves_the_file(name, monkeypatch):
    call, body, want = CASES[name]
    s = _Hosts(_Resp(200, body))
    assert call(s, monkeypatch) == want
    assert len(s.urls) == 1 and ".nseindia.com/" in s.urls[0]


@pytest.mark.parametrize("name", CASES)
@pytest.mark.parametrize("bad", BAD_FIRST, ids=["403", "timeout", "region page", "503"])
def test_in_is_asked_when_the_first_host_does_not_serve_the_file(name, bad, monkeypatch):
    call, body, want = CASES[name]
    s = _Hosts(bad, _Resp(200, body))
    assert call(s, monkeypatch) == want
    assert len(s.urls) == 2 and s.urls[1] == IN + s.urls[0].split(".nseindia.com/")[1]


@pytest.mark.parametrize("name, none", [("bundle", None), ("full bhavcopy", None), ("market caps", {}),
                                        ("old bhavcopy", None), ("index closes", None)])
def test_a_404_is_still_a_day_with_no_file(name, none, monkeypatch):
    s = _Hosts(_Resp(404), _Resp(404))
    assert CASES[name][0](s, monkeypatch) == none
    assert len(s.urls) == 2


@pytest.mark.parametrize("name", ["bundle", "full bhavcopy", "market caps", "old bhavcopy", "index closes"])
def test_a_refusal_with_a_404_on_in_stays_a_refusal(name, monkeypatch):
    """`nse_collect` records a day with no bundle as closed for good, so .in's word alone must not make one."""
    with pytest.raises((nse_bundle.NSEBlocked, mcap_loader._NSEBlocked, PermissionError, RuntimeError)):
        CASES[name][0](_Hosts(_Resp(403), _Resp(404)), monkeypatch)


def test_a_404_from_the_first_host_is_not_made_a_failure_by_the_second():
    for second in (_Resp(403), requests.ConnectionError("down"), _Resp(200, REGION)):
        s = _Hosts(_Resp(404), second)
        assert nse_bundle.fetch_bundle_status(BUNDLE_DAY, session=s) == (None, "none")
        assert len(s.urls) == 2


def test_when_neither_serves_it_the_first_hosts_answer_stands(monkeypatch):
    with pytest.raises(nse_bundle.NSEBlocked):
        nse_bundle.fetch_bundle(BUNDLE_DAY, session=_Hosts(_Resp(403), requests.Timeout("slow")))
    with pytest.raises(requests.Timeout):
        nse_bundle.fetch_bundle(BUNDLE_DAY, session=_Hosts(requests.Timeout("slow"), _Resp(403)))
    assert nse_bundle.fetch_bundle_status(BUNDLE_DAY, session=_Hosts(_Resp(200, REGION), _Resp(403))) == (None, "bad zip")
    with pytest.raises(nse_bundle.NSEBlocked):
        nse_bundle.fetch_full_bhavcopy(BUNDLE_DAY, session=_Hosts(_Resp(403), _Resp(403)))
    with pytest.raises(mcap_loader._NSEBlocked):
        _mcap(_Hosts(_Resp(403), _Resp(403)), monkeypatch)
    with pytest.raises(PermissionError, match="HTTP 403"):
        fetch_nse_bhavcopy.fetch(date(2020, 6, 15), _Hosts(_Resp(403), _Resp(403)))
    with pytest.raises(RuntimeError, match="NSE did not answer"):
        _indices(_Hosts(_Resp(403), _Resp(403)), monkeypatch)
    with pytest.raises(requests.HTTPError, match="403"):
        _circular(_Hosts(_Resp(403), _Resp(403)), monkeypatch)


# The equity lists and the constituent lists: retried as before, each try asking .in only after the first host fails.
RETRIED = {
    "reference": (lambda s: sync_nse_reference._get(sync_nse_reference.FEEDS["equity_l.csv"], session=s),
                  b"SYMBOL,NAME OF COMPANY\nTCS,Tata\n", sync_nse_reference.SyncError, 5),
    "anchor": (lambda s: check_index_anchor.fetch(check_index_anchor.HOSTS["nsearchives"] + "ind_nifty500list.csv",
                                                  session=s),
               b"Company Name,Industry,Symbol\nTata,IT,TCS\n", check_index_anchor.AnchorError, 4),
}


@pytest.mark.parametrize("name", RETRIED)
def test_retried_downloads(name, monkeypatch):
    call, body, error, tries = RETRIED[name]
    monkeypatch.setattr(sync_nse_reference.time, "sleep", lambda s: None)
    s = _Hosts(_Resp(200, body))
    assert call(s) == body and len(s.urls) == 1
    for bad in BAD_FIRST:
        s = _Hosts(bad, _Resp(200, body))
        assert call(s) == body and len(s.urls) == 2
    s = _Hosts(_Resp(403), _Resp(403))
    with pytest.raises(error, match="HTTP 403"):
        call(s)
    assert len(s.urls) == 2 * tries


def test_a_url_outside_the_nse_archives_is_asked_once_a_try():
    s = _Hosts(_Resp(200, b"anything"))
    assert check_index_anchor.fetch(check_index_anchor.HOSTS["niftyindices"] + "x.csv", session=s) == b"anything"
    assert len(s.urls) == 1


FO = ("UNDERLYING,SYMBOL\n" + "".join(f"Company {i},SYM{i}\n" for i in range(150))).encode()


@pytest.mark.parametrize("first, requests_made", [(_Resp(200, FO), 1), (_Resp(403), 2), (_Resp(200, REGION), 2),
                                                  (requests.Timeout("slow"), 2)])
def test_fo_symbols(first, requests_made, monkeypatch, tmp_path):
    s = _Hosts(first, _Resp(200, FO))
    monkeypatch.setattr(sync_fo_symbols.requests, "get", s.get)
    monkeypatch.setattr(sync_fo_symbols, "OUT", tmp_path / "fo.json")
    assert sync_fo_symbols.main() == 0
    assert len(s.urls) == requests_made
    assert sync_fo_symbols.URL in (tmp_path / "fo.json").read_text()   # the source written is unchanged


def test_fo_symbols_kept_when_both_refuse(monkeypatch, tmp_path):
    s = _Hosts(_Resp(403), _Resp(403))
    monkeypatch.setattr(sync_fo_symbols.requests, "get", s.get)
    monkeypatch.setattr(sync_fo_symbols.time, "sleep", lambda s: None)
    monkeypatch.setattr(sync_fo_symbols, "OUT", tmp_path / "fo.json")
    assert sync_fo_symbols.main() == 0 and not (tmp_path / "fo.json").exists()
    assert len(s.urls) == 6


@pytest.mark.parametrize("com, in_, requests_made, status", [
    ("file", None, 1, 0), ("403", "file", 2, 0), ("region", "file", 2, 0), ("timeout", "file", 2, 0),
    ("404", "404", 2, 0), ("403", "403", 2, 0), ("timeout", "timeout", 2, 2)])
def test_total_market(com, in_, requests_made, status, monkeypatch, tmp_path):
    m = collect_nse_total_market
    good = _Resp(200, INDEX_CSV + b"Nifty 50,23-12-2026,1\n" * 100)
    answers = {"file": good, "403": _Resp(403), "404": _Resp(404), "region": _Resp(200, REGION + b" " * 2000),
               "timeout": requests.Timeout("slow"), None: None}
    s = _Hosts(answers[com], answers[in_])
    monkeypatch.setattr(requests, "get", s.get)
    monkeypatch.setattr(m.time, "sleep", lambda s: None)
    monkeypatch.setattr(m, "OUT", tmp_path / "tm.csv")
    monkeypatch.setattr(m, "sessions_to_try", lambda *a: [pd.Timestamp(BUNDLE_DAY)])
    monkeypatch.setattr(m, "check", lambda frame: [])
    assert m.main([]) == status
    assert len(s.urls) == requests_made
    assert (tmp_path / "tm.csv").exists() == ("file" in (com, in_))
