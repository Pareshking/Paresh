"""Regression contracts for stateful backtest history boundaries.

S264 T01-016(b): these were two source-order checks (the text "if stateful_history:" before "history_floor = (" before
"tradebook_df = pd.DataFrame(trade_records)"), which passed while the order of the text survived, whatever the logic
did. They now run the stateful backtest and read the blotter and the trades it hands to Portfolio and Actions.
"""
import pandas as pd

from src.engine.backtester import completed_month_window, run_backtest
from tests._synthetic import walk

PX = walk(900, 12, 7, end="2026-08-18")
MONTHS = 6
WINDOW_START, WINDOW_END = completed_month_window(PX.index, MONTHS)      # 1 Feb 2026 to 31 Jul 2026


def _run(tag: str, **kw) -> tuple[pd.DataFrame, pd.DataFrame]:
    res = run_backtest(tag, PX, top_n=5, ema_period=20, high_pct=0.0, backtest_months=MONTHS,
                       stateful_history=True, **kw)
    return res["tradebook"], res["closed_trades"]


def _starts(book: pd.DataFrame) -> pd.Series:
    return pd.to_datetime(book["Period Start"])


def test_without_history_start_the_blotter_starts_at_the_reported_window():
    """The replay runs from the first scorable month, but nothing before the window reaches the tables."""
    book, closed = _run("history_contract_window")
    starts = _starts(book)
    assert starts.min() >= WINDOW_START and starts.max() <= WINDOW_END
    # The replay did run before the window: the window's first book retains names bought before it.
    assert book.loc[starts == starts.min(), "Action"].eq("⚪ HOLD (Retained)").any()
    # Closed trades: an exit inside the window, or a position still open.
    exits = pd.to_datetime(closed["Exit Date"], format="mixed", errors="coerce")
    assert (closed["Status"].eq("Open") | exits.ge(WINDOW_START)).all()
    assert closed["Status"].eq("Open").any() and exits.ge(WINDOW_START).any()


def test_a_history_start_before_the_window_is_the_floor_instead():
    """The canonical record's inception, not the reported window, is where its ownership begins."""
    floor = pd.Timestamp("2025-06-01")
    starts = _starts(_run("history_contract_floor", history_start=floor)[0])
    assert starts.min() >= floor
    assert starts.min() < WINDOW_START       # the months between inception and the window stay


def test_a_history_start_with_a_time_of_day_keeps_that_days_book():
    """The floor is the day, not the instant: a fill on the inception day belongs to the record."""
    first_fill = _starts(_run("history_contract_day")[0]).min()
    book, _ = _run("history_contract_time", history_start=first_fill + pd.Timedelta(hours=15, minutes=30))
    assert _starts(book).min() == first_fill
