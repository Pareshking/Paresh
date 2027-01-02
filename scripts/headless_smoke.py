"""Headless Streamlit smoke test: the landing page must show the ranking.

The old check asserted only that no exception or error element appeared, then
printed the number of st.tabs and st.dataframe elements -- both 0, because the
app uses neither (navigation is page links and segmented controls, tables are
HTML). A page that rendered its header and nothing else passed it.

This one asserts what a visitor needs to see: the navigation, the ranking in
both column sets, and the export. Run from the repo root:

    python scripts/headless_smoke.py
"""

from __future__ import annotations

import ast
import html
import json
import re
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
# The share of a system's members that may be unranked: a stock listed fewer than 63 sessions ago is not ranked
# yet (momentum.MIN_OBSERVATIONS, S215; the Screener's "under 3 months of prices"), and NSE adds only a few at a
# reconstitution. 2% is 15 of the 750 and 20 of the 1000; CI ranked 750 of 750 and 1,000 of 1,000 on 3 Dec 2026
# (run 47028957692). Floors of 500 and 900 rows passed a ranking that had lost a third of the 750 (S264 C11-021).
MAX_UNRANKED_SHARE = 0.02


def _fail(msg: str) -> None:
    raise SystemExit(f"HEADLESS_STREAMLIT_SMOKE=FAIL: {msg}")


def _check_clean(at: AppTest, stage: str) -> None:
    for exc in at.exception:
        print("STREAMLIT_EXCEPTION:", exc.value)
    for err in at.error:
        print("STREAMLIT_ERROR:", err.value)
    if at.exception or at.error:
        _fail(f"{stage}: exception or error element rendered")


def _startup_facts(at: AppTest) -> dict:
    for said in [m.value for m in at.markdown] + [e.proto.body for e in _elements(at, "html")]:       # the new look writes it with st.html
        if "umiya-startup-metrics" in said:
            found = re.search(r">(\{.*\})<", said, re.S)
            if found:
                return json.loads(found.group(1)).get("facts", {})
    _fail("startup metrics block missing")
    return {}


def _elements(at: AppTest, kind: str) -> list:
    return [e for e in at.main if getattr(e, "type", "") == kind]


def _app_page_titles(source: str | None = None) -> list[str]:
    """The titles of app.py's `_PAGES`, read from its syntax tree: the pages the menu must offer."""
    tree = ast.parse(source if source is not None else Path(APP).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "_PAGES" for t in node.targets):
            return [kw.value.value for call in getattr(node.value, "elts", []) for kw in getattr(call, "keywords", [])
                    if kw.arg == "title" and isinstance(kw.value, ast.Constant)]
    _fail("app.py has no _PAGES list to check the menu against")
    return []


def _check_menu(at: AppTest, pages: list[str]) -> None:
    """The menu lists every page of the app once (S264 C11-021: at least 10 of all page links passed a menu that
    lost a page, since the desktop row repeats most of them)."""
    menus = [b for b in at.main if getattr(b, "type", "") == "popover"
             and any(getattr(e, "type", "") == "page_link" for e in b)]
    if len(menus) != 1:
        _fail(f"{len(menus)} menus of page links, expected one")
    links = [e.proto.label for e in menus[0] if getattr(e, "type", "") == "page_link"]
    print(f"Menu links: {len(links)} for the app's {len(pages)} pages")
    if sorted(links) != sorted(pages):
        _fail(f"the menu lists {links}, the app's pages are {pages}")


def _ranked_on_page(at: AppTest) -> int:
    """The Screener's own count, "N stocks ranked; ..." (ranking_view.data_line, the length of the ranking)."""
    for e in _elements(at, "html"):
        found = re.search(r"([\d,]+) stocks? ranked;", html.unescape(str(getattr(e.proto, "body", ""))))
        if found:
            return int(found.group(1).replace(",", ""))
    _fail("the Screener does not say how many stocks it ranked")
    return 0


def _check_ranked(table: str, rows: int, ranked: int, universe: object) -> None:
    """Every ranked stock is a row of the table, and the ranking covers the system's members (the app's own
    universe_symbols fact) less at most MAX_UNRANKED_SHARE of them."""
    print(f"{table} rows: {rows}; ranked: {ranked} of {universe} members")
    if not isinstance(universe, int) or universe <= 0:
        _fail(f"the app did not record its universe size (universe_symbols={universe!r})")
    if rows != ranked:
        _fail(f"{rows} {table} rows, but the page says {ranked} stocks are ranked")
    if ranked > universe:
        _fail(f"{ranked} stocks ranked, more than the {universe} members")
    if universe - ranked > int(universe * MAX_UNRANKED_SHARE):
        _fail(f"{ranked} of {universe} members ranked; at most {int(universe * MAX_UNRANKED_SHARE)} may be unranked")


def _open_stock(symbol: str, page_hash: str | None) -> tuple[AppTest, list[dict]]:
    """Run the app as a ?stock= link would open it; record query-param writes."""
    from streamlit.runtime.state import query_params as qp_mod

    sent: list[dict] = []
    original = qp_mod.QueryParams._send_query_param_msg

    def _spy(self):
        sent.append(dict(self._query_params))
        return original(self)

    qp_mod.QueryParams._send_query_param_msg = _spy
    try:
        at = AppTest.from_file(APP, default_timeout=900)
        at.query_params["stock"] = symbol
        if page_hash:
            at._page_hash = page_hash
        at.run(timeout=900)
    finally:
        qp_mod.QueryParams._send_query_param_msg = original
    return at, sent


def _check_stock_links(at: AppTest) -> None:
    """A ?stock= link opens the stock page from any page, and says so upward.

    On Streamlit Cloud the app runs in a frame, so a link navigates only that
    frame; the address bar follows only when the app writes st.query_params
    (Streamlit forwards the write to the host page). Checked separately: a
    card link on the Screener must write it (a redirect's own write would
    otherwise hide a missing one), and a link from Sectors must land on the
    stock page.
    """
    symbol = "RELIANCE"
    direct, sent = _open_stock(symbol, None)
    _check_clean(direct, "stock link on the Screener")
    print(f"Stock link on the Screener: address-bar writes={sent}")
    if {"stock": symbol} not in sent:
        _fail("the stock page never wrote ?stock= back, so the address bar cannot follow")

    sectors = [e for e in _elements(at, "page_link") if e.proto.label == "Sectors"]
    if not sectors:
        _fail("no Sectors link to start the stock-link check from")
    routed, _ = _open_stock(symbol, sectors[0].proto.page_script_hash)
    _check_clean(routed, "stock link from Sectors")
    reached = "← Back to screener" in [b.label for b in routed.button]
    print(f"Stock link from Sectors: reached the stock page={reached}")
    if not reached:
        _fail("a ?stock= link clicked on Sectors did not open the stock page")


def marker_found(marker: str, low: str) -> bool:
    """A requirement row's marker on a page's lower-cased text. " + " joins texts that must all appear; "|"
    separates alternatives within each, written "\\|" inside a markdown table cell. scripts/_requirements.mjs
    reads the same syntax; the two must agree (S284: an escaped bar read here as part of the text failed the
    everyday wording)."""
    return all(any(m.strip().lower() in low for m in part.replace("\\|", "|").split("|"))
               for part in marker.split(" + "))


def _check_requirements(text: str, doc_name: str = "DASHBOARD_REQUIREMENTS.md", page: str = "Dashboard") -> None:
    """Every row of a page's requirements list, and its section order, on the built page
    (owner, 20 Nov 2026: nothing agreed may drop out between versions)."""
    doc = (Path(__file__).resolve().parents[1] / "docs" / doc_name).read_text(encoding="utf-8")
    low = html.unescape(text).lower()
    missing = []
    for line in doc.splitlines():
        if not re.match(r"^\| \d+ \|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if not marker_found(cells[4], low):
            missing.append(f"{cells[0]}: {cells[1]}")
    order_line = next((ln for ln in doc.splitlines() if ln.startswith("Order:")), None)
    if order_line is None:
        # The approved order lives in the doc; the Dashboard titles once held here as a fallback went stale
        # unread (S264 C11-021).
        _fail(f"{doc_name} has no Order: line, so the {page}'s section order cannot be checked")
    order = [o.strip().lower() for o in order_line[6:].split("→")]
    pos = 0
    for o in order:
        i = low.find(o, pos)
        if i < 0:
            missing.append(f"order: {o!r} missing or out of place")
            break
        pos = i + len(o)
    print(f"{page} requirements missing: {len(missing)}")
    if missing:
        _fail(f"the {page} lost agreed items: " + "; ".join(missing))


def _page_text(at: AppTest) -> str:
    """What a reader can see: the HTML, every chart frame's document, the buttons."""
    return (" ".join(str(getattr(e.proto, "body", "")) for e in _elements(at, "html"))
            # A chart's spec is JSON in its frame, its non-ASCII written as \\uXXXX: read it as text.
            + re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)),
                     " ".join(f.proto.srcdoc for f in _elements(at, "iframe")))
            + " ".join(b.label for b in at.get("download_button"))
            + " ".join(x.label for x in at.get("expander")))


def _check_portfolio(at: AppTest, nav: list) -> None:
    """Portfolio v3 (owner approved 20 Nov 2026): docs/PORTFOLIO_REQUIREMENTS.md on the built page."""
    link = [e for e in nav if e.proto.label == "Portfolio"]
    if not link:
        _fail("no Portfolio link in the navigation")
    at._page_hash = link[0].proto.page_script_hash
    at.run(timeout=900)
    _check_clean(at, "Portfolio")
    _check_requirements(_page_text(at), "PORTFOLIO_REQUIREMENTS.md", "Portfolio")


def _check_nifty_1000(members_750: object) -> None:
    """The Screener with ?sys=1000 ranks the Nifty 1000, not the 750 (S194 L5: no check opened it)."""
    at = AppTest.from_file(APP, default_timeout=900)
    at.query_params["sys"] = "1000"
    at.run(timeout=900)
    _check_clean(at, "first load, ?sys=1000")
    # The facts are process-wide, so universe_symbols is this run's last load: the 1000's members, or the 750's
    # when the 1000 failed and the app fell back to it with a warning only.
    universe = _startup_facts(at).get("universe_symbols")
    if not isinstance(universe, int) or not isinstance(members_750, int) or universe <= members_750:
        _fail(f"?sys=1000 loaded {universe!r} members, not more than the 750's {members_750!r}")
    screener = [e for e in _elements(at, "page_link") if e.proto.label == "Screener"]
    if not screener:
        _fail("no Screener link in the navigation (?sys=1000)")
    at._page_hash = screener[0].proto.page_script_hash
    at.run(timeout=900)
    _check_clean(at, "Screener, ?sys=1000")
    rows = max((f.proto.srcdoc.count("<tr data-stock=") for f in _elements(at, "iframe")), default=0)
    _check_ranked("Nifty 1000 ranking table", rows, _ranked_on_page(at), universe)


def _check_small_pages(nav: list) -> None:
    """Market, Indices, Sectors, Watchlist, Guide, Data, Portfolio, Actions, the Screener and Backtest in their new form (NEW_LOOK=on): each is handed its figures, and they are kept under the data they are of."""
    import gzip

    for label in ("Market", "Indices", "Sectors", "Watchlist", "Guide", "Data", "Portfolio", "Actions", "Screener", "Backtest"):
        link = next((e for e in nav if e.proto.label == label), None)
        if link is None:
            _fail(f"no {label} link in the navigation")
        at = AppTest.from_file(APP, default_timeout=900)
        at._page_hash, name = link.proto.page_script_hash, label.lower()
        pages = sys.modules["src.newlook.pages"]
        was, pages.asked = pages.asked, lambda name=name: name      # a browser's address says it; AppTest forgets the app's pages between two runs
        try:
            at.run(timeout=900)
        finally:
            pages.asked = was
        _check_clean(at, f"NEW_LOOK=on, the new {label}")
        packed, head = sys.modules["src.newlook.frame"]._GOOD.get(name, (b"", {}))
        if not packed:
            _fail(f"NEW_LOOK=on: the new {label} has no figures (the log says why)")
        given = json.loads(gzip.decompress(packed))
        if (given.get("D") or given.get("data") or {}).get("part") or ((given.get("DATA") or {}).get("meta") or {}).get("part"):
            _fail(f"the new {label} was handed its first part only")
        if label == "Screener":
            read = {k: len(v) for k, v in given["DATA"]["lists"].items()}
            print(f"New Screener: shares in each list: {read}")
            if sorted(read) != ["n1000", "n500", "small", "tm"] or min(read.values()) < 300 or given["DATA"]["meta"]["nobook"]:
                _fail(f"the new Screener lacks a list, or a list of 20: {read}, {given['DATA']['meta']['nobook']}")
        kept = sys.modules[f"src.newlook.figures.{name}"].kept()
        if kept is None or not kept[1]:
            _fail(f"the new {label}'s figures are not kept under the data they are of")
        print(f"New {label}: figures of {head['as_of']}, {len(packed) // 1024} KB")


def _check_new_stock(nav: list) -> None:
    """The stock page in its new form, for the share its address names: its figures, the sentences and a place in a list."""
    import gzip

    symbol = "RELIANCE"
    pages = sys.modules["src.newlook.pages"]
    was, pages.asked = pages.asked, lambda: "stock"
    try:
        at, _ = _open_stock(symbol, next(e for e in nav if e.proto.label == "Screener").proto.page_script_hash)
    finally:
        pages.asked = was
    _check_clean(at, "NEW_LOOK=on, the new stock page")
    packed = next(reversed(sys.modules["src.newlook.frame"]._PACKED.values()))         # the figures handed over last
    given = json.loads(gzip.decompress(packed))
    if given.get("co") != symbol or symbol not in given.get("DATA", {}):
        _fail(f"NEW_LOOK=on: the new stock page has no figures of {symbol} (the log says why)")
    kept = sys.modules["src.newlook.figures.stock"]._memory()["made"]
    if symbol not in kept:
        _fail("the new stock page's figures are not kept under the data they are of")
    d, w = given["DATA"][symbol], given["W"][symbol]
    print(f"New stock page: {symbol} of {given['as_of']}, {len(packed) // 1024} KB; {len(d['px'])} closes, {len(d['q'])} quarters, {len(d['week'])} weeks, place {d['place']} of {d['of']}")
    if len(d["px"]) < 250 or not d["place"] or len(d["q"]) < 8 or len(d["week"]) < 40 or symbol not in given["RULES"] or not w["rule"] or not w["h1"]:
        _fail(f"the new stock page lacks a part of {symbol}")
    if any(bad in v for v in w.values() if isinstance(v, str) for bad in ("None", "nan", "NaT")):
        _fail(f"the new stock page prints an empty figure of {symbol}")


def _check_new_look(nav: list) -> None:
    """The new look (S388) with its switch off, for the owner, and on. The pages above were read with it off. AppTest has no browser, so
    the new page is judged by the figures it is handed; scripts/newlook_check.mjs looks at it in one."""
    import gzip
    import os

    if "src.newlook.frame" in sys.modules:
        _fail("the new look was loaded with its switch off")
    was = os.environ.get("NEW_LOOK")
    try:
        os.environ["NEW_LOOK"] = "owner"
        at = AppTest.from_file(APP, default_timeout=900)
        at.run(timeout=900)
        _check_clean(at, "NEW_LOOK=owner, a visitor")
        if 'id="s-month"' not in _page_text(at) or "src.newlook.frame" in sys.modules:
            _fail("NEW_LOOK=owner: a visitor without the owner's key did not get today's Dashboard")
        os.environ["NEW_LOOK"] = "on"
        at = AppTest.from_file(APP, default_timeout=900)
        at.run(timeout=900)
        _check_clean(at, "NEW_LOOK=on, the new Dashboard")
        frame = sys.modules.get("src.newlook.frame")
        packed, head = (frame._GOOD if frame else {}).get("dashboard", (b"", {}))
        if not packed:
            _fail("NEW_LOOK=on: the new Dashboard has no figures (the log says why)")
        page = json.loads(gzip.decompress(packed))["data"]
        read = {k: "not read" if v is None else "none yet" if v.get("none") else len(v["h"]) for k, v in page["lists"].items()}
        print(f"New Dashboard: figures of {head['as_of']}, {len(packed) // 1024} KB; shares in each list: {read}")
        if any(not isinstance(n, int) or n < 1 for n in read.values()):
            _fail(f"the new Dashboard lacks a list: {read}")
        kept = sys.modules["src.newlook.figures.dashboard"].kept()
        if kept is None or not kept[1]:
            _fail("the new Dashboard's figures are not kept under the data they are of")
        for k, v in page["lists"].items():
            if v.get("steplate"):
                print(f"New Dashboard: {k}: the closes of some of its shares are a day behind the prices, so the month is not drawn in steps.")
            if v["stepv"] and v["use"]["list_month_pct"] is not None and abs(v["stepv"]["total"] - v["use"]["list_month_pct"]) > .15:
                _fail(f"{k}: the steps of the month add up to {v['stepv']['total']}, the list made {v['use']['list_month_pct']}")
            if abs(sum(h["w"] for h in v["h"]) - 100) > 2:
                _fail(f"{k}: the shares are {sum(h['w'] for h in v['h']):.1f}% of the list")
        _check_small_pages(nav)
        _check_new_stock(nav)
    finally:
        os.environ.pop("NEW_LOOK", None)
        if was is not None:
            os.environ["NEW_LOOK"] = was


def main() -> int:
    at = AppTest.from_file(APP, default_timeout=900)
    at.run(timeout=900)
    _check_clean(at, "first load")

    facts = _startup_facts(at)
    if facts.get("script_outcome") != "ok":
        _fail(f"script_outcome={facts.get('script_outcome')!r}")

    nav = _elements(at, "page_link")
    print(f"Navigation links: {len(nav)}")
    _check_menu(at, _app_page_titles())

    # The first page is the Dashboard since 7 Nov 2026 (owner), rebuilt on
    # 20 Nov (S149): check it drew the book's month and the rebalance plan,
    # then open the Screener by its menu link for the table.
    html_text = " ".join(str(getattr(e.proto, "body", "")) for e in _elements(at, "html"))
    drawn = 'id="s-month"' in html_text and 'id="s-next"' in html_text
    print(f"Dashboard drawn: {drawn}")
    if not drawn:
        _fail("the Dashboard (first page) did not draw its book and rebalance sections")
    _check_requirements(html_text + " ".join(f.proto.srcdoc for f in _elements(at, "iframe")))
    _check_portfolio(at, nav)
    screener = [e for e in nav if e.proto.label == "Screener"]
    if not screener:
        _fail("no Screener link in the navigation")
    at._page_hash = screener[0].proto.page_script_hash
    at.run(timeout=900)
    _check_clean(at, "Screener")

    # One table now, for desktop and phone: every row of the universe is in
    # it, so column sorting sees all of them.
    frames = _elements(at, "iframe")
    rows = max((f.proto.srcdoc.count("<tr data-stock=") for f in frames), default=0)
    ranked = _ranked_on_page(at)
    _check_ranked("Ranking table", rows, ranked, facts.get("universe_symbols"))

    downloads = [b.label for b in at.get("download_button")]
    if not any(label.startswith("Export CSV") for label in downloads):
        _fail(f"rankings export missing (download buttons: {downloads})")

    # The research view is still one click away and still draws every row.
    at.segmented_control(key="rank_density_mode").set_value("Full Quant (35)").run(timeout=900)
    _check_clean(at, "Full Quant table")
    frames = _elements(at, "iframe")
    wide = max((f.proto.srcdoc.count('<tr data-stock=') for f in frames), default=0)
    _check_ranked("Full Quant table", wide, ranked, facts.get("universe_symbols"))

    _check_stock_links(at)
    _check_nifty_1000(facts.get("universe_symbols"))
    _check_new_look(nav)

    print("HEADLESS_STREAMLIT_SMOKE=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
