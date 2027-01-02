"""The model book's daily value: one series for every page (S154, owner 20 Nov 2026).

`record['equity_curve']` is the backtest replay and ends at the last completed
month by design (engine/model_record.with_live_month); the month in progress
is added from today's holdings. Portfolio did that, the Dashboard and Actions
read the replay raw, so the Dashboard said "−8.1% below its peak" on 19 Nov
when the book was −3.1%, and Actions sized new buys against the 30 Oct value.
Owner: "Shouldn't we have common approach?" This module is that approach:
every page that needs the book's value over time reads `book_series`.

The series: the frozen months' replay bent to each month's recorded return,
then the live month as today's sized holdings marked each session plus the
cash residual. Its last point is the portfolio value at the top of Portfolio.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.core.logger import logger


@dataclass
class BookSeries:
    equity: pd.Series          # ₹, daily, frozen months then the live month
    benchmark: pd.Series       # the record's benchmark on the same path (Nifty 500)
    value: float               # the account today: the last point of `equity`
    holdings: float            # today's holdings marked at today's prices
    table: pd.DataFrame        # build_portfolio_tracker's table, the holdings with their accounting
    history: dict              # build_portfolio_history's output
    prices: pd.DataFrame       # the price frame clipped to the record's session
    benchmark_close: pd.Series | None
    as_of: pd.Timestamp | None
    # `prices` plus the stored closes of a holding today's list no longer carries (held_prices): for the holdings'
    # own figures only. A rank or a pool reads `prices`, today's list.
    marks: pd.DataFrame | None = None

    @property
    def uninvested(self) -> float:
        return self.value - self.holdings


def held_prices(prices: pd.DataFrame, book: pd.DataFrame, *, stored: pd.DataFrame | None = None) -> pd.DataFrame:
    """The page's frame plus the stored closes of a holding it lacks.

    The page's frame is cut to the system's current list; the record prices a holding that has left it from the
    former-member file (model_record.record_run_uncached). Between the night a list changes and the next fill such a
    holding had no price here, so its shares were sized at the entry price and every session of the live month left
    its value out. On the switched preview (S198 (e), 5 Dec) that was 11 of Nano's 20 holdings: holdings read
    ₹93,64,294 against the record's ₹93,59,955, and the month's line fell by half until its last point.
    Only the book's own names are added, and only the holdings' accounting reads the result: a rank trail or any
    other pool keeps today's list (BookSeries.prices)."""
    if book is None or book.empty or "Symbol" not in book.columns:
        return prices
    lacking = [s for s in dict.fromkeys(book["Symbol"].astype(str)) if s not in prices.columns]
    if not lacking:
        return prices
    from src.loaders import former_members

    extra = former_members.load() if stored is None else stored
    add = [s for s in lacking if s in extra.columns]
    if not add or prices.empty:
        return prices
    return pd.concat([prices, extra[add].reindex(prices.index).astype("float32")], axis=1)


def book_series(book: pd.DataFrame, record: dict, ledger: dict, rank_df: pd.DataFrame,
                prices: pd.DataFrame, benchmark_close: pd.Series | None, capital: float) -> BookSeries | None:
    """The book's value each session to the record's own as-of date."""
    from src.ui.views.portfolio_view import daily_with_live, build_portfolio_history, build_portfolio_tracker

    if book is None or book.empty:
        return None
    meta = (record or {}).get("live_meta") or {}
    book = book.copy()
    book.attrs["as_of"] = meta.get("as_of")
    book.attrs["fill_date"] = meta.get("fill_date")
    as_of = pd.to_datetime(meta.get("as_of"), errors="coerce")
    px = prices if prices is not None else pd.DataFrame()
    bc = benchmark_close
    # One market session for the whole page: the record's as-of date.
    if pd.notna(as_of):
        px = px.loc[:as_of]
        if bc is not None:
            bc = pd.to_numeric(bc, errors="coerce").dropna().loc[:as_of]
    history = build_portfolio_history(record, capital, ledger, meta)
    marks = held_prices(px, book)
    table = build_portfolio_tracker(book, rank_df, capital, marks, equity_curve=history["equity"])
    if table is None or table.empty:
        return None
    equity_m = history["equity"]
    value = float(equity_m.iloc[-1]) if not equity_m.empty else float(capital)
    current = pd.to_numeric(table["Current Value (₹)"], errors="coerce")
    holdings = float(current.sum())
    if current.isna().any():
        # A holding with no price counts as ₹0 here and its value reads as cash not invested. Said in the log until
        # the owner picks the page's rule: carry its last close, or say the figure is short (S264 C06-011).
        unpriced = table.loc[current.isna(), "Symbol"].astype(str).tolist()
        logger.warning("Book value: %d holding(s) with no current price counted as ₹0: %s",
                       len(unpriced), ", ".join(unpriced))
    eq, bm = daily_with_live(history, table, marks, meta, bc, value, holdings)
    return BookSeries(equity=eq, benchmark=bm, value=value, holdings=holdings, table=table, history=history,
                      prices=px, benchmark_close=bc, as_of=None if pd.isna(as_of) else pd.Timestamp(as_of),
                      marks=marks)


def book_equity(book: pd.DataFrame, record: dict | None, rank_df: pd.DataFrame, prices: pd.DataFrame,
                benchmark_close: pd.Series | None, system: str, ledger: dict | None = None) -> pd.Series | None:
    """The model book's daily value to today, for buy sizing (src/ui/model_plan.py); the record's own curve when
    the system's ledger cannot be read. Moved from actions_view (S264 C06-021: the plan reached into a view).
    `ledger`: the finished months of a list whose record has no file yet (S446)."""
    from src.core.config import MODEL_BOOK_CAPITAL
    from src.engine.systems import inception, ledger_path
    from src.engine.track_record import load_ledger
    try:
        ledger = load_ledger(ledger_path(system), inception(system)) if ledger is None else ledger
    except (ValueError, OSError):
        return (record or {}).get("equity_curve")
    series = book_series(book, record, ledger, rank_df, prices, benchmark_close, MODEL_BOOK_CAPITAL)
    return series.equity if series is not None else (record or {}).get("equity_curve")
