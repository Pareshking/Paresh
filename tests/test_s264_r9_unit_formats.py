"""S264 group 3, unit, scale and formatting (2 Dec code audit). A page figure rounds half away from zero on its
decimal value (glossary 12), takes a true minus (U+2212) and no sign when it reads zero, puts rupees in Indian
grouping, reads "–" when missing, and one run keeps one clock. Each test here fails on the code before this change.

The imports sit inside the tests, so a helper the old code did not have fails one test, not the file."""
from __future__ import annotations

import ast
import inspect
import json
import re
import shutil
import subprocess
import types
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _cells(html: str) -> list[str]:
    return re.findall(r"<td[^>]*>(.*?)</td>", html, flags=re.S)


# ── The header bar (C06-004) ─────────────────────────────────────────────────

def test_the_header_gap_that_reads_zero_has_no_direction_and_shares_round_half_up(monkeypatch):
    from src.core.types import MarketRegime, RegimeData
    from src.ui import components
    fake = MagicMock()
    monkeypatch.setattr(components, "st", fake)
    regime = RegimeData(status=MarketRegime.BEARISH, current_price=22512.5, dma_200=22513.0, distance_pct=-0.04,
                        index_name="Nifty Total Market")
    components.render_header_kpi_bar(regime, 8, 1, 12.5, near_high=1)
    html = re.sub(r"\s+", " ", " ".join(str(c.args[0]) for c in fake.html.call_args_list if c.args))
    assert "Nifty Total Market at its 200D EMA" in html and "0.0% below" not in html
    assert "22,513" in html                      # 22,512.5 half up; Python's round gave 22,512
    assert html.count("(13%)") == 2              # 1 of 8 and 12.5%: half up, not "(12%)"


# ── The Screener row (C06-027, C06-030) ──────────────────────────────────────

def test_the_screener_score_and_failed_filters_round_half_up_with_a_true_minus():
    from src.ui import screener_table as t
    # Binary −0.1245 and −20.45 sit just under the half: Python's format gives −0.124 and −20.4.
    row = {"Symbol": "ABC", "Rank": 9, "CMP": 100.0, "Score": -0.1245, "% 50 EMA": -2.25, "% High": -20.45,
           "Above 50 EMA": False, "Near 52W High": False}
    cells = _cells(t._row_html(row, t.columns_for("Full Quant"), {}))
    text = " ".join(re.sub(r"<[^>]+>", " ", c) for c in cells)
    assert "−0.125" in text and "-0.124" not in text  # Score, three places (C06-030)
    assert "−2.3%" in text                          # below the 50D EMA by 2.25
    assert "−20.5%" in text and "−20%" not in text  # below the 52W high, one decimal: past the 20% line (C06-027)


def test_the_score_reads_the_same_on_the_screener_and_the_stock_page():
    """C06-030: one figure, one precision. RELIANCE read 0.209 on its page and 0.21 on the Screener (3 Dec 2026)."""
    from src.ui import formats as f, screener_table as t
    assert f.SCORE_PLACES == 3
    row = {"Symbol": "ABC", "Rank": 9, "CMP": 100.0, "Score": 0.2094, "Above 50 EMA": True, "Near 52W High": True}
    cells = _cells(t._row_html(row, t.columns_for("Full Quant"), {}))
    assert "0.209" in " ".join(cells)               # the stock page's note: test_s203_stock_guide ("1.973")


# ── The shared table renderer (C07-006) ──────────────────────────────────────

def test_the_table_renderer_rounds_half_up_and_takes_the_arrow_from_the_rounded_figure(monkeypatch):
    from src.ui import theme
    cap: dict[str, str] = {}
    monkeypatch.setattr(theme, "st", types.SimpleNamespace(iframe=lambda html, height=None: cap.setdefault("html", html),
                                                           info=lambda *a, **k: None))
    theme.render_saas_table(pd.DataFrame({"Rank Δ": [2.5, 0.4, -0.4], "Sharpe": [-0.145, 1.005, 0.0],
                                          "Stocks": [12.5, 1.0, 2.0]}))
    cells = _cells(cap["html"])
    assert cells[0] == '<span class="badge-pill badge-green">▲ 3</span>'
    assert cells[3] == cells[6] == '<span class="badge-pill badge-neutral">– 0</span>'   # 0.4 and −0.4 read 0
    assert cells[1] == "−0.15" and cells[4] == "1.01"
    assert cells[2] == "<strong>13</strong>"


# ── Configuration: one clock, labelled (C01-020 display half, C02-008 display half) ──

def test_a_sync_stamp_without_a_zone_is_read_as_utc_and_shown_in_ist():
    from src.ui.views import config_view as cv
    assert f"{cv._sync_time_ist('2026-12-02T14:33:10.5', None):%-d %b %Y %H:%M}" == "2 Dec 2026 20:03"
    assert f"{cv._sync_time_ist(None, '02 Dec 2026, 14:33'):%H:%M}" == "20:03"
    assert f"{cv._sync_time_ist('2026-12-02T20:03:00+05:30', 'x'):%H:%M}" == "20:03"
    assert cv._sync_time_ist(None, None) is None and cv._sync_time_ist("not a time", "nor this") is None


def test_the_configuration_times_say_ist():
    src = (ROOT / "src" / "ui" / "views" / "config_view.py").read_text(encoding="utf-8")
    dialog = src[src.index("def _index_files_dialog("):src.index("def _spike_sessions_dialog(")]
    assert "tz=INDIA_TZ" in dialog and "IST" in dialog
    sync = src[src.index("def _section_data_sync("):]
    assert "_sync_time_ist(" in sync and "IST" in sync


# ── Backtest (C08-017, C08-018, C08-019) ─────────────────────────────────────

def test_the_backtest_figures_take_the_shared_formats():
    from src.ui.views import backtest_view as bv
    assert bv._pc(0.0185) == "1.9%" and bv._pcs(0.0185) == "+1.9%" and bv._pts(-0.0185) == "−1.9 pts"
    assert bv._ahead_by(0.0185, 1) == "ahead by 1.9" and bv._ahead_by(0.0004, 1) == "level"
    assert bv._rupees(123456) == "₹1,23,456"
    assert bv._count(123456, "month") == "1,23,456 months"
    assert bv._ratio(-0.145) == "−0.15" and bv._ratio(float("nan")) == "–" and bv._ratio(None) == "–"


# ── Sectors (C05-041) ────────────────────────────────────────────────────────

def test_the_sector_views_turn_a_share_into_its_percent_exactly():
    from src.engine import sectors_page as sp
    assert sp._r(0.0705) == 7.1          # 0.0705 * 100 is 7.049999999999999
    assert sp._r(0.0185, 2) == 1.85 and sp._r(-0.0125) == -1.3
    assert sp._r(None) is None and sp._r(float("nan")) is None


# ── The stock page (C06-030, C08-037, C09-032) ───────────────────────────────

def test_the_stock_lede_reads_the_twelve_months_as_the_returns_table_does():
    from src.ui import stock_lines as sl
    text = sl.lede({"CMP": 100.0, "12M Return": 0.0705, "52W High Date": "", "Market Cap (Cr)": 99999.6},
                   pd.Timestamp("2026-12-02"), 0.0185)
    assert "Up 7.1% over 12 months, against up 1.9% for Nifty Total Market." in text
    assert text.endswith("Market cap ₹1.00 lakh Cr.")


def test_the_market_cap_form_is_chosen_on_the_rounded_figure():
    from src.ui import stock_lines as sl
    assert sl.market_cap(99999.6) == "₹1.00 lakh Cr"
    assert sl.market_cap(29944.4) == "₹29,944 Cr" and sl.market_cap(123450) == "₹1.23 lakh Cr"
    assert sl.market_cap(float("nan")) == "–" and sl.market_cap(None) == "–"


def test_the_holding_weight_rounds_half_up():
    from src.ui import stock_lines as sl
    lead, rest = sl.holding_sentence(True, sl.Holding(shares=None, weight=2.25, entry=None, entry_price=None, ret=None))
    assert "2.3% of the book" in rest


def test_the_results_table_colours_and_rounds_at_the_place_it_shows():
    from src.engine.earnings_review import Quarter, Results
    from src.ui.views import stock_view as sv
    q = Quarter(end=pd.Timestamp("2026-09-30"), label="Q2 FY27",
                values={"sales": 2.5, "profit": -0.4, "net_profit": 1234.5, "eps": 1.0},
                growth={"sales": 0.04, "profit": 0.06, "net_profit": 5.0, "eps": None})
    html = "".join(sv.results_html(Results(symbol="ABC", lender=False, basis="consolidated",
                                           read=pd.Timestamp("2026-11-30"), quarters=[q])))
    assert "on sales unchanged." in html                        # +0.04% reads 0.0: no "up 0.0%"
    row = re.search(r"<tbody>(.*?)</tbody>", html, flags=re.S).group(1)
    cells = re.findall(r'<td class="([^"]*)">(.*?)</td>', row)
    assert cells[0][1] == "3" and cells[2][1] == "0" and cells[4][1] == "1,235"   # half up; no minus on −0.4
    assert "up" not in cells[1][0].split() and "up" in cells[3][0].split()       # +0.04% plain, +0.06% green


def test_the_stock_tone_follows_the_shown_figure():
    from src.ui.views import stock_view as sv
    assert sv._num_cls(0.04, fraction=False) == "" and sv._num_cls(-0.04, fraction=False) == ""
    assert sv._num_cls(0.06, fraction=False) == "up" and sv._num_cls(-0.0006) == "down"


# ── Portfolio (C09-005, C09-006) ─────────────────────────────────────────────

def test_the_capture_word_and_the_held_days_round_half_up():
    from src.ui.views import portfolio_page as pp
    assert pp.capture_word(100.5, "Rises", "good") == "Rises more on good days"   # "101%" on the tile
    assert pp.capture_word(100.4, "Rises", "good") == "Rises as much on good days"
    assert pp._days(58.5) == "59" and pp._days(None) == "–"


def test_the_table_under_the_growth_chart_rounds_the_unrounded_figures_once():
    from src.ui.views import portfolio_page as pp
    days = pd.date_range("2026-01-01", periods=3, freq="D")
    p = types.SimpleNamespace(equity=pd.Series([100.0, 99.2463, 98.0], index=days),
                              market=pd.Series([10.0, 10.1, 10.0], index=days), mom=pd.Series([5.0, 5.0, 5.1], index=days))
    chart, exact = pp.growth_spec(p), pp.growth_spec(p, raw=True)
    assert chart["book"][1] == 99.25 and exact["book"][1] == pytest.approx(99.2463)
    src = inspect.getsource(pp.section_equity)
    assert "growth_spec(p, raw=True)" in src and 'zip(exact["dates"], exact["book"]' in src


def _foot(rows: list[dict], as_of: str = "2026-12-01") -> dict:
    """holdings_spec's foot for a made-up book: `rows` overrides one holding's fields each."""
    from src.ui.views import portfolio_page as pp
    from tests.test_portfolio_no_prior_close import _holding
    table = pd.DataFrame([{**_holding(f"S{i}", 0.0), **r} for i, r in enumerate(rows)])
    rank = pd.DataFrame([{"Symbol": s, "Rank": i + 1, "% 50 EMA": 5.0, "% High": -3.0, "Industry": "Banks"}
                         for i, s in enumerate(table["Symbol"])])
    p = types.SimpleNamespace(table=table, rank_df=rank, cfg={"high_pct": 0.80, "buffer_n": 40}, industry_state={},
                              trails={}, sizes={}, meta={}, as_of=pd.Timestamp(as_of))
    return pp.holdings_spec(p)["foot"]


def test_the_holdings_foot_is_the_rows_day_over_what_was_held_overnight():
    """S264 C09-006: a holding bought at today's close reads ₹0 and 0.0% in its row, so it is out of the foot's base
    too. Before, the foot's % took its whole day's move while its ₹ did not (the audit's fill night: +1.7% against
    the header's +0.9%)."""
    kept = {"Entry Date": "2026-11-03", "Previous Value (₹)": 1000.0, "Day P&L (₹)": 20.0}
    new = {"Entry Date": "2026-12-01", "Previous Value (₹)": 1000.0, "Day P&L (₹)": 0.0, "Current Value (₹)": 1100.0}
    foot = _foot([kept, new])
    assert foot["dayr"] == 20.0 and foot["day"] == pytest.approx(2.0)        # ₹20 on ₹1,000 held overnight
    # Every row bought tonight: no move yet, a flat day, as each row reads.
    assert _foot([new, new])["day"] == 0.0 and _foot([new, new])["dayr"] == 0.0
    # A normal day: every holding held overnight, the same as the rows' own sum over their base.
    assert _foot([kept, {**kept, "Day P&L (₹)": -10.0}])["day"] == pytest.approx(0.5)


def test_a_holdings_foot_without_a_base_reads_a_dash_not_a_flat_day():
    no_close = {"Previous Value (₹)": float("nan"), "Day P&L (₹)": float("nan")}
    assert _foot([no_close, no_close])["day"] is None
    assert _foot([{"Value at Rebalance (₹)": 0.0}])["since_fill"] is None
    js = (ROOT / "static" / "dash_charts.js").read_text(encoding="utf-8")
    assert "${F.day == null ? '–' : sg(F.day) + '%'}" in js
    assert "${F.since_fill == null ? '–' : sg(F.since_fill) + '%'}" in js


# ── The qualified list (C09-021) ─────────────────────────────────────────────

def test_the_industry_shares_round_half_up():
    from src.ui.views import qualified_view as qv
    rows = qv.industry_rows(pd.DataFrame({"Industry": ["Alpha"] * 7 + ["Beta"]}))
    assert [r[2] for r in rows] == ["7 · 88%", "1 · 13%"]          # 12.5% reads 13, not 12
    line = qv.concentration_line(pd.DataFrame({"Industry": ["Alpha"] * 3 + ["Beta"] * 2 + ["C", "D", "E"]}))
    assert line == "Alpha and Beta hold 63% of the list."           # 62.5%


# ── The Market page (C09-022, C09-024) ───────────────────────────────────────

def test_the_market_sentence_rounds_half_up():
    from src.ui.views import market_view as mv
    days = pd.to_datetime(["2026-12-01", "2026-12-02"])
    text = mv.today_sentence(pd.DataFrame({"50D": [40.0, 12.5], "200D": [50.0, 87.5]}, index=days), None)
    assert text == "On 2 Dec, 13% of the stocks are above their 50D EMA and 88% above their 200D."


def test_a_session_with_no_count_draws_no_bar_and_is_not_zero(monkeypatch):
    from src.ui import dash_charts
    from src.ui.views import market_view as mv
    got = {}
    monkeypatch.setattr(dash_charts, "render", lambda kind, spec, **kw: got.update(spec))
    days = pd.to_datetime(["2026-12-01", "2026-12-02"])
    mv._highs_lows_chart(pd.DataFrame({"New Highs": [1.25, None], "New Lows": [2.0, None]}, index=days), False)
    assert got["values"] == [1.3, None]                              # half up; missing stays missing
    assert [a[1] for a in got["also"]] == [-2.0, None]
    json.dumps(got)                                                  # None is valid JSON; NaN would not be


# ── The Indices page (C08-053, the rounding half) ────────────────────────────

def test_every_index_percentile_and_ratio_rounds_half_up():
    from src.ui import formats as _fmt
    from src.ui.views import indices_view as iv
    # The page's one ordinal, formats.ordinal (S264 C09-031, C08-055: indices_view's own copy went).
    assert iv._fmt.ordinal is _fmt.ordinal
    assert _fmt.ordinal(80.5) == "81st" and _fmt.ordinal(11.5) == "12th" and _fmt.ordinal(2.4) == "2nd"
    head = iv.value_history_head("Nifty 50", 21.25, 80.5, 3.125, 1.25)
    assert head.startswith("Nifty 50: P/E 21.3, P/B 3.13, dividend yield 1.3%; its P/E is higher than on 81% of days")


# ── The Dashboard (C08-037, C08-030) ─────────────────────────────────────────

def test_the_dashboard_signs_a_share_exactly_and_writes_crore_by_the_glossary():
    from src.ui.views import dashboard_home_view as dh
    assert dh.sg(0.0185, unit="%", fraction=True) == "+1.9%"          # 0.0185 * 100 read +1.8%
    assert dh.cr(99600) == "+₹1.00 lakh Cr" and dh.cr(2500) == "+₹3,000 Cr" and dh.cr(0.3) == "₹0 Cr"
    assert dh.cr(float("nan")) == "–"


def test_the_flows_table_and_bars_use_indian_grouping_and_half_up():
    from src.ui.views import dashboard_home_view as dh
    flows = inspect.getsource(dh.section_flows)
    assert '[[m, _fmt.grouped(v), "–" if not a else _fmt.grouped(a[1])]' in flows
    bars = inspect.getsource(dh._fpi_bars)
    assert "round(float(v))" not in bars and "round(dii[p][0])" not in bars
    glance = inspect.getsource(dh._glance)
    assert 'sg(risk.drawdown, unit="%", fraction=True)' in glance


# ── No bare float format left where these findings were (C06-014, C06-018, C08-002, C09-005 ...) ──

# The functions this change moved to src/ui/formats: none of them may write a figure with Python's
# `:.Nf` / `:.0%` (half to even on the binary value) or round() again. A CSS width (style="width:…%") is not a
# figure a reader sees, and is left out.
MOVED = {
    "src/ui/components.py": ["render_header_kpi_bar"],
    "src/ui/theme.py": ["render_saas_table", "_body_cell"],   # the cells moved to _body_cell (S264 C07-007)
    "src/ui/stock_lines.py": ["holding_sentence", "tiles", "market_cap", "lede"],
    "src/ui/views/actions_page.py": ["section_after", "section_buy"],
    "src/ui/views/backtest_view.py": ["_ratio", "_rupees", "_pc", "_pcs", "_pts", "_count", "periods_parts"],
    "src/ui/views/dashboard_home_view.py": ["cr", "section_flows"],
    "src/ui/views/indices_view.py": ["_young_row", "section_every", "value_history_head"],
    "src/ui/formats.py": ["ordinal"],          # indices_view._ord, moved here (S264 C09-031)
    "src/ui/views/market_view.py": ["_by_index_rows", "_highs_lows_chart", "today_sentence"],
    "src/ui/views/portfolio_page.py": ["_days", "capture_word", "corr_parts", "section_equity", "section_exposure",
                                       "section_trades_top"],
    "src/ui/views/qualified_view.py": ["industry_rows", "concentration_line"],
    "src/ui/views/stock_view.py": ["_num_cls", "results_html"],
    "src/ui/lw_chart.py": ["_value"],
}
BARE = re.compile(r":[+,]?\.\d+f\}|:\.0%\}|\bround\(")


@pytest.mark.parametrize("path", sorted(MOVED))
def test_no_bare_float_format_is_left_in_the_moved_functions(path):
    src = (ROOT / path).read_text(encoding="utf-8")
    found = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in MOVED[path]:
            body = re.sub(r'style="[^"]*"', "", ast.get_source_segment(src, node) or "")
            if BARE.search(body):
                found[node.name] = BARE.findall(body)
    assert not found
    assert {n.name for n in ast.parse(src).body if isinstance(n, ast.FunctionDef)} >= set(MOVED[path])


# ── One clock for the S198 measurement (C12-028) ─────────────────────────────

def test_the_s198_run_reads_one_clock(monkeypatch):
    from scripts import s198_measure as sm
    monkeypatch.setattr(sm, "ist_today", lambda: date(2026, 12, 3))
    assert sm.window_end() == date(2026, 12, 2)
    src = (ROOT / "scripts" / "s198_measure.py").read_text(encoding="utf-8")
    assert "date.today()" not in src and "datetime.now(" not in src


# ── R2 report sizes in decimal megabytes (C12-011) ───────────────────────────

def test_r2_reports_count_decimal_megabytes_from_one_helper():
    from scripts import r2_inventory, r2_retention
    from src.storage import r2
    assert r2.megabytes(1_500_000) == "1.5 MB" and r2.megabytes(10 * 10**9) == "10,000.0 MB"
    assert r2_inventory._mb is r2.megabytes and r2_retention._mb is r2.megabytes


# ── The page audit's wider rules (C11-019) ───────────────────────────────────

@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_number_audit_flags_the_forms_the_house_rules_forbid():
    s = (ROOT / "scripts" / "number_format_audit.mjs").read_text(encoding="utf-8")
    rules = s[s.index("const MON = "):s.index("const SIZES = ")]
    bad = {"₹123,456": "1 ₹ grouped in threes", "Nifty –3.2%": "4 dash as minus", "(—1.5 pts)": "4 dash as minus",
           "a −0.0% day": "4 sign on a zero", "+0.0 pts": "4 sign on a zero", "x\tN/A\ty": "5 missing as nan/None",
           "x\t-\ty": "5 missing as nan/None", "on 20-Nov-2026": "3 date format", "on 20 November 2026": "3 date format"}
    good = ["₹1,23,456", "₹12,34,567", "₹12,345", "2010–17", "20–30%", "−0.1%", "+10.0%", "26,172.45", "20 Nov 2026",
            "Sep 2023 – 2024", "+0.1 pts", "A–Z", "−3.2%"]
    code = rules + ("const run = t => Object.entries(RULES).filter(([k, f]) => (f(t) || []).length).map(([k]) => k);"
                    f"console.log(JSON.stringify([{json.dumps(list(bad))}.map(run), {json.dumps(good)}.map(run)]))")
    out = subprocess.run([shutil.which("node"), "-e", code], capture_output=True, text=True, check=True).stdout
    flagged, clean = json.loads(out)
    assert [rule in got for rule, got in zip(bad.values(), flagged)] == [True] * len(bad)
    assert clean == [[]] * len(good)


def test_fixed_and_signed_read_a_dash_for_nan_and_infinity():
    """Pages that moved from f-strings to formats.fixed / signed (S264 r9) must not crash on a non-finite value:
    Decimal raises InvalidOperation when it compares or rounds NaN or infinity."""
    from src.ui import formats as f
    for v in (float("nan"), float("inf"), float("-inf")):
        assert f.fixed(v, 2) == f.DASH
        assert f.fixed(v, 1, fraction=True) == f.DASH
        assert f.signed(v) == f.DASH
    assert f.fixed(-0.04, 1) == "0.0" and f.signed(0.05) == "+0.1"
