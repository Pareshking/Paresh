"""S264 group 2, magic constants: one definition per constant, read from its source (docs/archive/CODE_AUDIT_2026-12-02.md).

Three kinds of test:

- **Same text.** Page text that typed a number its rule holds is now built from the rule. Each built string is
  checked against the old typed text, byte for byte, so no page wording moved.
- **One definition.** A constant retyped in a second module is now an import of the first; the test checks
  it is that same object, or the same value where it is a derived string.
- **Follows the rule.** Where the code now reads the rule, the test changes the rule and checks the code
  follows it. The old code, which typed its own copy, fails these.
"""

from __future__ import annotations

import ast
import importlib.util
import inspect
import json
import re
import shutil
import subprocess
from datetime import date, time
from pathlib import Path
from types import ModuleType, SimpleNamespace as N

import pandas as pd
import pytest

from src.core import config
from src.engine import backtest_page as bp
from src.engine import breadth
from src.engine import earnings_review as er
from src.engine import momentum
from src.engine import sector_breadth
from src.engine import signal_tests as sgt
from src.engine import track_record as tr
from src.engine import backtester as bt
from src.engine.backtester import run_backtest
from src.engine.track_record import TRACK_RECORD_CONFIG as CFG
from src.loaders import bse_fill, nse_identity
from src.loaders import nse_long as nl
from src.ui import components, formats, rule_settings as rs, stock_lines as sl, watchlist_lines as wl
from src.ui.views import backtest_view as bv
from src.ui.views import config_view as cv
from src.ui.views import dashboard_home_view as dv
from src.ui.views import guide_view as gv
from src.ui.views import indices_view as iv
from src.ui.views import market_view as mv
from src.ui.views import portfolio_page as pp
from src.ui.views import sector_view as sv

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")


def _fstring(module: ModuleType, *needles: str, **local) -> str:
    """The innermost f-string (or string sum) in `module`'s source that holds every needle, evaluated as the page
    would: in the module's namespace, with `local` standing in for the function's own names."""
    path = Path(module.__file__)
    src = path.read_text(encoding="utf-8")
    hits = [n for n in ast.walk(ast.parse(src))
            if isinstance(n, (ast.JoinedStr, ast.BinOp)) and all(x in (ast.get_source_segment(src, n) or "") for x in needles)]
    assert hits, f"no f-string holds {needles!r} in {path.name}"
    node = min(hits, key=lambda n: len(ast.get_source_segment(src, n)))
    return eval(compile(ast.Expression(body=node), str(path), "eval"), {**vars(module), **local})  # noqa: S307


# ── Same text: the Backtest form and report (C08-022, C08-027, C06-024) ─────────────────────────────

def test_backtest_rule_names_read_the_record():
    assert bv.REBALANCE_RULES["live"] == "Six-monthly reset: winners run to 15%, new buys 5% (the live rule)"
    assert (bv._HOLD_CAP, bv._BUY_SIZE, bv._GAP) == ("15%", "5%", "20%")


def test_backtest_form_help_is_the_old_text():
    from src.engine import rebalance_calendar
    assert _fstring(bv, "= monthly: ") == (
        f"21 = monthly: {rebalance_calendar.TIMING} (the live system from the January 2027 book). Any other number: "
        "every that many sessions.")
    assert _fstring(bv, "each new buy is") == (
        "The live book, from the 30 Nov 2026 signal: holdings keep their drifted weight (cut back only above 15%), each "
        "new buy is 5% of the account at the last reset, and every holding goes back to its target weight in March and "
        "September. Applied here from the first month. The other rule resets every holding at every rebalance, as the "
        "record did before.")
    assert _fstring(bv, "is the live rule. The monthly") == (
        "Under the six-monthly reset a holding keeps the weight its price moves gave it and is cut back to this only when "
        "it grows past it. 15% is the live rule. The monthly reset puts every holding back to its target each month, so "
        "this setting does not apply to it.")
    # One sentence on both pages since C08-052 (4 Dec), and no S-number on the page.
    assert _fstring(bv, "bps of it is statutory") == (
        "30 bps: about 22 bps of it is statutory: STT (0.1% on the buy and on the sell), stamp duty (0.015% on the buy), "
        "and the exchange and SEBI fees with GST on them. The rest pays the spread, which has not been measured.")
    assert _fstring(bv, "The live system uses {int") == "The live system uses 50."
    assert _fstring(bv, "The live system uses {_GAP}") == "The live system uses 20%."
    assert _fstring(bv, "buy rule's {_GAP}") == (
        "A holding is sold when its close is further than this below its 52-week high. Blank = the buy rule's 20% (the "
        "live system).")
    assert _fstring(bv, "up to each signal date, since") == (
        "All-time high = the highest close on file up to each signal date, since 2008.")
    assert _fstring(bv, "The price history starts in") == (
        "The price history starts in Jan 2008, so a stock trading before then may have its real peak earlier. Such a "
        "stock is held to the all-time-high rule only after this many years of prices on file; a stock that listed later "
        "is held to it from the first day.")


def test_backtest_report_text_is_the_old_text():
    assert _fstring(bv, "six-monthly reset, {") == "six-monthly reset, 30 bps"
    assert _fstring(bv, "From {bp.FROM_NSE_FILE") == "From Mar 2012"
    assert _fstring(bv, "outside dataset, which agrees", from_late="From Mar 2012") == (
        " From Mar 2012: each test re-run from that month, on NSE’s own Nifty 500 closes only (those before 21 Feb 2012 "
        "come from an outside dataset, which agrees with it); not run after tax.")
    assert bv.cost_words(30.0) == (
        "30 bps a round trip: about 22 statutory, the rest for the spread, which has not been measured. The last book’s "
        "sale is not charged.")
    assert _fstring(bv, "The index before") == "The index before Feb 2012"
    assert _fstring(bv, "come from an outside dataset, ", "compared with") == (
        "Nifty 500 closes before 21 Feb 2012 come from an outside dataset, compared with NSE’s own history on every "
        "session (27 Dec 2026): none is off by more than 0.1%")
    assert _fstring(bv, "; section 4 gives each stored test from") == "; section 4 gives each stored test from Mar 2012 as well."


def test_backtest_dates_and_ranges_have_one_definition():
    from src.loaders import nse_indices
    assert bp.NSE_FILE_FROM is nse_indices.FIRST_SESSION and pd.Timestamp("2012-02-21") == bp.NSE_FILE_FROM
    assert pd.Period("2012-03", "M") == bp.FROM_NSE_FILE
    import scripts.build_backtest_reference as brf
    assert brf.FROM_2012 is bp.FROM_NSE_FILE
    assert pd.Timestamp("2008-01-01") == nl.FIRST_DAY and bv.LONG_FILE_FROM is nl.FIRST_DAY
    assert bt.ATH_MIN_YEARS_RANGE == (0.0, 30.0) and bt.SESSIONS_PER_MONTH == 21 == CFG["rebal_freq"]
    assert config.STATUTORY_COST_BPS == 22 and config.DAYS_PER_YEAR == 365.25


def test_run_backtest_refuses_years_outside_the_one_range():
    run = run_backtest
    while hasattr(run, "__wrapped__"):
        run = run.__wrapped__
    with pytest.raises(ValueError, match="between 0 and 30, not 31"):
        run("t", pd.DataFrame(), ath_min_years=31)


# ── Same text: Configuration (C08-032) ──────────────────────────────────────────────────────────────

def test_configuration_text_is_the_old_text():
    limits = next(s for s in cv._SECTIONS if s[0] == "cfg-limits")
    assert limits[2] == "The Backtest's caps and floor. The track record's own limits: 5% a stock, 40% a sector, no floor."
    assert _fstring(cv, "record since") == "Default · record since Jan 2026"
    assert _fstring(cv, "· record from {inception(SYSTEM_1000)") == (
        f"NSE's Nifty 1000: the 750 plus {cv.NANOCAP_250_NAME} (our name for NSE's other 250; not an index NSE "
        "publishes) · record from Nov 2026, November reconstructed")
    # Until the first Ultra Nano Cap list, Nano's words are today's (S198 (e): extra_universe.nano_terms("")).
    terms = cv.nano_terms("")
    assert _fstring(cv, "{terms['rule'][1:]} · {count}record from", count="", terms=terms) == (
        "₹2,000 Cr or more outside the 750 · record from Oct 2026")
    assert _fstring(cv, "ranked together · record from") == "The 750 and > ₹2,000 Cr, ranked together · record from Oct 2026"
    assert _fstring(cv, "is every stock of", terms=terms) == (
        "Every page follows this choice. Nifty 1000 is NSE's index, the 750 and 250 more. > ₹2,000 Cr is every stock of "
        "₹2,000 Cr or more outside the 750, fixed at each month-end")
    combined = _fstring(cv, "; Combined ranks the 750")
    assert combined == "; Combined ranks the 750 and > ₹2,000 Cr as one list"
    assert _fstring(cv, ", ranked among themselves{combined}", combined=combined) == (
        ", ranked among themselves; Combined ranks the 750 and > ₹2,000 Cr as one list.")
    assert _fstring(cv, "The live rule is {int") == "The live rule is 50."
    assert _fstring(cv, "The live rule is {_GAP}") == "The live rule is 20%."
    assert _fstring(cv, "up to each signal date, since") == (
        "All-time high = the highest close on file up to each signal date, since 2008.")
    assert _fstring(cv, "The price history starts in") == (
        "The price history starts in Jan 2008, so a stock trading before then may have its real peak earlier; it is held "
        "to the rule only after this many years on file.")
    assert _fstring(cv, "The live rule is {rs.RULES") == (
        "The score is read this many sessions before each signal day; the rules and the purchase stay on the signal day. "
        "The live rule is 0.")
    assert cv.DEFAULT_INDICES == ("NIFTY TOTAL MARKET",)


def test_configuration_score_names_are_the_old_ones():
    src = Path(cv.__file__).read_text(encoding="utf-8")
    lam = next(n for n in ast.walk(ast.parse(src))
               if isinstance(n, ast.Lambda) and "Plain return" in ast.get_source_segment(src, n))
    name = eval(compile(ast.Expression(body=lam), cv.__file__, "eval"), vars(cv))  # noqa: S307
    assert [name(m) for m in rs.SCORES] == ["Sharpe (the live rule)", "Plain return"]


def test_the_rule_defaults_are_the_engines():
    # The form's live values where the record's config sets nothing: run_backtest's own defaults (C06-024).
    sig = inspect.signature(run_backtest).parameters
    assert rs.RULES["cfg_r_ath_years"] == (sig["ath_min_years"].default, *bt.ATH_MIN_YEARS_RANGE) == (3.0, 0.0, 30.0)
    assert rs.RULES["cfg_r_score"] == (sig["score_method"].default, None, None) == ("sharpe", None, None)
    assert rs.RULES["cfg_r_skip"] == (sig["score_skip"].default, 0, 63) == (0, 0, 63)
    # The selling average is set by the live rules since the January 2027 book (S329), not by the engine's default (None).
    assert sig["exit_ema_period"].default is None
    assert rs.RULES["cfg_r_exit_ema"] == (tr.LATER_EXIT["exit_ema_period"], 2, 400) == (200, 2, 400)


# ── Same text: Dashboard and the signal tests (C08-041, C08-046) ────────────────────────────────────

def test_signal_names_are_the_old_text():
    assert _fstring(sgt, "Sharp rebound") == "Sharp rebound: within 3% of the 52W high after a 5-pt jump in a month"
    assert _fstring(sgt, "Breadth thin") == "Breadth thin: 40% or fewer above the 200D EMA"
    assert _fstring(sgt, "Participation jump") == "Participation jump: 50D share up 15 pts in a month"


def test_dashboard_signal_rows_are_the_old_text():
    thin, jmp, near = sgt.THIN_SHARE, sgt.REBOUND_JUMP_PTS, sgt.REBOUND_WITHIN_PCT
    assert _fstring(dv, "200D EMA ·", thin=thin) == "Nifty 500 above the 200D EMA · 40% or fewer: on"
    assert _fstring(dv, "Above {thin}", thin=thin) == "Above 40%"
    assert _fstring(dv, "Back to {thin}", thin=thin) == "Back to 40% or below"
    assert _fstring(dv, "50D EMA ·") == "Nifty 500 above the 50D EMA · up 15+ pts in a month: on"
    assert _fstring(dv, "52W high ·", jmp=jmp, near=near) == "Nifty 500 from its 52W high · within 3% after a 5-pt jump: on"
    assert _fstring(sgt, "-point bar") == "under the 1-point bar"   # the reason moved to signal_tests (C08-043 (b))
    assert _fstring(dv, "differs by at least") == (
        '<p class="dh-note"><b>The test, fixed before looking:</b> a signal passes if momentum’s next-month lead (the '
        "Nifty 500’s top 100 by this site’s score, less the Nifty 500) differs by at least 1 point between months when it "
        "is on and off, in the direction it claims, and in both halves of the record. Failures stay on the page. The "
        "signals overlap, so their bars are not added into one score. Breadth and participation count the Nifty 500’s "
        "members on each date, leavers included. In-sample: the thresholds were set on the record they are tested on. "
        "Describing is not forecasting; the live rules stay fully invested whatever this says.</p></div>")
    # One line for the words and the red (S264 C08-041, 11 Dec 2026, decided by rule): narrow below 40.
    assert dv.NARROW_BEAT_SHARE == 40 and not hasattr(dv, "BEAT_SHARE_RED")


def test_a_ledger_without_its_inception_starts_at_its_own_systems():
    from src.engine.systems import inception
    assert dv.first_month_of({"inception": "2026-01"}, "nano") == pd.Period("2026-01", "M")   # the ledger's own wins
    assert dv.first_month_of({}, "750") == pd.Period("2026-01", "M")
    # The old fallback typed the 750's "2026-01" for every system.
    assert dv.first_month_of({}, "nano") == inception("nano") == pd.Period("2026-10", "M")


# ── Same text: Indices (C08-054) ────────────────────────────────────────────────────────────────────

def test_indices_words_read_the_earnings_rules():
    assert iv._quarter_list(er.EX_TATA, ", ") == "Q2 and Q3 FY26, Q2 FY27"
    assert iv._quarter_list(er.EX_TATA, " and ") == "Q2 and Q3 FY26 and Q2 FY27"
    assert iv._quarter_list({"Q1FY27"}, ", ") == "Q1 FY27"
    assert (iv._in_ten(er.PARTIAL_SHARE), iv._in_ten(er.COMPLETE_SHARE)) == ("one in ten", "nine in ten")
    se = importlib.util.spec_from_file_location("se_g2", ROOT / "scripts" / "screener_earnings.py")
    mod = importlib.util.module_from_spec(se)
    se.loader.exec_module(mod)
    assert (mod.COMPLETE_SHARE, mod.PARTIAL_SHARE, mod.EX_TATA) == (er.COMPLETE_SHARE, er.PARTIAL_SHARE, er.EX_TATA)
    assert mod.EX_TATA is er.EX_TATA


def test_indices_text_is_the_old_text():
    assert _fstring(iv, "Percentile of P/E since") == "Percentile of P/E since 2021"
    assert ("P/B gets no percentile: its basis changed on 29 Sep 2023 and again on 23 Sep 2024."
            in _fstring(iv, "its basis changed on", h2="", young_note="", late_note=""))
    assert _fstring(iv, "change of basis with a lower") == (
        "The percentile is the share of days since the 2021 change of basis with a lower P/E: above 75, dearer than three "
        "days in four. P/B has no percentile, as its basis changed in 2023 and 2024.")
    assert ("Tata Motors, demerged on 1 Oct 2025, is left out of the quarters it would distort (Q2 and Q3 FY26, Q2 FY27), "
            "and Rajesh Exports" in _fstring(iv, "is left out of the quarters", as_of=pd.Timestamp("2026-11-30")))
    partial = _fstring(iv, "joins the tables below", lede="", every="all companies", rows="", q="Q2 FY27")
    assert partial.endswith(
        "report; an index shows – until one in ten of its companies have. Q2 FY27 joins the tables below once nine in ten "
        "Nifty 500 companies have reported.</p>")
    assert "A quarter shows once nine in ten Nifty 500 companies have reported it. The Nifty 1000" in _fstring(
        iv, "over the same quarter a year earlier: all companies", q="Q2 FY27")
    assert "an index shows – until one in ten of its companies have. Profit as in the table above." in _fstring(
        iv, "Profit as in the table above", who="Profit")
    assert _fstring(iv, "a quarter shows once {_in_ten") == (
        "Each quarter, dated at the quarter end; a quarter shows once nine in ten Nifty 500 companies have reported it")
    history = _fstring(iv, "the history starts in", "would distort.", first="Q1 FY24", last="Q2 FY27")
    assert history.endswith("from companies' reported results; the history starts in Q1 FY24 and grows a quarter at a "
                            "time. Tata Motors is left out of Q2 and Q3 FY26 and Q2 FY27, the quarters its demerger of "
                            "1 Oct 2025 would distort.")
    assert _fstring(iv, "NSE changed the earnings basis on") == (
        '<div class="dh-cap"><b>P/E</b><span>weekly; NSE changed the earnings basis on 31 Mar 2021</span></div>')
    assert _fstring(iv, "P/E since {_fmt.date") == "P/E since 31 Mar 2021"
    assert _fstring(iv, "basis change a break", name="Nifty 500") == "Nifty 500 P/E, weekly, the 2021 basis change a break"
    assert _fstring(iv, "NSE changed the basis on") == (
        '<div class="dh-cap"><b>P/B</b><span>weekly; NSE changed the basis on 29 Sep 2023 and 23 Sep 2024</span></div>')
    assert _fstring(iv, "P/B to {") == "P/B to Sep 2023"
    assert _fstring(iv, "P/B {PB_BREAKS[0]") == "P/B Sep 2023 to Sep 2024"
    assert _fstring(iv, "P/B since {") == "P/B since 23 Sep 2024"
    assert _fstring(iv, "basis changes breaks", name="Nifty 500") == (
        "Nifty 500 P/B, weekly, the 2023 and 2024 basis changes breaks")
    assert _fstring(iv, "middle half of weeks", _tm_from=lambda f: "", f=None) == (
        "The shaded band is the middle half of weeks on the current basis only (P/E since 31 Mar 2021, P/B since 23 Sep "
        "2024, dividend yield since 27 Oct 2026; a band needs a year of weeks). Above the band is dearer than three weeks in four. The Nifty 500 is picked "
        "first, not Nifty Total Market, because NSE's P/E for Nifty Total Market starts at its launch, and the Nifty 500's "
        "line shows the years before the 2021 change of basis. The table lists the latest 520 weeks, ten years; the "
        "chart has every week.")   # the cap said since C08-056 (b), 4 Dec


# ── Same text: Sectors, Market, the header, the Stock page (C09-036, C09-038, C09-025, C05-007, C06-031) ──

def test_sector_counts_in_words_are_the_old_text():
    assert sv._MIN_WORD == "five" and (sv.LEAD_SCALE, sv.GAP_SCALE) == (20, 12)
    assert _fstring(sv, "or more ranked stocks", ld=N(rows=[0] * 7), noun="sector", uni="750") == (
        "A sector here is the equal-weighted index of its ranked stocks, rebalanced daily, and so is the 750. 7 have five "
        "or more ranked stocks and are shown")
    assert "(banks under Nifty Bank, hospitals under Nifty Hospitals), equal-weighted, when there are five or more. " in (
        _fstring(sv, "hospitals under Nifty Hospitals", allix=[], uni="750", nse={"as_of": pd.Timestamp("2026-11-30")}))


def _map_need() -> dict:
    views = {"200-1": [{"name": "Auto", "x1": 3.0, "x0": 0.0, "y0": 40, "y1": 50, "then": "20 Oct", "now": "20 Nov"}]}
    return next(p for p in sv.section_map(views, str, "sector") if isinstance(p, dv.Chart)).spec["need"]


def test_the_map_sends_the_warm_up_it_uses(monkeypatch):
    # The page's old Math.round(span * 0.8) for every span but the 50D, which asks the ranking's 30 prints
    # (breadth.ema_warmup, S264 C05-017).
    assert _map_need() == {20: 16, 50: 30, 100: 80, 200: 160}
    assert {n: round(n * 0.8) for n in sector_breadth.EMA_SPANS if n != 50} == {20: 16, 100: 80, 200: 160}
    monkeypatch.setattr(sv.sp, "ema_warmup", lambda n: n + 1)
    assert _map_need() == {20: 21, 50: 51, 100: 101, 200: 201}     # the page follows the warm-up the share uses
    lmap = (ROOT / "static" / "dash_charts.js").read_text(encoding="utf-8")
    lmap = lmap[lmap.index("R.lmap ="):lmap.index("R.stable =")]
    assert "T.a_up2.replace('{need}', s.need[span])" in lmap and "span * 0.8" not in lmap


def test_market_words_are_the_old_ones():
    assert mv.HL_WINDOWS == (52, 126, 252) and breadth.YEAR_WINDOW == 252
    assert mv._WINDOW_WORD == {52: "52-day", 126: "126-day", 252: "52W"}
    assert mv._PICKER_WORD == {52: "52-day", 126: "126-day", 252: "52-week"}
    for fn in (mv.today_sentence, mv.highs_lows_note, mv.events_sentence, breadth.compute_hl_timeseries,
               breadth.new_extreme_counts, breadth.get_recent_hl_events):
        assert inspect.signature(fn).parameters["window"].default == 252, fn.__name__
    # The 52-week window asks the site's one 52-week-high minimum (126, S264 C04-028); the others three fifths.
    assert [breadth.extremes_warmup(w) for w in mv.HL_WINDOWS] == [31, 75, config.HIGH_52W_MIN_OBSERVATIONS] == [31, 75, 126]


def test_the_header_and_notices_read_their_rules():
    assert momentum.NEAR_HIGH_GAP_PCT == 20.0                     # exactly: the gate stays x >= -20.0
    # The share is worked out once above the f-string, half up (S264 group 3, C06-004); 10 of 50 is 20%.
    assert _fstring(components, 'title="Within', near_high=10,
                    near_share=formats.fixed(10 / 50 * 100, 0)) == (
        '<div class="mkt-item"><span class="mkt-label" title="Within 20% of the 52-week high">Within 20% of 52W high</span>'
        "<strong>10 <em>(20%)</em></strong></div>")
    assert (momentum.VOLUME_LOW, momentum.ATH_NEAR_PCT, momentum.GAP_FLAG_PCT) == (0.7, 5.0, 10.0)
    assert momentum.SHORT_HISTORY_SESSIONS == config.HIGH_52W_MIN_OBSERVATIONS == 126


def _stale(monkeypatch) -> str:
    monkeypatch.setattr(components, "data_freshness", lambda: [
        {"label": "Prices", "stale": True, "date": pd.Timestamp("2026-11-27"), "due": pd.Timestamp("2026-11-30")}])
    return components.stale_prices_notice()


def test_the_stale_notice_names_the_due_time_as_before(monkeypatch):
    assert _stale(monkeypatch) == (
        "Prices stop at 27 Nov; 30 Nov's closes were due by 1 Dec, 09:00 IST. The nightly price update has failed or is "
        "late, so rankings use the older prices.")


def test_the_stale_notice_follows_the_due_time(monkeypatch):
    monkeypatch.setattr(components, "PRICES_DUE", time(8, 30), raising=False)
    assert "were due by 1 Dec, 08:30 IST." in _stale(monkeypatch)


def test_stock_page_horizons_in_words_are_the_old_text():
    assert sl.PERIODS == (1, 3, 6, 9, 12) == tuple(config.MOMENTUM_MONTHS)
    assert (sl._n_horizons(), sl._horizon_months()) == ("five", "1, 3, 6, 9 and 12")
    assert _fstring(sl, "with all {") == "with all five horizons scored"
    assert _fstring(sl, "of the {_n_horizons()} horizons scored", hz=3) == "with 3 of the five horizons scored"
    assert _fstring(sl, "Ranked on all") == "Ranked on all five horizons (1, 3, 6, 9 and 12 months)"
    assert _fstring(sl, "horizons; the score", hz=4) == "Ranked on 4 of the five horizons; the score is spread over those it has"
    assert [formats.number_word(n) for n in (0, 1, 5, 9, 10, 11)] == ["zero", "one", "five", "nine", "ten", "11"]


def test_the_trail_puts_the_buy_line_at_the_books_own_size():
    # The buy line sits at y 52 at place `buy`; the old code typed place 20 whatever the book's size.
    assert sl.trail_points([20, 40, None], 40, 20) == [52.0, 110.0, 150.0]
    assert sl.trail_points([30, 40], 40, 30)[0] == 52.0


def test_too_new_words_count_months_as_before():
    assert wl.too_new_words("Nifty 750")[1] == "It needs about three months of prices."


# ── Portfolio (C09-010, C07-021) ────────────────────────────────────────────────────────────────────

def test_portfolio_sell_lines_fall_back_to_the_record(monkeypatch):
    assert pp.sell_lines({"high_pct": 0.8, "buffer_n": 40}) == (20, 40, 0.8)
    assert pp.sell_lines({}) == (20, 40, 0.8)
    assert pp.capital_words(config.MODEL_BOOK_CAPITAL) == "₹1 Cr"
    monkeypatch.setitem(CFG, "high_pct", 0.75)
    monkeypatch.setitem(CFG, "buffer_n", 35)
    assert pp.sell_lines({}) == (25, 35, 0.75)                   # the old code typed 0.8 and 40


def _rank_row(sym, rank, high):
    return {"Symbol": sym, "Rank": rank, "% 50 EMA": 10.0, "% High": high, "Above 50 EMA": True, "Near 52W High": True,
            "CMP": 100.0, "Industry": "Banks", "Short History": "No", "Data Gap": ""}


def _holding(sym):
    return {"Symbol": sym, "Sector / Industry": "Banks", "Company": f"{sym} Ltd", "Entry Date": "2026-11-03",
            "Holding Days": 20, "Shares": 10, "Entry Price": 100.0, "Current Price": 110.0, "Current Value (₹)": 1100.0,
            "Weight %": 5.0, "Day P&L %": 0.1, "P&L since Rebalance (₹)": 100.0, "Return since Entry %": 10.0,
            "Previous Value (₹)": 1099.0, "Value at Rebalance (₹)": 1000.0, "Day P&L (₹)": 1.0}


def _page(cfg):
    rd = pd.DataFrame([_rank_row("NEAR", 1, -5.0), _rank_row("MID", 2, -14.0)])
    return N(table=pd.DataFrame([_holding(s) for s in ("NEAR", "MID")]), rank_df=rd, cfg=cfg, industry_state={},
             trails={}, sizes={}, meta={})


def test_portfolio_spec_reads_the_record_where_its_config_is_silent(monkeypatch):
    monkeypatch.setitem(CFG, "high_pct", 0.75)
    spec = pp.holdings_spec(_page({}))
    assert spec["high_cut"] == 25 and spec["text"]["past_high"] == "past −25%"   # was −20%, the typed 0.8


def _holdings_html(spec: dict) -> str:
    kit = (ROOT / "static" / "dash_charts.js").read_text(encoding="utf-8")
    script = ("globalThis.window = globalThis; window.parent = window;\n"
              "const hold = {innerHTML: '', querySelectorAll: () => []};\n"
              "const card = {querySelector: s => s === '.hold' ? hold : null, querySelectorAll: () => []};\n"
              "globalThis.document = {getElementById: () => card, documentElement: {}, querySelector: () => null};\n"
              "globalThis.getComputedStyle = () => ({getPropertyValue: () => ''});\n"
              + kit + f"\nDashCharts.render('holdings', {json.dumps(spec)});\nconsole.log(JSON.stringify(hold.innerHTML));")
    return json.loads(subprocess.run([NODE, "-e", script], capture_output=True, text=True, check=True).stdout)


def _high_classes(html: str) -> dict[str, str]:
    body = html.split("<tbody>")[1].split("</tbody>")[0]
    return {re.search(r'class="sym">(\w+)<', r).group(1):
            re.findall(r'<td class="num ([^"]*)">([^<]*)</td><td class="rk">', r)[0][0]
            for r in body.split("</tr>") if 'class="sym"' in r}


@needs_node
def test_the_holdings_amber_band_is_the_specs():
    spec = pp.holdings_spec(_page({"high_pct": 0.8, "buffer_n": 40}))
    assert _high_classes(_holdings_html({**spec, "watch_cut": 15})) == {"NEAR": "muted", "MID": "muted"}  # old JS: −12
    assert spec["watch_cut"] == pp.HIGH_WATCH_PCT == 12
    assert _high_classes(_holdings_html(spec)) == {"NEAR": "muted", "MID": "watch"}      # as before: amber from −12%


# ── Guide (C08-051) ─────────────────────────────────────────────────────────────────────────────────

def test_guide_text_is_the_old_text():
    body = gv._body()
    for old in ("Above its 50D EMA and within 20% of its 52-week high.",
                "rebalance every holding goes back to 5% twice a year",
                "and a new buy is 1/20 of the\naccount as it stood at the last reset",
                "<li><b>Caps:</b> a new buy is 5% of the account as it stood at the last reset (a little more\n"
                "than 5% of today's if the book has fallen since)",
                "trimmed only above 15%, not back to 5% (see Weighting)",
                "and the exchange and SEBI fees with GST on them take about 22 bps of it;"):   # C08-052, 4 Dec
        assert old in body, old


# ── One definition (C02-036, C04-005, C05-007, C05-015, C05-026, C04-028) ───────────────────────────

def test_one_definition_each():
    assert bse_fill.ISSUER_PREFIX is nse_identity.ISSUER_PREFIX
    assert tr.SHADOW_CASH_YIELD == config.RISK_FREE_RATE == 0.065
    assert nl.FIRST_DAY.date() == date(2008, 1, 1)
    src = (ROOT / "scripts" / "build_nse_long_prices.py").read_text(encoding="utf-8")
    assert 'default=nl.FIRST_DAY.date())' in src
    assert er.COMPLETE_SHARE == 0.90 and er.PARTIAL_SHARE == 0.10 and {"Q2FY26", "Q3FY26", "Q2FY27"} == er.EX_TATA


def test_calendar_years_use_the_one_year_length():
    curve = pd.Series([1.0, 2.0], index=pd.to_datetime(["2020-01-01", "2021-01-01"]))
    assert bp.calendar_years(curve) == 366 / config.DAYS_PER_YEAR


def test_drift_report_follows_the_parity_audits_tolerance(monkeypatch):
    from src.engine import parity_audit
    curve = pd.Series([1.0, 1.01], index=pd.to_datetime(["2025-12-31", "2026-01-30"]))
    ledger = {"months": {"2026-01": {"strategy": 0.011}}}            # 0.1 point from the recomputed 1.0%
    assert [r["month"] for r in tr.drift_report(ledger, curve)] == ["2026-01"]   # past 5e-4
    monkeypatch.setattr(parity_audit, "DEFAULT_TOLERANCE", 2e-3)
    assert tr.drift_report(ledger, curve) == []                     # the old code typed 5e-4


def test_sector_leadership_warm_up_is_breadths():
    src = (ROOT / "src" / "engine" / "sector_breadth.py").read_text(encoding="utf-8")
    assert "min_periods=ema_warmup(span)" in src and "span * 0.8" not in src
    assert [breadth.ma_warmup(n) for n in (4, 20, 50)] == [5, 16, 40]
    assert [breadth.ema_warmup(n) for n in (20, 50, 200)] == [16, 30, 160], "the 50D asks the ranking's 30 (C05-017)"
