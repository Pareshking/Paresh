"""NSE's website and API host, with the old one as a fallback (owner, 18 Nov 2026).

NSE moved its site from www.nseindia.com to www.nseindia.in. Checked that day:
`https://www.nseindia.com/api/marketStatus` answers 301 to the same path on
.in, and our jobs kept working because requests follows the redirect. A script
that still sends `Referer`/`Origin: https://www.nseindia.com` may be refused
once NSE enforces the new origin, so every call here goes to .in first, with
the Referer and Origin of the host it is talking to, and falls back to .com
only when .in does not answer with data.

The archive files (nsearchives.nseindia.com, archives.nseindia.com) are still asked for on .com first:
`archive_get` asks nsearchives.nseindia.in only when that host does not serve the file (measured 24 Dec 2026: the
same bytes on both for the bhavcopies, index files, equity lists, F&O lots and a circular; archives.nseindia.in
did not answer).

Two more ways after a refusal (S268, owner, 4 Dec 2026: "find ways which looks like real visit", "explore one more
such options"). From 3 Dec 16:54 UTC NSE's website answered GitHub's runners HTTP 403. When both hosts refuse a plain
request, the call is made again (1) with curl_cffi, which sends Chrome's TLS and HTTP/2 fingerprint, then (2) from
inside the page in a headed Google Chrome on a virtual display (Xvfb), the way NSE's own pages call it. A headless
browser is NOT used: on a GitHub runner (probe, #791, 4 Dec 15:14 UTC) Playwright's headless Chromium and Chrome's
new headless mode were both reset by NSE with net::ERR_HTTP2_PROTOCOL_ERROR on every page, while plain requests,
curl_cffi and headed Chrome were answered. Each is tried only after a refusal (401, 403, 429), never first. They need
`curl_cffi`, `playwright`, Google Chrome and `Xvfb`; where one is missing the refusal comes back as before.
`NSE_BROWSER_FALLBACK=0` turns both off. The block had lifted by 15:14 UTC (plain passed on that runner), so which of
the two passes a block is not known; the log lines "answered by <base> through curl_cffi" and "... in the browser" say.
"""
from __future__ import annotations

import atexit
import io
import json
import os
import zipfile
from urllib.parse import urlencode

import requests

from src.core.http_headers import BROWSER_UA as UA

WWW_HOSTS = ("https://www.nseindia.in", "https://www.nseindia.com")
REFUSED = (401, 403, 429)


ARCHIVE_COM_HOSTS = ("https://nsearchives.nseindia.com", "https://archives.nseindia.com")
ARCHIVE_IN_HOST = "https://nsearchives.nseindia.in"


def archive_urls(url: str) -> list[str]:
    """The addresses to ask for an archive file: `url` itself, then the same path on .in. Any other host: `url` only."""
    for host in ARCHIVE_COM_HOSTS:
        if url.startswith(host + "/"):
            return [url, ARCHIVE_IN_HOST + url[len(host):]]
    return [url]


def is_zip(body: bytes) -> bool:
    return zipfile.is_zipfile(io.BytesIO(body))


def has_header(column: bytes):
    """A test for a CSV by a column name near its start."""
    return lambda body: column in body[:300]


def not_a_page(body: bytes) -> bool:
    """For a CSV with no fixed heading: not empty and not a web page ("This site is not accessible in your region")."""
    return bool(body) and not body.lstrip().startswith(b"<")


def archive_get(url: str, get, is_file, **kwargs):
    """The first of `archive_urls(url)` that answers 200 with a body `is_file` accepts; `get(address, **kwargs)`
    makes each request.

    When neither does, the first address's answer stands: its response, or its `requests.RequestException`. So a day
    is "no file" (a holiday, or not published yet) only when .com itself says 404. A refusal there with a 404 on .in
    stays a refusal and is asked again: `nse_collect` records a closed day for good.
    """
    first = error = None
    for i, address in enumerate(archive_urls(url)):
        try:
            r = get(address, **kwargs)
        except requests.RequestException as exc:
            if not i:
                error = exc
            continue
        if r.status_code == 200 and is_file(r.content):
            if i:
                print(f"NSE archive: answered by {address}", flush=True)
            return r
        if not i:
            first = r
    if error is not None:
        raise error
    return first


def headers(base: str, page: str, accept: str = "application/json") -> dict[str, str]:
    """A browser's headers for an API call made from `page` on `base`."""
    return {"User-Agent": UA, "Accept": accept, "Referer": base + page, "Origin": base}


def browser_fallback_on() -> bool:
    return os.environ.get("NSE_BROWSER_FALLBACK", "1") != "0"


class PageResponse:
    """What a page's own fetch answered, shaped like the parts of requests.Response the callers read.

    `ok`, `reason` and `raise_for_status` too (S309, L7): collect_fii_dii, sync_nse_holidays and nse_backfill call
    `raise_for_status()`, so the fallback's first success raised AttributeError in each, the day NSE refused the
    plain requests (as on 3-4 Dec): that day's FII/DII figures, which NSE keeps only until the next, and NSE's 2027
    holiday list (S137) were lost to it."""

    def __init__(self, status_code: int, text: str, url: str = ""):
        self.status_code, self.text, self.url = status_code, text, url
        self.content = text.encode("utf-8")
        self.headers: dict[str, str] = {}
        self.reason = "OK" if 200 <= status_code < 400 else f"HTTP {status_code}"

    @property
    def ok(self) -> bool:
        return self.status_code < 400

    def raise_for_status(self) -> None:
        """As requests.Response does: an HTTPError for a 4xx or 5xx answer, with this response attached."""
        if not self.ok:
            import requests

            kind = "Client" if self.status_code < 500 else "Server"
            raise requests.HTTPError(f"{self.status_code} {kind} Error for url: {self.url}", response=self)

    def json(self):
        return json.loads(self.text)


class BrowserSession:
    """One headless Chromium on one NSE page; `get` is the page's own fetch (same origin, its cookies).

    `launcher` is a test seam: a callable returning (page, close) in place of Playwright.
    """

    SCRIPT = ("async ([u, h]) => { const r = await fetch(u, {credentials: 'same-origin', headers: h}); "
              "return [r.status, await r.text()]; }")

    def __init__(self, base: str, page: str, *, launcher=None, timeout: int = 60):
        self.base, self.page_path, self.timeout = base, page, timeout
        self.nse_base = base
        self._launcher = launcher or self._playwright
        self._page = self._close = None

    @staticmethod
    def _playwright():
        """Headed Google Chrome; a virtual display is started when there is none (a runner has no screen)."""
        import shutil
        import subprocess
        import time

        from playwright.sync_api import sync_playwright   # imported here: not installed on most runners

        xvfb = None
        if not os.environ.get("DISPLAY"):
            exe = shutil.which("Xvfb")
            if exe is None:
                raise RuntimeError("no display and no Xvfb")
            xvfb = subprocess.Popen([exe, ":99", "-screen", "0", "1366x768x24"],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.environ["DISPLAY"] = ":99"
            time.sleep(1.5)
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=False, channel="chrome",
                                     args=["--no-sandbox", "--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(locale="en-IN", timezone_id="Asia/Kolkata", viewport={"width": 1366, "height": 768})
        page = ctx.new_page()

        def close():
            try:
                browser.close()
            finally:
                pw.stop()
                if xvfb is not None:
                    xvfb.terminate()
                    # The display this call started is gone, so is the variable that names it: left set, the
                    # next launch in this process started no Xvfb and Chrome found no X server (S310 F10).
                    if os.environ.get("DISPLAY") == ":99":
                        del os.environ["DISPLAY"]
        return page, close

    def open(self, path: str | None = None):
        path = path or self.page_path
        if self._page is None:
            self._page, self._close = self._launcher()
            atexit.register(self.close)
        self._page.goto(self.base + path, wait_until="domcontentloaded", timeout=self.timeout * 1000)
        self._page.wait_for_timeout(2500)   # the page's scripts set their cookies

    def get(self, url: str, params: dict | None = None, timeout=None, headers=None):
        if self._page is None or not self._page.url.startswith(self.base):
            self.open()
        if not url.startswith("http"):
            url = self.base + url
        if params:
            url += ("&" if "?" in url else "?") + urlencode(params)
        status, text = self._page.evaluate(self.SCRIPT, [url, {"Accept": "application/json, text/plain, */*",
                                                               **(headers or {})}])
        return PageResponse(int(status), text, url)

    def close(self):
        close, self._page, self._close = self._close, None, None
        if close:
            try:
                close()
            except Exception:   # noqa: BLE001 -- shutting down
                pass


def _curl_session():
    from curl_cffi import requests as cr   # imported here: not installed on most runners

    return cr.Session(impersonate="chrome")


def _impersonated_get(api_path, *, page, params, timeout, factory=None):
    """(response, base) when either host answers the Chrome-fingerprinted call with 200 and JSON, else None."""
    factory = factory or _curl_session
    for base in WWW_HOSTS:
        try:
            s = factory()
            s.headers.update(headers(base, page))
            s.get(base + page, timeout=30)
            r = s.get(base + api_path, params=params, timeout=timeout)
        except ImportError as exc:
            print(f"NSE {api_path}: curl_cffi is not installed ({exc})", flush=True)
            return None
        except Exception as exc:   # noqa: BLE001 -- a network error: the next host, then the next way
            print(f"NSE {api_path}: curl_cffi could not ask {base} ({type(exc).__name__}: {str(exc)[:120]})", flush=True)
            continue
        if r.status_code == 200 and r.content and _is_json(r.content):
            print(f"NSE {api_path}: answered by {base} through curl_cffi", flush=True)
            return r, base
        print(f"NSE {api_path}: {base} answered curl_cffi HTTP {r.status_code}", flush=True)
    return None


def _browser_get(api_path, *, page, params, timeout, launcher=None):
    """(PageResponse, base) when the page's own fetch is answered 200 with a body by either host, else None."""
    for base in WWW_HOSTS:
        s = BrowserSession(base, page, launcher=launcher, timeout=timeout)
        try:
            r = s.get(api_path, params=params)
        except Exception as exc:   # noqa: BLE001 -- no playwright or Chromium, a timeout: the plain refusal stands
            print(f"NSE {api_path}: the browser could not ask {base} ({type(exc).__name__}: {str(exc)[:120]})", flush=True)
            s.close()
            if isinstance(exc, ImportError):
                return None
            continue
        s.close()
        if r.status_code == 200 and r.content and _is_json(r.content):
            print(f"NSE {api_path}: answered by {base} in the browser", flush=True)
            return r, base
        print(f"NSE {api_path}: {base} answered the browser HTTP {r.status_code}", flush=True)
    return None


def session_for(page: str, *, factory=requests.Session, timeout: int = 30, launcher=None,
                impersonate=None) -> tuple[requests.Session, str]:
    """(session with the page's cookies, base) for the first host whose page answers.

    When no page answers, the session for the first host: NSE's API has also
    answered without the page's cookies, so the call itself decides.
    """
    first, refused = None, True
    for base in WWW_HOSTS:
        s = factory()
        s.headers.update(headers(base, page))
        first = first or (s, base)
        try:
            code = s.get(base + page, timeout=timeout).status_code
            if code < 400:
                print(f"NSE {page}: session on {base}", flush=True)
                return s, base
            refused = refused and code in REFUSED
        except requests.RequestException:
            refused = False
            continue
    if refused and browser_fallback_on():
        try:
            c = (impersonate or _curl_session)()
            c.headers.update(headers(WWW_HOSTS[0], page))
            if c.get(WWW_HOSTS[0] + page, timeout=timeout).status_code < 400:
                print(f"NSE {page}: session through curl_cffi on {WWW_HOSTS[0]}", flush=True)
                return c, WWW_HOSTS[0]
        except Exception as exc:   # noqa: BLE001 -- not installed, or refused too: the browser is next
            print(f"NSE {page}: curl_cffi could not open it ({type(exc).__name__}: {str(exc)[:120]})", flush=True)
        b = BrowserSession(WWW_HOSTS[0], page, launcher=launcher, timeout=timeout)
        try:
            b.open()   # the page loads, or the call raises
            print(f"NSE {page}: session in the browser on {WWW_HOSTS[0]}", flush=True)
            return b, WWW_HOSTS[0]
        except Exception as exc:   # noqa: BLE001 -- no playwright or Chromium: the plain session stands
            print(f"NSE {page}: the browser could not open it ({type(exc).__name__}: {str(exc)[:120]})", flush=True)
            b.close()
    return first


def _is_json(body: bytes) -> bool:
    try:
        json.loads(body)
    except ValueError:
        return False
    return True


def get(api_path: str, *, page: str, params: dict | None = None, factory=requests.Session,
        timeout: int = 60, launcher=None, impersonate=None) -> tuple[requests.Response, str]:
    """(response, base): the first host that answers `api_path` with HTTP 200 and a JSON body.

    Each host gets its own session, its page visited first for the cookies. A page that fails is
    not the end of that host: NSE's API has answered without the page's cookies, so the call is
    still made. When no host answers with data, the last host's response is returned for the
    caller's own status handling; when none answered at all, the last error is raised.

    S264 C01-025: a page that timed out skipped its host's API call, and a 200 carrying a block
    page's HTML was returned as data, so the caller's `r.json()` failed with .com never asked.
    """
    last_resp, last_exc = None, None
    for base in WWW_HOSTS:
        s = factory()
        s.headers.update(headers(base, page))
        page_failed = None
        try:
            s.get(base + page, timeout=30)
        except requests.RequestException as exc:
            page_failed = exc
        try:
            r = s.get(base + api_path, params=params, timeout=timeout)
        except requests.RequestException as exc:
            last_exc = exc
            continue
        if r.status_code == 200 and r.content and _is_json(r.content):
            print(f"NSE {api_path}: answered by {base}", flush=True)
            return r, base
        if page_failed is not None:
            # Neither the page nor the call gave anything: the host was not reached.
            print(f"NSE {api_path}: {base} page failed ({type(page_failed).__name__}) and the call "
                  f"answered HTTP {r.status_code} without data; trying the next host", flush=True)
            last_exc = page_failed
            continue
        what = "without JSON" if r.status_code == 200 else f"HTTP {r.status_code}"
        print(f"NSE {api_path}: {base} answered {what}; trying the next host", flush=True)
        last_resp = (r, base)
    if last_resp is not None:
        if last_resp[0].status_code in REFUSED and browser_fallback_on():
            got = (_impersonated_get(api_path, page=page, params=params, timeout=timeout, factory=impersonate)
                   or _browser_get(api_path, page=page, params=params, timeout=timeout, launcher=launcher))
            if got is not None:
                return got
        return last_resp
    raise last_exc
