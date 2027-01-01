"""The headers every fetcher sends: one browser identity, one set per source family (S264 X00-001).

Owner, 2 Dec 2026: "We must use all the tricks including disguise, User Agents etc". So public
sources are sent a current browser's User-Agent and, where a site checks it, the page a reader
would come from as Referer (BSE's files need the BhavCopy page). Going beyond headers (another
network, a CAPTCHA service) is put to the owner first (docs/DATA_CORRECTNESS.md §9).

Before this, 27 places typed their own: Chrome 120, 124, 130 and 140, a bare "Mozilla/5.0",
and "umiya-*" names, so a block on one source could not be told from an old header string.

Kept out on purpose:
- SS (src/loaders/ss_prices.py), whose owner agreed our request rate (8 Nov 2026), is sent our
  own name: it knows us, and a browser disguise toward it would hide who is asking.
- Our own site (scripts/production_qa.py, scripts/cold_start_probe.py), whose two checks send
  one browser User-Agent of their own (scripts/_streamlit_nav.QA_USER_AGENT, Chrome 136), kept
  apart because it was not changed without a run against the site. They do not name themselves,
  and nothing in the app reads the User-Agent.
- www.nseindia.in's API (src/core/nse_web.py) adds the calling page's own Referer and Origin
  to this User-Agent.
"""
from __future__ import annotations

from typing import Final

BROWSER_UA: Final[str] = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/140.0.0.0 Safari/537.36")
ACCEPT_ANY: Final[str] = "*/*"
ACCEPT_HTML: Final[str] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
ACCEPT_LANGUAGE: Final[str] = "en-US,en;q=0.9"


def browser(referer: str | None = None, accept: str = ACCEPT_ANY) -> dict[str, str]:
    """A browser's headers, with `referer` when the site wants to see where the reader came from."""
    out = {"User-Agent": BROWSER_UA, "Accept": accept, "Accept-Language": ACCEPT_LANGUAGE}
    if referer:
        out["Referer"] = referer
    return out


def curl_args(referer: str | None = None) -> list[str]:
    """The same identity for a `curl` call: -A and, with a referer, -e."""
    return ["-A", BROWSER_UA, *(["-e", referer] if referer else [])]


NSE_REFERER: Final[str] = "https://www.nseindia.in/"
BSE_REFERER: Final[str] = "https://www.bseindia.com/markets/MarketInfo/BhavCopy.aspx"
NIFTY_INDICES_REFERER: Final[str] = "https://www.niftyindices.com/"

NSE: Final[dict[str, str]] = browser(NSE_REFERER)                  # nsearchives, archives and www files
NIFTY_INDICES: Final[dict[str, str]] = browser(NIFTY_INDICES_REFERER)
BSE: Final[dict[str, str]] = browser(BSE_REFERER)
# api.bseindia.com refuses a call that does not look like its own page's, and an old browser: with every other
# header the same, Chrome 140 was answered 403 and Chrome 153 was answered 200 (27 Dec 2026). A new 403: raise it.
BSE_API: Final[dict[str, str]] = {**browser("https://www.bseindia.com/", "application/json, text/plain, */*"),
                                  "Origin": "https://www.bseindia.com", "Sec-Fetch-Site": "same-site",
                                  "User-Agent": BROWSER_UA.replace("Chrome/140", "Chrome/153")}
# niftyindices.com's own data calls, as its history page makes them (27 Dec 2026; "cannot be reached" was a plain request).
NIFTY_INDICES_API: Final[dict[str, str]] = {**browser("https://www.niftyindices.com/reports/historical-data",
                                                      "application/json, text/javascript, */*; q=0.01"),
                                            "Origin": "https://www.niftyindices.com", "Sec-Fetch-Site": "same-origin",
                                            "Content-Type": "application/json; charset=UTF-8", "X-Requested-With": "XMLHttpRequest",
                                            "User-Agent": BROWSER_UA.replace("Chrome/140", "Chrome/153")}
SCREENER: Final[dict[str, str]] = browser()
GENERIC: Final[dict[str, str]] = browser()                         # NSDL, TradingView, Google Fonts
