"""S264 round 11, group 7 (UI): bugs, silent failures and edge cases on the pages.

One test (or a few) per finding, named by its id. Display and logging only: nothing here changes a price, a
stored dataset, a rank or the record. Where a finding is a swallowed failure, the test checks that the failure
is now logged and the page still draws; a few checks read the source where the code path cannot run on its own
(app.py's module-level load), and say so.
"""
from __future__ import annotations

import hashlib
import base64
import json
import logging
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ui import formats as fm

ROOT = Path(__file__).resolve().parents[1]
node = shutil.which("node")


def _src(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


@pytest.fixture
def logs(caplog):
    """caplog on the app's logger, which does not propagate to the root (src/core/logger.py)."""
    lg = logging.getLogger("nse_momentum")
    lg.addHandler(caplog.handler)
    yield caplog
    lg.removeHandler(caplog.handler)


# ── formats.py: one contract for a missing figure (C06-001) ─────────────────

def test_c06_001_reads_zero_and_moved_take_a_missing_figure():
    """`moved(nan)` went on to `fixed(abs(nan))` and raised; `reads_zero(None)` raised a TypeError."""
    for v in (None, float("nan"), float("inf"), pd.NA):
        assert fm.reads_zero(v) is False
        assert fm.moved(v) == fm.DASH
    assert fm.moved(-0.04) == "unchanged" and fm.moved(2.25) == "up 2.3%"     # the figures that are there, as before


# ── Actions (C08-004, C08-007, C08-011) ──────────────────────────────────────

def test_c08_004_lakh_picks_its_unit_on_the_rounded_figure_and_signs_before_the_rupee():
    from src.ui.views import actions_page as ap
    assert ap._lakh(9_995_000) == "₹1.00 Cr"          # was "₹100.0 lakh"
    assert ap._lakh(9_994_999) == "₹99.9 lakh"
    assert ap._lakh(3_405_000) == "₹34.1 lakh"        # unchanged
    assert ap._lakh(25_000_000) == "₹2.50 Cr"         # unchanged
    assert ap._lakh(-200_000) == "−₹2.0 lakh"         # was "₹−2.0 lakh"
    assert ap._lakh(float("nan")) == fm.DASH


def test_c08_007_a_row_with_no_share_count_does_not_fail_the_actions_page():
    """`.astype(int)` on a NaN share count raised IntCastingNaNError outside any guard."""
    src = _src("src/ui/views/actions_page.py")
    assert 'errors="coerce").astype(int)' not in src
    counts = pd.to_numeric(pd.Series([10, None, "x", 3.0]), errors="coerce")
    syms = pd.Series(["A", "B", "C", "D"])
    # The comprehension the page now uses, on a table with two rows that carry no count.
    shares = {str(sy): int(n) for sy, n in zip(syms, counts) if pd.notna(n)}
    assert shares == {"A": 10, "D": 3}
    assert "if pd.notna(n)}" in src


def test_c08_011_a_name_with_no_qualified_place_reads_a_dash_not_hash_zero():
    from src.ui.views import actions_page as ap
    src = _src("src/ui/views/actions_page.py")
    assert "qrank.get(s, 0)" not in src
    p = type("P", (), {"qrank": {"AAA": 3.0, "BBB": float("nan")}})()
    assert ap._qplace(p, "AAA") == "#3"
    assert ap._qplace(p, "BBB") == "–" and ap._qplace(p, "ZZZ") == "–"


def test_c08_009_the_ex_dates_are_read_through_the_pack_resolver(tmp_path, monkeypatch):
    """`_sizes` read through `_pack`, `events_before_fill` (once `_events`) straight from the repository path: a pack
    copy was never seen."""
    from src.ui.views import actions_page as ap
    from src.engine import results_calendar as rc
    f = tmp_path / "corporate_actions_recent.json"
    f.write_text(json.dumps([{"symbol": "AAA", "exDate": "03-Dec-2026", "subject": "Dividend - Rs 2 Per Share"}]))
    monkeypatch.setattr(ap, "_pack", lambda p: f if str(p).endswith("corporate_actions_recent.json") else p)
    monkeypatch.setattr(rc, "load", lambda *a, **k: None)
    out, _ = ap.events_before_fill(["AAA"], set(), {"AAA"}, pd.Timestamp("2026-12-01"), pd.Timestamp("2026-12-05"))
    assert out == [(pd.Timestamp("2026-12-03"), "AAA", "to buy", "Dividend - Rs 2 Per Share")]


def test_c08_008_the_swap_evidence_failure_is_logged():
    src = _src("src/ui/views/actions_page.py")
    block = src[src.index("swaps = sw.from_record("):]
    block = block[:block.index("swaps = None")]
    assert 'logger.warning("Actions: swap evidence not built' in block


# ── Freshness: a failed check is a late warning, never a clean bill (C06-008, C08-029, C09-042) ──

def _broken_freshness():
    raise RuntimeError("telemetry down")


def test_c06_008_the_header_pill_says_the_date_is_unknown_when_the_check_fails(monkeypatch, logs):
    from src.ui import components as c
    monkeypatch.setattr(c, "data_freshness", _broken_freshness)
    with logs.at_level(logging.WARNING):
        out = c._status_pill_html()
    assert "Late:" in out and "date unknown" in out            # was "" (no pill at all)
    assert "data freshness could not be read" in logs.text
    with logs.at_level(logging.WARNING):
        assert c.stale_prices_notice() == ""
    assert "Stale-prices notice" in logs.text


def test_c08_029_configuration_reads_freshness_through_one_guard_only():
    """The table swallowed the failure and the footer then raised on it, taking the page down."""
    # The table moved to the Data page (S325); each page reads the freshness once, guarded.
    for page in ("config_view", "data_view"):
        src = _src(f"src/ui/views/{page}.py")
        assert "data_freshness()" not in src and src.count("freshness_or_unknown(") == 1, page


def test_c09_042_the_screener_data_line_warns_when_the_freshness_check_fails(monkeypatch, logs):
    from src.ui.views import ranking_view as rv
    monkeypatch.setattr(rv, "data_freshness", _broken_freshness)
    rank_df = pd.DataFrame({"Symbol": ["A", "B"], "Data Gap": ["", ""], "Short History": ["No", "No"]})
    with logs.at_level(logging.WARNING):
        out = rv.data_line(rank_df, None)
    assert "Late:" in out and "Prices carry no date, so they may be old" in out
    assert "Screener data line" in logs.text


def test_c09_042_the_screener_logs_its_other_swallowed_failures(monkeypatch, logs):
    from src.ui.views import ranking_view as rv

    def boom(*a, **k):
        raise KeyError("x")
    monkeypatch.setattr(rv, "_qualified_trail", boom)
    px = pd.DataFrame({"A": [1.0, 2.0]}, index=pd.to_datetime(["2026-11-02", "2026-11-03"]))
    with logs.at_level(logging.WARNING):
        assert rv.qualified_trail(px, pd.DataFrame({"Symbol": ["A"]})) is None
    assert "qualified-place trail" in logs.text
    src = _src("src/ui/views/ranking_view.py")
    body = src[src.index("def screener_universe"):]
    body = body[:body.index("\ndef ")]
    assert "pass" not in body.split("except Exception")[1].split("\n")[1]


def test_c09_040_new_highs_are_keyed_on_the_cells():
    """The key was the last date and an empty frame's hash: a restatement kept the old counts."""
    src = _src("src/ui/views/ranking_view.py")
    assert "_frame_key(adj_close.iloc[:0])" not in src
    assert "_new_high_counts(known_fingerprint(adj_close), adj_close)" in src
    from src.engine.pipeline import known_fingerprint
    a = pd.DataFrame({"X": [1.0, 2.0]}, index=pd.to_datetime(["2026-11-02", "2026-11-03"]))
    b = a.copy()
    b.iloc[0, 0] = 1.5                                       # restated, same last date and shape
    assert known_fingerprint(a) != known_fingerprint(b)


# ── app.py (C01-008, C01-032): read from the source, the module-level load cannot run alone ──

def test_c01_032_a_failed_750_load_reaches_the_pages_message_and_the_metrics():
    src = _src("app.py")
    load = src[src.index("data = load_all_data(selected_indices, system)"):src.index("if not data:")]
    assert "raise" not in re.sub(r"#.*", "", load)            # was a bare `raise` for the 750
    assert 'logger.exception("%s failed to load.", system)' in load
    assert '_emit_startup_metrics("data_init_error" if _load_error else "data_init_failed")' in src


def test_c01_008_the_memo_clear_failure_is_logged():
    src = _src("app.py")
    i = src.index("clear_module_memos(sys.modules)")
    assert "Module memos not cleared" in src[i:i + 500]


# ── backtest_snapshot (C06-010) ──────────────────────────────────────────────

def test_c06_010_a_failed_write_leaves_no_temp_file_and_old_ones_go(tmp_path, monkeypatch, logs):
    from src.ui import backtest_snapshot as bs
    monkeypatch.setenv("BACKTEST_SNAPSHOT_DIR", str(tmp_path))
    monkeypatch.setattr(bs, "dumps", lambda s: b"{}")

    def no_rename(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(bs.os, "replace", no_rename)
    with logs.at_level(logging.WARNING):
        assert bs.save({"key": "a" * 40}) is False
    assert list(tmp_path.glob("*.part")) == []                # the writer's own temp file is removed
    assert "Backtest default not kept" in logs.text         # at WARNING, was INFO
    monkeypatch.undo()
    monkeypatch.setenv("BACKTEST_SNAPSHOT_DIR", str(tmp_path))
    monkeypatch.setattr(bs, "dumps", lambda s: b"{}")
    old, young = tmp_path / "x.1.2.part", tmp_path / "y.3.4.part"
    old.write_bytes(b"x")
    young.write_bytes(b"y")
    now = time.time()                  # both stamped on Python's clock: the disk stamps the machine's (U15-05)
    os.utime(old, (now - bs.PART_STALE_S - 60,) * 2)
    os.utime(young, (now, now))
    assert bs.save({"key": "b" * 40}) is True
    assert not old.exists() and young.exists()                # a live writer's part is left alone


# ── book_series (C06-011, owner): logged until the owner picks the rule ──────

def test_c06_011_an_unpriced_holding_is_named_in_the_log():
    src = _src("src/ui/book_series.py")
    assert "holding(s) with no current price counted as ₹0" in src


# ── export (C06-012) ─────────────────────────────────────────────────────────

def test_c06_012_the_data_gap_column_reads_in_words():
    from src.engine.momentum import CARRIED_MARK
    from src.ui.export import tidy
    f = pd.DataFrame({"Symbol": ["A", "B", "C", "D"], "Data Gap": ["🔴", CARRIED_MARK, "🔴" + CARRIED_MARK, ""]})
    out = tidy(f)
    # A clean row reads "No gap", as the screen's tick does, never a blank cell (S293 (f), S289 item 16).
    assert list(out["Data Gap"]) == ["Gap", "ranked on its last print", "Gap; ranked on its last print", "No gap"]
    other = tidy(pd.DataFrame({"Note": ["x ⏸ y"]}))
    assert "⏸" not in other["Note"].iloc[0]                    # the carried mark is stripped anywhere else


# ── holdings (C06-016) ───────────────────────────────────────────────────────

def test_c06_016_a_large_buy_price_survives_a_save_and_a_read():
    from src.engine.exit_watch import parse_holdings
    from src.ui import holdings_store as hs
    text = hs.to_text([("BIG", 1234567.0), ("MID", 12345.67), ("SMALL", 99.5), ("NONE", None)])
    assert text == "BIG@1234567,MID@12345.67,SMALL@99.5,NONE"     # :g wrote 1.23457e+06 and 12345.7
    assert dict(parse_holdings(text)) == {"BIG": 1234567.0, "MID": 12345.67, "SMALL": 99.5, "NONE": None}
    # A list saved before the fix, in exponent form, is read, not dropped.
    assert dict(parse_holdings("X@1.23457e+06")) == {"X": 1234570.0}


# ── record_line (C06-023) ────────────────────────────────────────────────────

def _facts():
    from src.ui import record_line
    idx = pd.bdate_range("2024-01-01", periods=400)
    s = pd.Series(np.linspace(-5.0, 4.0, 400), index=idx)
    s.iloc[-1] = 20.249
    return record_line.facts(s, min_days=24)


def test_c06_023_words_read_signed_and_grouped_figures():
    from src.ui import record_line
    x = _facts()
    for fmt in (lambda v: fm.signed(v, 1), lambda v: fm.pct(v, fraction=False), lambda v: fm.pts(v, fraction=False),
                lambda v: fm.price(v * 1000)):
        out = record_line.words(x, fmt, "1 Jan 2024")             # raised ValueError on "−", "+", "," and "₹"
        assert "usual range" in out
    assert record_line.shown_value(lambda v: "−1,234.5 pts", 0) == -1234.5
    assert record_line.shown_value(lambda v: "–", 2.5) == 2.5


def test_c06_023_the_chart_gets_the_values_unrounded():
    from src.ui import record_line
    x = _facts()
    spec = record_line.chart_spec(x, "Top 50", lambda v: fm.fixed(v, 1), nd=2)
    assert spec["series"][0]["values"][-1] == 20.249          # was 20.25 (round half even, then the kit's 20.3)


# ── tokens (C07-010) ─────────────────────────────────────────────────────────

def test_c07_010_resolve_writes_the_fonts_in_and_refuses_an_unknown_one():
    from src.ui import tokens
    out = tokens.resolve("a{font-family:var(--font-ui)}b{font-family:var(--font-mono)}")
    assert "var(--font" not in out and tokens.FONTS["ui"] in out
    with pytest.raises(KeyError):
        tokens.resolve("x{font-family:var(--font-nope)}")


# ── watchlist_lines (C07-012, C07-013) ──────────────────────────────────────

def test_c07_012_a_twice_renamed_symbol_carries_the_date_of_the_last_rename():
    from src.ui import watchlist_lines as wl
    rank_df = pd.DataFrame({"Rank": [1], "Symbol": ["NEW"], "Above 50 EMA": [True], "Near 52W High": [True]})
    changes = pd.DataFrame({"old": ["OLD", "MID"], "new": ["MID", "NEW"],
                            "date": pd.to_datetime(["2020-01-10", "2025-06-20"])})
    rows = wl.not_ranked(["OLD"], rank_df, universe="Nifty 750", changes=changes, listed=set(),
                         ln=wl.Lines(buy=2, keep=4, high_gap=20))
    assert rows[0].why.startswith("NSE changed the symbol to NEW") and "20 Jun 2025" in rows[0].why   # was 10 Jan 2020


def test_c07_013_the_row_and_the_sentence_give_one_reason():
    from src.ui import watchlist_lines as wl
    ln = wl.Lines(buy=2, keep=4, high_gap=20)
    view = pd.DataFrame({"Rank": [5], "Symbol": ["X"], "Qualified Rank": [np.nan]})   # no tick columns
    table, _ = wl.grouped(view, None, ln)
    assert table["Place Note"].iloc[0] == "fails both filters"   # was "fails the 52W-high filter"
    assert wl.fail_words(True, True) == "has no qualified place"
    assert wl.fail_words(False, True) == "fails the 50D EMA filter"
    assert wl.fail_words(True, False) == "fails the 52W-high filter"


# ── The chart kit (C07-019, C07-023, C09-008) ───────────────────────────────

_STUB = r"""
globalThis.window = globalThis;
const made = [];
class El { constructor(tag){ this.tag=tag; this.attrs={}; this.children=[]; this.style={}; this.textContent='';
  this.innerHTML=''; this.clientWidth=600; this.offsetHeight=10; this.classList={toggle(){},remove(){},add(){}}; }
  setAttribute(k,v){ this.attrs[k]=String(v); } appendChild(c){ this.children.push(c); return c; }
  prepend(c){ this.children.unshift(c); } querySelector(){ return null; } querySelectorAll(){ return []; }
  addEventListener(){} remove(){} }
globalThis.document = {createElementNS: (ns, t) => { const e = new El(t); made.push(e); return e; },
  documentElement: {}, getElementById: () => null};
globalThis.getComputedStyle = () => ({getPropertyValue: () => '#000'});
"""


def _kit(body: str) -> dict:
    if node is None:
        pytest.skip("node is not installed")
    kit = _src("static/dash_charts.js")
    end = kit.rindex("})();")                                  # the body runs inside the kit's own closure
    out = subprocess.run([node, "-e", _STUB + kit[:end] + "\n" + body + "\n" + kit[end:]],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_c07_019_the_kit_prints_a_dash_for_a_missing_figure():
    r = _kit("console.log(JSON.stringify([fx(null), fx(NaN), grp(undefined), pxf(Infinity), sg(null), fx(2.45, 1), grp(1234.5)]))")
    assert r == ["–", "–", "–", "–", "–", "2.5", "1,235"]       # fx(null) read "0.0"
    js = re.sub(r"/\*.*?\*/", "", _src("static/dash_charts.js"), flags=re.S)   # the code, not its comments
    # The sites the finding names (R.growth, R.holdings, R.rel, R.pairs, the largest-weight readout) no longer glue a
    # unit to a figure that may be missing ("–%", "₹–") or take a gap against a missing one.
    for old in ("put('book', '₹' + pxf(s.book[k]))", "put('dd', sg(s.dd[k]) + '%'", "v: sg(x.dd[i]) + '%'",
                "sg(x.ours[j] - x.nse[j])", "${fx(h.w, 1)}%", "${sg(h.ret)}%", "${fx(F.w, 1)}%", "v: fx(w, 1) + '%'"):
        assert old not in js, old
    # Every other unit glued to sg/fx/pxf is behind a null test of the same figure (axis ticks are always numbers).
    for m in re.finditer(r"(?:'₹' \+ )?\b(sg|fx|pxf)\(([^(),]+)(?:, *\d)?\)(?: \+ '%')?", js):
        whole, arg = m.group(0), m.group(2).strip()
        if whole.startswith("'₹'") or whole.endswith("'%'"):
            before = js[max(0, m.start() - 60):m.start()]
            assert arg == "v" or f"{arg} == null ? '–' :" in before or "na(" in before, whole


def test_c07_023_a_line_pane_with_an_empty_series_or_one_value_draws():
    r = _kit("""
let res = 'ok';
try { linePane(new El('div'), {dates: ['2026-01-01', '2026-01-02', '2026-01-05'], height: 100, yfmt: v => String(v),
  series: [{values: [null, null, null], color: 'a'}, {values: [3, 3, 3], color: 'b'}]}); } catch (e) { res = 'threw'; }
const nan = made.some(e => Object.values(e.attrs).some(v => /NaN/.test(v)));
console.log(JSON.stringify({res, nan}));""")
    assert r == {"res": "ok", "nan": False}


def test_c07_023_a_bar_pane_of_zeros_has_a_scale():
    r = _kit("""
barPane(new El('div'), {values: [0, 0, 0], height: 100, yfmt: v => String(v), xlab: i => String(i)});
console.log(JSON.stringify({nan: made.some(e => Object.values(e.attrs).some(v => /NaN/.test(v)))}));""")
    assert r == {"nan": False}


def test_c09_008_a_missing_bar_is_a_gap_not_a_zero():
    r = _kit("""
barPane(new El('div'), {values: [1.5, null, -2], height: 100, yfmt: v => String(v), xlab: i => String(i),
  valueLabels: v => fx(v, 1)});
console.log(JSON.stringify({paths: made.filter(e => e.tag === 'path').length,
  labels: made.filter(e => e.attrs.class === 'lbl-v').map(e => e.textContent)}));""")
    assert r == {"paths": 2, "labels": ["1.5", "−2.0"]}         # was three bars, the middle one "0.0"


def test_c09_008_the_month_chart_sends_a_missing_lead_as_null():
    src = _src("src/ui/views/portfolio_page.py")
    body = src[src.index("def month_bars_spec"):]
    body = body[:body.index("\ndef ")]
    assert "else 0.0 for k in ps" not in body and "None if _fmt._finite(" in body


# ── lw_chart (C07-024) ───────────────────────────────────────────────────────

def test_c07_024_the_cdn_fallback_is_pinned_by_hash_and_the_notice_is_vendored():
    from src.ui import lw_chart as lw
    lib = (lw._STATIC / lw._LW_FILE).read_bytes()
    sri = "sha384-" + base64.b64encode(hashlib.sha384(lib).digest()).decode()
    assert sri == lw.LW_INTEGRITY                             # a new bundle needs a new hash
    out = lw._lib()
    assert sri in out and "integrity=" in out and "anonymous" in out
    notice = (lw._STATIC / "lightweight-charts.NOTICE.txt").read_text(encoding="utf-8")
    assert "TradingView Lightweight Charts" in notice and "tradingview.com" in notice


# ── Backtest (C08-020, C08-021, C08-028) ────────────────────────────────────

def test_c08_020_the_falls_heading_and_tiles_use_one_test():
    from src.ui.views import backtest_view as bv
    from src.ui.views.dashboard_home_view import html_of
    f = {"falls": [], "bench_falls": [], "below_now": -0.003, "bench_below_now": -0.01,
         "current_peak": pd.Timestamp("2026-09-30"), "current_days": 42,
         "chart": {"dates": [], "series": {"rule": [], "n500": []}, "dd": {"rule": [], "n500": []}}}
    out = html_of(bv.section_falls(f))
    assert "at its peak." not in out.split("</h2>")[0]        # was "The rule is at its peak." above "−0.3%"
    assert "0.3% below its September 2026 peak" in re.sub(r"<[^>]+>", "", out) and "Not yet" in out
    f["below_now"] = -0.0004                                  # reads "0.0%": at its peak, in the heading and tiles
    out = html_of(bv.section_falls(f))
    assert "The rule is at its peak." in out and "Not yet" not in out


def _trades(**kw):
    ts = {"closed": 120, "open": 10, "won": 0.4996, "profit_factor": 1.3, "median_days": 41.0,
          "median_return": 0.01, "mean_return": 0.02}
    ts.update(kw)
    return {"trades": ts}


def test_c08_021_the_trades_head_is_half_up_and_compared_as_shown():
    from src.ui.views import backtest_view as bv
    out = "".join(bv.section_trades_head(_trades()))
    assert "fewer than half won" not in out and "50% won" in out   # was "fewer than half won (50%)"
    out = "".join(bv.section_trades_head(_trades(won=0.125)))
    assert "fewer than half won (13%)" in out                      # :.0% read 12%
    out = "".join(bv.section_trades_head(_trades(median_days=float("nan"), profit_factor=float("nan"))))
    assert "nan days" not in out and "nan×" not in out and "–" in out


def test_c08_028_lookback_weights_keep_their_leading_zero():
    src = _src("src/ui/views/backtest_view.py")
    assert '.lstrip("0")' not in src
    assert [fm.fixed(w, 2) for w in (0, 0.25, 1)] == ["0.00", "0.25", "1.00"]


# ── Dashboard (C08-038, C08-045, C08-048, C06-023) ──────────────────────────

def test_c08_038_ordinals_read_1st_2nd_3rd_half_up():
    # The Dashboard's copy became formats.ordinal (S264 C09-031); the split table calls it.
    from src.ui import formats
    assert [formats.ordinal(v) for v in (1, 2, 3, 11, 12, 13, 21, 22, 23, 52, 2.5, 0.5)] == [
        "1st", "2nd", "3rd", "11th", "12th", "13th", "21st", "22nd", "23rd", "52nd", "3rd", "1st"]
    assert formats.ordinal(float("nan")) == "–" and formats.ordinal(None) == "–"
    assert '{e(_fmt.ordinal(r["pct"]))}' in _src("src/ui/views/dashboard_home_view.py")
    src = _src("src/ui/views/dashboard_home_view.py")
    assert '))}th</td>' not in src                            # the split table glued "th" to every number


def test_c08_045_the_dashboards_readers_log_what_they_drop(tmp_path, monkeypatch, logs):
    from src.ui import indices_data
    from src.ui.views import dashboard_home_view as dh
    with logs.at_level(logging.WARNING):
        assert dh._read_csv(tmp_path / "missing.csv") is None
    assert "missing.csv not read" in logs.text
    monkeypatch.setitem(dh.FILES, "tests", tmp_path / "no_tests.json")
    logs.clear()
    with logs.at_level(logging.WARNING):
        assert dh._load_tests() == {}
    assert "signal tests not read" in logs.text

    def boom():
        raise ValueError("bad store")
    monkeypatch.setattr(indices_data, "frames", boom)
    logs.clear()
    with logs.at_level(logging.WARNING):
        assert dh._nse_close("nifty50").empty and dh._indices_glance(pd.Timestamp("2026-11-30")) == []
    assert "NSE index close nifty50 not read" in logs.text and "valuation and styles card" in logs.text


def test_c08_048_the_breadth_card_draws_with_no_reading_a_month_back():
    from types import SimpleNamespace

    from src.loaders import benchmark_indices as bi
    from src.ui.views import dashboard_home_view as dh
    days = pd.bdate_range("2026-11-24", "2026-11-30")
    closes = pd.DataFrame({k: np.linspace(100, 101, len(days)) for k in
                           (bi.TOTAL_MARKET, "nifty50", "midcap150", "smallcap250", "microcap250")}, index=days)
    hist = {"above_50": pd.Series(55.5, index=days), "above_200": pd.Series(60.5, index=days)}
    risk = SimpleNamespace(exit_days=None, drawdown=None)
    cards = dh._glance(closes, days[-1], hist, risk, None)    # raised TypeError on None:.0f
    rows = dict((r[0], r[1]) for r in dict((c[0], c[2]) for c in cards)["Breadth, ranked stocks"])
    assert rows["Above their 200D EMA"] == "61% (– a month ago)"   # half up: 60.5 reads 61 (:.0f gave 60)
    assert rows["Above their 50D EMA"] == "56% (– a month ago)"


def test_c06_023_the_split_charts_second_line_is_unrounded():
    src = _src("src/ui/views/dashboard_home_view.py")
    assert "round(float(v), 1) for v in s2" not in src


# ── Portfolio (C09-013, C09-019) ────────────────────────────────────────────

def test_c09_013_holding_days_count_to_indias_date(monkeypatch):
    from datetime import datetime

    from src.ui.views import portfolio_view as pv
    book = pd.DataFrame([{"Symbol": "AAA", "Industry": "Alpha", "Entry Date": pd.Timestamp("2026-08-03"),
                          "Entry Price": 100.0, "Price Now": 120.0, "Return %": 0.2, "MTD %": 0.1,
                          "Holding (Days)": 1, "Weight %": 1.0, "Rank at Entry": 3, "Rank at Rebalance": 2}])
    rank = pd.DataFrame([{"Symbol": "AAA", "Company Name": "Alpha Ltd", "Industry": "Alpha", "TV_Sector": "X",
                          "Rank": 1, "Market Cap (Cr)": 1000, "1M Return": 1.0, "3M Return": 1.0,
                          "6M Return": 1.0, "12M Return": 1.0}])
    monkeypatch.setattr(pv, "ist_now", lambda: datetime(2030, 1, 1, 9, 0))
    out = pv.build_portfolio_tracker(book, rank, 1_000_000)   # no as_of on the book
    assert int(out["Holding Days"].iloc[0]) == (pd.Timestamp("2030-01-01") - pd.Timestamp("2026-08-03")).days


def test_c09_019_correlation_is_over_90_returns_and_none_with_no_overlapping_pair():
    from src.ui.views.qualified_view import correlation
    rng = np.random.default_rng(7)
    idx = pd.bdate_range("2026-01-01", periods=120)
    px = pd.DataFrame(np.exp(np.cumsum(rng.normal(0, 0.01, (120, 2)), axis=0)), index=idx, columns=["A", "B"])
    _, avg = correlation(px, ["A", "B"])
    want = px.pct_change(fill_method=None).iloc[-90:].corr().loc["A", "B"]
    assert avg == pytest.approx(want, abs=1e-12)               # 90 returns, as the page says (was 89)
    gap = px.copy()
    gap.iloc[:-40, 0] = np.nan                                 # A listed late, B gone before: no overlap
    gap.iloc[-60:, 1] = np.nan
    with np.errstate(all="ignore"):
        _, avg = correlation(gap, ["A", "B"])
    assert avg is None                                         # was nan, which the page tests with `is None`


# ── Market (C09-027) ────────────────────────────────────────────────────────

def test_c09_027_the_breadth_history_stamp_follows_the_file(tmp_path, monkeypatch):
    from src.engine import pit_breadth
    from src.ui.views import market_questions_view as mqv
    f = tmp_path / "breadth.csv"
    f.write_text("x\n")
    monkeypatch.setattr(pit_breadth, "FILE", f)
    monkeypatch.setattr(mqv, "_pack", lambda p: p)
    a = mqv._past_stamp()
    later = time.time() + 120
    os.utime(f, (later, later))
    assert mqv._past_stamp() != a                              # cached for an hour, it kept the old key


# ── Watchlist, stock page, record (C09-030, C09-034, C09-017) ───────────────

def test_c09_030_the_watchlist_logs_a_failed_plan():
    src = _src("src/ui/views/watchlist_view.py")
    i = src.index("plan = wl.book_plan(")
    assert 'logger.exception("Watchlist: plan failed")' in src[i:i + 400]


def test_c09_034_the_stock_page_logs_what_it_drops(monkeypatch, logs):
    from src.engine import results_calendar as rc
    from src.loaders import benchmark_indices as bi
    from src.loaders import price_loader
    from src.ui.views import stock_view as sv

    def boom(*a, **k):
        raise KeyError("x")
    monkeypatch.setattr(bi, "series", boom)
    monkeypatch.setattr(price_loader, "fetch_benchmark_history", boom)
    monkeypatch.setattr(rc, "load", boom)
    with logs.at_level(logging.WARNING):
        assert sv._market() is None
        assert sv._holding("AAA", pd.DataFrame(), pd.DataFrame(), "nifty750") is None
        events, last = sv._calendar("AAA", pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-01"))
    assert last is None
    for what in ("Nifty Total Market not read", "holding for AAA not built", "calendar for AAA not read"):
        assert what in logs.text
    src = _src("src/ui/views/stock_view.py")
    i = src.index("changes, listed = nse_lists()")
    assert "Stock page: NSE's lists not read" in src[i:i + 300]


def test_c09_017_a_coding_fault_in_the_records_prices_is_logged_apart_from_a_missing_file(monkeypatch, logs):
    from src.loaders import screener_cache
    from src.ui.views import track_record_view as tv

    def fault():
        raise KeyError("membership")

    def missing():
        raise OSError("no store")
    monkeypatch.setattr(screener_cache, "configured", fault)
    with logs.at_level(logging.WARNING):
        assert tv.comparison_price_frame("nano", "nifty750", pd.DataFrame()).empty
    assert any(r.levelno == logging.ERROR and "prices failed" in r.getMessage() for r in logs.records)
    logs.clear()
    monkeypatch.setattr(screener_cache, "configured", missing)
    with logs.at_level(logging.WARNING):
        assert tv.comparison_price_frame("nano", "nifty750", pd.DataFrame()).empty
    assert any(r.levelno == logging.WARNING and "prices not read" in r.getMessage() for r in logs.records)
