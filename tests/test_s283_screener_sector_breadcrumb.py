"""S283: Screener's company page stopped naming the Sector, so the classification sweep found none of 33 (3 Dec 2026).

From December 2026 the page links the two industry levels only. The Broad Industry link's path still carries the macro and
sector codes, and that market page's breadcrumb names them: the sweep (scripts/nse_classification.py) and the
TradingView-label fallback (scripts/classify_missing.py) read them from there, once per sector.
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from scripts import classify_missing as cm
from scripts import nse_classification as nc

# Saved from https://www.screener.in/company/SHUKRAMED/ on 5 Dec 2026 (the peer-comparison line).
COMPANY = """
<p class="sub margin-0 line-height-14">
  <a href="/market/IN06/IN0601/IN060101/" target="_blank" title="Broad Industry">Pharmaceuticals &amp; Biotechnology</a>
  <i class="icon-right ink-600"></i>
  <a href="/market/IN06/IN0601/IN060101/IN060101001/" target="_blank" title="Industry">Pharmaceuticals</a>
</p>
"""

# Saved from https://www.screener.in/market/IN06/IN0601/IN060101/ on 5 Dec 2026.
MARKET = """
<div class="breadcrumb hidden-if-empty">
  <ul>
    <li><i class="icon-table"></i><a href="/market/">Industries</a></li>
    <li><i class="icon-globe"></i>
        <a href="/market/IN06/">Healthcare</a></li>
    <li><i class="icon-chart-pie"></i>
        <a href="/market/IN06/IN0601/">Healthcare</a></li>
    <li><i class="icon-industry"></i>
        Pharmaceuticals &amp; Biotechnology</li>
  </ul>
</div>
<ul class="dropdown-content"><li><a href="/market/IN02/IN0201/">Automobile and Auto Components</a></li></ul>
"""

FOUR = {"Macro": "Healthcare", "Sector": "Healthcare", "Industry": "Pharmaceuticals & Biotechnology",
        "Basic_Industry": "Pharmaceuticals"}


class _Resp:
    def __init__(self, status=200, text=""):
        self.status_code, self.text = status, text


def test_the_new_page_names_no_sector_on_its_own():
    assert nc.parse(COMPANY) is None
    assert nc.broad_industry_path(COMPANY) == "/market/IN06/IN0601/IN060101/"


def test_the_breadcrumb_names_the_macro_and_sector_of_its_own_branch_only():
    assert nc.crumbs(MARKET, "/market/IN06/IN0601/IN060101/") == {"Macro": "Healthcare", "Sector": "Healthcare"}
    # A breadcrumb from another branch is not this stock's sector.
    assert nc.crumbs(MARKET, "/market/IN02/IN0201/IN020102/") == {}
    assert nc.crumbs("<html>no breadcrumb</html>", "/market/IN06/IN0601/IN060101/") == {}


def test_parse_reads_the_four_levels_through_the_market_page():
    seen = []

    def sectors(path):
        seen.append(path)
        return nc.crumbs(MARKET, path)

    assert nc.parse(COMPANY, sectors) == FOUR
    assert seen == ["/market/IN06/IN0601/IN060101/"]


def test_fetch_reads_each_sector_once_across_stocks(monkeypatch):
    monkeypatch.setattr(nc.time, "sleep", lambda s: None)
    asked = []

    def get(url, timeout, headers):
        asked.append(url)
        if url.endswith("/market/IN06/IN0601/IN060101/"):
            return _Resp(200, MARKET)
        if url.endswith(("/company/SHUKRAMED/", "/company/GLAND/")):
            return _Resp(200, COMPANY)
        return _Resp(404)

    cache: dict = {}
    for sym in ("SHUKRAMED", "GLAND"):
        row = nc.fetch_one(sym, "", {}, get=get, today=date(2026, 12, 5), cache=cache)
        assert {k: row[k] for k in FOUR} == FOUR
        assert row["Source"] == f"screener.in/company/{sym}/"
    assert sum(u.endswith("/market/IN06/IN0601/IN060101/") for u in asked) == 1
    assert cache == {"IN06/IN0601": {"Macro": "Healthcare", "Sector": "Healthcare"}}


def test_an_unread_market_page_leaves_the_stock_not_found(monkeypatch):
    monkeypatch.setattr(nc.time, "sleep", lambda s: None)

    def get(url, timeout, headers):
        return _Resp(200, COMPANY) if "/company/" in url else _Resp(404)

    cache: dict = {}
    assert nc.fetch_one("SHUKRAMED", "", {}, get=get, cache=cache) is None
    assert cache == {}   # not remembered, so the next stock asks again


def test_the_tradingview_fallback_reads_the_sector_the_same_way(monkeypatch):
    monkeypatch.setattr(nc.time, "sleep", lambda s: None)
    monkeypatch.setattr(cm.time, "sleep", lambda s: None)

    def get(url, timeout, headers):
        return _Resp(200, MARKET if "/market/" in url else COMPANY)

    assert cm.from_screener(["SHUKRAMED"], get=get) == {"SHUKRAMED": ("Health Technology", "Pharmaceuticals")}


def test_screener_spellings_and_utilities_map_to_a_tradingview_sector():
    for sector, tv in (("Oil, Gas & Consumable Fuels", "Energy Minerals"),
                       ("Media, Entertainment & Publication", "Consumer Services"), ("Utilities", "Utilities")):
        html = f'<a title="Sector">{sector}</a><a title="Industry">x</a>'
        assert cm.parse_screener(html) == (tv, "x")


def test_the_nightly_ask_takes_list_stocks_with_no_row_and_their_price_tickers(tmp_path, monkeypatch):
    from src.loaders import nse_identity

    path = tmp_path / "nano.csv"
    pd.DataFrame({"Company Name": ["SHUKRA MEDTECH LIMITED", "AARTI INDUSTRIES LTD"],
                  "Symbol": ["SHUKRAMED", "AARTIIND"]}).to_csv(path, index=False)
    monkeypatch.setattr(nse_identity, "price_tickers", lambda listed: {"SHUKRAMED": {"new_symbol": "SHUKRAPHAR"}})
    names = nc.list_symbols({"nano": str(path)})
    assert names == {"SHUKRAMED": "SHUKRA MEDTECH LIMITED", "AARTIIND": "AARTI INDUSTRIES LTD",
                     "SHUKRAPHAR": "SHUKRA MEDTECH LIMITED"}

    on_file = pd.DataFrame([{c: "" for c in nc.COLUMNS} | {"Symbol": "AARTIIND", "Sector": "Chemicals"}])
    asked = []
    monkeypatch.setattr(nc, "load", lambda path=nc.OUT: on_file)
    monkeypatch.setattr(nc, "universe", lambda *a, **k: {"TVONLY": ""})
    monkeypatch.setattr(nc, "list_symbols", lambda *a, **k: names)
    monkeypatch.setattr(nc, "run", lambda todo, *a, **k: (asked.extend(todo), (on_file, 0, [], False))[1])
    monkeypatch.setattr(nc, "print_comparison", lambda result: None)
    assert nc.main(["--lists-missing"]) == 0
    assert asked == ["SHUKRAMED", "SHUKRAPHAR"]   # not AARTIIND (on file) nor a TradingView-only name
