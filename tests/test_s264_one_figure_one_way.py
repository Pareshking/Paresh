"""S264 package 4a (2 Dec 2026 code audit): one figure shown two ways on the same site.

Each test fails on the code before the fix and passes after it (docs/archive/S264/ALL_FINDINGS.tsv):

* C08-001  Actions' Hold cushions are amber at exit_watch's own Watch margins, not a retyped 0.03.
* C09-003  Portfolio tests "% 50 EMA" / "% High" against the sell-rule lines unrounded, with the engine's flags.
* C08-035  the Dashboard's month chart and its table round once, as the tile above them does.
* C09-035  Sectors' "Inside each sector" rows round a share as the heading above them does.
* C09-039  the Screener's "What moved" 1M return is formats.pct, as the ranking table's column.
* C06-026  the Screener phone list's 3M figure is formats.pct, as the desktop column.
* C07-001  the framed tables' click-to-sort reads the house minus, the level dash and dates.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as N

import pandas as pd
import pytest

from src.engine import exit_watch as xw
from src.engine import sectors_page as sp
from src.engine.exit_watch import assess, qualified_ranks
from src.ui import formats
from src.ui import screener_table as stt
from src.ui import theme
from src.ui.views import actions_page as ap
from src.ui.views import dashboard_home_view as dv
from src.ui.views import portfolio_page as pp
from src.ui.views import ranking_view as rv
from src.ui.views import sector_view as sv

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")
KIT = (ROOT / "static" / "dash_charts.js").read_text(encoding="utf-8")


def _node(script: str) -> str:
    return subprocess.run([NODE, "-e", script], capture_output=True, text=True, check=True).stdout


# ── C08-001: Actions' Hold cushions ─────────────────────────────────────────

def _rank_row(sym, rank, ema=10.0, high=-2.0, above=True, near=True):
    return {"Symbol": sym, "Rank": rank, "% 50 EMA": ema, "% High": high, "Above 50 EMA": above,
            "Near 52W High": near, "CMP": 100.0, "Industry": "Banks", "Short History": "No", "Data Gap": ""}


def _hold_plan(rank_df: pd.DataFrame, holds: list[str]) -> ap.Plan:
    nov = pd.Timestamp("2026-11-20")
    return ap.Plan(source="Model book", as_of=nov, check=pd.Timestamp("2026-11-30"), fill=pd.Timestamp("2026-12-01"),
                   sessions=6, holiday_note="", sells=[], buys=[], holds=holds, next_in_line=[],
                   weights=pd.Series(dtype=float), assess=assess(rank_df, holds), trails={},
                   qrank=qualified_ranks(rank_df), rank_df=rank_df, value=1e7)


def _cushion_cells(html: str, sym: str) -> tuple[str, str]:
    """The classes of a Hold row's two cushion cells ("To 50D EMA", "To −20% from 52W high")."""
    row = re.search(rf'<tr><th scope="row"><a [^>]*>{sym}</a>(?:(?!</tr>).)*</tr>', html, re.S).group(0)
    cells = re.findall(r'<td class="dh-num ?([^"]*)">([^<]*%|–)</td>', row)
    return cells[0][0].strip(), cells[1][0].strip()


def test_c08_001_hold_cushions_use_exit_watchs_margins():
    # A 4% fall reaches the −20% line: inside WATCH_HIGH_CUSHION (5%), so exit_watch says "Watch"; the cell was not
    # amber because the page tested a retyped 0.03. The same 4% to the 50D EMA is outside WATCH_EMA_CUSHION (3%).
    mid = (xw.WATCH_EMA_CUSHION + xw.WATCH_HIGH_CUSHION) / 2
    high_at = (0.8 / (1 - mid) - 1) * 100          # "% High" whose fall to the −20% line is `mid`
    ema_at = (1 / (1 - mid) - 1) * 100             # "% 50 EMA" whose fall to the EMA is `mid`
    rd = pd.DataFrame([_rank_row("HI", 1, high=high_at), _rank_row("EM", 2, ema=ema_at)])
    p = _hold_plan(rd, ["HI", "EM"])
    a = p.assess.set_index("Symbol")
    assert a.loc["HI", "status"] == xw.WATCH and a.loc["EM", "status"] == xw.CLEAR
    html = "".join(ap.section_hold(p))
    assert _cushion_cells(html, "HI") == ("", "dh-watch")      # the Status column's "Watch", the cell agrees
    assert _cushion_cells(html, "EM") == ("", "")              # 4.0% to the EMA is clear, as exit_watch says


def test_c08_001_no_retyped_margin_in_the_hold_cells():
    src = (ROOT / "src" / "ui" / "views" / "actions_page.py").read_text(encoding="utf-8")
    body = src[src.index("def section_hold("):src.index("def footer(")]
    assert "< 0.03" not in body and "< 0.05" not in body
    assert "WATCH_EMA_CUSHION" in body and "WATCH_HIGH_CUSHION" in body


# ── C09-003: Portfolio's holdings against the sell-rule lines ───────────────

def _holding(sym: str) -> dict:
    return {"Symbol": sym, "Sector / Industry": "Banks", "Company": f"{sym} Ltd", "Entry Date": "2026-11-03",
            "Holding Days": 20, "Shares": 10, "Entry Price": 100.0, "Current Price": 110.0, "Current Value (₹)": 1100.0,
            "Weight %": 5.0, "Day P&L %": 0.1, "P&L since Rebalance (₹)": 100.0, "Return since Entry %": 10.0,
            "Previous Value (₹)": 1099.0, "Value at Rebalance (₹)": 1000.0, "Day P&L (₹)": 1.0}


# On each side of a line, as the engine reads them: 19.96% and exactly 20% below the high are kept (price >= 0.8 x
# high); at the 50D EMA is not above it (price > EMA) and is sold. The page's own test (rounded to 1 dp, then
# "<= −20" and "< 0") read KEEP, LINE, AT_EMA and UNDER the other way: 3 past the high and none below the EMA.
EDGE = {"KEEP": dict(high=-19.96, near=True), "LINE": dict(high=-20.0, near=True),
        "PAST": dict(high=-20.04, near=False), "AT_EMA": dict(ema=0.0, above=False), "UNDER": dict(ema=-0.04, above=False)}


def _holdings_page() -> N:
    rd = pd.DataFrame([_rank_row(s, i + 1, **kw) for i, (s, kw) in enumerate(EDGE.items())])
    return N(table=pd.DataFrame([_holding(s) for s in EDGE]), rank_df=rd, cfg={"high_pct": 0.80, "buffer_n": 40},
             industry_state={}, trails={}, sizes={}, meta={})


def test_c09_003_counts_follow_the_engines_rules_not_the_rounded_figure():
    spec = pp.holdings_spec(_holdings_page())
    out = {r["s"]: (r["ema_out"], r["hi_out"]) for r in spec["rows"]}
    assert out == {"KEEP": (False, False), "LINE": (False, False), "PAST": (False, True),
                   "AT_EMA": (True, False), "UNDER": (True, False)}
    assert spec["foot"]["past_high"] == 1 and spec["foot"]["below_ema"] == 2
    # The same as Actions' "Sold if unchanged" reasons, from the same function.
    a = assess(_holdings_page().rank_df, list(EDGE)).set_index("Symbol")
    assert [s for s in EDGE if a.loc[s, "status"] == xw.SELL] == ["PAST", "AT_EMA", "UNDER"]


def test_c09_003_figures_go_to_the_page_unrounded():
    rows = {r["s"]: r for r in pp.holdings_spec(_holdings_page())["rows"]}
    assert rows["KEEP"]["hi"] == -19.96 and rows["UNDER"]["ema"] == -0.04


def _holdings_html(spec: dict) -> str:
    """R.holdings drawn in node on a stub frame: the table's HTML."""
    script = ("globalThis.window = globalThis; window.parent = window;\n"
              "const hold = {innerHTML: '', querySelectorAll: () => []};\n"
              "const card = {querySelector: s => s === '.hold' ? hold : null, querySelectorAll: () => []};\n"
              "globalThis.document = {getElementById: () => card, documentElement: {}, querySelector: () => null};\n"
              "globalThis.getComputedStyle = () => ({getPropertyValue: () => ''});\n"
              + KIT + f"\nDashCharts.render('holdings', {json.dumps(spec)});\nconsole.log(JSON.stringify(hold.innerHTML));")
    return json.loads(_node(script))


@needs_node
def test_c09_003_the_page_colours_rows_from_the_engines_flags():
    html = _holdings_html(pp.holdings_spec(_holdings_page()))
    body = html.split("<tbody>")[1].split("</tbody>")[0]
    cells = {re.search(r'class="sym">(\w+)<', r).group(1): re.findall(r'<td class="num ([^"]*)">([^<]*)</td><td class="num ([^"]*)">([^<]*)</td><td class="rk">', r)[0]
             for r in body.split("</tr>") if 'class="sym"' in r}
    # (EMA cell class, EMA text, high cell class, high text)
    assert cells["LINE"] == ("", "+10.0%", "watch", "−20.0%")          # at the line is not past it: amber, not red
    assert cells["KEEP"] == ("", "+10.0%", "watch", "−20.0%")
    assert cells["PAST"] == ("", "+10.0%", "down b", "−20.0%")
    assert cells["AT_EMA"][:2] == ("down b", "0.0%") and cells["UNDER"][:2] == ("down b", "0.0%")
    assert "1 past −20%" in html and "2 below" in html


# ── C08-035: the Dashboard's month, rounded once ────────────────────────────

def _book(book, market, mom):
    from src.engine import dashboard_insights as di
    return di.BookMonth(book_mtd=book, market_mtd=market, book_ytd=None, market_ytd=None, months_ahead=0, months=0,
                        behind_months=[], momentum_mtd=mom, momentum_ytd={}, ahead_of_momentum=0, level_with_momentum=0)


# The audit's cases: each rounds one way once and the other way after a 2 dp round first.
BOOK, MARKET, MOM = 1.245, 2.0475, -0.346


def test_c08_035_the_month_chart_and_table_take_the_unrounded_figures():
    parts = dv.section_book(_book(BOOK, MARKET, {"nifty500_mom50": MOM}), None, None, pd.Timestamp("2026-11-20"))
    spec = next(p.spec for p in parts if isinstance(p, dv.Chart) and p.kind == "month")
    assert spec["values"]["cur"] == [MARKET, BOOK, MOM]
    html = dv.html_of(parts)
    tile = re.search(r'<span class="dh-k-l">The book, month so far · Nov</span><span class="dh-k-v ?">([^<]+)<', html)
    table = dict(re.findall(r"<tr><td>([^<]+)</td><td>([^<]+)</td></tr>", html.split("Show the table")[1]))
    assert table["The book"] == f"{formats.signed(BOOK)}%" == "+1.2%"            # was +1.3% (1.245 -> 1.25 -> 1.3)
    assert table["Nifty Total Market"] == f"{formats.signed(MARKET)}%" == "+2.0%"  # was +2.1%
    assert table["Nifty500 Momentum 50"] == "−0.3%"                              # was −0.4%
    assert tile.group(1) == "+1.2%"                                              # the tile, which rounded once


@needs_node
def test_c08_035_the_chart_rounds_the_spec_once_as_the_tile_does():
    kit = KIT[KIT.index("const rnd = "):KIT.index("\n", KIT.index("const sg = "))]
    parts = dv.section_book(_book(BOOK, MARKET, {"nifty500_mom50": MOM}), None, None, pd.Timestamp("2026-11-20"))
    cur = next(p.spec for p in parts if isinstance(p, dv.Chart) and p.kind == "month")["values"]["cur"]
    shown = json.loads(_node(kit + f"\nconsole.log(JSON.stringify({json.dumps(cur)}.map(v => sg(v))));"))
    assert shown == [dv.sg(MARKET), dv.sg(BOOK), dv.sg(MOM)] == ["+2.0", "+1.2", "−0.3"]


# ── C09-035: Sectors, one share one way in one section ──────────────────────

def _inside(shares, rank):
    parts = sv.section_inside(None, shares, pd.DataFrame(), rank, lambda s: s, "sector")
    return parts[0], next(p.spec for p in parts if isinstance(p, dv.Chart))


def test_c09_035_the_rows_round_a_share_as_the_heading_does():
    # 5 of 8 stocks: 62.5%. The heading read 63% (half up), the row 62% (Python's round, half to even).
    shares = [sp.Share("All ranked stocks", 750, 40.0, 37.0, 47.0), sp.Share("Auto", 8, 37.5, 12.5, 62.5),
              sp.Share("IT", 8, 30.0, 40.0, 20.0)]
    rank = pd.DataFrame({"Symbol": list("ABCDEFGH"), "Industry": "Auto", "3M Return": [0.0125] * 8,
                         "Above 50 EMA": [True] * 5 + [False] * 3, "Near 52W High": [True] * 3 + [False] * 5})
    head, spec = _inside(shares, rank)
    assert "Auto has the most, " in head and ">63%<" in head
    auto = next(r for r in spec["rows"] if r["name"] == "Auto")
    assert (auto["t"]["now"], auto["t"]["b3"], auto["t"]["b1"]) == ("63%", "38%", "13%")    # were 62%, 38%, 12%
    ref = spec["rows"][0]
    assert ref["t"]["ema50"] == "63%" and ref["t"]["near"] == "38%"                        # 5 and 3 of 8; were 62%, 38%
    assert ref["t"]["med3"] == formats.pct(0.0125) == "+1.3%"                              # was +1.2% (1.25 -> 1.2)
    assert auto["v"]["now"] == 62                                                          # the bar and the sort keep _r


# ── C09-039: the Screener's "What moved" ────────────────────────────────────

def test_c09_039_what_moved_formats_the_1m_return_as_the_ranking_table():
    out = []
    df = pd.DataFrame({"Symbol": ["A", "B", "C", "D"], "Rank": [1, 2, 60, 70], "Rank (-1M)": [170, 2, 3, 80],
                       "Industry": "Banks", "1M Return": [0.1235, -0.0004, 0.0705, -0.0245]})
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(rv.st, "html", out.append)
        rv.render_top50_changes(df, pd.DataFrame({"A": 1.0}, index=pd.bdate_range("2026-08-03", "2026-11-20")))
    # Each row's last cell, the 1M return: (class, text) by symbol.
    last = re.findall(r'target="_self">(\w)</a>(?:(?!</tr>).)*<td class="([^"]*)">([^<]*)</td></tr>', out[0], re.S)
    cells = {s: (c, t) for s, c, t in last}
    assert set(cells) >= {"A", "D"}, "What moved lost a mover; update this test"
    assert cells["A"] == ("pos", stt._pct_cell(0.1235)[1]) == ("pos", "+12.4%")     # was +12.3%
    assert cells["D"] == ("neg", stt._pct_cell(-0.0245)[1]) == ("neg", "−2.5%")


# ── C06-026: the Screener's phone list ──────────────────────────────────────

def _screener_row(r3: float) -> dict:
    return {"Symbol": "AAA", "Rank": 1, "CMP": 100.0, "Score": 2.0, "Qualified Rank": 1, "Held": False,
            "Above 50 EMA": True, "Near 52W High": True, "% 50 EMA": 4.0, "% High": -3.0, "Volume": "Normal",
            "3M Return": r3}


# The phone list read +7.0%, −7.0% and −0.0% for these; −0.0245 read −2.5% both ways (a control).
@pytest.mark.parametrize("r3, want", [(0.0705, "+7.1%"), (-0.0705, "−7.1%"), (-0.0004, "0.0%"), (-0.0245, "−2.5%")])
def test_c06_026_phone_list_3m_is_the_desktop_columns_figure(r3, want):
    html = stt.table_html(pd.DataFrame([_screener_row(r3)]), None, "Full Quant (35)")
    phone = re.search(r'<span class="m-only[^"]*">([^<]*) 3M</span>', html).group(1)
    assert phone == stt._pct_cell(r3)[1] == formats.pct(r3) == want


# ── C07-001: the framed tables' click-to-sort ───────────────────────────────

def _saas_script(monkeypatch, df: pd.DataFrame) -> tuple[str, list[str]]:
    """The sort script render_saas_table writes, and each body cell's text in its first column."""
    out = []
    monkeypatch.setattr(theme.st, "iframe", lambda html, **kw: out.append(html))
    theme.render_saas_table(df)
    html = out[0]
    script = html[html.index("<script>") + 8:html.index("</script>")]
    rows = re.findall(r'<tr class="screener-row">(.*?)</tr>', html, re.S)
    texts = [re.sub(r"<[^>]+>", "", re.search(r"<td[^>]*>(.*?)</td>", r, re.S).group(1)).strip() for r in rows]
    return script, texts


def _sorted_asc(script: str, texts: list[str]) -> list[str]:
    """Click the first heading once (ascending) on a stub page; the cell texts in the order the rows come back."""
    stub = ("let ready; const out = [];\n"
            f"const rows = {json.dumps(texts)}.map(t => ({{t, children: [{{innerText: t, querySelector: () => null}}]}}));\n"
            "const th = {addEventListener: (e, f) => { th.click = f; }, querySelector: () => null, setAttribute() {},"
            " removeAttribute() {}, appendChild() {}};\n"
            "const tbody = {querySelectorAll: () => rows, appendChild: r => out.push(r.t)};\n"
            "const table = {querySelectorAll: () => [th], querySelector: () => tbody};\n"
            "globalThis.document = {addEventListener: (e, f) => { ready = f; }, querySelector: () => table,"
            " createElement: () => ({})};\n")
    return json.loads(_node(stub + script + "\nready(); th.click(); console.log(JSON.stringify(out));"))


@needs_node
def test_c07_001_negative_cells_sort_as_numbers(monkeypatch):
    script, texts = _saas_script(monkeypatch, pd.DataFrame({"Return %": [0.02, -0.03, 0.01, -0.105, 0.0]}))
    assert texts == ["+2.0%", "−3.0%", "+1.0%", "−10.5%", "0.0%"]          # formats.pct: the house minus
    assert _sorted_asc(script, texts) == ["−10.5%", "−3.0%", "0.0%", "+1.0%", "+2.0%"]


@needs_node
def test_c07_001_rupees_below_zero_sort_as_numbers(monkeypatch):
    script, texts = _saas_script(monkeypatch, pd.DataFrame({"Value": [1200.0, -954.0, -30.0, 30.0]}))
    assert texts == ["₹1,200", "−₹954", "−₹30", "₹30"]
    assert _sorted_asc(script, texts) == ["−₹954", "−₹30", "₹30", "₹1,200"]


@needs_node
def test_c07_001_the_level_delta_sorts_in_order(monkeypatch):
    script, texts = _saas_script(monkeypatch, pd.DataFrame({"Rank Δ": [3, 0, -2]}))
    assert texts == ["▲ 3", "– 0", "▼ 2"]
    assert _sorted_asc(script, texts) == ["▼ 2", "– 0", "▲ 3"]


@needs_node
def test_c07_001_dates_sort_as_dates(monkeypatch):
    script, _ = _saas_script(monkeypatch, pd.DataFrame({"Entry": ["5 Nov 2026", "28 Oct 2026"]}))
    dates = ["5 Nov 2026", "28 Oct 2026", "1 Dec 2026", "30 Sep 2025"]
    assert _sorted_asc(script, dates) == ["30 Sep 2025", "28 Oct 2026", "5 Nov 2026", "1 Dec 2026"]
