"""Which ways of asking NSE, BSE and NSDL are answered from this machine (S268, owner, 4 Dec 2026: "we must test
using runner to confirm it is working and explore one more such options").

Read-only: public GETs only, no secrets, nothing written to the repository. Run on a GitHub runner by
`.github/workflows/probe_runner_fetch.yml`; the table goes to the log and the job summary.

Four ways, each tried on the same endpoints, 3-5 s apart, at most one request per (endpoint, way), and no
further request to a host by a way once that host refused it:

  plain     python requests, the project's headers, the owning page first for its cookies (today's fetchers)
  tls       curl_cffi impersonating Chrome's TLS and HTTP/2 fingerprint (a refusal by fingerprint, not address)
  headless  Playwright's Chromium (headless shell), the API fetched from inside the owning page (src/core/nse_web, r28)
  headless-chrome  Google Chrome in its new headless mode, the same in-page fetch
  headed    Google Chrome in a virtual display (xvfb), the same in-page fetch (a headless browser is detectable)

Verdicts: data (HTTP 200 and the body parses), reached (404: the host answered, the file is not there),
refused (401/403/429 or a block page), failed (network error or anything else), n/a (the way is not installed).
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.core.http_headers import BROWSER_UA, BSE_REFERER  # noqa: E402

DAY = date.today() - timedelta(days=1)
while DAY.weekday() >= 5:
    DAY -= timedelta(days=1)
YMD, DMY = DAY.strftime("%Y%m%d"), DAY.strftime("%d-%m-%Y")
FROM = (DAY - timedelta(days=30)).strftime("%d-%m-%Y")
IN, COM = "https://www.nseindia.in", "https://www.nseindia.com"

# (name, host, kind, page, url, parse): kind "api" = fetched from inside `page`, "file" = a static file.
ENDPOINTS = [
    ("nse home", "nse", "file", None, f"{IN}/", "html"),
    ("nse fii/dii api", "nse", "api", f"{IN}/reports/fii-dii", f"{IN}/api/fiidiiTradeReact", "json"),
    ("nse holiday api", "nse", "api", f"{IN}/resources/exchange-communication-holidays", f"{IN}/api/holiday-master?type=trading", "json"),
    ("nse corporate actions api", "nse", "api", f"{IN}/companies-listing/corporate-filings-actions",
     f"{IN}/api/corporates-corporateActions?index=equities&from_date={FROM}&to_date={DMY}", "json"),
    ("nse board meetings api", "nse", "api", f"{IN}/companies-listing/corporate-filings-event-calendar",
     f"{IN}/api/event-calendar?index=equities&from_date={DMY}&to_date={DMY}", "json"),
    ("nse .com fii/dii api", "nse", "api", f"{COM}/reports/fii-dii", f"{COM}/api/fiidiiTradeReact", "json"),
    ("nsearchives bhavcopy", "nsearchives", "file", f"{IN}/",
     f"https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{YMD}_F_0000.csv.zip", "zip"),
    ("niftyindices list", "niftyindices", "file", "https://www.niftyindices.com/",
     "https://www.niftyindices.com/IndexConstituent/ind_nifty50list.csv", "csv"),
    ("bse bhavcopy", "bse", "file", BSE_REFERER,
     f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{YMD}_F_0000.CSV", "csv"),
    ("bse api", "bse", "api", "https://www.bseindia.com/",
     "https://api.bseindia.com/BseIndiaAPI/api/ListofScripData/w?Group=&Scripcode=&industry=&segment=Equity&status=Active", "json"),
    ("nsdl fpi", "nsdl", "file", None, "https://www.fpi.nsdl.co.in/web/Reports/Latest.aspx", "html"),
]


def verdict(status: int, body: bytes, parse: str) -> str:
    if status in (401, 403, 429):
        return "refused"
    if status == 404:
        return "reached"
    if status != 200:
        return "failed"
    head = body[:300].lstrip().lower()
    if b"access denied" in head or b"errors.edgesuite" in body[:600].lower() or (parse != "html" and head.startswith(b"<!doctype html")):
        return "refused"
    try:
        if parse == "json":
            json.loads(body)
        elif (parse == "zip" and body[:2] != b"PK") or (parse == "csv" and b"," not in body[:2000]):
            return "refused"
    except ValueError:
        return "refused"
    return "data" if len(body) > 2 else "failed"


def _hdrs(page, url):
    """Referer, and the page's Origin when the API is on another host (api.bseindia.com checks it)."""
    h = {"Referer": page or url, "Accept": "application/json, text/plain, */*"}
    if page and url.split("/")[2] != page.split("/")[2]:
        h["Origin"] = "/".join(page.split("/")[:3])
    return h


def way_plain():
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": BROWSER_UA, "Accept-Language": "en-US,en;q=0.9"})

    def get(kind, page, url):
        if page:
            s.get(page, timeout=30, headers={"Referer": page})
        r = s.get(url, timeout=45, headers=_hdrs(page, url))
        return r.status_code, r.content
    return get, lambda: None


def way_tls():
    from curl_cffi import requests as cr
    s = cr.Session(impersonate="chrome")

    def get(kind, page, url):
        if page:
            s.get(page, timeout=30, headers={"Referer": page})
        r = s.get(url, timeout=45, headers=_hdrs(page, url))
        return r.status_code, r.content
    return get, lambda: None


def _browser(channel, headless):
    def make():
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        kw = {"channel": channel} if channel else {}
        exe = os.environ.get("PROBE_CHROMIUM")
        if exe:
            kw["executable_path"] = exe
        b = pw.chromium.launch(headless=headless, args=["--no-sandbox", "--disable-blink-features=AutomationControlled"], **kw)
        ctx = b.new_context(user_agent=BROWSER_UA if (headless and not channel) else None, locale="en-IN", timezone_id="Asia/Kolkata",
                            viewport={"width": 1366, "height": 768})
        page = ctx.new_page()
        script = ("async ([u]) => { const r = await fetch(u, {credentials: 'same-origin'}); "
                  "const b = new Uint8Array(await r.arrayBuffer()); let s = ''; "
                  "for (let i = 0; i < Math.min(b.length, 400000); i++) s += String.fromCharCode(b[i]); return [r.status, s]; }")

        xhr = ("([u]) => new Promise(res => { const x = new XMLHttpRequest(); x.open('GET', u); x.timeout = 60000; "
               "x.onload = () => res([x.status, x.responseText]); x.onerror = x.ontimeout = () => res([0, '']); x.send(); })")

        def get(kind, pg, url):
            if kind == "api" and pg and url.split("/")[2] != pg.split("/")[2]:   # cross-origin API: a page XHR, as BSE's pages do
                if not page.url.startswith(pg):
                    page.goto(pg, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_timeout(2500)
                st, txt = page.evaluate(xhr, [url])
                return st, txt.encode("utf-8")
            if kind == "api" or pg:
                if not page.url.startswith(pg or url) and pg:
                    page.goto(pg, wait_until="domcontentloaded", timeout=60000)
                    page.wait_for_timeout(2500)
                same = url.split("/")[2] == page.url.split("/")[2] if page.url.startswith("http") else False
                if same:
                    st, txt = page.evaluate(script, [url])
                    return st, txt.encode("latin-1")
            resp = ctx.request.get(url, timeout=45000, headers={"Referer": pg or url})   # cross-origin: the context's own request
            return resp.status, resp.body()

        def close():
            b.close()
            pw.stop()
        return get, close
    return make


WAYS = [("plain", way_plain), ("tls", way_tls), ("headless", _browser(None, True)),
        ("headless-chrome", _browser("chrome", True)), ("headed", _browser("chrome", False))]


def main() -> int:
    only = os.environ.get("PROBE_ONLY")
    table: dict[str, dict[str, str]] = {e[0]: {} for e in ENDPOINTS}
    notes: list[str] = []
    for way, make in WAYS:
        if only and way not in only.split(","):
            continue
        try:
            get, close = make()
        except Exception as exc:   # noqa: BLE001 -- the way is not installed here
            for e in ENDPOINTS:
                table[e[0]][way] = "n/a"
            notes.append(f"{way}: not available ({type(exc).__name__}: {str(exc)[:100]})")
            continue
        refused_hosts: set[str] = set()
        for i, (name, host, kind, page, url, parse) in enumerate(ENDPOINTS):
            if host in refused_hosts:
                table[name][way] = "skipped"
                continue
            time.sleep(random.uniform(3, 5) if i else 0)
            t0 = time.time()
            try:
                status, body = get(kind, page, url)
                v = verdict(status, body, parse)
                table[name][way] = f"{v} {status} {len(body)}B {time.time() - t0:.1f}s"
            except Exception as exc:   # noqa: BLE001
                v = "failed"
                table[name][way] = f"failed {type(exc).__name__}"
                notes.append(f"{way} / {name}: {type(exc).__name__}: {' '.join(str(exc).split())[:160]}")
            if v == "refused":
                refused_hosts.add(host)
            print(f"{way:9s} {name:28s} {table[name][way]}", flush=True)
        try:
            close()
        except Exception:   # noqa: BLE001
            pass
    ways = [w for w, _ in WAYS if not only or w in only.split(",")]
    lines = [f"Probe on {os.environ.get('RUNNER_NAME', 'this machine')} "
             f"{time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}, files for {DAY}", "",
             "| endpoint | " + " | ".join(ways) + " |", "|---|" + "---|" * len(ways)]
    for name in table:
        lines.append(f"| {name} | " + " | ".join(table[name].get(w, "-") for w in ways) + " |")
    lines += ["", *notes]
    out = "\n".join(lines)
    print(out)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        Path(summary).write_text(out + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
