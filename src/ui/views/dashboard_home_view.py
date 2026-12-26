"""The home page, rebuilt from the approved mock-up (owner, 20 Nov 2026, S149).

Verdict first, then the sections in the order an owner asks: my book this
month, what happens at the next rebalance, is momentum working, money flows,
size, where the book is strong and weak, where leadership is moving; an
"At a glance" band keeps the reference figures the main sections left out.

Every inference comes from src/engine/dashboard_insights.py; this module only
gathers inputs (the same functions Portfolio, Actions and Sectors use) and
formats. The market is Nifty Total Market; the track record's frozen months
stay against the Nifty 500 and are compared beside, never rewritten.

As Actions (S264 C08-044): `gather` reads every input into a `HomePlan` and
draws nothing; `page_parts` lays the sections out from the plan alone, one
`home_*` function a section (HOME_SECTIONS); `render_home_view` only wires
the two and draws.
"""
from __future__ import annotations

import contextlib
import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger
import streamlit as st

from src.ui import formats as _fmt
from src.ui.formats import tone

from src.core.market_time import ist_now
from src.engine import dashboard_insights as di
from src.engine import momentum_health as mh
from src.engine import signal_tests as sgt
from src.engine.extra_universe import SYSTEM_750, UNIVERSE_SHORT
from src.engine.rebalance_calendar import closes_month
from src.engine.exit_watch import SELL, UNKNOWN, WATCH, Rules, assess, least_room, nearest_rule, rules_at
from src.loaders import benchmark_indices as bi
from src.ui import dash_charts as dc
from src.ui import record_line
from src.ui.system_param import page_href, stock_href

ROOT = Path(__file__).resolve().parents[3]
FILES = {
    "spreads": ROOT / "data" / "momentum_health.csv",
    "latest_q": ROOT / "data" / "momentum_health_latest.json",
    "nsdl": ROOT / "data" / "nsdl_fpi_daily.csv",
    "nse_flows": ROOT / "data" / "fii_dii_flows.csv",
    "nse_dii": ROOT / "data" / "nse_dii.csv",
    "tests": ROOT / "data" / "signal_tests.json",
    "mcap": ROOT / "data" / "nse_market_caps.csv",
    "lists": ROOT / "data" / "indices",
}
# NSE's size lists, today's members (data/indices); Nifty 100 = Nifty 50 + Next 50.
SIZE_LISTS = {"Nifty 100": ("ind_nifty50list.csv", "ind_niftynext50list.csv"),
              "Nifty Midcap 150": ("ind_niftymidcap150list.csv",), "Nifty Smallcap 250": ("ind_niftysmallcap250list.csv",),
              "Nifty Microcap 250": ("ind_niftymicrocap250_list.csv",)}
MOMENTUM_NAMES = {
    "midcap150_mom50": "Nifty Midcap150 Momentum 50",
    "smallcap250_mq100": "Nifty Smallcap250 Momentum Quality 100",
    "nifty200_mom30": "Nifty200 Momentum 30",
    "total_market_mq50": "Nifty Total Market Momentum Quality 50",
    "nifty500_mom50": "Nifty500 Momentum 50",
}
SIZE_LABELS = {"nifty100": "Nifty 100", "nifty200": "Nifty 200", "midcap150": "Nifty Midcap 150", "smallcap250": "Nifty Smallcap 250",
               "microcap250": "Nifty Microcap 250", "nifty200_mom30": "Nifty200 Momentum 30",
               "midcap150_mom50": "Nifty Midcap150 Momentum 50", "smallcap250_mq100": "Nifty Smallcap250 Momentum Quality 100"}
AT_RISK_ROWS = 8
# The ranges the Dashboard's dated bar charts open on (S193 H, docs/PAGE_DESIGN.md 4.1): momentum's lead is a
# record, all of it (owner, 23 Nov 2026); foreign flows ask how money has moved lately, the last 12 months.
LEAD_RANGE = {"default": "all", "why": "record"}
FLOWS_RANGE = {"default": "12M", "why": "lately"}
from src.ui.industry_names import INDUSTRY_SHORT as SHORT  # noqa: E402  one map for every page
from src.ui import missing_words as mw  # noqa: E402  the fixed words for "–" and empty states (S193 E)
from src.loaders.app_pack import resolve as _pack

# The share of the universe beating Nifty Total Market over the past month below which the rally reads
# narrow: the brief, the fallback brief, the typical-stock sentence and the typical-stock table's red, one line
# (S264 C08-041; the approved template's "under 40% ('Only')", S203 dash.size.7, and PAGE_DESIGN's "colour only
# the value that crossed a line"). The table coloured a share red below 30 until 11 Dec 2026, decided by rule,
# owner to confirm.
NARROW_BEAT_SHARE = 40
# A beta's places on every page: two, as Portfolio's risk tables and PAGE_DESIGN's own example ("beta 1.02") write
# it; the Dashboard and Portfolio's tile read one (1.0 beside 0.97, S264 C08-047, C09-005; decided by rule 11 Dec
# 2026, owner to confirm).
BETA_PLACES = 2
TONE = {"up": "dh-up", "down": "dh-down", "watch": "dh-watch", "flat": "dh-muted", "for": "dh-up",
        "against": "dh-down", "neutral": "dh-muted"}

e = html.escape


# ── Parts: a section is HTML with charts between (S151, v8) ─────────────────
# A chart is its own frame (src/ui/dash_charts.py), so a section is a list of
# HTML strings and charts, drawn in order; Cols puts two lists side by side.


@dataclass
class Chart:
    kind: str
    spec: dict
    fill: dict = field(default_factory=dict)


@dataclass
class Cols:
    left: list
    right: list
    ratio: tuple = (2, 1)


def html_of(parts) -> str:
    """The HTML in a list of parts, charts left out (for tests and the requirements check)."""
    out = []
    for p in parts:
        if isinstance(p, str):
            out.append(p)
        elif isinstance(p, Cols):
            out.append(html_of(p.left) + html_of(p.right))
    return "".join(out)


_NOTE = re.compile(r'<p class="dh-note">(.*?)</p>', re.S)


def _long_notes(html_text: str) -> str:
    """A note long enough to run five lines or more flows in two columns on a wide screen: short lines, no empty
    right half (owner, 21 Nov 2026: "Why paragraph and title are having blank space?")."""
    return _NOTE.sub(lambda m: (f'<p class="dh-note dh-note-long">{m.group(1)}</p>'
                                if len(re.sub(r"<[^>]+>", "", m.group(1))) > 380 else m.group(0)), html_text)


_SCROLLER = re.compile(r'<div class="(dh-scroll|qp-scroll)">')
_EMPTY_TH = re.compile(r'<th(?: scope="col")?></th>')


def accessible(markup: str) -> str:
    """Two axe-core findings fixed where every page's blocks pass (S193 J3, 23 Nov 2026):
    a table that scrolls sideways can be reached by keyboard (scrollable-region-focusable),
    and an empty header cell (a table's top-left corner) is a plain cell (empty-table-header)."""
    markup = _SCROLLER.sub(r'<div class="\1" tabindex="0">', markup)
    return _EMPTY_TH.sub("<td></td>", markup)


def emit(parts) -> None:
    buf: list[str] = []

    def flush():
        if buf:
            st.html(f'<div class="dh">{accessible(_long_notes("".join(buf)))}</div>')
            buf.clear()
    for p in parts:
        if isinstance(p, str):
            buf.append(p)
        elif isinstance(p, Chart):
            flush()
            dc.render(p.kind, p.spec, **p.fill)
        elif isinstance(p, Cols):
            flush()
            a, b = st.columns(list(p.ratio), gap="medium")
            with a:
                emit(p.left)
            with b:
                emit(p.right)
    flush()


END = '<div class="dh-end"></div>'


def how(what: str, read: str, head: list[str], rows: list[list[str]]) -> str:
    """Under every chart: what it is, how to read it, and its table (agreed 20 Nov, tipsheet pattern). No source line:
    owner, 20 Nov 2026: "Let's not show source", confirmed 28 Nov ("Revert to my rule") after S237 G4 added one."""
    from src.ui.formats import date as _date

    def cell(c):
        t = _date(c)                                   # "2026-11-13" -> "13 Nov 2026" (S173 rule 3)
        return t.replace("-", "−", 1) if t.startswith("-") else t

    def _td(c):
        t = cell(c)
        # A date stays on one line: "20 Nov 2026" wrapped to three at 412 px (S173 rule 3 keeps the year:
        # these tables span years, so "20 Nov" alone would be ambiguous).
        return f'<td style="white-space:nowrap">{e(t)}</td>' if t != str(c) and _date(c) == t else f"<td>{e(t)}</td>"
    table = ('<table class="dh-tab dh-tab-s"><thead><tr>' + "".join(f'<th scope="col">{e(h)}</th>' for h in head)
             + "</tr></thead><tbody>" + "".join("<tr>" + "".join(_td(c) for c in r) + "</tr>" for r in rows)
             + "</tbody></table>")
    body = f'<p><b>What it is</b>{e(what)}</p><p><b>How to read it</b>{e(read)}</p>'
    return (f'<div class="dh-how"><div class="dh-how-b dh-how-wide">{body}</div>'
            f'<details class="dh-how-narrow"><summary>What it is · how to read it</summary><div class="dh-how-b">{body}</div></details>'
            + f'<details><summary>Show the table</summary><div class="dh-scroll dh-how-t">{table}</div></details></div>')


def _read_csv(path: Path, **kw) -> pd.DataFrame | None:
    try:
        return pd.read_csv(_pack(path), **kw)
    except (OSError, ValueError) as exc:
        # Said in the log, with the file: a missing or broken file dropped its section with no word anywhere
        # (S264 C08-045). What the page says in its place is the owner's (TODO).
        logger.warning("Dashboard: %s not read (%s: %s)", Path(path).name, type(exc).__name__, exc)
        return None


def sg(v: float | None, digits: int = 1, unit: str = "", fraction: bool = False) -> str:
    """A signed figure, half away from zero (glossary 12): "+2.3", "−1.9". fraction=True takes a share
    (0.0185 gives "+1.9") through formats' exact ×100, where 0.0185 * 100 would give "+1.8"."""
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    return f"{_fmt.signed(_fmt._percent(float(v), fraction), digits)}{unit}"


def cr(v: float | None) -> str:
    """₹ crore in Indian words: +₹1.15 lakh Cr, −₹38,000 Cr (formats.crore, glossary 5). The lakh-crore form
    stays (owner, 22 Nov 2026: the whole-crore "₹1,15,000 Cr" was "completely opposite to what I asked")."""
    return _fmt.crore(v)


# ── Inputs (cached on the price frame's fingerprint) ────────────────────────


def _history_inputs(key: str, adj_close: pd.DataFrame, rank_df: pd.DataFrame, symbols: tuple,
                    pit: bool = True, rules: Rules | None = None) -> dict:
    """The costly reads, cached on the prices AND the ranking: the "now" ranks come from the ranking, which
    follows the reader's lookback weights, and the cache once kept the first reader's for everyone (S264 C08-036)."""
    import hashlib

    from src.engine.exit_watch import qualified_ranks

    # What the reads take from the ranking: its symbols (the breadth members) and the qualified ranks ("now").
    ranking = "|".join(map(str, rank_df["Symbol"])) + "#" + "|".join(f"{s}:{r}" for s, r in qualified_ranks(rank_df, held=symbols, rules=rules).items())
    rank_key = hashlib.md5(ranking.encode()).hexdigest()
    return _history_reads(key, rank_key, adj_close, rank_df, symbols, pit, rules)


@st.cache_data(show_spinner=False, ttl=3600)
def _history_reads(key: str, rank_key: str, _adj_close: pd.DataFrame, _rank_df: pd.DataFrame, symbols: tuple,
                   pit: bool = True, _rules: Rules | None = None) -> dict:
    """The costly reads: breadth series and rank snapshots."""
    from src.engine import market_questions as mq
    from src.engine.rank_history import snapshots

    px = _adj_close.sort_index()
    as_of = px.index[-1]
    dates = {k: di.on_or_before(px.index, d) for k, d in di.trail_dates(as_of).items()}
    ranked = [s for s in _rank_df["Symbol"] if s in px.columns]
    out: dict = {"dates": dates}
    from src.engine import pit_breadth
    # The members-of-the-day history is the 750's (data/breadth_history.csv): joined only under
    # the 750's own live line, never under another system's universe (S194 L4, 23 Nov 2026).
    past = pit_breadth.load("total_market") if pit else None
    # Breadth reaches years back: daily closes, Screener's weekly years filled from NSE's long file
    # (owner, 23 Nov 2026, S193 B). The book and its ranks keep the deep frame.
    from src.ui import daily_history
    bx = daily_history.frame(px[ranked])
    bx = px[ranked] if bx is None or bx.empty else bx.sort_index()
    for span in (50, 200):
        out[f"above_{span}"] = pit_breadth.splice(mq._share_above_ema(bx, span), past, f"above_{span}")
    snap = snapshots(px, [d for d in dates.values() if d is not None])
    key_of = {d: k for k, d in dates.items() if d is not None}
    from src.engine.exit_watch import qualified_ranks
    # today: the ranking the plan trades on (S154); rank_key holds it, so the rules need no key of their own
    qnow = qualified_ranks(_rank_df, held=symbols, rules=_rules)
    out["rank_table"] = (snap.assign(when=snap["date"].map(key_of))
                         .pivot_table(index="symbol", columns="when", values="rank", aggfunc="first"))
    if "now" in out["rank_table"]:
        out["rank_table"]["now"] = out["rank_table"].index.map(lambda s: qnow.get(s))
    # The same trail Portfolio and Actions show: one function, one definition (S151, S154).
    out["ranks"] = di.rank_trails(px, symbols, snap, now=qnow)[1]
    return out


def _long_record(spreads: pd.DataFrame | None):
    """The Nifty 500's 2010 record, top fifth against its members at equal weight (B2's rule), falls of 5% or more."""
    if spreads is None or "ew" not in spreads.columns:
        return None
    return di.momentum_lag(spreads.assign(nifty500=spreads["ew"]), min_depth=5.0)


@st.cache_data(show_spinner=False, ttl=3600)
def _month_so_far(key: str, _adj_close: pd.DataFrame, symbols: tuple, as_of: pd.Timestamp) -> float | None:
    """The system's top fifth at the last month-end less all its members, this month to `as_of` (S217)."""
    from src.engine import system_momentum as sm
    try:
        return sm.month_so_far(_adj_close, list(symbols), as_of)
    except Exception as exc:  # noqa: BLE001 - a tile reads "–" rather than the page failing
        logger.warning("month so far not computed: %s", exc)
        return None


# ── Sections ────────────────────────────────────────────────────────────────


def _kicker(n: str, text: str) -> str:
    return f'<p class="dh-kick">{e(n)} · {e(text)}</p>'


def _kpis(items: list[tuple[str, str, str, str, str, str]]) -> str:
    """(label, value, value tone, status, status tone, sub)."""
    cells = "".join(
        f'<div class="dh-kpi"><span class="dh-k-l">{e(l)}</span><span class="dh-k-v {vt}">{e(v)}</span>'
        f'<span class="dh-k-s {st_}">{e(s)}</span><span class="dh-k-sub">{e(sub)}</span></div>'
        for l, v, vt, s, st_, sub in items)
    return f'<div class="dh-kpis">{cells}</div>'


def _against_momentum(book: float, lo: float, hi: float) -> str:
    """Where the book stands against NSE's momentum indices this month (S193 B2, B3; S203 dash.book.4).

    Level within 0.05 pts of the best (one decimal on the page), ahead above it, behind
    below the worst, within the range otherwise. The level test used to come first and
    caught every book above the best too, so "ahead" never printed (the 1000, 20 Nov:
    +5.5% against a best of +4.6%, read "level")."""
    if abs(book - hi) < 0.05:
        return "level with the best of them"
    if book > hi:
        return "ahead of all of them"
    if book < lo - 0.05:
        return "behind all of them"
    return "within their range"


def _momentum_range(mom: dict[str, float], tile: bool = False, past: bool = False) -> str:
    """NSE's momentum indices this month, one form per case (S203 dash.book.3, dash.book.6): all up, all down,
    a range crossing zero, or one index with a close. `tile`: the short form under a tile ("Up 4.3 to 5.7%").
    `past`: the month has closed ("were up", "ranged from"; S284 (c))."""
    if not mom:
        return ""
    lo, hi = min(mom.values()), max(mom.values())
    f = lambda v: _fmt.fixed(abs(v), 1)  # noqa: E731
    if tile:
        if len(mom) == 1 or f(lo) == f(hi) and (lo >= 0) == (hi >= 0):
            return f"{'Up' if hi >= 0 else 'Down'} {f(hi)}%"
        if lo >= 0:
            return f"Up {f(lo)} to {f(hi)}%"
        if hi < 0:
            return f"Down {f(hi)} to {f(lo)}%"
        return f"From {_fmt.signed(lo, 1)} to {_fmt.signed(hi, 1)}%"
    if len(mom) == 1:
        (k, v), = mom.items()
        return f"Of NSE’s momentum indices, only {MOMENTUM_NAMES.get(k, k)} {'had' if past else 'has'} a close: {_fmt.signed(v, 1)}%."
    n, are = len(mom), "were" if past else "are"
    if lo >= 0:
        return f"NSE’s {n} momentum indices {are} up {f(lo)}% to {f(hi)}%."
    if hi < 0:
        return f"NSE’s {n} momentum indices {are} down {f(hi)}% to {f(lo)}%."
    return f"NSE’s {n} momentum indices {'ranged' if past else 'range'} from {_fmt.signed(lo, 1)}% to {_fmt.signed(hi, 1)}%."



def months_detail(bm) -> str:
    """The months tile's line: "Behind in Mar, Jun", with any month level with the market to 0.1 pts named apart
    ("Behind in Mar; level in Apr"), and "Ahead every month" only when there is neither (S264 C04-038)."""
    level = list(getattr(bm, "level_months", []) or [])
    if not bm.behind_months and not level:
        return "Ahead every month"
    parts = [f"Behind in {', '.join(bm.behind_months)}"] if bm.behind_months else []
    if level:
        parts.append(f"{'level' if parts else 'Level'} in {', '.join(level)}")
    return "; ".join(parts)

def section_book(bm: di.BookMonth, since: float | None, since_mkt: float | None, as_of: pd.Timestamp,
                 prev: dict | None = None, begun: pd.Timestamp | None = None, frozen: str = "",
                 fill: pd.Timestamp | None = None, late: str = "") -> list:
    """`prev`: {"label", "market", "book", "momentum": {key: %}} for the last finished month.
    `late`: the sentence saying the index figures end a session early (`index_late_note`), or "".
    Sentences: S203 dash.book.1 to dash.book.6 (docs/archive/S203_TEMPLATES_DASHBOARD_PORTFOLIO.md)."""
    gap = None if bm.book_mtd is None or bm.market_mtd is None else bm.book_mtd - bm.market_mtd
    mom = bm.momentum_mtd
    lo, hi = (min(mom.values()), max(mom.values())) if mom else (None, None)
    level_gap = gap is not None and _fmt.reads_zero(gap)
    style_lag = gap is not None and not level_gap and gap < 0 and hi is not None and bm.book_mtd >= hi - 0.05
    month = f"{as_of:%B}"
    # A system's first month runs from its fill, not the month-end (the 1000: +8.1% from 2 Nov beside
    # +9.8% on the other systems from 30 Oct, unexplained; S193 B).
    closed = closes_month(as_of)   # the month's last close is in: its figure is the whole month's (S284 (c))
    so_far = f"since the {fill:%-d %b} fill" if fill is not None else f"in {month}" if closed else f"so far in {month}"
    in_month = f"since the {fill:%-d %b} fill" if fill is not None else f"in {month}"
    if gap is None and bm.book_mtd is None and bm.market_mtd is not None:
        # The fill day: the book was bought at tonight's close and has no move yet (1 Dec 2026, the page blamed
        # the index, then gave the index's figure; S263 D-F3).
        title = f'The book has no {month} figure yet: it was bought at the latest close, so it is not set against Nifty Total Market.'
    elif gap is None:   # no Nifty Total Market figure for the month yet (a month's first session): abs(None) crashed the page
        title = f'Nifty Total Market has no {month} figure yet, so the book is not set against it.'
    elif style_lag:
        title = (f'The book trails Nifty Total Market {in_month} because <span class="dh-down">momentum does</span>, '
                 f'not <span class="dh-up">its stock picks</span>.')
    else:
        # The gap itself (level, N points ahead or behind) is the first screen's headline, brief_head (S237 G1);
        # this heading names what the section sets the book against.
        title = "Against Nifty Total Market and NSE’s momentum indices"
    said = []
    past = closed and fill is None   # a closed month is said in the past, as the brief says it (S284 (c))
    be = "was" if past else "is"
    if bm.market_mtd is not None:
        said.append(f"Nifty Total Market {be} {_fmt.moved(bm.market_mtd)} {so_far}.")
    if mom:
        said.append(_momentum_range(mom, past=past))
        if bm.book_mtd is not None:
            said.append(f"The book {be} {_fmt.moved(bm.book_mtd)}, {_against_momentum(bm.book_mtd, lo, hi)}.")
    lede = " ".join(said)
    level = bm.level_with_momentum
    kp = _kpis([
        (f"The book, {_fmt.month_tile(as_of, lower=True)}", sg(bm.book_mtd, unit="%"), "",
         "" if gap is None else "Level with Nifty Total Market" if level_gap else
         f"{_fmt.fixed(abs(gap), 1)} pts {'behind' if gap < 0 else 'ahead of'} Nifty Total Market",
         "" if gap is None or level_gap else "dh-down" if gap < 0 else "dh-up", f"Nifty Total Market {sg(bm.market_mtd, unit='%')}"),
        ("Momentum indices matched or beaten", f"{bm.ahead_of_momentum + level} of {len(mom)}",
         "dh-up" if (bm.ahead_of_momentum + level) * 2 > len(mom) else "",
         f"Ahead of {bm.ahead_of_momentum}" + (f", level with {level}" if level else ""), "dh-up",
         _momentum_range(mom, tile=True)),
        (f"{_fmt.since(begun)}, after costs" if begun is not None else "The record, after costs", sg(since, unit="%"), tone(since),
         f"{sg(since - since_mkt)} pts on Nifty Total Market" if since is not None and since_mkt is not None else "",
         tone(None if since is None or since_mkt is None else since - since_mkt),
         f"Nifty Total Market {sg(since_mkt, unit='%')}"),
        ("Months ahead of Nifty Total Market", f"{bm.months_ahead} of {bm.months}", "dh-up" if bm.months_ahead * 2 > bm.months else "",
         months_detail(bm), "dh-muted",
         f"{month} counts at its close" if closed else "The month in progress counts as it stands"),
    ])
    order = sorted(mom, key=lambda k: -mom[k])
    rows = [{"name": "Nifty Total Market", "sub": "NSE, about 750 stocks"}, {"name": "The book", "sub": "After costs", "bold": True}]
    rows += [{"name": MOMENTUM_NAMES[k], "sub": "NSE"} for k in order]
    cur = [bm.market_mtd, bm.book_mtd] + [mom[k] for k in order]
    periods, values = [{"key": "cur", "label": month if closed else f"{month} so far"}], {"cur": [_unrounded(v) for v in cur]}
    if prev:
        periods.append({"key": "prev", "label": prev["label"]})
        values["prev"] = [_unrounded(prev.get("market")), _unrounded(prev.get("book"))] + [_unrounded(prev["momentum"].get(k)) for k in order]
    every = [v for vs in values.values() for v in vs if v is not None] + [0.0]
    lo_s, hi_s, step = _month_scale(min(every), max(every))
    n = int(round((hi_s - lo_s) / step))
    tick = int(8 * step)     # an axis number every eight lines: 2% at the usual 0.25% step
    axis = [t for t in range(int(np.ceil(lo_s)), int(np.floor(hi_s)) + 1) if t % tick == 0]
    spec = {"periods": periods, "values": values, "rows": rows, "lo": float(lo_s), "hi": float(hi_s), "step": step,
            "axis": axis, "market": 0, "book": 1}
    table_rows = [[r["name"]] + [(mw.DASH if values[p["key"]][i] is None else f'{sg(values[p["key"]][i])}%') for p in periods]
                  for i, r in enumerate(rows)]
    # One footnote per column for its "–" (S193 E, R1): the book before the system's first month; an index NSE has not published.
    dash_notes = {}
    for p_ in periods:
        vs = values[p_["key"]]
        if vs[1] is None and p_["key"] == "cur" and bm.market_mtd is not None:
            dash_notes[p_["label"]] = mw.book_just_bought()      # the fill night, not a young system (S263 D-F4)
        elif vs[1] is None and p_["key"] == "prev" and fill is None:
            dash_notes[p_["label"]] = mw.month_not_frozen()      # a month the record has not struck yet
        elif vs[1] is None:
            dash_notes[p_["label"]] = mw.system_too_young(fill)
        elif any(v is None for v in vs):
            dash_notes[p_["label"]] = mw.not_published()
    dash_line = (mw.column_notes(dash_notes) + " ") if dash_notes else ""
    return [
        f'<div class="dh-sec">{_kicker("1", f"The book, {_fmt.month_tile(as_of, lower=True)}")}<h2 id="s-month" class="dh-h2">{title}</h2>'
        f'<p class="dh-lede">{e(lede)}</p>{kp}<div class="dh-cap"><b>The month</b><span>to {as_of:%-d %b}, price return</span></div></div>',
        Chart("month", spec, {"note": f"Each line is {step:g}%; filled lines right of the dark zero line are a gain, left a fall.", "n": n}),
        how("Each row is a return for the month: Nifty Total Market (about 750 stocks), the model book, "
            "and NSE’s momentum indices. Switch to the last finished month to compare.",
            "Right of the zero line is a gain, left a fall. The book against the momentum rows tells whether the picking or the "
            "style lagged; against the Nifty Total Market row, how far momentum is behind.",
            [""] + [p["label"] for p in periods], table_rows),
        f'<p class="dh-note">{e(late + " ") if late else ""}{e(dash_line)}{_fmt.PTS_NOTE} The yardstick is Nifty Total Market, about 750 stocks. '
        + (f'{e(frozen)} {"stay" if " to " in frozen else "stays"} as recorded against the Nifty 500; the Nifty Total Market comparison is worked out beside them. '
           if frozen else '') + 'The book is after costs; indices are '
        'price returns. The book’s month-by-month record is on Portfolio.</p>' + END]


def index_late_note(idx_end: pd.Timestamp, as_of: pd.Timestamp, names: str = "Nifty Total Market") -> str:
    """One sentence when NSE's close for the page's session is not in yet, the one template the Dashboard and
    Portfolio share (S193 E, S203 dash.book.7 and pf.ret.3); "" when the indices are on the page's session."""
    if idx_end is None or as_of is None or pd.Timestamp(idx_end) >= pd.Timestamp(as_of):
        return ""
    return (f"{mw.not_in_yet(names, idx_end, as_of)}, so the index figures end a session early; "
            f"the book’s are to {pd.Timestamp(as_of):%-d %b}.")


def _unrounded(v):
    """A month figure for the chart and its table, unrounded: both round once, half up, as the tile and the lede do
    (S264 C08-035: rounded to 2 dp first, 1.245 read +1.3% in the chart and +1.2% on the tile). None when missing."""
    return None if v is None or not np.isfinite(v) else float(v)


def _turnover_html(t: di.Turnover | None, industry: pd.Series) -> str:
    if t is None or not t.climbers:
        return ""
    ind = lambda s: e(SHORT.get(str(industry.get(s, "")), str(industry.get(s, ""))))  # noqa: E731
    # A stock that failed the filters on that day reads "Out", as in "Fell out" below (S193 E, R1).
    rk = lambda v, cls="dh-muted": f'<td class="dh-num {cls}">{mw.OUT if v is None else f"#{v}"}</td>'  # noqa: E731
    rows = "".join(f'<tr><th scope="row">{e(s)}<span class="dh-sub">{ind(s)}</span></th>{rk(a)}{rk(b)}{rk(c, "dh-b dh-up")}</tr>'
                   for s, a, b, c in t.climbers)
    if t.fallers:
        rows += '<tr><th scope="row" colspan="4" class="dh-sub dh-tr-g">Fell out</th></tr>'
        rows += "".join(f'<tr><th scope="row">{e(s)}<span class="dh-sub">{ind(s)}</span></th><td></td>{rk(b)}'
                        f'<td class="dh-num dh-b dh-down">{mw.OUT if c is None else f"#{c}"}</td></tr>' for s, b, c in t.fallers)
    # One idea a sentence; a tie is named as a tie (S193 B, S203 dash.next.8).
    say = []
    up_ind = pd.Series([industry.get(s) for s, *_ in t.climbers]).value_counts()
    if len(up_ind) and up_ind.iloc[0] >= 2:
        k, n = int(up_ind.iloc[0]), len(t.climbers)
        tied = [SHORT.get(x, x) for x, v in up_ind.items() if v == k]
        say.append(f"{_names(tied)} lead those climbing in, {k} each of the {n}." if len(tied) > 1
                   else f"{k} of the {n} stocks climbing in are {tied[0]}.")
    dn_ind = pd.Series([industry.get(s) for s, *_ in t.fallers]).value_counts()
    if len(dn_ind) and dn_ind.iloc[0] >= 2:
        say.append(f"{int(dn_ind.iloc[0])} of the {len(t.fallers)} falling out are {SHORT.get(dn_ind.index[0], dn_ind.index[0])}.")
    line = f'<p class="dh-lede-s">{e(" ".join(say))}</p>' if say else ""
    cap = (f"{t.new} of today’s top {t.top} were not there a month ago" if t.new
           else f"all of today’s top {t.top} were there a month ago")
    return (f'<div><div class="dh-lab">Leadership turnover · {cap}</div>'
            '<table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Rising in</th><th scope="col" class="dh-num">3M ago</th>'
            f'<th scope="col" class="dh-num">1M ago</th><th scope="col" class="dh-num">Now</th></tr></thead><tbody>{rows}</tbody></table>{line}</div>')


def _names(items: list[str]) -> str:
    """"A", "A and B", "A, B and C"."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" and {items[-1]}"


def _rank_trail_svg(t: list[int | None], cut: int) -> str:
    """Three ranks as a small line, higher a better rank; the cut-off dashed; "Out" hollow at the floor."""
    W, H = 88, 30
    y = lambda r: H - 3 if r is None else 3 + (min(r, 90) - 1) / 89 * (H - 8)  # noqa: E731
    x = lambda i: 6 + i * (W - 12) / 2  # noqa: E731
    now, before = t[2], t[1]
    c = ("var(--c-down)" if now is None or now > cut else "var(--c-up)" if before is None or now < before
         else "var(--c-caution)")
    pts = [(x(i), y(r)) for i, r in enumerate(t)]
    dots = "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{3.5 if i == 2 else 2.5}" '
                   f'style="fill:{"var(--c-white)" if t[i] is None else c};stroke:{c};stroke-width:1.5"></circle>' for i, (px, py) in enumerate(pts))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           f'<line x1="2" x2="{W - 2}" y1="{y(cut):.1f}" y2="{y(cut):.1f}" style="stroke:var(--c-muted);stroke-dasharray:2 3"></line>'
           f'<polyline points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in pts)}" '
           f'style="fill:none;stroke:{c};stroke-width:2;stroke-linejoin:round"></polyline>{dots}</svg>')
    # st.html's cleaner drops inline SVG, so the trail is an image with the theme's colours written in.
    from urllib.parse import quote

    from src.ui.tokens import resolve
    words = " → ".join("Out" if r is None else f"#{r}" for r in t)
    return (f'<img class="dh-trail" width="{W}" height="{H}" alt="Rank trail {words}" '
            f'src="data:image/svg+xml,{quote(resolve(svg))}">')


def rebalance_head(sells: int, buys: int, watch: int, check, n_sess: int, fill=None) -> str:
    """Section 2's h2 (S203 dash.next.1): the sells and buys at the check, then, in ink, the holdings on the edge.
    On the check evening (S284: `n_sess` 0, `fill` given) the list is final: the fill's close in place of
    "0 sessions away", and no holding is on the edge any more."""
    checked = n_sess == 0 and fill is not None
    # Checked: "they fill at", not "filled at", which reads as done on the evening before the fill (S284).
    away = f"; they fill at the {fill:%-d %b} close" if checked else f", {n_sess} session{'s' if n_sess != 1 else ''} away"
    if not sells and not buys:
        head = f"No change at the {check:%-d %b} check." if checked else f"No change at the {check:%-d %b} check{away}."
    else:
        s_ = f'<span class="dh-down">{sells} sell{"s" if sells != 1 else ""}</span>' if sells else "No sells"
        b_ = (f'<span class="dh-up">{buys} buy{"s" if buys != 1 else ""}</span>' if buys
              else "no buys")
        head = f"{s_} and {b_} at the {check:%-d %b} check{away}."
    if watch and not checked:
        head += f" {watch} more holding{'s are' if watch != 1 else ' is'} on the edge."
    return head


def worst_line(sym: str, was: int, now: int, cut: int) -> str:
    """The holding that fell furthest (S203 dash.next.2): its places from the cut-off, 1 place, or at it."""
    k = cut - now
    return (f'<span class="dh-watch">{e(sym)} fell from #{was} to #{now} in a month</span>'
            + (", and sits at the cut-off." if k == 0 else f", {k} place{'s' if k != 1 else ''} from the cut-off."))


def sector_go_line(n: int, sector: str) -> str:
    """Every holding of a weak sector sold (S203 dash.next.3): its own sentence, with the measure behind "weak"."""
    word = "Both" if n == 2 else f"All {n}"
    return (f'<span class="dh-down">{word} {e(sector)} holdings go</span>; the sector is behind all ranked stocks '
            'over 6M and 1M.')


def coming_up_parts(bc, check: pd.Timestamp, until: pd.Timestamp | None = None, word: str = "check") -> list:
    """"Coming up for the book": the holdings' and planned buys' board meetings by day over the next five weeks,
    the rebalance check in its place (tipsheet's "Coming up" list; dropped 20 Nov without the owner's decision,
    restored S239 item 6 on "Restore the 9", 28 Nov). PAGE_DESIGN §2b: the heading answers (how many report before
    the check), the list is the detail; no source line."""
    from src.engine import results_calendar as rc
    if bc is None:
        return []
    days: dict[pd.Timestamp, list[str]] = {}
    for r in bc.upcoming.itertuples():
        tag = ' <span class="dh-sub">to buy</span>' if r.role == "to buy" else ""
        days.setdefault(pd.Timestamp(r.date).normalize(), []).append(
            f'<li><b class="dh-mono">{e(r.symbol)}</b>{tag} {e(rc.short_purpose(r.purpose))}</li>')
    check = pd.Timestamp(check).normalize()
    if days and min(days) <= check <= max(days) + pd.Timedelta(days=7):
        days.setdefault(check, []).insert(0, '<li class="dh-cal-check">Rebalance check, at the close</li>')
    blocks = "".join(f'<div class="dh-cal-day"><div class="dh-lab">{d:%a %-d %b}</div><ul>{"".join(items)}</ul></div>'
                     for d, items in sorted(days.items()))
    if not blocks:
        blocks = f'<p class="dh-note">No board meetings announced for the book in the next {rc.AHEAD_DAYS // 7} weeks.</p>'
    head, _, rest = rc.lede(bc, check if until is None else until, word).rstrip(".").partition("; ")
    return [f'<div class="dh-sec dh-sec-cont"><div class="dh-cap"><b>Coming up: {e(head[0].lower() + head[1:])}</b><span>board '
            f'meetings of the holdings and planned buys, as announced, next {rc.AHEAD_DAYS // 7} weeks</span></div>'
            + (f'<p class="dh-lede-s">{e(rest[0].upper() + rest[1:])}.</p>' if rest else "")
            + (f'<div class="dh-cal">{blocks}</div>' if days else blocks) + '</div>']


PAST_RULE = "Past a sell rule"   # the badge of a holding past a rule when no rebalance follows (S305's words; S309 F17)


def section_rebalance(a: pd.DataFrame, plan, ranks: dict, ind_state: dict, check, fill, n_sess: int,
                      rules: Rules, n_hold: int, churn: str, results_line: str, turnover: str = "",
                      dates: dict | None = None) -> list:
    # A holding off the month-end list is sold, as the record sells it (S198 (e) D6): first, with its reason.
    off = dict(getattr(plan, "off_list", {}) or {})
    rows = a[(a["status"] != UNKNOWN) | a["Symbol"].isin(off)].copy()
    rows["room"] = rows.apply(lambda r: float("-inf") if r["Symbol"] in off else least_room(r, rules), axis=1)
    rows = rows.sort_values("room", na_position="first").head(AT_RISK_ROWS)
    sells, watch = len(plan.sells), int(a[a["Symbol"].isin(plan.holds)]["status"].eq(WATCH).sum())
    worst = None
    for sym in rows["Symbol"]:
        t = ranks.get(sym, [None, None, None])
        if t[1] is not None and t[2] is not None and t[2] - t[1] >= 15 and t[2] <= rules.buffer_n:
            worst = (sym, t[1], t[2])
            break
    checked = n_sess == 0   # the check evening (S284): the list is final until the fill
    head = rebalance_head(sells, len(plan.buys), watch, check, n_sess, fill)
    if getattr(plan, "ended", ""):                    # Combined at the 30 Dec 2026 check (S198 (e) D4)
        head = e(plan.ended)
        worst = None
    if worst:
        head += " " + worst_line(*worst, rules.buffer_n)
    sold = a[a["Symbol"].isin(plan.sells)]
    shared_ind = [i for i, n in sold["Industry"].value_counts().items() if n >= 2] if "Industry" in sold else []
    for ind in shared_ind:
        n_ind = int((a["Industry"] == ind).sum())
        if n_ind == int((sold["Industry"] == ind).sum()) and ind_state.get(str(ind), ("",))[0] == "behind on both":
            head += " " + sector_go_line(n_ind, str(ind))
            break
    body = []
    ended = bool(getattr(plan, "ended", ""))
    for _, r in rows.iterrows():
        sym = r["Symbol"]
        status = "Sell" if sym in plan.sells else ("Watch" if r["status"] == WATCH else "Clear")
        # A system with no rebalance at the check sells nothing there (Combined in December): a holding past a rule
        # reads as Actions' Hold table says it (S305), not a green "Clear" beside its broken rule (S309 F17).
        if ended and r["status"] == SELL:
            status = PAST_RULE
        stc = {"Sell": "dh-down", PAST_RULE: "dh-down", "Watch": "dh-watch", "Clear": "dh-up"}[status]
        t = ranks.get(sym, [None, None, None])
        word, wt = di.rank_trail_word(t, rules.buffer_n)
        rk = "".join(f'<span class="dh-num dh-rk{" dh-muted" if x is None else ""}">{"Out" if x is None else f"#{x}"}</span>' for x in t)
        trail = _rank_trail_svg(t, rules.buffer_n)
        if sym in off:     # not on the list it is ranked on: the rank does not apply, a blank, not "Out" (S198 (e) D6)
            word, rk, trail = "", f'<span class="dh-num dh-rk dh-muted">{mw.NOT_APPLICABLE}</span>' * 3, "<span></span>"
        ind = r.get("Industry")
        ind = ind if isinstance(ind, str) else ""          # an unranked holding has no sector row
        state, st_tone = ind_state.get(ind, ("", ""))
        body.append(
            f'<div class="dh-hold"><div><a class="dh-mono dh-b dh-sym" href="{e(stock_href(str(sym)))}" target="_self">{e(sym)}</a><span class="dh-sub">{e(SHORT.get(ind, ind))}'
            + (f' · <span class="{st_tone}">{e(state)}</span>' if state else "") + '</span></div>'
            f'<div class="{"dh-muted" if status == "Clear" else ""}">{e(off.get(sym) or (str(r["why"]) if r["status"] == SELL else nearest_rule(r, rules)))}'
            f'<span class="dh-sub dh-b {TONE[wt]}">{e(word)}</span></div>{rk}{trail}'
            f'<span class="dh-badge {stc}">{status}</span></div>')
    buys = "".join(f'<span class="dh-chip">{e(s)}</span>' for s in plan.buys) or '<span class="dh-muted">No stock</span>'   # "None" read as a missing value (number audit rule 5; S263 D-F7)
    nxt = " · ".join(e(s) for s in plan.next_in_line) or "–"
    # On the check evening the list is set, so the names below the buys are not a queue any more (S284).
    nxt_html = f'<p class="dh-sub">{"Ranked next, not bought" if checked else "Next in line"}: <span class="dh-mono">{nxt}</span></p>'
    others = n_hold - len(rows)
    last = str(rows["Symbol"].iloc[-1]) if len(rows) else ""
    d3, d1 = (dates or {}).get("3m"), (dates or {}).get("1m")
    when = f" (3M ago is {d3:%-d %b}, 1M ago {d1:%-d %b})" if d3 is not None and d1 is not None else ""
    return [(f'<div class="dh-sec">{_kicker("2", f"What happens on {(fill if checked else check):%-d %b}")}'
            f'<h2 id="s-next" class="dh-h2">{head}</h2><div class="dh-cols"><div class="dh-col2">'
            '<div class="dh-hold dh-hold-h"><span>Holding, least room first</span><span>Nearest rule · rank trend</span>'
            '<span class="dh-num">Rank 3M ago</span><span class="dh-num">1M ago</span><span class="dh-num">Now</span>'
            f'<span>Rank trail</span><span class="dh-num">{"Status" if ended else "If unchanged"}</span></div>' + "".join(body)
            + '<p class="dh-note">'
            + ("" if getattr(plan, "ended", "") else f'Checked at the {check:%a %-d %b} close, filled {fill:%a %-d %b}. ')
            + (f'The other {others} holdings have more room than {e(last)}. ' if others > 0 and last else "")
            + f'Rank: how today’s rule ranks the stock on that day{when}, among the stocks passing the filters then, on '
            'today’s clean prices; it can differ by a place or two from what the site showed that day. “Out”: it did not '
            f'pass the filters; now, a holding the sell rules keep is counted too. The trail: higher is a better rank, the dashed line is the cut-off at #{rules.buffer_n}, a '
            'hollow point is “Out”. Under each name, its sector (equal-weighted) against all ranked stocks.</p></div>'
            f'<div class="dh-col1"><div class="dh-lab">{"To be bought" if checked else "Would be bought"}</div>'
            f'<div class="dh-chips">{buys}</div>{nxt_html}'
            f'<div class="dh-callout">{e(churn)} {e(results_line)}</div>{turnover}'
            f'<a class="dh-link" href="{e(page_href("actions"))}" target="_self">The plan, share by share, on Actions →</a>'
            '</div></div></div>' + END)]


def _month_end_count(passed: list[dict], average) -> tuple[int, int] | None:
    """(stronger, weaker) on the last month-end's readings, which the tests read: given only when they differ
    from today's count (staleness audit, 21 Nov 2026), else None."""
    if average is None or not passed:
        return None
    now = sum(x["like"] >= average for x in passed if x["like"] is not None)
    me = [x.get("like_me") for x in passed]
    if any(v is None for v in me):
        return None
    good = sum(v >= average for v in me)
    if good == now:
        return None
    return good, len(me) - good


def _point(k: int, what: str) -> str:
    """"2 point to a stronger month", "1 points to ...", "none point to ..." (S203 rule 8)."""
    return f"{'none' if k == 0 else k} point{'s' if k == 1 else ''} {what}"


def readings_line(good: int, bad: int, colour: bool = True) -> str:
    """"On today's readings, 3 point to a stronger month and 2 to a weaker one." (S203 dash.mom.3, dash.brief.3)"""
    g, b = _point(good, "to a stronger month"), f"{'none' if bad == 0 else bad} to a weaker one"
    if colour:
        g, b = f'<span class="dh-up">{g}</span>', f'<span class="dh-down">{b}</span>'
    return f"On today’s readings, {g} and {b}."


def _long_record_line(long) -> str:
    """The Nifty 500's record since 2010 by the same rule (top fifth against its members, equal weight), beside a
    system's own (owner, 23 Nov 2026: "keep N500 also additionally"): the only record with earlier falls and their
    recovery times. Two sentences, not a second set of tiles (S203 dash.mom.7)."""
    if long is None or not long.episodes:
        return ""
    deepest = long.episodes[0]
    # "other" falls: the deepest is not one of them, recovered or not.
    done = [x for x in long.episodes[1:] if x.months_to_recover is not None]
    txt = (f" On the Nifty 500’s record since 2010, by the same rule, the deepest fall was {_fmt.fixed(abs(deepest.depth), 1)}% "
           f"from {deepest.peak:%b %Y}; it "
           + ("is not yet made back." if deepest.recovered is None else f"was made back by {deepest.recovered:%b %Y}."))
    if done:
        lo, hi = min(x.months_to_recover for x in done), max(x.months_to_recover for x in done)
        span = f"{lo} months" if lo == hi else f"{lo} to {hi} months"
        txt += (f" The other fall of 5% or more took {span} to recover." if len(done) == 1
                else f" The {len(done)} other falls of 5% or more took {span} to recover.")
    return txt


def _lag_note(lag, against: str = "the 750", since: str = "2021", short: str | None = None, long=None) -> str:
    """How long this system's momentum can lag, from its own record (owner, 21 Nov 2026, from the Indices review;
    each system's own record, 23 Nov 2026, S217). `short`: what a record too short to name a fall says instead.
    Sentences: S203 dash.mom.5 to dash.mom.7."""
    link = (f'<a class="dh-link" href="{e(page_href("indices"))}" target="_self">'
            "NSE’s momentum indices, style by style, on Indices →</a>")
    if short:
        return f'<p class="dh-note">{e(short + _long_record_line(long))} {link}</p>'
    if lag is None:
        return ""
    where = ("is at its best" if _fmt.reads_zero(lag.now) else
             f"is {_fmt.fixed(abs(lag.now), 1)}% below its {lag.best:%B %Y} best")
    txt = f"Against {against}, equal weight, the top fifth {where} (month-ends to {lag.as_of:%B %Y})."
    if lag.episodes:
        d = lag.episodes[0]
        # Both months named: "2024–25" for a fall from a December 2023 peak gave the year after the peak (S203 dash.mom.6).
        txt += (f" Its deepest fall since {since} was {_fmt.fixed(abs(d.depth), 1)}%, from {d.peak:%b %Y} to {d.low:%b %Y}. "
                + ("It is not yet made back." if d.recovered is None else f"It was made back by {d.recovered:%b %Y}."))
        prev = next((x for x in lag.episodes[1:] if x.months_to_recover is not None), None)
        if prev is not None:
            txt += (f" The one before, {_fmt.fixed(abs(prev.depth), 1)}% from {prev.peak:%b %Y} to {prev.low:%b %Y}, "
                    f"took {prev.months_to_recover} month{'s' if prev.months_to_recover != 1 else ''} to recover.")
    txt += _long_record_line(long) + " A description, not a forecast. "
    return f'<p class="dh-note">{e(txt)}{link}</p>'


def momentum_head(year: float | None, streak: int, so_far: str | None = None, last_month: str | None = None) -> str:
    """Section 3's h2 (S203 dash.mom.1, owner's answer 1): a subject and "12 months"; a 2-month run named, a
    longer one counted. `so_far`: the month in progress when the streak counts it; `last_month`: the one before."""
    if streak >= 2:
        if so_far and streak == 2 and last_month:
            run = f"in {last_month} and so far in {so_far}"
        elif so_far:
            run = f"for {streak - 1} months and so far in {so_far}"
        else:
            run = f"for {streak} months in a row"
        run = f'<span class="dh-down">has trailed {run}</span>'
    else:
        run = ""
    # A record without a year says so; "behind" would be a claim the record cannot make (S217).
    if year is None:
        return "This system’s record is under 12 months old" + (f"; momentum {run}." if run else ".")
    word = "level" if _fmt.reads_zero(year) else "ahead" if year > 0 else "behind"
    return f"Momentum is {word} over 12 months" + ((", but " if word == "ahead" else ", and ") + run + "." if run else ".")


def momentum_lede(signals: list[dict], average: float | None, month_end: pd.Timestamp | None = None) -> str:
    """Section 3's lede (S203 dash.mom.2, dash.mom.3): the tests, then today's readings, then the month-end's
    when they differ. The h2 carries no count: the table shows it (owner's answer 2)."""
    tested = [x for x in signals if x["test"] is not None]
    if not tested:
        return ""
    passed = [x for x in tested if x["test"]["passed"]]
    p, q = len(passed), len(tested) - len(passed)
    verb = "passes" if p == 1 else "pass"
    tests = (f"all {p} pass" if q == 0 else
             f"{p} {verb} and {q} {'is' if q == 1 else 'are'} not confirmed")
    out = f"We tested each signal on the Nifty 500’s record since 2010: {tests}."
    read = [x for x in passed if x["like"] is not None and average is not None]
    if read:
        good = sum(x["like"] >= average for x in read)
        out += " " + readings_line(good, len(read) - good)
        me = _month_end_count(read, average)
        if me is not None:
            at = f"the {month_end:%-d %b} month-end" if month_end is not None else "the last month-end"
            out += f" At {at}, which the tests read, it was {me[0]} and {me[1]}."
    return out


SPLIT_RANGE = {"default": "all", "why": "record"}


def split_head(rows: list[dict]) -> str:
    """The answer, figure in it, coloured on the figure only (PAGE_DESIGN §2b): "The top 50 lead ranks 51–100 by 6.9 points"."""
    by = {r["label"]: r for r in rows}
    t, d = by.get("Top 50"), by.get("Ranks 51–100")
    if not t or not d:
        return "The top fifth, split in two"
    gap = t["now"] - d["now"]
    fig = f'<span class="{tone(gap)}">{e(_fmt.fixed(abs(gap), 1))} points</span>'
    if round(gap, 1) == 0:
        return "The top 50 and ranks 51–100 are level"
    return f"The top 50 lead ranks 51–100 by {fig}" if gap > 0 else f"Ranks 51–100 lead the top 50 by {fig}"


def split_parts(split: dict | None) -> list:
    """The Nifty 500's top fifth split in two, and winners against losers, over 12 months (owner, 8 Nov 2026: "give
    bifurcation of top two deciles also"; restored S239, owner 28 Nov: "Restore the 9"). Built to PAGE_DESIGN §2b:
    a heading that answers, the record as lines with the top 50's usual range, the table folded under it."""
    if not split:
        return []
    month = pd.Period(split["month"], "M")
    rows = split["rows"]
    since = rows[0]["series"].index[0]   # the first 12-month window's end (Jan 2011 for a record from Jan 2010)
    body = "".join(
        f'<tr><th scope="row">{e(r["label"])}</th><td class="dh-num dh-muted">{e(sg(r["ago"]))}</td>'
        f'<td class="dh-num dh-b {tone(r["now"])}">{e(sg(r["now"]))}</td>'
        f'<td class="dh-num dh-muted">{e(_fmt.ordinal(r["pct"]))}</td></tr>' for r in rows)
    out = [f'<div class="dh-sec dh-sec-cont"><div class="dh-cap"><b>{split_head(rows)}</b><span>12 months to the '
           f'{month:%b %Y} month-end, each against the Nifty 500, points</span></div>'
           '<div class="dh-scroll"><table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Against the Nifty 500</th>'
           f'<th scope="col" class="dh-num">A month before</th><th scope="col" class="dh-num">{month:%b %Y}</th>'
           f'<th scope="col" class="dh-num">Percentile since {since:%Y}</th></tr></thead><tbody>{body}</tbody></table></div></div>']
    line = {r["label"]: r for r in rows if r["label"] in ("Top 50", "Ranks 51–100")}
    t = line.get("Top 50")
    x = None if t is None else record_line.facts(t["series"], min_days=24)
    if x is not None:
        f1 = lambda v: sg(v)  # noqa: E731
        spec = record_line.chart_spec(x, "Top 50", f1, nd=1)
        d2 = line.get("Ranks 51–100")
        if d2 is not None:
            s2 = d2["series"].reindex(x["series"].index)
            spec["series"].append({"name": "Ranks 51–100", "color": "muted", "width": 1.2,
                                   "values": [None if pd.isna(v) else float(v) for v in s2]})   # rounded once, by the kit (S264 C06-023)
        spec["bands"][0].pop("label", None)   # the two lines fill both ends here: the band is named in the caption
        out += [f'<p class="dh-note">Shaded: the top 50’s usual range, {e(f1(x["q25"]))} to {e(f1(x["q75"]))} points.</p>',
                Chart("lines", {**spec, "range": SPLIT_RANGE},
                      {"label": "Top 50 and ranks 51–100, return over 12 months less the Nifty 500’s, at each month-end"})]
    out += [how("Each row is a return over 12 months less the Nifty 500’s over the same months, both compounded, for the "
                "Nifty 500’s members of each month-end ranked by momentum. The last row is the top 100 less the bottom "
                "100, the momentum factor, kept for reference; it is checked against IIM Ahmedabad’s published Indian "
                "momentum series: correlation 0.84 over sums of 12 months, finished months Feb 2010 to Dec 2025.",
                "The top 50 above ranks 51–100 says the very top of the ranking still carries the signal. The shaded band "
                "is the middle half of the top 50’s months since " f"{since:%b %Y}" "; the percentile counts windows of 12 months "
                " since then below today’s.",
                ["Month"] + [r["label"] for r in rows],
                [[f"{m:%b %Y}"] + [sg(r["series"].get(m)) if pd.notna(r["series"].get(m)) else "–" for r in rows]
                 for m in list(t["series"].index[::-1])] if t is not None else [])]
    return out


def _month_tile_note(lead) -> str:
    """The momentum note's name for the last tile: "The month so far", or the closed month's name (S284 (c))."""
    label = lead[-1][0] if lead else "Month so far"
    return "The month so far" if label == "Month so far" else label


def section_momentum(lead, streak: int, signals: list[dict], average: float | None, lead_bars: dict | None = None,
                     lag: di.MomentumLag | None = None, uni: str = "750", since: str = "2021", long=None,
                     short: str | None = None, so_far: str | None = None, last_month: str | None = None,
                     month_end: pd.Timestamp | None = None, borrowed: bool = False, split: dict | None = None) -> list:
    year = lead[0][1] if lead else None
    head = momentum_head(year, streak, so_far, last_month)
    lede = momentum_lede(signals, average, month_end)
    tiles = []
    for when, v, note in lead:
        pos = 0 if v is None or v <= 0 else min(v / 13 * 100, 100)
        neg = 0 if v is None or v >= 0 else min(-v / 13 * 100, 100)
        tiles.append(f'<div class="dh-tile"><span class="dh-sub">{e(when)}</span><span class="dh-big {tone(v)}">{e(sg(v))}</span>'
                     f'<span class="dh-dbar"><span><i class="dh-f-neg" style="width:{neg:.0f}%"></i></span>'
                     f'<span><i class="dh-f-pos" style="width:{pos:.0f}%"></i></span></span><span class="dh-sub">{e(note)}</span></div>')
    rows = []
    for x in signals:
        t, like = x["test"], x["like"]
        d = None if like is None or average is None else like - average
        w = 0 if d is None else min(abs(d) / 1.5 * 100, 100)
        cls = "dh-muted" if d is None else ("dh-up" if d >= 0 else "dh-down")
        reads = "Not used" if d is None else ("Better than usual" if d >= 0 else "Worse than usual")
        if t is None:
            badge, why = '<span class="dh-ev dh-ev-c">Not tested</span>', ""
        elif t["passed"]:
            badge = '<span class="dh-ev dh-ev-t">Pass</span>'
            why = f'{sg(t["on"])} on vs {sg(t["off"])} off; both halves; on in {t["n_on"]} of {t["n"]} months'
        else:
            badge = '<span class="dh-ev dh-ev-c">Not confirmed</span>'
            why = f'{sg(t["on"])} on vs {sg(t["off"])} off, {t["n_on"]} of {t["n"]} months; {sgt.fail_reason(t)}'
        rows.append(
            f'<tr class="{"dh-faint" if d is None else ""}"><th scope="row">{e(x["name"])}<span class="dh-sub">{e(x["sub"])}</span></th>'
            + "".join(f'<td class="dh-num{" dh-muted" if k < 2 else " dh-b"}">{e(v)}</td>' for k, v in enumerate(x["cells"]))
            + f'<td class="dh-hist">{e(x.get("hist", ""))}</td>'
            + f'<td class="dh-num dh-b {cls}">{"–" if like is None else e(sg(like))}</td>'
            f'<td><span class="dh-dbar"><span><i class="dh-f-neg" style="width:{w if d is not None and d < 0 else 0:.0f}%"></i></span>'
            f'<span><i class="dh-f-pos" style="width:{w if d is not None and d >= 0 else 0:.0f}%"></i></span></span>'
            f'<span class="dh-sub dh-b {cls}">{reads}</span></td>'
            f'<td>{badge}<span class="dh-sub">{e(why)}</span></td><td>{e(x["flip"]) if d is not None else ""}</td></tr>')
    avg = "–" if average is None else sg(average)
    # Combined keeps no record; its tiles read the 750's and the note says whose (S236, site audit 28 Nov).
    record = (f"The Nifty 750’s record, which Combined reads, starts in {e(since)}." if since and borrowed else
              f"This system’s record starts in {e(since)}." if since else "This system’s record has not begun.")
    parts = [f'<div class="dh-sec">{_kicker("3", "Is momentum still working?")}<h2 id="s-mom" class="dh-h2">{head}</h2>'
             + (f'<p class="dh-lede">{lede}</p>' if lede else '')
             + f'<div class="dh-sub">This system’s top fifth against the {e(uni)}, equal weight, points, longest window first</div>'
             f'<div class="dh-tiles">{"".join(tiles)}</div>'
             # Four sentences, one idea each (S203 dash.mom.4).
             f'<p class="dh-note">Each tile is the top fifth of the {e(uni)} by this site’s score, less all its members, equal '
             f'weight, in points. Members are those of each month-end. {record} {_month_tile_note(lead)} uses the ranks of the last '
             f'month-end. {e(mw.column_note("a tile", mw.SYSTEM_TOO_YOUNG + " for that window"))}</p>'
             + ('<div class="dh-cap"><b>Momentum’s lead, every month</b><span>top fifth less all members, equal weight, points</span></div>'
                if lead_bars else '')
             + (f'<p class="dh-note dh-band-note">{e(lead_bars["band_note"])}</p>' if lead_bars and lead_bars.get("band_note") else '')
             + _lag_note(lag, f"the {uni}", since, short, long) + '</div>'] + split_parts(split)
    if lead_bars:
        parts += [Chart("bars", {**lead_bars, "range": LEAD_RANGE}, {"label": f"Momentum’s lead over the {uni}, equal weight, by month"}),
                  how(f"Each finished month, the return of the best-ranked fifth of the {uni} less all its members’, equal "
                      "weight, in points.",
                      "Bars above the line are months momentum led. A run below it is momentum out of favour; whether the "
                      "year-long lead holds matters more than one month.",
                      ["Month", "Lead, pts"], [[m, sg(v)] for m, v in zip(lead_bars["full"][::-1], lead_bars["values"][::-1])])]
    parts.append(
        f'<div class="dh-sec dh-sec-cont"><div class="dh-cap"><b>What today’s readings have meant for next month</b><span>Momentum’s next-month lead after '
        f'months like this, points · all months since 2010 average {e(avg)}</span></div>'
        '<div class="dh-scroll"><table class="dh-tab dh-tab-sig"><thead><tr><th scope="col">Signal · when it is on</th>'
        '<th scope="col" class="dh-num">3M ago</th><th scope="col" class="dh-num">1M ago</th><th scope="col" class="dh-num">Now</th>'
        '<th scope="col">In its own history</th>'
        f'<th scope="col" class="dh-num">Months like this</th><th scope="col" class="dh-w-bar">Against the {e(avg)} average</th>'
        '<th scope="col">Our test</th><th scope="col">What would flip it</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        + (f'<p class="dh-note">{e(mw.column_note("Now", mw.NOT_PUBLISHED + " (today’s share is worked out each night)"))}</p>'
           if any(x.get("now_note") for x in signals) else '')
        + '<p class="dh-note"><b>The test, fixed before looking:</b> a signal passes if momentum’s next-month lead (the '
        f'Nifty 500’s top 100 by this site’s score, less the Nifty 500) differs by at least {sgt.PASS_PTS:g} point between months when it is on and off, '
        'in the direction it claims, and in both halves of the record. Failures stay on the page. The signals overlap, '
        'so their bars are not added into one score. Breadth and participation count the Nifty 500’s members on each '
        'date, leavers included. In-sample: the thresholds were set on the record they are tested on. '
        'Describing is not forecasting; the live rules stay fully invested whatever this says.</p></div>' + END)
    return parts


def flows_closed(f: di.Flows, as_of=None) -> bool:
    """The flows' month has ended (S284 (c)): their last day closes it, or the prices are in a later month. The month
    is the flows file's, so on a month's first morning, before its first row, it is the month just ended."""
    return closes_month(f.as_of) or (as_of is not None and pd.Timestamp(as_of).to_period("M") > pd.Timestamp(f.as_of).to_period("M"))


def flows_head(f: di.Flows, dii=None, closed: bool = False) -> str:
    """Section 4's h2 (S203 dash.flow.1, dash.flow.2): bought or sold so far, the record in the colour; the 11 months
    before in ink, its own sentence; domestic institutions "into it" only when foreign investors are buying.
    `closed`: the month has ended (`flows_closed`), said "in December", not "so far" (S284 (c))."""
    month = f"{f.as_of:%B}"
    when = f"in {month}" if closed else f"so far in {month}"
    if f.mtd < 0:   # a selling month read "have bought −₹5,000 Cr"
        head = f'Foreign investors {"sold" if closed else "have sold"} <span class="dh-down">{e(cr(-f.mtd).lstrip("+"))} {when}</span>.'
    else:
        head = (f'Foreign investors {"bought" if closed else "have bought"} <span class="dh-up">{e(cr(f.mtd).lstrip("+"))} {when}'
                + (f', the most in a month since {e(_first_year(f))}' if f.month_rank == 1 else '') + '</span>.')
    if f.before < 0:
        head += f' They sold {e(cr(-f.before).lstrip("+"))} over the 11 months before.'
    elif f.before > 0:
        head += f' They bought {e(cr(f.before).lstrip("+"))} over the 11 months before.'
    if dii and dii[2] < 0:
        head += (f' <span class="dh-down">Domestic institutions {"were" if closed else "are"} net sellers {when}'
                 + (', selling into the foreign buying' if f.mtd > 0 else '') + '.</span>')
    return head


FLOW_RECORD_RANGE = {"default": "all", "why": "record"}


def flows_record(nsdl: pd.DataFrame | None, nse_dii: pd.DataFrame | None) -> pd.DataFrame | None:
    """Each finished month's 12-month sums, ₹ Cr: foreign investors on the exchanges and in new issues (NSDL, all
    exchanges, from Jan 2016) and domestic institutions (NSE's category file, NSE only, from Jan 2021). S241 (1)."""
    if nsdl is None or nsdl.empty or not {"date", "exchange_net", "primary_net"} <= set(nsdl.columns):
        return None
    d = nsdl.copy()
    d["m"] = pd.to_datetime(d["date"]).dt.to_period("M")
    m = d.groupby("m")[["exchange_net", "primary_net"]].sum()
    last = pd.Period(pd.to_datetime(d["date"]).max(), "M")
    m = m[m.index < last]                       # finished months only
    if nse_dii is not None and len(nse_dii) and "kind" in nse_dii:
        dm = nse_dii[(nse_dii["kind"] == "month") & nse_dii["scope"].astype(str).str.contains("total", case=False)]
        m["dii"] = pd.Series(pd.to_numeric(dm["net"], errors="coerce").to_numpy(),
                             index=pd.PeriodIndex(dm["period"].astype(str), freq="M")).reindex(m.index)
    roll = m.rolling(12, min_periods=12).sum()
    if "dii" in m:
        roll["dii"] = m["dii"].rolling(12, min_periods=12).sum()
    roll = roll.dropna(subset=["exchange_net"])
    roll.index = roll.index.to_timestamp(how="end").normalize()
    return roll if len(roll) else None


def flows_record_parts(r: pd.DataFrame | None) -> list:
    """S241 (1), owner 28 Nov 2026 ("Foreign flows, full"): foreign selling on the exchanges against foreign buying of
    new issues, and domestic institutions as their own line, as 12-month sums since 2016 (PAGE_DESIGN §2b)."""
    if r is None:
        return []
    end = r.index[-1]
    x, p = float(r["exchange_net"].iloc[-1]), float(r["primary_net"].iloc[-1])
    dii = r["dii"].iloc[-1] if "dii" in r and pd.notna(r["dii"].iloc[-1]) else None
    worst = r["exchange_net"].idxmin()
    head = (f"In the 12 finished months to {end:%b %Y}, foreign investors {'sold' if x < 0 else 'bought'} "
            f'<span class="{tone(x)}">{e(cr(abs(x)).lstrip('+'))}</span> on the exchanges and '
            f"{'bought' if p >= 0 else 'sold'} <span class=\"{tone(p)}\">{e(cr(abs(p)).lstrip('+'))}</span> of new issues"
            + ("" if dii is None else f"; domestic institutions {'bought' if dii >= 0 else 'sold'} "
               f'<span class="{tone(dii)}">{e(cr(abs(dii)).lstrip('+'))}</span> on NSE'))
    dates = [f"{d:%Y-%m-%d}" for d in r.index]
    rnd = lambda s: [None if pd.isna(v) else round(float(v) / 1e5, 2) for v in s]  # noqa: E731  ₹ lakh Cr
    series = [{"name": "Foreign, on the exchanges", "color": "ink", "values": rnd(r["exchange_net"]), "width": 2},
              {"name": "Foreign, new issues", "color": "muted", "values": rnd(r["primary_net"]), "width": 1.6}]
    if "dii" in r:
        series.append({"name": "Domestic institutions, NSE", "color": "s-dii", "values": rnd(r["dii"]), "width": 1.6})
    return [f'<div class="dh-sec dh-sec-cont"><div class="dh-cap"><b>{head}</b><span>sums over 12 months at each month-end, '
            '₹ lakh Cr</span></div></div>',
            Chart("lines", {"dates": dates, "yfmt": "num", "series": series, "bands": [], "levels": [{"v": 0}],
                            "range": FLOW_RECORD_RANGE},
                  {"label": "Foreign flows on the exchanges and into new issues, and domestic institutions, sums over 12 months at each month-end"}),
            how("NSDL's confirmed foreign portfolio equity flows, summed over the 12 months to each month-end: what "
                "foreign investors bought less sold on the exchanges, and what they put into new issues (IPOs, QIPs, "
                "rights). Domestic institutions are NSE's own category figures, NSE only, from January 2021. Finished "
                "months only.",
                f"Below zero, net selling. The deepest 12 months of foreign selling on the exchanges ended in "
                f"{worst:%b %Y}. When the exchange line falls while the new-issue line rises, foreigners are selling "
                "what they hold and buying what is newly listed.",
                ["Month-end", "Exchanges", "New issues"] + (["Domestic, NSE"] if "dii" in r else []),
                [[f"{d:%b %Y}", cr(r.at[d, "exchange_net"]), cr(r.at[d, "primary_net"])]
                 + ([cr(r.at[d, "dii"]) if pd.notna(r.at[d, "dii"]) else "–"] if "dii" in r else [])
                 for d in r.index[::-1]])]


_READ = object()   # section_flows' `later` not given: read NSE's provisional days itself


def section_flows(f: di.Flows, ev: di.FlowEvidence | None, dii, share: tuple[float, float] | None = None,
                  bars: dict | None = None, compare: tuple[float, float, int] | None = None,
                  universe: str = "750", as_of: pd.Timestamp | None = None, later=_READ) -> list:
    """4. Money flows. `later`: the domestic institutions' provisional days after NSE's own file (_dii_later),
    as the plan holds them; read here when not given."""
    rec = f.month_rank == 1
    closed = flows_closed(f, as_of)
    head = flows_head(f, dii, closed)
    # NSDL publishes a day's foreign flows the next day, so the night's figures can end a session before the prices
    # (1 Dec 2026, the S164 date audit asked why "Foreign, 2 to 30 Nov" ended early; S263): the label says so.
    behind = as_of is not None and pd.Timestamp(f.as_of).normalize() < pd.Timestamp(as_of).normalize()
    lag = ", the latest day published" if behind else ""
    kp = [(f"Foreign, {f.month_span}{lag}", cr(f.mtd), tone(f.mtd),
           "Record: largest month since " + _first_year(f) if rec else f"Rank {f.month_rank} of {f.months_in_record} months",
           "dh-up" if rec else "dh-muted",
           f"Previous high {cr(f.prior_record[1]).lstrip('+')}, {f.prior_record[0]}" if f.prior_record and rec else ""),
          ("Foreign, last 20 sessions", cr(f.last20), tone(f.last20),
           "Highest 20-session total since " + _first_year(f) if f.last20_is_record else "", "dh-up",
           f"{f.streak} sessions of net buying in a row" if f.streak >= 3 else ""),
          ("Foreign, the 11 months before", cr(f.before), tone(f.before),
           f"Net sellers in {f.before_selling_months} of 11 months", "dh-down" if f.before_selling_months > 5 else "dh-muted",
           f"{f.as_of:%B}{'' if closed else ' so far'} {'bought' if closed else 'has bought'} back "
           f"{_fmt.fixed(f.mtd / -f.before * 100, 0)}% of that selling"
           if f.before < 0 and f.mtd > 0 else "")]
    if share is not None:
        kp.insert(1, (f"Against the {universe}’s market cap", sg(share[0], 1, "%"), tone(share[0]),
                      f"{'Bought' if share[0] > 0 else 'Sold'} {'in' if closed else 'so far in'} {f.as_of:%B}", tone(share[0]),
                      f"The 11 months before: {'sold' if share[1] < 0 else 'bought'} {_fmt.fixed(abs(share[1]), 1)}% of it"))
    if dii:
        note = "Taking the other side of foreign buying" if dii[2] < 0 and f.mtd > 0 else ""
        later = _dii_later(dii) if later is _READ else later
        if later:   # NSE's own file is a few sessions behind; its provisional all-exchange report is not (S164)
            net, days = later
            when = " and ".join(f"{d:%-d}" for d in days) if len(days) <= 2 else f"{days[0]:%-d} to {days[-1]:%-d}"
            note = ((note + ". ") if note else "") + (f"Provisional, all exchanges, {when} {days[-1]:%b}: "
                                                      f"{'sold' if net < 0 else 'bought'} {cr(abs(net)).lstrip('+')}")
        kp.append((f"Domestic institutions, {dii[0]:%-d} to {dii[1]:%-d %b}, {dii[5] if len(dii) > 5 else 'on NSE'}", cr(dii[2]), tone(dii[2]),
                   f"Net sellers on {dii[4]} of {dii[3]} sessions", "dh-down" if dii[4] * 2 > dii[3] else "dh-muted", note))
    evid = ""
    if ev is not None:
        halves = "; ".join(f"{p.replace('-', ' to ')}: {sg(h)} vs {sg(r)}" for p, h, r in ev.halves)
        held = all(h > r for _, h, r in ev.halves)
        thr = cr(ev.threshold).lstrip("+")    # rounded by cr(), a quartile, not a precise level (owner's answer 6)
        loose = abs(ev.corr_next) >= 0.2
        lmb = ev.large_minus_broad
        evid = (f'<div class="dh-ev-box dh-ev-up"><b class="dh-up">{"Better" if ev.after_heavy > ev.after_rest else "No better"} months for momentum next.</b> '
                f'After the quarter of months with the most foreign buying ({e(thr)} or more), momentum’s lead over the '
                f'Nifty 500 the next month averaged {sg(ev.after_heavy)} points, against {sg(ev.after_rest)} after the rest. '
                f'Momentum was ahead after {_fmt.fixed(ev.hit_heavy, 0)}% of those months, against {_fmt.fixed(ev.hit_rest, 0)}% of the rest. '
                + (f'It held in both halves ({halves}).' if held else f'It did not hold in both halves ({halves}).')
                + f'<span class="dh-ev dh-ev-t">Tested here · {ev.tested} months with a next month, {ev.tested_heavy} heavy, '
                  'in-sample</span></div>'
                f'<div class="dh-ev-box"><b>No forecast for the Nifty 500.</b> Flows move with the Nifty 500 in the same month '
                f'(correlation {sg(ev.corr_same, 2)}) and {"only loosely with" if loose else "say nothing about"} the next '
                f'({sg(ev.corr_next, 2)}).</div>'
                + ('<div class="dh-ev-box"><b>Not a large-cap story.</b> In those months the Nifty 50 and the Nifty 500 did '
                   'about the same.</div>' if _fmt.reads_zero(lmb) else
                   f'<div class="dh-ev-box"><b>{"Not a large-cap story" if lmb < 0 else "A large-cap tilt"}.</b> '
                   f'In those heavy-buying months the Nifty 50 {"trailed" if lmb < 0 else "beat"} the Nifty 500 '
                   f'by {_fmt.fixed(abs(lmb), 1)} points on average.</div>'))
    head_html = (f'<div class="dh-sec">{_kicker("4", "Money flows")}<h2 id="s-flow" class="dh-h2">{head}</h2>{_kpis(kp)}</div>')
    left = []
    if bars:
        thr = f", dashed line: a heavy-buying month, {cr(ev.threshold).lstrip('+')} or more" if ev is not None else ""
        left = [f'<div class="dh-cap"><b>Foreign investors, net, each month</b><span>₹ thousand Cr{e(thr)}; teal: domestic institutions on NSE, '
                f'stacked on the same bar (a sale runs down from zero)</span></div>',
                Chart("bars", {**bars, "range": FLOWS_RANGE}, {"label": "Foreign portfolio investors’ net equity flows by month"}),
                f'<p class="dh-note dh-band-note">{e(bars["band_note"])}</p>' if bars.get("band_note") else "",
                how("Foreign portfolio investors’ net purchases of Indian equity each month, exchange and primary market; in teal, "
                    "domestic institutions’ net purchases on NSE (banks, insurers, mutual funds, pension funds).",
                    "Above the line is net buying. The dashed line starts the top quarter of months since 2016; after such months "
                    "momentum has led the Nifty 500 by more the next month than after the rest.",
                    ["Month", "FPI net, ₹ Cr", "DII net, ₹ Cr"],
                    [[m, _fmt.grouped(v), "–" if not a else _fmt.grouped(a[1])] for m, v, a in
                     zip(bars["full"][::-1], bars["values"][::-1], (bars.get("also") or [None] * len(bars["values"]))[::-1])])]
    right = (f'<div class="dh-col1"><div class="dh-sub"><b>What heavy foreign buying has meant</b> · {e(ev.first) if ev else ""} to '
             f'{e(ev.last) if ev else ""}</div>{evid}</div>')
    return [head_html, Cols(left, [right], (2, 1)),
            '<p class="dh-note">Foreign: confirmed FPI equity figures, exchange and primary market. Domestic institutions: '
            'trades on NSE to October 2026 (the total for banks, insurers, mutual funds, pension funds and other financial '
            'institutions); from November all exchanges, provisional, once a month is collected from its first session; '
            'a month in progress on NSE alone is banks, insurers and mutual funds to the latest day published.</p>' + END]


def _first_year(f: di.Flows) -> str:
    return f"{f.since:%Y}"


def _typical_html(typical, universe: str = "750") -> str:
    """The typical stock against Nifty Total Market: the table and its sentences (S203 dash.size.7, dash.size.8)."""
    if not typical:
        return ""
    f1 = lambda v: "–" if v is None else sg(v)  # noqa: E731
    pc = lambda v: "–" if v is None else f"{_fmt.fixed(v, 0)}%"  # noqa: E731
    lines = [("Nifty Total Market", typical["market"], f1, None), (f"Equal-weighted {universe}", typical["equal_weight"], f1, None),
             ("Median stock", typical["median"], f1, None),
             ("Share beating Nifty Total Market", typical["beat_share"], pc, NARROW_BEAT_SHARE)]
    # `cut`: the line below which a row's figure is red, the line its sentences use (S264 C08-041).
    body = "".join(f'<tr><th scope="row">{e(n)}</th>' + "".join(
        f'<td class="dh-num{" dh-b dh-down" if cut is not None and v is not None and v < cut else ""}">{e(fmt(v))}</td>' for v in vals)
        + '</tr>' for n, vals, fmt, cut in lines)
    b1, ew12, mk12, med12 = (typical["beat_share"][0], typical["equal_weight"][-1], typical["market"][-1], typical["median"][-1])
    say = ""
    if b1 is not None:
        say = (f"Only {_fmt.fixed(b1, 0)}% of the {universe} beat Nifty Total Market over the past month." if b1 < NARROW_BEAT_SHARE
               else f"{_fmt.fixed(b1, 0)}% of the {universe} beat Nifty Total Market over the past month.")
    if None not in (ew12, mk12, med12) and ew12 > mk12 and med12 < 0:
        say += (f" Over 12 months the equal-weighted {universe} beat Nifty Total Market by {_fmt.fixed(ew12 - mk12, 1)} points, "
                f"but <b>the median stock fell {_fmt.fixed(abs(med12), 1)}%</b>. A few large winners lift the average.")
    return (f'<div><div class="dh-cap"><b>The typical stock against Nifty Total Market</b><span>The {e(universe)}, three ways · %</span></div>'
            '<table class="dh-tab dh-tab-s"><thead><tr><th scope="col"></th>'
            + "".join(f'<th scope="col" class="dh-num">{m}M</th>' for m in (1, 3, 6, 12))
            + f'</tr></thead><tbody>{body}</tbody></table><p class="dh-lede-s">{say}</p></div>')


def shared_line(rows: list, book_sizes: dict[str, float] | None) -> str:
    """Is the rally shared (S203 dash.size.5): the broadest and narrowest now, a tie named as a tie; the broadest a
    month ago when it differs; the book's share in the narrowest at 20% or more. `rows`: [name, 3M, 1M, now], rounded."""
    now = {r[0]: r[3] for r in rows if r[3] is not None}
    if not now:
        return ""
    top, bottom = max(now.values()), min(now.values())
    if top == bottom:
        return ""
    his = [n for n, v in now.items() if v == top]
    los = [n for n, v in now.items() if v == bottom]
    hi = (f'<b class="dh-up">{e(_names(his))} are the broadest, at {top}%</b>' if len(his) > 1
          else f'<b class="dh-up">{e(his[0])} is the broadest</b>')
    lo = (f'<b class="dh-down">{e(_names(los))} the narrowest, at {bottom}%</b>' if len(los) > 1
          else f'<b class="dh-down">{e(los[0])} the narrowest</b>')
    say = f"Now {hi} and {lo} of NSE’s size lists."
    month_ago = {r[0]: r[2] for r in rows if r[2] is not None}
    if month_ago:
        best = max(month_ago.values())
        was = [n for n, v in month_ago.items() if v == best]
        if set(was) != set(his):
            say += f" A month ago the broadest {'were' if len(was) > 1 else 'was'} {e(_names(was))}."
    if len(los) == 1:
        tier = BREADTH_TIER.get(los[0], "")
        held = (book_sizes or {}).get(tier, 0)
        if held >= 20:
            say += f" {_fmt.fixed(held, 0)}% of the book is in {e(_fmt.size(tier))}."
    return say


def _shared_parts(by_size, typical, book_sizes, universe: str = "750", month: str = "the month") -> list:
    """Is the rally shared (a chart with its readings) beside the typical stock (a table)."""
    right = _typical_html(typical, universe)
    if not by_size:
        return [right] if right else []
    rows = [[n, None if v[0] is None else round(v[0]), None if v[1] is None else round(v[1]), round(v[2])]
            for n, v in by_size if v[2] is not None]
    say = shared_line(rows, book_sizes)
    left = ['<div class="dh-cap"><b>Is the rally shared?</b><span>share above the 200D EMA, by NSE size list</span></div>',
            Chart("shared", {"rows": rows, "step": 2}, {"step": "2"})]
    # The sentence and explanation sit under the right-hand table, so neither column runs on alone (owner, 20 Nov: no extra white space).
    right_more = [f'<p class="dh-lede-s"><b>Is the rally shared?</b> {say}</p>' if say else "",
                  how("The share of each NSE size list trading above its own 200D EMA.",
                      "Above 60% the rally is broad there, below 40% narrow. The triangle marks a month ago.",
                      ["Size", "3M ago", "1M ago", "Now"], [[r[0]] + ["–" if x is None else f"{x}%" for x in r[1:]] for r in rows])]
    return [Cols(left, [right] + right_more, (1, 1))]


def size_head(rows, book_sizes: dict[str, float], gap12: dict[str, float] | None = None) -> str:
    """Section 5's h2 (S203 dash.size.1, dash.size.3, dash.size.4; owner's answers 3 and 4: "level" means 0.0, the size
    band is named as "within 2.5 points"). `rows`: (size, [size less market], [momentum less its size index]) by window."""
    win = [f"{m}M" for m in di.WINDOWS]
    on = ", ".join(win[:-1]) + f" and {win[-1]}"
    large = next((p for s, _, p in rows if s == "Large"), [None] * len(win))
    midsmall = [x for s, _, p in rows if s in ("Mid", "Small") for x in p if x is not None]
    fail_large = all(x is not None and x <= -3 for x in large)
    within = midsmall and all(abs(x) < 2.5 for x in midsmall)
    ms = book_sizes.get("Mid", 0) + book_sizes.get("Small", 0)
    head = ""
    if fail_large:
        lo, hi = _fmt.fixed(min(-x for x in large), 1), _fmt.fixed(max(-x for x in large), 1)
        gap = f"{lo} points behind the Nifty 200 on every window" if lo == hi else f"{lo} to {hi} points behind the Nifty 200 on {on}"
        head += f'<span class="dh-down">Large Cap momentum is failing</span>: the Nifty200 Momentum 30 is {gap}. '
    if within:
        head += (f'<span class="dh-up">In Mid Cap and Small Cap, momentum is within 2.5 points of its index</span> on every '
                 f'window. They hold {_fmt.fixed(ms, 0)}% of the book.')
    if head:
        return head.strip()
    # Neither finding holds: the size furthest from its index over 12M, as approved (answer 3), at 2.5 points or
    # more; the table's longest window (6M) only when no 12M figure can be read.
    if gap12:
        longest, over = list(gap12.items()), "12M"
    else:
        longest, over = [(s, p[-1]) for s, _, p in rows if p and p[-1] is not None], win[-1]
    if not longest:
        return "Momentum within each size, against its own index."
    s, gap = max(longest, key=lambda x: abs(x[1]))
    if abs(gap) < 2.5:
        return f"Momentum is within 2.5 points of its index in every size over {over}."
    return (f"{e(_fmt.size(s))} momentum is furthest from its index: {_fmt.fixed(abs(gap), 1)} points "
            f"{'ahead' if gap > 0 else 'behind'} over {over}.")


def section_size(rows, book_sizes: dict[str, float], by_size=None, typical=None, universe: str = "750",
                 month: str = "the month", gap12: dict[str, float] | None = None) -> list:
    head = size_head(rows, book_sizes, gap12)
    parents = {sz: p for sz, p, _, _ in di.SIZES}
    moms = {sz: m for sz, _, m, _ in di.SIZES}
    mom_parents = {sz: mp for sz, _, _, mp in di.SIZES}

    def cell(v):
        if v is None:
            return '<td class="dh-num dh-muted">–</td>'
        strong = abs(v) >= 3
        return f'<td class="dh-num {tone(v)}{" dh-hl" if strong else ""}">{e(sg(v))}</td>'

    body = "".join(
        f'<tr><th scope="row">{e(_fmt.size(s))}<span class="dh-sub">{e(SIZE_LABELS[parents[s]])} · '
        f'{e(SIZE_LABELS[moms[s]]) if moms[s] else "no momentum index"}'
        f'{" against the " + e(SIZE_LABELS[mom_parents[s]]) if moms[s] and mom_parents[s] != parents[s] else ""}</span></th>'
        f'<td class="dh-num{" dh-b" if book_sizes.get(s, 0) >= 20 else " dh-muted"}">{book_sizes.get(s, 0):.0f}%</td>'
        + "".join(cell(v) for v in vs) + '<td></td>' + "".join(cell(v) for v in prem) + "</tr>" for s, vs, prem in rows)
    strip = "".join(f'<i class="{size_class(k)}" style="width:{v:.0f}%">{e(_fmt.size(k)) + " " + f"{v:.0f}%" if v >= 20 else ""}</i>'
                    for k, v in book_sizes.items())
    return [(f'<div class="dh-sec">{_kicker("5", "Size, and where momentum works")}'
            f'<h2 id="s-size" class="dh-h2">{head}</h2><div class="dh-sub">The book by size, NSE index lists'
            f'{"; Nano Cap and Ultra Nano Cap are our own groups, with no NSE index" if set(book_sizes) - {"Large", "Mid", "Small", "Micro"} else ""}</div>'
            f'<div class="dh-sizebar" role="img" aria-label="The book by size">{strip}</div>'
            '<div class="dh-scroll"><table class="dh-tab"><thead><tr><th scope="col" rowspan="2">Size · its index · its momentum index</th>'
            '<th scope="col" rowspan="2" class="dh-num">Book</th><th scope="colgroup" colspan="3">Size against Nifty Total Market</th><th></th>'
            '<th scope="colgroup" colspan="3">Momentum against its size index</th></tr><tr>'
            + "".join(f'<th scope="col" class="dh-num">{m}M</th>' for m in di.WINDOWS) + '<th></th>'
            + "".join(f'<th scope="col" class="dh-num">{m}M</th>' for m in di.WINDOWS)
            + f'</tr></thead><tbody>{body}</tbody></table></div></div>')] + _shared_parts(by_size, typical, book_sizes, universe, month) + [
            '<p class="dh-note">Size lists and members are NSE’s as of today, so older readings leave out stocks that have '
            'since left them. Points, price returns. Size against Nifty Total Market. Nifty Smallcap250 Momentum Quality 100 also screens '
            'for quality; NSE has no microcap momentum index.</p>' + END]


def strong_weak_head(strong: float, weak: float, k: int) -> str:
    """Section 6's h2 (S203 dash.sec.1): the windows named; "sits" once, not twice; 0 and 1 in words."""
    if _fmt.fixed(strong, 0) == "0":
        first = "None of the book is in a sector ahead of all ranked stocks over 6M and 1M"
    else:
        first = (f'<span class="dh-up">{_fmt.fixed(strong, 0)}% of the book is in sectors ahead of all ranked stocks</span> '
                 'over 6M and 1M')
    if k == 0:
        return first + ". No sector the book holds is behind on both."
    return first + f'; <span class="dh-down">{_fmt.fixed(weak, 0)}% is in {"1 sector" if k == 1 else k} behind on both</span>.'


def book_industry(symbols: pd.Series, industry: pd.Series, tracker: pd.DataFrame | None) -> pd.Series:
    """Each holding's sector: today's ranking, then Portfolio's table (NSE's sector for a holding the ranking no longer
    lists, S198 (e) D6), then "–". Without the second step section 6 left such holdings out: on the switched preview
    11 holdings, 53.4% of the book, and the head said no sector was behind on both while three of them sat in one."""
    held = (tracker.set_index("Symbol")["Sector / Industry"] if tracker is not None and "Sector / Industry" in tracker
            else pd.Series(dtype=object))
    held = held[held.notna() & held.astype(str).str.strip().ne("–")]
    out = symbols.map(industry).astype(object)
    return out.where(out.notna(), symbols.map(held).astype(object)).fillna("–")


def section_strong_weak(weights: pd.DataFrame, sectors: pd.DataFrame) -> list:
    """The book's weight by industry status, Sectors' measures only (RRG removed, owner 21 Nov 2026)."""
    s = sectors.set_index("Industry")
    rows = []
    for _, r in weights.iterrows():
        ind = r["Industry"]
        if ind not in s.index:
            continue
        a, b = float(s.loc[ind, "rel_6m"]), float(s.loc[ind, "rel_1m"])
        rows.append((ind, int(r["Holdings"]), float(r["Weight"]), a, b, di.industry_bucket(a, b)))
    tot = {k: sum(x[2] for x in rows if x[5] == k) for k in ("strong", "turning", "weak")}
    weak_names = [x[0] for x in rows if x[5] == "weak"]
    head = strong_weak_head(tot["strong"], tot["weak"], len(weak_names))
    order = {"strong": 0, "turning": 1, "weak": 2}
    srt = sorted(rows, key=lambda x: (order[x[5]], -x[2]))
    segs = [[SHORT.get(x[0], x[0]), x[1], round(x[2], 1), round(x[3], 1), round(x[4], 1), "", x[5]] for x in srt]
    turning = [x for x in srt if x[5] == "turning"]
    desc = {
        "strong": "Ahead of all ranked stocks over 6 months and 1 month.",
        "turning": "Ahead on one window only" + (": " + ", ".join(
            f"{SHORT.get(x[0], x[0])} over {'1 month' if x[4] > 0 else '6 months'}" for x in turning) + "." if turning else "."),
        "weak": "Behind all ranked stocks over 6 months and 1 month.",
    }
    cards = []
    for k, title, cls in (("strong", "Strong", "up"), ("turning", "Turning", "turning"), ("weak", "Weak", "down")):
        items = [x for x in srt if x[5] == k]
        if not items:
            continue
        body = "".join(
            f'<div class="dh-gc-r"><div class="dh-gc-1"><span><b>{e(SHORT.get(x[0], x[0]))}</b> <span class="dh-muted">· {x[1]} '
            f'holding{"s" if x[1] > 1 else ""}</span></span><b class="dh-mono">{x[2]:.1f}%</b></div>'
            f'<div class="dh-gc-2"><span class="dh-muted">6M · 1M <span class="dh-mono {tone(x[3])}">{e(sg(x[3]))}</span> · '
            f'<span class="dh-mono {tone(x[4])}">{e(sg(x[4]))}</span></span></div>'
            + '</div>' for x in items)
        cards.append(f'<div class="dh-gcard dh-g-{cls}"><div class="dh-gc-h"><h3 class="dh-{cls}">{title}</h3>'
                     f'<b class="dh-{cls} dh-mono">{tot[k]:.1f}%</b></div><p>{e(desc[k])}</p>{body}</div>')
    return [f'<div class="dh-sec">{_kicker("6", "Where the book is strong and weak")}<h2 id="s-book" class="dh-h2">{head}</h2></div>',
            Chart("segbar", {"segs": segs, "totals": {k: round(v, 1) for k, v in tot.items()}}, {"label": "The book by sector status"}),
            how("The book’s weight in each sector, coloured by how that sector stands against all ranked stocks over 6 "
                "months and 1 month.", "Blue is ahead on both, grey ahead on one, rust behind on both. The cards give each "
                "sector’s figures.", ["Sector", "Weight", "Status"],
                [[x[0], f"{x[2]:.1f}%", x[6].capitalize()] for x in sorted(segs, key=lambda x: -x[2])]),
            f'<div class="dh-gcards">{"".join(cards)}</div>'
            '<p class="dh-note">Each sector’s stocks, equal-weighted, against all ranked stocks built the same way: 6M · 1M in '
            'points, as on Sectors.</p>' + END]


def section_glance(blocks: list[tuple[str, str, list[tuple[str, str, str]]]], breadth: dict | None = None,
                   universe: str = "750", pit: bool = True) -> list:
    cells = "".join(
        f'<div class="dh-gl"><div class="dh-gl-h"><b>{e(t)}</b><a href="{e(href)}" target="_self">{e(lbl)} →</a></div>'
        + "".join(f'<div class="dh-gl-r"><span>{e(k)}</span><span class="dh-mono {c}">{e(v)}</span></div>' for k, v, c in rows)
        + "</div>" for t, (href, lbl), rows in blocks)
    parts = ['<div class="dh-sec"><div class="dh-gl-top"><h2 id="s-glance" class="dh-h3">At a glance</h2>'
             '<span class="dh-sub">Reference figures; the full readings are a page away</span></div></div>']
    if breadth:
        ix = breadth.get("idx", "Nifty 500")
        joined = (", the Nifty 500 before its launch on 14 Oct 2021, scaled to meet it" if ix == "Nifty Total Market"
                  and breadth.get("dates") and breadth["dates"][0] < "2021-10-14" else "")
        counted = ("counted over the members of each date, leavers included." if pit else
                   "counted over today's members (this list's members of each date are not kept far enough back for this chart).")
        parts += [Chart("breadth", breadth, {"note": "The index and how many stocks carry it",
                                             "label": f"{ix} and the share of the {universe} above their 200D EMA"}),
                  how(f"Top: {ix}{joined}. Bottom: the share of the {universe} above their own 200D EMA, {counted}", "When the top line rises while the bottom one falls, fewer stocks are carrying the index.",
                      ["Date", ix, "Above 200D EMA"],
                      [[d, f"{n:,.1f}", "–" if a is None else f"{a:.0f}%"] for d, n, a in list(zip(breadth["dates"], breadth["n500"], breadth["a200"]))[::-5]])]
    return parts + [f'<div class="dh-gls">{cells}</div>']


def churn_line(buys: int, n: int, bought: list[tuple[str, int]], final: bool = False) -> str:
    """How many holdings the rebalance would change, against the months it is set beside (S203 dash.next.5;
    owner's answer 5: "A light month." kept, under 75% of the average). `bought`: (month key "2026-02", buys) for
    each rebalance after the first book."""
    verb = "change" if final else "would change"   # final: the check evening, the list is set (S284)
    first = f"No holding {'changes' if final else 'would change'}" if buys == 0 else f"{buys} of {n} holdings {verb}"
    if len(bought) >= 3:
        avg = sum(b for _, b in bought) / len(bought)
        since = pd.Period(bought[0][0], "M")
        return (("A light month. " if buys < avg * 0.75 else "")
                + f"{first}, against {_fmt.fixed(avg, 0)} in an average month since {since:%B}.")
    if bought:   # one or two rebalances are not an average (S193 B: the list's "10 in an average month" was one)
        last = pd.Period(bought[-1][0], "M")
        return f"{first}, against {bought[-1][1]} at the {last:%B} rebalance."
    return f"{first}."


def results_due_line(symbols: list[str], check, word: str = "check") -> str:
    """Results before the check, in the words the calendar can know (S203 dash.next.6). On the check evening the
    date is the fill's and `word` "fill" (S284): the check has passed."""
    if not symbols:
        return f"No holding or buy has results announced before the {check:%-d %b} {word}."
    return f"Results are due before the {check:%-d %b} {word} from {_names(symbols)}."


# ── The page ────────────────────────────────────────────────────────────────


def display_labels(rank_df: pd.DataFrame, system: str) -> pd.DataFrame:
    """rank_df for the Dashboard's labels: Industry as NSE's sector where the classification covers 90%
    of the system's stocks (S226 (A), `with_nse_sectors`), else rank_df as it is. Never changes rank_df,
    and never reaches `model_plan`: on Nano and Combined rank_df's Industry is the plan's sector cap."""
    from src.loaders.nse_classification import with_nse_sectors
    return with_nse_sectors(rank_df, system)


def first_month_of(ledger: dict, system: str) -> pd.Period:
    """The record's first month: the ledger's own inception, else its system's (S264 C08-046: the fallback was
    the 750's 2026-01 for every system; every ledger on disk carries the key, so no page moved)."""
    from src.engine.systems import inception
    return pd.Period(str(ledger.get("inception") or inception(system)), freq="M")


def page_session(adj_close: pd.DataFrame | None) -> pd.Timestamp:
    """The session the header shows, not the frame's last row (S193 E); today without prices."""
    return _fmt.session_of(adj_close) if adj_close is not None and len(adj_close) else pd.Timestamp(ist_now().date())


def foot_html(as_of: pd.Timestamp) -> str:
    """The page's last line. Owner, 20 Nov 2026: the data date only; sources are not shown on the page."""
    return f'<p class="dh-foot">{_fmt.data_to_html(as_of)}.</p>'


@dataclass
class HomePlan:
    """Everything the Dashboard draws, gathered once by `gather` without drawing (S264 C08-044, as Actions' `Plan`);
    `page_parts` lays the sections out from it and reads nothing else."""
    system: str
    uni: str                            # the system's universe in words (UNIVERSE_SHORT): "750", "Nano Cap"
    as_of: pd.Timestamp                 # the page's session, the header's
    idx_end: pd.Timestamp               # the index figures' last session: as_of, or earlier while NSE's close is late
    rules: Rules
    symbols: list                       # the book's holdings
    ledger: dict                        # the system's track record (frozen months)
    # 1. The book this month
    bm: di.BookMonth
    since: float | None                 # the record after costs, %
    since_mkt: float | None             # Nifty Total Market over the same span, from the first fill, %
    begun: pd.Timestamp                 # the record's first day
    prev: dict | None                   # the last finished month (_last_month)
    first_fill: pd.Timestamp | None     # the fill, in the system's first month only
    filled_today: pd.Timestamp | None   # this month's fill, when it is the page's session
    # 2. The next rebalance
    assess: pd.DataFrame                # each holding against the exit rules (exit_watch.assess)
    plan: object                        # src/ui/model_plan's plan, the one Actions shows: sells, buys, holds, next in line
    check: pd.Timestamp
    fill: pd.Timestamp
    n_sess: int                         # sessions to the check
    hist: dict                          # _history_inputs: breadth series, rank trails and their dates, the rank table
    industry: pd.Series                 # symbol -> the sector the page labels it with (display_labels)
    sectors: pd.DataFrame               # each sector against the market, 6M and 1M (market_questions.leaders_answer)
    bought: list                        # (month, buys) for each month's book after the first
    calendar: object                    # results_calendar.for_book: board meetings ahead, or None
    turnover: di.Turnover | None
    # 3. Is momentum working
    signals: list[dict]                 # one row per signal with its test (_signals)
    average: float | None               # the tests' average month for momentum
    lead: list                          # system_momentum.tiles: momentum's lead over 12, 6 and 3 months
    borrowed: bool                      # the tiles read another system's record (Combined keeps none)
    streak: int
    own: pd.DataFrame | None            # the system's own momentum record
    mtd: float | None                   # momentum's lead this month so far
    lead_bars: dict | None
    lag: di.MomentumLag | None
    long: di.MomentumLag | None         # the Nifty 500's record since 2010, by the same rule
    short: str | None                   # why the system's own record is too short to read, or None
    month_end: pd.Timestamp | None      # the last month-end before the page's session
    split: dict | None                  # the top fifth's 12-month lead, last month and the one before (mh.top_fifth_split)
    # 4. Money flows
    flows: di.Flows | None
    ev: di.FlowEvidence | None
    dii: tuple | None                   # domestic institutions this month (_dii_now)
    dii_later: tuple | None             # their provisional all-exchange days after NSE's own file (_dii_later)
    share: tuple[float, float] | None   # foreign flows against the universe's market value
    fpi_bars: dict | None
    compare: tuple[float, float, int] | None
    flow_record: pd.DataFrame | None    # 12-month sums since 2016 (flows_record)
    # 5. Size
    sizes: list
    book_sizes: dict[str, float]
    by_size: list | None
    typical: dict | None
    gap12: dict[str, float]
    # 6. Strong and weak
    weights: pd.DataFrame               # the book's weight and holdings by sector, today's weights
    # At a glance
    closes: dict                        # every index's closes to idx_end
    n500: pd.Series
    risk: object                        # book_risk.BookRisk
    record_risk: object                 # portfolio_report.Risk on the book's daily series, or None
    book_sessions: int
    indices_card: list                  # valuation and styles from the Indices page (_indices_glance)
    breadth: dict | None                # the index and the share above the 200D EMA (breadth_spec)


def gather(rank_df: pd.DataFrame, adj_close: pd.DataFrame, benchmark_close: pd.Series | None,
           system: str = "750", volume: pd.DataFrame | None = None, spinner=None) -> HomePlan | None:
    """Every input and figure the Dashboard draws, read into a `HomePlan`; None without a model book.
    It draws nothing: `spinner(text)` is a context manager around the two slow reads, nothing by default
    (render_home_view passes st.spinner)."""
    from src.core.config import MODEL_BOOK_CAPITAL
    from src.engine import market_questions as mq
    from src.engine.pipeline import known_fingerprint
    from src.engine.systems import inception, ledger_path
    from src.engine.track_record import load_ledger
    from src.ui.canonical_book import current_book
    from src.core.datasets import sessions_between
    from src.ui.views.actions_view import next_rebalance
    from src.ui.views.portfolio_view import build_portfolio_history
    from src.ui.sell_rules import next_check

    wait = spinner or (lambda _text: contextlib.nullcontext())
    as_of = page_session(adj_close)
    rules = rules_at(next_check(as_of))     # the rules the next check applies (S329)

    with wait("Loading the model book…"):
        book, record = current_book(adj_close, benchmark_close, system)
    symbols = [] if book is None or book.empty else book["Symbol"].tolist()
    if not symbols:
        return None
    meta = (record or {}).get("live_meta") or {}
    ledger = load_ledger(ledger_path(system), inception(system))
    history = build_portfolio_history(record, MODEL_BOOK_CAPITAL, ledger, meta)
    book_mtd = history.get("strategy_mtd")
    # Percent exactly, as `sg(fraction=True)` reads a share: 0.0185 * 100 is 1.8499999999999999 (S264 C08-017).
    book_mtd = None if book_mtd is None or not np.isfinite(book_mtd) else float(_fmt._percent(float(book_mtd), True))
    since = history.get("strategy_total_return")
    since = None if since is None or not np.isfinite(since) else float(_fmt._percent(float(since), True))

    frame = bi.read()
    closes = {k: bi.series(k, frame=frame) for k in bi.SERIES}
    closes["nifty100"] = _nse_close("nifty_100")      # Large = Nifty 100 (owner, 21 Nov 2026), from NSE's daily files
    market = closes[bi.TOTAL_MARKET]
    # The book stays on the page's session (`as_of`). When NSE's Nifty Total Market close for it is not in
    # yet, the index figures end on the index's last session (`idx_end`) and a sentence says so, as on
    # Portfolio (S193 E, owner 23 Nov 2026). An index without a close for that session reads "–" (S148).
    idx_end = min(as_of, market.index[-1]) if len(market) else as_of
    closes = {k: di.as_of(v, idx_end) for k, v in closes.items()}
    market = closes[bi.TOTAL_MARKET]
    momentum = {k: closes[k] for k in MOMENTUM_NAMES}
    first_month = first_month_of(ledger, system)
    bm = di.book_month(ledger.get("months", {}), book_mtd, market, momentum, as_of, first_month=first_month)
    inc = first_month.to_timestamp() - pd.Timedelta(days=1)
    # The market from the first fill's close, where the book starts (owner, 23 Nov 2026: "2: from the fill").
    fill0 = di.first_fill(market, first_month)
    since_mkt = di.window_return(market, fill0 if fill0 is not None else inc, as_of, as_percent=True)

    # The labels under each holding and the book by sector read NSE's sector (S226 (A)) from a copy;
    # the plan reads rank_df itself, whose Industry is the sector cap (switched with S198, January 2027).
    shown = display_labels(rank_df, system)
    a = assess(shown, symbols, rules, day=as_of)
    check, fill = next_rebalance(as_of)
    from src.ui.model_plan import model_plan
    plan = model_plan(book, record, rank_df, adj_close, benchmark_close, system, check)   # the same plan as Actions (S154)
    n_sess = sessions_between(as_of, check)

    key = known_fingerprint(adj_close)  # computed once in app.py's loader (S208)
    with wait("Reading the trails…"):
        hist = _history_inputs(key, adj_close, rank_df, tuple(symbols), system == SYSTEM_750, rules)
    # data/benchmarks.csv through its one reader, behind the pack, with its cut-off-file guard (S264 C02-001).
    from src.loaders import benchmark_store
    bench = benchmark_store.read()
    if bench.empty:
        logger.warning("Dashboard: benchmarks.csv not read (missing, empty or without usable dates)")
        bench = None
    n500 = (pd.to_numeric(bench["nifty500"], errors="coerce").dropna() if bench is not None
            else pd.Series(dtype=float))
    industry = shown.set_index("Symbol")["Industry"] if "Industry" in shown else pd.Series(dtype=str)
    # Nifty Total Market, joined to the Nifty 500 before its launch (S165), for every "against the market" reading
    # here; the signal rows and their tests keep the Nifty 500, the history they were tested on.
    mkt_line, mkt_name = mq.join_market(n500, bi.series(bi.TOTAL_MARKET))
    leaders = mq.leaders_answer(adj_close, industry, mkt_line, None, market_name=mkt_name)
    sectors = leaders.sectors if leaders is not None else pd.DataFrame(columns=["Industry", "rel_6m", "rel_1m"])

    # 2. churn and results
    from src.engine import results_calendar as rc
    books = (record or {}).get("month_books") or {}
    bought = [(k, int((b["Action"] == "Bought").sum())) for k, b in sorted(books.items())[1:]
              if hasattr(b, "columns") and "Action" in b.columns]
    bc = rc.for_book(rc.load(), symbols, list(plan.buys), pd.Timestamp(ist_now().date()), fetched=rc.fetched_on())
    turnover = di.leadership_turnover(hist.get("rank_table"))

    # 3. signals, each with its test (S150)
    # The signal tests and the flow evidence keep the Nifty 500's record since 2010, the history they were
    # tested on; the tiles, bars, streak and fall read the system's own record (S217; owner, 23 Nov 2026:
    # "Build the tiles for each system", the 750's own stocks from 2021, against its own members, B2).
    spreads = _read_csv(FILES["spreads"])
    from src.engine import system_momentum as sm
    own = sm.for_tiles(sm.read(system if system in sm.SYSTEMS else SYSTEM_750))
    mtd = _month_so_far(key, adj_close, tuple(rank_df["Symbol"].drop_duplicates()), as_of)
    lead = sm.tiles(own, mtd, f"{as_of:%B}" if closes_month(as_of) else None)   # a closed month by name (S284 (c))
    streak = di.losing_streak(own, mtd) if own is not None else 0
    short = sm.record_note(own, system)
    # Flows are read to the page's session: NSDL's file can run ahead of the prices (S193 E).
    nsdl = di.cut_at(_read_csv(FILES["nsdl"]), as_of)
    flows = di.flows_summary(nsdl, as_of)
    ev = di.flow_evidence(nsdl, spreads, bench) if flows is not None else None
    nse_dii = _read_csv(FILES["nse_dii"], dtype={"period": str})
    dii = _dii_now(nse_dii)
    tests = _load_tests()
    signals = _signals(spreads, n500, idx_end, flows, nifty500_breadth(adj_close, as_of), tests,
                       qualify_now=_qualify_today(adj_close, as_of))
    average = tests.get("average")

    # 4. flows against the 750's market value
    share = None
    if flows is not None:
        # Every ranked stock's value: NSE's file, then the > ₹2,000 Cr list's own month-end figure (S193 C).
        from src.loaders.extra_universe_loader import system_market_caps
        caps = system_market_caps(rank_df["Symbol"].drop_duplicates(), str(FILES["mcap"]))
        if len(caps):
            share = di.fpi_share_of_value(flows, float(caps.sum()) / CRORE)
    # 5. size
    sizes = di.size_table(closes, market, idx_end)
    lists = {}
    for name, files in SIZE_LISTS.items():
        syms = []
        for fn in files:
            f = _read_csv(FILES["lists"] / fn)
            if f is not None and "Symbol" in f:
                syms += f["Symbol"].astype(str).tolist()
        if syms:
            lists[name] = syms
    # The Nifty 1000's other 250 (S194 L3): shown when the system prices nearly all of them
    # (the Nifty 1000), not on a universe that holds a few (the 750 holds none).
    f1000 = _read_csv(FILES["lists"] / "ind_nifty1000_list.csv")
    if f1000 is not None and "Symbol" in f1000:
        nse = {x for v in lists.values() for x in v}
        extra = [x for x in f1000["Symbol"].astype(str) if x not in nse]
        if extra and sum(x in adj_close.columns for x in extra) >= 0.9 * len(extra):
            lists["Nano Cap"] = extra
    by_size = di.size_breadth(adj_close, lists, as_of) if lists else None
    ranked_px = adj_close[[c for c in rank_df["Symbol"] if c in adj_close.columns]]
    typical = di.typical_stock(ranked_px, market, idx_end)
    from src.engine import book_risk as br
    from src.ui.book_series import book_series
    # The book's daily value to today, the series Portfolio draws (S154): the
    # backtest replay alone ends at the last month-end and read −8.1% below the
    # peak on 19 Nov when the book was −3.1%.
    series = book_series(book, record, ledger, rank_df, adj_close, benchmark_close, MODEL_BOOK_CAPITAL)
    eq = series.equity if series is not None else None
    # Exit time on the book's value today, as the Actions basket (it used the ₹1 crore start).
    # Today's weights, Portfolio's Weight column, so "the book by size" is the same "now" as Portfolio and Actions (S154).
    w_now = (series.table.set_index("Symbol")["Weight %"] if series is not None and "Weight %" in series.table
             else book.set_index("Symbol")["Weight %"])
    # Weight % is in percent: said, not guessed from the sum, which misreads a book nearly all in cash (S264 C04-027).
    risk = br.book_risk(w_now, adj_close, mkt_line, eq, volume,
                        float(series.value) if series is not None else MODEL_BOOK_CAPITAL, percent=True)
    # Volatility and beta as Portfolio shows them: the book's daily series against Nifty Total Market,
    # the same function (S154; the card showed 16.7% and 0.77 from today's weights against the Nifty 500
    # while Portfolio showed 22.7% and 1.0 under the same label, found 21 Nov 2026).
    from src.engine import portfolio_report as pr
    record_risk = (pr.risk(eq, market) or [None])[0] if eq is not None else None
    book_sessions = 0 if eq is None else int(pd.Series(eq).dropna().shape[0])
    book_sizes = _book_sizes(risk)

    # 6, 7. industries
    # Today's weights from Portfolio's own table, so the two pages cannot differ.
    tracker = series.table if series is not None else None
    if tracker is not None and not tracker.empty and "Weight %" in tracker:
        book = book.assign(**{"Weight %": book["Symbol"].map(tracker.set_index("Symbol")["Weight %"])})
    weights = (book.assign(Industry=book_industry(book["Symbol"], industry, tracker))
               .groupby("Industry").agg(Weight=("Weight %", "sum"), Holdings=("Symbol", "count"))
               .sort_values("Weight", ascending=False).reset_index())

    # v8 chart inputs (S151)
    uni = UNIVERSE_SHORT.get(system, "750")
    prev = _last_month(ledger, market, momentum, as_of, first_month=(inc + pd.Timedelta(days=1)).to_period("M"))
    lead_bars = _lead_bars(own)
    fpi_bars = _fpi_bars(nsdl, ev, flows, nse_dii)
    compare = _flow_compare(di.cut_at(_read_csv(FILES["nse_flows"]), as_of), nsdl)
    breadth = breadth_spec(mkt_line, hist.get("above_200"), idx_end, uni)
    if breadth:
        breadth = {**breadth, "idx": mkt_name, "idxc": "--s-market" if mkt_name == mq.MARKET else "--s-n500"}

    first_fill = fill0 if fill0 is not None and first_month == as_of.to_period("M") else None
    month_fill = di.first_fill(market, as_of.to_period("M"))
    filled_today = month_fill if month_fill is not None and month_fill.normalize() == as_of.normalize() else None
    return HomePlan(
        system=system, uni=uni, as_of=as_of, idx_end=idx_end, rules=rules, symbols=symbols, ledger=ledger,
        bm=bm, since=since, since_mkt=since_mkt, begun=inc + pd.Timedelta(days=1), prev=prev, first_fill=first_fill,
        filled_today=filled_today,
        assess=a, plan=plan, check=check, fill=fill, n_sess=n_sess, hist=hist, industry=industry, sectors=sectors,
        bought=bought, calendar=bc, turnover=turnover,
        signals=signals, average=average, lead=lead, borrowed=system not in sm.SYSTEMS, streak=streak, own=own,
        mtd=mtd, lead_bars=lead_bars, lag=None if short or own is None else di.momentum_lag(own),
        long=_long_record(spreads), short=short, month_end=di.month_end_before(adj_close.index, as_of),
        split=mh.top_fifth_split(spreads),
        flows=flows, ev=ev, dii=dii, dii_later=_dii_later(dii) if flows is not None else None, share=share,
        fpi_bars=fpi_bars, compare=compare, flow_record=flows_record(nsdl, nse_dii) if flows is not None else None,
        sizes=sizes, book_sizes=book_sizes, by_size=by_size, typical=typical, gap12=di.momentum_gap(closes, idx_end, 12),
        weights=weights,
        closes=closes, n500=n500, risk=risk, record_risk=record_risk, book_sessions=book_sessions,
        indices_card=_indices_glance(idx_end), breadth=breadth)


# ── The layout: one function a section, each reading the plan alone ─────────


def _sector_states(sectors: pd.DataFrame) -> dict[str, tuple[str, str]]:
    """{sector: (word, class)} under each holding in section 2: ahead or behind the market on both 6M and 1M,
    else gaining or fading this month (di.industry_bucket)."""
    ind_state = {}
    for _, r in sectors.iterrows():
        b = di.industry_bucket(float(r["rel_6m"]), float(r["rel_1m"]))
        word = {"strong": "ahead on both", "weak": "behind on both"}.get(
            b, "gaining" if float(r["rel_1m"]) > 0 else "fading")
        ind_state[str(r["Industry"])] = (word, {"strong": "dh-up", "weak": "dh-down"}.get(b, "dh-up" if word == "gaining" else "dh-watch"))
    return ind_state


def _results_line(bc, check, word: str = "check") -> str:
    """The results due before the check (the fill on the check evening, S284), from the book's calendar; "" without one."""
    if bc is None:
        return ""
    due = bc.upcoming[pd.to_datetime(bc.upcoming["date"]) <= check] if len(bc.upcoming) else bc.upcoming
    return results_due_line(list(due["symbol"].astype(str).unique()) if len(due) else [], check, word)


def _horizon(p) -> tuple[pd.Timestamp, str]:
    """The date the page counts up to and its name: the check, or on the check evening the fill (S284)."""
    return (p.fill, "fill") if p.n_sess == 0 else (p.check, "check")


def _lead_tiles(lead: list, borrowed: bool) -> list:
    """The momentum tiles. Combined has no record of its own; the tiles read the 750's and say so (S224 (e),
    data audit 24 Nov)."""
    if not (borrowed and lead):
        return lead
    label, value, note = lead[0]
    return [(label, value, (note + "; " if note else "") + "the Nifty 750's record (Combined keeps none)"), *lead[1:]]


def home_brief(p: HomePlan) -> list:
    """Today in brief: the date, the book's month in one line, the lede and the section pills (S237 G1)."""
    return [_brief(p.bm, len(p.plan.sells), p.check, p.signals, p.average, p.typical, p.flows, f"{p.as_of:%B}", p.uni,
                   fill=p.first_fill, as_of=p.as_of, filled_today=p.filled_today,
                   checked_fill=p.fill if p.n_sess == 0 else None)]


def home_book(p: HomePlan) -> list:
    """1. The book this month, against Nifty Total Market and NSE's momentum indices."""
    return section_book(p.bm, p.since, p.since_mkt, p.as_of, p.prev, p.begun, frozen=_frozen_span(p.ledger),
                        fill=p.first_fill, late=index_late_note(p.idx_end, p.as_of))


def home_rebalance(p: HomePlan) -> list:
    """2. What happens at the next check: the holdings with least room, the buys, churn, results and turnover."""
    churn = churn_line(len(p.plan.buys), len(p.symbols), p.bought, final=p.n_sess == 0)
    return section_rebalance(p.assess, p.plan, p.hist["ranks"], _sector_states(p.sectors), p.check, p.fill, p.n_sess,
                             p.rules, len(p.symbols), churn, _results_line(p.calendar, *_horizon(p)),
                             _turnover_html(p.turnover, p.industry), p.hist.get("dates"))


def home_coming_up(p: HomePlan) -> list:
    """2, continued. The board meetings before and around the check."""
    return coming_up_parts(p.calendar, p.check, *_horizon(p))


def home_momentum(p: HomePlan) -> list:
    """3. Is momentum working: its lead, the signals and their tests, the split."""
    own_since = pd.Period(p.own["month"].iloc[0], "M").strftime("%B %Y") if p.own is not None else ""
    return section_momentum(_lead_tiles(p.lead, p.borrowed), p.streak, p.signals, p.average, p.lead_bars, p.lag, p.uni,
                            own_since, long=p.long, short=p.short,
                            # A closed month is a whole month of the streak, not "so far" (S284 (c)).
                            so_far=f"{p.as_of:%B}" if p.mtd is not None and p.mtd < 0 and not closes_month(p.as_of) else None,
                            last_month=f"{p.as_of.to_period('M') - 1:%B}", month_end=p.month_end,
                            borrowed=p.borrowed, split=p.split)


# Section 4 without NSDL's figures: S193 E rule R4's own example (owner, 23 Nov 2026), an h2 sentence and one note in
# place of the section, never a silent gap; the brief's "4 Money flows" pill still lands on it (S264 C08-045).
FLOWS_NOT_IN = ("NSDL’s file is not in.",
                "Foreign investors’ and domestic institutions’ flows, and their record over 12 months, return with it.")


def home_flows(p: HomePlan) -> list:
    """4. Money flows and their 12-month record; without NSDL's file, its heading and one note."""
    if p.flows is None:
        h2, note = FLOWS_NOT_IN
        return [f'<div class="dh-sec">{_kicker("4", "Money flows")}<h2 id="s-flow" class="dh-h2">{e(h2)}</h2>'
                f'<p class="dh-note">{e(note)}</p></div>' + END]
    return (section_flows(p.flows, p.ev, p.dii, p.share, p.fpi_bars, p.compare, p.uni, as_of=p.as_of, later=p.dii_later)
            + flows_record_parts(p.flow_record))


def home_size(p: HomePlan) -> list:
    """5. Size: each size list against the market, the book by size, breadth by size and the typical stock."""
    return section_size(p.sizes, p.book_sizes, p.by_size, p.typical, p.uni, f"{p.as_of:%B}", gap12=p.gap12)


def home_strong_weak(p: HomePlan) -> list:
    """6. Where the book is strong and weak, by sector."""
    return section_strong_weak(p.weights, p.sectors)


def home_glance(p: HomePlan) -> list:
    """At a glance: the indices, breadth, the book's risk, valuation and styles."""
    cards = _glance(p.closes, p.idx_end, p.hist, p.risk, p.n500, p.record_risk, p.book_sessions) + p.indices_card
    return section_glance(cards, p.breadth, p.uni, p.system == SYSTEM_750)


def home_foot(p: HomePlan) -> list:
    return [foot_html(p.as_of)]


# The page, top to bottom: the order an owner asks in (the module's docstring).
HOME_SECTIONS = (home_brief, home_book, home_rebalance, home_coming_up, home_momentum, home_flows, home_size,
                 home_strong_weak, home_glance, home_foot)


def page_parts(p: HomePlan) -> list:
    """The whole page from its plan, as parts for `emit`; reads and draws nothing."""
    return [part for section in HOME_SECTIONS for part in section(p)]


def render_home_view(rank_df: pd.DataFrame, adj_close: pd.DataFrame, benchmark_close: pd.Series | None,
                     system: str = "750", volume: pd.DataFrame | None = None) -> None:
    st.html(f"<style>{HOME_CSS}</style>")
    p = gather(rank_df, adj_close, benchmark_close, system, volume, spinner=st.spinner)
    if p is None:
        # The page with no data: h1, one lede, the footer (S193 E, R4); the sentence Actions and Portfolio use (R5).
        from src.ui import page_kit as kit
        kit.page_head(mw.NO_MODEL_BOOK, mw.NO_MODEL_BOOK_WHY, kicker="Dashboard")
        st.html(foot_html(page_session(adj_close)))
        return
    emit(page_parts(p))


# ── v8 chart inputs ─────────────────────────────────────────────────────────


MONTH_STEPS = (0.25, 0.5, 1.0, 2.0)
MONTH_MAX_LINES = 520 // 8     # the widest track the layout audit allows, at the 8 px pitch


def _month_scale(lo: float, hi: float) -> tuple[float, float, float]:
    """The month's line-bar scale: (lo, hi, step). The step is 0.25% (docs/PAGE_DESIGN.md 4.2) unless a row would
    then hold more than 65 lines, wider than the 520 px a bar track may take at its fixed 8 px pitch; then it takes
    the next of 0.5, 1 and 2%. Nano Cap's month in Nov 2026 was 68 lines at 0.25%, 544 px."""
    lo_s, hi_s = float(np.floor(lo)) - 0.5, float(np.ceil(hi)) + 0.5
    for step in MONTH_STEPS:
        a, b = (lo_s, hi_s) if step <= 0.5 else (float(np.floor(lo_s / step) * step), float(np.ceil(hi_s / step) * step))
        if (b - a) / step <= MONTH_MAX_LINES or step == MONTH_STEPS[-1]:
            return a, b, step
    raise AssertionError("unreachable")


def _frozen_span(ledger: dict) -> str:
    """"January to October": the frozen months a ledger holds, or "" when it holds none (the 1000, Nov 2026)."""
    months = sorted(pd.Period(k, "M") for k in (ledger or {}).get("months") or {})
    if not months:
        return ""
    if len(months) == 1:
        return f"{months[0]:%B}"
    return f"{months[0]:%B} to {months[-1]:%B}" if months[0].year == months[-1].year else f"{months[0]:%b %Y} to {months[-1]:%b %Y}"


def _last_month(ledger: dict, market: pd.Series, momentum: dict, as_of: pd.Timestamp,
                first_month: pd.Period | None = None) -> dict | None:
    """The last finished month: the market, the book (as recorded) and each momentum index.

    A system's first month is measured from its first fill, as the book is (S193 A12; the list's
    October read Nifty Total Market -1.2% from 30 Sep beside a book begun at the 1 Oct fill)."""
    p = as_of.to_period("M") - 1
    start, end = (p - 1).to_timestamp(how="end").normalize(), p.to_timestamp(how="end").normalize()
    if first_month is not None and p == first_month:
        fill = di.first_fill(market, p)
        start = fill if fill is not None else start
    rec = (ledger.get("months") or {}).get(str(p)) or {}
    book = rec.get("strategy")
    out = {"label": f"{p:%B}", "market": di.window_return(market, start, end, as_percent=True),
           "book": None if book is None else float(book) * 100,
           "momentum": {k: di.window_return(v, start, end, as_percent=True) for k, v in momentum.items()}}
    return out if out["market"] is not None else None


def _lead_bars(spreads: pd.DataFrame | None) -> dict | None:
    """Momentum's lead each completed month over the system's whole record (the 750's from December 2021):
    its top fifth less all its members, equal weight, one pair for every bar. A record, so the chart opens
    on all of it (S193 H; owner, 23 Nov 2026: its full record). The month so far was a different pair
    (Nifty500 Momentum 50 less Nifty Total Market) and is left to the table above (S193, owner 23 Nov 2026)."""
    if spreads is None or not {"month", "top", "nifty500"} <= set(spreads.columns):
        return None
    sp = spreads
    months = [pd.Period(m, "M") for m in sp["month"]]
    # To the record's own 4 dp, which only clears float noise: the chart and its table round once, half up, as
    # the tiles do (S264 C08-035: at 2 dp first, a lead of 1.245 read +1.3 here and +1.2 on a tile).
    vals = [round(float(t) - float(n), 4) for t, n in zip(sp["top"], sp["nifty500"])]
    if len(vals) < 6:
        return None
    allv = (pd.to_numeric(spreads["top"], errors="coerce") - pd.to_numeric(spreads["nifty500"], errors="coerce")).dropna()
    q1, q3 = float(allv.quantile(0.25)), float(allv.quantile(0.75))
    # The middle half of every month since the history starts: the usual range (tipsheet benchmark, 21 Nov 2026).
    band = [q1, q3, ""]
    band_note = f"shaded: the usual range since {str(spreads['month'].iloc[0])[:4]}, {sg(q1)} to {sg(q3)} pts (the middle half of all months)"
    return {"values": vals, "labels": [f"{m:%b} ’{m:%y}" for m in months], "full": [f"{m:%b %Y}" for m in months],
            "dates": [f"{m.end_time:%Y-%m-%d}" for m in months],
            "unit": "pts, momentum’s lead", "dp": 1, "lastLabel": f"{months[-1]:%b}", "lastNote": "", "xn": 6, "height": 200,
            "band": band, "band_note": band_note}


def _dii_months(nse: pd.DataFrame | None) -> dict:
    """{month: (net ₹ crore, first day, last day, sessions, selling sessions, whole)} for domestic institutions'
    trades on NSE (data/nse_dii.csv, scripts/collect_nse_dii.py; S153, 21 Nov 2026). A finished month is NSE's
    total for domestic institutions; the month in progress is banks, insurers and mutual funds, the categories
    the daily figures list, to the latest day published (whole=False)."""
    if nse is None or nse.empty or "kind" not in nse:
        return {}
    nse = nse.assign(period=nse["period"].astype(str), net=pd.to_numeric(nse["net"], errors="coerce"))
    out: dict = {}
    for _, r in nse[nse["kind"] == "month"].iterrows():
        p = pd.Period(r["period"], "M")
        out[p] = (float(r["net"]), p.start_time, p.end_time, None, None, True)
    days = nse[nse["kind"] == "day"].assign(date=lambda d: pd.to_datetime(d["period"]))
    for p, g in days.groupby(days["date"].dt.to_period("M")):
        if p in out:
            continue
        out[p] = (float(g["net"].sum()), g["date"].min(), g["date"].max(), len(g), int((g["net"] < 0).sum()), False)
    # All exchanges (NSE's provisional report, collected each evening since 6 Nov 2026) for a month it covers from
    # its first session: BSE and MSEI are about a tenth of the market and not in NSE's own files (S153, 21 Nov 2026).
    allx = _all_exchange_months()
    for p, v in allx.items():
        out[p] = v
    return out


def _dii_later(dii) -> tuple[float, list[pd.Timestamp]] | None:
    """The domestic institutions' provisional all-exchange days after NSE's own file, when the month's figure is NSE's
    own (S164); None without the month's figure."""
    if not dii:
        return None
    return _dii_provisional_after(dii[1]) if (dii[5] if len(dii) > 5 else "on NSE") == "on NSE" else None


def _dii_provisional_after(last: pd.Timestamp) -> tuple[float, list[pd.Timestamp]] | None:
    """(net ₹ crore, sessions) of domestic institutions in NSE's provisional all-exchange report after `last`, in the
    same month (data/fii_dii_flows.csv): the days NSE's own DII file has not reached yet. None when there are none."""
    f = _read_csv(FILES["nse_flows"])
    if f is None or f.empty or "category" not in f:
        return None
    x = f[f["category"].astype(str).str.upper() == "DII"].assign(date=lambda d: pd.to_datetime(d["date"]),
                                                                  net=lambda d: pd.to_numeric(d["net"], errors="coerce"))
    last = pd.Timestamp(last)
    x = x[(x["date"] > last) & (x["date"].dt.to_period("M") == last.to_period("M"))].dropna(subset=["net"])
    x = x.drop_duplicates("date", keep="last").sort_values("date")
    if x.empty:
        return None
    return float(x["net"].sum()), list(x["date"])


def _all_exchange_months() -> dict:
    """{month: (net, first, last, sessions, selling sessions, whole)} from data/fii_dii_flows.csv, for months whose
    first session is in the file and with no session missing up to the last one collected."""
    from src.loaders.nse_calendar import sessions
    f = _read_csv(FILES["nse_flows"])
    if f is None or f.empty or "category" not in f:
        return {}
    x = f[f["category"].astype(str).str.upper() == "DII"].assign(date=lambda d: pd.to_datetime(d["date"]),
                                                                  net=lambda d: pd.to_numeric(d["net"], errors="coerce"))
    out = {}
    for p, g in x.groupby(x["date"].dt.to_period("M")):
        # NSE's calendar (S264 C02-017): a Muhurat or announced weekend session is one the month must hold, as the
        # collector asks for it (collect_nse_dii.days_to_ask). Whether NSE files FII/DII for a Muhurat evening is
        # not checked; the file starts 6 Nov 2026, after the 2026 one.
        want = sessions(p.start_time, g["date"].max())
        if len(want) and set(want) <= set(g["date"]):
            whole = g["date"].max() >= sessions(p.start_time, p.end_time)[-1]
            out[p] = (float(g["net"].sum()), g["date"].min(), g["date"].max(), len(g), int((g["net"] < 0).sum()), bool(whole))
            out[p] = out[p] + ("all exchanges",)
    return out


def _dii_now(nse: pd.DataFrame | None):
    """The tile: (from, to, net, sessions, selling sessions) for the month in progress, or None."""
    months = _dii_months(nse)
    live = [(p, v) for p, v in months.items() if not v[5]]
    if not live:
        return None
    p, v = max(live)
    return v[1], v[2], v[0], v[3], v[4], (v[6] if len(v) > 6 else "on NSE")


def _fpi_bars(nsdl: pd.DataFrame | None, ev, flows, nse: pd.DataFrame | None = None) -> dict | None:
    """The last 12 months of foreign buying, ₹ crore, the heavy-buying line where tested; domestic
    institutions in the readout for the months NSE's daily file covers (owner, 20 Nov: "DII is also big now")."""
    if nsdl is None or flows is None or "equity_net" not in nsdl:
        return None
    s = pd.Series(pd.to_numeric(nsdl["equity_net"], errors="coerce").values, index=pd.to_datetime(nsdl["date"])).dropna()
    allm = s.groupby(s.index.to_period("M")).sum()
    done = allm.iloc[:-1]                       # finished months only: the month so far would pull the range
    q1, q3 = float(done.quantile(0.25)), float(done.quantile(0.75))
    mo = allm.iloc[-12:]
    out = {"values": [int(_fmt.half_up(float(v))) for v in mo.values], "labels": [f"{p:%b}" for p in mo.index],
           "full": [f"{p:%b %Y}" for p in mo.index], "dates": [f"{p.end_time:%Y-%m-%d}" for p in mo.index], "unit": "foreign", "money": True, "axisDiv": 1000,
           "valueLabels": True, "xn": 12, "height": 240, "lastNote": f", to {flows.as_of:%-d %b}",
           # Short zone words: the readout keeps one line per series at 412 px in any fallback font. "a heavy-buying
           # month" wrapped on CI's runner (no Inter), 91 of 347 px, and kept main red from #666 (S222).
           "above": "heavy buying", "between": "moderate buying", "belowZero": "net selling"}
    if ev is not None:
        out["levels"] = [round(float(ev.threshold))]
    out["band"] = [round(q1), round(q3), ""]
    out["band_note"] = (f"shaded: foreign investors' usual range since {done.index[0]:%Y}, {sg(q1 / 1000, 0)} to {sg(q3 / 1000, 0)} thousand Cr "
                        "(the middle half of all months)")
    dii = _dii_months(nse)
    if dii:   # the readout keeps one line per series on a phone (layout audit, 412 px)
        out["band_note"] += "; domestic is banks, insurers and mutual funds"
    if dii:
        out["also"] = [None if p not in dii else
                       [("domestic" + (", all exchanges" if len(dii[p]) > 6 else "") if dii[p][5]
                         else f"domestic, {dii[p][1]:%-d}–{dii[p][2]:%-d %b}"
                         + (", all exchanges" if len(dii[p]) > 6 else "")),
                        int(_fmt.half_up(float(dii[p][0])))] for p in mo.index]
    return out


def _flow_compare(nse: pd.DataFrame | None, nsdl: pd.DataFrame | None) -> tuple[float, float, int] | None:
    """(NSE provisional FPI net, NSDL net, sessions) over the sessions NSE's figures cover."""
    if nse is None or nsdl is None or "category" not in nse or "equity_net" not in nsdl:
        return None
    f = nse[nse["category"].astype(str).str.upper().str.startswith("FII")]
    if f.empty:
        return None
    dates = pd.to_datetime(f["date"])
    n = pd.Series(pd.to_numeric(nsdl["equity_net"], errors="coerce").values, index=pd.to_datetime(nsdl["date"]))
    nsdl_sum = float(n[(n.index >= dates.min()) & (n.index <= dates.max())].sum())
    return float(pd.to_numeric(f["net"], errors="coerce").sum()), nsdl_sum, int(dates.nunique())


def breadth_spec(n500: pd.Series, above_200: pd.Series | None, as_of: pd.Timestamp,
                  universe: str = "750") -> dict | None:
    """Three years of the index (Nifty Total Market, S165) and the share of the system's ranked stocks above the
    200D EMA, on the index's sessions. `universe` names them in the chart's readout (UNIVERSE_SHORT; S193 C)."""
    if n500 is None or n500.empty or above_200 is None:
        return None
    idx = n500[(n500.index > as_of - pd.DateOffset(years=3)) & (n500.index <= as_of)]
    a = above_200.reindex(idx.index, method="ffill")
    return {"dates": [f"{d:%Y-%m-%d}" for d in idx.index], "n500": [round(float(v), 1) for v in idx.values],
            "a200": [None if pd.isna(v) else round(float(v), 1) for v in a.values], "uni": universe}


def brief_signals(signals: list[dict], average, flows=None) -> str:
    """Today in brief, the signals (S203 dash.brief.3; owner's answer 2: the brief keeps the count)."""
    tested = [x for x in signals if x["test"] is not None]
    passed = [x for x in tested if x["test"]["passed"]]
    read = [x for x in passed if x["like"] is not None and average is not None]
    if not read:
        return ""
    good = [x for x in read if x["like"] >= average]
    out = (f"{len(passed)} of our tested signals {'passes' if len(passed) == 1 else 'pass'}. "
           + readings_line(len(good), len(read) - len(good)).replace(
               "to a stronger month</span>", "to a stronger month for momentum</span>"))
    if any(x["key"] == "fpi" for x in good):
        out += (" Record foreign buying is one of them." if flows is not None and flows.month_rank == 1
                else " Heavy foreign buying is one of them.")
    return out


def brief_head(bm: di.BookMonth, month: str, fill: pd.Timestamp | None = None,
               filled_today: pd.Timestamp | None = None, closed: bool = False) -> str:
    """The first screen's headline: the book's month against Nifty Total Market, in one line (S237 G1, tipsheet
    benchmark: "The Nifty 50 fell 1.1%; small caps rose 0.5%"). Colour on the figures only.

    `filled_today`: the session the month's book was bought at, when that is today. The book has no return
    yet that night, so the headline says so instead of vanishing (1 Dec 2026: the headline and its date
    line were missing on the fill day, and the Dashboard requirement check failed).

    `closed`: the data ends on the month's last session, so the month's figure is whole and its book has been sold:
    "was up 0.9% in December", not "is up 0.9% so far in December" (S284 (c))."""
    if bm.book_mtd is None and filled_today is not None:
        return f"The {e(month)} book was bought at the {filled_today:%-d %b} close; its first move is the next session’s."
    if bm.market_mtd is None or bm.book_mtd is None:
        return ""
    when = f"since the {fill:%-d %b} fill" if fill is not None else f"in {month}" if closed else f"so far in {month}"
    verb = "was" if closed and fill is None else "is"   # a closed month's book has been sold (S284 (c))
    gap = bm.book_mtd - bm.market_mtd
    book = f'<span class="{"dh-up" if bm.book_mtd >= 0 else "dh-down"}">{_fmt.moved(bm.book_mtd)}</span>'
    if _fmt.reads_zero(gap):
        return f"The book {verb} {book} {when}, level with Nifty Total Market."
    side = "ahead of" if gap > 0 else "behind"
    pts = f'<span class="{"dh-up" if gap > 0 else "dh-down"}">{_fmt.fixed(abs(gap), 1)} points {side}</span>'
    return f"The book {verb} {book} {when}, {pts} Nifty Total Market."


def brief_lede(n_sells: int, check, signals: list[dict], average, typical, universe: str,
               checked_fill: pd.Timestamp | None = None) -> str:
    """Two sentences under the headline: the signals' count (owner's answer 2, 24 Nov: the brief keeps the count),
    the sales at the check, and a narrow rally when it is one. Plain ink; colour on the counts only."""
    tested = [x for x in signals if x["test"] is not None]
    passed = [x for x in tested if x["test"]["passed"]]
    read = [x for x in passed if x["like"] is not None and average is not None]
    out = []
    if read:
        good = sum(1 for x in read if x["like"] >= average)
        bad = len(read) - good
        every = bad == 0 and good == len(passed)
        lead = ("Our <b class=\"dh-up\">1</b> tested signal points" if every and good == 1 else
                f"All <b class=\"dh-up\">{good}</b> of our tested signals point" if every
                else f"Of our {len(passed)} tested signals, <b class=\"dh-up\">{good}</b> point")
        out.append(f"{lead} to a stronger month for momentum and <b class=\"dh-down\">{'none' if bad == 0 else bad}</b> "
                   "to a weaker one.")
    second = []
    if n_sells:
        second.append(f"<b class=\"dh-down\">{n_sells}</b> holding{'s' if n_sells != 1 else ''} {sold_at(n_sells, check, checked_fill)}")
    b1 = typical["beat_share"][0] if typical else None
    if b1 is not None and b1 < NARROW_BEAT_SHARE:
        second.append(f"the rally is narrow, with only <b class=\"dh-down\">{_fmt.fixed(b1, 0)}%</b> of the {universe} "
                      "ahead of Nifty Total Market over the past month")
    if second:
        s = "; ".join(second)
        out.append(s[0].upper() + s[1:] + ".")
    return " ".join(out)


def sold_at(n_sells: int, check, checked_fill: pd.Timestamp | None = None) -> str:
    """"would be sold at the 30 Dec check" ("would": it holds only if prices hold, S193 B, S203 dash.brief.2); on
    the check evening, `checked_fill` given, the list is final: "are sold at the 31 Dec close" (S284)."""
    if checked_fill is None:
        return f"would be sold at the {check:%-d %b} check"
    return f"{'is' if n_sells == 1 else 'are'} sold at the {checked_fill:%-d %b} close"


def _brief(bm: di.BookMonth, n_sells: int, check, signals: list[dict], average, typical, flows=None,
           month: str = "the month", universe: str = "750", fill: pd.Timestamp | None = None,
           as_of: pd.Timestamp | None = None, filled_today: pd.Timestamp | None = None,
           checked_fill: pd.Timestamp | None = None) -> str:
    # The book's sentence is brief_head's; these bits are the fallback brief when it has none (S237 G1).
    bits = []
    if n_sells:
        # "would": it holds only if prices hold; the sale fills the next session (S193 B, S203 dash.brief.2).
        bits.append(f'<span class="dh-down">{n_sells} holding{"s" if n_sells != 1 else ""} '
                    f'{sold_at(n_sells, check, checked_fill)}.</span>')
    if sig := brief_signals(signals, average, flows):
        bits.append(sig)
    b1 = typical["beat_share"][0] if typical else None
    if b1 is not None and b1 < NARROW_BEAT_SHARE:
        # The 1M window (from the same date a month back), not the month so far (S193 A8).
        bits.append(f'<span class="dh-watch">The rally is narrow: only {_fmt.fixed(b1, 0)}% of the {universe} beat Nifty Total Market over the past month.</span>')
    nav = "".join(f'<a href="#{a}" class="dh-pill">{e(t)}</a>' for a, t in (
        ("s-month", "1 The book"), ("s-next", "2 Next rebalance"), ("s-mom", "3 Momentum"), ("s-flow", "4 Money flows"),
        ("s-size", "5 Size"), ("s-book", "6 Strong and weak"), ("s-glance", "At a glance")))
    # S237 G1 (owner approved 28 Nov; tipsheet benchmark): a date line, one headline, a two-sentence lede, then the section pills.
    head = brief_head(bm, month, fill, filled_today, closed=closes_month(as_of))
    if head:
        when = f"End of day, {_fmt.date(as_of)}" if as_of is not None else ""
        return ('<section class="dh-brief dh-brief2" aria-label="Today in brief">'
                + (f'<p class="dh-date">{e(when)}</p>' if when else "")
                + f'<h1 class="dh-h1 dh-head">{head}</h1>'
                f'<p class="dh-lede2">{brief_lede(n_sells, check, signals, average, typical, universe, checked_fill)}</p>'
                f'<nav class="dh-pills" aria-label="On this page">{nav}</nav></section>')
    return (f'<section class="dh-brief" aria-label="Today in brief"><p class="dh-verdict">{" ".join(bits)}</p>'
            f'<nav class="dh-pills" aria-label="On this page">{nav}</nav></section>')


def _load_tests() -> dict:
    try:
        return json.loads(Path(_pack(FILES["tests"])).read_text())
    except (OSError, ValueError) as exc:
        logger.warning("Dashboard: signal tests not read (%s: %s)", type(exc).__name__, exc)   # S264 C08-045
        return {}


def nifty500_breadth(adj_close: pd.DataFrame, as_of: pd.Timestamp) -> dict[str, pd.Series]:
    """Nifty 500 shares above the 50D and 200D EMA, each session counting that session's members:
    data/breadth_history.csv to its last date, the membership timeline after it.

    S293 (a), S289 item 22: the sessions after the file ends used to count today's members, so a stock
    that left the index in that stretch dropped out of the days it was still in it (survivorship). The
    last session reads the same members as before; `as_of` is kept for the callers, as the frame ends
    on the page's session. Without the file the whole record is read this way, and sessions before
    the timeline starts have no reading (unknown is not today's list, pit_breadth.member_mask)."""
    from src.engine import market_questions as mq
    from src.engine import pit_breadth
    from src.engine.index_universe import index_history
    h = index_history("nifty_500")
    past = pit_breadth.load("nifty500")
    since = past.index[-1] if past is not None and len(past) else None
    rows = adj_close.index if since is None else adj_close.index[adj_close.index > since]
    mask = (pit_breadth.member_mask(h, rows, adj_close.columns).reindex(adj_close.index, fill_value=False)
            if h and len(rows) else pd.DataFrame(False, index=adj_close.index, columns=adj_close.columns))
    cols = list(mask.columns[mask.any(axis=0)])
    out = {}
    for span in (50, 200):
        live = (mq._share_above_ema(adj_close[cols], span, members=mask[cols]) if cols
                else pd.Series(dtype=float))
        out[f"above_{span}"] = pit_breadth.splice(live, past, f"above_{span}")
    return out


def _since_month_end(series: pd.Series, as_of: pd.Timestamp) -> float | None:
    """Change since the last month-end before `as_of`'s month."""
    s = series.dropna()
    s = s[s.index <= as_of]
    prior = s[s.index < as_of.to_period("M").to_timestamp()]
    return None if s.empty or prior.empty else float(s.iloc[-1] - prior.iloc[-1])


@st.cache_data(show_spinner=False, ttl=3600)
def _qualify_cached(key: str, _prices: pd.DataFrame, dates: tuple) -> dict:
    from src.engine import index_universe as iu
    from src.engine.momentum_health import qualified_on
    membership = iu.index_history("nifty_500")
    if not membership:
        return {}
    cols = sorted(iu.ever_members(membership) & set(_prices.columns))
    return qualified_on(_prices[cols].astype("float64"), [pd.Timestamp(d) for d in dates], membership)


def _qualify_saved(session: pd.Timestamp, path: Path | None = None) -> dict:
    """{session: share} from data/qualified_now.json when it was read for `session`, else {}."""
    try:
        d = json.loads(Path(_pack(path or ROOT / "data" / "qualified_now.json")).read_text())
    except (OSError, ValueError):
        return {}
    if d.get("as_of") != f"{pd.Timestamp(session):%Y-%m-%d}":
        return {}
    vals = {pd.Timestamp(k): float(v) for k, v in (d.get("nifty500") or {}).items()}
    return vals if len(vals) == 3 else {}


def _qualify_today(adj_close: pd.DataFrame | None, as_of: pd.Timestamp) -> dict:
    """{session: share of the Nifty 500 passing the filters} on the rank trail's
    dates, by the monthly job's rule (`momentum_health.qualified_on`), so the
    row's "Now" is today and not the last month-end (staleness audit, 21 Nov 2026)."""
    if adj_close is None or adj_close.empty:
        return {}
    # The nightly reading first, the same on every system (S193 A6: Nano Cap's prices hold no
    # Nifty 500 stock, so its row fell back to month-ends under "Now"); live when it is older.
    saved = _qualify_saved(adj_close.loc[:as_of].index[-1] if len(adj_close.loc[:as_of]) else as_of)
    if saved:
        return saved
    try:
        from src.engine.pipeline import known_fingerprint
        px = adj_close.loc[:as_of]
        dates = tuple(str(di.on_or_before(px.index, d).date()) for d in di.trail_dates(px.index[-1]).values()
                      if di.on_or_before(px.index, d) is not None)
        # px is adj_close cut at as_of, so the whole frame's fingerprint and the cut name it (S208).
        return _qualify_cached(f"{known_fingerprint(adj_close)}_to{px.index[-1]}_{dates}", px, dates)
    except Exception:  # noqa: BLE001 -- the row falls back to month-ends, said on the page
        logger.warning("Dashboard: today's qualified share not computed", exc_info=True)   # S264 C08-045
        return {}


def _last_month_end(series: pd.Series, as_of: pd.Timestamp) -> float | None:
    """The reading on the last session of the month before `as_of`'s month."""
    s = pd.to_numeric(series, errors="coerce").dropna().sort_index()
    at = di.month_end_before(s.index, as_of)
    return None if at is None else float(s.loc[at])


def _month_end_change(series: pd.Series, as_of: pd.Timestamp, test) -> bool | None:
    """test(reading, change) on the last month-end, its change taken from the month-end before it."""
    s = pd.to_numeric(series, errors="coerce").dropna().sort_index()
    at = di.month_end_before(s.index, as_of)
    prev = None if at is None else di.month_end_before(s.index, at)
    return None if prev is None else bool(test(float(s.loc[at]), float(s.loc[at]) - float(s.loc[prev])))


def fpi_flip(mtd: float, cut: float, on: bool, as_of: pd.Timestamp, closed: bool = False) -> str:
    """The foreign-buying row's last cell: the month so far beside the cut that turns it on (S289 item 5, option B,
    by practice: a bullet graph or a KPI card shows the measure beside its target; owner, 7 Dec 2026). The cells are
    20-session totals; this is the figure that decides the state. Both sums as rule 2 writes them (`formats.crore`:
    "₹13,000 Cr", "₹1.56 lakh Cr"; PAGE_DESIGN's number sheet, owner 22 Nov 2026); when the two would read the same,
    whole crore ("₹14,560 Cr" against "₹14,580 Cr"), so an "off" row shows its figure equal to the cut only within
    half a crore of it (rule 1 allows no ₹ decimals). In the
    month the state can still change either way, so an "on" row says what turns it off, never "settled" (that
    claimed a month not yet over); `closed` (`flows_closed`) names the whole month, "Nov", not "Nov so far", and only
    then is it settled (S284 (c))."""
    figure, need = _fmt.crore(mtd), _fmt.crore(cut, plus=False)
    if _fmt.crore(abs(mtd), plus=False) == need:                     # e.g. 14,560 against 14,580
        whole = _fmt.half_up(abs(mtd))
        sign = "" if whole == 0 else _fmt.MINUS if mtd < 0 else "+"
        figure, need = f"{sign}₹{_fmt.grouped(abs(mtd))} Cr", f"₹{_fmt.grouped(abs(cut))} Cr"
    head = f"{pd.Timestamp(as_of):%b}{'' if closed else ' so far'} {figure}"
    if closed:
        return f"{head} against {need}: settled for the month"
    return f"{head}; below {need} turns it off" if on else f"{head}; {need} in the month turns it on"


def _signals(spreads, n500: pd.Series, as_of: pd.Timestamp, flows, n500_breadth: dict, tests: dict,
             qualify_now: dict | None = None) -> list[dict]:
    """One row per signal: today's reading, its state, and its test (data/signal_tests.json).

    Two signals are tested on month-end readings (the 10-month average, the share
    that qualifies). Their row shows today's reading under "Now", and keeps the
    month-end reading, which the test used, in `me_on` and the row's note; the
    sentences count both (staleness audit, 21 Nov 2026)."""
    from src.engine import market_questions as mq
    t = tests.get("tests", {})
    pct = lambda v: "–" if v is None else f"{v:.0f}%"  # noqa: E731
    gap = lambda v: sg(v, unit="%")  # noqa: E731
    out = []

    def row(key, name, sub, cells, on, flip, hist="", me_on="same"):
        test = t.get(key)
        like = like_me = None
        if test and test["passed"] and on is not None:
            like = test["on"] if on else test["off"]
        me = on if me_on == "same" else me_on
        if test and test["passed"] and me is not None:
            like_me = test["on"] if me else test["off"]
        out.append({"key": key, "name": name, "sub": sub, "cells": cells, "on": on, "test": test,
                    "like": like, "like_me": like_me, "flip": flip, "hist": hist})

    def where(series, value, unit="days"):
        """Where today's reading sits in its own history (v6, restored 20 Nov)."""
        p, since = di.percentile_of(series, value)
        if p is None:
            return ""
        yr = since[-4:] if since else ""
        return (f"Higher than {p:.0f}% of {unit} since {yr}" if p >= 50
                else f"Lower than {100 - p:.0f}% of {unit} since {yr}")

    if len(n500):
        gs = mq._ema_gap_series(n500)
        g = di.trail_of(gs, as_of)
        on = g[2] is not None and g[2] > 0
        # Every test reads month-ends (signal_tests.all_tests), so each row's month-end state is its
        # last month-end reading, never today's (S193 B4: "at the last month-end 3 and 2" was 0 and 5).
        me_g = _last_month_end(gs, as_of)
        row("trend_fast", "Nifty 500 vs its 200D EMA", "Above: on", [gap(v) for v in g], on,
            "Back below the EMA" if on else "Back above the EMA", where(gs, g[2]),
            me_on=None if me_g is None else me_g > 0)
    if flows is not None and "fpi" in t:
        fpi = t["fpi"]
        cut = fpi.get("threshold")
        on = cut is not None and flows.mtd >= cut
        # The cells are 20-session totals; the state is the month so far against the monthly cut, and the label
        # says so (S264 C08-043 (a); noted in S193 B's findings, row 18).
        row("fpi", "Heavy foreign buying", "FPI net, last 20 sessions, ₹ thousand Cr · month so far in the top quarter of months: on",
            ["–" if v is None else sg(v / 1000, 0) for v in flows.trail20], on if cut is not None else None,
            fpi_flip(flows.mtd, cut, on, flows.as_of, flows_closed(flows, as_of)) if cut else "",
            f"Highest 20-session total since {flows.since:%Y}" if flows.last20_is_record else "",
            me_on=None if cut is None or len(flows.monthly) < 2 else flows.monthly[-2][1] * 1000 >= cut)   # last whole month
    if len(n500):
        tr = [mq.ten_month_today(n500, d) for d in di.trail_dates(as_of).values()]
        on = tr[2] is not None and tr[2] > 0
        me, me_at = mq.ten_month_gap(n500, as_of), mq.last_month_end(n500, as_of)
        me_txt = "" if me is None or me_at is None else f" · the test reads month-ends: {me_at:%-d %b} {gap(me)}"
        row("trend_slow", "Nifty 500 vs its 10-month average", "Today's close against ten monthly closes · above: on"
            + me_txt, [gap(v) for v in tr],
            None if tr[2] is None else on, "A month-end below the average" if on else "A month-end above the average",
            where(mq._ten_month_series(n500), tr[2], "month-ends"), me_on=None if me is None else me > 0)
    if spreads is not None and "qualified" in spreads:
        q = pd.Series(pd.to_numeric(spreads["qualified"], errors="coerce").values * 100,
                      index=pd.to_datetime(spreads["date"])).dropna()
        cut = sgt.qualify_cut(q)   # the month-ends the test read, before today's reading joins the history
        try:
            latest = json.loads(Path(_pack(FILES["latest_q"])).read_text())
            q.loc[pd.Timestamp(latest["date"])] = float(latest["qualified"]) * 100
        except (OSError, ValueError, KeyError, TypeError):
            pass
        q = q.sort_index()
        me_tr = di.month_end_trail(q, as_of)
        me_on = None if me_tr[2] is None else me_tr[2] <= cut
        live = [v * 100 for _, v in sorted((qualify_now or {}).items())]
        # Without today's reading the row keeps the month-ends under 3M and 1M ago and reads "–" under Now:
        # the last month-end is not today (S193 E; the list showed 30 Oct's 17% under "Now").
        tr = live if len(live) == 3 else [me_tr[0], me_tr[1], None]
        me_at = q.index[q.index <= as_of][-1] if len(q.index[q.index <= as_of]) else None
        note = ("" if me_at is None or me_tr[2] is None else
                f" · the test reads month-ends: {me_at:%-d %b} {me_tr[2]:.0f}%")
        on = tr[2] is not None and tr[2] <= cut
        # Without today's share, the "–" under Now is the column's footnote, not the row's (S203 dash.mom.11, R1).
        row("qualify", "Stocks that qualify", f"Nifty 500 above 50D EMA, near the high · {cut:.0f}% or fewer: on" + note,
            [pct(v) for v in tr], None if tr[2] is None else on,
            f"Above {cut:.0f}% at the next month-end" if on else f"{cut:.0f}% or fewer at a month-end",
            where(q, tr[2], "month-ends"), me_on=me_on)
        out[-1]["now_note"] = len(live) != 3
    a200, a50 = n500_breadth.get("above_200"), n500_breadth.get("above_50")
    if a200 is not None and len(a200.dropna()):
        tr = di.trail_of(a200, as_of)
        thin = sgt.THIN_SHARE
        on = tr[2] is not None and tr[2] <= thin
        me_b = _last_month_end(a200, as_of)
        row("breadth_thin", "Breadth thin", f"Nifty 500 above the 200D EMA · {thin}% or fewer: on", [pct(v) for v in tr],
            None if tr[2] is None else on, f"Above {thin}%" if on else f"Back to {thin}% or below", where(a200, tr[2]),
            me_on=None if me_b is None else me_b <= thin)
    if a50 is not None and len(a50.dropna()):
        tr = di.trail_of(a50, as_of)
        jump = _since_month_end(a50, as_of)
        row("participation_jump", "Participation jump", f"Nifty 500 above the 50D EMA · up {sgt.JUMP_PTS}+ pts in a month: on",
            [pct(v) for v in tr], None if jump is None else jump >= sgt.JUMP_PTS, "A month without a jump", where(a50, tr[2]),
            me_on=_month_end_change(a50, as_of, lambda v, ch: ch >= sgt.JUMP_PTS))
    if len(n500):
        fh = mq._from_high_series(n500)
        tr = di.trail_of(fh, as_of)
        up = _since_month_end(fh, as_of)
        jmp, near = sgt.REBOUND_JUMP_PTS, sgt.REBOUND_WITHIN_PCT
        on = None if up is None or tr[2] is None else (up >= jmp and tr[2] >= -near)
        row("rebound", "Sharp rebound", f"Nifty 500 from its 52W high · within {near}% after a {jmp}-pt jump: on",
            [gap(v) for v in tr], on, "", where(fh, tr[2]),
            me_on=_month_end_change(fh, as_of, lambda v, ch: ch >= jmp and v >= -near))
    return out


BREADTH_TIER = {"Nifty 100": "Large", "Nifty Midcap 150": "Mid", "Nifty Smallcap 250": "Small", "Nifty Microcap 250": "Micro",
                "Nano Cap": "Nano Cap"}
TIER_SIZE = {"Nifty 100": "Large", "Midcap 150": "Mid", "Smallcap 250": "Small", "Microcap 250": "Micro",
             "Nano Cap": "Nano Cap", "Ultra Nano Cap": "Ultra Nano Cap", "Outside": "Outside"}


def size_class(k: str) -> str:
    """The CSS class of a size segment: dh-sz-large ... dh-sz-ultra-nano-cap."""
    return "dh-sz-" + k.lower().replace(" ", "-")


def _book_sizes(risk) -> dict[str, float]:
    """The book's weight by size list, percent (book_risk's tiers are shares). The four NSE
    lists always; Nano Cap (the Nifty 1000's other 250) and Ultra Nano Cap (outside the 1000)
    only when the book holds them, so the bar adds up to the invested
    share (S194 L3, 23 Nov 2026: a Nifty 1000 book's 250 were dropped from the bar)."""
    m = {"Large": 0.0, "Mid": 0.0, "Small": 0.0, "Micro": 0.0}
    for tier, share in (getattr(risk, "tiers", None) or {}).items():
        if tier in TIER_SIZE and float(share) > 0:
            m[TIER_SIZE[tier]] = m.get(TIER_SIZE[tier], 0.0) + float(share) * 100
    return m


def indices_glance_rows(f) -> list[tuple[str, str, str]]:
    """The Indices page in three lines (S170, requirement 17): the Nifty 500's P/E percentile now with 1M and 3M,
    and the styles leading and trailing their parents over 12 months."""
    from src.engine import indices_page as ip
    rows = []
    v = next((x for x in ip.valuation(f, ("nifty_500",))), None)
    if v is not None:
        rows.append(("Nifty 500 P/E, percentile since 2021",
                     f"{_fmt.ordinal(v.pct_now)} · 1M {_fmt.ordinal(v.pct_1m)} · 3M {_fmt.ordinal(v.pct_3m)}", ""))
    st_ = sorted((s for s in ip.styles(f) if s.lead_now is not None), key=lambda s: -s.lead_now)
    if st_:
        for word, x in (("Leading", st_[0]), ("Trailing", st_[-1])):
            rows.append((f"{word} style: {x.style.lower()}, {x.name.replace('NIFTY', 'Nifty')}",
                         f"{sg(x.lead_now)} pts, 12M", tone(x.lead_now)))
    return rows


def _nse_close(key: str) -> pd.Series:
    """One index's close from the app's copy of NSE's daily index files; empty if absent."""
    try:
        from src.ui import indices_data
        f = indices_data.frames()
        return f.close[key].dropna() if f is not None and key in f.close else pd.Series(dtype=float)
    except Exception:  # noqa: BLE001 -- a missing copy reads "–", it does not stop the Dashboard
        logger.warning("Dashboard: NSE index close %s not read", key, exc_info=True)   # S264 C08-045
        return pd.Series(dtype=float)


def _indices_glance(as_of: pd.Timestamp) -> list:
    """Read on the Dashboard's own session (`as_of`), not the index store's last day."""
    try:
        from src.ui import indices_data
        f = indices_data.frames()
        f = None if f is None else f.until(as_of)
        rows = [] if f is None or f.close.empty else indices_glance_rows(f)
    except Exception:  # noqa: BLE001 -- the Dashboard draws without this card rather than fail
        logger.warning("Dashboard: valuation and styles card not built", exc_info=True)   # S264 C08-045
        rows, f = [], None
    return [(f"Valuation and styles, {f.as_of:%-d %b}", (page_href("indices"), "Indices"), rows)] if rows else []


def _glance(closes, as_of, hist, risk, n500, record_risk=None, book_sessions: int = 0) -> list:
    def day(key):
        s = closes[key].dropna()
        s = s[s.index <= as_of]
        return None if len(s) < 2 else (float(s.iloc[-1]) / float(s.iloc[-2]) - 1) * 100

    idx = [(SIZE_LABELS.get(k, "Nifty Total Market" if k == bi.TOTAL_MARKET else "Nifty 50"), day(k))
           for k in (bi.TOTAL_MARKET, "nifty50", "midcap150", "smallcap250", "microcap250")]
    a50, a200 = hist["above_50"], hist["above_200"]
    t50, t200 = di.trail_of(a50, as_of), di.trail_of(a200, as_of)
    # `trail_of` gives None for a date with no reading (a young universe, a short frame): "–", not a TypeError that
    # took the Dashboard down at its last card; half up as everywhere else (glossary 12; S264 C08-048).
    share = lambda v: _fmt.DASH if _fmt._finite(v) is None else f"{_fmt.fixed(v, 0)}%"   # noqa: E731
    rows_b = [("Above their 200D EMA", f"{share(t200[2])} ({share(t200[1])} a month ago)", ""),
              ("Above their 50D EMA", f"{share(t50[2])} ({share(t50[1])} a month ago)", "")]
    rr = record_risk
    # Portfolio's figures in Portfolio's form: beta to two places, as its risk tables (S264 C08-047), half up.
    rows_r = [(f"Beta, {rr.label[0].lower()}{rr.label[1:]}" if rr else "Beta", _fmt.fixed(rr.beta, BETA_PLACES) if rr else "–", ""),
              ("Volatility, a year", f"{_fmt.fixed(rr.vol, 1)}% vs {_fmt.fixed(rr.market_vol, 1)}%" if rr else "–",
               "dh-watch" if rr and rr.vol > rr.market_vol else "")]
    if rr is None:   # the reason beside the "–" (S193 E, R1)
        from src.engine.portfolio_report import RISK_MIN_SESSIONS
        rows_r.append((mw.column_note("Beta and volatility", mw.book_too_short(RISK_MIN_SESSIONS, book_sessions)), "", "dh-muted"))
    if risk.exit_days is not None and len(risk.exit_days):
        rows_r.append((f"Slowest exit, {risk.exit_days.index[0]}", f"{float(risk.exit_days.iloc[0]):.2f} days",
                       "dh-up" if float(risk.exit_days.iloc[0]) < 1 else "dh-watch"))
    if risk.drawdown is not None:
        rows_r.append(("Below its peak", sg(risk.drawdown, unit="%", fraction=True), ""))
    return [
        (f"Indices, {as_of:%-d %b}", (page_href("indices"), "Indices"), [(n, sg(v, unit="%"), tone(v)) for n, v in idx]),
        ("Breadth, ranked stocks", (page_href("market"), "Market"), rows_b),
        ("The book’s risk", (page_href("portfolio"), "Portfolio"), rows_r),
    ]


HOME_CSS = """
.dh{font-family:var(--font-ui);color:var(--c-ink);line-height:1.5}
.dh-brief{padding:20px 0 18px;border-bottom:1px solid var(--c-rule)}
.dh-brief2{padding:28px 0 20px}.dh-date{margin:0 0 10px;color:var(--c-muted);font-size:var(--fs-13)}.dh .dh-brief2 .dh-head{margin:0 0 16px!important;max-width:900px}.dh-lede2{margin:0 0 var(--sp-3);font-size:var(--fs-17);line-height:1.55;max-width:720px;color:var(--c-text_2)}.dh-lede2 b{font-weight:600}@media (max-width:600px){.dh .dh-brief2 .dh-head{font-size:var(--fs-30)!important;line-height:1.15!important}.dh-lede2{font-size:var(--fs-15)}.dh-brief2 .dh-pills{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px}.dh-brief2 .dh-pill{flex:0 0 auto}}
.dh-verdict{margin:0 0 var(--sp-3);font-family:var(--font-serif);font-size:var(--fs-24);line-height:1.35;max-width:980px}
.dh-pills{display:flex;flex-wrap:wrap;gap:6px 8px}
.dh-pill{font-size:var(--fs-13);text-decoration:none;color:var(--c-ink);border:1px solid var(--c-rule);border-radius:999px;padding:6px 12px;min-height:32px;display:inline-flex;align-items:center}
.dh-sec{padding:var(--sp-6) 0 0;display:flex;flex-direction:column;gap:var(--sp-5)}
.dh-sec-cont{padding-top:8px}
.dh-end{border-bottom:1px solid var(--c-rule);padding-bottom:8px}
.dh-kick{margin:0;font-size:var(--fs-12);font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--c-muted)}
.dh .dh-h1{margin:0!important;padding:0!important;font-family:var(--font-serif)!important;font-weight:400!important;font-size:var(--fs-44)!important;line-height:1.08!important;letter-spacing:-.5px!important;max-width:940px}
.dh .dh-h2{margin:0!important;padding:0!important;font-family:var(--font-serif)!important;font-weight:400!important;font-size:var(--fs-30)!important;line-height:1.15!important;letter-spacing:0!important;max-width:960px}
.dh .dh-h3{margin:0!important;padding:0!important;font-size:var(--fs-15)!important;font-weight:700!important}
.dh-lede{margin:0;font-size:var(--fs-17);color:var(--c-text_2);max-width:80ch}
.dh-note{margin:0;font-size:var(--fs-13);color:var(--c-muted);max-width:80ch}
.dh-band-note{margin-bottom:var(--sp-3)}
@media (min-width:901px){.dh-note.dh-note-long{max-width:none;columns:2 380px;column-gap:40px}}
.dh-foot{margin:var(--sp-5) 0 0;font-size:var(--fs-12);color:var(--c-muted)}
.dh-sub{display:block;font-size:var(--fs-12);color:var(--c-muted);font-weight:400}
.dh-mono{font-family:var(--font-mono)}
.dh-b{font-weight:700}
.dh-up{color:var(--c-up)}.dh-down{color:var(--c-down)}.dh-watch{color:var(--c-caution)}.dh-turning{color:var(--c-muted)}.dh-muted{color:var(--c-muted)}
.dh h3.dh-up{color:var(--c-up)!important}.dh h3.dh-down{color:var(--c-down)!important}.dh h3.dh-watch{color:var(--c-caution)!important}.dh h3.dh-turning{color:var(--c-muted)!important}
.dh-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:1px;background:var(--c-rule_soft);border:1px solid var(--c-rule_soft)}
.dh-kpi{background:var(--c-white);padding:14px 16px;display:flex;flex-direction:column;gap:2px}
.dh-k-l{font-size:var(--fs-12);color:var(--c-muted)}
.dh-k-v{font-family:var(--font-serif)!important;font-size:var(--fs-30);font-weight:400;font-variant-numeric:tabular-nums;letter-spacing:-.01em;line-height:1.15}
.dh-k-s{font-size:var(--fs-12);font-weight:600}
.dh-k-sub{font-size:var(--fs-12);color:var(--c-muted)}
.dh-cap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;font-size:var(--fs-13);color:var(--c-muted)}
.dh-cap b{color:var(--c-ink)}
.dh-f-pos{background:var(--c-up)}.dh-f-neg{background:var(--c-down)}
.dh-cols{display:flex;flex-wrap:wrap;gap:var(--sp-5)}
.dh-col2{flex:2 1 460px;min-width:0}.dh-col1{flex:1 1 280px;min-width:0;display:flex;flex-direction:column;gap:var(--sp-4)}
.dh-hold{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1.5fr) 84px 56px 56px 92px 84px;gap:12px;align-items:center;padding:9px 0;border-bottom:1px solid var(--c-rule_soft);font-size:var(--fs-13)}
.dh-hold-h{font-size:var(--fs-12);color:var(--c-muted);border-bottom:1px solid var(--c-ink);padding:0 0 6px}
.dh-sym{color:var(--c-ink);text-decoration:none}
.dh-rk{font-size:var(--fs-13)}
.dh-hold .dh-badge{justify-self:end}
.dh-badge{font-size:var(--fs-12);font-weight:600;border:1px solid currentColor;border-radius:4px;padding:3px 8px;text-align:center;white-space:nowrap}
.dh-lab{font-size:var(--fs-12);color:var(--c-muted);padding-bottom:6px;border-bottom:1px solid var(--c-ink)}
.dh-chips{display:flex;flex-wrap:wrap;gap:8px}
.dh-chip{font-family:var(--font-mono);font-weight:600;font-size:var(--fs-13);color:var(--c-up);background:var(--c-up_tint);border-radius:4px;padding:4px 9px}
.dh-cal{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px 24px;margin-top:8px}
.dh-cal ul{list-style:none;margin:4px 0 0;padding:0;font-size:var(--fs-13)}.dh-cal li{padding:2px 0}
.dh-cal-check{color:var(--c-muted)}
.dh-callout{background:var(--c-fill_soft);border-radius:4px;padding:12px 14px;font-size:var(--fs-13)}
.dh-link{font-size:var(--fs-13);font-weight:600;color:var(--c-ink);min-height:44px;display:flex;align-items:center}
.dh-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1px;background:var(--c-rule_soft);border:1px solid var(--c-rule_soft)}
.dh-tile{background:var(--c-white);padding:14px 16px;display:flex;flex-direction:column;gap:6px}
.dh-big{font-family:var(--font-serif);font-size:var(--fs-30);font-weight:400;line-height:1.1;font-variant-numeric:tabular-nums}
.dh-dbar{height:6px;background:var(--c-fill_soft);display:grid;grid-template-columns:1fr 1fr}
.dh-dbar span{display:flex}.dh-dbar span:first-child{justify-content:flex-end}.dh-dbar span:last-child{border-left:1px solid var(--c-ink)}
.dh-dbar i{display:block;height:6px}
.dh-scroll{overflow-x:auto}
@media (max-width:640px){.dh-k-v,.dh-big{font-size:var(--fs-24);white-space:nowrap}.dh-kpis{grid-template-columns:1fr 1fr}.dh-kpis>:last-child:nth-child(odd){grid-column:1/-1}}
.dh-tab{width:100%;min-width:900px;border-collapse:collapse;font-size:var(--fs-13)}
.dh-tab th,.dh-tab td{text-align:left;padding:9px 12px 9px 0;border-bottom:1px solid var(--c-rule_soft);vertical-align:top}
.dh-tab thead th{font-size:var(--fs-12);color:var(--c-muted);font-weight:500;border-bottom:1px solid var(--c-ink)}
.dh-tab tbody th{font-weight:600}
.dh-grp-row th{padding-top:16px!important;font-size:var(--fs-13);border-bottom:1px solid var(--c-ink)!important}
.dh-num{text-align:right!important;font-family:var(--font-mono);white-space:nowrap;font-variant-numeric:tabular-nums}
.dh-side{display:block;font-size:var(--fs-12);font-weight:700}
.dh-tab thead th.dh-num,.dh-hold-h .dh-num{font-family:var(--font-ui);font-weight:500}
.dh-hl{font-weight:600}
.dh-trail{display:block}
.dh-hist{font-size:var(--fs-12);color:var(--c-muted);min-width:240px}
.dh-tab.dh-tab-sig{min-width:1080px}
.dh-how{display:flex;flex-wrap:wrap;gap:4px 24px;font-size:var(--fs-13)}

.dh-how details{flex:1 1 280px}.dh-how details[open]:last-child{flex-basis:100%}
.dh-how summary{cursor:pointer;font-weight:600;min-height:32px;display:flex;align-items:center;gap:6px;list-style:none;color:var(--c-ink)}
.dh-how summary::-webkit-details-marker{display:none}
.dh-how summary::before{content:"+";font-family:var(--font-mono);color:var(--c-muted);width:12px}
.dh-how details[open] summary::before{content:"−"}
.dh-how-b{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:8px 24px;color:var(--c-text_2);max-width:1000px}
/* What it is and how to read it: in plain sight on a wide screen, folded on a phone (tipsheet benchmark, 21 Nov 2026). */
.dh-how-wide{display:none}@media (min-width:901px){.dh-how-wide{display:grid;flex-basis:100%;margin-bottom:4px}.dh-how-narrow{display:none}}
.dh-how-b p{margin:0}.dh-how-b b{display:block;color:var(--c-ink)}
.dh-how-t{max-height:280px;overflow:auto;border:1px solid var(--c-rule_soft);border-radius:var(--r-sm)}
.dh-how-t .dh-tab td:not(:first-child),.dh-how-t .dh-tab th:not(:first-child){text-align:right;font-family:var(--font-mono)}
.dh-gcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:var(--sp-5);align-items:start}
.dh-gcard{border:1px solid var(--c-rule_soft);border-top:3px solid var(--c-rule);border-radius:var(--r-sm);padding:14px 16px;display:flex;flex-direction:column;gap:4px;min-width:0}
.dh-g-up{border-top-color:var(--c-up)}.dh-g-turning{border-top-color:var(--c-mid)}.dh-g-down{border-top-color:var(--c-down)}
.dh-gc-h{display:flex;justify-content:space-between;align-items:baseline}
.dh .dh-gc-h h3{margin:0!important;padding:0!important;font-family:var(--font-ui)!important;font-size:var(--fs-17)!important}
.dh-gc-h b{font-size:var(--fs-24)}
.dh-gcard>p{margin:0 0 var(--sp-1);font-size:var(--fs-13);color:var(--c-muted)}
.dh-gc-r{border-top:1px solid var(--c-rule_soft);padding:9px 0;display:flex;flex-direction:column;gap:3px;font-size:var(--fs-13)}
.dh-gc-1,.dh-gc-2{display:flex;justify-content:space-between;gap:10px;align-items:baseline}
.dh-tab.dh-tab-s{min-width:0}
.dh-tab-s th,.dh-tab-s td{padding:6px 10px 6px 0}
.dh-tr-g{padding-top:12px!important;font-weight:500!important}
.dh-faint{opacity:.72}
.dh-w-bar{width:170px}
.dh-pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:var(--sp-6)}
.dh-lede-s{margin:var(--sp-2) 0 0;font-size:var(--fs-13)}
.dh-ev{font-size:var(--fs-12);font-weight:600;border-radius:4px;padding:2px 7px;white-space:nowrap;display:inline-block}
.dh-ev-t{color:var(--c-up);background:var(--c-up_tint)}.dh-ev-c{color:var(--c-muted);background:var(--c-fill_soft)}
/* S236 F17 (site audit, 28 Nov): at 390 px the badge and the signals table dragged the page sideways. */
@media (max-width:600px){.dh-ev{white-space:normal}.dh-tab-sig th:first-child,.dh-tab-sig td:first-child,.dh-tab-sig th[scope=row]{position:sticky;left:0;z-index:1;background:var(--c-white);min-width:140px;max-width:160px}}
.dh-ev-box{border-left:3px solid var(--c-rule);padding:2px 0 2px 12px;font-size:var(--fs-13)}
.dh-ev-up{border-left-color:var(--c-up)}
.dh-sizebar{display:flex;height:26px;border-radius:3px;overflow:hidden;font-size:var(--fs-12);font-weight:600}
.dh-sizebar i{display:flex;align-items:center;padding-left:8px;font-style:normal;white-space:nowrap;overflow:hidden}
.dh-sz-large{background:var(--c-size_1);color:var(--c-white)}.dh-sz-mid{background:var(--c-size_2);color:var(--c-white)}.dh-sz-small{background:var(--c-size_3);color:var(--c-white)}.dh-sz-micro{background:var(--c-size_4);color:var(--c-ink)}.dh-sz-nano-cap{background:var(--c-size_5);color:var(--c-ink)}.dh-sz-ultra-nano-cap,.dh-sz-outside,.dh-sz-other{background:var(--c-size_6);color:var(--c-ink)}
.dh-gl-top{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
.dh-gls{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1px;background:var(--c-rule_soft);border:1px solid var(--c-rule_soft)}
.dh-gl{background:var(--c-white);padding:14px 16px}
.dh-gl-h{display:flex;justify-content:space-between;align-items:baseline;gap:8px;margin-bottom:4px;font-size:var(--fs-13)}
.dh-gl-h a{font-size:var(--fs-12);font-weight:600;color:var(--c-ink)}
.dh-gl-r{display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-top:1px solid var(--c-fill_soft);font-size:var(--fs-13)}
@media (max-width:640px){.dh .dh-h1{font-size:var(--fs-36)!important}.dh .dh-h2{font-size:var(--fs-24)!important}.dh-hold{grid-template-columns:minmax(0,1fr) 52px 52px 52px;row-gap:4px}.dh-hold>div:nth-child(2){grid-column:1/-1;grid-row:2}.dh-hold-h{display:none}.dh-hold .dh-badge{grid-column:1/-1;justify-self:start}}
"""
