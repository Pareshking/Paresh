"""Backtest (S174): has this rule beaten the market over a long, honest history, and what does it depend on?

Built from mock-up v1, approved by the owner on 21 Nov 2026 with his seven decisions
(docs/BACKTEST_REQUIREMENTS.md): one page of research runs on NSE's long price file
(the tab that replayed the live system's recent months is gone: Portfolio owns the record); the Nifty 500 the headline
benchmark, with each universe's own NSE index "for this universe" and Nifty Total
Market from 2022; "a year" over calendar time; price returns on both sides with the
dividend gap stated; the cost, rule and tax tests stored weekly for the default run
only (data/backtest_reference.json, scripts/build_backtest_reference.py).

Figures: src/engine/backtest_page.py, from one run of `run_backtest`. Every fall from
a peak is `metrics.drawdown`. Type and charts: the Dashboard's (dashboard_home_view,
src/ui/dash_charts.py).
"""
from __future__ import annotations

import hashlib
from time import perf_counter as _perf
import html
import json
import re
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from src.ui import formats as _fmt
from src.ui import missing_words as mw

from src.core.config import (BENCHMARK_SYMBOL, BENCHMARK_SYMBOL_N50, DEFAULT_TRANSACTION_COST_BPS, RISK_FREE_RATE,
                             SESSIONS_PER_YEAR, STATUTORY_COST_BPS)
from src.core import memory
from src.core.market_time import ist_now
from src.engine import backtest_page as bp
from src.engine import backtest_rules as br
from src.engine import compute_gate
from src.engine import early_history as eh
from src.engine import rebalance_calendar
from src.engine import portfolio_report as pr
from src.engine.backtest_export import RunSpec, export_zip, rules_table, trades_file
from src.engine.backtester import ATH_MIN_YEARS_RANGE, SESSIONS_PER_MONTH, IndexListMissing, index_risk, run_backtest
from src.engine.index_universe import INDICES, index_history
from src.engine.pipeline import price_fingerprint
from src.engine.track_record import LATER_FROM, SHADOWS, TRACK_RECORD_CONFIG
from src.ui.sell_rules import change_sentence, exit_ema
from src.loaders.nse_long import FIRST_DAY as LONG_FILE_FROM
from src.loaders import index_total_return as total_return
from src.loaders.price_loader import fetch_benchmark_history
from src.ui import page_kit as kit
from src.ui.system_param import page_href
from src.ui.views.dashboard_home_view import END, HOME_CSS, Chart, Cols, emit, how, sg
from src.ui.views.portfolio_page import history_spec
from src.ui import backtest_snapshot as snapshot
from src.loaders.app_pack import resolve as _pack

e = html.escape
ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT / "data" / "backtest_reference.json"
HISTORICAL_INDUSTRIES = bp.HISTORICAL_INDUSTRIES
BOOK_YIELD = 0.5                    # % a year, the book's dividend yield in the test of 11 Nov 2026 (2020-25 only, S125)
BOOK_YIELD_TEST = "11 Nov 2026"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# How a held stock's weight is set at each rebalance (owner, 11 Nov 2026; decision G of
# 21 Nov 2026: the six-monthly reset is the default, applied from the first month).
# The percentages are the record's own (S264 C08-022): hold_cap 15%, buy_size 5%.
_HOLD_CAP = f"{float(TRACK_RECORD_CONFIG['hold_cap']):.0%}"
_BUY_SIZE = f"{float(TRACK_RECORD_CONFIG['buy_size']):.0%}"
_GAP = f"{1 - float(TRACK_RECORD_CONFIG['high_pct']):.0%}"     # the 52-week-high filter's gap, 20%
REBALANCE_RULES = {
    "live": f"Six-monthly reset: winners run to {_HOLD_CAP}, new buys {_BUY_SIZE} (the live rule)",
    "monthly": "Reset every holding to its target weight at every rebalance",
}


def rebalance_rule_kwargs(rule: str, hold_cap: float | None = None) -> dict:
    """run_backtest keywords for a rebalance rule, the live one from the record's config. `hold_cap`
    (a fraction) replaces the record's 15% cap under the live rule (S219-6); the monthly reset has none."""
    if rule != "live":
        return {}
    cfg = TRACK_RECORD_CONFIG
    return {"hold_cap": cfg["hold_cap"] if hold_cap is None else float(hold_cap), "hold_cap_from": None,
            "buy_size": cfg["buy_size"], "weight_reset_months": tuple(cfg["weight_reset_months"])}


def engine_kwargs(s: dict) -> dict:
    """The settings' own run_backtest keywords (everything but the window's inputs and the caps)."""
    return dict(top_n=s["top_n"], rebal_freq=s["rebal_freq"], weight_method=s["weight_method"],
                config_weights=s["weights"], cost_bps=s["cost_bps"], buffer_n=s["buffer_n"],
                ema_period=s["ema_period"], high_pct=s["high_pct"], score_method=s["score_method"],
                ath_pct=s["ath_pct"], ath_min_years=s["ath_min_years"], exit_ema_period=s["exit_ema_period"],
                exit_high_pct=s["exit_high_pct"], exit_ath_pct=s["exit_ath_pct"],
                score_skip=int(s.get("score_skip") or 0),
                **({"no_buy_index": s["no_buy_index"]} if s.get("no_buy_index") else {}),   # its list: _run
                # The record's fill day applied throughout, as the reset is (S245, owner 1 Dec 2026).
                fill_rule_from=rebalance_calendar.THROUGHOUT,
                # Scored among the day's members at every signal, not from the record's 30 Nov 2026: before it the
                # score's field held stocks that joined the index years later (audit D1; user, 24 Dec 2026).
                members_only_scoring_from=rebalance_calendar.THROUGHOUT,
                **rebalance_rule_kwargs(s["rule"], s.get("hold_cap")))


SCORE_LABELS = {
    "sharpe": "Sharpe of each lookback window (the live system)",
    "return": "Plain return of each lookback window",
}

BT_CSS = """
.bt-tested{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:var(--fs-13);color:var(--c-text_2);border-top:1px solid var(--c-ink);border-bottom:1px solid var(--c-rule_soft);padding:10px 0;margin:0}
.bt-tested b{color:var(--c-ink);font-weight:600}
.bt-tested details{flex-basis:100%}.bt-tested summary{cursor:pointer;color:var(--c-ink);font-weight:600;min-height:28px;display:flex;align-items:center}
.bt-tested summary::-webkit-details-marker{display:none}.bt-tested summary::before{content:"+";font-family:var(--font-mono);color:var(--c-muted);width:16px}.bt-tested details[open] summary::before{content:"−"}
.bt-short{display:none}
.st-key-bt_top [data-testid="stVerticalBlock"]{gap:12px}.dh-brief2.bt-brief{padding:4px 0 0;display:flex;flex-direction:column;gap:14px}
.dh-brief2.bt-brief>*,.dh .dh-brief2.bt-brief .dh-head{margin:0!important}.bt-brief .dh-lede2{max-width:none}
.dh .dh-h1,.dh .dh-h2{text-wrap:balance}.dh-h2.bt-h2s{font-size:var(--fs-24)!important}
.bt-sub{padding:0;display:flex;flex-direction:column;gap:12px}.bt-gap-t{padding-top:var(--sp-4)}
.dh-kpis.bt-k3{grid-template-columns:repeat(3,minmax(0,1fr))}
.dh-how .dh-how-b{max-width:none;grid-template-columns:1fr 1fr;gap:8px 40px}.bt-about p b:not(:first-child){display:inline}.dh-how.bt-one .dh-how-b{grid-template-columns:1fr}
.dh-tab.bt-t.bt-figs{width:100%}.bt-notes{display:flex;flex-direction:column;gap:12px}
.dh-tab.bt-t td.bt-b{font-weight:600}
.bt-warn{margin:0;font-size:var(--fs-13);color:var(--c-caution);max-width:80ch}
.dh-tab.bt-t{min-width:0;width:auto}.bt-t th,.bt-t td{padding-right:22px}.bt-t tbody th{white-space:nowrap}
.dh-tab.bt-checks{min-width:0}.bt-checks td{white-space:normal}.bt-checks td.bt-st{white-space:nowrap;font-weight:600;font-size:var(--fs-12)}
.dh-tab.bt-months{min-width:860px;font-size:var(--fs-12)}.bt-months th,.bt-months td{padding:4px 8px 4px 0}
.bt-months tr.bt-y th{padding-top:12px;border-bottom:1px solid var(--c-rule)}
.dh-note .bt-l{color:var(--c-up)}
@media (max-width:640px){.bt-long{display:none}.bt-short{display:block}.dh-tab.bt-t.bt-figs thead th{white-space:normal!important}.dh-tab.bt-t.bt-figs td,.dh-tab.bt-t.bt-figs th{padding-left:5px!important;padding-right:5px!important}.dh-tab.bt-t.bt-figs th:first-child{padding-left:0!important}.dh-tab.bt-t.bt-figs th:last-child{min-width:74px}.dh-kpis.bt-k3{grid-template-columns:1fr 1fr}.dh-how .dh-how-b{grid-template-columns:1fr}.dh .dh-h2.bt-h2s{font-size:var(--fs-24)!important}
.bt-checks tr{display:grid;grid-template-columns:minmax(0,1fr) auto;border-bottom:1px solid var(--c-rule_soft)}
.bt-checks th,.bt-checks td{border-bottom:0!important}.bt-checks td:nth-child(2){grid-column:1/-1;grid-row:2;padding-top:0}.bt-checks thead{display:none}
.bt-t th,.bt-t td{padding-right:12px}}
"""


# ── Small formats ─────────────────────────────────────────────────────────────


# These read through src/ui/formats (S264 C08-017, C08-018), so a share goes to its percent exactly
# (0.0185 reads 1.9%, where 0.0185 * 100 read 1.8%) and the page writes figures as every other page does.


def _d(t) -> str:
    """A date as the site writes it: "20 Nov 2026"; "–" when missing."""
    return _fmt.date(pd.Timestamp(t))


def _pc(v, digits: int = 1) -> str:
    """A share as an unsigned percentage: 0.0185 -> "1.9%"."""
    return _fmt.pct(v, signed_=False, digits=digits)


def _pcs(v, digits: int = 1) -> str:
    """A share as a signed percentage: 0.0185 -> "+1.9%"."""
    return _fmt.pct(v, digits=digits)


def _big(v) -> str:
    """A long run's total return, whole and grouped: 40.44 -> "+4,044%"."""
    n = _pcs(v, 0)
    return n if _fmt._finite(v) is None or abs(v) < 10 else n[0] + _fmt.grouped(int(n[1:-1])) + "%"


def _pts(v, digits: int = 1) -> str:
    """A gap between two shares, in points: 0.0185 -> "+1.9 pts"."""
    return _fmt.pts(v, digits=digits)


def _t(v) -> str:
    return "" if v is None or not np.isfinite(v) else ("dh-up" if v > 0 else "dh-down" if v < 0 else "")


def _kt(v) -> str:
    return "" if v is None or not np.isfinite(v) else ("up" if v > 0 else "down" if v < 0 else "")


def _num(v: float, digits: int = 1) -> str:
    """An unsigned figure, half away from zero (glossary 12): 0.125 -> "0.13"."""
    return _fmt.signed(abs(float(v)), digits).lstrip("+")


def _ahead_by(v: float, digits: int = 2) -> str:
    """"ahead by 0.12" / "behind by 0.05" / "level": the word carries the sign (S203 bt.lead.6)."""
    if _fmt.reads_zero(v, digits, fraction=True):
        return "level"
    return f"{'ahead' if v > 0 else 'behind'} by {_fmt.fixed(abs(v), digits, fraction=True)}"


def _rules_view():
    """The plain words and the sections on the rule itself (S329): read when drawn, as that module reads this one's formats."""
    from src.ui.views import backtest_rules_view

    return backtest_rules_view


def _count(n: int, word: str) -> str:
    """"3 months", "1 stock": the count in Indian grouping."""
    return f"{_fmt.grouped(int(n))} {word if int(n) == 1 else word + 's'}"


def _rupees(v) -> str:
    """Whole rupees in Indian grouping: "₹1,23,456"; "–" when missing."""
    return _fmt.inr(v)


def _kpis(cells, cls: str = "") -> str:
    """(label, value, value tone, sub)."""
    return (f'<div class="dh-kpis{" " + cls if cls else ""}">' + "".join(
        f'<div class="dh-kpi"><span class="dh-k-l">{e(a)}</span><span class="dh-k-v {t}">{e(v)}</span>'
        f'<span class="dh-k-sub">{e(s)}</span></div>' for a, v, t, s in cells) + "</div>")


def _kick(n: str, text: str) -> str:
    return f'<p class="dh-kick">{e(n)} · {e(text)}</p>'


def fold_table(title: str, head: list[str], rows: list[list[str]]) -> str:
    """A chart's own table, folded (`how`, whose words stand beside the chart here)."""
    full = how("", "", head, rows)
    return '<div class="dh-how">' + full[full.index("<details><summary>Show the table"):].replace("Show the table", e(title), 1)


def sub_kick(text: str) -> str:
    """The kicker of a second question inside a numbered section."""
    return f'<p class="dh-kick">{e(text)}</p>'


def about(what: str, read: str = "", cls: str = "") -> str:
    """The long part of a section's notes: in plain sight on a wide screen, folded on a phone (`how`, without its table).
    Both are the page's own HTML."""
    body = f"<p><b>What it is</b>{what}</p>" + (f"<p><b>How to read it</b>{read}</p>" if read else "")
    return (f'<div class="dh-how bt-about{cls}"><div class="dh-how-b dh-how-wide">{body}</div>'
            f'<details class="dh-how-narrow"><summary>What it is · how to read it</summary><div class="dh-how-b">{body}</div></details></div>')


def _step(lo: float, hi: float) -> float:
    """A line-bar step that puts 40 to 60 lines on the row (PAGE_DESIGN 4.2)."""
    for s in (0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 20.0):
        if (hi - lo) / s <= 60:
            return s
    return 25.0


# ── Inputs ────────────────────────────────────────────────────────────────────


# st.cache_resource, not st.cache_data (S208): cache_data unpickled a fresh copy of the
# long file (~2,500 symbols x 16 years) on every rerun of every session. The callers
# only read it (frame_for reindexes and converts into a new frame);
# tests/test_backtest_long_cache.py holds them to that. app.py drops this cache with
# st.cache_resource.clear() on a new revision and under the memory guard.
@st.cache_resource(show_spinner=False, ttl=3600, max_entries=1)
def _long_file():
    """Closes and report only: traded value is fetched when a floor is set."""
    from src.loaders import nse_long

    return nse_long.load(with_value=False)


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=1)
def _long_value():
    from src.loaders import nse_long

    return nse_long.load_value()


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=1)
def _early_close():
    """NSE's closes of 1997 to 2009, fetched only for a run that starts before 2010 (S334). Read, never written, as the long file."""
    from src.loaders import nse_early

    return nse_early.close()


_RETRY_AFTER = 60.0         # seconds before a failed download is tried again
_early_failed: dict[str, float] = {}


def _kept_only_if_read(read):
    """`read()`'s frame; a failed download is forgotten after a minute, not kept for the cache's hour (S334)."""
    name = read.__name__
    failed = _early_failed.get(name)        # every reader's thread shares it: two may pass here together
    if failed is not None and time.monotonic() - failed >= _RETRY_AFTER:
        _early_failed.pop(name, None)
        read.clear()
    frame = read()
    if frame is None:
        _early_failed.setdefault(name, time.monotonic())
    return frame


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=1)
def _early_value():
    from src.loaders import nse_early

    return nse_early.value()


@st.cache_data(show_spinner=False, ttl=3600, max_entries=16)
def _fingerprint_once(kind: str, stamp: str, inputs: str, _frame: pd.DataFrame) -> str:
    """A run frame's whole-history fingerprint, once per input (S208).

    Only the string is kept, not the frame: holding the run frame and the traded-value
    frame in st.cache_resource cost ~45 MB resident on the page bench, for less than the
    hash it saved. `stamp` names the stored file (its build, last session, object and
    shape) and `inputs` everything the frame is cut by, so a new file or window is a new
    key. The fingerprint still covers every row (owner decision 3B).
    """
    return price_fingerprint(_frame)


def _file_stamp(frame: pd.DataFrame, report: dict | None = None) -> str:
    report = report or {}
    last = frame.index[-1] if len(frame.index) else "-"
    return f"{report.get('built')}|{report.get('last_session')}|{id(frame)}|{frame.shape}|{last}"


def _run_frame(close: pd.DataFrame, report: dict, key: str, columns, end: pd.Period,
               to_latest: bool) -> tuple[pd.DataFrame, str]:
    """The run's price frame, built per rerun as before, and its fingerprint, hashed once."""
    frame = bp.frame_for(close, columns, end, to_latest)
    cols = hashlib.md5(",".join(map(str, sorted(map(str, columns)))).encode()).hexdigest()
    fingerprint = _fingerprint_once("run", _file_stamp(close, report), f"{key}|{end}|{bool(to_latest)}|{cols}", frame)
    return frame, fingerprint


def _traded(value: pd.DataFrame, cols: list, last) -> tuple[pd.DataFrame, str]:
    """The run's average traded value, per rerun as before, and its fingerprint, hashed once."""
    from src.loaders import nse_long

    traded = nse_long.average_value(value.reindex(columns=cols).loc[:last])
    cols_key = hashlib.md5(",".join(map(str, cols)).encode()).hexdigest()
    fingerprint = _fingerprint_once("traded", _file_stamp(value), f"{cols_key}|{pd.Timestamp(last)}", traded)
    return traded, fingerprint


def _reference() -> dict | None:
    """The weekly stored tests, when they were worked out for the run this page opens on; else None. A file made with other
    settings is as good as none: its figures would stand beside a run they do not belong to (S329)."""
    try:
        ref = json.loads(Path(_pack(REFERENCE)).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return ref if bp.is_default_reference(ref) else None


def _history_bounds() -> dict | None:
    """The long file and the months it can test, before any choice is made."""
    loaded = _long_file()
    if loaded is None:
        kit.page_empty("No long price file yet.",
                       "It is built each week from NSE's daily files; the Backtest runs once it is in.", kicker="Backtest")
        return None
    close, _value, report = loaded
    # A year of prices before the first month, for the 12-month lookback and the EMA.
    first = pd.Period(close.index[0], freq="M") + 13
    last = pd.Period(close.index[-1], freq="M") - 1
    if first > last:
        kit.page_empty("No completed month to test yet.",
                       "The long price file needs a year of prices before its first month.", kicker="Backtest")
        return None
    # The months before 2010 are offered from their lists alone; their prices are fetched when a run asks for them (S334).
    early = eh.lists()
    months = list(pd.period_range(min(first, eh.FIRST_MONTH) if early else first, last, freq="M"))
    return {"close": close, "report": report, "months": months, "long_first": first, "early": early,
            "opens": bp.DEFAULT_START if bp.DEFAULT_START in months else months[0]}


def _history_inputs(rank_df: pd.DataFrame, choice: dict, bounds: dict) -> dict | None:
    """The run's inputs for the settings applied, or None when it cannot run.

    Owner, 3 Oct 2026: any index from Jan 2010, a start and end month, and a traded-value
    floor; size from the index tier. Prices are NSE's own (src/loaders/nse_long.py),
    membership each index's own point-in-time timeline (src/engine/index_universe.py).
    """
    from src.engine import index_universe as iu

    close, report = bounds["close"], bounds["report"]
    key = choice["index"]
    membership = iu.index_history(key)
    if membership is None:
        kit.note(f"No membership history for {iu.INDICES[key]}.", kind="warning")
        return None
    start, end = choice["start"], choice["end"]
    first = max(iu.first_month(membership), bounds.get("long_first", bounds["months"][0]))
    old = None
    if start < bp.DEFAULT_START and eh.has(key, bounds.get("early")):
        # Before 2010 (S334): the period's own prices and lists, joined to the long file's.
        old = _kept_only_if_read(_early_close)
        if old is None:
            kit.note("The prices before 2010 are not available right now.", f"The test starts in {first:%b %Y} instead.", kind="warning")
        else:
            membership = eh.join_membership(key, membership, bounds["early"])
            first = eh.first_month(membership)
    moved = None
    if start < first:
        # An index whose list begins later than the month asked for starts there, said only when the reader moved the
        # start (the default always starts at the list's first month).
        moved = None if start == bounds.get("opens", bounds["months"][0]) else f"{iu.INDICES[key]}'s point-in-time list begins {first.strftime('%b %Y')}, so the test starts there."
        start = first
    if start > end:
        kit.note(f"{iu.INDICES[key]} has no completed month in the window chosen.",
                 f"Its list begins {first.strftime('%b %Y')}; move the start or end month.", kind="warning")
        return None
    floor = float(choice["floor"] or 0.0)
    to_latest = end == bounds["months"][-1]
    ever, period, share_floor = iu.ever_members(membership), None, float(choice.get("early_floor") or 0.0)
    if old is not None:
        close, gate, stopped = _early_frames(old, close, ever, float(choice.get("early_stop", EARLY_STOP)) / 100.0, share_floor)
        if gate is None:
            kit.note("Traded value before 2010 is not available right now, so that floor is off for this run.", kind="warning")
            share_floor = 0.0
            close, gate, stopped = _early_frames(old, bounds["close"], ever, float(choice.get("early_stop", EARLY_STOP)) / 100.0, 0.0)
        period = {"stop": float(choice.get("early_stop", EARLY_STOP)), "floor": share_floor, "costs": bool(choice.get("early_costs", True)),
                  "gate": gate, "stopped": stopped}
    frame, close_fingerprint = _run_frame(close, report, key + (f"|early|{period['stop']:g}|{share_floor:g}|{bounds['months'][-1]}" if period else ""),
                                          ever, end, to_latest)
    cols = list(frame.columns)
    if period:
        period["gate"] = period["gate"].reindex(index=frame.index, columns=cols)
        close_fingerprint += f"_early_{period['stop']:g}_{share_floor:g}"

    # Today's list's industries, then the leavers' (bp.industry_map): the same map the weekly
    # reference uses, so the stored tests re-run exactly this page's default.
    sec, unlabelled = bp.industry_map(cols, bp.index_file_industries())
    # The labels in force at each month's signal before a recorded TradingView change (S264 C10-047).
    sec_before = bp.industry_history(cols, bp.index_file_industries(), sec)

    if period:
        sec = eh.sectors(bounds["early"], cols, sec)
        unlabelled = sum(1 for c in cols if str(sec.get(c, "Unlabelled")).startswith("Unlabelled"))

    traded = traded_fingerprint = None
    if floor:
        value = _long_value()
        if value is not None and period:
            before = _kept_only_if_read(_early_value)
            value = None if before is None else eh.join_value(before, value, cols)
        if value is None:
            kit.note("Traded value is not available right now, so the floor is off for this run.", kind="warning")
            floor = 0.0
        else:
            traded, traded_fingerprint = _traded(value, cols, frame.index[-1])

    return {"key": key, "close": frame, "close_fingerprint": close_fingerprint, "membership": membership, "start": start, "end": end,
            "months": (end - start).n + 1, "floor": floor, "traded_value": traded,
            "traded_fingerprint": traded_fingerprint, "moved": moved,
            "sector_map": sec, "sector_before": sec_before, "unlabelled": unlabelled, "name": iu.INDICES[key],
            "built": report.get("built"), "last_session": report.get("last_session"),
            "priced": report.get("symbols_priced"), "to_latest": to_latest, "first": first,
            "latest": bounds["months"][-1], "early": period}


EARLY_STOP = 50.0       # % of its last price a share that fails is sold at, before 2010 (S331's plan)


def _early_frames(early: pd.DataFrame, long: pd.DataFrame, ever, stop: float, floor: float):
    """(closes from 1997 to date under the period's rules, what may be bought at each signal, when each share was silent) for
    a list's members; the second is None when a floor is asked for and the traded values cannot be had."""
    share = None
    cols = sorted(set(ever) & (set(early.columns) | set(long.columns)))
    if floor:
        value = _kept_only_if_read(_early_value)
        if value is None:
            return long, None, {}
        from src.loaders import nse_early
        share = nse_early.share(value[[c for c in value.columns if c in set(cols) or c == nse_early.ALL]])
    joined, _unscaled = eh.join_close(early[[c for c in cols if c in early.columns]], long[[c for c in cols if c in long.columns]])
    told = eh.lists() or {}
    return eh.period_rules(joined, share, stop_value=stop, floor=floor, paid=told.get("paid", ()), nothing=told.get("nothing", ()))


OPEN_MIRROR = "bt_change_open__v"


def _remember_open() -> None:
    st.session_state[OPEN_MIRROR] = bool(st.session_state.get("bt_change_open"))


def _settings_form(weights: tuple[float, ...], liquidity_floor_cr: float, bounds: dict) -> dict:
    """Every setting in one form; nothing runs until Apply (owner, 9 Oct 2026)."""
    from src.engine import index_universe as iu
    from src.ui import rule_settings

    # Configuration's Buy and sell rules: the live rules unless the reader set others there (owner, 29 Nov 2026).
    r = rule_settings.rules()
    lo, hi = rule_settings.HIGH_OFF_RANGE

    # Opens in place under the settings line; open or shut, it stays so for the session (S219-6).
    with st.expander("Change the test", icon=":material/tune:", expanded=bool(st.session_state.get(OPEN_MIRROR)),
                     key="bt_change_open", on_change=_remember_open):
        with st.form("bt_settings", border=False):
            choice: dict = {}
            st.markdown("**Window**")
            h1, h2 = st.columns([1, 2])
            choice["index"] = h1.selectbox(
                "Universe", list(iu.INDICES), format_func=iu.INDICES.get,
                index=list(iu.INDICES).index(bp.DEFAULT_INDEX), key="bt_hist_index")
            months = bounds["months"]
            choice["start"], choice["end"] = h2.select_slider(
                "Start and end month", months, value=(bounds.get("opens", months[0]), months[-1]),
                format_func=lambda m: m.strftime("%b %Y"), key="bt_hist_months",
                help="The Nifty 500 and Nifty 50 go back to July 1999, the Nifty 100 to February 2000. An index whose "
                     "point-in-time list begins later starts there.")
            choice["floor"] = st.number_input(
                "Minimum traded value (₹ Cr, 20-day average; 0 = off)", min_value=0.0,
                max_value=500.0, value=float(liquidity_floor_cr or 0.0), step=1.0, key="bt_hist_floor")

            if bounds.get("early"):
                st.markdown("**Years before 2010** · part of the same test: a start before January 2010 runs these rules straight through, on older "
                            "prices joined to the ones after. These three settings apply to those years only")
                p1, p2 = st.columns(2)
                choice["early_stop"] = p1.number_input(
                    "A share that fails is sold at (% of its last price)", min_value=0.0, max_value=100.0, value=EARLY_STOP,
                    step=10.0, key="bt_early_stop",
                    help="A share with no trade on NSE or BSE for 20 sessions is sold at this. 50 assumes a loss of half. A share that was "
                         "merged, restructured or bought out is sold at its last price, whatever is set here: its holder was paid.")
                choice["early_floor"] = p2.number_input(
                    "Smallest share of all trading (millionths; 0 = off)", min_value=0.0, max_value=1000.0, value=0.0, step=5.0,
                    key="bt_early_share",
                    help="A rupee amount means different things in 2000 and 2009, so this is a part of the day's whole turnover, NSE and BSE together: the "
                         "middle value of the last 60 sessions. 10 was about ₹4 lakh a day in 2001.")
                choice["early_costs"] = st.checkbox(
                    "Charge the trading costs of the time", value=True, key="bt_early_costs",
                    help="3% a round trip to 2000, 1.2% to September 2004, 1% to 2009. Off: the cost set below, for every year.")

            st.markdown("**Portfolio**")
            c1, c2 = st.columns(2)
            top_n = c1.number_input("Holdings", min_value=1, max_value=100, value=r["cfg_r_top_n"], step=1, key="bt_top_n")
            keep_rank = c2.number_input(
                "Keep a holding while its rank is within the top", min_value=1, max_value=750,
                value=r["cfg_r_keep"], step=1, key="bt_keep_rank",
                help="A stock already held is sold only when it ranks below this. Below the number of "
                     "holdings it is raised to it.")
            c3, c4 = st.columns(2)
            rebal = c3.number_input(
                "Rebalance every (trading days)", min_value=1, max_value=SESSIONS_PER_YEAR,
                value=int(TRACK_RECORD_CONFIG["rebal_freq"]), step=1, key="bt_rebal_days",
                help=f"{SESSIONS_PER_MONTH} = monthly: {rebalance_calendar.TIMING} (the live system from the January 2027 "
                     "book). Any other number: every that many sessions.")
            weighting = c4.selectbox("Weighting", ["Equal Weight", "Inverse Volatility"],
                                     format_func={"Equal Weight": "Equal weight",
                                                  "Inverse Volatility": "Inverse volatility"}.get,
                                     index=0, key="bt_weight_scheme")
            rule = st.selectbox(
                "Rebalance rule", list(REBALANCE_RULES), format_func=REBALANCE_RULES.get, index=0,
                key="bt_rebalance_rule",
                help="The live book, from the 30 Nov 2026 signal: holdings keep their drifted weight (cut "
                     f"back only above {_HOLD_CAP}), each new buy is {_BUY_SIZE} of the account at the last reset, and every "
                     "holding goes back to its target weight in March and September. Applied here from the "
                     "first month. The other rule resets every holding at every rebalance, as the record did "
                     "before.")
            hold_cap = st.number_input(
                "Cut a holding back when it grows past (% of the book)", min_value=5.0, max_value=100.0,
                value=float(TRACK_RECORD_CONFIG["hold_cap"]) * 100, step=1.0, key="bt_hold_cap",
                help="Under the six-monthly reset a holding keeps the weight its price moves gave it and is cut back "
                     f"to this only when it grows past it. {_HOLD_CAP} is the live rule. The monthly reset puts every "
                     "holding back to its target each month, so this setting does not apply to it.")
            cost = st.number_input(
                "Trading cost (bps a round trip)", min_value=0.0, max_value=300.0,
                value=float(DEFAULT_TRANSACTION_COST_BPS), step=1.0, key="bt_cost",
                help=f"{DEFAULT_TRANSACTION_COST_BPS:g} bps: about {STATUTORY_COST_BPS} bps of it is statutory: "
                     f"{_fmt.STATUTORY_CHARGES}. The rest pays the spread, which has not been measured.")

            st.markdown("**Rules** · to buy, a stock must pass every buy rule; a holding is kept while it "
                        "passes every keep rule (blank = same as buy)")
            st.caption("These open on Configuration → Buy and sell rules, which also lists what the backtests "
                       "found for each.")
            b_col, k_col = st.columns(2)
            b_col.caption("To buy")
            k_col.caption("To keep holding")
            ema_period = b_col.number_input(
                "Close above its EMA of (sessions)", min_value=2, max_value=400, value=r["cfg_r_ema"],
                step=1, key="bt_ema_period", help=f"The live system uses {int(TRACK_RECORD_CONFIG['ema_period'])}.")
            exit_ema = k_col.number_input(
                "Close above its EMA of (sessions) ", min_value=2, max_value=400, value=r["cfg_r_exit_ema"],
                step=1, key="bt_exit_ema", placeholder="same as buy",
                help="The exit average: a holding is sold when its close falls below this average; one still above the buy "
                     f"rule's average is kept. Blank = the buy rule's average. {change_sentence()}")
            off_52w = b_col.number_input(
                "Within this % of its 52-week high", min_value=lo, max_value=hi, value=float(r["cfg_r_52w"]),
                step=0.5, key="bt_52w_off", help=f"The live system uses {_GAP}.")
            exit_52w = k_col.number_input(
                "Within this % of its 52-week high ", min_value=lo, max_value=hi, value=r["cfg_r_exit_52w"],
                step=0.5, key="bt_exit_52w", placeholder="same as buy",
                help="A holding is sold when its close is further than this below its 52-week high. Blank = the "
                     f"buy rule's {_GAP} (the live system).")
            off_ath = b_col.number_input(
                "Within this % of its all-time high (blank = no rule)", min_value=lo,
                max_value=hi, value=r["cfg_r_ath"], step=0.5, key="bt_ath_off", placeholder="no rule",
                help=f"All-time high = the highest close on file up to each signal date, since {LONG_FILE_FROM.year}.")
            exit_ath = k_col.number_input(
                "Within this % of its all-time high ", min_value=lo, max_value=hi, value=r["cfg_r_exit_ath"],
                step=0.5, key="bt_exit_ath", placeholder="same as buy")
            ath_years = st.number_input(
                "All-time-high rule: years of prices on file before it applies", min_value=ATH_MIN_YEARS_RANGE[0],
                max_value=ATH_MIN_YEARS_RANGE[1], value=float(r["cfg_r_ath_years"]), step=0.5, key="bt_ath_years",
                help=f"The price history starts in {LONG_FILE_FROM:%b %Y}, so a stock trading before then may have its real "
                     "peak earlier. Such a stock is held to the all-time-high rule only after this many years "
                     "of prices on file; a stock that listed later is held to it from the first day.")

            no_buy = st.selectbox(
                "Never buy a stock that is in the", list(rule_settings.NO_BUY), format_func=rule_settings.NO_BUY.get,
                index=list(rule_settings.NO_BUY).index(r["cfg_r_no_buy"]), key="bt_no_buy",
                help="Read on NSE's list of the day. A stock already held may stay when it joins. The live system has no such "
                     "rule; the practice record “Best mix” leaves out the Nifty 100.")

            st.markdown("**Score** · how stocks are ranked")
            sc1, sc2 = st.columns([2, 1])
            score = sc1.radio("Score each lookback window by", list(SCORE_LABELS),
                              format_func=SCORE_LABELS.get, key="bt_score", horizontal=True,
                              index=list(SCORE_LABELS).index(r["cfg_r_score"]),
                              help="Sharpe: each window's return divided by its ups and downs (the live system). "
                                   "Plain return: the window's return alone, so a jumpy stock scores as high as "
                                   "a steady one with the same gain.")
            skip = sc2.number_input(
                "Leave out the latest sessions (days)", min_value=0, max_value=63, value=r["cfg_r_skip"], step=1,
                key="bt_score_skip",
                help="The score is read this many sessions before each signal day, so the last few days' moves "
                     "do not count; the filters and the purchase stay on the signal day. 0 = the live system.")
            st.caption("Lookback weights · how much each window counts in the score")
            bw = st.columns(5)
            active = tuple(
                bw[i].slider(lbl, 0.0, 1.0, float(weights[i]), 0.05, key=f"btw_{i + 1}")
                for i, lbl in enumerate(["1M", "3M", "6M", "9M", "12M"])
            )
            st.caption("A setting chosen after seeing its result on this same history flatters the result: only "
                       "months after a rule was fixed test it. The 30-holding settings from the 12 Oct 2026 sweep "
                       "are recorded forward as a shadow book (Portfolio), not offered here as advice.")
            st.form_submit_button("Apply", type="primary", icon=":material/play_arrow:", use_container_width=True)

    def frac(off):
        return None if off is None else 1.0 - float(off) / 100.0

    return {
        "history": choice,
        "top_n": int(top_n), "rebal_freq": int(rebal), "weight_method": weighting,
        "buffer_n": max(int(keep_rank), int(top_n)), "cost_bps": float(cost),
        "ema_period": int(ema_period), "high_pct": frac(off_52w), "ath_pct": frac(off_ath),
        "exit_ema_period": None if exit_ema is None else int(exit_ema),
        "exit_high_pct": frac(exit_52w), "exit_ath_pct": frac(exit_ath),
        "ath_min_years": float(ath_years),
        "score_method": score, "weights": active, "rule": rule, "score_skip": int(skip), "no_buy_index": no_buy or None,
        "hold_cap": float(hold_cap) / 100.0,
    }


def is_default(s: dict, h: dict, stock_cap: float, sector_cap: float, cfg: dict = bp.DEFAULT_CONFIG) -> bool:
    """The run the page opens on, and the one data/backtest_reference.json tests: the live rules. With `cfg`, whether the run
    is the same one on that config's rules (TRACK_RECORD_CONFIG: the run the page opened on to 25 Dec 2026)."""
    from src.ui import rule_settings
    return (h["key"] == bp.DEFAULT_INDEX and not h.get("early") and h["start"] == h["first"] and h["end"] == h["latest"]
            and not h["floor"] and s["top_n"] == cfg["top_n"] and s["buffer_n"] == cfg["buffer_n"]
            and s["rebal_freq"] == cfg["rebal_freq"] and s["weight_method"] == cfg["weight_method"] and s["rule"] == bp.DEFAULT_RULE
            and s["cost_bps"] == cfg["cost_bps"] and s["ema_period"] == cfg["ema_period"]
            and abs((s["high_pct"] or 0) - cfg["high_pct"]) < 1e-9 and s["ath_pct"] is None
            and int(s["exit_ema_period"] or s["ema_period"]) == exit_ema(cfg)
            and s["exit_high_pct"] is None and s["exit_ath_pct"] is None
            and s["score_method"] == rule_settings.RULES["cfg_r_score"][0] and not s.get("score_skip") and not s.get("no_buy_index")
            and (s.get("hold_cap") is None or abs(s["hold_cap"] - cfg["hold_cap"]) < 1e-9)
            and np.allclose(s["weights"], cfg["config_weights"])
            and abs(stock_cap - cfg["stock_cap"]) < 1e-9 and abs(sector_cap - cfg["sector_cap"]) < 1e-9)


# ── The page's parts ───────────────────────────────────────────────────────────


def tested_items(s: dict, h: dict) -> list[str]:
    """The run's settings in short plain words, in the order of the form (S219-6)."""
    rebal = (f"monthly, {rebalance_calendar.TIMING}" if s["rebal_freq"] == SESSIONS_PER_MONTH else f"every {s['rebal_freq']} sessions")
    skip = int(s.get("score_skip") or 0)
    items = [h["name"], f"{h['start'].strftime('%b %Y')} to {h['end'].strftime('%b %Y')}",
             f"{s['top_n']} holdings", f"keep to rank {s['buffer_n']}", f"rebalanced {rebal}",
             f"skip {skip} day{'' if skip == 1 else 's'}",
             "Sharpe score" if s["score_method"] == "sharpe" else "plain-return score",
             f"buy above its {s['ema_period']}D EMA", f"within {(1 - s['high_pct']) * 100:g}% of its 52-week high"]
    if s["ath_pct"] is not None:
        items.append(f"within {(1 - s['ath_pct']) * 100:g}% of its all-time high")
    if s["ath_pct"] is not None or s["exit_ath_pct"] is not None:
        items.append(f"all-time high: the highest close since {h['close'].index[0]:%b %Y}, applied after "
                     f"{s['ath_min_years']:g} years on file")
    if s.get("no_buy_index"):
        items.append(f"nothing bought from the {INDICES[s['no_buy_index']]}")
    if s["exit_ema_period"] is not None:
        items.append(f"sell below its {s['exit_ema_period']}D EMA")
    if s["exit_high_pct"] is not None:
        items.append(f"sell beyond {(1 - s['exit_high_pct']) * 100:g}% below its 52-week high")
    if s["exit_ath_pct"] is not None:
        items.append(f"sell beyond {(1 - s['exit_ath_pct']) * 100:g}% below its all-time high")
    if s["rule"] == "live":
        cap = s.get("hold_cap")
        cap = TRACK_RECORD_CONFIG["hold_cap"] if cap is None else cap
        items.append(f"six-monthly reset, winners run to {cap * 100:g}%")
    else:
        # The run's own weights, not the record's 5%: a 30-holding inverse-volatility run read "monthly reset to 5%"
        # (S264 C08-022; decided by rule, owner to confirm). The holding count is said earlier in the line.
        items.append("monthly reset to equal weights" if s["weight_method"] == "Equal Weight" else
                     f"monthly reset to {s['weight_method'].lower()} weights")
    if s["weight_method"] != "Equal Weight":
        items.append(s["weight_method"].lower())
    if not np.allclose(s["weights"], TRACK_RECORD_CONFIG["config_weights"]):
        # Two places, half up, with the leading zero the page's other ratios carry: 0 read ".00" beside ".25" and
        # "1.00" (S264 C08-028).
        items.append("lookback weights " + " / ".join(_fmt.fixed(w, 2) for w in s["weights"]))
    # The caps set on Configuration: requirement row 3 asks for every setting of the run, and these two were left out (S329).
    if s.get("stock_cap") is not None and s.get("sector_cap") is not None:
        items.append(f"at most {_pc(s['stock_cap'], 1).replace('.0%', '%')} in a stock when bought")
        items.append(f"at most {_pc(s['sector_cap'], 1).replace('.0%', '%')} in a sector")
    if h["floor"]:
        items.append(f"traded value ₹{h['floor']:g} Cr or more")
    early = h.get("early")
    if early:
        items.append(f"before 2010, a share that fails is sold at {early['stop']:g}% of its last price")
        if early["floor"]:
            items.append(f"before 2010, at least {early['floor']:g} millionths of all trading")
    items.append(f"{EARLY_COSTS_SHORT}, then {s['cost_bps']:g} bps from 2010" if early and early["costs"] else f"{s['cost_bps']:g} bps a round trip")
    return items


EARLY_COSTS_SHORT = "a round trip costs 3% to 2000, 1.2% to Sep 2004, 1% to 2009"


def cost_words(cost_bps: float) -> str:
    """The trust table's costs row. A run charged less than the statutory charges alone says so: "10 bps a round
    trip: about 22 statutory" read as if the 10 held them (S264 C08-022; decided by rule, owner to confirm)."""
    if cost_bps >= STATUTORY_COST_BPS:
        said = (f"{cost_bps:g} bps a round trip: about {STATUTORY_COST_BPS} statutory, the rest for the spread, which has not been "
                "measured.")
    else:
        said = (f"{cost_bps:g} bps a round trip, less than the statutory charges alone (about {STATUTORY_COST_BPS} bps), so every "
                "figure here is better than a real book would get.")
    return said + " The last book’s sale is not charged."


def tested_line(s: dict, h: dict) -> str:
    """The one line first on the page: what this run tested, "Change the test" right under it."""
    items = tested_items(s, h)
    # A phone reads the list, the window, the holdings and the cost; the rest unfolds in place (S342; the line stays
    # first on the page, S219-6). A wide screen has room for all of them.
    return ('<div class="bt-tested" aria-label="What was tested"><span class="bt-long"><b>What was tested</b> '
            + e(" · ".join(items)) + '</span><span class="bt-short"><b>What was tested</b> ' + e(" · ".join([*items[:3], items[-1]]))
            + f'</span><details class="bt-short"><summary>All {len(items)} settings</summary>{e(" · ".join(items))}</details></div>' + (f'<p class="dh-note">{e(note)}</p>' if (note := live_rule_note(s)) else ""))


def live_rule_note(s: dict) -> str:
    """Said under the settings of a run that sells by the rule to December 2026, so its figures are not read as the live
    rule's (S329). Nothing for the live rule, which the page opens on, or for a rule of the reader's own."""
    now, old = bp.DEFAULT_CONFIG, TRACK_RECORD_CONFIG
    if (int(s["exit_ema_period"] or s["ema_period"]), int(s["buffer_n"])) != (exit_ema(old), int(old["buffer_n"])):
        return ""
    return (f"This run sells by the {br.TO_DECEMBER_NAME}: below the {exit_ema(old)}D EMA or past rank {int(old['buffer_n'])}. The live "
            f"rule, from the {LATER_FROM:%B %Y} book, sells below the {exit_ema(now)}D EMA or past rank {int(now['buffer_n'])}; “The live "
            "rule” under Compare with another rule sets it beside this run.")


def _against(b, name: str = "Nifty 500") -> str:
    """", against a gain of 12.1% for the Nifty 500"; nothing when the index figure is missing (S203 bt.head.1)."""
    if b is None or (isinstance(b, float) and not np.isfinite(b)):
        return ""
    return f", against a {'gain' if b >= 0 else 'loss'} of {_pc(abs(b))} for the {name.removeprefix('the ')}"


def _bm(f: dict) -> str:
    """The headline benchmark's name: the Nifty 500, or the chosen universe's own index."""
    return f.get("bm_name") or "Nifty 500"


def _updown(v) -> str:
    return "–" if v is None else f"{'up' if v >= 0 else 'down'} {_pc(abs(v))}"


NAV = (("s-lead", "What it made"), ("s-falls", "How bad it got"), ("s-years", "How steady it was"), ("s-depends", "What it depends on"),
       ("s-trust", "Can it be trusted"), ("s-trades", "Trades and sales"), ("s-compare", "Another rule"))


def head(f: dict) -> list:
    """The first screen (S342): the date line, the answer, two sentences and the page's sections, the growth chart beside
    them, the four tiles under both."""
    sm, h = f["summary"], f["h"]
    # Colour on the figure only, by its side of the index's (S237 G2; it was the whole phrase, S219 2).
    if sm.a_year is not None:
        ahead = None if sm.bench_a_year is None else sm.a_year >= sm.bench_a_year
        # The verb carries the sign, never a signed figure after "made" (S203 bt.head.1).
        title = (e(f"Since {sm.first:%B %Y}, this rule {'made' if sm.a_year >= 0 else 'lost'} ") + kit.verdict(_pc(abs(sm.a_year)), ahead)
                 + e(" a year" + _against(sm.bench_a_year, _bm(f)) + ", before tax."))
    else:
        ahead = None if sm.total is None or sm.bench_total is None else sm.total >= sm.bench_total
        verb = "returned" if sm.total is None or sm.total >= 0 else "lost"
        title = (e(f"Over {sm.months} months, this rule {verb} ") + kit.verdict(_pc(None if sm.total is None else abs(sm.total)), ahead)
                 + e(_against(sm.bench_total, _bm(f)) + "."))
    who = (f"The live rules, as they stand from the {LATER_FROM:%B %Y} book," if f["default"] else
           f"The rules to {LATER_FROM - 1:%B %Y}," if f.get("to_december") else "these rules,")
    early = h.get("early")
    cost = (f"the costs of the time ({EARLY_COSTS_SHORT.removeprefix('a round trip costs ')}, {f['s']['cost_bps']:g} bps from 2010)" if early and early["costs"]
            else f"{f['s']['cost_bps']:g} bps a round trip")
    # How bad it got, then what this is (S342): the first screen says what the rule made, its worst fall and why to doubt it.
    worst, bw = (x[0].depth if x else None for x in (f["falls"], f["bench_falls"]))
    fell = "" if worst is None else (f"At its worst the rule stood {_pc(-worst)} below its peak" + ("" if bw is None else f"; the {_bm(f)}, {_pc(-bw)}") + ". ")
    lede = (f"{fell}This is a replay of the past, not a forecast: {who[0].lower() + who[1:]} on the {h['name']} as it stood each month, at NSE’s closes, "
            f"after {cost}, price returns on both sides."
            + (" The selling rule was picked on this same history, which flatters the result." if f["default"] else ""))
    left = [f'<section class="dh-brief2 bt-brief" aria-label="Backtest in brief"><p class="dh-date">Backtest · {_d(sm.first)} to {_d(sm.last)}</p>'
            f'<h1 id="s-top" class="dh-h1 dh-head">{title}</h1><p class="dh-lede2">{e(lede)}</p>']
    if h.get("moved"):
        left.append(f'<p class="dh-note">{e(h["moved"])}</p>')
    if not f["default"]:
        left.append('<p class="bt-warn"><span class="warn-word">Warning:</span> These settings differ from the live rules. A setting chosen after seeing its result '
                    'on this same history flatters the result; only months after a rule was fixed test it.</p>')
    nav = "".join(f'<a href="#{a}" class="dh-pill">{e(t)}</a>' for a, t in NAV)
    left.append(f'<nav class="dh-pills" aria-label="On this page">{nav}</nav>{_rules_view().words_fold()}</section>')
    return [Cols(left, [growth_chart(f)], (1.22, 1)), lead_tiles(f)]


# Where the stored tests would stand, until the weekly job has run on the rules the page opens on (S329).
WEEKLY_TEST = "The weekly test runs on Sunday; until then there is no figure to show for these rules."

# What drops when the app's copy of NSE's index files cannot be read (S264 C08-025): each is said in one line where it
# would have been, in the words of the missing-own-index sentence (#763), not left out without a word.
TM_UNREAD = "Nifty Total Market’s closes could not be read for this run, so its column is not shown."
WINDOWS_UNREAD = ("NSE’s index closes could not be read for this run, so the comparison with Nifty200 Momentum 30 and "
                  "Nifty Total Market is not shown.")


def _dividend_lead(bm: str, sm, tr) -> str:
    """The lead over the index with every dividend, measured (NSE's total return index), and what it still leaves out."""
    return (f". <b>With every dividend put back in</b>, the {bm} made {_pc(tr.bench_a_year)} a year and not {_pc(sm.bench_a_year)}, so the "
            f"lead is {_pts(tr.lead)} a year and not {_pts(sm.lead)}. That is a little hard on the rule, whose own smaller dividends are "
            f"left out: its dividend yield was about {BOOK_YIELD:.1f}% a year when it was measured (the rules to "
            f"{LATER_FROM - 1:%B %Y}, 2020–25).")


def _dividend_unread(bm: str) -> str:
    return f". The {bm}’s dividend yield in NSE’s file could not be read for this run, so what it takes off the lead is not shown."


def _dividend_gap(f: dict, bm: str, dy: float) -> str:
    """The index's yield over the run's months, and what it takes off the lead (S264 C08-024).

    The book's 0.5% was measured on the rules to December 2026, 2020-25: it is subtracted only on that run (it was the
    default run to 25 Dec 2026, S329). On any other the rule's yield was not measured; it is not below zero, so the
    index's yield is the most the gap can be."""
    to = f.get("div_yield_to")
    span = (f"from {f['div_yield_from']:%b %Y} to {to:%b %Y}" if to is not None and f["h"].get("to_latest") is False
            else f"since {f['div_yield_from']:%b %Y}")
    head = f". NSE’s file puts the {bm}’s dividend yield at {dy:.1f}% a year on average {span}"
    if f.get("to_december"):
        return (head + f"; in a test of {BOOK_YIELD_TEST} the book’s was about {BOOK_YIELD:.1f}%, measured 2020–25 "
                f"only. Against the index with every dividend, the lead is about {dy - BOOK_YIELD:.1f} points a year "
                "smaller than shown.")
    return (head + f". Against the index with every dividend, the lead is up to {dy:.1f} points a year smaller than "
            f"shown: these rules’ own dividends were not measured (under the rules to {LATER_FROM - 1:%B %Y} they were about "
            f"{BOOK_YIELD:.1f}% a year, 2020–25).")


def _beside(f: dict):
    """(the Nifty 500 beside another universe's index, the headline index with every dividend), each a summary or None."""
    return (f.get("summary_n500") if f.get("bm_col") == "uidx" else None), f.get("summary_tri")


def lead_tiles(f: dict) -> str:
    sm, bm = f["summary"], _bm(f)
    s5, tr = _beside(f)                             # tr: owner, 27 Dec 2026
    return _kpis([
        # A coloured change carries its sign (S193 J: never colour alone).
        ("A year, compounded", _pcs(sm.a_year) if sm.a_year is not None else "–", _t(sm.a_year),
         (f"{bm} {_pc(sm.bench_a_year)}" + (f", {_pc(tr.bench_a_year)} with dividends" if tr else "")
          + (f" · Nifty 500 {_pc(s5.bench_a_year)}" if s5 else ""))
         if sm.a_year is not None else "needs 12 months"),
        (f"Lead over the {bm}", _pts(sm.lead) if sm.lead is not None else _pts(sm.total - sm.bench_total),
         _t(sm.lead if sm.lead is not None else sm.total - sm.bench_total), ("a year" if sm.lead is not None else "over the run")
         + (f" · {_pts(tr.lead if tr.lead is not None else tr.total - tr.bench_total)} with its dividends" if tr else "")),
        ("₹100 became", _rupees(100 * (1 + sm.total)), "", f"{bm} {_rupees(100 * (1 + sm.bench_total))}"
         + (f", {_rupees(100 * (1 + tr.bench_total))} with dividends" if tr else "")
         + (f" · Nifty 500 {_rupees(100 * (1 + s5.bench_total))}" if s5 else "")),
        (f"Months ahead of the {bm}", f"{sm.ahead} of {sm.months}", "",
         f"{_fmt.pct(sm.ahead / max(sm.months, 1), signed_=False, digits=0)} · up in {_count(sm.up, 'month')}"),
    ])


def _lines(f: dict) -> list[dict]:
    """The rule and its indices as the growth and the falls charts draw them."""
    bm, bc, (s5, _tr) = _bm(f), f.get("bm_col") or "n500", _beside(f)
    ch = f["chart"]
    series = [{"name": "This rule", "short": "This rule", "color": "s-book", "values": ch["series"]["rule"], "dd": ch["dd"]["rule"]},
              {"name": bm, "short": bm if not s5 else bm.replace("Nifty ", ""), "color": "s-n500" if not s5 else "s-market",
               "values": ch["series"][bc], "dd": ch["dd"][bc], "dash": True}]
    if s5 and "n500" in ch["series"]:
        series.append({"name": "Nifty 500", "short": "Nifty 500", "color": "s-n500", "values": ch["series"]["n500"],
                       "dd": ch["dd"]["n500"], "dash": True, "width": 1.2})
    if "tri" in ch["series"]:
        series.append({"name": f"{bm} with dividends", "short": "With dividends", "color": "s-market", "values": ch["series"]["tri"],
                       "dd": ch["dd"]["tri"], "dash": True, "width": 1.2})
    return series


def growth_chart(f: dict) -> Chart:
    ch, series, bm = f["chart"], _lines(f), _bm(f)
    s5, _tr = _beside(f)
    top = max(v for x in series for v in x["values"] if v is not None)
    ticks = [t for t in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000) if t <= top * 1.2]
    if len(ticks) > 9:                              # 27 years: a line a decade is enough
        ticks = [t for t in ticks if str(t)[0] == "1"]
    return Chart("btgrowth", {"dates": ch["dates"], "series": series, "ticks": ticks, "pane": "growth", "height": 340},
                 {"label": f"Growth of ₹100 on a log scale, this rule and the {bm}"
                           + (" and the Nifty 500" if s5 else ", with and without its dividends" if "tri" in ch["series"] else "")})


def lead_heading(f: dict) -> str:
    """What the tiles above it do not say: whether the lead held in both halves (the lead and the months ahead are tiles)."""
    sm, bm = f["summary"], _bm(f)
    if sm.lead is None:
        return (f'Under 12 months, so no yearly figure: the rule is {e(_updown(sm.total))}, '
                f'the {bm} {e(_updown(sm.bench_total))}.')
    if sm.split is None or sm.lead_first_half is None:
        # The words carry the sign (S203 bt.lead.1).
        return (f"The rule is level with the {bm} over the run." if _fmt.reads_zero(sm.lead, 1, fraction=True) else
                f'The rule is {"ahead of" if sm.lead > 0 else "behind"} the {bm} by {_fmt.fixed(abs(sm.lead), 1, fraction=True)} points a year.')
    a, b = sm.lead_first_half, sm.lead_second_half
    to = f"{sm.split - pd.offsets.MonthEnd(1):%B %Y}"
    x, y = (_fmt.fixed(abs(v), 2, fraction=True) for v in (a, b))
    if _ahead_by(a) == "level" or _ahead_by(b) == "level" or (a > 0) != (b > 0):
        return (f"The two halves differ: the rule was {_ahead_by(a)}{'' if _ahead_by(a) == 'level' else ' points a month'} on average to {to}, "
                f"and {_ahead_by(b)} after it.")
    return f"The rule was {'ahead of' if a > 0 else 'behind'} the {bm} in both halves: by {x} points a month on average to {to}, by {y} after it."


def section_lead(f: dict) -> list:
    sm, st_ = f["summary"], f["stats"]
    bm = _bm(f)
    s5, tr = _beside(f)
    dy = f["div_yield"]
    detail = ("The rule’s figure includes a dividend only where it was 10% of the price or "
              f"more (the long file takes those out as an adjustment); the {bm} figure is NSE’s price index, which takes "
              "out only special dividends, 2% of the price or more (NSE’s index methodology, Nov 2022), not ordinary ones")
    notes = ["<b>Price returns, both sides.</b> " + detail
             + (_dividend_lead(bm, sm, tr) if tr and tr.lead is not None
                else _dividend_gap(f, bm, dy) if dy is not None and f.get("div_yield_from") is not None
                else _dividend_unread(bm) if f.get("indices_unread") else "."),
             _why_benchmark(f, sm),
             f"<b>A year, compounded</b> is measured over calendar time, {sm.years:.1f} years from the first fill. "
             f"{_fmt.PTS_NOTE}"
             + (f" The median month’s lead was {sg(sm.median_lead, 2, fraction=True)} points." if sm.median_lead is not None else "")]
    # The engine's index figures are the Nifty 500's; on another universe its own index is measured here by the
    # same formulas (backtester.index_risk) and the Nifty 500 keeps its own column.
    bvol, bsh, bso = f["bm_risk"] if s5 and f.get("bm_risk") else (st_.get("bench_volatility"), st_.get("bench_sharpe"),
                                                                 st_.get("bench_sortino"))
    tvol, tsh, tso = f.get("tri_risk") or (None, None, None)
    more = [x for x in ("tri" if tr else None, "n500" if s5 else None) if x]

    def extra(n500, tri=mw.NOT_APPLICABLE):
        return [tri if x == "tri" else n500 for x in more]

    rows = [["Total return", _big(sm.total), _big(sm.bench_total)]
            + extra(_big(s5.bench_total) if s5 else None, _big(tr.bench_total) if tr else None),
            ["A year, compounded", _pc(sm.a_year), _pc(sm.bench_a_year)]
            + extra(_pc(s5.bench_a_year) if s5 else None, _pc(tr.bench_a_year) if tr else None),
            # Costs and turnover do not apply to an index: a blank cell, not "–" (S193 E, rule 2).
            ["A year before costs", _pc(st_.get("cagr_gross")), mw.NOT_APPLICABLE] + extra(mw.NOT_APPLICABLE),
            ['Volatility, a year<span class="dh-sub">daily returns</span>', _pc(st_.get("volatility")), _pc(bvol)]
            + extra(_pc(st_.get("bench_volatility")), _pc(tvol)),
            ["Sharpe" + f'<span class="dh-sub">over {RISK_FREE_RATE:.1%}, ± one standard error</span>',
             f"{_ratio(st_.get('sharpe'))} ± {_ratio(st_.get('sharpe_stderr_iid'))}", _ratio(bsh)]
            + extra(_ratio(st_.get("bench_sharpe")), _ratio(tsh)),
            ["Sortino" + f'<span class="dh-sub">over {RISK_FREE_RATE:.1%} a year</span>',
             _ratio(st_.get("sortino")), _ratio(bso)]
            + extra(_ratio(st_.get("bench_sortino")), _ratio(tso)),
            ["Turnover, one way, a month", f"{_fmt.fixed(st_.get('avg_turnover', 0), 0)}%", mw.NOT_APPLICABLE] + extra(mw.NOT_APPLICABLE)]
    heads = ["This rule", bm] + [f"{bm} with dividends" if x == "tri" else "Nifty 500" for x in more]
    table = ('<div class="dh-scroll"><table class="dh-tab bt-t bt-figs"><thead><tr><th scope="col">Return and risk</th>'
             + "".join(f'<th scope="col" class="dh-num">{e(c)}</th>' for c in heads) + "</tr></thead><tbody>"
             + "".join(f'<tr><th scope="row" class="bt-wrap">{r[0]}</th>'
                       + "".join(f'<td class="dh-num{" bt-b" if i == 0 else ""}">{e(c)}</td>' for i, c in enumerate(r[1:])) + "</tr>" for r in rows)
             + "</tbody></table></div>")
    what = (f"₹100 put in at the first fill and left to the rule, against ₹100 in the {bm}"
            + (" and in the Nifty 500" if s5 else ", without its dividends and with them" if "tri" in f["chart"]["series"] else "")
            + ", weekly closes on a log scale: equal heights are equal percentage moves.")
    read_ = "Move the pointer over a chart, tap it, or use the arrow keys: the values follow above it. At rest they are the latest."
    return ['<div class="dh-sec bt-gap-t">', _kick("1", "What it made"), f'<h2 id="s-lead" class="dh-h2">{lead_heading(f)}</h2>',
            _rules_view().read("lead"), "</div>",
            Cols([table], ['<div class="bt-notes">' + "".join(f'<p class="dh-note">{n}</p>' for n in notes)
                          + about(e(what), e(read_), " bt-one") + "</div>"], (1.12, 1)), END]


def _why_benchmark(f: dict, sm) -> str:
    """Why this benchmark: the Nifty 500 for its own runs, the universe's own index for another (owner, 28 Nov 2026)."""
    if f.get("bm_col") == "uidx":
        return (f"<b>Why the {e(f['bm_name'])}.</b> A run on a universe is measured against that universe’s own NSE "
                "index, so the lead is the rule’s and not the extra return small or mid caps earned over large ones. "
                "The Nifty 500 is the second line throughout.")
    out = ("<b>Why the Nifty 500 and not Nifty Total Market.</b> "
           + (f"Nifty Total Market starts on {_d(f['tm_from'])} and this history in {sm.first.year}" if f.get("tm_from") is not None
              else f"This history starts in {sm.first.year}, before Nifty Total Market")
           + ". "
           + ("Nifty Total Market’s closes could not be read for this run, so it is not shown by year or beside what you could buy."
              if f.get("indices_unread") else
              f"Nifty Total Market is beside it from {bp.TOTAL_MARKET_FROM} in the years"
              + (f" and from {_d(f['tm_window_from'])} in “Against what you could buy”." if f.get("tm_window_from") is not None else ".")))
    if f.get("bm_late") is not None and f.get("uidx_name"):
        out += (f" The {e(f['uidx_name'])}’s closes in NSE’s file start on {_d(f['bm_late'])}, after this run’s first fill, "
                "so the headline is against the Nifty 500; the universe’s own index is beside it in the years.")
    elif f.get("uidx_name"):
        out += f" For this universe its own index, the {e(f['uidx_name'])}, is shown beside both."
    elif f.get("uidx_missing"):
        out += (f" The {e(f['uidx_missing'])}’s closes could not be read for this run, so the headline is against "
                "the Nifty 500 and the universe’s own index is not shown.")
    return out


def section_falls(f: dict) -> list:
    rule_falls, n500_falls, now, bnow = f["falls"], f["bench_falls"], f["below_now"], f["bench_below_now"]
    bm = _bm(f)
    big = rule_falls[0] if rule_falls else None
    # One test for the heading and the tiles, on the figure as shown (S203 rule 4): the heading said "at its peak"
    # down to −0.5% while the tiles beside it read "Below its peak now −0.3%", "Not yet" (S264 C08-020).
    below = now < 0 and not _fmt.reads_zero(now, 1, fraction=True)
    if below:
        peak = f["current_peak"]
        # One verb for one event, "made back" (S203 bt.fall.1, dash.mom.6); the open case gives its depth too.
        h2 = f'The rule is <span class="dh-down">{e(_pc(-now))}</span> below its {peak:%B %Y} peak.'
        if big and big.recovered is None:
            h2 += f" Its max drawdown since {f['summary'].first.year}, {e(_pc(abs(big.depth)))}, is not yet made back."
        elif big:
            h2 += f" Its max drawdown, {e(_pc(abs(big.depth)))}, was made back by {e(_d(big.recovered))}."
    else:
        h2 = "The rule is at its peak."
        if big:
            h2 += (f" Its max drawdown was {e(_pc(abs(big.depth)))}, made back by {e(_d(big.recovered))}." if big.recovered is not None
                   else f" Its max drawdown was {e(_pc(abs(big.depth)))}.")
    cur_days = f["current_days"]
    needs = (1 / (1 + now) - 1) if below else 0.0
    tiles = _kpis([
        ("Below its peak now", _pcs(now), "dh-down" if below else "", f"{bm} {_pcs(bnow)}"),
        ("Max DD", _pcs(big.depth) if big else "–", "dh-down",
         f"{bm} {_pcs(n500_falls[0].depth)}" if n500_falls else ""),
        ("Days below its peak", f"{cur_days:,}" if below else "0", "dh-watch" if below else "",
         f"since {_d(f['current_peak'])}" if below else "at its peak"),
        ("Recovered", "Not yet" if below else "Yes", "dh-watch" if below else "dh-up",
         f"needs {_pcs(needs)}" if below else ""),
    ])

    def row(name, fl):
        rec = _d(fl.recovered) if fl.recovered is not None else '<span class="dh-watch">not yet</span>'
        return (f'<tr><th scope="row">{e(name)}</th><td class="dh-num dh-down">{e(_pcs(fl.depth))}</td>'
                f'<td class="dh-num">{e(_d(fl.peak))}</td><td class="dh-num">{e(_d(fl.low))}</td>'
                f'<td class="dh-num">{rec}</td><td class="dh-num">{fl.days:,}</td></tr>')
    body = "".join(row("This rule" + (" (open)" if fl.recovered is None else ""), fl) for fl in rule_falls)
    body += "".join(row(bm, fl).replace("<th scope=\"row\">", '<th scope="row" class="dh-muted">', 1) for fl in n500_falls[:2])
    table = ('<div class="dh-scroll"><table class="dh-tab bt-t"><thead><tr><th scope="col">Deepest drawdowns</th>'
             '<th scope="col" class="dh-num">Fall</th><th scope="col" class="dh-num">Peak</th><th scope="col" class="dh-num">Low</th>'
             '<th scope="col" class="dh-num">Back at the peak</th><th scope="col" class="dh-num">Days below</th></tr></thead>'
             f"<tbody>{body}</tbody></table></div>")
    ch = f["chart"]
    marks = [{"date": f"{fl.low:%Y-%m-%d}", "v": round(fl.depth * 100, 2), "label": f"{_pcs(fl.depth)}, {fl.low:%b %Y}"}
             for fl in rule_falls if f"{fl.low:%Y-%m-%d}" in ch["dates"]]
    # The rule and its own index: the index with dividends falls as the price index does, to a line's width.
    series = [x for x in _lines(f) if x["name"] != f"{bm} with dividends"]
    chart = Chart("btgrowth", {"dates": ch["dates"], "series": [{**x, "values": []} for x in series], "pane": "falls", "height": 276, "marks": marks},
                  {"label": f"How far this rule and the {bm} each sit below their own highest close so far, the rule’s deepest falls named"})
    return ['<div class="dh-sec">', _kick("2", "How bad it got"), f'<h2 id="s-falls" class="dh-h2">{h2}</h2>', _rules_view().read("falls"), tiles, "</div>",
            Cols(['<div class="dh-cap"><b>Below its peak</b></div>', chart], ['<div class="bt-sub">', table,
            '<p class="dh-note">A fall runs from the highest close before it to the day that close is regained; days are '
            'calendar days. Daily closes, as on Portfolio.</p></div>'], (1, 1.08)), END]


def _span(r) -> str:
    n, a, b = int(r["months"]), int(r["first_month"]), int(r["last_month"])
    if n == 12:
        return ""
    return f"{MON[a - 1]}–{MON[b - 1]}" if n > 1 else MON[b - 1]


_SHORT = {"Survivorship": "survivorship", "Look-ahead": "look-ahead", "Costs": "costs", "Tax": "tax",
          "Rules chosen after looking": "the choice of rules"}


def _and(words: list[str]) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def trust_headline(checks: list) -> str:
    """Built from the table's own statuses (S203 bt.tr.4): it said "handled" over a "Soft spot" row."""
    done = [_SHORT[a] for a, _, c in checks if c == "Checked" and a in _SHORT]
    soft = [_SHORT[a] for a, _, c in checks if c == "Soft spot" and a in _SHORT]
    parts = []
    if done:
        w = _and(done)
        parts.append(f"{w[0].upper() + w[1:]} {'is' if len(done) == 1 else 'are'} handled")
    if soft:
        w = _and(soft)
        if not parts:
            w = w[0].upper() + w[1:]
        parts.append(f'{e(w)} {"is the soft spot" if len(soft) == 1 else "are the soft spots"}')
    n = sum(1 for c in checks if c[2] == "Not checked")
    if n:
        parts.append(f"{n} check{'s are' if n != 1 else ' is'} not made")
    return "; ".join(parts) + "."


def section_years(f: dict) -> list:
    yt: pd.DataFrame = f["years"]
    bm, bc = _bm(f), f.get("bm_col") or "n500"
    # The headline benchmark first, the other index beside it.
    cols = [("uidx", f["uidx_short"]), ("n500", "Nifty 500")] if bc == "uidx" else [("n500", "Nifty 500")]
    if f.get("uidx_name") and bc != "uidx":
        cols.append(("uidx", f["uidx_short"]))
    if "tm" in yt and f["h"]["key"] != bp.TOTAL_MARKET:
        cols.append(("tm", "Nifty Total Market"))
    lead = (yt["rule"] - yt[bc]).tolist()
    finite = [v * 100 for v in lead if np.isfinite(v)]
    lo = min(0.0, min(finite or [0.0]))
    hi = max(0.0, max(finite or [0.0]))
    step = _step(lo, hi)
    lo, hi = np.floor(lo / step) * step, np.ceil(hi / step) * step
    if hi - lo < step * 40:
        hi = lo + step * 40 if lo < 0 else step * 40
    rows = []
    for (_, r), ld in zip(yt.iterrows(), lead):
        vals = [_pcs(r["rule"])] + [_pcs(r.get(k)) for k, _ in cols] + [_pts(ld).replace(" pts", "")]
        rows.append({"name": str(int(r["year"])), "sub": _span(r), "bar": None if not np.isfinite(ld) else round(ld * 100, 2),
                     "vals": vals, "cls": [_kt(r["rule"])] + ["muted"] * len(cols) + [_kt(ld) + " b"],
                     "read": [[_pts(ld), f"lead over the {bm}", _kt(ld)], [_pcs(r["rule"]), "this rule"],
                              [_pcs(r[bc]), bm]]})
    # Whole years only: a first or last year of a few months is shown in the table, not counted as a year
    # (S193 B: "13 of 17 years" counted Jan-Oct 2026). The worst is a whole year too; "behind" carries the sign.
    whole = [i for i, (_, r) in enumerate(yt.iterrows()) if int(r["months"]) == 12 and np.isfinite(lead[i])]
    ahead = sum(1 for i in whole if lead[i] > 0)
    known = len(whole)
    part = [(int(r["year"]), (int(r["first_month"]), int(r["last_month"])), lead[i]) for i, (_, r) in enumerate(yt.iterrows())
            if int(r["months"]) != 12 and np.isfinite(lead[i])]
    worst = min(whole, key=lambda i: lead[i]) if whole else None
    # Sentences, not a parenthesis inside the headline; "points" in a sentence (S203 bt.yr.1).
    sents = []
    if known:
        sents.append(f"The rule was ahead of the {bm} in {ahead} of {known} whole years.")
    if worst is not None and lead[worst] < 0:
        sents.append(f'{int(yt.iloc[worst]["year"])} was the worst, '
                     f'<span class="dh-down">{e(_fmt.fixed(abs(lead[worst]), 1, fraction=True))}</span> points behind.')
    for y, (a_m, b_m), v in part:
        side = "ahead" if v > 0 else "behind" if v < 0 else "level"
        span = (f"from {MON[a_m - 1]} to {MON[b_m - 1]}" if a_m > 1 and b_m < 12 else
                f"from {MON[a_m - 1]}" if a_m > 1 else f"to {MON[b_m - 1]}")
        sents.append(f"{y}, {span}, was {side}.")
    h2 = " ".join(sents) or "No whole calendar year in this run yet."
    spec = {"label": "Year", "barHead": f"Lead over the {bm}", "head": ["This rule"] + [c for _, c in cols] + ["Lead, pts"],
            "rows": rows, "lo": float(lo), "hi": float(hi), "step": step, "beside": 62, "rest": f"{rows[0]['name']}, the first year" if rows else ""}
    mtd = f.get("mtd")
    live = f", live from {_d(f['tm_from'])}," if f.get("tm_from") is not None else ""
    note = (f"A dark zero line; a lead left of it is a year behind. The first year starts at "
            f"the first fill, {_d(f['summary'].first)}. "
            + (TM_UNREAD if f.get("indices_unread") and f["h"]["key"] != bp.TOTAL_MARKET else
               f"Nifty Total Market is NSE’s index{live} so it starts in {bp.TOTAL_MARKET_FROM}."))
    if mtd:
        # The sign in words (rule 2): "this rule is up 1.2%", not "this rule +1.2%". The day is the long file's
        # last, which can be a session before the page's closes on an evening (S270): the sentence says so (S164).
        note += (f" {mtd['label']} so far, to {_d(mtd['as_of'])}, the latest day published in NSE’s long price file, "
                 f"is not in the table: this rule is {_updown(mtd['rule'])}"
                 + (f", the Nifty 500 {_updown(mtd['bench'])}." if mtd.get("bench") is not None else "."))
    grid = months_grid(f["monthly"], bm, years=yt, bench_col=bc)
    left = [Chart("trows", spec, {"label": f"Each calendar year: this rule, the {bm} and the lead", "note": f"Each line is {step:g} pts"}),
            f'<p class="dh-note">{e(note)}</p>']
    # The rolling returns and leads stand beside the years they are cut from (S342); a run under 12 months has none.
    right, below = _rules_view().rolling_parts(f)
    return ['<div class="dh-sec">', _kick("3", "How steady it was"), f'<h2 id="s-years" class="dh-h2">{h2}</h2>', _rules_view().read("years"), "</div>",
            Cols(left, right, (1.62, 1)), *below,
            f'<div class="dh-how"><details><summary>Show the table · month by month</summary>'
            f'<div class="dh-scroll">{grid}</div></details></div>', END]


def _months_dash_note(m: pd.DataFrame) -> str:
    """One footnote for the grid's "–" (S193 E, rule 1): months before the first fill. Months after the last
    month tested are blank cells, not "–" (S203 bt.yr.3, owner's answer 8)."""
    first = m.index.min()
    return mw.column_note("a month", f"before {first:%b %Y}, the replay's first month") if first.month > 1 else ""


def _ratio(v) -> str:
    """A ratio to two places, as this page has always shown it, half up with a true minus: "−0.14"; "–" when
    missing. PAGE_DESIGN 3a leaves the places of a ratio open; only the rounding and the minus are house rules."""
    return "–" if _fmt._finite(v) is None else _fmt.fixed(float(v), 2)


def months_grid(m: pd.DataFrame, bm: str = "Nifty 500", *, years: pd.DataFrame | None = None,
                bench_col: str = "n500") -> str:
    """Month by month, Portfolio's layout: this rule, the benchmark and the lead in pts, a block a year.

    The Year cells are the year rows' figures, `years` (backtest_page.years_table) with the benchmark in its `bench_col`,
    so a year reads the same in the chart and in this table (S264 C08-023). They were compounded here from the
    months, which skip a month the benchmark has no close for; a year `years` does not hold reads "–"."""
    if m.empty:
        return ""
    head = "".join(f'<th scope="col" class="dh-num">{x}</th>' for x in MON + ["Year"])
    body = ""
    last = m.index.max()
    by_year = {} if years is None or not len(years) else {int(r["year"]): r for _, r in years.iterrows()}
    for y, g in m.groupby(m.index.year):
        by = {d.month: r for d, r in g.iterrows()}

        def empty(k, y=y):
            # Before the first fill: "–", said in the note; after the last month tested: blank (owner's answer 8).
            return '<td class="dh-num"></td>' if (y, k) > (last.year, last.month) else '<td class="dh-num dh-muted">–</td>'

        yr = by_year.get(int(y))
        yr_rule = np.nan if yr is None else float(yr["rule"])
        yr_b = np.nan if yr is None else float(yr.get(bench_col, np.nan))
        body += f'<tr class="bt-y"><th scope="rowgroup" colspan="14">{y}</th></tr>'
        for label, fn, yv in (("This rule", lambda r: _pcs(r["rule"]), _pcs(yr_rule)),
                              (bm, lambda r: _pcs(r["bench"]), _pcs(yr_b)),
                              ("Lead", lambda r: _pts(r["rule"] - r["bench"]).replace(" pts", ""), _pts(yr_rule - yr_b).replace(" pts", ""))):
            cells = "".join(f'<td class="dh-num">{e(fn(by[k]))}</td>' if k in by else empty(k)
                            for k in range(1, 13))
            body += f'<tr><th scope="row">{label}</th>{cells}<td class="dh-num"><b>{e(yv)}</b></td></tr>'
    return (f'<table class="dh-tab bt-months"><thead><tr><th scope="col"></th>{head}</tr></thead><tbody>{body}</tbody></table>'
            f'<p class="dh-note">Lead in pts. A year compounds its months; the first year from the first fill. {e(_months_dash_note(m))}</p>')


def section_depends(f: dict) -> list:
    sm, ref, alt, tr = f["summary"], f["reference"], f["alternatives"], f.get("summary_tri")
    parts = ['<div class="dh-sec">', _kick("4", "What it depends on")]
    rows = []
    if ref:
        r = ref["rows"]
        at = ref.get("after_tax") or {}
        tax_cost = None
        if at.get("rule") is not None and at.get("nifty_500") is not None and r.get("as_tested") and r.get("nifty_500"):
            tax_cost = (r["as_tested"] - r["nifty_500"]) - (at["rule"] - at["nifty_500"])
        cost_hit = (r["as_tested"] - r["cost_60"]) if r.get("cost_60") is not None else None
        rule_hit = abs(r["as_tested"] - r["monthly_reset"]) if r.get("monthly_reset") is not None else None
        # Two sentences, and a sentence when the stored tests are missing, not a label (S203 bt.dep.1).
        bits = []
        if tax_cost is not None:
            bits.append(f'Tax costs the lead <span class="dh-down">{_fmt.fixed(abs(tax_cost), 1, fraction=True)}</span> points a year.')
        if cost_hit is not None and rule_hit is not None:
            c, r_ = _fmt.fixed(abs(cost_hit), 1, fraction=True), _fmt.fixed(abs(rule_hit), 1, fraction=True)
            bits.append("Costs and the rebalance rule matter about as much." if c == r_ else
                        "Costs matter more than the rebalance rule." if cost_hit > rule_hit else
                        "The rebalance rule matters more than costs.")
        h2 = " ".join(bits) if bits else "The stored tests for the default run are not in yet."
        # Each test again from Mar 2012, on NSE's own Nifty 500 closes only (owner, 22 Nov 2026, S174 "1 a" D1);
        # shown when the weekly run has stored it and this run starts before it.
        late = ref.get("from_2012") or {}
        late = late if late.get("as_tested") is not None and sm.first < bp.NSE_FILE_FROM else {}
        items = [("As tested", f"six-monthly reset, {float(TRACK_RECORD_CONFIG['cost_bps']):g} bps", sm.a_year, True, "as_tested"),
                 ("Monthly reset", "the record’s rule to Oct 2026", r.get("monthly_reset"), False, "monthly_reset"),
                 ("Costs 60 bps", "a round trip", r.get("cost_60"), False, "cost_60"),
                 ("Costs 100 bps", "a round trip", r.get("cost_100"), False, "cost_100"),
                 ("After tax", "estimate, sold at the end, no other gains", at.get("rule"), False, None),
                 ("Nifty 500", "price index", sm.bench_a_year, False, "nifty_500"),
                 ("Nifty 500 with dividends", "NSE’s total return index", tr.bench_a_year if tr else None, False, None),
                 ("Nifty 500 after tax", "bought at the start, sold at the end", at.get("nifty_500"), False, None)]
        items = [x for x in items if x[2] is not None]
        hi_v = max(x[2] for x in items) * 100
        step = _step(0, hi_v)
        hi = float(np.ceil(hi_v / step) * step)
        from_late = f"From {_d(pd.Timestamp(late['window'][0]))}" if late.get("window") else f"From {bp.FROM_NSE_FILE:%b %Y}"
        for name, sub, v, base, key in items:
            row = {"name": name, "sub": sub, "bar": round(v * 100, 2), "vals": [_pc(v)], "cls": ["b" if base else ""],
                   "read": [[_pc(v), name.lower() + ", a year"]]}
            if late:
                lv = late.get(key) if key else None
                row["vals"].append(_pc(lv) if lv is not None else "–")
                row["cls"].append("")
                if lv is not None:
                    row["read"].append([_pc(lv), "f" + from_late[1:] + ", a year"])
            rows.append(row)
        spec = {"label": f"{_d(sm.first)} – {_d(sm.last)}", "barHead": f"A year, 0 to {hi:g}%",
                "head": ["A year"] + ([f"{from_late}, a year"] if late else []),
                "rows": rows, "lo": 0.0, "hi": hi, "step": step, "beside": 168, "lines": [round(sm.bench_a_year * 100, 2)] if sm.bench_a_year else [],
                "rest": "As tested"}
        stale = "" if ref.get("long_last_session") == f"{f['long_last']:%Y-%m-%d}" else (
            f" These tests were run on the long file to {_d(ref['long_last_session'])}; this page reads the file to "
            f"{_d(f['long_last'])}, so they can differ slightly until the next weekly run.")
        parts += [f'<h2 id="s-depends" class="dh-h2">{h2}</h2>', _rules_view().read("depends"), "</div>"]
        left = [Chart("trows", spec, {"label": "The default run, re-run with other costs and rules, and after tax",
                                        "note": f"Each line is {step:g}%; the dashed line is the Nifty 500"}),
                  f'<p class="dh-note">The rows other than “As tested” '
                  f'{"and “Nifty 500”" if not tr else "and the two Nifty 500 rows before tax"} are re-run once a week on the default settings only (run of {_d(ref["built"])}). After tax: '
                  f'{e(at.get("rates", "").replace("Rs ", "₹").replace(chr(39), "’"))}, for an investor with no other gains; the index position is taxed once, long term, '
                  f'when sold.{e(stale)}'
                  + (f' {e(from_late)}: each test re-run from that month, on NSE’s own Nifty 500 closes only (those '
                     f'before {_d(bp.NSE_FILE_FROM)} come from an outside dataset, which agrees with it); not run after tax.'
                     if late else "") + '</p>']
    elif f["default"]:
        # The file on disk is another run's, or there is none (`_reference`): said, and no old figure shown (S329).
        parts += ['<h2 id="s-depends" class="dh-h2">The tests of costs, the rebalance rule and tax are not worked out yet for these rules.</h2>',
                  _rules_view().read("depends"),
                  f'<p class="dh-note">{WEEKLY_TEST} It runs these rules again at 60 and 100 bps, with the monthly reset, from '
                  f'{bp.FROM_NSE_FILE:%b %Y}, after tax and on Nifty Total Market’s own list.</p>']
        left = []
    else:
        parts += ['<h2 id="s-depends" class="dh-h2">Costs, the rebalance rule and tax are tested for the default run only.</h2>', _rules_view().read("depends"),
                  '<p class="dh-note">These settings are not the default, so the stored tests (60 and 100 bps, the monthly reset, '
                  'after tax) do not apply to them. Change the cost or the rule above to see either here.</p>']
        left = []
    trows = ""
    for title, span, items in alt:
        trows += (f'<tr class="dh-grp-row"><th scope="rowgroup" colspan="3">{e(title)}'
                  f'<span class="dh-sub">{e(span)}</span></th></tr>')
        for name, a, dd in items:
            trows += (f'<tr><th scope="row">{e(name)}</th><td class="dh-num {_t(a)}">{e(_pcs(a))}</td>'
                      f'<td class="dh-num dh-down">{e(_pcs(dd))}</td></tr>')
    buy = []
    if trows:
        buy = ['<div class="bt-sub"><div class="dh-scroll"><table class="dh-tab bt-t"><thead><tr><th scope="col">Against what you could buy</th>'
               '<th scope="col" class="dh-num">A year</th><th scope="col" class="dh-num">Max DD</th></tr></thead>'
               f'<tbody>{trows}</tbody></table></div>',
               '<p class="dh-note">NSE’s Nifty200 Momentum 30 is the nearest index a fund tracks; it is a price index too. '
               + ("These windows are short and include this rule’s max drawdown." if _windows_cover_max_drawdown(f)
                  else "These windows are short.") + '</p></div>']
    elif f.get("indices_unread"):
        buy = [f'<p class="dh-note">{e(WINDOWS_UNREAD)}</p>']
    days = _rules_view().section_days(f)
    if not left:                                    # no stored test for this run: its two short answers side by side
        return [*parts, "</div>", Cols(days, buy, (1, 1)) if buy else days[0], *([] if buy else days[1:]), END]
    return [*parts, Cols(left, buy or [""], (1.62, 1)), *days, END]


def _reference_row(tu: dict, start, end) -> tuple:
    """The rule on the Total Market universe, from the weekly reference file (rebuilt on Sundays). For up to a week after
    a month's close it ends a month before the block's other rows; the row then says its own days (5 Dec 2026)."""
    a, b = pd.Timestamp(tu["from"]), pd.Timestamp(tu["to"])
    days = "" if (a, b) == (pd.Timestamp(start), pd.Timestamp(end)) else f" ({_d(a)} – {_d(b)})"
    return (f"This rule, Nifty Total Market{days}", tu["rule"][0], tu["rule"][1])


def _windows_cover_max_drawdown(f: dict) -> bool:
    """Whether every comparison window starts on or before the rule's max drawdown's peak (S203 bt.dep.4)."""
    falls, starts = f.get("falls") or [], f.get("windows_from") or []
    return bool(falls and starts and falls[0].peak >= max(pd.Timestamp(x) for x in starts))


EARLY_STOPPED = ("Before 2010, a share with no trade on NSE or BSE for 20 sessions is sold at {stop:g}% of its last price, or at the whole of it "
                 "where it was merged, restructured or bought out; from 2010, stocks are valued at their last price. ")
# The count of open company-years: docs/DATA_FINDINGS.md F91. Update it there and here together.
EARLY_PRICES = ("NSE’s daily files, and BSE’s close where only BSE traded the share, with 848 splits, bonuses, rights issues, demergers and large dividends taken out, each with its source. "
                "Usable, but less certain than the years after 2010: whether some small companies paid a dividend of 10% or more in "
                "1998 to 2000 rests on indirect evidence, and for one it is not known; a share not traded for over 30 days is not bought for a year.")


def section_trust(f: dict) -> list:
    st_, h, sm = f["stats"], f["h"], f["summary"]
    pit, cur = int(st_.get("pit_periods", 0) or 0), int(st_.get("current_universe_periods", 0) or 0)
    stale, short = f["stale"], f["short"]
    stale_txt = "No sale used a price five or more sessions old."
    if stale:
        lo, hi = min(x["sessions"] for x in stale), max(x["sessions"] for x in stale)
        y0, y1 = min(x["exit"].year for x in stale), max(x["exit"].year for x in stale)
        stale_txt = (f"{len(stale)} sale{'s' if len(stale) > 1 else ''} used a price {lo if lo == hi else f'{lo} to {hi}'} "
                     f"sessions old ({', '.join(sorted({x['symbol'] for x in stale})[:6])}{'…' if len(stale) > 6 else ''}), "
                     f"{f'in {y0}' if y0 == y1 else f'{y0}–{y1}'}: stocks taken over or delisted, sold at their last price.")
    # A month does not find stocks; at its rebalance only so many passed (S203 bt.tr.2).
    short_txt = "Every rebalance found enough stocks that passed the rules."
    if short:
        first_d, first_n = short[0]
        short_txt = (f"At {first_d:%B %Y}’s rebalance only {_count(first_n, 'stock')} passed the rules"
                     + "".join(f"; at {d:%B %Y}’s, only {n:,}" for d, n in short[1:3])
                     + (f"; {_count(len(short) - 3, 'more rebalance')} {'was' if len(short) == 4 else 'were'} short too"
                        if len(short) > 3 else "")
                     + ". The rest of the book sat in cash at 0% until the next rebalance.")
    shadows = ", ".join(f"“{b.name.replace(' (shadow)', '')}” from {b.inception.strftime('%b %Y')}" for b in SHADOWS.values())
    checks = [
        ("Survivorship", f"{pit} of {pit + cur} rebalances picked from the {h['name']} as it stood that day, leavers included; "
                         f"the long file prices all {h['priced']:,} stocks the lists ever named." if h.get("priced") else
                         f"{pit} of {pit + cur} rebalances picked from the {h['name']} as it stood that day, leavers included.",
         "Checked" if not cur else "Soft spot"),
        ("Look-ahead", "Ranked on the month’s second-last close, bought at its last close; the first day the book "
                       "earns is the next month’s first session. Index lists are used from their effective date (NSE announces them about four weeks "
                       "ahead), and a stock is scored only against that date’s members.",
         "Checked"),
        ("Stocks that stopped trading", (EARLY_STOPPED.format(stop=h["early"]["stop"]) if h.get("early") else "Valued at their last price. ")
         + stale_txt, "Soft spot" if h.get("early") else "Checked"),
        ("Cash", short_txt, "Checked"),
        ("Costs", (f"Before 2010 {EARLY_COSTS_SHORT}, from three published averages for liquid shares; a small account paid more. From 2010: "
                   if h.get("early") and h["early"]["costs"] else "") + cost_words(f["s"]["cost_bps"]), "Soft spot"),
        ("Tax", "Not in any figure above" + (" except the two after-tax rows" if f.get("reference") else "")
                + ". A monthly book realises most gains within a year.",
         "Soft spot"),
        ("Rules chosen after looking", "The record’s rules were settled while this history was on screen, the selling rule of "
                                       f"{LATER_FROM:%B %Y} was picked on it, and the 30-holding "
                                       "settings came from a sweep of it (12 Oct 2026). Only months after a rule was fixed test "
                                       f"it: the shadow books {shadows} (Portfolio).", "Soft spot"),
        # The labels from outside NSE's lists are dated only from 4 Dec 2026 (S264 C10-047), so a replay before then
        # reads them backfilled (S293 (d), S289 item 44; Palomar §8.2 on look-ahead). No vendor named (rule 13).
        ("Sector cap", "Uses today’s sector labels for every year, not the label of the day (labels from outside "
                       "NSE’s lists are dated only from 4 Dec 2026)"
                         + (f"; {h['unlabelled']} stocks have none and count as their own group." if h["unlabelled"] else "."),
         "Not checked"),
    ]
    if sm.first < bp.NSE_FILE_FROM:
        checks.append((f"The index before {bp.NSE_FILE_FROM:%b %Y}", f"Nifty 500 closes before {_d(bp.NSE_FILE_FROM)} come from an outside dataset, "
                                                    "compared with NSE’s own history on every session (27 Dec 2026): none is off by more than 0.1%"
                                                    + (f"; “What it depends on” gives each stored test from {bp.FROM_NSE_FILE:%b %Y} as well."
                                                       if (f.get("reference") or {}).get("from_2012") else "."),
                       "Checked"))
    if h.get("early"):
        checks.append(("Prices before 2010", EARLY_PRICES, "Soft spot"))
    checks.append(("A second source for the result",
                   "This page runs on one engine. A one-time check (27 Dec 2026) worked the default run out again with a separate program, written "
                   "from the rules alone and not kept running: the same trades, and within 0.1 points a year from July 1999 and from "
                   "January 2010. No outside source has checked it. "
                   + "Prices pass the long file’s audits (other price histories and BSE).", "Not checked"))
    tone = {"Checked": "dh-up", "Soft spot": "dh-watch", "Not checked": "dh-watch"}
    body = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td class="bt-st {tone[c]}">{e(c)}</td></tr>' for a, b, c in checks)
    return ['<div class="dh-sec">', _kick("5", "Can it be trusted"),
            f'<h2 id="s-trust" class="dh-h2">{trust_headline(checks)}</h2>', _rules_view().read("trust"),
            '<div class="dh-scroll"><table class="dh-tab bt-checks"><thead><tr><th scope="col">Check</th>'
            '<th scope="col">What this run shows</th><th scope="col">Status</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div></div>', END]


def section_trades_head(f: dict) -> list:
    ts = f["trades"]
    if not ts or not ts.get("closed"):
        return ['<div class="dh-sec">', _kick("6", "Trades and sales"), '<h2 id="s-trades" class="dh-h2">No trade closed in this run.</h2></div>']
    won = ts["won"]
    pf = ts.get("profit_factor")
    pf_ok = _fmt._finite(pf) is not None
    # Half up and compared as shown (glossary 12; S203 rule 4): `:.0%` rounded half to even, and 49.6% read "fewer
    # than half won (50%)". A NaN median holding read "nan days", a NaN profit factor "nan×" (S264 C08-021).
    won_s = _pc(won, 0)
    half = _fmt._finite(won) is not None and _fmt.half_up(_fmt._percent(won, True), 0) < 50
    h2 = f'{ts["closed"]:,} trades closed; ' + (f"fewer than half won ({won_s})." if half else f"{won_s} won.")
    # Only when it is true (S203 bt.trd.2): it was printed whatever the profit factor.
    if pf_ok and pf > 1:
        h2 += f" The winners paid for the losers: gains were {_ratio(pf)} times the losses."
    md = ts.get("median_days")
    tiles = _kpis([
        ("Trades closed", f"{ts['closed']:,}", "", f"{ts['open']} still held"),
        ("Won", won_s, "", "of closed trades"),
        ("Median holding", "–" if _fmt._finite(md) is None else f"{_fmt.fixed(md, 0)} days", "", "entry fill to exit fill"),
        ("Median trade", _pcs(ts["median_return"]), _t(ts["median_return"]), f"mean {_pcs(ts['mean_return'])}"),
        ("Gains over losses", f"{_ratio(pf)}×" if pf_ok and pf else "–", "", "each trade weighted by its size at entry"),
        # Restored S239 item 8 (owner, 28 Nov 2026: "Restore the 9").
        ("Average win", _pcs(ts.get("avg_win")), _t(ts.get("avg_win")), "the winners, each once"),
        ("Average loss", _pcs(ts.get("avg_loss")), _t(ts.get("avg_loss")), "the losers, each once"),
        ("Best trade", _pcs(ts.get("best")), _t(ts.get("best")), ts.get("best_sym") or ""),
        ("Worst trade", _pcs(ts.get("worst")), _t(ts.get("worst")), ts.get("worst_sym") or ""),
    ], "bt-k3")
    g, right = f.get("trade_hist"), []
    if g:
        top = f"{_fmt.signed(g['hi'], 0)}% or more"
        marks = [{"v": float(v) * 100, "label": f"{w} {_pcs(v)}"} for w, v in (("Median", ts["median_return"]), ("Mean", ts["mean_return"]))
                 if _fmt._finite(v) is not None and g["lo"] <= float(v) * 100 <= g["hi"]]
        right = ['<div class="dh-cap"><b>How the trades ended</b><span>closed trades, by return</span></div>',
                 Chart("hist", {"lo": g["lo"], "step": g["step"], "counts": g["counts"], "total": g["total"], "marks": marks, "height": 232,
                                "more": top if g["past"] else "", "unit": "trades", "share": "of all closed",
                                "rest": f"Each bar is {g['step']:g} points of return" + (f"; the last is {top}" if g["past"] else "")},
                       {"label": "How many closed trades ended at each return, the median and the mean marked"})]
    return ['<div class="dh-sec">', _kick("6", "Trades and sales"), f'<h2 id="s-trades" class="dh-h2">{h2}</h2>', _rules_view().read("trades"), "</div>",
            Cols(right, [tiles], (1, 1)) if right else tiles,
            f'<div class="dh-sec dh-sec-cont"><p class="dh-note">The live record’s trades are on <a class="bt-l" href="{PORTFOLIO_LINK}" target="_self">Portfolio</a>, which owns the '
            'record. Every trade of this run, its rebalance log and its rebalance periods are under the sales below.</p></div>']


def periods_parts(f: dict) -> list:
    """The rebalance periods, fill to fill, inside "Show the table" (S239 item 7). PAGE_DESIGN §2b: its own function,
    the heading answers (how many periods the rule beat the Nifty 500 in), no source line."""
    m = f.get("periods")
    if m is None or not len(m):
        return []
    won = int((m["lead"] > 0).sum()) if "lead" in m else None
    head = (f"The rule beat the Nifty 500 in {won} of {len(m)} rebalance periods" if won is not None
            else f"{len(m)} rebalance periods")

    def cell(c, v):
        if c in ("from", "to"):
            return f'<td class="dh-num" style="white-space:nowrap">{e(_d(v))}</td>'
        if c in ("rule", "n500"):
            return f'<td class="dh-num">{e(_pcs(float(v)))}</td>'
        if c == "lead":
            return f'<td class="dh-num {_t(float(v))}">{e(_pts(float(v)))}</td>'
        if c == "costs":   # in bps, as the page states its costs ("30 bps a round trip"); 0.15% read as two decimals
            return f'<td class="dh-num">{_fmt.fixed(float(v), 0, fraction=True)} bps</td>'
        if c == "turnover":
            return f'<td class="dh-num">{e(_num(float(v), 1))}%</td>'
        return f'<td class="dh-num">{int(v)}</td>'
    names = {"from": "From fill", "to": "To fill", "rule": "The rule, after costs", "n500": "Nifty 500",
             "lead": "Lead", "turnover": "Turnover", "costs": "Costs", "buys": "Buys", "sells": "Sells",
             "holdings": "Holdings"}
    cols = list(m.columns)
    body = "".join("<tr>" + "".join(cell(c, r[c]) for c in cols) + "</tr>" for _, r in m.iterrows())
    return [f'<div class="dh-sec dh-sec-cont"><div class="dh-cap"><b>{e(head)}</b><span>rebalance periods, fill to fill, '
            'newest first</span></div><div class="dh-scroll bt-periods" style="max-height:480px;overflow:auto"><table class="dh-tab dh-tab-s"><thead><tr>'
            + "".join(f'<th scope="col" class="dh-num">{e(names.get(c, c))}</th>' for c in cols)
            + f'</tr></thead><tbody>{body}</tbody></table></div><p class="dh-note">Each row runs from one fill to the next. '
            'Turnover: the share of the book replaced at the period’s rebalance, counted one way. Costs: what that '
            'trading cost, in basis points of the book.</p></div>']


def foot(f: dict) -> list:
    sm = f["summary"]
    idx = f" · indices to {_d(f['indices_as_of'])}" if f.get("indices_as_of") is not None else ""
    return [f'<p class="dh-foot">{_fmt.data_to_html(sm.last, "NSE’s long price file")}, the last completed month · prices to {_d(f["long_last"])}{idx}.</p>']


# ── Gathering ─────────────────────────────────────────────────────────────────


def _store():
    try:
        from src.ui import indices_data
        return indices_data.frames()
    except Exception as exc:  # noqa: BLE001  the page draws without the index store, and says so (S264 C08-025)
        from src.core.logger import logger
        logger.warning("Backtest: the index store could not be read (%s: %s)", type(exc).__name__, exc)
        return None


def light(h: dict) -> dict:
    """The run's inputs without its frames. The page's figures are kept for up to eight runs (_derived), and each copy held
    the prices they were worked out from: 35 MB from 2010, 100 MB from 1999 (S334)."""
    early = h.get("early")
    return {**{k: v for k, v in h.items() if k not in ("close", "traded_value")},
            "early": {k: v for k, v in early.items() if k not in ("gate", "stopped")} if early else early}


def gather(res: dict, s: dict, h: dict, bench: pd.Series, default: bool) -> dict:
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    bench = pd.to_numeric(bench, errors="coerce").dropna()
    bench.index = pd.DatetimeIndex(bench.index)
    store = _store()
    close = store.close if store is not None else pd.DataFrame()
    others = {"n500": bench}
    uidx_name = uidx_short = uidx_missing = None
    key = h["key"]
    if key in bp.UNIVERSE_INDEX:
        ikey, uidx_name = bp.UNIVERSE_INDEX[key]
        if key == "nifty_50":
            u = fetch_benchmark_history(period="max", symbol=BENCHMARK_SYMBOL_N50)
        else:
            u = close[ikey] if ikey in close else pd.Series(dtype=float)
        u = pd.to_numeric(u, errors="coerce").dropna()
        if len(u):
            u.index = pd.DatetimeIndex(u.index)
            others["uidx"] = u
            uidx_short = uidx_name.replace("Nifty ", "")
        else:
            # No closes (the index store failed, or holds none): said under the headline, not a quiet
            # switch to the Nifty 500 (S264 C08-025).
            uidx_missing, uidx_name = uidx_name, None
    # The headline benchmark (owner, 28 Nov 2026: a run on another universe is measured against that universe's
    # own NSE index, so the lead is the rule's and not the size premium's; the Nifty 500 stays beside it). Only
    # where the index's closes cover the first fill: NSE's file starts the Nifty 100 in Feb 2012, after a 2010 run.
    bm_col, bm_name, bm_late = "n500", "Nifty 500", None
    if "uidx" in others and key != "nifty_500":
        if others["uidx"].index[0] <= eq.index[0]:
            bm_col, bm_name = "uidx", uidx_name
        else:
            bm_late = pd.Timestamp(others["uidx"].index[0])
    primary = others[bm_col]
    tm = close[bp.TOTAL_MARKET].dropna() if bp.TOTAL_MARKET in close else pd.Series(dtype=float)
    first_year = {"tm": bp.TOTAL_MARKET_FROM}
    if "uidx" in others:
        u = others["uidx"]
        first_year["uidx"] = u.index[0].year + (0 if (u.index[0].month, u.index[0].day) <= (1, 7) else 1)
    year_inputs = dict(others)
    if len(tm):
        year_inputs["tm"] = tm
    years = bp.years_table(eq, year_inputs, first_year)
    sm = bp.summary(eq, primary)
    sm500 = sm if bm_col == "n500" else bp.summary(eq, bench)

    falls = bp.falls(eq, 3)
    bench_cal = bp.on_calendar(primary, eq.index)
    bm_risk = None if bm_col == "n500" else index_risk(bench_cal.dropna())
    now = bp.below_peak_now(eq)
    peak_at = eq.loc[:eq.index[-1]].idxmax() if now < 0 else eq.index[-1]
    alts, windows_from, tm_window_from = [], [], None
    mom = close[bp.MOMENTUM_INDEX].dropna() if bp.MOMENTUM_INDEX in close else pd.Series(dtype=float)
    if len(mom) and eq.index[-1] > mom.index[0]:
        start = mom.index[0] + pd.offsets.MonthEnd(0)
        w = bp.window(eq, {"mom": mom, "n500": bench}, start)
        if w:
            windows_from.append(w["from"])
            alts.append(("Since Nifty200 Momentum 30 went live", f"{_d(w['from'])} – {_d(w['to'])}",
                         [(f"This rule, {h['name']}", *w["rule"]), ("Nifty200 Momentum 30", *w["mom"]), ("Nifty 500", *w["n500"])]))
    ref = _reference() if default else None
    if len(tm) and eq.index[-1] > tm.index[0]:
        start = tm.index[0] + pd.offsets.MonthEnd(0)
        w = bp.window(eq, {"tm": tm, "n500": bench}, start)
        if w:
            windows_from.append(w["from"])
            tm_window_from = w["from"]
            items = [(f"This rule, {h['name']}", *w["rule"])]
            tu = (ref or {}).get("total_market_universe")
            if tu and key != bp.TOTAL_MARKET:
                items.append(_reference_row(tu, w["from"], w["to"]))
            items += [("Nifty Total Market", *w["tm"]), ("Nifty 500", *w["n500"])]
            alts.append(("Since Nifty Total Market went live", f"{_d(w['from'])} – {_d(w['to'])}", items))

    meta = res.get("live_meta") or {}
    mtd = None
    if h.get("to_latest") and meta.get("strategy_mtd") is not None and meta.get("mtd_period"):
        per = pd.Period(meta["mtd_period"], "M")
        if per == pd.Period(sm.last, "M") + 1:
            mtd = {"label": per.strftime("%B"), "as_of": meta.get("as_of"), "rule": float(meta["strategy_mtd"]),
                   "bench": None if meta.get("benchmark_mtd") is None else float(meta["benchmark_mtd"])}
    dy = dy_from = dy_to = None
    dy_key = bp.UNIVERSE_INDEX[key][0] if bm_col == "uidx" else "nifty_500"
    if store is not None and dy_key in store.dy:
        v = store.dy[dy_key].dropna()
        # The run's own months, not the file's whole history (S264 C08-024): a run of 2020-25 was given the
        # mean of 2012-26. The default run (Dec 2009 - Oct 2026) reads 1.25% either way.
        v = v[(v.index >= sm.first) & (v.index <= sm.last)]
        dy = float(v.mean()) if len(v) else None
        dy_from = pd.Timestamp(v.index[0]) if len(v) else None
        dy_to = pd.Timestamp(v.index[-1]) if len(v) else None
    # The headline index with its dividends (owner, 27 Dec 2026), when NSE's series covers the whole run.
    tri = total_return.over(dy_key, eq.index[0], eq.index[-1])
    # Keyed by column: another universe adds its own index first. The index with dividends is a line on a Nifty 500
    # run only; beside another universe's index and the Nifty 500 it would be a fourth.
    lines = {"n500": bench} if bm_col == "n500" else {"uidx": primary, "n500": bench}
    if tri is not None and bm_col == "n500":
        lines["tri"] = tri
    chart = bp.weekly_chart(eq, lines, also=[x.low for x in falls])
    return {
        "s": s, "h": light(h), "default": default, "to_december": not default and is_default(
            s, h, s.get("stock_cap", TRACK_RECORD_CONFIG["stock_cap"]), s.get("sector_cap", TRACK_RECORD_CONFIG["sector_cap"]),
            TRACK_RECORD_CONFIG), "stats": res.get("stats") or {}, "summary": sm,
        "falls": falls, "bench_falls": bp.falls(bench_cal, 2), "below_now": now,
        "bench_below_now": bp.below_peak_now(bench_cal), "current_peak": pd.Timestamp(peak_at),
        "current_days": int((eq.index[-1] - pd.Timestamp(peak_at)).days),
        "years": years, "monthly": bp.months(eq, primary), "alternatives": alts, "reference": ref,
        "uidx_name": uidx_name, "uidx_short": uidx_short, "bm_col": bm_col, "bm_name": bm_name, "bm_late": bm_late,
        "uidx_missing": uidx_missing, "indices_unread": store is None,
        "summary_n500": sm500, "bm_risk": bm_risk, "summary_tri": None if tri is None else bp.summary(eq, tri),
        "tri_risk": None if tri is None else index_risk(bp.on_calendar(tri, eq.index).dropna()),
        "mtd": mtd, "div_yield": dy, "div_yield_from": dy_from, "div_yield_to": dy_to,
        "chart": chart,
        "tm_from": pd.Timestamp(tm.index[0]) if len(tm) else None, "windows_from": windows_from,
        "tm_window_from": tm_window_from,
        "stale": bp.stale_exits(res.get("closed_trades"), h["close"]),
        "short": bp.short_books(res.get("monthly"), s["top_n"]),
        "trades": bp.trade_stats(res.get("closed_trades")), "trade_hist": bp.trade_histogram(res.get("closed_trades")),
        "periods": bp.periods(res.get("monthly")),
        # The sales, the rolling periods and this side of the comparison (S329), all cut from this one run.
        "sales": br.sales(res.get("closed_trades"), res.get("sale_rules"), h["close"], primary,
                          (h.get("early") or {}).get("stopped")),
        "rolling": br.rolling(eq, primary), "rolling_line": br.rolling_line(eq, primary), "mine": br.pack(res, primary),
        "long_last": pd.Timestamp(h["close"].index[-1]),
        "indices_as_of": store.as_of if store is not None else None,
    }


def page_parts(f: dict) -> list:
    """Everything but the widgets, in order (for tests and the requirements check)."""
    return with_links([tested_line(f["s"], f["h"])] + head(f) + body_parts(f) + periods_parts(f)
                      + _rules_view().compare_head(_rules_view().choices(f["s"])[1]) + foot(f))


def body_parts(f: dict) -> list:
    """Sections 1 to 6, in the order a reader asks (S342): what it made, how bad it got, how steady it was (with the rolling
    periods), what it depends on (with the other review days), can it be trusted, trades and sales. The seventh is a widget,
    drawn by the page (backtest_rules_view.compare)."""
    return (section_lead(f) + section_falls(f) + section_years(f) + section_depends(f) + section_trust(f)
            + section_trades_head(f) + _rules_view().section_sales(f))


# ── The page ──────────────────────────────────────────────────────────────────


def _derived_key(s: dict, h: dict, bench: pd.Series, stock_cap: float, sector_cap: float, default: bool) -> str:
    """Everything the page's figures are cut from, as one string: the run's own inputs and the benchmark."""
    ph = h.get("close_fingerprint") or ""
    if h["traded_value"] is not None:
        ph += f"_{h.get('traded_fingerprint') or ''}"
    last = bench.index[-1] if len(bench) else "-"
    parts = (ph, repr(sorted(s.items(), key=lambda kv: kv[0])), stock_cap, sector_cap, default, h.get("name"),
             h.get("months"), str(h.get("start")), h.get("floor"), len(bench), str(last), len(h["close"].index),
             hashlib.md5(total_return.raw()).hexdigest())
    return hashlib.md5(repr(parts).encode()).hexdigest()


def _trades(res: dict, h: dict) -> pd.DataFrame:
    """The run's trade table: the one the page shows and the download writes (S264 C04-020, one builder)."""
    return pr.trades_table(res.get("closed_trades"), res.get("tradebook"), h["close"].index, h["sector_map"])


# S220: on a warm session the run itself is a cache hit (0.03 s), but the figures, the trade table and the
# trade log were rebuilt from it for every reader: 4.6 of 6 s locally, ~3x that live. They are pure functions
# of the run, so they are kept once per run, like the run. cache_data (a copy per reader), not cache_resource,
# so no reader's page can change another's.
@st.cache_data(show_spinner=False, ttl=3600, max_entries=8)
def _derived(key: str, _res: dict, _s: dict, _h: dict, _bench: pd.Series, default: bool) -> tuple[dict, dict]:
    f = gather(_res, _s, _h, _bench, default)
    trades = _trades(_res, _h)
    spec = history_spec(trades, _res.get("tradebook"), [])
    for line in spec["lines"]:
        line[5] = _reason(line[5])
    return f, spec


HISTORY_FILL = {"label": "Every trade and every rebalance line",
                "note": "A trade is one stock from the fill that bought it to the fill that sold it. A rebalance line is "
                        "one stock’s action at one rebalance (bought, sold or kept). Signal is the close the rule read; "
                        "the fill is the next session’s close. Returns are before costs."}


def _sections(f: dict, spec: dict) -> dict[str, list]:
    """The page under the settings, in the four places it is drawn (and stored, S233)."""
    return {"head": head(f), "body": body_parts(f),
            "history": [Chart("history", spec, dict(HISTORY_FILL))] + periods_parts(f),
            "foot": [END] + foot(f)}


# The stored page is shared by every reader of the default run (S233), so it holds no reader's system: the Portfolio
# link is written in when drawn (S309 F27, U10-06: the first reader's "portfolio?sys=nano" went to every reader).
PORTFOLIO_LINK = "__PORTFOLIO_LINK__"


def with_links(parts: list) -> list:
    """The parts with this reader's links in place of the stored placeholder."""
    href = page_href("portfolio")
    return [p.replace(PORTFOLIO_LINK, href) if isinstance(p, str) else p for p in parts]


def _draw(top, sections: dict[str, list], download, compare) -> None:
    with top, st.container(key="bt_top"):
        emit(with_links(sections["head"]))
    emit(with_links(sections["body"]))
    download()
    with st.expander("Show the table · every trade, the rebalance log and the periods", expanded=False):
        emit(with_links(sections["history"]))
    emit([END])
    compare()
    emit(with_links(sections["foot"]))


def _snapshot_key(s: dict, h: dict, bench: pd.Series, stock_cap: float, sector_cap: float) -> str | None:
    """None when a run frame has no whole-history fingerprint: then nothing is stored or served."""
    if not h.get("close_fingerprint") or (h.get("traded_value") is not None and not h.get("traded_fingerprint")):
        return None
    try:
        ref = Path(_pack(REFERENCE)).read_bytes()
    except OSError:
        ref = None
    ref = (ref or b"") + total_return.raw()
    # The run frames are already fingerprinted whole in h (close_fingerprint, traded_fingerprint, S208).
    inputs = {k: v for k, v in h.items() if k not in ("close", "traded_value")}
    inputs["close_shape"] = (tuple(h["close"].shape), str(h["close"].index[-1]) if len(h["close"]) else "-")
    return snapshot.key(s, inputs, (stock_cap, sector_cap), bench, _store(), ref)


def _queue_note():
    """The line that says whose run this one waits for; empty when it waits for nobody."""
    queued = st.empty()
    if compute_gate.busy() and not compute_gate.mine():
        mine = compute_gate.holder() is not None and compute_gate.holder() == compute_gate.current_session()
        queued.warning(
            "Backtest running: request queued. Your previous settings are still computing "
            "(a backtest cannot be stopped part-way); this one starts as soon as it finishes."
            if mine else
            "Backtest running: request queued. Another reader's backtest is computing; "
            "yours starts as soon as it finishes.",
            icon=":material/hourglass_top:",
        )
    return queued


@contextmanager
def early_turn(choice: dict):
    """A run that starts before 2010 takes its turn before its prices are read, and gives their memory back after (S334):
    the frame of 27 years is over twice the default run's, and four readers held four of them (2,662 MB; the server has
    about 2,700). A run from 2010 queues only for the computation, as before.

    Portfolio and Actions wait for the same turn when they strike a record that is not cached, so it holds only the
    computation: the files are read before it (a slow download keeps nobody waiting), the figures are worked out after it."""
    if choice["start"] >= bp.DEFAULT_START:
        yield
        return
    _kept_only_if_read(_early_close)
    if choice.get("early_floor") or choice.get("floor"):
        _kept_only_if_read(_early_value)
    if choice.get("floor"):
        _long_value()
    queued = _queue_note()
    with compute_gate.turn("A backtest from before 2010"):
        queued.empty()
        try:
            yield
        finally:
            memory.release_freed_memory()


def _run(s: dict, h: dict, bench: pd.Series, stock_cap: float, sector_cap: float, *, extra: dict | None = None) -> dict | None:
    """`extra`: run_backtest keywords another book's rule needs and the page has no setting for (the comparison). Raises
    IndexListMissing when the list a stock is not bought from does not reach a review in the window."""
    extra, extra_key = dict(extra or {}), ""
    if s.get("no_buy_index"):
        # Passed as _no_buy_list, which the cache does not hash: its fingerprint goes in the key.
        barred = index_history(s["no_buy_index"])
        if h.get("early") and barred:
            barred = eh.join_membership(s["no_buy_index"], barred, eh.lists() or {"indices": {}})
        extra["_no_buy_list"] = barred
        extra_key = snapshot.fingerprint(extra["_no_buy_list"])[:16]
    # Computed once with the frame in its cached loader (S208), not on every rerun.
    ph = h.get("close_fingerprint") or price_fingerprint(h["close"])
    if h["traded_value"] is not None:
        ph += f"_{h.get('traded_fingerprint') or price_fingerprint(h['traded_value'])}"
    # The membership is passed as _membership, which the cache does not hash (S233).
    ph += f"_{snapshot.fingerprint(h['membership'])[:16]}" + (f"_{extra_key}" if extra_key else "")
    if h.get("early"):          # the gate is not hashed: its settings are in the frame's fingerprint
        extra["_buy_gate"] = h["early"]["gate"]
        if h["early"]["costs"]:
            extra["cost_from"] = eh.cost_schedule(s["cost_bps"])
    # One backtest computes at a time across the whole server (compute_gate, TODO S65).
    queued = _queue_note()
    with st.spinner("Running the backtest…"):
        res = run_backtest(
            ph, h["close"], _benchmark_close=bench, stock_cap=stock_cap, sector_cap=sector_cap,
            sector_map=h["sector_map"], sector_before=h.get("sector_before"),
            _membership=h["membership"], backtest_months=h["months"],
            stateful_history=True, history_start=h["start"].start_time, _actions=[],
            liquidity_floor_cr=h["floor"], _traded_value=h["traded_value"], **engine_kwargs(s), **extra)
    queued.empty()
    return res


def _export(res: dict, s: dict, h: dict, stock_cap: float, sector_cap: float) -> bytes:
    """The download's ZIP: the rules this run followed and every trade it made."""
    eq = pd.Series(res.get("equity_curve")).dropna()
    trades = trades_file(_trades(res, h))
    rule_kw = rebalance_rule_kwargs(s["rule"], s.get("hold_cap"))
    rules = rules_table(RunSpec(
        mode="Research run on NSE's long price file", universe=h["name"], benchmark="Nifty 500",
        first_fill=eq.index[0] if len(eq) else None, last_session=eq.index[-1] if len(eq) else None,
        top_n=s["top_n"], rebal_freq=s["rebal_freq"], buffer_n=s["buffer_n"], weight_method=s["weight_method"],
        cost_bps=s["cost_bps"], stock_cap=stock_cap, sector_cap=sector_cap, weights=tuple(s["weights"]),
        liquidity_floor_cr=float(h["floor"] or 0.0),
        price_basis=("NSE closes, adjusted for splits, bonuses, demergers and rights issues, and for dividends of "
                     "10% or more of the price"),
        has_industry_map=bool(h["sector_map"]), stats=res.get("stats") or {}, ema_period=s["ema_period"],
        high_pct=s["high_pct"], ath_pct=s["ath_pct"], ath_min_years=s["ath_min_years"], score_method=s["score_method"],
        exit_ema_period=s["exit_ema_period"], exit_high_pct=s["exit_high_pct"], exit_ath_pct=s["exit_ath_pct"],
        score_skip=int(s.get("score_skip") or 0), no_buy_name=INDICES.get(s.get("no_buy_index"), ""),
        hold_cap=rule_kw.get("hold_cap"), buy_size=rule_kw.get("buy_size"),
        weight_reset_months=tuple(rule_kw.get("weight_reset_months") or ()),
        fill_rule_from=rebalance_calendar.THROUGHOUT, early=h.get("early"),
        generated=f"{ist_now():%Y-%m-%d %H:%M}"), trades)
    return export_zip(rules, trades)


def _export_name(h: dict, first, last) -> str:
    slug = "".join(c if c.isalnum() else "_" for c in h["name"]).strip("_").lower()
    return f"backtest_{slug}_{pd.Timestamp(first):%Y%m}_{pd.Timestamp(last):%Y%m}.zip"


def _download(data, name: str) -> None:
    """One download (owner, 8 Oct 2026): the rules this run followed and every trade it made. `data` is the
    ZIP, or a function that builds it when the reader clicks (the stored default page has no run in hand)."""
    try:
        st.download_button("Download the rules and every trade (ZIP of 2 CSV files)", data,
                           name, "application/zip", key="dl_bt_export", icon=":material/download:")
    except Exception as exc:  # the page must not fail because a download could not be built
        from src.core.logger import logger
        logger.warning("Backtest download not built: %s: %s", type(exc).__name__, exc)
        st.caption("The download is not available for this run; the figures on the page are complete. Run it again to retry.")


def _reason(text: str) -> str:
    """The engine's rebalance-line reasons in the page's words (S173): "Rank 12, new", "Rank 12, kept"."""
    m = re.search(r"Rank #(\w+)", text or "")
    rank = m.group(1) if m else "–"
    if "New Momentum Leader" in text:
        return f"Rank {rank}, new"
    if "Buffer Zone Retention" in text:
        return f"Rank {rank}, kept"
    return text


def _system_note() -> None:
    """Say so when a system other than the 750 is chosen: these runs pick their own index (S193 C)."""
    from src.engine.extra_universe import SYSTEM_750, SYSTEM_NAMES
    from src.ui import system_param

    system = system_param.current()
    if system != SYSTEM_750:
        kit.note(f"The {SYSTEM_NAMES.get(system, system)} system does not change these runs: each run picks its own "
                 "index in the settings below.", kind="info")


def _from_month(s: dict, h: dict) -> str:
    """The start to pick instead, by name where the list left out begins after the run (the Nifty 100: February 2000)."""
    live, early = index_history(s["no_buy_index"]), eh.lists()
    if h.get("early") and live and early:
        first = eh.first_month(eh.join_membership(s["no_buy_index"], live, early))
        if first > h["start"]:
            return f"It begins in {first:%B %Y}: start there or later"
    return "Pick a later start"


def render_backtest_view(rank_df: pd.DataFrame, stock_cap: float, sector_cap: float, weights: tuple[float, ...],
                         liquidity_floor_cr: float = 0.0) -> None:
    """One page of research runs on NSE's long price file (S174)."""
    from src.core import startup_metrics as _metrics

    stages: dict[str, float] = {}
    clock = [_perf()]

    def mark(name: str) -> None:   # S220: where a live Backtest's seconds go, in the hidden metrics div
        now = _perf()
        stages[name] = round(now - clock[0], 2)
        clock[0] = now
        _metrics.note("backtest_stages_s", dict(stages))

    st.html(f"<style>{HOME_CSS}{BT_CSS}{_rules_view().RULES_CSS}</style>")
    # First on the page: the run's settings in one line, "Change the test" under it (S219-6), then the answer.
    line = st.container()
    bounds = _history_bounds()
    if bounds is None:
        return
    s = {**_settings_form(weights, liquidity_floor_cr, bounds), "stock_cap": float(stock_cap), "sector_cap": float(sector_cap)}
    _system_note()
    top = st.container()
    with early_turn(s["history"]):
        h = _history_inputs(rank_df, s["history"], bounds)
        mark("inputs")
        if h is None:
            return
        with line:
            emit([tested_line(s, h)])
        bench = fetch_benchmark_history(period="max", symbol=BENCHMARK_SYMBOL)
        if bench.empty:
            # A failure is an amber note, not a red box (S193 E, rule 4).
            kit.note("The Nifty 500's closes are unavailable.", "Backtest stopped rather than compare against nothing.", kind="warning")
            return
        default = is_default(s, h, stock_cap, sector_cap)
        snap_key = None
        if default:
            # S233 (1): the default page as its stored parts when nothing it was cut from has changed.
            snap_key = _snapshot_key(s, h, bench, stock_cap, sector_cap)
            kept = snapshot.load(snap_key) if snap_key else None
            mark("snapshot")
            if kept is not None:
                meta = kept["meta"]
                _draw(top, kept["sections"],
                      lambda: _download(lambda: _export(_run(s, h, bench, stock_cap, sector_cap), s, h, stock_cap, sector_cap),
                                        _export_name(h, meta["first"], meta["last"])),
                      lambda: _rules_view().compare(s, stock_cap, sector_cap, meta["mine"], meta["bm_name"]))
                _metrics.note("backtest_snapshot", "hit")
                mark("drawn")
                return
        try:
            res = _run(s, h, bench, stock_cap, sector_cap)
        except IndexListMissing as exc:         # as the comparison says it: never a run that skipped the rule
            from src.core.logger import logger
            logger.warning("Backtest: not run (%s)", exc)
            kit.note(f"NSE's {INDICES[s['no_buy_index']]} list does not cover this window.",
                     _from_month(s, h) + ", or take “Never buy” off above.", kind="warning")
            return
    mark("run")
    if res is None:
        kit.note("Not enough price history for this window.", "The rules need 12 months of prices before the first "
                 "month tested; pick a later start above.", kind="warning")
        return
    eq = pd.Series(res.get("equity_curve")).dropna()
    if eq.empty or len(eq) < 2:
        kit.empty("No completed month in this window yet.")
        return
    if s.get("no_buy_index") and res["tradebook"].empty:
        kit.note("Nothing could be bought.", f"Every stock in this universe is on NSE's {INDICES[s['no_buy_index']]} list, which the rules "
                 "above never buy from. Pick a wider universe, or take “Never buy” off.", kind="warning")
        return
    f, spec = _derived(_derived_key(s, h, bench, stock_cap, sector_cap, default), res, s, h, bench, default)
    mark("derived")
    # What is left needs the calendar and no price: a frame is not held while the page is drawn.
    h = {**light(h), "close": h["close"].iloc[:, :0].copy(), "traded_value": None}
    sections = _sections(f, spec)
    try:
        data = _export(res, s, h, stock_cap, sector_cap)
    except Exception as exc:  # the page must not fail because a download could not be built
        from src.core.logger import logger
        logger.warning("Backtest download not built: %s: %s", type(exc).__name__, exc)
        data = None
    name = _export_name(h, eq.index[0], eq.index[-1])
    _draw(top, sections, lambda: _download(data, name) if data is not None else st.caption(
        "The download is not available for this run; the figures on the page are complete. Run it again to retry."),
        lambda: _rules_view().compare(s, stock_cap, sector_cap, f["mine"], f["bm_name"]))
    if snap_key:
        snapshot.save({"key": snap_key, "sections": sections,
                       "meta": {"first": str(pd.Timestamp(eq.index[0]).date()), "last": str(pd.Timestamp(eq.index[-1]).date()),
                                # This run's side of the comparison, so a stored page need not run it again to compare (S329).
                                "mine": f["mine"], "bm_name": f["bm_name"]}})
        _metrics.note("backtest_snapshot", "miss")
    mark("drawn")


__all__ = ["render_backtest_view", "page_parts", "gather", "is_default", "rebalance_rule_kwargs", "engine_kwargs",
           "tested_items", "REBALANCE_RULES"]
