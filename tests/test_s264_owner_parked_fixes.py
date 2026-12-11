"""S264 findings parked for the owner and fixed on 11 Dec 2026 as display, consistency or internal fixes: none moves
a rank, the frozen record, the model book's money or a published backtest figure (C04-028, C04-048, C05-027,
C08-041, C08-047, C09-036 with X00-003). C04-004 (a second pending fill's turnover) changes the model book's
cost on such a night, so it waits for the owner with D2-004."""
from __future__ import annotations

import inspect
import re
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.core import config
from src.engine import breadth
from src.engine import indices_page as ip
from src.engine import peer_index as pi
from src.engine import sectors_page as sp
from src.loaders import benchmark_indices as bi
from src.ui.views import dashboard_home_view as dv
from src.ui.views import indices_view as iv
from src.ui.views import portfolio_page as pp
from src.ui.views import sector_view as sv

NOV = pd.Timestamp("2026-11-20")


# ── C09-036, X00-003: the industry board asks the page's five, on the labels the other sections clean ──

def test_c09_036_the_board_asks_the_pages_count_and_cleans_its_labels():
    assert inspect.signature(sv.industry_board).parameters["min_stocks"].default == sp.MIN_STOCKS == 5
    assert not hasattr(sv, "MIN_STOCKS"), "one count on the page, not a second one of two"
    rank = pd.DataFrame({"Symbol": list("ABCDEFGH"),
                         "Industry": ["Metals"] * 4 + [" Metals ", "Solo", "Solo", ""],
                         "Rank": range(1, 9), "3M Return": 0.1, "6M Return": 0.2,
                         "Above 50 EMA": True, "Near 52W High": False})
    board, left = sv.industry_board(rank)
    # " Metals " is the Metals the other sections name: five stocks, on the board (it had four, and a "–").
    assert board["Industry"].tolist() == ["Metals"] and int(board["Stocks"].iloc[0]) == 5
    assert left == ["Solo"], "a group of two is named as too small, not kept on a board no section draws"


# ── C08-041: the typical-stock table colours the share red below the line its sentence uses ──

def _beat_cells(html: str) -> list[str]:
    row = html[html.index("Share beating Nifty Total Market</th>"):]
    row = row[:row.index("</tr>")]
    return re.findall(r'<td class="([^"]*)">', row)


def test_c08_041_one_line_for_the_red_and_the_words():
    typ = {"market": [1, 2, 3, 4], "equal_weight": [1, 2, 3, 4], "median": [1, 2, 3, 4],
           "beat_share": [35.0, 45.0, 39.6, 40.0]}
    html = dv._typical_html(typ, "750")
    assert _beat_cells(html) == ["dh-num dh-b dh-down", "dh-num", "dh-num dh-b dh-down", "dh-num"]
    assert "Only 35% of the 750 beat" in html                      # the sentence's own "Only", the same line
    assert "Only" not in dv._typical_html({**typ, "beat_share": [40.0, 1, 1, 1]}, "750")


# ── C08-047: beta to two places on the Dashboard and the Portfolio tile, as Portfolio's risk tables ──

def test_c08_047_beta_reads_two_places_everywhere():
    assert dv.BETA_PLACES == 2 and pp.BETA_PLACES is dv.BETA_PLACES
    days = pd.bdate_range("2026-11-24", "2026-11-30")
    closes = pd.DataFrame({k: np.linspace(100, 101, len(days)) for k in
                           (bi.TOTAL_MARKET, "nifty50", "midcap150", "smallcap250", "microcap250")}, index=days)
    hist = {"above_50": pd.Series(55.0, index=days), "above_200": pd.Series(60.0, index=days)}
    rr = SimpleNamespace(label="Since the start", beta=0.966, vol=14.04, market_vol=12.96)
    cards = dv._glance(closes, days[-1], hist, SimpleNamespace(exit_days=None, drawdown=None), None, record_risk=rr)
    rows = dict((r[0], r[1]) for r in dict((c[0], c[2]) for c in cards)["The book’s risk"])
    assert rows["Beta, since the start"] == "0.97"                 # read "1.0" beside Portfolio's 0.97
    assert rows["Volatility, a year"] == "14.0% vs 13.0%"          # half up
    src = inspect.getsource(pp)
    assert src.count("_fmt.fixed(rk.beta, BETA_PLACES)") == 2 and "_fmt.fixed(r.beta, BETA_PLACES)" in src


# ── C04-028: Market's 52-week highs and lows ask the site's one minimum, 126 closes ──

def test_c04_028_a_stock_with_126_to_150_closes_can_make_a_new_high():
    assert breadth.extremes_warmup(breadth.YEAR_WINDOW) == config.HIGH_52W_MIN_OBSERVATIONS == 126
    assert breadth.extremes_warmup(126) == 75 and breadth.extremes_warmup(52) == 31
    days = pd.bdate_range("2025-09-01", periods=300)
    px = pd.DataFrame({"OLD": np.linspace(100, 200, len(days)), "NEW": np.linspace(50, 90, len(days))}, index=days)
    px.iloc[:170, 1] = np.nan                                      # 130 closes: past 126, short of the old 151
    counts = breadth.new_extreme_counts(px)["high"]
    assert counts.loc["NEW", "1M"] > 0 and counts.loc["OLD", "1M"] > 0


# ── C04-048: an index's P/E, P/B and yield "now" are the page's session's, never the session before ──

def _frames(late: tuple[str, ...] = (), young: str | None = None) -> ip.Frames:
    idx = pd.bdate_range("2020-01-01", NOV)
    keys = ["nifty_50", "nifty_500", "nifty_total_market", "nifty_smallcap_250"]
    rng = np.random.default_rng(7)
    close = pd.DataFrame({k: 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(idx))) for k in keys}, index=idx)
    pe = pd.DataFrame({k: 20 + rng.normal(0, 1, len(idx)) for k in keys}, index=idx)
    for k in late:
        pe.loc[NOV, k] = np.nan                                    # NSE's P/E for the session not in yet
    if young:
        pe.loc[pe.index < pd.Timestamp("2026-10-01"), young] = np.nan
    names = {"nifty_50": "Nifty 50", "nifty_500": "Nifty 500", "nifty_total_market": "Nifty Total Market",
             "nifty_smallcap_250": "Nifty Smallcap 250"}
    return ip.Frames(close, pe, pe * 0 + 3.0, pe * 0 + 1.2, names, {k: "Broad market" for k in keys})


def test_c04_048_a_late_pe_reads_a_dash_not_the_session_before():
    f = _frames(late=("nifty_50",))
    by = {v.key: v for v in ip.valuation(f)}
    n50, s250 = by["nifty_50"], by["nifty_smallcap_250"]
    assert (n50.pe_now, n50.pct_now, n50.pb_now, n50.dy_now, n50.late) == (None, None, None, None, NOV)
    assert n50.pe_1m is not None and n50.pct_1m is not None        # a month back is on file
    assert s250.late is None and s250.pe_now == pytest.approx(float(f.pe.loc[NOV, "nifty_smallcap_250"]))
    lede = iv.head_lede(n50, s250)
    assert "NSE’s 20 Nov P/E for Nifty 50 is not in yet." in lede and lede.startswith("The Nifty Smallcap 250 trades at")
    assert iv.valuation_headline(n50, s250).startswith("Each index's P/E against its own past")
    vals = list(by.values())
    parts = iv.section_valuation(f, vals, NOV, NOV)
    row = next(r for r in next(p for p in parts if isinstance(p, dv.Chart)).spec["rows"] if r["name"] == "Nifty 50")
    assert row["bar"] is None and row["vals"][2:] == ["–", "–"] and row["read"][4] == ["–", "dividend yield"]
    html = dv.html_of(parts)
    assert "– now: NSE’s 20 Nov P/E for Nifty 50 is not in yet." in html.replace("&#x27;", "'")
    assert "–%" not in html
    assert iv.spread_headline(vals).startswith("Against its own past, the ")
    assert "Nifty 50," not in iv.spread_headline(vals)              # ranked among the indices whose P/E is in


def test_c04_048_a_record_shorter_than_three_months_has_no_3m_figure():
    f = _frames(young="nifty_500")
    v = ip.valuation(f, ("nifty_500",))[0]                          # raised KeyError on pe[None]
    assert (v.pe_3m, v.pct_3m) == (None, None) and v.pe_1m is not None and v.pe_now is not None
    assert dv.indices_glance_rows(f)[0][1].endswith("3M –")


# ── C05-027: the equal-weight level counts a move across a gap once, on the next print ──

def test_c05_027_a_gap_move_counts_on_the_next_print():
    days = pd.bdate_range("2026-11-02", periods=12)
    px = pd.DataFrame({"A": 100.0, "B": 100.0, "C": 100.0}, index=days)
    px.loc[days[2], "B"] = np.nan                                  # one session missing ...
    px.loc[days[3]:, "B"] = 110.0                                  # ... then up 10% on its next print
    px.loc[days[2]:days[7], "C"] = np.nan                          # six missing: past the five-session limit
    px.loc[days[8]:, "C"] = 150.0
    lvl = pi.equal_weight_level(px)
    assert lvl[days[2]] == pytest.approx(1.0)                      # the missing day reads neither a move nor flat
    assert lvl[days[3]] == pytest.approx(1.05)                     # B's 10% with A's 0%: counted (was left out)
    assert lvl.iloc[-1] == pytest.approx(1.05), "a gap past the limit stays out, as the ranking's returns"
