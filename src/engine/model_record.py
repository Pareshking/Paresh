"""The model portfolio's record run, shared by Portfolio, Actions and Track Record.

Lives in the engine, not in a view, so no page imports another page for it.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.core.disk_memo import value_fingerprint
from src.engine import buy_after_sale, freeze_bundle
from src.engine.backtester import run_backtest
from src.engine.corporate_actions import load_events
from src.engine.extra_universe import SYSTEM_500, SYSTEM_750, SYSTEM_1000, SYSTEM_NANO
from src.engine.pipeline import known_fingerprint, price_fingerprint
from src.engine.rank_history import month_books
from src.engine.systems import inception, last_month, membership_for, recorded_from, unpriced_members
from src.engine.track_record import (RECORD_CONFIG, TRACK_RECORD_CONFIG, months_to_cover,
                                    run_backtest_kwargs)
from src.loaders import former_members, nse_prices
from src.loaders.ranking_store import actions_digest
from src.loaders.app_pack import resolve as _pack


@st.cache_data(show_spinner=False, max_entries=6)
def _month_books(key: str, _prices: pd.DataFrame, _tradebook: pd.DataFrame, _membership: dict | None) -> dict:
    """Each month's book with its start and end ranks and gates (engine/rank_history.py)."""
    cfg = TRACK_RECORD_CONFIG
    return month_books(_prices, _tradebook, membership=_membership,
                       ema_period=cfg["ema_period"], high_pct=cfg["high_pct"],
                       config_weights=cfg["config_weights"])


def _frame_digest(frame: pd.DataFrame) -> str:
    """Every cell of a mixed frame, text columns included (value_fingerprint reads numbers only)."""
    try:
        return format(int(pd.util.hash_pandas_object(frame, index=True).sum()) & (2**64 - 1), "016x")
    except TypeError:   # an unhashable cell (a list): its repr
        return format(hash(frame.to_csv()) & (2**64 - 1), "016x")


def record_sector_map(symbols, system: str | None = None) -> dict[str, str]:
    """The industry each symbol is capped under in the canonical record.

    One source for the live replay and the monthly ledger update, so the two
    cannot cap different groupings. The same labels Actions and the research
    backtest read: the NSE index file's industry, TradingView mapped onto it
    for names that have left the index.
    """
    from src.engine.backtest_page import industry_map

    syms = [str(s) for s in symbols]
    return industry_map(syms, _record_lists(syms, system))[0]


def record_sector_history(symbols, system: str | None = None,
                          now: dict[str, str] | None = None) -> dict[str, dict[str, str]]:
    """run_backtest's `sector_before` for the record: the labels each month's signal capped under
    before a recorded TradingView change (backtest_page.industry_history, S264 C10-047). `now` is
    record_sector_map's answer when the caller holds it. {} until the first change is recorded."""
    from src.engine.backtest_page import industry_history

    syms = [str(s) for s in symbols]
    return industry_history(syms, _record_lists(syms, system), now)


# The systems whose industry cap moves to NSE's sector at TRACK_RECORD_CONFIG["nse_sector_cap_from"] (S226 with
# S198 (e)). The 750's and the Nifty 1000's labels are their lists' own, NSE's already.
NSE_SECTOR_CAP_SYSTEMS = (SYSTEM_NANO,)


def nse_cap_since(system: str | None, cfg: dict | None = None) -> pd.Timestamp | None:
    """The first signal day whose book `system` caps on NSE's sector (S226), or None where it never does.

    The 1st of the month before cfg["nse_sector_cap_from"]: 1 Dec 2026, as the December book was signalled on
    30 Nov at the latest and the January book is signalled on 30 Dec (S245). Read by record_cap and by app.py, so
    Actions' plan and the record switch together."""
    cfg = TRACK_RECORD_CONFIG if cfg is None else cfg
    switch = cfg.get("nse_sector_cap_from")
    if system not in NSE_SECTOR_CAP_SYSTEMS or not switch:
        return None
    return (pd.Period(switch, freq="M") - 1).start_time.normalize()


def record_cap(symbols, system: str | None = None,
               cfg: dict | None = None) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    """run_backtest's `sector_map` and `sector_before` for the record: the labels each book's cap reads.

    The live replay and the monthly freeze both take these from here. For the 750 and the Nifty 1000, and for
    `nano` before cfg["nse_sector_cap_from"], they are record_sector_map's labels with each recorded TradingView
    change (record_sector_history). From that book month `nano` caps on NSE's sector: Screener's where it names
    one (loaders/nse_classification.sector_map), today's label where it names none, as scripts/s226_measure.py
    measured (owner, 24 Nov 2026: "Ok").

    Every book signalled before the switch keeps the labels it was struck with: they go into `sector_before` as
    whole maps, keyed by nse_cap_since (1 Dec 2026). So a frozen month replays unchanged and its fingerprint keeps
    no trace of the key (track_record.config_for_month)."""
    syms = [str(s) for s in symbols]
    now = record_sector_map(syms, system)
    before = record_sector_history(syms, system, now)
    since = nse_cap_since(system, cfg)
    if since is None:
        return now, before
    from src.loaders import nse_classification

    sectors = nse_classification.sector_map()
    known = {s for s in syms if s.upper() in sectors}
    nse = {s: sectors[s.upper()] if s in known else now.get(s, "Other") for s in syms}
    changes = sorted((pd.Timestamp(day).normalize(), diff) for day, diff in before.items())
    # Just before `since` the old labels are today's, or those before the first recorded change after it.
    first_after = next((diff for day, diff in changes if day >= since), {})
    out = {str(since.date()): {**now, **first_after}}
    for day, diff in changes:
        if day < since:
            out[str(day.date())] = {**now, **diff}
        elif day > since:
            # After the switch a TradingView change moves only the names NSE gives no sector.
            out[str(day.date())] = {**nse, **{s: v for s, v in diff.items() if s not in known}}
    return nse, out


def _record_lists(syms: list[str], system: str | None) -> dict[str, str]:
    """The record's industries from today's lists, before the leavers' (industry_map adds those)."""
    idx = pd.read_csv(_pack(former_members.INDEX_FILE))
    idx.columns = [str(c).strip() for c in idx.columns]
    nse = dict(zip(idx["Symbol"].astype(str), idx["Industry"].astype(str)))
    out = {s: nse[s] for s in syms if s in nse}
    if system == SYSTEM_1000:
        # The Nifty 1000 keeps NSE's industry for its other 250 too: NSE's list names one for
        # each (S175/S194), where TradingView's mapping differed for 86 of 250. Only this
        # system: the ₹2,000 Cr list and Combined keep their record's grouping unchanged.
        from src.loaders.extra_universe_loader import nifty_1000_members
        n = nifty_1000_members()
        listed = dict(zip(n["Symbol"].astype(str), n["Industry"].astype(str)))
        out.update({s: listed[s] for s in syms if s not in out and s in listed})
    # NSE's own past sector, then TradingView's vote, then a group of its own (owner, 2 Dec 2026, S263 C-F3/F4:
    # one map with the Backtest's; the vote was right for 65% of leavers, and 208 of the Nifty 500's 1,109 names
    # since 2010 were capped together as one "Other"): industry_map, in the two callers above.
    return out


def _benchmark_key(benchmark_close: pd.Series | None, start: pd.Period) -> str:
    """Cache-key component for the benchmark the record is measured against.

    run_backtest receives the benchmark as `_benchmark_close`, which
    st.cache_data does not hash, and the key string above used to omit it. A
    page whose benchmark download failed (an empty series) therefore cached a
    flat 0% benchmark under the same key a healthy page then read, so every page
    showed alpha equal to the strategy return until the cache expired.

    Only the slice that can reach the record is fingerprinted (from shortly
    before inception), so a 2-year and a 5-year download of the same index
    still share one cached replay.
    """
    if benchmark_close is None or benchmark_close.empty:
        return "nobench"
    window = pd.to_numeric(benchmark_close, errors="coerce").loc[
        start.start_time - pd.Timedelta(days=40):]
    return price_fingerprint(window.to_frame())


def _align_benchmark_to_price_as_of(
    prices: pd.DataFrame, benchmark_close: pd.Series | None
) -> tuple[pd.DataFrame, pd.Series | None]:
    """Keep strategy and benchmark on one common, fully observed as-of date.

    A page must never compare a newer strategy close with an older benchmark,
    or vice versa. The common cutoff is the latest date available in BOTH
    series; anything after it is excluded from the replay.
    """
    if prices is None or prices.empty or benchmark_close is None or benchmark_close.empty:
        return prices, benchmark_close
    bench = pd.to_numeric(benchmark_close, errors="coerce").dropna()
    if bench.empty:
        return prices, bench
    price_dates = pd.DatetimeIndex(prices.index).dropna()
    if len(price_dates) == 0:
        return prices, bench
    common_as_of = min(pd.Timestamp(price_dates.max()), pd.Timestamp(bench.index.max()))
    return prices.loc[:common_as_of], bench.loc[:common_as_of]


# One render asks for the same record up to three times (Portfolio: the
# month-to-date, the month books and the current book; A1, 8 Nov: ~0.2 s each,
# warm). The answer is kept for the exact frame objects it was computed from,
# held by weak reference: a new or rebuilt frame is a different object and
# recomputes, and nothing here keeps a frame alive. Callers get their own dict.
# Entries expire after _RUN_MEMO_TTL_S, so a memo spans one render, never the
# hour a cached frame object can live.
_RUN_MEMO: list[tuple] = []
_RUN_MEMO_SIZE = 4
_RUN_MEMO_TTL_S = 60.0


def record_run(adj_close: pd.DataFrame, benchmark_close: pd.Series | None,
               system: str = SYSTEM_750) -> dict:
    """record_run_uncached, reused for the same frame objects (see _RUN_MEMO)."""
    import time
    import weakref

    now = time.monotonic()
    _RUN_MEMO[:] = [e for e in _RUN_MEMO if now - e[4] < _RUN_MEMO_TTL_S]
    for ref_p, ref_b, sys_id, result, _at in _RUN_MEMO:
        if (sys_id == system and ref_p() is adj_close
                and (ref_b() if ref_b is not None else None) is benchmark_close):
            return dict(result)
    result = record_run_uncached(adj_close, benchmark_close, system)
    try:
        ref_p = weakref.ref(adj_close)
        ref_b = weakref.ref(benchmark_close) if benchmark_close is not None else None
    except TypeError:  # not weak-referenceable (None or a plain object): no memo
        return result
    _RUN_MEMO.insert(0, (ref_p, ref_b, system, result, now))
    del _RUN_MEMO[_RUN_MEMO_SIZE:]
    return dict(result)


def record_frame(adj_close: pd.DataFrame, system: str = SYSTEM_750) -> tuple[pd.DataFrame | None, dict]:
    """(the prices this system's record is struck on, the report), or (None, why): nse_prices.basis_frame for its own members
    and months, the frame the monthly freeze builds (update_track_record), so the live book, the average its holdings are kept
    above and the frozen month read one set of prices. Every system since S329 (S259 item 4): the pages of the 1000 and Ultra
    Nano ran on Screener's older weekly closes, and a 200D EMA on those is up to 4.4 and 7.5 points off the freeze's."""
    start = inception(system)
    months = months_to_cover(pd.Timestamp(adj_close.index[-1]), start)
    if system != SYSTEM_750:
        months = max(months, 1)
    if months <= 0:
        return None, {"why": "no month to cover yet"}
    return nse_prices.basis_frame(adj_close, membership_for(system), months=months)


def average_closes(adj_close: pd.DataFrame, system: str = SYSTEM_750) -> pd.DataFrame:
    """The closes the live record's averages are worked out on, to `adj_close`'s last session: what a page passes to
    exit_watch.with_exit_average. On the page's own frame the 750's 200D EMA was up to 3.0 points from its record's, and 6
    stocks stood above it on one and below it on the other (rehearsal of 30 Dec 2026, S329)."""
    if adj_close is None or adj_close.empty:
        return adj_close
    try:
        nse, why = record_frame(adj_close, system)
    except Exception as exc:  # noqa: BLE001  every page passes here: the average falls back, the app stays up
        nse, why = None, {"why": f"{type(exc).__name__}: {exc}"}
    if nse is None:
        from src.core.logger import logger
        logger.warning("%s: the exit average is worked out on the app's own closes, not the record's (%s)", system,
                       (why or {}).get("why", "no reason given"))
        return adj_close
    return nse.loc[:adj_close.index[-1]]


def record_run_uncached(adj_close: pd.DataFrame, benchmark_close: pd.Series | None,
                        system: str = SYSTEM_750) -> dict:
    """The strategy under the RECORD's pinned configuration, through today.

    One cached run serves the month-to-date here and the model book on the
    Actions page, so both describe the same portfolio. Each system replays
    from its own inception on its own point-in-time membership; Nano Cap and
    Combined replay at least one month, so their first book (signalled at
    the close before inception) exists from inception's first session.
    """
    if adj_close is None or adj_close.empty:
        return {}
    as_of = pd.Timestamp(adj_close.index[-1])
    start = inception(system)
    if pd.Period(as_of, freq="M") < start:
        return {}
    months = months_to_cover(as_of, start)
    if system != SYSTEM_750:
        months = max(months, 1)
    if months <= 0:
        return {}
    cfg = RECORD_CONFIG   # the settings the freeze runs on (update_track_record.record_setup), the dated selling rule with them
    # Whole-history fingerprint + applied events: the old key (date, width,
    # months) served an hour-stale MTD after a restatement or a new split.
    events = load_events()
    # The pinned run is scored on the index as it stood, so the names it once
    # held and has since dropped must have prices (loaders/former_members.py).
    membership = membership_for(system)
    prices = former_members.with_former_members(adj_close, membership)
    # Every system's record is struck on its own price basis (record_frame: Screener's closes, NSE's as published where
    # Screener has none), so this run must be too, or its month-to-date and its sales would disagree with the frozen months.
    nse, basis = record_frame(adj_close, system)
    if nse is None:
        from src.core.logger import logger

        # Rehearsal 1 (15 Dec 2026): with no NSE closes file to read (R2 and the release both
        # unreachable, none on disk) the curve runs on the app's frame, and Q1 2026's Max DD read
        # −13.7% from 12 Feb instead of −13.4% from 29 Jan. Said in the log, not silently.
        logger.warning("Portfolio %s: the record's price basis was not built (%s); the curve runs on "
                       "the app's prices and its history can differ from the frozen record's",
                       system, (basis or {}).get("why", "no reason given"))
    else:
        # Former members after the frame, as the freeze adds them (update_track_record): the
        # frame is built from adj_close, so the columns added above were lost here (S259).
        prices, events = former_members.with_former_members(nse, membership), []
    # The strategy and benchmark are one comparison. Never let one side run
    # past the other side's latest completed close.
    prices, benchmark_close = _align_benchmark_to_price_as_of(prices, benchmark_close)
    if prices.empty:
        return {}
    # Counted back from the aligned frame's end: NSE's file can run a session past the other source
    # on the first working day (S264 C05-012: an earlier count above was always overwritten here).
    months = months_to_cover(pd.Timestamp(prices.index[-1]), start)
    # Recounted on the aligned frame, so the first-month floor applies again:
    # without it Nano Cap and Combined asked for 0 months in October 2026 and
    # Actions and Portfolio raised "months must be positive".
    if system != SYSTEM_750:
        months = max(months, 1)
    if months <= 0:
        return {}

    # The labels each book's cap reads, as the freeze passes them: today's, those in force before a recorded
    # TradingView change (S264 C10-047), and nano's NSE sector from the January 2027 book (S226).
    sector_map, sector_before = record_cap(prices.columns, system, cfg)
    # The books the freeze stored (S185 phase 2, owner 10 Dec 2026: "B"): each is held as stored, so the
    # month in progress forms from the book the record holds, as the freeze will strike it.
    # Two stored books that disagree on a period are no pin at all: the pages fall back to the replay, as
    # before phase 2, and the log says why; the freeze refuses on the same books (update_track_record.py).
    try:
        pinned = freeze_bundle.pins(freeze_bundle.load_books().get(system),
                                    (membership or {}).get("aliases")) or None
    except ValueError as exc:
        from src.core.logger import logger
        logger.warning("%s: stored books not held (%s)", system, exc)
        pinned = None
    after_sale = buy_after_sale.for_run(cfg, prices)          # None until February 2027's book is struck (S390)
    result = run_backtest(
        # The membership too (S233): it is passed as _membership, which the cache does not hash, so a
        # membership change with the same prices served the old run until a pull cleared the cache.
        f"trackrec_{system}_{known_fingerprint(prices)}_{actions_digest(events)}_{months}"
        f"_{value_fingerprint(membership)[:16]}"
        f"_{_benchmark_key(benchmark_close, start)}{buy_after_sale.digest(after_sale)}",
        prices,
        **run_backtest_kwargs(cfg),
        sector_map=sector_map,
        sector_before=sector_before,
        _benchmark_close=benchmark_close,
        backtest_months=months,
        _membership=membership,
        stateful_history=True,
        # The backtest needs warm-up prices before inception, but its stateful
        # tradebook must not create portfolio ownership before the canonical
        # Track Record start. Backtest UI already enforces this boundary; the
        # Track Record caller must pass the same boundary to keep Actions and
        # Portfolio history on the identical canonical book.
        history_start=start.start_time,
        _actions=events,
        pinned_books=pinned,
        # Combined's record ends with December 2026: no January book on the 31 Dec night (S309 L9).
        last_book=str(last_month(system)) if last_month(system) is not None else None,
        _after_sale=after_sale,
    )
    result = result or {}
    if system in (SYSTEM_1000, SYSTEM_500) and result:
        # The Nifty 1000's (and the Nifty 500's, S446) live book is formed at each signal close from the members we
        # hold a close for; the freeze refuses a month with a gap, the page names them (S175).
        result = dict(result)
        # `months` counts completed months, which the freeze already checks; the two after them are the book held now
        # and, from its signal session (S245: the month's second-last), the next one. Without them the note never
        # named the live book's gap (S309, L5); a book whose signal session is not on file yet is skipped.
        # A worked-out month waits for nobody, so its gaps are the freeze log's, not the page's (S446).
        live = recorded_from(system)
        worked_out = [str(start + k) for k in range(months + 2) if live is not None and start + k < live]
        result["unpriced"] = unpriced_members(prices, membership, start, months + 2, skip=worked_out)

    # The backtest is the canonical accounting engine and already receives
    # history_start above. Keep this adapter boundary defensive as well: a
    # stale cache or a future engine regression must never expose pre-inception
    # ownership in Actions/Portfolio history. This filters presentation records
    # only; it does not change the simulated equity curve, selection, sizing,
    # or P&L calculation.
    tradebook = result.get("tradebook")
    if isinstance(tradebook, pd.DataFrame) and "Period Start" in tradebook.columns:
        period_start = pd.to_datetime(tradebook["Period Start"], errors="coerce")
        result["tradebook"] = tradebook.loc[
            period_start.ge(start.start_time) | period_start.isna()
        ].reset_index(drop=True)

    closed_trades = result.get("closed_trades")
    if isinstance(closed_trades, pd.DataFrame) and "Exit Date" in closed_trades.columns:
        # "06 Nov 2026", "–" or "Not exited (mark ...)": parsed one by one
        # ("mixed"), as before, without pandas' format warning in the log.
        exit_date = pd.to_datetime(closed_trades["Exit Date"], format="mixed", errors="coerce")
        result["closed_trades"] = closed_trades.loc[
            exit_date.ge(start.start_time) | exit_date.isna()
        ].reset_index(drop=True)

    # Add the month in progress first: its rebalance (signalled on the last session of the
    # month before, filled on the 1st) sits outside the backtest window, and without it the
    # last completed month would read as "held to date" with no new book beside it.
    result = with_live_month(result)
    tb = result.get("tradebook")
    if isinstance(tb, pd.DataFrame) and not tb.empty:
        # The key holds everything the books depend on (S264 C05-011): a membership or tradebook change with the
        # same prices served the old month books, as run_backtest's key did before S233.
        result["month_books"] = _month_books(
            f"{system}_{known_fingerprint(prices)}_{months}_{value_fingerprint(membership)[:16]}"
            f"_{_frame_digest(tb)}", prices, tb, membership)
    return result


_TRADE_ACTION = {
    "🟢 BOUGHT": "🟢 BUY (Entry)",
    "🔴 SOLD": "🔴 SELL (Exit)",
    "⚪ HELD": "⚪ HOLD (Retained)",
}


def with_live_month(result: dict) -> dict:
    """Add the months the backtest window does not cover to the history tables.

    The window ends at the last completed month, so the rebalance filled on the
    1st of this month, the names it sold, and the open positions' live marks
    sit only in `month_changes` and `live_book`. Without this the rebalance
    history and trades stop a month early. Frames are replaced, not mutated.

    On a month's last session (S245) two fills are pending, this month's book and
    next month's; each is added, in order, from `pending_changes` (S309 L6: the
    first one's rebalance and its sales were left out until the month closed).
    """
    meta = result.get("live_meta") or {}
    as_of = meta.get("as_of")
    fills = [(f["fill_date"], f["changes"]) for f in (result.get("pending_changes") or [])
             if f.get("fill_date") is not None and isinstance(f.get("changes"), pd.DataFrame)]
    # A later evening of a review, when a locked sale finished (S390): the day of the review it belongs to, kept beside its rows.
    review_of = {pd.Timestamp(f["fill_date"]): f["review"] for f in (result.get("pending_changes") or []) if f.get("review") is not None}
    if not fills:
        fills = [(meta.get("fill_date"), result.get("month_changes"))]
    fills = [(pd.Timestamp(f), c) for f, c in fills
             if f is not None and isinstance(c, pd.DataFrame) and not c.empty]
    if not fills or as_of is None:
        return result
    as_of = pd.Timestamp(as_of)

    rows = []
    for k, (fill, changes) in enumerate(fills):
        end = fills[k + 1][0] if k + 1 < len(fills) else as_of
        label = f"{fill:%d %b %Y} → {end:%d %b %Y}"
        for r in changes.to_dict("records"):
            action = r.get("Action")
            price = r.get("Entry Price") if action == "🟢 BOUGHT" else r.get("Exit Price")
            rows.append({
                "Period": label,
                "Period Start": fill,
                "Action": _TRADE_ACTION.get(action, action),
                "Symbol": r.get("Symbol"),
                "Price": price,
                "Return %": r.get("Return %"),
                "Weight %": r.get("Weight %"),
                "Reason / Signal": r.get("Reason"),
                **({"Review": review_of[fill]} if fill in review_of else {}),
            })
    live = pd.DataFrame(rows)
    starts = {f for f, _ in fills}
    book = result.get("tradebook")
    if isinstance(book, pd.DataFrame) and not book.empty and "Period Start" in book.columns:
        book = book.loc[~pd.to_datetime(book["Period Start"], errors="coerce").isin(starts)]
        result["tradebook"] = pd.concat([book, live], ignore_index=True)
    else:
        result["tradebook"] = live

    closed = result.get("closed_trades")
    keep = pd.DataFrame()
    if isinstance(closed, pd.DataFrame) and not closed.empty:
        status = closed["Status"] if "Status" in closed.columns else pd.Series("", index=closed.index)
        keep = closed.loc[status != "Open"]
        exits = pd.to_datetime(keep.get("Exit Date"), format="mixed", errors="coerce")
        keep = keep.loc[~exits.isin(starts)]
    extra = []
    for fill, changes in fills:
        for r in changes.loc[changes["Action"] == "🔴 SOLD"].to_dict("records"):
            entry = pd.Timestamp(r["Entry Date"]) if pd.notna(r.get("Entry Date")) else None
            extra.append({
                "Month": f"{fill:%b %Y}", "Symbol": r["Symbol"],
                "Entry Date": f"{entry:%d %b %Y}" if entry is not None else "–",
                "Entry Price": r.get("Entry Price"),
                "Exit Date": f"{fill:%d %b %Y}", "Exit Price": r.get("Exit Price"),
                "Return %": r.get("Return %"),
                "Holding (Days)": (fill - entry).days if entry is not None else None,
                "Reason for Exit": r.get("Reason"), "Status": "Closed",
            })
    book_now = result.get("live_book")
    if isinstance(book_now, pd.DataFrame):
        for r in book_now.to_dict("records"):
            entry = pd.Timestamp(r["Entry Date"]) if pd.notna(r.get("Entry Date")) else None
            extra.append({
                "Month": f"🟢 Open (as of {as_of:%d %b %Y})", "Symbol": r["Symbol"],
                "Entry Date": f"{entry:%d %b %Y}" if entry is not None else "–",
                "Entry Price": r.get("Entry Price"),
                "Exit Date": f"Not exited (mark {as_of:%d %b %Y})",
                "Exit Price": r.get("Price Now"), "Return %": r.get("Return %"),
                "Holding (Days)": r.get("Holding (Days)"),
                "Reason for Exit": "🟢 Still held", "Status": "Open",
            })
    result["closed_trades"] = pd.concat([keep, pd.DataFrame(extra)], ignore_index=True)
    return result
