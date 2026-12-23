"""Regression tests for Portfolio presentation contracts.

These tests intentionally verify presentation ordering/copy without changing
the canonical accounting calculations.

S264 T02-017: the page's columns, section order, growth chart, calendar, header and tiles are read
from the page's own functions run on a made-up book (`_page`), not from slices of their source.
Still read from the source, each for the reason in its test: bans on words or names (a ban covers
every branch, and a render shows one), CSS rules (strings with no function to run), the app's
navigation bar (drawn only by the whole app) and the Production QA script's checks (inline in its
Playwright run).
"""
import contextlib
import inspect
import re
from pathlib import Path

import pandas as pd
import pytest

from src.ui.views import portfolio_page as pp
from src.ui.views.dashboard_home_view import html_of
from tests._synthetic import index_walk
from tests.test_portfolio_no_prior_close import _holding

ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO_VIEW = ROOT / "src/ui/views/portfolio_view.py"
THEME = ROOT / "src/ui/theme.py"
PAGE = ROOT / "src/ui/views/portfolio_page.py"

AS_OF = pd.Timestamp("2027-02-19")      # the 750's second year: two row groups in the calendar


def _page(book_this_month: float = -0.01, **kw) -> pp.Page:
    """A made-up 750 book from 1 Jan 2026 to 19 Feb 2027. The market rises 0.05% a session, so February 2027 is
    +0.8% for it; the book's February is `book_this_month` (−1%: 1.8 points behind)."""
    import numpy as np

    days = pd.bdate_range("2025-12-01", AS_OF)
    market = pd.Series(1000 * 1.0005 ** np.arange(len(days)), index=days)
    months = pd.period_range("2026-01", AS_OF, freq="M")
    grid = pd.DataFrame({"Period": [str(m) for m in months], "Benchmark": 0.01,
                         "Strategy Net": [0.02] * (len(months) - 1) + [book_this_month]})
    rank = pd.DataFrame([{"Symbol": s, "Rank": i + 1, "% 50 EMA": 5.0, "% High": -3.0, "Above 50 EMA": True,
                          "Near 52W High": True, "CMP": 110.0, "Industry": "Banks", "Short History": "No",
                          "Data Gap": ""} for i, s in enumerate(("AAA", "BBB"))])
    fields = dict(as_of=AS_OF, capital=2_000_000, value=2_100_000, holdings=2_000_000,
                  equity=index_walk(days[days >= "2026-01-01"], 3, drift=0.0006, vol=0.01, level=1e7),
                  market=market, mom=market * 0.5, table=pd.DataFrame([_holding("AAA", 0.1), _holding("BBB", -0.2)]),
                  history={"strategy_total_return": 0.05, "monthly_grid": grid}, meta={"fill_date": "2027-01-29"},
                  record={}, ledger={}, rank_df=rank, prices=pd.DataFrame(index=days),
                  cfg={"high_pct": 0.80, "buffer_n": 40}, trails={}, industry_state={}, sizes={},
                  exposure=pd.DataFrame(), market_weights={}, indices={}, correlation=0.25, system="750")
    return pp.Page(**{**fields, **kw})


def _charts(parts: list, kind: str) -> list:
    return [x for x in parts if getattr(x, "kind", None) == kind]


def test_portfolio_holdings_columns_in_the_agreed_order():
    # Mock-up v3, owner approved 20 Nov 2026: a broker's columns, the entry date,
    # and how close each holding is to an exit rule; one table, sortable.
    p = _page()
    spec = pp.holdings_spec(p)
    labels = [c[1] for c in spec["cols"]]
    assert labels == ["Stock", "Sector · size", "Entry date", "Qty", "Entry price", "Price", "Value", "Weight", "Today",
                      "P&L from 29 Jan", "Since entry", "vs 50D EMA", "From 52W high", "Rank 3M · 1M · now"]
    assert [c[1] for c in pp.holdings_spec(_page(meta={}))["cols"]][9] == "P&L from the fill"
    # S111: no column is "shares today x the first entry price", nor a P&L from it.
    assert not {"Invested Value", "P&L %"} & set(labels)
    # The book section draws that table, one chart.
    (chart,) = _charts(pp.section_book(p), "holdings")
    assert chart.spec == spec


def test_portfolio_copy_avoids_internal_accounting_language_in_primary_sections():
    # A ban on the words in any branch of the page, so it reads the whole file; the sections drawn are checked too.
    source = PAGE.read_text(encoding="utf-8")
    p = _page()
    drawn = html_of(pp.header(p) + pp.section_book(p) + pp.section_equity(p)) + "".join(pp.calendar_html(p))
    for words in ("current-book unrealised", "frozen Track Record", "Historical ending value"):
        assert words not in source and words not in drawn, words


def test_the_shared_table_has_no_portfolio_variant():
    """Portfolio draws its own tables; the shared table's "portfolio" arm had no caller (S264 C07-005)."""
    from src.ui import theme

    assert "variant" not in inspect.signature(theme.render_saas_table).parameters
    assert not hasattr(theme, "portfolio_sign_class")
    # The CSS is strings in theme.py and page.css, with no function to run: it stays a scan of the files.
    source = (THEME.read_text(encoding="utf-8") + THEME.with_name("page.css").read_text(encoding="utf-8"))
    assert ".saas-table-wrapper.portfolio" not in source and "portfolio_sign_class" not in source


_SECTIONS = ("header", "section_book", "section_exposure", "section_returns", "section_equity", "day_section",
             "section_trades_top", "section_systems")


def _render(monkeypatch) -> tuple[list, list]:
    """Portfolio's render() run on a made-up book: each section stands in as its name, and what render emits is
    recorded in order, with where the one expander opens and shuts. Returns (emitted, expander labels)."""
    import src.engine.pipeline  # noqa: F401  (pipeline first: see the app's import order)
    from src.engine import track_record
    from src.loaders import price_loader
    from src.ui import book_series, canonical_book, system_param

    p = _page()
    out, opened = [], []
    for name in _SECTIONS:
        monkeypatch.setattr(pp, name, lambda *a, _n=name: [f"<{_n}>"])
    monkeypatch.setattr(system_param, "current", lambda: "750")
    monkeypatch.setattr(price_loader, "fetch_benchmark_history", lambda **k: p.market)
    monkeypatch.setattr(canonical_book, "current_book", lambda *a: (p.table, {}))
    monkeypatch.setattr(canonical_book, "unpriced_note", lambda record: None)
    monkeypatch.setattr(track_record, "load_ledger", lambda *a: {})
    monkeypatch.setattr(book_series, "book_series", lambda *a: object())
    monkeypatch.setattr(pp, "gather", lambda *a: p)
    monkeypatch.setattr(pp, "trade_stats", lambda p: {})
    monkeypatch.setattr(pp, "emit", lambda parts: out.extend(parts))
    monkeypatch.setattr(pp.st, "html", lambda *a, **k: None)
    monkeypatch.setattr(pp.st, "pills", lambda *a, **k: "All")
    monkeypatch.setattr(pp.st, "download_button", lambda *a, **k: False)
    monkeypatch.setattr(pp.st, "columns", lambda n: [contextlib.nullcontext() for _ in range(n)])

    @contextlib.contextmanager
    def expander(label, **_k):
        opened.append(label)
        out.append(("open", label))
        yield
        out.append(("shut", label))

    monkeypatch.setattr(pp.st, "expander", expander)
    pp.render(pd.DataFrame(index=p.prices.index), p.rank_df)
    return out, opened


def test_portfolio_sections_in_order_and_the_trade_history_hidden_in_one_place(monkeypatch):
    # Owner, 20 Nov 2026: holdings first; "Rebalance and trades are two different
    # sections, why? Can't it be one and hidden?"
    # render is the one place the order is written (page_parts, a hand-kept copy no caller read, went: S264 C09-011).
    assert not hasattr(pp, "page_parts")
    out, opened = _render(monkeypatch)

    def at(test) -> int:
        return next(i for i, x in enumerate(out) if test(x))
    order = [at(lambda x, n=n: x == f"<{n}>") for n in _SECTIONS[:5]]
    order.append(at(lambda x: isinstance(x, str) and 'id="pf-cal"' in x and "Calendar returns" in x))
    order += [at(lambda x, n=n: x == f"<{n}>") for n in _SECTIONS[5:7]]
    # The trade history, after the trades and before the systems, is the one thing hidden.
    assert len(opened) == 1 and opened[0].startswith("Trade history: every trade and every rebalance line")
    start, end = at(lambda x: x == ("open", opened[0])), at(lambda x: x == ("shut", opened[0]))
    assert [getattr(x, "kind", None) for x in out[start + 1:end]] == ["history"]
    order += [start, at(lambda x: x == "<section_systems>")]
    assert order == sorted(order)


def test_portfolio_growth_chart_is_100_at_the_start_with_both_drawdowns():
    # Approved mock-up v3: ₹100 on 1 Jan, the market's drawdown drawn with the book's
    # (owner, 20 Nov: "Showing only portfolio DD, not index benchmark ... overlay ??").
    from src.engine import portfolio_report as pr

    p = _page()
    spec, exact = pp.growth_spec(p), pp.growth_spec(p, raw=True)
    assert spec["book"][0] == 100.0
    assert exact["book"] == [v / p.equity.iloc[0] * 100 for v in p.equity]
    assert exact["dd"] == list(pr.drawdown_series(p.equity))
    assert exact["ddm"] == list(pr.drawdown_series(p.market.reindex(p.equity.index)))
    # Two places in the chart's JSON; the table under it rounds once (from the unrounded figures).
    for key in ("book", "market", "mom", "dd", "ddm"):
        assert spec[key] == [None if v is None else round(v, 2) for v in exact[key]], key
    (chart,) = _charts(pp.section_equity(p), "growth")
    assert chart.spec == spec


def test_portfolio_monthly_view_is_calendar_grid_with_live_mtd(monkeypatch):
    import src.engine.pipeline  # noqa: F401
    from src.ui.views.portfolio_view import build_portfolio_history

    h = build_portfolio_history({}, 2_000_000, {"months": {"2026-08": {"strategy": 0.03, "benchmark": 0.0}}},
                                {"strategy_mtd": 0.027, "benchmark_mtd": -0.054, "mtd_period": "2026-09",
                                 "as_of": "2026-09-30"}, today=pd.Timestamp("2026-09-15"))
    assert isinstance(h["monthly_grid"], pd.DataFrame) and h["mtd_period"] == "2026-09"
    assert list(h["monthly_grid"]["Period"])[-1] == "2026-09" and h["monthly_grid"]["Origin"].iat[-1] == "Live MTD"
    # The grid and the year tables are cut by the engine's calendar and financial years.
    seen = []
    for name in ("calendar", "financial_years"):
        real = getattr(pp.pr, name)
        monkeypatch.setattr(pp.pr, name, lambda *a, _f=real, _n=name: seen.append(_n) or _f(*a))
    grid, _years, fys = pp.calendar_html(_page())
    assert seen == ["calendar", "financial_years"]
    # One row group per year; the month in progress is named as such, and only in its own year.
    groups = re.findall(r'<tr class="pf-yr[^"]*"><th scope="rowgroup" colspan="18">(\d{4})<span class="dh-muted">([^<]*)<', grid)
    assert groups == [("2026", ""), ("2027", " · Feb so far")]
    assert re.search(r"\b[a-z]{3} so far\b", grid.lower())     # what Production QA reads as the live month
    assert "FY 2026-27, so far" in fys


def _tile(html: str, label: str) -> str:
    """One header tile's text, its label first."""
    tile = re.search(rf'<div class="dh-kpi"><span class="dh-k-l">{re.escape(label)}</span>(.*?)</div>', html)
    assert tile, label
    return " ".join(re.sub(r"<[^>]+>", " ", tile.group(1)).split())


def test_portfolio_header_reports_the_month_so_far_beside_the_market():
    behind = _tile(html_of(pp.header(_page())), "Month so far · Feb")
    assert behind == "−1.0% 1.8 pts behind Nifty Total Market Nifty Total Market +0.8%"
    ahead = _tile(html_of(pp.header(_page(book_this_month=0.03))), "Month so far · Feb")
    assert ahead == "+3.0% 2.2 pts ahead of Nifty Total Market Nifty Total Market +0.8%"
    # A ban on the old label in any branch, so it reads the whole file.
    assert "MTD gap" not in PAGE.read_text(encoding="utf-8")


def test_the_history_builder_carries_the_live_month_for_the_calendar():
    import src.engine.pipeline  # noqa: F401  (pipeline first: see the app's import order)
    from src.ui.views.portfolio_view import build_portfolio_history

    h = build_portfolio_history({}, 2_000_000, {"months": {"2026-08": {"strategy": 0.03, "benchmark": 0.0}}},
                                {"strategy_mtd": 0.027, "benchmark_mtd": -0.054,
                                 "mtd_period": "2026-09", "as_of": "2026-09-30"})
    assert h["strategy_mtd"] == 0.027 and h["benchmark_mtd"] == -0.054
    assert h["mtd_period"] == "2026-09"


def test_a_closed_month_awaiting_freeze_is_not_called_mtd():
    # 1 Oct 2026: the latest close is 30 Sep, so September is finished but the
    # Track Record has not frozen it yet; October has no close.
    import src.engine.pipeline  # noqa: F401
    import pandas as pd

    from src.ui.views.portfolio_view import (
        build_portfolio_history,
        live_month_state,
    )

    sep30, oct1, sep15 = pd.Timestamp("2026-09-30"), pd.Timestamp("2026-10-01"), pd.Timestamp("2026-09-15")
    assert live_month_state("2026-09", oct1) == "closed"
    assert live_month_state("2026-09", sep30) == "mtd" and live_month_state("2026-09", sep15) == "mtd"
    assert live_month_state("2026-10", oct1) == "mtd"
    assert live_month_state(None, oct1) == "none"


    ledger = {"months": {"2026-08": {"strategy": 0.03, "benchmark": 0.0}}}
    meta = {"strategy_mtd": 0.027, "benchmark_mtd": -0.054, "mtd_period": "2026-09", "as_of": "2026-09-30"}
    closed = build_portfolio_history({}, 2_000_000, ledger, meta, today=oct1)
    live = build_portfolio_history({}, 2_000_000, ledger, meta, today=sep15)
    assert closed["monthly_grid"]["Origin"].iat[-1] == "Closed, awaiting freeze"
    assert live["monthly_grid"]["Origin"].iat[-1] == "Live MTD"
    # Same numbers either way: only the words differ.
    assert closed["equity"].iat[-1] == live["equity"].iat[-1]




def test_correlation_card_wording():
    # The correlation reading kept (owner, 20 Nov 2026).
    drawn = html_of(pp.section_equity(_page()))
    assert _tile(drawn, "How they move together, 90 sessions") == ("0.25 Average correlation of the holdings "
                                                                    "Low: the list is well spread")
    assert "1.00 = move exactly together" not in drawn
    assert "1.00 = move exactly together" not in PAGE.read_text(encoding="utf-8")    # nor in any other branch


def test_desktop_bar_links_every_page_and_the_menu_serves_smaller_screens():
    # Owner, 7 Nov 2026: "a hamburger menu only", in the menu's old style.
    # Owner, 21 Nov 2026: every page in the bar on a desktop, the menu on a phone.
    # Still read from the source (S264 T02-017): the rule is CSS media queries (strings in theme.py and page.css),
    # and the bar and menu are drawn only by the whole app, which this file does not start.
    components = (ROOT / "src/ui/components.py").read_text(encoding="utf-8")
    theme = (THEME.read_text(encoding="utf-8") + THEME.with_name("page.css").read_text(encoding="utf-8"))
    assert "app_toplinks" not in components and "app_toplinks" not in theme
    # Owner, 7 Nov 2026 (audit decision 6): quick links beside the menu on a
    # desktop, hidden below 1024 px; the menu still lists every page. 21 Nov: seven.
    assert "_QUICK_PAGES = PAGE_TITLES" in components
    assert "@media (max-width: 1023px) { .st-key-app_quicklinks { display: none !important; } }" in theme
    assert 'key=f"app_nav_menu_{_page_slug}"' in components
    # The menu button is hidden only from 1024 px up, where the bar has every page.
    desktop = theme.split("@media (min-width: 1024px) {", 1)[1].split("\n        }", 1)[0]
    assert '[class*="st-key-app_nav_menu_"] { display: none !important; }' in desktop
    assert theme.count('[class*="st-key-app_nav_menu_"] { display: none !important; }') == 1
    # No group headings in the menu (owner, 21 Nov 2026).
    assert "_MENU_GROUPS" not in components and 'st.markdown(f"**{_group}**")' not in components


def _backtest(monkeypatch) -> tuple[dict, str]:
    """The Backtest page's parts on a canned run (tests/test_backtest_page.py's), as (figures, html)."""
    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg
    from src.ui.views import backtest_view as bv
    from tests.test_backtest_page import _fake_run

    monkeypatch.setattr(bv, "_store", lambda: None)
    res, bench = _fake_run()
    idx = res["equity_curve"].index
    h = {"key": "nifty_500", "name": "Nifty 500", "close": pd.DataFrame({"A": 1.0}, index=idx),
         "start": pd.Period("2010-01", "M"), "end": pd.Period("2013-04", "M"), "first": pd.Period("2010-01", "M"),
         "latest": pd.Period("2013-04", "M"), "floor": 0.0, "unlabelled": 0, "priced": 1429, "to_latest": True,
         "moved": None}
    s = {"top_n": 20, "rebal_freq": 21, "weight_method": "Equal Weight", "buffer_n": 40, "cost_bps": 30.0,
         "ema_period": 50, "high_pct": 0.8, "ath_pct": None, "exit_ema_period": None, "exit_high_pct": None,
         "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe", "weights": tuple(cfg["config_weights"]),
         "rule": "live"}
    f = bv.gather(res, s, h, bench, True)
    return f, html_of(bv.page_parts(f))


def test_one_word_for_one_thing_across_pages(monkeypatch):
    # Owner, 12 Oct 2026: "Max drawdown"; records say Bought / Sold / Held and
    # plans Buy / Sell / Hold; "52W high" and "50D EMA" in labels; the book's
    # columns as on Portfolio; "Nifty 500", not "NIFTY 500", on the page.
    # The words each page uses are read from what it draws; the words it must not use are bans over every
    # branch of each file, so those stay scans of the source.
    import urllib.parse

    from src.ui import theme as th

    views = ROOT / "src/ui/views"
    # Backtest, 21 Nov 2026 (S173): Portfolio's drawdown term and "lead over", in pts. Glossary 8 (owner, 24 Nov
    # 2026: "Max DD" in tables). The lead names the headline index, the Nifty 500 or a chosen universe's own (28 Nov).
    _f, drawn = _backtest(monkeypatch)
    assert ">Max DD<" in drawn and ">Lead over the Nifty 500<" in drawn
    backtest = (views / "backtest_view.py").read_text(encoding="utf-8")
    assert '"Worst fall"' not in backtest and "Ahead of the index" not in backtest
    assert '"🟢 BOUGHT", "🔴 SOLD"' not in backtest
    assert "Portfolio risk" not in backtest and "Filter " not in backtest
    # The words are the owner's (12 Oct); the emoji went with audit F46 (7 Nov). A record's Action column, drawn.
    seen = []
    monkeypatch.setattr(th.st, "iframe", lambda src, height: seen.append(src))
    th.render_saas_table(pd.DataFrame({"Symbol": ["A", "B", "C"], "Action": ["🟢 BUY (Entry)", "🔴 SELL (Exit)", "⚪ HELD"]}))
    body = urllib.parse.unquote(str(seen[0])).split("<tbody", 1)[1]
    assert re.findall(r'badge-pill [\w-]+">([^<]*)<', body) == ["Bought", "Sold", "Held"]
    theme = (THEME.read_text(encoding="utf-8") + THEME.with_name("page.css").read_text(encoding="utf-8"))
    assert "🟢 Bought" not in theme and "🔴 Sold" not in theme
    assert "🟢 BUY</span>" not in theme
    assert 'f"NIFTY 500 ' not in PORTFOLIO_VIEW.read_text(encoding="utf-8")
    assert ">NIFTY 500<" not in (ROOT / "src/ui/components.py").read_text(encoding="utf-8")
    stock = (views / "stock_view.py").read_text(encoding="utf-8")
    assert "52W High</" not in stock and "vs 50 EMA" not in stock
    assert "Momentum Signal" not in (ROOT / "app.py").read_text(encoding="utf-8")


def test_backtest_alpha_is_in_points_like_track_record(monkeypatch):
    # Owner, 12 Oct 2026: the Backtest headline alpha reads as Track Record's
    # does; 8 Nov 2026 (S97 d): both in points.
    # 21 Nov 2026: a lead is a difference of two yearly figures, in points a year.
    from src.ui import formats as fmt

    f, drawn = _backtest(monkeypatch)
    # 28 Nov 2026: the label names the headline index, the Nifty 500 or the chosen universe's own.
    lead = re.search(r'<span class="dh-k-l">Lead over the Nifty 500</span><span class="dh-k-v [^"]*">([^<]*)<', drawn)
    assert lead and lead.group(1) == fmt.pts(f["summary"].lead) and lead.group(1).endswith(" pts")
    # A ban on the old figure in any branch, so it reads the whole file.
    assert "stats['alpha']" not in (ROOT / "src/ui/views/backtest_view.py").read_text(encoding="utf-8")


def test_production_qa_does_not_wait_for_the_removed_live_month_note():
    # #397 removed "is live month-to-date"; V1 Production QA still required it
    # and failed on ecf5878. A running month is evidenced by the Equity tiles.
    # Still read from the source (S264 T02-017): the checks are written inline in the script's Playwright run, with
    # no function to call; the calendar test above checks the drawn grid has what the pattern reads.
    qa = (ROOT / "scripts/portfolio_production_qa.py").read_text(encoding="utf-8")
    assert '"is live month-to-date"' not in qa
    # S309 (U13-01): the pattern is named, and also takes a closed month's words (tested on the page further down).
    assert '"calendar_live_month_marked": bool(LIVE_MONTH_MARK.search(' in qa and "LIVE_MONTH_MARK = re.compile(" in qa


def test_the_day_tile_takes_its_rupees_and_its_percent_from_the_same_two_points():
    # S264 C09-006: the tile paired the account's % with the holdings' ₹ (the rows' Day P&L, ₹2 in this book); on a
    # fill night the holdings' ₹ left out the sold book's day and the costs. Both now come from the account's value.
    eq = _page().equity.copy()
    eq.iloc[-2], eq.iloc[-1] = 1e7, 1.01e7
    tile = _tile(html_of(pp.header(_page(equity=eq))), "Day P&amp;L")
    assert tile.startswith("+1.0% +₹1,00,000 "), tile


def test_header_tiles_say_which_return_is_the_account():
    # Owner, 14 Nov 2026: the account tile is the portfolio's; owner, 20 Nov: "add
    # the uninvested line" under it, so holdings + not invested = the value.

    head = html_of(pp.header(_page()))
    labels = re.findall(r'<span class="dh-k-l">([^<]*)</span>', head)
    # Glossary 7: the record's start is a date ("Since 1 Jan 2026"), never "since inception".
    assert labels == ["Portfolio value", "Since 1 Jan 2026, after costs", "Day P&amp;L", "Month so far · Feb",
                      "Below its peak today"]
    # Holdings ₹20,00,000 + ₹1,00,000 not invested = the ₹21,00,000 the tile shows.
    assert _tile(head, "Portfolio value") == "₹21,00,000 Started with ₹20,00,000 ₹1,00,000 not invested"
    for gone in ("Since inception", "since inception", "Since last rebalance", "MTD return"):
        assert gone not in head, gone


def test_production_qa_waits_for_the_month_tiles_not_only_the_headings(monkeypatch):
    # Run 44114529502 (17 Nov 2026): the desktop read came at 1,570 characters,
    # headings drawn and the Equity tiles not yet; the phone passed seconds later.
    import importlib.util
    import sys
    import types

    # The script imports Playwright and its sibling probe at load; neither is needed here.
    sync_api = types.ModuleType("playwright.sync_api")
    sync_api.sync_playwright = None
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("pqa", ROOT / "scripts/portfolio_production_qa.py")
    pqa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pqa)
    reads = iter(["Month so far · Nov  Calendar returns",
                  # Run 44116558226: the page still streaming, the footer not yet drawn.
                  "Month so far · Nov  Equity, drawdown & risk  Calendar returns",
                  "Month so far · Nov  Equity, drawdown & risk  Calendar returns  Three systems  Data to 19 Nov 2026."])

    class Loc:
        def __init__(self, sel):
            self.sel = sel

        def inner_text(self, timeout=None):
            return next(reads)

        def count(self):
            return 0

    class Frame:
        def locator(self, sel):
            return Loc(sel)

    monkeypatch.setattr(pqa, "app_frame", lambda page: Frame())
    monkeypatch.setattr(pqa.time, "sleep", lambda s: None)
    text = pqa.settle_view(object(), "calendar returns", also=pqa.MONTH_TILE)
    assert "Data to 19 Nov" in text and "Month so far · Nov" in text


def test_a_table_may_wrap_its_prose_and_put_a_note_under_its_label():
    # 1 Dec 2026 (owner: "add the column fix"): Configuration's file table ran to 1,738 px in an 871 px box with no
    # scrollbar. Opt-in only: a table that asks for neither renders as before.
    import pandas as pd
    from src.ui import theme
    seen = []
    orig = theme.st.iframe
    theme.st.iframe = lambda src, height: seen.append((src, height))
    try:
        df = pd.DataFrame({"File": ["Market caps", "Breadth history"], "Read by": ["Every page, at start", "Dashboard, Market"],
                           "Its rule": ["On the session. " * 6, "Up to 1 session late."]})
        theme.render_saas_table(df, wrap=("Its rule",), note_under={"File": "Read by"})
        theme.render_saas_table(df)
    finally:
        theme.st.iframe = orig
    (tall_src, tall_h), (plain_src, plain_h) = seen
    html = __import__("urllib.parse", fromlist=["unquote"]).unquote(str(tall_src))
    assert '<div class="cell-note">Read by: Every page, at start</div>' in html
    assert ">Read by<" not in html.split("<tbody")[0], "the note column is not a column of its own"
    assert 'class="td-left td-wrap"' in html and "saas-table-wrapper tall" in html
    assert tall_h > plain_h, "the frame grows with the wrapped rows, so none hides behind a scroll"
    plain = __import__("urllib.parse", fromlist=["unquote"]).unquote(str(plain_src))
    assert "cell-note" not in plain.split("<tbody")[1] and "td-wrap" not in plain.split("<tbody")[1]


def test_no_link_to_the_systems_section_while_it_is_hidden():
    # S286 (owner, 6 Dec: "OK"): "Systems side by side" is hidden from a month's first session until every system's
    # month before is frozen. Rehearsal 1 (15 Dec, the 1 Jan sandbox before the freeze) found its link still in the
    # header, leading nowhere. The link goes with the section, and comes back with it.
    hidden = html_of(pp.header(_page(systems=[])))
    assert 'href="#pf-sys"' not in hidden and "Systems side by side" not in hidden
    assert 'href="#pf-book"' in hidden and 'href="#pf-trades"' in hidden
    shown = html_of(pp.header(_page(systems=[("common", "1 Oct", 2), ("Nifty 750", "this book", 1.0, 2.0, 3.0, "1 Jan 2026"),
                                             ("Nifty Total Market", "", 0.5, 1.0, None, "")])))
    assert 'href="#pf-sys"' in shown and "Systems side by side" in shown


def test_the_risk_windows_table_fits_a_phone():
    # Rehearsal 1 (15 Dec, the 31 Dec sandbox): with a year of the book (the 750 from 31 Dec 2026) the risk section
    # becomes a six-column table, and at 412 px "Since 1 Jan 2026" took three lines and the table ran 31 px past its
    # box; Full Validation's layout audit fails on a row label of three lines. It follows the growth chart, so it is
    # drawn outside the section's own block and the `.pf-sec .dh-tab` rules never reach it: it carries its own class.
    # Measured at 412 px with this rule: the table 380 px in a 380 px box, the label on two lines.
    src = inspect.getsource(pp.section_equity)
    assert '<table class="dh-tab dh-tab-s pf-wins"><thead><tr><th scope="col">Window</th>' in src
    rule = re.search(r"@media \(max-width:640px\)\{(\.dh-tab\.dh-tab-s\.pf-wins[^\n]*)\}\n", pp.PF_CSS)
    assert rule, "the phone rule for the risk windows table"
    body = rule.group(1)
    # Three classes, so it outranks `.dh-tab-s th,.dh-tab-s td` (one class) and `.dh-num`'s nowrap on the heads.
    assert ".dh-tab.dh-tab-s.pf-wins th,.dh-tab.dh-tab-s.pf-wins td{padding:6px 6px 6px 0}" in body
    assert ".dh-tab.dh-tab-s.pf-wins th[scope=row]{min-width:5.6em}" in body
    assert ".dh-tab.dh-tab-s.pf-wins thead th{white-space:normal;vertical-align:bottom}" in body


def _portfolio_qa(monkeypatch):
    """scripts/portfolio_production_qa.py, loaded without Playwright (it imports it at load; nothing here needs it)."""
    import importlib.util
    import sys
    import types

    sync_api = types.ModuleType("playwright.sync_api")
    sync_api.sync_playwright = None
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", sync_api)
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("pqa", ROOT / "scripts/portfolio_production_qa.py")
    pqa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pqa)
    return pqa


@pytest.mark.parametrize("as_of, closed", [("2026-12-30", False), ("2026-12-31", True), ("2027-01-29", True)])
def test_production_qa_reads_the_month_mark_on_a_month_end_evening(monkeypatch, as_of, closed):
    """S309 (U13-01): from a month's last session's close the page drops "so far" (S284 (c)): "to the end of Jan" in
    the calendar, nothing there for December, and "Whole month · Dec" on the tile. QA asked for "Dec so far", so it
    failed on 31 Dec 2026 and every month-end after."""
    from src.engine.rebalance_calendar import closes_month

    day = pd.Timestamp(as_of)
    assert closes_month(day) is closed
    months = pd.period_range("2026-01", day, freq="M")
    grid = pd.DataFrame({"Period": [str(m) for m in months], "Benchmark": 0.01, "Strategy Net": 0.02})
    page = _page(as_of=day, history={"strategy_total_return": 0.05, "monthly_grid": grid})
    cal, _years, _fys = pp.calendar_html(page)
    text = " ".join(re.sub(r"<[^>]+>", " ", html_of(pp.header(page)) + cal).split()).casefold()
    assert _portfolio_qa(monkeypatch).LIVE_MONTH_MARK.search(text), text[:300]
    assert ("so far" in re.sub(r"<[^>]+>", " ", cal)) is not closed
