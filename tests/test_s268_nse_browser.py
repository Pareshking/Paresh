"""S268 (owner, 4 Dec 2026: "find ways which looks like real visit"): when NSE refuses a plain request on both
hosts, src/core/nse_web asks again with Chrome's TLS fingerprint (curl_cffi), then from inside the page in a headed
Chrome. Every test passes fakes for both: no network and no browser start here."""
from __future__ import annotations

import json

import pytest

from src.core import nse_web


class Resp:
    def __init__(self, code, body=b"[]"):
        self.status_code, self.content = code, body


def _factory(answers):
    class S:
        def __init__(self):
            self.headers = {}

        def get(self, url, params=None, timeout=None):
            return Resp(answers.get(url, 404))
    return S


class FakePage:
    def __init__(self, status=200, body='[{"category": "DII"}]'):
        self.url, self.status, self.body, self.visits, self.fetched = "about:blank", status, body, [], []

    def goto(self, url, **kw):
        self.url = url
        self.visits.append(url)

    def wait_for_timeout(self, ms):
        pass

    def evaluate(self, script, args):
        self.fetched.append(args[0])
        return [self.status, self.body]


def _launcher(page, opened=None):
    def launch():
        if opened is not None:
            opened.append(1)
        return page, lambda: None
    return launch


def NO_CURL():
    raise ImportError("No module named 'curl_cffi'")


REFUSED_EVERYWHERE = {f"{h}{p}": 403 for h in nse_web.WWW_HOSTS for p in ("/p", "/api/x")}


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv("NSE_BROWSER_FALLBACK", "1")


def test_a_refusal_on_both_hosts_is_asked_again_from_the_page(on):
    page, opened = FakePage(), []
    r, base = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(page, opened), impersonate=NO_CURL)
    assert r.status_code == 200 and r.json() == [{"category": "DII"}] and base == "https://www.nseindia.in"
    assert page.visits == ["https://www.nseindia.in/p"]                 # the page first: its scripts and cookies
    assert page.fetched == ["https://www.nseindia.in/api/x"]            # then the API, by the page itself


def test_a_plain_answer_never_starts_a_browser(on):
    opened = []
    r, base = nse_web.get("/api/x", page="/p", factory=_factory(
        {"https://www.nseindia.in/p": 200, "https://www.nseindia.in/api/x": 200}), launcher=_launcher(FakePage(), opened), impersonate=NO_CURL)
    assert r.status_code == 200 and opened == []


def test_a_missing_page_is_not_a_refusal_and_starts_no_browser(on):
    opened = []
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory({}), launcher=_launcher(FakePage(), opened), impersonate=NO_CURL)
    assert r.status_code == 404 and opened == []


def test_the_switch_turns_it_off(monkeypatch):
    monkeypatch.setenv("NSE_BROWSER_FALLBACK", "0")
    opened = []
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(FakePage(), opened), impersonate=NO_CURL)
    assert r.status_code == 403 and opened == []


def test_a_browser_refused_too_leaves_the_plain_refusal_for_the_caller(on):
    r, base = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE),
                          launcher=_launcher(FakePage(status=403, body="Access Denied")), impersonate=NO_CURL)
    assert r.status_code == 403 and base == "https://www.nseindia.com"


def test_a_block_page_the_browser_got_with_status_200_is_not_data(on):
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE),
                       launcher=_launcher(FakePage(status=200, body="<html>Access Denied</html>")), impersonate=NO_CURL)
    assert r.status_code == 403


def test_no_playwright_leaves_the_plain_refusal_for_the_caller(on):
    def launch():
        raise ImportError("No module named 'playwright'")
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=launch, impersonate=NO_CURL)
    assert r.status_code == 403


def test_a_browser_that_will_not_start_does_not_stop_the_caller(on):
    def launch():
        raise RuntimeError("Executable doesn't exist")
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=launch, impersonate=NO_CURL)
    assert r.status_code == 403


def test_params_are_encoded_into_the_page_fetch(on):
    page = FakePage(body=json.dumps({"ok": 1}))
    r, _ = nse_web.get("/api/x", page="/p", params={"type": "trading", "d": "04-12-2026"},
                       factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(page), impersonate=NO_CURL)
    assert page.fetched == ["https://www.nseindia.in/api/x?type=trading&d=04-12-2026"] and r.json() == {"ok": 1}


def test_a_session_opens_in_the_browser_when_every_page_is_refused(on):
    page = FakePage(body='{"a": 1}')
    s, base = nse_web.session_for("/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(page), impersonate=NO_CURL)
    assert base == "https://www.nseindia.in" and s.nse_base == base
    assert s.get(base + "/api/x", params={"k": "v"}, timeout=60).json() == {"a": 1}   # the calendar's own call shape
    assert page.fetched == ["https://www.nseindia.in/api/x?k=v"]


def test_a_session_stays_plain_when_a_page_answers(on):
    opened = []
    s, base = nse_web.session_for("/p", factory=_factory({"https://www.nseindia.in/p": 200}),
                                  launcher=_launcher(FakePage(), opened), impersonate=NO_CURL)
    assert not isinstance(s, nse_web.BrowserSession) and opened == []


def test_a_session_does_not_go_to_a_browser_on_a_network_error(on):
    import requests
    boom = requests.ConnectionError("down")
    opened = []

    class S:
        def __init__(self):
            self.headers = {}

        def get(self, url, **k):
            raise boom
    s, _ = nse_web.session_for("/p", factory=S, launcher=_launcher(FakePage(), opened), impersonate=NO_CURL)
    assert opened == [] and isinstance(s, S)


# ── the curl_cffi way, first ─────────────────────────────────────────────────────────────────────────────────

def _curl(answers, seen=None):
    """A curl_cffi stand-in: answers {url: (status, body)}; the response has content and json() as a real one."""
    class R:
        def __init__(self, status, body):
            self.status_code, self.content, self.text = status, body.encode(), body

        def json(self):
            return json.loads(self.text)

    class S:
        def __init__(self):
            self.headers = {}

        def get(self, url, params=None, timeout=None):
            if seen is not None:
                seen.append(url)
            status, body = answers.get(url, (404, ""))
            return R(status, body)
    return S


def test_chrome_fingerprinted_answer_comes_before_any_browser(on):
    opened, seen = [], []
    r, base = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(FakePage(), opened),
                          impersonate=_curl({"https://www.nseindia.in/p": (200, "<html>"),
                                             "https://www.nseindia.in/api/x": (200, '[{"a": 1}]')}, seen))
    assert r.json() == [{"a": 1}] and base == "https://www.nseindia.in" and opened == []
    assert seen == ["https://www.nseindia.in/p", "https://www.nseindia.in/api/x"]


def test_a_refused_curl_answer_goes_on_to_the_browser(on):
    page, opened = FakePage(), []
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(page, opened),
                       impersonate=_curl({f"{h}{p}": (403, "Access Denied") for h in nse_web.WWW_HOSTS for p in ("/p", "/api/x")}))
    assert r.status_code == 200 and opened == [1]


def test_a_block_page_curl_got_with_status_200_is_not_data(on):
    r, _ = nse_web.get("/api/x", page="/p", factory=_factory(REFUSED_EVERYWHERE),
                       launcher=_launcher(FakePage(status=403, body="no")),
                       impersonate=_curl({f"{h}{p}": (200, "<html>blocked</html>") for h in nse_web.WWW_HOSTS for p in ("/p", "/api/x")}))
    assert r.status_code == 403


def test_a_session_opens_through_curl_when_every_page_is_refused(on):
    opened = []
    s, base = nse_web.session_for("/p", factory=_factory(REFUSED_EVERYWHERE), launcher=_launcher(FakePage(), opened),
                                  impersonate=_curl({"https://www.nseindia.in/p": (200, "<html>")}))
    assert base == "https://www.nseindia.in" and not isinstance(s, nse_web.BrowserSession) and opened == []


def test_no_headless_browser_is_ever_launched():
    import inspect
    src = inspect.getsource(nse_web)
    assert "headless=False" in src and "headless=True" not in src and 'channel="chrome"' in src


# ── S309 (L7): the page's answer is read as the callers read a requests.Response ──────────────────────────────────

def test_the_page_answer_passes_raise_for_status_and_a_refusal_raises_httperror():
    import requests

    ok = nse_web.PageResponse(200, '[{"category": "DII"}]', "https://www.nseindia.in/api/x")
    assert ok.ok and ok.reason == "OK"
    ok.raise_for_status()                                                  # AttributeError before S309
    bad = nse_web.PageResponse(403, "Access Denied", "https://www.nseindia.in/api/x")
    assert not bad.ok
    with pytest.raises(requests.HTTPError) as err:
        bad.raise_for_status()
    assert err.value.response is bad and "403 Client Error" in str(err.value)


def test_the_fallbacks_success_reaches_every_caller_that_checks_status(on, monkeypatch):
    """collect_fii_dii, sync_nse_holidays and nse_backfill each call r.raise_for_status() then r.json(): the first
    success of the browser fallback raised AttributeError in all three."""
    from scripts import collect_fii_dii, sync_nse_holidays

    real = nse_web.get

    def via_browser(api_path, page=None, **kw):
        body = {"FO": [{"tradingDate": "26-Jan-2027"}]} if "holiday" in api_path else [{"category": "DII"}]
        launcher = _launcher(FakePage(body=json.dumps(body)))
        refused = {f"{h}{p}": 403 for h in nse_web.WWW_HOSTS for p in (page, api_path)}     # each caller's own paths
        return real(api_path, page=page, params=kw.get("params"), factory=_factory(refused),
                    launcher=launcher, impersonate=NO_CURL)

    monkeypatch.setattr(nse_web, "get", via_browser)
    assert collect_fii_dii.fetch() == [{"category": "DII"}]
    assert sync_nse_holidays.fetch() == {"FO": [{"tradingDate": "26-Jan-2027"}]}
    r, _ = via_browser("/api/historical/indicesHistory", page="/p")
    assert isinstance(r, nse_web.PageResponse)
    r.raise_for_status()
    assert r.json() == [{"category": "DII"}]
