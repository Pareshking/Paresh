"""Portfolio, rebuilt from the approved mock-up v3 (owner, 20 Nov 2026: "Approved,
add the uninvested line and build it"; S151, requirements docs/PORTFOLIO_REQUIREMENTS.md).

Holdings first, as a broker shows a portfolio; plain section names; then
industry and size (now, against the 750, and at every rebalance), returns by
period, equity, drawdown and risk, calendar returns that last for years, day by
day against the market, trades with one hidden history, and the three systems
over the same window.

Figures come from src/ui/book_series.py (the book's daily value, the series every
page reads), src/engine/portfolio_report.py (periods, drawdown, risk, calendar),
src/engine/book_exposure.py (industry and size kept at each rebalance) and
dashboard_insights.rank_trails (the rank trail the Dashboard shows). This module
gathers and formats.
"""
from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from src.engine import backtest_page as bp
from src.engine import book_exposure as bx
from src.engine import dashboard_insights as di
from src.engine import portfolio_report as pr
from src.engine import rebalance_calendar as rc
from src.loaders import benchmark_indices as bi
from src.loaders.app_pack import resolve as _pack
from src.ui import formats as _fmt
from src.ui.formats import tone
from src.ui import missing_words as mw
from src.ui.export import csv_bytes
from src.ui.sell_rules import exit_config, exit_ema
from src.ui.views.dashboard_home_view import (
    BETA_PLACES,
    END,
    HOME_CSS,
    SHORT,
    Chart,
    emit,
    how,
    html_of,
    index_late_note,
    sg,
    size_class,
)

e = html.escape
ROOT = Path(__file__).resolve().parents[3]
SIZE_INDEX = {"Large": "nifty50", "Mid": "midcap150", "Small": "smallcap250", "Micro": "microcap250"}
YTD_ROWS = (("microcap250", "Nifty Microcap 250"), ("mix", "Mix in the book’s size split"), ("smallcap250", "Nifty Smallcap 250"),
            ("nifty500_mom50", "Nifty500 Momentum 50"), ("midcap150", "Nifty Midcap 150"),
            (bi.TOTAL_MARKET, "Nifty Total Market"), ("nifty50", "Nifty 50"))
EXIT_NAMES = (("Trend Breakdown", "Trend breakdown", "closed below its {ema}"),
              ("Rank Dropped", "Rank dropped", "fell out of the top {cut}"),
              ("52W", "Off its high", "more than {hc}% below the 52-week high"))
# The ranges Portfolio's dated bar charts open on (S193 H, docs/PAGE_DESIGN.md 4.1). The months are the book's
# record, all of them. The days are a stated exception: the last 20 sessions, the window the "Last 20 sessions"
# tile counts; a year of daily bars would be too thin to read, and the Since tile and the ₹100 chart carry the record.
MONTH_RANGE = {"default": "all", "why": "record"}
DAY_RANGE = {"default": "all", "why": "fixed",
             "note": "the last 20 sessions, the window the Last 20 sessions tile counts; the record is in the Since tile and the ₹100 chart"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def short(name: str) -> str:
    return SHORT.get(name, name)


def dshort(t, near=None) -> str:
    """"5 Mar"; "5 Mar ’26" when `near`, the page's own session, is in another year. A record's date (a peak, a low, a
    trade) can be a year old and reads as this year's without it (S311: every one of them from 1 Jan 2027)."""
    t = pd.Timestamp(t)
    year = "" if near is None or t.year == pd.Timestamp(near).year else f" ’{t:%y}"
    return f"{t.day} {MON[t.month - 1]}{year}"


def dspan(a, b, near=None) -> str:
    """"5 Mar → 2 Apr ’26": the year once when both dates are in the same other year."""
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    return f"{dshort(a, None if a.year == b.year else near)} → {dshort(b, near)}"


def pf_kpis(cells, cls: str = "") -> str:
    """(label, value, value tone, status, status tone, sub)."""
    out = "".join(f'<div class="dh-kpi"><span class="dh-k-l">{e(a)}</span><span class="dh-k-v {vt}">{e(v)}</span>'
                  f'<span class="dh-k-s {stt}">{e(s)}</span><span class="dh-k-sub">{e(sub)}</span></div>'
                  for a, v, vt, s, stt, sub in cells)
    return f'<div class="dh-kpis pf-kpis {cls}">{out}</div>'


def pf_head(anchor: str, title: str, sub: str) -> str:
    return (f'<div class="pf-shead" id="{anchor}"><h2 class="pf-h2">{e(title)}</h2>'
            f'<span class="pf-sc">{e(sub)}</span></div>')


def pf_sec(parts: list) -> list:
    return ['<section class="dh-sec pf-sec">'] + parts + ["</section>", END]


# ── Inputs ──────────────────────────────────────────────────────────────────


@dataclass
class Page:
    as_of: pd.Timestamp
    capital: float
    value: float
    holdings: float
    equity: pd.Series
    market: pd.Series
    mom: pd.Series
    table: pd.DataFrame
    history: dict
    meta: dict
    record: dict
    ledger: dict
    rank_df: pd.DataFrame
    prices: pd.DataFrame
    cfg: dict
    trails: dict
    industry_state: dict
    sizes: dict
    exposure: pd.DataFrame
    market_weights: dict
    indices: dict
    systems: list = field(default_factory=list)
    correlation: float | None = None
    system: str = "750"
    corr_matrix: pd.DataFrame | None = None
    marks: pd.DataFrame | None = None     # prices plus a held name today's list lacks (book_series.held_prices)


def gather(series, record: dict, ledger: dict, rank_df: pd.DataFrame, system: str, benchmark_close) -> Page:
    from src.engine import market_questions as mq
    from src.engine.model_record import record_cap
    from src.ui.sell_rules import config_at_next_check
    from src.ui.views.qualified_view import correlation

    meta = (record or {}).get("live_meta") or {}
    as_of = series.as_of or pd.Timestamp(series.equity.index[-1])
    frame = bi.read()
    idx = {k: bi.series(k, frame=frame).loc[:as_of] for k in bi.SERIES}
    # An index not yet published for the book's session: Nifty Total Market keeps its history (the note
    # under Returns says it is a session behind); the comparison indices read "–" rather than a stale close (S148).
    end = idx[bi.TOTAL_MARKET].dropna().index.max() if len(idx[bi.TOTAL_MARKET].dropna()) else as_of
    idx = {k: (v if k in (bi.TOTAL_MARKET, "nifty500_mom50") else di.as_of(v, end)) for k, v in idx.items()}
    market, mom = idx[bi.TOTAL_MARKET], idx["nifty500_mom50"]
    table = series.table
    syms = table["Symbol"].astype(str).tolist()
    from src.engine.exit_watch import qualified_ranks, rules_at
    from src.ui.sell_rules import next_check
    # now: the plan's rank (S154), counted under the rules the next check applies (S329)
    _, trails = di.rank_trails(series.prices, syms, now=qualified_ranks(rank_df, held=syms, rules=rules_at(next_check(as_of))))
    industry = rank_df.set_index("Symbol")["Industry"] if "Industry" in rank_df else pd.Series(dtype=str)
    # Against Nifty Total Market (S165); the industry states read the equal-weighted ranked stocks either way.
    leaders = mq.leaders_answer(series.prices, industry, market, None, market_name=mq.MARKET)
    state = {}
    if leaders is not None:
        for _, r in leaders.sectors.iterrows():
            state[str(r["Industry"])] = di.industry_bucket(float(r["rel_6m"]), float(r["rel_1m"]))
    membership = json.loads(Path(_pack(ROOT / "data" / "membership_history.json")).read_text())
    sizes = bx.size_of(syms, as_of, membership)
    tb = record.get("tradebook")
    # data/book_exposure.csv is the 750's record (scripts/update_track_record.py writes it);
    # another system's history comes from its own tradebook, never merged under the 750's
    # dates (S194 L3, 23 Nov 2026: Nano Cap, Combined and Nifty 1000 showed the 750's sizes).
    from src.engine.extra_universe import SYSTEM_750
    exposure = bx.load() if system == SYSTEM_750 else pd.DataFrame(columns=bx.FIELDS)
    if isinstance(tb, pd.DataFrame) and len(tb):
        # The labels each book's cap read, as the replay passes them (model_record.record_cap): from the January 2027
        # book Nano Cap's NSE sector, the books before it keeping their own labels (S226).
        labels, before = record_cap(sorted(set(tb["Symbol"].astype(str))), system)
        live = bx.exposure(tb, labels, membership, before=before, sessions=series.prices.index)
        exposure = bx.merge(exposure, live)
    mw = _market_weights(rank_df)
    marks = series.marks if getattr(series, "marks", None) is not None else series.prices
    corr_m, corr = correlation(marks, syms)   # the holdings' own closes, a leaver's included (S198 (e) D6)
    systems = _systems(series.prices, benchmark_close, system, market, as_of)
    # The money put in, not the equity's first point: with no frozen month that point is today's
    # value, so the Nifty 1000 read "Started with ₹1,05,50,323" and a gain of ₹0 (S193 A2).
    from src.core.config import MODEL_BOOK_CAPITAL
    return Page(as_of=as_of, capital=float(MODEL_BOOK_CAPITAL),
                value=series.value, holdings=series.holdings, equity=series.equity, market=market, mom=mom,
                table=table, history=series.history, meta=meta, record=record, ledger=ledger, rank_df=rank_df,
                prices=series.prices, cfg=config_at_next_check(as_of), trails=trails, industry_state=state,
                sizes=sizes, exposure=exposure, market_weights=mw, indices=idx, systems=systems,
                correlation=corr, system=system, corr_matrix=corr_m, marks=marks)


def _market_weights(rank_df: pd.DataFrame) -> dict[str, float]:
    """Each industry's share of the system's ranked stocks by market value: NSE's market caps, then
    the > ₹2,000 Cr list's own month-end figures for the stocks NSE's file lacks (S193 C)."""
    from src.loaders.extra_universe_loader import system_market_caps

    r = rank_df.drop_duplicates("Symbol").set_index("Symbol")
    mc = system_market_caps(r.index, str(ROOT / "data" / "nse_market_caps.csv"))
    if mc.empty:
        return {}
    w = pd.to_numeric(mc.reindex(r.index), errors="coerce").groupby(r["Industry"]).sum()
    return (w / w.sum() * 100).to_dict() if w.sum() > 0 else {}


ENDED = "ended "          # the sub-line of a system whose record has ended (S198 (e) D4)
UNREAD = "not read just now"   # the sub-line of a running system whose month so far could not be read (S310 F15)
_NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def waiting_for(start: pd.Period, this: pd.Period, frozen: set | None) -> pd.Period | None:
    """The first month from `start` to last month that the ledger has not frozen, or None."""
    if frozen is None:
        return None
    m = start
    while m < this:
        if m not in frozen:
            return m
        m += 1
    return None


def common_window(starts: dict[str, pd.Period], this: pd.Period,
                  frozen: dict[str, set] | None = None) -> tuple[pd.Period | None, set[str]]:
    """The window the systems are compared over, and the systems in it.

    A system joins only after its first full month (owner, 22 Nov 2026: "first full month"): one that
    started this month has a partial month only, so it would shrink every other system's window to a
    few weeks. With `frozen` ({system: frozen months}), a full month means a FROZEN month: a system
    whose ledger lacks a month from its start to last month waits (S194 F5: a refused Nifty 1000
    November would otherwise join in December with December only, on a window from 1 Nov).
    The window starts at the latest start among the systems that have joined."""
    joined = {sid for sid, start in starts.items() if start < this
              and waiting_for(start, this, (frozen or {}).get(sid) if frozen is not None else None) is None}
    if not joined:
        return None, set()
    return max(starts[sid] for sid in joined), joined


def since(months: dict[pd.Period, float | None], lo: pd.Period | None, this: pd.Period) -> float | None:
    """A system's months compounded from `lo` (its own first month when None) to this month: None when a
    month in between is skipped or empty, not the months either side of it chained together (S264
    C05-035, the Portfolio calendar's rule; the comparison table dropped such a month before `chain`)."""
    if not months:
        return None
    return pr.chain(pr.in_record(months, min(months) if lo is None else lo, this))


def _systems(prices, benchmark_close, system, market, as_of) -> list[tuple]:
    """("common", "1 Oct", systems in the window), then (name, this month %, since the common start %,
    since its own start %, started) for each system, then the market.

    A system that has ended (Combined after December 2026, S198 (e) D4) keeps its row: no month so far, its figures
    to its last month, and it neither sets nor waits on the common window."""
    from src.engine.extra_universe import SYSTEM_NAMES, SYSTEMS
    from src.engine.systems import inception, last_month, ledger_path, retired
    from src.engine.track_record import load_ledger
    from src.ui.views.track_record_view import comparison_price_frame, record_mtd
    names = {sid: (n, "this book" if sid == system else "") for sid, n in SYSTEM_NAMES.items()}   # S193 B9
    got = {}
    unread_ids: set[str] = set()
    for sid in SYSTEMS:
        try:
            led = load_ledger(ledger_path(sid), inception(sid))
        except (ValueError, OSError):
            continue
        ended = last_month(sid) if retired(sid, as_of) else None
        # A running system whose prices or month so far cannot be read is marked, not compounded to its last frozen
        # month beside rows that include this month (S310 F15: -1.0% shown for a true 1.97%).
        unread = False
        lm = {}
        if prices is not None and ended is None:
            try:
                frame = comparison_price_frame(sid, system, prices)
                if frame is None or frame.empty:
                    unread = True
                    from src.core.logger import logger
                    logger.warning("Portfolio: %s prices not read; its Since cells are left blank.", sid)
                else:
                    lm = record_mtd(frame, benchmark_close, sid)
            except (ValueError, KeyError, TypeError, IndexError):
                unread = True
                from src.core.logger import logger
                logger.warning("Portfolio: %s month so far not read; its Since cells are left blank.", sid,
                               exc_info=True)
        # A frozen month with no strategy figure stays in as None, so `since` reads it as a hole.
        months = {pd.Period(k, "M"): float(v["strategy"]) * 100 if v.get("strategy") is not None else None
                  for k, v in (led.get("months") or {}).items()}
        # The re-run's month in progress only after the ledger's last frozen month: on a month's first session a
        # lagging price file can leave the re-run in the month the ledger has just frozen, and a frozen month is
        # read from the ledger, never recomputed (S264 C09-016; the guard build_portfolio_history has).
        last_frozen = max((pd.Period(k, "M") for k in (led.get("months") or {})), default=None)
        if (lm.get("mtd_period") and lm.get("strategy_mtd") is not None
                and (last_frozen is None or pd.Period(lm["mtd_period"], "M") > last_frozen)):
            months[pd.Period(lm["mtd_period"], "M")] = float(lm["strategy_mtd"]) * 100
        if any(v is not None for v in months.values()):
            got[sid] = (inception(sid), months, {pd.Period(k, "M") for k in (led.get("months") or {})}, ended)
            if unread:
                unread_ids.add(sid)
    if not got:
        return []
    this = pd.Period(as_of, "M")
    live = {sid: g for sid, g in got.items() if g[3] is None}
    frozen = {sid: fz for sid, (_, _, fz, _) in live.items()}
    common, joined = common_window({sid: start for sid, (start, _, _, _) in live.items()}, this, frozen)
    if common is None:
        return []
    rows = []
    for sid, (start, months, fz, ended) in got.items():
        n, sub = names.get(sid, (sid, ""))
        if sid in unread_ids:
            rows.append((n, UNREAD, None, None, None, start.strftime("%b %Y")))
        elif ended is not None:
            rows.append((n, f"{ENDED}{ended:%b %Y}", None, since(months, common, ended) if common <= ended else None,
                         since(months, None, ended), start.strftime("%b %Y")))
        elif sid in joined:
            rows.append((n, sub, months.get(this), since(months, common, this),
                         since(months, None, this), start.strftime("%b %Y")))
        else:
            gap = waiting_for(start, this, fz)
            rows.append((n, sub, months.get(this), None, since(months, None, this),
                         f"{start:%b %Y} · joins once {gap:%B} is frozen" if gap is not None
                         else f"{start:%b %Y} · joins from {(pd.Period(start, 'M') + 1).to_timestamp():%b}"))
    rows.append(("Nifty Total Market", "", pr.ret(market, (this - 1).to_timestamp(how="end").normalize(), as_of),
                 pr.ret(market, (common - 1).to_timestamp(how="end").normalize(), as_of), None, ""))
    return [("common", dshort(common.to_timestamp(), as_of), len(joined))] + rows


# ── The page, as parts ──────────────────────────────────────────────────────


def months_of(p: Page) -> dict[str, dict]:
    """Each series by month: the book as recorded (and the month so far), the market, momentum, the Nifty 500 as recorded."""
    g = p.history.get("monthly_grid")
    book, n5 = {}, {}
    if isinstance(g, pd.DataFrame) and len(g):
        for _, r in g.iterrows():
            per = pd.Period(str(r["Period"]), "M")
            if pd.notna(r["Strategy Net"]):
                book[per] = float(r["Strategy Net"]) * 100
            if pd.notna(r["Benchmark"]):
                n5[per] = float(r["Benchmark"]) * 100
    ps = sorted(book)
    mkt = pr.month_returns(p.market, ps, p.as_of)
    mom = pr.month_returns(p.mom, ps, p.as_of)
    # The system's first month starts at its first fill for every series, as the book and
    # the recorded Nifty 500 do (S193 A12, owner 23 Nov 2026); calendar_html footnotes it.
    first, fill = first_fill(p)
    if fill is not None and first in book:
        end = min(first.to_timestamp(how="end").normalize(), p.as_of)
        mkt[first], mom[first] = pr.ret(p.market, fill, end), pr.ret(p.mom, fill, end)
    lead = {k: (book[k] - mkt[k]) if mkt.get(k) is not None else None for k in ps}
    return {"book": book, "market": mkt, "lead": lead, "mom": mom, "n500": n5}


def first_fill(p: Page) -> tuple[pd.Period, pd.Timestamp | None]:
    """The system's first month and its first fill (the month's first session)."""
    from src.engine.dashboard_insights import first_fill as _first_fill
    from src.engine.systems import inception

    first = inception(p.system)
    return first, _first_fill(p.market, first)


def _frozen_note(p: Page) -> str:
    """The frozen-months note, only for a system that has frozen months (S193 B: the 1000 had none)."""
    if not ((p.ledger or {}).get("months")):
        return ""
    return ("Frozen months stay as recorded against the Nifty 500, the benchmark when they were frozen; Nifty Total Market is "
            "worked out beside them (the Nifty 500 row shows what each was frozen against). ")


def _month_span(a: pd.Period, b: pd.Period) -> str:
    """"January to October 2026", "December 2025 to March 2026", "October 2026"."""
    if a == b:
        return f"{a:%B %Y}"
    return f"{a:%B} to {b:%B %Y}" if a.year == b.year else f"{a:%B %Y} to {b:%B %Y}"


def _provenance(p: Page) -> str:
    """How the record's months were made, when not all were struck month by month (S193 B, S203 pf.head.3, pf.head.4)."""
    months = (p.ledger or {}).get("months") or {}
    back = sorted(k for k, v in months.items() if (v or {}).get("origin") == "backfill")
    if back:
        on = (months[back[-1]] or {}).get("finalized_on")
        a, b = pd.Period(back[0], "M"), pd.Period(back[-1], "M")
        when = f" on {_fmt.date(pd.Timestamp(on))}" if on else ""
        what = f"{a:%B %Y} was" if a == b else f"The months {_month_span(a, b)} were"
        return f" {what} worked out from the rules{when}. Later months were recorded as they happened."
    from src.engine.extra_universe import SYSTEM_1000
    if p.system == SYSTEM_1000 and not months:
        return reconstructed_note(p.system, near=p.as_of)
    return ""


def reconstructed_note(system: str, membership: dict | None = None, near=None) -> str:
    """The Nifty 1000's first month is reconstructed (THREE_SYSTEMS.md): its book's date from the membership file,
    the day NSE first published the list from the backfill's record of it; no date typed here (S203 pf.head.4)."""
    from src.engine.nifty1000_backfill import FIRST_PUBLISHED
    from src.engine.systems import inception
    try:
        membership = membership or json.loads((ROOT / "data" / "membership_history.json").read_text())
        base = pd.Timestamp(membership["indices"]["nifty_1000"]["baseline"]["date"])
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    first = inception(system)
    month = f"{first:%B}" if near is None or first.year == pd.Timestamp(near).year else f"{first:%B %Y}"
    return (f" {month} is reconstructed: its {dshort(base, near)} book uses a list NSE first published on "
            f"{dshort(FIRST_PUBLISHED, near)}.")


def header_title(since: float | None, mkt_since: float | None, begun: pd.Timestamp) -> str:
    """Portfolio's h1 (S203 pf.head.1): the date with its year (glossary 7); the verdict phrases in colour, at most
    two (S219 2), "level with" in ink; a sentence when the record has no return yet."""
    from src.ui.page_kit import verdict
    if since is None:
        return f"The model book’s record starts on {_fmt.date(begun)}."
    out = "The book is " + verdict(_fmt.moved(since), None if _fmt.reads_zero(since) else since >= 0) + f" since {_fmt.date(begun)}"
    if mkt_since is not None:
        lead = since - mkt_since
        out += (", level with Nifty Total Market" if _fmt.reads_zero(lead) else
                ", " + verdict(f"{_fmt.fixed(abs(lead), 1)} points {'ahead of' if lead >= 0 else 'behind'}", lead >= 0)
                + " Nifty Total Market")
    return out + "."


def header(p: Page) -> list:
    t = p.history
    since = t.get("strategy_total_return")
    since = float(since) * 100 if since is not None and np.isfinite(since) else None
    # From the close before the system's first month, not the equity's first point: with no
    # frozen month that point is the live month's end (S175: Nifty 1000 read 5.5 points ahead
    # on its Portfolio and 4.3 behind on its Dashboard). For the 750 the two are the same day.
    from src.engine.extra_universe import SYSTEM_NAMES
    from src.engine.systems import inception
    begun = inception(p.system).start_time
    # The market from the first fill's close, where the book starts (owner, 23 Nov 2026: "2: from the fill").
    fill = first_fill(p)[1]
    mkt_since = pr.ret(p.market, fill if fill is not None else begun - pd.Timedelta(days=1), p.as_of)
    # The book's own latest day; the market's only when its index has that session (S148: one date for both).
    eq = p.equity.dropna()
    mk = p.market.dropna()
    # The live month's point can carry the month-end date (30 Nov on 20 Nov); the day is the price date.
    last = min(pd.Timestamp(eq.index[-1]), pd.Timestamp(p.as_of)) if len(eq) else pd.Timestamp(p.as_of)
    day = {"book": float(eq.iloc[-1] / eq.iloc[-2] - 1) * 100 if len(eq) > 1 else None,
           "market": float(mk.iloc[-1] / mk.iloc[-2] - 1) * 100 if len(mk) > 1 and mk.index[-1] >= last else None}
    # The tile is the account's day, in ₹ and in % from the same two points of its value (cash and costs included,
    # as the "Portfolio value" tile beside it). It paired the account's % with the holdings' ₹ before (S264
    # C09-006): the same on a normal day, cash does not move; on a fill night the holdings' ₹ left out what the
    # sold book did that day and the costs. The holdings table's foot is the holdings' own day (holdings_spec).
    dayr = float(eq.iloc[-1] - eq.iloc[-2]) if len(eq) > 1 else None
    m = months_of(p)
    this = pd.Period(p.as_of, "M")
    mtd, mmtd = m["book"].get(this), m["market"].get(this)
    gap = None if mtd is None or mmtd is None else mtd - mmtd
    f = pr.falls(p.equity)
    cells = [("Portfolio value", _fmt.inr(p.value), "", f"Started with {_fmt.inr(p.capital)}", "dh-muted",
              f"{_fmt.inr(p.value - p.holdings)} not invested"),
             (f"{_fmt.since(begun)}, after costs", _fmt.pct(since, fraction=False), tone(since), _fmt.inr(p.value - p.capital, plus=True), tone(since),
              f"Nifty Total Market {_fmt.pct(mkt_since, fraction=False)}"),
             ("Day P&L", _fmt.pct(day["book"], fraction=False), tone(day["book"]), _fmt.inr(dayr, plus=True), tone(dayr),
              f"Nifty Total Market {_fmt.pct(day['market'], fraction=False)}" if day["market"] is not None
              else f"Nifty Total Market for {dshort(last)} not in yet"),
             (_fmt.month_tile(p.as_of), _fmt.pct(mtd, fraction=False), tone(mtd),
              # The night the month's book is bought it has no move yet (S263, 2 Dec 2026: the tile read "–" with no
              # reason while the Dashboard gave one).
              # Both read "–" that night: the month's figures start at the book's first close (2 Dec, Production QA run
              # 46796353276 still found no reason on the tile).
              (mw.book_just_bought().capitalize() if mtd is None else "") if gap is None
              else "Level with Nifty Total Market" if _fmt.reads_zero(gap) else
              f"{_fmt.fixed(abs(gap), 1)} pts {'ahead of' if gap >= 0 else 'behind'} Nifty Total Market",
              "" if gap is None or _fmt.reads_zero(gap) else tone(gap),
              f"Nifty Total Market {_fmt.pct(mmtd, fraction=False)}"),
             ("Below its peak today", _fmt.pct(f.now, fraction=False) if f else "–", "dh-watch" if f and f.now < 0 else "",
              f"Peak {dshort(f.peak_now, p.as_of)}" if f else "", "", f"Max DD {_fmt.pct(f.worst, fraction=False)}" if f else "")]
    # No link to a section the page leaves out: "Systems side by side" is hidden from a month's first session until
    # every system's month before is frozen (S286; owner, 6 Dec: "OK"), and its link led nowhere then (rehearsal 1).
    nav = "".join(f'<a class="dh-pill" href="#{a}">{e(t)}</a>' for a, t in NAV if a != "pf-sys" or p.systems)
    # Each system's own start and rules: the 750 from 1 Jan 2026, the others from their
    # inception (Nifty 1000 1 Nov, > ₹2,000 Cr and Combined 1 Oct 2026).
    sub = (f"{capital_words(p.capital)} was put in on {_fmt.date(begun)}. The book follows the {SYSTEM_NAMES.get(p.system, 'Nifty 750')} rules "
           f"and holds {len(p.table)} stocks. Returns are after costs.{_provenance(p)}")
    answer = header_title(since, mkt_since, begun)
    # The title answers the reader's first question; the page's name is the kicker (tipsheet benchmark, 21 Nov 2026).
    return [f'<div class="pf-head"><p class="pf-kick">Portfolio</p><h1 class="pf-title">{answer}</h1><p class="pf-sub">{e(sub)}</p>',
            pf_kpis(cells, "pf-five"), f'<div class="dh-pills pf-nav" role="navigation" aria-label="On this page">{nav}</div></div>']


def sell_lines(cfg: dict) -> tuple[int, int, float]:
    """(hc, cut, high_pct): the 52W-high line in whole % below the high, the rank buffer and the rule's share of the
    high, from the page's rules; a key not there falls back to the record's own (S264 C09-010: not a typed 0.8 or 40)."""
    from src.engine.track_record import TRACK_RECORD_CONFIG
    high = float(cfg.get("high_pct", TRACK_RECORD_CONFIG["high_pct"]))
    return int(round((1 - high) * 100)), int(cfg.get("buffer_n", TRACK_RECORD_CONFIG["buffer_n"])), high


def exit_words(dates) -> dict[str, str]:
    """The average and the rank these sales were made under, for the reasons' lines: "50D EMA", or "50D or 200D EMA" once
    sales of both rules are in the record (S329)."""
    days = pd.to_datetime(dates.astype(str).str[:11], errors="coerce").dropna()
    cfgs = [exit_config(d) for d in days] or [exit_config(pd.Timestamp("2026-12-01"))]
    averages = sorted({exit_ema(c) for c in cfgs})
    return {"ema": " or ".join(f"{n}D" for n in averages) + " EMA",
            "cut": " or ".join(str(n) for n in sorted({int(c["buffer_n"]) for c in cfgs}))}


def capital_words(capital: float) -> str:
    """The money put in, as the sub-heading says it: ₹1 Cr (S264 C09-010: from MODEL_BOOK_CAPITAL, not typed)."""
    from src.core.config import CRORE
    return f"₹{capital / CRORE:g} Cr"


# The holdings table's amber band: a stock this many % or more below its 52W high, before the rule's line, is
# marked "watch" (S264 C07-021: one definition, sent to the page as the spec's watch_cut). Actions' own watch list
# reads exit_watch.WATCH_HIGH_CUSHION instead, a different line: the owner's to make one.
HIGH_WATCH_PCT = 12

NAV = (("pf-book", "Current book"), ("pf-exp", "Sector & size"), ("pf-ret", "Returns"), ("pf-eq", "Equity, drawdown & risk"),
       ("pf-cal", "Calendar returns"), ("pf-day", "Day by day"), ("pf-trades", "Trades"), ("pf-sys", "Systems side by side"))


def holdings_spec(p: Page) -> dict:
    t = p.table
    r = p.rank_df.drop_duplicates("Symbol").set_index("Symbol")
    hc, cut, high = sell_lines(p.cfg)
    avg = exit_ema(p.cfg)                      # the average the next check sells below (S329)
    word = {"strong": ("Strong", "up"), "turning": ("Turning", "turning"), "weak": ("Weak", "down")}
    # Past a sell rule's line or not: exit_watch's own test on the unrounded figures, as Actions reads it. The
    # figures go to the page unrounded and are rounded there for display only (S264 C09-003: rounded to 1 dp first,
    # 19.96% below the high counted as past −20%, which the engine keeps, and 0.04% below the 50D EMA did not count
    # as below it, which the engine sells).
    from src.engine.exit_watch import Rules, assess
    ok = assess(p.rank_df, [str(s) for s in t["Symbol"]], Rules(buffer_n=cut, high_pct=high, exit_ema=avg))
    ok = ok.set_index("Symbol") if len(ok) else pd.DataFrame(columns=["EMA ok", "High ok"])
    ema_ok, high_ok = ok.get("EMA ok", pd.Series(dtype=object)), ok.get("High ok", pd.Series(dtype=object))
    # A holding with no close on the page's day is priced at its last one (backtester._fill_price): ⏸ and its date
    # (S272, owner 4 Dec 2026: "Mark + count").
    marks = getattr(p, "marks", None)
    old = _fmt.old_closes(marks if marks is not None else getattr(p, "prices", None), t["Symbol"].astype(str),
                          getattr(p, "as_of", None))
    # A holding the ranking no longer lists (it left the system's list, S198 (e) D6) has no rank under today's
    # rule: its trail is blank, as on the Dashboard, not "Out" (which says it fails the filters), and it is not
    # counted past the rank line. The record sells it for the list, not the rank.
    listed = set(r.index.astype(str))
    ema_col = f"% {avg} EMA"
    rows = []
    for _, h in t.iterrows():
        s = str(h["Symbol"])
        ind = str(h.get("Sector / Industry") or "–")
        st_, tn = word.get(p.industry_state.get(ind, ""), ("", ""))
        tr = p.trails.get(s, [None, None, None])
        ema = pd.to_numeric(r[ema_col].get(s) if ema_col in r else np.nan, errors="coerce")
        hi = pd.to_numeric(r["% High"].get(s) if "% High" in r else np.nan, errors="coerce")
        co = str(h.get("Company") or s)
        rows.append({"s": s, "co": co, "co_short": co.removesuffix(" Ltd.").removesuffix(" Limited").removesuffix(" Ltd"),
                     "ind": short(ind), "status": st_, "tone": tn, "size": _fmt.size(p.sizes.get(s, "")) if p.sizes.get(s) else "",
                     "since": f"{pd.Timestamp(h['Entry Date']):%Y-%m-%d}", "days": int(h.get("Holding Days") or 0),
                     # Unrounded: the page rounds once, half up (S193 A13). Rounded here to 2 dp first,
                     # 188.549 became 188.55 and then +188.6% against Actions' +188.5%.
                     "q": int(h["Shares"]), "ep": float(h["Entry Price"]), "px": _opt(h["Current Price"]),
                     # No price on file at all: "–" and left out of the total, never ₹0 (S264 C06-011; round(NaN)
                     # stopped the page).
                     "val": _opt(h["Current Value (₹)"], 0),
                     "w": float(h["Weight %"]),
                     "old": _fmt.old_close_title(p.as_of, old[s]) if s in old else "",
                     # No close the session before (a stock that did not trade then): "–", not NaN, which
                     # stopped the whole page (1 Dec 2026, Nano Cap: "Out of range float values ... nan").
                     "dayp": None if pd.isna(h.get("Day P&L %")) else float(h.get("Day P&L %") or 0), "pnl": _opt(h["P&L since Rebalance (₹)"], 0),
                     "ret": _opt(h["Return since Entry %"]),
                     "ema": None if pd.isna(ema) else float(ema), "hi": None if pd.isna(hi) else float(hi),
                     # A figure on file means the stock is ranked, so exit_watch has its flag.
                     "ema_out": bool(pd.notna(ema) and not ema_ok.get(s, True)),
                     "hi_out": bool(pd.notna(hi) and not high_ok.get(s, True)),
                     "r3": tr[0], "r1": tr[1], "rn": tr[2], "off": bool(listed) and s not in listed})
    val = sum(x["val"] for x in rows if x["val"] is not None)
    rebal = float(pd.to_numeric(t["Value at Rebalance (₹)"], errors="coerce").sum())
    day_r = pd.to_numeric(t["Day P&L (₹)"], errors="coerce")
    dayr = float(day_r.sum())
    # The holdings' day, as a broker's holdings page (Kite: today's price against the previous close, per holding
    # held): the rows' ₹ over what the holdings held overnight were worth at the previous close. A holding bought
    # at today's close reads ₹0 and 0.0% in its row (book_accounting.day_pnl, the same test) and is out of the base
    # too: the foot counted its whole day's move before, against rows that read ₹0 (the audit's fill night: header
    # +0.9%, foot +1.7%; S264 C09-006, decided by benchmark, owner to confirm). No base: "–", or 0.0% when every row
    # is that night's buy.
    as_of = getattr(p, "as_of", None)
    bought = (pd.to_datetime(t["Entry Date"], errors="coerce").dt.normalize() == pd.Timestamp(as_of).normalize()
              if as_of is not None and "Entry Date" in t else pd.Series(False, index=t.index))
    base = float(pd.to_numeric(t["Previous Value (₹)"], errors="coerce")[day_r.notna() & ~bought].sum())
    day = dayr / base * 100 if base else (0.0 if day_r.notna().any() and bool(bought[day_r.notna()].all()) else None)
    # No value at the fill: the figure is missing and reads "–", not a flat 0.0% (PAGE_DESIGN 3a rule 5).
    foot = {"val": val, "w": float(sum(x["w"] for x in rows)), "day": day, "dayr": dayr,
            "pnl": float(sum(x["pnl"] for x in rows if x["pnl"] is not None)), "since_fill": (val / rebal - 1) * 100 if rebal else None,
            "below_ema": sum(1 for x in rows if x["ema_out"]),
            "past_high": sum(1 for x in rows if x["hi_out"]),
            "past_rank": sum(1 for x in rows if not x["off"] and (x["rn"] is None or x["rn"] > cut)),
            "left": sum(1 for x in rows if x["off"])}
    fill = pd.to_datetime(p.meta.get("fill_date"), errors="coerce")
    fill_s = dshort(fill) if pd.notna(fill) else ""
    # Labels from here, not the kit, so the page's words are in the page (and in the CI check without a browser).
    cols = [["s", "Stock", 0], ["ind", "Sector · size", 0], ["since", "Entry date", 0], ["q", "Qty", 1], ["ep", "Entry price", 1],
            ["px", "Price", 1], ["val", "Value", 1], ["w", "Weight", 1], ["dayp", "Today", 1], ["pnl", f"P&L from {fill_s}" if fill_s else "P&L from the fill", 1],
            ["ret", "Since entry", 1], ["ema", f"vs {avg}D EMA", 1], ["hi", "From 52W high", 1], ["rn", "Rank 3M · 1M · now", 0]]
    text = {"holdings": holdings_count(rows), "before": "before costs", "below": "below", "past_high": f"past −{hc}%",
            "past_rank": f"past #{cut}", "left": "Left", "left_n": "left the list"}
    return {"rows": rows, "foot": foot, "high_cut": hc, "watch_cut": HIGH_WATCH_PCT, "rank_cut": cut, "ema": avg, "fill": fill_s,
            "cols": cols, "text": text}


def _opt(v, digits: int | None = None):
    """A figure for the page's JSON, or None ("–" there) when it is missing: NaN is refused by the encoder."""
    x = pd.to_numeric(v, errors="coerce")
    if pd.isna(x):
        return None
    return float(x) if digits is None else round(float(x), digits) if digits else round(float(x))


def holdings_count(rows: list) -> str:
    """"12 holdings", and how many are priced at an earlier close: "12 holdings, 1 on an old close" (S272)."""
    n, k = len(rows), sum(1 for x in rows if x.get("old"))
    return f"{n} holding{'' if n == 1 else 's'}" + (f", {k} on an old close" if k else "")


def rules_checked(as_of) -> tuple[str, str]:
    """When the sell rules are checked, for the note and the table's head (S284 (b)): the next check's close by the
    calendar, not "month-end", which is wrong from the January 2027 book (the check is the month's second-last session,
    S245); once checked, the check's close by its date (on the fill day the data still ends there) and the fill."""
    try:
        check, fill = rc.next_rebalance(as_of)
    except ValueError:
        return "checked once a month", "the rules are checked once a month"
    if check == pd.Timestamp(as_of).normalize():
        return (f"checked at the {dshort(check)} close (the trades fill at the {dshort(fill)} close)",
                f"the rules were checked at the {dshort(check)} close; Actions has the trades")
    return f"next checked at the {dshort(check)} close", f"the rules are next checked at the {dshort(check)} close"


def section_book(p: Page) -> list:
    spec = holdings_spec(p)
    hc, cut, avg = spec["high_cut"], spec["rank_cut"], spec["ema"]
    # The sessions the ranks are read on (20 Oct 2026 was a holiday: the rank is the 19 Oct one), as
    # Actions and the Dashboard print them (S193 A4).
    px = p.prices.index if len(p.prices.index) else pd.DatetimeIndex([p.as_of])
    dates = [di.on_or_before(px, d) or d for d in di.trail_dates(p.as_of).values()]
    fill = f"the {spec['fill']} fill" if spec["fill"] else "the fill"
    when, head_when = rules_checked(p.as_of)
    # One idea a sentence (S203 pf.book.2).
    note = (f"Entry price and since entry are from the day the stock was first bought. P&L in rupees starts at {fill}, "
            "where today’s share counts were set. The record keeps returns and weights, not costs, so rupee figures are a "
            f"mark. Holdings {_fmt.inr(p.holdings)} + {_fmt.inr(p.value - p.holdings)} not invested = portfolio value {_fmt.inr(p.value)}. "
            f"Sell rules, {when}: below its {avg}D EMA (trend breakdown), more than {hc}% below its 52-week high, "
            f"or out of the top {cut} by rank. Rank: where today’s rule puts the stock on {', '.join(dshort(d) for d in dates)} "
            "among the stocks that pass its filters (today also the holdings the sell rules keep); “Out” means it does not pass them."
            + (" “Left”: the stock has left the system’s list, so the ranking no longer measures it (no rank, and “–” "
               f"under vs {avg}D EMA and From 52W high); the record sells it at the rebalance."
               if any(x["off"] for x in spec["rows"]) else "")
            + " The plan for the next rebalance is on Actions.")
    return pf_sec([pf_head("pf-book", "Current book", f"{spec['text']['holdings']} · tap a column to sort · red: past a sell "
                                                  f"rule’s line today ({head_when})"),
                 Chart("holdings", spec, {"label": "The book's holdings"}),
                 f'<p class="dh-note">{e(note)}</p>'])


def size_shift(first_date, first, last) -> str:
    """The book's size then and now (S203 pf.exp.1): its first rebalance by its month, then whichever side holds more
    of the book now, the groups named only when held (S193 B, S194 L3)."""
    lm = float(first.get("Large", 0) or 0) + float(first.get("Mid", 0) or 0)
    then = "none" if _fmt.fixed(lm, 0) == "0" else f"{_fmt.fixed(lm, 0)}%"
    out = f"At its first rebalance, {pd.Timestamp(first_date):%b %Y}, the book held {then} in Large Cap and Mid Cap. "
    lm_now = float(last.get("Large", 0) or 0) + float(last.get("Mid", 0) or 0)
    held = [(k, _fmt.size(k)) for k in ("Small", "Micro", "Nano Cap", "Ultra Nano Cap") if float(last.get(k, 0) or 0) > 0]
    small = sum(float(last.get(k, 0) or 0) for k, _ in held)
    if held and small > lm_now:
        names = [n for _, n in held]
        words = names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" and {names[-1]}"
        return out + f"Now {_fmt.fixed(small, 0)}% is in {words}. "
    return out + f"Now {_fmt.fixed(lm_now, 0)}% is in Large Cap and Mid Cap. "


def corr_parts(p: Page) -> list:
    """How the holdings move together, pair by pair, folded (owner, 13 Oct 2026: collapsed; dropped on 21 Nov without
    his decision, restored S239 on "Restore the 9", 28 Nov). Daily returns over 90 sessions; ink, darker for a closer pair."""
    m = p.corr_matrix
    if m is None or len(m) < 2:
        return []
    syms = list(m.columns)
    pairs = sorted(((float(m.iloc[i, j]), syms[i], syms[j]) for i in range(len(syms)) for j in range(i + 1, len(syms))
                    if pd.notna(m.iloc[i, j])), reverse=True)
    # Correlations to two places, half up, with a true minus in the sentence as in the grid (S264 C09-005).
    top = "; ".join(f"{a} and {b}, {_fmt.fixed(v, 2)}" for v, a, b in pairs[:3])
    cell = lambda v: ("<td></td>" if pd.isna(v) else  # noqa: E731
                      f'<td class="dh-num pf-hc" style="background:color-mix(in srgb,var(--c-ink) {max(0.0, v) * 70:.0f}%,var(--c-white));'
                      f'color:{"var(--c-white)" if v >= 0.6 else "var(--c-ink)"}">{_fmt.fixed(float(v), 2)}</td>')
    grid = ('<table class="dh-tab pf-heat pf-corr"><thead><tr><th scope="col"></th>'
            + "".join(f'<th scope="col" class="dh-num">{e(c)}</th>' for c in syms) + "</tr></thead><tbody>"
            + "".join(f'<tr><th scope="row">{e(r)}</th>' + "".join(cell(m.loc[r, c]) if r != c else "<td></td>" for c in syms)
                      + "</tr>" for r in syms) + "</tbody></table>")
    avg = "" if p.correlation is None else f" · average {_fmt.fixed(p.correlation, 2)}"
    return [f'<details class="pf-corrbox"><summary>How they move together{avg}</summary>'
            f'<p class="dh-note">Each cell is the correlation of two holdings’ daily returns over the last 90 sessions: 1 moves '
            f'as one, 0 unrelated. The most alike: {e(top)}.</p><div class="dh-scroll">{grid}</div></details>']


def section_exposure(p: Page) -> list:
    t = p.table
    now = (t.groupby("Sector / Industry")["Weight %"].sum()).to_dict()
    held = t.groupby("Sector / Industry")["Symbol"].count().to_dict()
    names = list(dict.fromkeys(list(now) + [k for k, v in p.market_weights.items() if v >= 4 and k not in now]))
    rows = sorted(((n, float(now.get(n, 0.0)), float(p.market_weights.get(n, 0.0))) for n in names), key=lambda r: (-r[1], -r[2]))
    top = max([r[1] for r in rows] + [r[2] for r in rows] + [10.0]) * 1.05
    word = {"strong": ("Strong", "dh-up"), "turning": ("Turning", "dh-turning"), "weak": ("Weak", "dh-down")}
    from src.engine.extra_universe import UNIVERSE_SHORT
    uni = e(UNIVERSE_SHORT.get(p.system, "750"))
    head = (f'<div class="pf-ihead"><span>Sector</span><span></span><span class="dh-num">Book</span><span class="dh-num">The {uni}</span>'
            '<span class="dh-num">Over / under</span><span>Status</span></div>')
    body = ""
    for n, v, m in rows:
        k = held.get(n, 0)
        st_, c = word.get(p.industry_state.get(n, ""), ("", "")) if v else ("Not held", "dh-muted")
        d = v - m
        body += (f'<div class="pf-irow"><span class="pf-nm">{e(short(n))}<small>{f"{k} holding" + ("s" if k > 1 else "") if k else "none held"}</small></span>'
                 f'<span class="pf-ibar"><i style="width:{v / top * 100:.1f}%"></i><b style="left:{m / top * 100:.1f}%"></b></span>'
                 f'<span class="dh-num dh-b">{f"{_fmt.fixed(v, 1)}%" if v else "–"}</span><span class="dh-num dh-muted">{_fmt.fixed(m, 1)}%</span>'
                 f'<span class="dh-num {tone(d)}">{sg(d)}</span><span class="{c}">{e(st_)}</span></div>')
    ex = p.exposure
    size = ex[ex["kind"] == "size"].pivot_table(index="date", columns="name", values="weight").sort_index() if len(ex) else pd.DataFrame()
    srows = ""
    # Nano Cap (the Nifty 1000's other 250), Ultra Nano Cap (outside the 1000) and Other (outside the four
    # lists before the 1000's history) are drawn only when a book held them.
    drawn = [k for k in bx.SIZES if k in ("Large", "Mid", "Small", "Micro") or (k in size and size[k].fillna(0).gt(0).any())]
    for d, r in size.iterrows():
        segs = "".join(f'<i class="{size_class(k)}" style="width:{float(r.get(k, 0)):.1f}%" title="{_fmt.size(k)} {_fmt.fixed(float(r.get(k, 0)), 0)}%">'
                       f'{_fmt.fixed(float(r.get(k, 0)), 0) if float(r.get(k, 0)) >= 15 else ""}</i>' for k in drawn)
        # Each row by its book's month (S309 L6, U02-03): January's book, bought at 31 Dec's close, read "Dec" twice.
        srows += f'<div class="pf-srow"><span class="dh-mono">{MON[rc.fill_book(d).month - 1]}</span><div class="dh-sizebar pf-thin">{segs}</div></div>'
    key = '<div class="pf-key">' + "".join(f'<span><i class="{size_class(k)}"></i>{_fmt.size(k)}</span>' for k in drawn) + '</div>'
    ind = ex[ex["kind"] == "industry"].pivot_table(index="name", columns="date", values="weight").fillna(0) if len(ex) else pd.DataFrame()
    heat = ""
    if len(ind):
        # Every industry the book has held, largest weight at any rebalance first
        # (owner, 21 Nov 2026: "We might be missing other sectors despite we have space"; it listed only those ever at 15%).
        held = ind[(ind > 0).any(axis=1)]          # every industry the book has held
        big = held.loc[held.max(axis=1).sort_values(ascending=False).index]
        heat = ('<table class="dh-tab pf-heat"><thead><tr><th scope="col">Sector</th>'
                + "".join(f'<th scope="col" class="dh-num">{MON[rc.fill_book(c).month - 1]}</th>' for c in big.columns) + "</tr></thead><tbody>"
                + "".join(f'<tr><th scope="row">{e(short(n))}</th>' + "".join(
                    f'<td class="dh-num pf-hc" style="background:color-mix(in srgb,var(--c-ink) {min(100, v * 1.6):.0f}%,var(--c-white));'
                    f'color:{"var(--c-white)" if v >= 30 else "var(--c-ink)"}">{_fmt.fixed(v, 0) if v else ""}</td>' for v in r.values) + "</tr>"
                    for n, r in big.iterrows()) + "</tbody></table>")
    first = size.iloc[0] if len(size) else None
    last = size.iloc[-1] if len(size) else None
    shift = size_shift(size.index[0], first, last) if first is not None else ""
    note = shift + exposure_note(p.system)
    since = f"since {_fmt.date(_start(p))}"
    # pf_head escapes its own text; `uni` is already escaped for the HTML below (S193 B6: "&gt;" showed).
    return pf_sec([pf_head("pf-exp", "Sector & size", f"now, against the {UNIVERSE_SHORT.get(p.system, '750')}, and at every rebalance {since}"),
                 f'<div class="dh-cap"><b>Sector exposure now</b><span>bar: the book’s weight · mark: the sector’s weight in the {uni} '
                 'by market cap</span></div>', '<div class="pf-ilist">' + head + body + '</div>',
                 '<div class="dh-pair"><div><div class="dh-cap"><b>The book by size, each rebalance</b>'
                 f'<span>{e(" · ".join(_fmt.size(k) for k in drawn))}</span></div>'
                 + srows + key + f'<p class="dh-note pf-gap">{e(note)}</p></div><div><div class="dh-cap"><b>Sectors, each rebalance</b>'
                 '<span>% of the book, the largest at any rebalance first</span></div>'
                 f'<div class="dh-scroll">{heat}</div></div></div>'] + corr_parts(p))


# Where the record's prices come from, in one wording for the provenance box and the trade history, read from the
# ledger's `price_basis`. The vendor is not named (PAGE_DESIGN rule 7); the exchange is (owner, 2 Dec 2026, S264 C09-004).
PRICE_BASIS = {"screener_primary": "the closes the live ranking uses, with NSE’s published close where those have none"}


def price_basis(ledger: dict | None) -> str:
    """The ledger's price basis in words; "" for a basis with no wording, so the page says nothing rather than guess."""
    return PRICE_BASIS.get((ledger or {}).get("price_basis"), "")


def provenance_parts(p: Page) -> list:
    """Each frozen month's provenance, folded under the calendar (S239 item 3; dropped 6 Oct and 21 Nov without the
    owner's decision, restored on "Restore the 9", 28 Nov). Built to PAGE_DESIGN §2b: the summary answers how much of
    the record was recorded live; the table names, for each month, how it was made, on which list, when it was frozen
    and whether it was rebuilt."""
    months = (p.ledger or {}).get("months") or {}
    if not months:
        return []
    rebuilt = {}
    for r in (p.ledger or {}).get("rebuilds") or []:
        for m in r.get("months") or []:
            rebuilt[m] = r.get("on")
    keys = sorted(months)
    live = sum(1 for k in keys if (months[k] or {}).get("origin") == "recorded")
    n = len(keys)
    summary = (f"All {n} months recorded as they closed" if live == n else
               f"{live} of {n} months recorded as they closed; {n - live} worked out from the rules" if live else
               f"All {n} months worked out from the rules")
    lists = {"point_in_time": "Members on the day", "current": "Today’s list"}

    def day(v):
        return _fmt.date(pd.Timestamp(v)) if v else "–"
    body = "".join(
        f'<tr><th scope="row">{pd.Period(k, "M").strftime("%b %Y")}</th>'
        f'<td class="dh-num {tone((v or {}).get("strategy"))}">{_fmt.pct((v or {}).get("strategy"))}</td>'
        f'<td>{"Recorded" if (v or {}).get("origin") == "recorded" else "Worked out"}</td>'
        f'<td>{e(lists.get((v or {}).get("universe"), "–"))}</td><td class="dh-num">{e(day((v or {}).get("finalized_on")))}</td>'
        f'<td class="dh-num">{e(day(rebuilt.get(k)))}</td></tr>' for k, v in ((k, months[k]) for k in reversed(keys)))
    basis = f"Prices: {price_basis(p.ledger)}." if price_basis(p.ledger) else ""
    return [f'<details class="pf-corrbox"><summary>How each month was made · {e(summary)}</summary>'
            '<p class="dh-note">Recorded: struck in the first days of the next month and frozen. Worked out: run afterwards from '
            'the same rules on the prices of the time. Members on the day: the index’s members as NSE’s notices had them '
            f'that month, not today’s list. Rebuilt: worked out again after a change of method; the ledger keeps the figure it replaced. {e(basis)}</p>'
            '<div class="dh-scroll"><table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Month</th>'
            '<th scope="col" class="dh-num">The book</th><th scope="col">How</th><th scope="col">Stocks ranked</th>'
            '<th scope="col" class="dh-num">Frozen on</th><th scope="col" class="dh-num">Rebuilt on</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div></details>']


def section_returns(p: Page) -> list:
    rows = pr.periods(p.equity, p.market, p.mom, p.as_of, first_fill(p)[1])
    begun = _start(p)
    label = {"1 year": "12 months", "Since start": _fmt.since(begun), "Month so far": _fmt.month_tile(p.as_of)}
    shown = [(label.get(lab, lab.replace(", since start", f", since {_fmt.date(begun)}")), *v) for lab, *v in rows]
    per = "".join(f'<tr{" class=pf-hl" if lab.startswith("This year") else ""}><th scope="row">{e(lab)}</th>'
                  f'<td class="dh-num dh-b {tone(b)}">{_fmt.pct(b, fraction=False)}</td><td class="dh-num">{_fmt.pct(m, fraction=False)}</td>'
                  f'<td class="dh-num {tone(None if b is None or m is None else b - m)}">{sg(None if b is None or m is None else b - m)}</td>'
                  f'<td class="dh-num dh-muted">{_fmt.pct(mo, fraction=False)}</td></tr>' for lab, b, m, mo in shown)
    start = p.equity.index[0]
    # One window for the book and the indices: a book begun after 31 Dec is set against the
    # indices from its own start, and the table says so (S193 A3: the book since 1 Oct stood
    # against indices since 31 Dec).
    year_start = pd.Timestamp(year=p.as_of.year - 1, month=12, day=31)
    ytd_start = max(pd.Timestamp(start), year_start)
    young = ytd_start > year_start
    book_ytd = pr.ret(p.equity, ytd_start, p.as_of)
    # A young book's indices start at its first fill, as the header's (owner, 23 Nov 2026: "2: from the
    # fill"); the book from the money put in. The table read +8.5% from 30 Sep beside +9.6% (S193 B8).
    # A record whose first fill falls after 31 Dec (the 750: fill 1 Jan 2026) measures its indices from
    # the fill too, as the By period table beside it does: the two read +0.6% and +0.7% for Nifty Total
    # Market (S236, site audit 28 Nov 2026).
    fill = first_fill(p)[1]
    idx_start = fill if fill is not None and (young or fill > ytd_start) else ytd_start
    vals = {k: pr.ret(p.indices[k], idx_start, p.as_of) for k, _ in YTD_ROWS if k in p.indices}
    ex_since = pr.books_since(p.exposure, ytd_start)
    vals["mix"] = pr.size_mix(ex_since, {k: p.indices[v] for k, v in SIZE_INDEX.items()}, p.as_of,
                              start=ytd_start)
    ytd = (f'<tr class="pf-hl"><th scope="row">The book, after costs</th><td class="dh-num dh-b {tone(book_ytd)}">{_fmt.pct(book_ytd, fraction=False)}</td><td></td></tr>'
           + "".join(f'<tr{" class=pf-hl" if k == "mix" else ""}><th scope="row">{e(n)}'
                     # the reason for its "–" in the row label (S193 E, R1)
                     + (f'<span class="dh-sub">{e(mw.no_such_index("Nano Cap and Ultra Nano Cap"))}</span>'
                        if k == "mix" and vals.get(k) is None else "")
                     + f'</th><td class="dh-num dh-b {tone(vals.get(k))}">{_fmt.pct(vals.get(k), fraction=False)}</td>'
                     f'<td class="dh-num {tone(None if vals.get(k) is None or book_ytd is None else book_ytd - vals[k])}">'
                     f'{sg(None if vals.get(k) is None or book_ytd is None else book_ytd - vals[k])}</td></tr>' for k, n in YTD_ROWS))
    grows = (f"Once the record is a year old, the table adds 12 months, 3 years, 5 years and a yearly rate since {_fmt.date(begun)}. "
             "Nothing is annualised before then." if not any(r[0] == "1 year" for r in rows) else
             f"A yearly rate since {_fmt.date(begun)} compounds the whole record to a return per 12 months.")
    mlast = p.market.dropna().index.max() if len(p.market.dropna()) else None
    if mlast is not None and mlast < p.as_of:
        # The Dashboard's sentence for the same cause (S193 E, S203 pf.ret.3).
        grows = (index_late_note(mlast, p.as_of, "Nifty Total Market and Momentum 50")
                 + " Today shows no Nifty Total Market figure. " + grows)
    return pf_sec([pf_head("pf-ret", "Returns", "the book after costs · price returns on both sides"),
                 '<div class="dh-pair"><div><div class="dh-cap"><b>By period</b><span>to ' + f"{p.as_of:%-d %b}" + '</span></div>'
                 '<div class="dh-scroll"><table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Period</th><th scope="col" class="dh-num">The book</th>'
                 '<th scope="col" class="dh-num">Nifty Total Market</th><th scope="col" class="dh-num">Lead, pts</th><th scope="col" class="dh-num">Momentum 50</th>'
                 f'</tr></thead><tbody>{per}</tbody></table></div><p class="dh-note">{e(grows)}</p></div>'
                 f'<div><div class="dh-cap"><b>{_fmt.since(begun) if young else "This year"} against other indices</b><span>{"to " + f"{p.as_of:%-d %b}" if young else f"since {idx_start:%-d %b %Y}"}</span></div>'
                 '<div class="dh-scroll"><table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Index</th>'
                 f'<th scope="col" class="dh-num">{_fmt.since(begun) if young else "This year"}</th>'
                 f'<th scope="col" class="dh-num">The book’s lead, pts</th></tr></thead><tbody>{ytd}</tbody></table></div>'
                 f'<p class="dh-note">{e(yardstick_line(p))}'
                 + ('The mix holds the four NSE size indices in the book’s own size split, reset at each rebalance (see Sector &amp; size). '
                    if vals.get("mix") is not None else
                    'A mix of NSE’s size indices cannot be built for it: Nano Cap and Ultra Nano Cap have no NSE index. ')
                 + f'{_fmt.PTS_NOTE}</p></div></div>'])


def book_size_groups(p: Page) -> list[tuple[str, float]]:
    """The two size groups holding most of the book at its last rebalance, with their weights (%), largest first
    ("Small Cap and Micro Cap" on the 750; "Nano Cap and Ultra Nano Cap" on the > ₹2,000 Cr list; S193 C); [] when
    the record holds no size split."""
    ex = p.exposure
    if ex is None or not len(ex):
        return []
    size = ex[ex["kind"] == "size"]
    if size.empty:
        return []
    last = size[size["date"] == size["date"].max()].groupby("name")["weight"].sum().sort_values(ascending=False)
    return [(_fmt.size(k), float(v)) for k, v in last.items() if v > 0][:2]


def yardstick_line(p: Page) -> str:
    """Why Nifty Total Market is not the book's only yardstick (S203 pf.ret.4): "most" only when the two largest size
    groups hold half the book or more; nothing when the record holds no size split (it named Small Cap and Micro Cap
    with no data behind them)."""
    groups = book_size_groups(p)
    if not groups:
        return ""
    words = " and ".join(n for n, _ in groups)
    if sum(w for _, w in groups) >= 50:
        return f"Most of the book is in {words}, so Nifty Total Market is not its only fair yardstick. "
    which = "groups are" if len(groups) > 1 else "group is"
    return f"The book’s largest size {which} {words}, so Nifty Total Market is not its only fair yardstick. "


def growth_spec(p: Page, raw: bool = False) -> dict:
    """The growth chart: ₹100 at the start for the book, Nifty500 Momentum 50 and Nifty Total Market, and each
    one's drawdown in %, to two places for the chart's JSON. raw=True keeps the figures unrounded for the table
    under the chart, which rounds them once, half up (S193 A13; S264 C09-005: the chart's two-place 99.25, from
    99.2463, read 99.3 when rounded a second time)."""
    eq = pr._clean(p.equity)
    base = float(eq.iloc[0])
    m = pr._clean(p.market).reindex(eq.index).ffill()
    mo = pr._clean(p.mom).reindex(eq.index).ffill()
    two = (lambda v: float(v)) if raw else (lambda v: round(float(v), 2))   # noqa: E731

    def norm(s):
        s0 = s.dropna()
        b = float(s0.iloc[0]) if len(s0) else np.nan
        return [None if pd.isna(v) else two(float(v) / b * 100) for v in s]
    dd = pr.drawdown_series(eq)
    ddm = pr.drawdown_series(m.dropna()).reindex(eq.index)
    return {"dates": [f"{d:%Y-%m-%d}" for d in eq.index], "book": [two(float(v) / base * 100) for v in eq],
            "market": norm(m), "mom": norm(mo), "dd": [two(v) for v in dd],
            "ddm": [None if pd.isna(v) else two(v) for v in ddm]}


def _start(p: Page) -> pd.Timestamp:
    """The first day of the system's record (the 750: 1 Jan 2026)."""
    from src.engine.systems import inception
    return inception(p.system).start_time


def capture_word(v: float, verb: str, days: str) -> str:
    """"Falls less on bad days", "Rises as much on good days" at 100% as shown (S203 pf.eq.6)."""
    shown = _fmt.fixed(v, 0)     # as the tile shows it, half up (glossary 12)
    return f"{verb} {'as much' if shown == '100' else 'less' if v < 100 else 'more'} on {days} days"


def tracking_line(te: float) -> str:
    """What a tracking error means, in one definition (S203 pf.eq.9; owner's answer 7: no worked +10% example)."""
    return (f"A tracking error of {_fmt.fixed(te, 1)}% means the book’s return over 12 months usually lands within about "
            f"{_fmt.fixed(te, 1)} points of Nifty Total Market’s, two years in three. On a typical day the two differ by about "
            f"{_fmt.fixed(te / np.sqrt(pr.YEAR), 1)} points (tracking error ÷ √{pr.YEAR}).")   # one constant (S264 T03-022)


def section_equity(p: Page) -> list:
    spec, exact = growth_spec(p), growth_spec(p, raw=True)
    f, fm = pr.falls(p.equity), pr.falls(pr._clean(p.market).loc[p.equity.index[0]:p.as_of])
    m = months_of(p)
    wme = pr.worst_month_end(list(m["book"].values()))
    wme_m = list(m["book"])[wme[1]] if wme and wme[1] >= 0 else None
    risks = pr.risk(p.equity, p.market)
    cap = pr.capture(p.equity, p.market)
    rk = risks[0] if risks else None
    mday = pr.daily_gaps(p.equity, p.market, first_fill(p)[1])
    mkt_on = float(mday["market"].get(f.worst_day_on, np.nan)) if f else np.nan
    falls = [("Below its peak today", _fmt.pct(f.now, fraction=False), "dh-watch" if f.now < 0 else "", f"Peak {dshort(f.peak_now, p.as_of)}", "",
              ("" if not fm else f"Nifty Total Market is at a new high ({dshort(fm.peak_now)})" if fm.now > -0.05
               else f"Nifty Total Market {_fmt.pct(fm.now, fraction=False)}, below its {dshort(fm.peak_now, p.as_of)} peak")),
             ("Max DD", _fmt.pct(f.worst, fraction=False), "dh-down",
              dspan(f.peak, f.low, p.as_of) + (f", recovered {dshort(f.recovered, p.as_of)}" if f.recovered is not None else ", not yet recovered"), "",
              (f"Nifty Total Market {_fmt.pct(fm.worst, fraction=False)} ({dspan(fm.peak, fm.low, p.as_of)})"
               + ("" if fm.recovered is not None else ", not yet recovered")) if fm else ""),
             ("Worst day", _fmt.pct(f.worst_day, fraction=False), "dh-down", dshort(f.worst_day_on, p.as_of), "", f"Nifty Total Market {_fmt.pct(mkt_on, fraction=False)} that day"),
             ("Worst month-end", _fmt.pct(wme[0], fraction=False) if wme else "–", "dh-down" if wme and wme[0] < 0 else "",
              (f"{wme_m:%B}" if wme_m.year == p.as_of.year else f"{wme_m:%B %Y}") if wme_m is not None else "", "", "Counting month-end values only")] if f else []
    risk_cells = []
    if rk:
        ratio = rk.vol / rk.market_vol
        risk_cells = [("Volatility, a year", f"{_fmt.fixed(rk.vol, 1)}%", "", f"Nifty Total Market {_fmt.fixed(rk.market_vol, 1)}%", "",
                       "Swings about as much as the index" if _fmt.fixed(ratio, 1) == "1.0"
                       else f"Swings about {_fmt.fixed(ratio, 1)} times as much as the index"),
                      # The beta to two places (S264 C08-047); the sentence reads it as a day's move, a percent, so
                      # one decimal (PAGE_DESIGN rule 1).
                      ("Beta", _fmt.fixed(rk.beta, BETA_PLACES), "", "How much it moves with Nifty Total Market", "",
                       f"On average, a 1% day for the index is a {_fmt.fixed(rk.beta, 1)}% book day"),
                      ("Tracking error", f"{_fmt.fixed(rk.tracking, 1)}%", "", "How far it strays from Nifty Total Market", "",
                       f"About {_fmt.fixed(rk.tracking / np.sqrt(pr.YEAR), 1)} points on a typical day"),
                      ("Up / down capture, 60 sessions", f"{_fmt.fixed(cap[0], 0)}% / {_fmt.fixed(cap[1], 0)}%" if cap else "–", "",
                       capture_word(cap[1], "Falls", "bad") if cap else "", "dh-up" if cap and cap[1] < 100 else "dh-down",
                       capture_word(cap[0], "Rises", "good") if cap else ""),
                      ("How they move together, 90 sessions", "–" if p.correlation is None else _fmt.fixed(p.correlation, 2), "",
                       "Average correlation of the holdings", "", "Low: the list is well spread" if p.correlation is not None and p.correlation < 0.3 else "")]
    windows = " · ".join(f"{r.label}, {r.sessions} sessions" for r in risks[:1])
    # A year of the book: from its first fill (the 1000: 2 Nov 2026), not the money-put-in point before it.
    began = first_fill(p)[1]
    second = (began if began is not None else p.equity.index[0] + pd.Timedelta(days=1)) + pd.DateOffset(years=1)
    more = ("" if len(risks) > 1 else f" · from {second:%B %Y} also the last 12 months and each year")
    rtable = ""
    if len(risks) > 1:
        rtable = ('<div class="dh-scroll"><table class="dh-tab dh-tab-s pf-wins"><thead><tr><th scope="col">Window</th><th scope="col" class="dh-num">Sessions</th>'
                  '<th scope="col" class="dh-num">Volatility</th><th scope="col" class="dh-num">Nifty Total Market</th><th scope="col" class="dh-num">Beta</th>'
                  '<th scope="col" class="dh-num">Tracking error</th></tr></thead><tbody>'
                  + "".join(f'<tr><th scope="row">{e(r.label)}</th><td class="dh-num">{r.sessions}</td><td class="dh-num">{_fmt.fixed(r.vol, 1)}%</td>'
                            f'<td class="dh-num">{_fmt.fixed(r.market_vol, 1)}%</td><td class="dh-num">{_fmt.fixed(r.beta, BETA_PLACES)}</td>'
                            f'<td class="dh-num">{_fmt.fixed(r.tracking, 1)}%</td></tr>'
                            for r in risks) + "</tbody></table></div>")
        same = pr.same_sessions(risks)   # S284 item 4 B (owner, 6 Dec 2026): identical rows say why
        if same:
            rtable += f'<p class="dh-note">{e(same)}</p>'
    return pf_sec([pf_head("pf-eq", "Equity, drawdown & risk", f"₹100 on {dshort(_start(p), p.as_of)}, daily"),
                 (Chart("growth", spec, {"label": "Growth of ₹100: the book, Nifty500 Momentum 50 and Nifty Total Market"})
                  if len(spec["dates"]) > 1 else   # a system's first days (Nifty 1000, Nov 2026): one point draws no line
                  f'<p class="dh-note">The growth chart starts once the book has two sessions; it has {len(spec["dates"])}.</p>'),
                 how(f"Top: what ₹100 put in on {_start(p):%-d %b %Y} has grown to, the book after costs against NSE’s Nifty500 Momentum 50 "
                     "and Nifty Total Market. Bottom: drawdown, how far each sat below its own highest close so far, every day.",
                     "A drawdown is today’s value against the highest value before it: (value ÷ peak) − 1. The max drawdown is the "
                     "deepest point; the worst day is a different measure, the biggest drop from one close to the "
                     "next; the worst month-end counts month-end values only.",
                     ["Date", "The book", "Momentum 50", "Nifty Total Market", "Book below peak", "Nifty Total Market below peak"],
                     [[d, _fmt.fixed(b, 1), "–" if mo is None else _fmt.fixed(mo, 1), "–" if mk is None else _fmt.fixed(mk, 1),
                       f"{_fmt.fixed(dd, 1)}%", "–" if dm is None else f"{_fmt.fixed(dm, 1)}%"]
                      for d, b, mo, mk, dd, dm in list(zip(exact["dates"], exact["book"], exact["mom"], exact["market"], exact["dd"],
                                                           exact["ddm"]))[::-5]]),
                 pf_kpis(falls, "pf-four"),
                 f'<div class="dh-cap"><b>Risk</b><span>{e(windows + more)}</span></div>', pf_kpis(risk_cells, "pf-five"), rtable,
                 how("Volatility: how much the book’s daily returns swing, scaled to a year. Beta: how much the book moves, on average, for a 1% "
                     "move in Nifty Total Market. Tracking error: how much the book’s return differs from Nifty Total Market’s, scaled to a year "
                     "(the spread of the daily gaps). Capture: on Nifty Total Market’s up days and down days, the book’s average move as a share "
                     "of the index’s.",
                     ((f"Worked out from {rk.sessions} sessions, so a rough guide until the book has a year. "
                       if rk and not pr.has_year(p.equity) else "")   # S193 B: the list's 22.9% rested on 34 sessions; S284 (d): a year by the calendar
                      + tracking_line(rk.tracking))
                     if rk else f"No risk figures yet: {mw.book_too_short(pr.RISK_MIN_SESSIONS, len(pr._clean(p.equity)))}.",   # S193 B7: read 0.0%
                     ["Measure", "The book", "Nifty Total Market"],
                     [["Volatility, a year", f"{_fmt.fixed(rk.vol, 1)}%", f"{_fmt.fixed(rk.market_vol, 1)}%"],
                      ["Beta", _fmt.fixed(rk.beta, BETA_PLACES), _fmt.fixed(1.0, BETA_PLACES)],
                      ["Tracking error", f"{_fmt.fixed(rk.tracking, 1)}%", mw.NOT_APPLICABLE], ["Sessions", str(rk.sessions), str(rk.sessions)]] if rk else [])])


def calendar_html(p: Page, show: str = "All") -> tuple[str, str, str]:
    m = months_of(p)
    cal = pr.calendar(m)
    names = {"book": "The book", "market": "Nifty Total Market", "lead": "Lead, pts", "mom": "Momentum 50", "n500": "Nifty 500, as recorded"}
    pick = {"All": list(names), "The book": ["book"], "Nifty Total Market": ["market"], "Lead": ["lead"], "Momentum 50": ["mom"]}.get(show, list(names))

    first, fill = first_fill(p)
    mark_month = first.month - 1 if fill is not None and first in m["book"] else None

    def cell(v, b=False, q=False, mark=False, na=False):
        # A month or quarter still to come does not apply yet: a blank cell, not "–" (R2; owner's answer 8).
        cls = "dh-num" + (" pf-q" if q else "") + (f" dh-b {tone(v)}" if b else "")
        sup = '<sup class="dh-muted">*</sup>' if mark and v is not None else ""
        # Not applicable is a blank cell, not "–" (S193 E, R2): the Nifty 500 was recorded by month only.
        return f'<td class="{cls}">{(mw.NOT_APPLICABLE if na else mw.DASH) if v is None else sg(v)}{sup}</td>'
    head = ('<thead><tr><th scope="col">%</th>' + "".join(f'<th scope="col" class="dh-num">{x}</th>' for x in MON)
            + "".join(f'<th scope="col" class="dh-num{" pf-q" if i == 0 else ""}">{q}</th>' for i, (q, _) in enumerate(pr.QUARTERS))
            + '<th scope="col" class="dh-num pf-q">Year</th></tr></thead>')
    body = ""
    this = pd.Period(p.as_of, "M")
    # S284 (c): the data ends on the month's last session, so that month is whole: a year closed in December reads
    # without "so far" (the launch midnight shows 2026 to its last close).
    closed = rc.closes_month(p.as_of)
    for y, row in cal.items():
        note = ("" if closed and this.month == 12 else f" · to the end of {this:%b}" if closed else f" · {this:%b} so far") \
            if y == this.year else ""
        body += f'<tr class="pf-yr"><th scope="rowgroup" colspan="18">{y}<span class="dh-muted">{e(note)}</span></th></tr>'
        for k in pick:
            r = row.get(k)
            if r is None:
                continue
            b = k in ("book", "lead")
            qs = r["quarters"] if k != "n500" else [None] * 4
            yr = r["year"]
            if k == "lead":
                bk, mk = row["book"], row["market"]
                qs = [None if a is None or c is None else a - c for a, c in zip(bk["quarters"], mk["quarters"])]
                yr = None if bk["year"] is None or mk["year"] is None else bk["year"] - mk["year"]
            body += (f'<tr class="{"dh-muted" if k == "n500" else ""}"><th scope="row">{names[k]}</th>'
                     + "".join(cell(v, b, mark=(y == first.year and i == mark_month), na=(y == this.year and i + 1 > this.month))
                               for i, v in enumerate(r["months"]))
                     + "".join(cell(v, b, i == 0, na=(k == "n500" or (y == this.year and 3 * i + 1 > this.month)))
                               for i, v in enumerate(qs)) + cell(yr, b, True, na=(k == "n500")) + "</tr>")
    body += (f'<tr class="pf-yr pf-ghost"><th scope="rowgroup" colspan="18">{this.year + 1}<span class="dh-muted"> · from January, a row group '
             'like the one above; each year adds its own</span></th></tr>') if len(cal) == 1 else ""
    foot = (f'<p class="dh-note">* {first:%b %Y}, the first month: from the fill, {fill:%-d %b}. A system\u2019s first month has '
            'no book before it, so the book and every index start at its first fill.</p>' if mark_month is not None else "")
    # One footnote for the grid's "–" (S193 E, R1): the months before the system's record (S203 pf.cal.2).
    if first.month > 1:
        foot += f'<p class="dh-note">{e(mw.column_note("a month", f"before {first:%b %Y}, {mw.system_too_young()}"))}</p>'
    grid = f'<div class="dh-scroll"><table class="dh-tab pf-grid pf-nw">{head}<tbody>{body}</tbody></table></div>{foot}'
    # Calendar and financial years
    ys = ""
    for y, row in cal.items():
        fy, fm = pr.falls(pr.year_slice(p.equity, y)), pr.falls(pr.year_slice(p.market, y))
        bk, mk = row["book"], row["market"]
        ahead = sum(1 for a, c in zip(bk["months"], mk["months"]) if a is not None and c is not None and a > c)
        nmon = sum(1 for a in bk["months"] if a is not None)
        lead = None if bk["year"] is None or mk["year"] is None else bk["year"] - mk["year"]
        ys += (f'<tr><th scope="row">{y}{", so far" if y == this.year and not (closed and this.month == 12) else ""}</th><td class="dh-num dh-b {tone(bk["year"])}">{_fmt.pct(bk["year"], fraction=False)}</td>'
               f'<td class="dh-num">{_fmt.pct(mk["year"], fraction=False)}</td><td class="dh-num dh-b {tone(lead)}">{sg(lead)}</td><td class="dh-num">{_fmt.pct(row["mom"]["year"], fraction=False)}</td>'
               f'<td class="dh-num">{ahead} of {nmon}</td><td class="dh-num dh-down">{_fmt.pct(fy.worst, fraction=False) if fy else "–"}'
               f'<span class="dh-sub">Nifty Total Market {_fmt.pct(fm.worst, fraction=False) if fm else "–"}</span></td></tr>')
    years = ('<div class="dh-scroll"><table class="dh-tab dh-tab-s pf-nw"><thead><tr><th scope="col">Year</th><th scope="col" class="dh-num">Book</th>'
             '<th scope="col" class="dh-num">Nifty Total Market</th><th scope="col" class="dh-num">Lead, pts</th><th scope="col" class="dh-num">Momentum 50</th>'
             f'<th scope="col" class="dh-num">Months ahead</th><th scope="col" class="dh-num">Max DD</th></tr></thead><tbody>{ys}</tbody></table></div>')
    fys = ""
    first = min(m["book"]) if m["book"] else this
    for lab, vals, ps in pr.financial_years({k: m[k] for k in ("book", "market", "mom")}):
        fy_end = pd.Period(f"{lab[3:7]}-04", "M") + 11
        part = (" so far" if fy_end - 11 <= this <= fy_end and not (closed and this == fy_end) else "")
        partial = f"{MON[ps[0].month - 1]}–{MON[ps[-1].month - 1]} only, from the start" if ps and ps[0] == first and ps[0].month != 4 else ""
        lead = None if vals["book"] is None or vals["market"] is None else vals["book"] - vals["market"]
        fys += (f'<tr><th scope="row">{e(lab)}{"," + part if part else ""}<span class="dh-sub">{e(partial)}</span></th>'
                f'<td class="dh-num dh-b {tone(vals["book"])}">{_fmt.pct(vals["book"], fraction=False)}</td><td class="dh-num">{_fmt.pct(vals["market"], fraction=False)}</td>'
                f'<td class="dh-num dh-b {tone(lead)}">{sg(lead)}</td><td class="dh-num">{_fmt.pct(vals["mom"], fraction=False)}</td></tr>')
    fyt = ('<div class="dh-scroll"><table class="dh-tab dh-tab-s pf-nw"><thead><tr><th scope="col">Year</th><th scope="col" class="dh-num">Book</th>'
           '<th scope="col" class="dh-num">Nifty Total Market</th><th scope="col" class="dh-num">Lead, pts</th><th scope="col" class="dh-num">Momentum 50</th>'
           f'</tr></thead><tbody>{fys}</tbody></table></div>')
    return grid, years, fyt


def month_bars_spec(p: Page) -> dict:
    m = months_of(p)
    ps = sorted(m["book"])      # the book's whole record (S193 H: a record opens on all of it)
    this = pd.Period(p.as_of, "M")
    # A month with no market figure is a gap, not a 0.0 bar, and the kit rounds each lead once (S264 C09-008).
    return {"values": [None if _fmt._finite(m["lead"][k]) is None else float(m["lead"][k]) for k in ps],
            # Two Januaries under one axis need their year, as the Dashboard's chart of these months writes it (S311).
            "labels": [f"{k:%b}" + ("" if ps[0].year == ps[-1].year else f" ’{k:%y}") for k in ps],
            # The night a book is bought its month has no figure yet: the last bar is then a finished month, and says
            # so (1 Dec 2026, the chart ended at 30 Nov and the S164 date audit rightly asked why; S263).
            # On the month's last evening the month is whole: no "so far" (S284 (c)).
            "full": [f"{k:%B %Y}" + ("" if k == this and rc.closes_month(p.as_of) else ", so far" if k == this
                                     else ", the last finished month" if i == len(ps) - 1 else "")
                     for i, k in enumerate(ps)],
            "dates": [f"{min(p.as_of, k.end_time):%Y-%m-%d}" for k in ps],
            "unit": "pts against Nifty Total Market", "xn": 12, "valueLabels": True, "vdp": 1, "height": 170}


def exposure_note(system: str) -> str:
    """The note under "Sector & size" (S203 pf.exp.2). Only the 750's weights are kept: `data/book_exposure.csv`, first
    written 21 Nov 2026 and a month added at each freeze. The other systems' are worked out on each visit from the
    labels each book's cap read (`record_cap`: today's labels, and Nano Cap's NSE sector from the January 2027 book,
    S226), so the note says so (S293 (d), S289 item 44; the Backtest's "Sector cap" note)."""
    from src.engine.extra_universe import SYSTEM_750
    from src.engine.model_record import nse_cap_since

    if system == SYSTEM_750:
        return ("Each rebalance’s sector and size weights are worked out from that month’s book and kept once the month is "
                "frozen, so later list changes do not move them. Size is by NSE’s index lists on each date; sectors are the "
                "record’s own. The months before 21 Nov 2026 were worked out that day, with that day’s labels.")
    if nse_cap_since(system) is not None:
        # Nano Cap's cap reads NSE's sector from the January 2027 book (S226, model_record.record_cap); the page's
        # sectors are each book's own, so the note names the switch.
        return ("Each rebalance’s size weights are worked out from that month’s book, by NSE’s index lists on each date. "
                "Its sectors are the ones each book was capped under: NSE’s sectors from the January 2027 book, today’s "
                "labels before it (labels from outside NSE’s lists are dated only from 4 Dec 2026).")
    return ("Each rebalance’s size weights are worked out from that month’s book, by NSE’s index lists on each date. Its "
            "sectors are today’s labels for every month, so a later label change moves the whole history (labels from "
            "outside NSE’s lists are dated only from 4 Dec 2026).")


def month_gap_note(p: Page) -> str:
    """One line under the month chart naming each month drawn as a gap and why, or "" when none is (S293 (f), S289
    item 9; ONS column charts: "use annotations to explain the absence of data and the reason behind it")."""
    m = months_of(p)
    gaps = [k for k in sorted(m["book"]) if _fmt._finite(m["lead"][k]) is None]
    if not gaps:
        return ""
    names = ", ".join(f"{k:%b %Y}" for k in gaps)
    return (f'<p class="dh-note">No bar for {names}: Nifty Total Market has no close to measure '
            f'{"that month" if len(gaps) == 1 else "those months"} from, so there is no lead to draw.</p>')


def day_section(p: Page) -> list:
    g = pr.daily_gaps(p.equity, p.market, first_fill(p)[1])
    if len(g) < 6:
        # A system's first week (Nifty 1000 from Nov 2026, S175): five sessions back is not there yet.
        return pf_sec([pf_head("pf-day", "Day by day against Nifty Total Market", "Day P&L in context"),
                     f'<p class="dh-note">Day by day starts once the book has six sessions; it has {len(g)}.</p>'])
    last = g.tail(20)
    five = (pr.ret(p.equity, g.index[-6], g.index[-1]), pr.ret(pr._clean(p.market).reindex(p.equity.index).ffill(), g.index[-6], g.index[-1]))
    t = g.iloc[-1]
    beat20, beat = int((last["gap"] > 0).sum()), int((g["gap"] > 0).sum())
    cells = [("Today", sg(t["gap"], 1, " pts"), tone(t["gap"]), f"Book {_fmt.pct(t['book'], fraction=False)}, Nifty Total Market {_fmt.pct(t['market'], fraction=False)}", "", ""),
             ("Last 5 sessions", sg(five[0] - five[1], 1, " pts") if None not in five else "–", tone(None if None in five else five[0] - five[1]),
              f"Book {_fmt.pct(five[0], fraction=False)}, Nifty Total Market {_fmt.pct(five[1], fraction=False)}", "", ""),
             ("Last 20 sessions", f"{beat20} of {len(last)}", "dh-up" if beat20 > len(last) / 2 else "dh-watch", "Sessions the book beat Nifty Total Market", "", ""),
             (f"Since {dshort(g.index[0], p.as_of)}", f"{beat} of {len(g)}", "dh-up" if beat > len(g) / 2 else "dh-watch",
              f"Sessions the book beat Nifty Total Market, {_fmt.fixed(beat / len(g) * 100, 0)}%", "", "")]
    # 4 dp: the bars print 1 dp ("dp": 1) and round once (S264 C05-041).
    spec = {"values": [round(float(v), 4) for v in last["gap"]], "labels": [dshort(d) for d in last.index],
            "full": [f"{d:%-d %b %Y}" for d in last.index], "dates": [f"{d:%Y-%m-%d}" for d in last.index],
            "unit": "pts against Nifty Total Market", "dp": 1, "xn": 5,
            "lastLabel": "Today", "height": 170}
    return pf_sec([pf_head("pf-day", "Day by day against Nifty Total Market", "Day P&L in context"), pf_kpis(cells, "pf-four"),
                 '<div class="dh-cap"><b>The book against Nifty Total Market, last 20 sessions</b><span>points</span></div>',
                 Chart("bars", {**spec, "range": DAY_RANGE}, {"label": "The book's daily lead over Nifty Total Market, last 20 sessions"}),
                 how("Each session, the book’s day less Nifty Total Market’s day, in points.",
                     "One day says little; a run of bars on one side says more.",
                     ["Session", "Book", "Nifty Total Market", "Lead, pts"],
                     [[f"{d:%-d %b %Y}", _fmt.pct(r.book, fraction=False), _fmt.pct(r.market, fraction=False), sg(r.gap)] for d, r in last.iloc[::-1].iterrows()])])


def trade_stats(p: Page) -> dict:
    t = p.history.get("trades")
    if not isinstance(t, pd.DataFrame) or t.empty:
        return {}
    closed = t[(t["Status"] == "Closed") & t["Return %"].notna()].copy()
    closed["r"] = closed["Return %"].astype(float) * 100
    # The counts, wins and losses are the Backtest's (S264 C09-009: a 0.0% trade was a loss here, neither there).
    k = bp.trade_stats(t)

    def pc(key: str) -> float | None:
        """An engine return, a fraction, in percent as this page shows it."""
        v = k.get(key)
        return None if v is None else float(v) * 100
    exits = []
    hc, _, _ = sell_lines(p.cfg)
    for key, name, sub in EXIT_NAMES:
        g = closed[closed["Reason for Exit"].astype(str).str.contains(key, case=False)]
        if len(g):
            exits.append((name, sub.format(hc=hc, **exit_words(g["Exit Date"])), len(g), float(g.r.mean()), float(g.r.median())))
    tb = p.history.get("tradebook")
    bought = []
    if isinstance(tb, pd.DataFrame) and len(tb):
        for per, g in tb.groupby("Period", sort=False):
            start = pd.to_datetime(str(per).split("→")[0].strip(), errors="coerce")
            bought.append((start, int(g["Action"].str.contains("BUY").sum()), int(g["Action"].str.contains("SELL").sum()),
                           int(g["Action"].str.contains("HOLD").sum())))
    bought.sort()
    return {"closed": k.get("closed", 0), "open": k.get("open", 0), "wins": round(k.get("won", 0.0) * k.get("closed", 0)),
            "avg_win": pc("avg_win"), "med_win": pc("med_win"), "avg_loss": pc("avg_loss"), "med_loss": pc("med_loss"),
            "hold": k.get("median_days", float("nan")), "hold_win": k.get("hold_win"), "hold_loss": k.get("hold_loss"),
            "exits": exits, "best": closed.nlargest(3, "r"), "worst": closed.nsmallest(3, "r"), "rebal": bought}


def _days(v) -> str:
    """A median holding period, or a dash when there is none to take."""
    return "–" if v is None or pd.isna(v) else _fmt.fixed(v, 0)


def _rebalances(n: int) -> str:
    return f"{n} rebalance{'s' if n != 1 else ''}"


def changed_tile(reb: list, n_hold: int) -> tuple:
    """The "Changed at a rebalance" tile (S203 pf.tr.4): the holdings count from the book, not a typed 20; the two
    months named for what they are. `reb`: (start, bought, sold, held) per rebalance, the first book first."""
    after = reb[1:]
    if not after:
        return ("Changed at a rebalance", mw.DASH, "", "", "", mw.SYSTEM_TOO_YOUNG.capitalize())
    avg = sum(b for _, b, _, _ in after) / len(after)
    lo = min(after, key=lambda r: r[1])
    last = reb[-1]
    return ("Changed at a rebalance", f"{_fmt.fixed(avg, 0)} of {n_hold}", "", f"On average since {after[0][0]:%B}", "",
            f"Latest {last[0]:%B} {last[1]} · fewest {lo[0]:%B} {lo[1]}")


def section_trades_top(p: Page, s: dict) -> list:
    if not s:
        return pf_sec([pf_head("pf-trades", "Trades", "no trades yet")])
    if not s.get("closed"):
        # A system's first month (Nifty 1000 from Nov 2026, S175): trades are open, none closed.
        # Left open like the full section below: render() closes it.
        return ['<section class="dh-sec pf-sec">',
                pf_head("pf-trades", "Trades", f"0 closed · {s.get('open', 0)} open · {_rebalances(len(s.get('rebal') or []))}"),
                '<p class="dh-note">No trade has closed yet; these figures start with the first exit.</p>']
    reb = s["rebal"]
    cells = [("Trades won", f"{_fmt.fixed(s['wins'] / s['closed'], 0, fraction=True)}%", "dh-watch" if s["wins"] / s["closed"] < 0.5 else "dh-up",
              f"{s['wins']} of {s['closed']} closed", "", ""),
             ("Average win", _fmt.pct(s["avg_win"], fraction=False), "dh-up", f"Median {_fmt.pct(s['med_win'], fraction=False)}", "", "A few large winners carry it"
              if s["avg_win"] and s["med_win"] and s["avg_win"] > 2 * s["med_win"] else ""),
             ("Average loss", _fmt.pct(s["avg_loss"], fraction=False), "dh-down", f"Median {_fmt.pct(s['med_loss'], fraction=False)}", "", ""),
             # A side with no closed trade has no median (Combined, 21 Nov 2026: no closed loser yet).
             ("Held, median", _days(s["hold"]) + " days", "", f"Winners {_days(s['hold_win'])} · losers {_days(s['hold_loss'])}", "", ""),
             changed_tile(reb, len(p.table))]
    ex = "".join(f'<tr><th scope="row">{e(n)}<span class="dh-sub">{e(sub)}</span></th><td class="dh-num">{k}</td>'
                 f'<td class="dh-num {tone(a)}">{_fmt.pct(a, fraction=False)}</td><td class="dh-num {tone(md)}">{_fmt.pct(md, fraction=False)}</td></tr>' for n, sub, k, a, md in s["exits"])

    def held(r):
        a = pd.to_datetime(r["Entry Date"], errors="coerce")
        b = pd.to_datetime(str(r["Exit Date"])[:11], errors="coerce")
        return dspan(a, b, p.as_of) if pd.notna(a) and pd.notna(b) else ""
    bw = "".join(f'<tr><th scope="row">{e(str(r.Symbol))}</th><td>{held(r)}</td><td class="dh-num {tone(r.r)}">{_fmt.pct(r.r, fraction=False)}</td></tr>'
                 for df in (s["best"], s["worst"]) for _, r in df.iterrows())
    return ['<section class="dh-sec pf-sec">', pf_head("pf-trades", "Trades", f"{s['closed']} closed · {s['open']} open · {_rebalances(len(reb))}"),
            pf_kpis(cells, "pf-five"),
            '<div class="dh-pair"><div><div class="dh-cap"><b>Which rule closed each trade</b><span>' + f"{s['closed']} closed" + '</span></div>'
            '<div class="dh-scroll"><table class="dh-tab dh-tab-s"><thead><tr><th scope="col">Sell rule</th><th scope="col" class="dh-num">Trades</th>'
            f'<th scope="col" class="dh-num">Average</th><th scope="col" class="dh-num">Median</th></tr></thead><tbody>{ex}</tbody></table></div></div>'
            '<div><div class="dh-cap"><b>Best trades and worst trades</b><span>closed</span></div><div class="dh-scroll"><table class="dh-tab dh-tab-s">'
            '<thead><tr><th scope="col">Stock</th><th scope="col">Held</th><th scope="col" class="dh-num">Return</th></tr></thead>'
            f'<tbody>{bw}</tbody></table></div></div></div>']


HISTORY_NOTE = ("A trade is one stock from the day it was bought to the day it was sold. A rebalance line is one stock’s action in one "
                "month (bought, sold or kept), so a stock held five months has five lines and one trade. Signal is the close the rule read; "
                "the fill is the next session.")


def history_note(ledger: dict | None) -> str:
    """The trade history's note, with the ledger's price basis (S264 C09-004: it said "NSE’s closes" of a Screener-first ledger)."""
    basis = price_basis(ledger)
    return HISTORY_NOTE + (f" Prices are {basis}." if basis else "")


def history_spec(trades: pd.DataFrame, tb: pd.DataFrame | None, rebal: list) -> dict:
    def iso(v):
        return None if v is None or pd.isna(v) else f"{pd.Timestamp(v):%Y-%m-%d}"

    def num(v):
        return None if v is None or pd.isna(v) else float(v)
    # Prices and returns unrounded: the page rounds once, half up (S193 A13).
    rows = [[r["Symbol"], r["Industry"], iso(r["Entry signal date"]), iso(r["Entry date"]), float(r["Entry price"]),
             None if pd.isna(r["Entry rank"]) else int(r["Entry rank"]), num(r["Entry weight %"]), iso(r["Exit signal date"]),
             iso(r["Exit date"]), num(r["Exit price"]),
             # A live-month row without an entry date has no days held, a closed trade without an entry no return:
             # None, not int(NaN), which stopped the Trade history and the Systems section (S310 F16).
             None if pd.isna(r["Exit rank"]) else int(r["Exit rank"]), num(r["Return %"]),
             None if pd.isna(r["Days held"]) else int(r["Days held"]),
             re.sub(r" \(< \d+ EMA\)", "", str(r["Exit rule"])), r["Status"]] for r in trades.to_dict("records")]
    lines = []
    if isinstance(tb, pd.DataFrame) and len(tb):
        months: dict[str, str] = {}       # a run's period is on every line of it: its month is read once (S343)
        for r in tb.iloc[::-1].to_dict("records"):
            a, period = str(r["Action"]), str(r["Period"])
            if period not in months:
                start = pd.to_datetime(period.split("→")[0].strip(), errors="coerce")
                months[period] = f"{start:%b %Y}" if pd.notna(start) else ""
            lines.append([months[period], "BUY" if "BUY" in a else "SELL" if "SELL" in a else "HOLD",
                          str(r["Symbol"]), num(r.get("Price")), num(r.get("Weight %")), str(r.get("Reason / Signal", ""))])
    return {"trades": rows, "lines": lines, "rebal": [[f"{d:%b}", b, sl, k, f"{d:%-d %b %Y}"] for d, b, sl, k in rebal],
            "views": [["trades", "Trades", "Trades, entry to exit: all, winners, losers or open"],
                      ["lines", "Rebalance lines", "Rebalance lines, month by month: all, buy, sell or hold"]],
            "filters": {"trades": [["all", "All"], ["win", "Winners"], ["loss", "Losers"], ["open", "Open"]],
                        "lines": [["all", "All"], ["BUY", "Buy"], ["SELL", "Sell"], ["HOLD", "Hold"]]}}


def _and(names: list[str]) -> str:
    """"the 750", "the 750 and the 1000", "the 750, the 1000 and the list"; "" for none (it read "all of them")."""
    names = [f"the {n}" for n in names]
    if not names:
        return ""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" and {names[-1]}"


def window_line(common: str, systems: list[str]) -> str:
    """What "Since {day}" is (S203 pf.sys.1): the verb agrees with the systems in it; the rule a new system waits on is
    a frozen month (S194 F5), not a full one."""
    if not systems:
        return ""
    who = _and(systems)
    traded = (f"the window {who} has traded since it began" if len(systems) == 1 else
              f"the window that {who} have {'both' if len(systems) == 2 else 'all'} traded")
    return (f"“Since {common}” is {traded}, so it is the fair comparison. It grows as the systems age. "
            "A new system joins it once its first full month is frozen. ")


def section_systems(p: Page) -> list:
    if not p.systems:
        return []
    _, common, k = p.systems[0]
    total = len(p.systems) - 2                   # less the "common" entry and the market row
    word = _NUMBER_WORDS.get(k, str(k))
    rows = "".join(
        f'<tr class="{"dh-muted" if not started else ""}"><th scope="row">{e(n)}{f"<span class=dh-sub>{e(sub)}</span>" if sub else ""}</th>'
        # An ended system has no month so far: a blank cell, as the market's start (S198 (e) D4).
        f'<td class="dh-num {tone(m)}">{mw.NOT_APPLICABLE if sub.startswith(ENDED) and m is None else _fmt.pct(m, fraction=False)}</td><td class="dh-num {tone(c)}">{_fmt.pct(c, fraction=False)}</td>'
        # The market has no start of its own: a blank cell, not "–" (S193 E, R2).
        f'<td class="dh-num {tone(o)}">{mw.NOT_APPLICABLE if n == "Nifty Total Market" and o is None else _fmt.pct(o, fraction=False)}</td><td>{e(started)}</td></tr>'
        for n, sub, m, c, o, started in p.systems[1:])
    young = [n for n, sub, _m, c, _o, _st in p.systems[1:-1]
             if c is None and not sub.startswith(ENDED) and sub != UNREAD]
    unread = [n for n, sub, *_ in p.systems[1:-1] if sub == UNREAD]
    unread_line = (f"The figures so far in {pd.Timestamp(p.as_of):%B} could not be read just now for {_and(unread)}, "
                   f"so {'its' if len(unread) == 1 else 'their'} row is left blank rather than stopped at the last "
                   "frozen month. " if unread else "")
    gone = [(n, sub) for n, sub, *_ in p.systems[1:-1] if sub.startswith(ENDED)]
    gone_line = "".join(f"{n} {sub}: its figures run to then, a shorter window than the others'. " for n, sub in gone)
    dash = mw.column_note(f"Since {common}", f"{mw.SYSTEM_TOO_YOUNG} ({_and(young)})") if young else ""
    shadow, waiting = _shadows()
    return pf_sec([pf_head("pf-sys", f"{_NUMBER_WORDS.get(total, str(total)).capitalize()} systems, side by side",
                       "compared over the same window"),
                 f'<div class="dh-scroll"><table class="dh-tab dh-tab-s pf-sys"><thead><tr><th scope="col">System</th><th scope="col" class="dh-num">{_fmt.month_tile(p.as_of)}</th>'
                 f'<th scope="col" class="dh-num">Since {e(common)}, all {word}</th><th scope="col" class="dh-num">Since it started</th><th scope="col">Started</th>'
                 f'</tr></thead><tbody>{rows}</tbody></table></div>',
                 f'<p class="dh-note">{e(window_line(common, [r[0] for r in p.systems[1:-1] if r[3] is not None and (r[0], r[1]) not in gone]))}'
                 + (f'{e(dash)} ' if dash else '') + e(gone_line) + e(unread_line) + '</p>',
                 shadow_table(shadow, waiting)])


def shadow_rows(live: dict, ledgers: dict) -> tuple[list[tuple], list[str]]:
    """Each shadow book with a frozen month, against the Nifty 750 record over the same months (S243; user, 24 Dec
    2026: "Add a table of practice-book returns to Portfolio approved"; PORTFOLIO_REQUIREMENTS 17).

    `live`: the 750 record's {month: % return}; `ledgers`: {Shadow: its ledger}. A row: (name, how it differs, months,
    first month, its return %, the 750 book's over those months %, the lead in points). A month with no figure on either
    side leaves that figure blank, never compounded round (portfolio_report.chain). Second: the shadows with no month
    yet, each with its first."""
    rows, waiting = [], []
    for book, led in ledgers.items():
        name = book.name.replace(" (shadow)", "")
        # The breadth book's own return is its overlay's: the engine's month is before the cash it holds (TRACK_RECORD.md).
        got = {pd.Period(k, "M"): (v.get("overlay") or {}).get("strategy") if book.breadth_rule else v.get("strategy")
               for k, v in (led.get("months") or {}).items()}
        if not got:
            waiting.append(f"{name} (from {book.inception.strftime('%b %Y')})")
            continue
        mine = pr.chain(None if v is None else float(v) * 100 for v in got.values())
        theirs = pr.chain(live.get(m) for m in got)
        rows.append((name, book.note, len(got), min(got).strftime("%b %Y"), mine, theirs,
                     None if mine is None or theirs is None else mine - theirs))
    return rows, waiting


def _shadows() -> tuple[list[tuple], list[str]]:
    from src.engine.track_record import LEDGER_PATH, SHADOWS, load_ledger

    def read(path, start=None) -> dict:
        try:
            return load_ledger(path, start)
        except (ValueError, OSError):
            return {}

    live = {pd.Period(k, "M"): float(v["strategy"]) * 100 for k, v in (read(LEDGER_PATH).get("months") or {}).items()
            if v.get("strategy") is not None}
    return shadow_rows(live, {b: read(b.ledger_path, b.inception) for b in SHADOWS.values()})


def shadow_table(rows: list[tuple], waiting: list[str]) -> str:
    """The shadow books: a table of those with a frozen month, and one line naming the rest. No count of how many are
    ahead: a book with a few months says nothing yet (S243's recommendation, approved with the table)."""
    head = '<h3 class="dh-h3">Shadow systems, recorded but not traded</h3>'
    if not rows:
        return f'{head}<p class="dh-note">None has a finished month yet: {e(", ".join(waiting))}.</p>'
    body = "".join(
        f'<tr><th scope="row">{e(name)}<span class="dh-sub">{k} month{"" if k == 1 else "s"}, from {e(first)}: {e(note)}</span></th>'
        f'<td class="dh-num {tone(mine)}">{_fmt.pct(mine, fraction=False)}</td><td class="dh-num {tone(live)}">{_fmt.pct(live, fraction=False)}</td>'
        f'<td class="dh-num {tone(lead)}">{_fmt.pts(lead, fraction=False)}</td></tr>'
        for name, note, k, first, mine, live, lead in rows)
    rest = f'<p class="dh-note">No finished month yet: {e(", ".join(waiting))}.</p>' if waiting else ""
    return (f'{head}<div class="dh-scroll"><table class="dh-tab dh-tab-s pf-shadow"><thead><tr><th scope="col">Shadow system</th>'
            '<th scope="col" class="dh-num">Since it started</th><th scope="col" class="dh-num">Nifty 750 book, same months</th>'
            f'<th scope="col" class="dh-num">Lead</th></tr></thead><tbody>{body}</tbody></table></div>'
            '<p class="dh-note">Each follows the Nifty 750 book’s list with other rules, on paper only. Finished months only. '
            f'A few months cannot tell a better rule from luck.</p>{rest}')


PF_CSS = """
.dh-tab.pf-shadow{width:auto}.pf-shadow th,.pf-shadow td{padding-right:22px}
.pf-shadow thead th{vertical-align:bottom}.pf-shadow thead th.dh-num{white-space:normal;min-width:10ch;max-width:15ch}
.pf-shadow th[scope=row]{white-space:normal;min-width:17ch;max-width:60ch}
.pf-shadow th[scope=row] .dh-sub{display:block;white-space:normal;font-weight:400}
.pf-head{padding:18px 0 14px;display:flex;flex-direction:column;gap:12px;border-bottom:1px solid var(--c-rule)}
.dh .pf-title{margin:0!important;padding:0!important;font-family:var(--font-serif)!important;font-weight:400!important;font-size:var(--fs-44)!important;line-height:1.1!important;max-width:36ch}
.pf-kick{margin:0;font-size:var(--fs-12);font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--c-muted)}
.pf-sub{margin:0;font-size:var(--fs-17);color:var(--c-text_2);max-width:80ch}
.pf-nav{border-top:1px solid var(--c-rule_soft);padding-top:10px}
.pf-sec{padding-top:26px;gap:16px}
.pf-shead{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px;scroll-margin-top:64px}
.dh .pf-h2{margin:0!important;padding:0!important;font-family:var(--font-serif)!important;font-size:var(--fs-30)!important;font-weight:400!important;letter-spacing:0!important;line-height:1.15!important}
.pf-sc{font-size:var(--fs-13);color:var(--c-muted)}
.pf-five{grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr))}
.pf-four{grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr))}
.pf-ihead,.pf-irow{display:grid;grid-template-columns:minmax(150px,230px) minmax(0,340px) 64px 64px 84px 76px;justify-content:start;gap:6px 16px;align-items:center}
.pf-ihead{font-size:var(--fs-12);color:var(--c-muted);border-bottom:1px solid var(--c-ink);padding:4px 0;align-items:end}
/* Heading cells wrap (S281): .dh-num keeps figures on one line, and a heading held to one line ran past its column -
   "Over / under" 17px past the phone's edge, "The > ₹2,000 Cr list" into the next heading on a computer. */
.pf-ihead .dh-num{font-family:var(--font-ui);white-space:normal}
.pf-irow{padding:5px 0;border-bottom:1px solid var(--c-rule_soft);font-size:var(--fs-13)}
.pf-nm{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pf-nm small{font-weight:400;font-size:var(--fs-12);color:var(--c-muted);margin-left:6px}
.pf-ibar{position:relative;height:14px;background:var(--c-rule_soft);border-radius:2px;display:block}
.pf-ibar i{position:absolute;left:0;top:0;bottom:0;background:var(--c-ink);border-radius:2px}
.pf-ibar b{position:absolute;top:-4px;bottom:-4px;width:0;border-left:2px dashed var(--c-muted)}
.pf-srow{display:grid;grid-template-columns:34px 1fr;gap:10px;align-items:center;margin-bottom:5px;font-size:var(--fs-13)}
.pf-thin{height:20px}.pf-thin i{font-size:var(--fs-12);padding-left:5px}.dh-sz-large,.dh-sz-mid{color:var(--c-white)}
.pf-gap{margin-top:14px}
.pf-key{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:var(--fs-12);color:var(--c-muted);margin-top:6px}
.pf-key span{display:flex;align-items:center;gap:6px}.pf-key i{width:12px;height:12px;border-radius:3px;display:inline-block}
.dh-tab.pf-heat{min-width:560px}.pf-heat th,.pf-heat td{padding:3px 6px!important;line-height:1.3}.pf-heat thead th.dh-num{text-align:center!important}.pf-hc{text-align:center!important;font-size:var(--fs-12);border:1px solid var(--c-white)}
.pf-corrbox{margin-top:var(--sp-4)}.pf-corrbox summary{cursor:pointer;font-weight:600;font-size:var(--fs-15)}.pf-corr th[scope=row],.pf-corr thead th{font-family:var(--font-mono);font-size:var(--fs-12)}
.pf-hl th,.pf-hl td{background:var(--c-fill_soft)}
.dh-tab.pf-grid{min-width:1060px}.pf-grid th,.pf-grid td{padding:7px 10px 7px 0}.pf-q{border-left:1px solid var(--c-rule)}
.pf-yr th{font-weight:700;padding-top:12px!important;border-bottom:1px solid var(--c-rule)!important}.pf-ghost th{font-weight:400}
.dh-tab.pf-sys{width:auto}.pf-sys th,.pf-sys td{padding-right:24px}
.pf-sec .dh-tab tbody th,.pf-nw tbody th{white-space:nowrap}.pf-sec .dh-tab thead th.dh-num{white-space:normal;vertical-align:bottom}
/* The risk windows table is drawn after a chart, in its own block with no .pf-sec around it. On a phone its row label
   ("Since 1 Jan 2026", from 31 Dec) took 3 lines and the table ran 31 px past its box (S278 rehearsal 1, 15 Dec 2026). */
@media (max-width:640px){.dh-tab.dh-tab-s.pf-wins th,.dh-tab.dh-tab-s.pf-wins td{padding:6px 6px 6px 0}.dh-tab.dh-tab-s.pf-wins th[scope=row]{min-width:5.6em}.dh-tab.dh-tab-s.pf-wins thead th{white-space:normal;vertical-align:bottom}}
@media (max-width:640px){.pf-four{grid-template-columns:1fr 1fr}.pf-head .pf-five .dh-kpi:last-child{grid-column:auto}.pf-head .pf-five .dh-kpi:first-child{grid-column:1/-1}.pf-sec .pf-five .dh-kpi:last-child:nth-child(odd){grid-column:1/-1}.dh .pf-h2{font-size:var(--fs-24)!important}.dh .pf-title{font-size:var(--fs-36)!important}
.pf-ihead,.pf-irow{grid-template-columns:minmax(0,1fr) 84px 48px 50px;gap:4px 10px}.pf-nm small{display:block;margin:0}
.pf-ihead>span:nth-child(4),.pf-ihead>span:nth-child(6),.pf-irow>span:nth-child(4),.pf-irow>span:nth-child(6){display:none}}
"""


def render(prices: pd.DataFrame, rank_df: pd.DataFrame, system: str | None = None) -> None:
    from src.engine.extra_universe import SYSTEM_750
    from src.engine.systems import inception, ledger_path
    from src.engine.track_record import load_ledger
    from src.loaders.price_loader import fetch_benchmark_history
    from src.ui import page_kit as kit
    from src.ui import system_param
    from src.ui.book_series import book_series
    from src.ui.canonical_book import current_book
    from src.core.config import MODEL_BOOK_CAPITAL

    system = system or system_param.current() or SYSTEM_750
    prices = prices if prices is not None else pd.DataFrame()
    benchmark_close = fetch_benchmark_history(period="5y")
    try:
        book, record = current_book(prices, benchmark_close, system)
    except (ValueError, KeyError) as exc:
        from src.core.logger import logger
        logger.error("Portfolio: the model book did not pass its check: %s", exc)
        kit.note("The model book could not be read just now.",
                 "The record itself is unchanged. Reload the page in a few minutes; the book shows again once its nightly check passes.", kind="warning")
        return
    if book.empty:
        # The page with no data, in the sentence Dashboard and Actions use (S193 E, R4, R5).
        kit.page_empty(mw.NO_MODEL_BOOK, mw.NO_MODEL_BOOK_WHY, kicker="Portfolio")
        return
    from src.ui.canonical_book import unpriced_note
    if (note := unpriced_note(record)) is not None:
        kit.note(*note, kind="warning")
    try:
        ledger = load_ledger(ledger_path(system), inception(system))
    except (ValueError, OSError) as exc:
        from src.core.logger import logger
        logger.error("Portfolio: the track record's ledger could not be read: %s", exc)
        kit.note("The track record could not be read just now.",
                 "The model book is unchanged. Reload the page in a few minutes.", kind="warning")
        return
    series = book_series(book, record, ledger, rank_df, prices, benchmark_close, MODEL_BOOK_CAPITAL)
    if series is None:
        kit.note("The model book’s holdings could not be valued just now.", "Reload the page in a few minutes.", kind="warning")
        return
    with st.spinner("Reading the record…"):
        p = gather(series, record, ledger, rank_df, system, benchmark_close)
    st.html(f"<style>{HOME_CSS}{PF_CSS}</style>")
    s = trade_stats(p)
    emit(header(p) + section_book(p) + section_exposure(p) + section_returns(p) + section_equity(p))

    # Calendar returns: the series switch is a widget, so the section is drawn in pieces.
    emit(['<section class="dh-sec pf-sec">', pf_head("pf-cal", "Calendar returns", "every month, quarter and year; each new year adds a row"),
          '<div class="dh-cap"><b>Month by month</b><span>the book’s lead over Nifty Total Market, points</span></div>',
          Chart("bars", {**month_bars_spec(p), "range": MONTH_RANGE}, {"label": "The book's lead over Nifty Total Market by month"}),
          *filter(None, [month_gap_note(p)])])     # nothing at all when every month has its bar (no empty block)
    show = st.pills("Show", ["All", "The book", "Nifty Total Market", "Lead", "Momentum 50"], default="All", key="pf_cal_show",
                    label_visibility="collapsed") or "All"
    grid, years, fys = calendar_html(p, show)
    emit(['<div class="dh-cap"><b>Months and quarters</b></div>', grid,
          f'<div class="dh-pair"><div><div class="dh-cap"><b>Calendar years</b><span>January to December</span></div>{years}</div>'
          f'<div><div class="dh-cap"><b>Financial years</b><span>April to March</span></div>{fys}</div></div>',
          f'<p class="dh-note">{_frozen_note(p)}Momentum 50 is NSE’s Nifty500 Momentum 50, a '
          'momentum index to judge the strategy by.</p>', *provenance_parts(p), '</section>', END])
    emit(day_section(p) + section_trades_top(p, s) + ["</section>"])

    # The history, hidden until opened (owner, 20 Nov: "Can't it be one and hidden?").
    tb = p.history.get("tradebook")
    trades = pr.trades_table(p.history.get("trades"), tb, p.prices.index,
                             p.rank_df.drop_duplicates("Symbol").set_index("Symbol")["Industry"].to_dict()
                             if "Industry" in p.rank_df else None)
    n_lines = 0 if not isinstance(tb, pd.DataFrame) else len(tb)
    with st.expander("Trade history: every trade and every rebalance line, with CSV to check them", expanded=False):
        emit([Chart("history", history_spec(trades, tb, s.get("rebal") or []), {"label": "Every trade and every rebalance line", "note": history_note(p.ledger)})])
        a, b = st.columns(2)
        with a:
            st.download_button(f"Export CSV · {len(trades)} trades, {len(pr.TRADE_FIELDS)} fields", csv_bytes(trades),
                               f"model_book_trades_{p.as_of:%Y%m%d}.csv", "text/csv", key="pf_dl_trades")
        with b:
            st.download_button(f"Export CSV · {n_lines} lines", csv_bytes(tb, fractions=("Return %",)) if n_lines else b"",
                               f"model_book_rebalances_{p.as_of:%Y%m%d}.csv", "text/csv", key="pf_dl_lines")
    emit([END] + section_systems(p) + [f'<p class="dh-foot">{_fmt.data_to_html(p.as_of)}.</p>'])


__all__ = ["render", "gather", "html_of", "Page"]
