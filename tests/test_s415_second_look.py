"""S415, the second look at the new pages (2 January 2027): each test fails on the code the five helpers looked at."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
T = pd.Timestamp


def test_each_of_the_nine_falls_runs_from_the_indexs_own_high_to_its_own_low():
    """"2018-19" ran from a high to a low a year apart with a higher high between them: -11.0%, where the index had fallen by 15.8%."""
    from scripts.build_backtest_page_figures import FALLS
    ix = pd.read_csv(ROOT / "data" / "benchmarks.csv", index_col=0, parse_dates=True)["nifty500"].dropna()
    for name, a, b in FALLS:
        a, b = T(a), T(b)
        assert ix[a:b].idxmax() == a and ix[a:b + pd.DateOffset(months=3)].idxmin() == b and ix[a - pd.DateOffset(months=3):b].idxmax() == a, name
    page = (ROOT / "static" / "newlook" / "pages" / "backtest" / "page.js").read_text(encoding="utf-8")
    assert all(f"'{a}':'" in page for _, a, _ in FALLS)           # each has its short name on the page


def test_a_change_that_made_more_on_paper_is_not_denied():
    page = (ROOT / "static" / "newlook" / "pages" / "backtest" / "page.js").read_text(encoding="utf-8")
    assert "better by more than luck" in page and "'was'} better on paper" not in page        # 38 of the 165 made more a year on paper


# ── one source of closes ──────────────────────────────────────────────────────

def test_a_very_large_dividend_counts_the_same_on_every_page():
    """The middle power company: -12.3% in a year on Market, -16.5% on Sectors. The long file takes PTC India's dividend out of its older closes, the
    site's own, by which the places are counted, do not. A share that came from the other exchange still begins with its first day on the NSE."""
    from src.newlook.lib import past_prices
    days = pd.bdate_range("2024-01-01", "2026-12-31")
    paid, came = days[-100], days[-60]
    own = pd.DataFrame({"PAID": [200.0 if d < paid else 130.0 for d in days], "CAME": 10.0}, index=days)
    long = pd.DataFrame({"PAID": [177.0 if d < paid else 130.0 for d in days], "CAME": [10.0 if d >= came else None for d in days]}, index=days)
    got = past_prices.on_ours(past_prices.join(long, own), own)
    assert got["PAID"].iloc[-200] == 200.0 and got["PAID"].iloc[0] == pytest.approx(200.0)
    assert got["CAME"].first_valid_index() == came and past_prices.under_a_year(got, days[-1]) == 1
    for page in ("market", "dashboard"):
        assert "past_prices.on_ours(" in (ROOT / "src" / "newlook" / "figures" / f"{page}.py").read_text(encoding="utf-8")


# ── Screener ──────────────────────────────────────────────────────────────────

def test_the_screener_reads_the_kept_list_before_its_address():
    """Smaller companies chosen on Actions, the menu opened the Screener with Total Market."""
    page = (ROOT / "static" / "newlook" / "pages" / "screener" / "page.js").read_text(encoding="utf-8")
    assert page.index("listFirst();") < page.index("new URLSearchParams(location.search)") and page.count("listFirst()") == 1


# ── Portfolio ─────────────────────────────────────────────────────────────────

def test_a_practice_portfolio_and_the_list_are_counted_over_the_same_days():
    """Bought at the close of 1 December; this list's December runs from 30 November: "-0.5 points" where the two stood level."""
    from src.newlook.figures import portfolio
    days = pd.bdate_range("2026-10-01", "2027-02-26")
    worth = pd.Series(100.0, index=days)
    worth[T("2026-12-01"):] = 110.0
    worth[T("2026-12-31"):] = 99.0
    worth[T("2027-01-29"):] = 198.0
    of = lambda first, n: portfolio.beside_practice(worth, pd.Period(first, "M"), n)  # noqa: E731
    assert of("2026-12", 1) == pytest.approx(-10.0) and of("2026-12", 2) == pytest.approx(80.0)
    assert of("2027-01", 1) == pytest.approx(100.0)          # from January 2027 a list is bought at the last close of the month before
    assert of("2026-09", 1) is None


def test_the_file_of_lists_gives_the_close_of_the_day_in_its_row():
    src = (ROOT / "src" / "newlook" / "figures" / "portfolio.py").read_text(encoding="utf-8")
    assert 'number(then(r), 2)' in src and '"HOLD" in str(r["Action"])' in src


# ── Actions ───────────────────────────────────────────────────────────────────

def test_a_sale_at_a_price_limit_counts_though_the_share_has_left_the_companies():
    """Four of the smaller list's eight were left out: their shares were no longer among the closes of today's companies."""
    from types import SimpleNamespace as NS
    from unittest import mock

    from src.newlook.lib import limit_trades, record
    days = pd.bdate_range("2026-12-28", "2027-01-01")
    y = NS(series=NS(equity=pd.Series(100.0, index=days)))
    limits = NS(known=True, held=set(days), on=lambda s, d: ("L", False) if d == days[2] else None)
    trades = [["GONE", "2026-12-28", "2026-12-30"]]
    gone = pd.DataFrame({"GONE": [10.0, 9, 8, None, 6]}, index=days)        # the day after the sale nobody dealt in it
    with mock.patch.object(record, "frame", lambda _, filled=True: gone.ffill() if filled else gone), mock.patch.object(limit_trades, "periods", lambda _: [(days[0], pd.Series({"GONE": 1.0}))]):
        got = limit_trades.count(y, trades, days[0], limits, pd.DataFrame({"HERE": 1.0}, index=days))
    assert [r[:3] for r in got["at"]] == [["GONE", "2026-12-30", "sell"]] and got["at"][0][4:6] == [8.0, 6.0]


def test_places_passed_over_for_their_sector_are_told():
    from types import SimpleNamespace as NS

    from src.newlook.figures import actions
    care = [f"H{i}" for i in range(8)]
    rest = [f"R{i}" for i in range(12)]
    names_ = [*care, *rest, "X1", "H8", "X2"]
    p = NS(next_in_line=["X1", "X2"], holds=[*care, *rest], buys=[], sells=[], qrank=pd.Series(range(1, len(names_) + 1), index=names_))
    sector = lambda s: "Healthcare" if s[0] == "H" else s  # noqa: E731
    cfg = {"top_n": 20, "stock_cap": .05, "sector_cap": .4}
    assert actions.passed_over(p, sector, cfg) == {"p": [22], "i": "Healthcare", "n": 8, "of": 20, "cap": 40}
    p.holds = [*care[:7], *rest]
    assert actions.passed_over(p, sector, cfg) is None


def test_a_long_name_is_shortened_before_its_code_stands_for_it():
    from src.newlook.lib import names
    assert names.shorts({"APLLTD": "Alembic Pharmaceuticals", "ALEMBICLTD": "Alembic"})["APLLTD"] == "Alembic Pharma"


def test_a_company_that_left_the_exchange_counts_to_its_last_price_on_portfolio(monkeypatch):
    """JB Chemicals: healthcare's middle company six months on, 19.9 points ahead on Portfolio and 19.3 on Sectors."""
    from src.loaders import nse_long
    from src.newlook.figures import portfolio
    days = pd.bdate_range("2026-07-01", "2026-12-31")
    here, asked = pd.DataFrame({"HERE": 1.0}, index=days), []
    monkeypatch.setattr(nse_long, "load_columns", lambda codes, start=None: asked.extend(codes) or pd.DataFrame({"LEFT": 2.0}, index=days[:40]))
    got = portfolio.with_ended(here, {"HERE", "LEFT"})
    assert asked == ["LEFT"] and got["LEFT"].count() == 40 and got.index.equals(days) and portfolio.with_ended(here, {"HERE"}) is here


# ── Screener ──────────────────────────────────────────────────────────────────

def test_a_large_dividend_is_told_in_the_row_whose_place_counts_it_as_a_fall():
    """PTC India: highest ever 216, and 227 within the last year, without a word of the dividend between the two."""
    from tests.test_s388_second_reader import cut, said
    page = cut("screener", "const markSay=", "/* how often it closed")
    say = said("const longDay=s=>s,day=s=>s,cap=s=>s,M={asof:''};" + page + ";const out=markSay(m,null);", [{"m": "a very large dividend of 2026-08-10"}])[0]
    assert say.startswith("It paid a very large dividend on 2026-08-10.") and "still count the fall" in say
    src = (ROOT / "src" / "newlook" / "figures" / "screener.py").read_text(encoding="utf-8")
    assert 'f"a very large dividend of {paid[s]}"' in src


def test_the_wide_tables_of_data_stand_under_the_name_on_a_phone():
    """At 390 two columns of each were out of sight: the day and the kind stand under the name there."""
    js, css = (PAGES / "data" / "page.js").read_text("utf-8"), (PAGES / "data" / "page.css").read_text("utf-8")
    assert js.count("+belowName(day(") == 2 and ".belowname{display:none}" in css
    assert ":is(#alltab,#steptab) :is(th,td):nth-child(2),#alltab :is(th,td):nth-child(3){display:none}" in css


def test_two_links_lead_to_what_they_promise():
    """Configuration has no page any more (S366), and how many shares are at their lowest price today stands on Data, not on Market."""
    assert 'href="configuration"' not in (PAGES / "data" / "page.html").read_text("utf-8")
    guide = (PAGES / "guide" / "page.js").read_text("utf-8")
    assert "link(DA+'#still'," in guide and 'id="still"' in (PAGES / "data" / "page.html").read_text("utf-8")
