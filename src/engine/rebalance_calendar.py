"""When a month's book is signalled and bought (S245).

Owner, 1 Dec 2026: "Let's move our rebalancing" (TODO S245, after the fill-day
tests of that day). Each month's book is named for the calendar month it holds
(its *book month*):

  - up to the December 2026 book: signalled at the close of the last NSE
    session of the month before, bought at the close of the first session of
    the book month (the rule every frozen month was made under);
  - from the January 2027 book: signalled at the close of the second-last
    session of the month before, bought at the close of its last session, so
    the book holds the whole calendar month, month-end close to month-end close.

The fill is always the session after the signal: if NSE does not trade on the
planned last session (a closure at short notice), the book is bought at the
next session NSE holds, as before. For December 2026 the signal then stays the
planned one (PLANNED_SIGNALS); for a later month a replay still reads the
second-last session actually held, to be settled after the launch (D4).

A month still in progress has no last session on file yet: its sessions are
the ones held so far plus the days NSE's calendar says it will trade
(src/loaders/nse_calendar.py). A year NSE's holiday list does not cover gives
no signal until the month's data closes, never a guessed one.
"""
from __future__ import annotations

from datetime import timedelta

import pandas as pd

from src.loaders import nse_calendar

# The first book month on the last-session rule (owner, 1 Dec 2026, S245).
LAST_SESSION_FILL_FROM = "2027-01"
# Signal sessions fixed by the plan the pages showed, whatever NSE does after them (S311, D4; user, 24 Dec 2026:
# "Keep 30 Dec, this year"). Without it a closure on 31 Dec at short notice moved every later replay of the January
# books to a ranking on 29 Dec and a fill on 30 Dec, which nobody could have traded. A date, not a rule on NSE's
# list: NSE may add the closure to the list afterwards. It changes nothing when 31 Dec trades, and gives way when the
# planned day itself has no session.
PLANNED_SIGNALS = {"2026-12": "2026-12-30"}
# Research runs that apply the rule throughout their history (the Backtest
# page's "as tested", like hold_cap_from=None for the six-monthly reset).
THROUGHOUT = "1990-01"
# The monthly trade timing in words, one phrase for every place that states it: the
# Backtest's settings help, its "What was tested" line, its download's rules and the
# Guide's five steps (S264 C08-016, C08-049; the rule is S245, owner 1 Dec 2026).
TIMING = "ranked on the month’s second-last close, bought at its last close"
# The record's rule up to the December 2026 book, said only where a run used it.
TIMING_BEFORE = "ranked on the month’s last close, bought at the next month’s first session"


def _period(value) -> pd.Period | None:
    if value is None:
        return None
    return pd.Period(value, "M")


def last_session_fill(book_month, rule_from=LAST_SESSION_FILL_FROM) -> bool:
    """Is `book_month`'s book bought at the last session of the month before?"""
    start = _period(rule_from)
    return start is not None and pd.Period(book_month, "M") >= start


def month_sessions(month, held: pd.DatetimeIndex) -> list[pd.Timestamp] | None:
    """The NSE sessions of calendar `month`: the held ones once the month has
    closed in the data (a later session is on file), else the held ones so far
    plus the days NSE's calendar says it will trade. None when the month is in
    progress and NSE's list does not cover its year."""
    month = pd.Period(month, "M")
    held = pd.DatetimeIndex(held)
    inside = [pd.Timestamp(d) for d in held[held.to_period("M") == month]]
    if len(held) and held[-1] > month.end_time:
        return inside
    if not nse_calendar.covers(month.year):
        return None
    day = (inside[-1] + timedelta(days=1)) if inside else month.start_time
    rest = [pd.Timestamp(d) for d in pd.date_range(day.normalize(), month.end_time.normalize(), freq="D")
            if not nse_calendar.not_a_session(d.date())]
    return inside + rest


def signal_of(month, sessions: list[pd.Timestamp], rule_from=LAST_SESSION_FILL_FROM) -> pd.Timestamp:
    """The signal among calendar `month`'s `sessions` (at least one)."""
    month = pd.Period(month, "M")
    if not last_session_fill(month + 1, rule_from) or len(sessions) < 2:
        return sessions[-1]
    planned = pd.Timestamp(PLANNED_SIGNALS[str(month)]) if str(month) in PLANNED_SIGNALS else None
    return planned if planned in sessions else sessions[-2]


def signal_day(month, held: pd.DatetimeIndex, rule_from=LAST_SESSION_FILL_FROM) -> pd.Timestamp | None:
    """The session whose close signals the book of the month AFTER `month`."""
    sessions = month_sessions(month, held)
    return signal_of(month, sessions, rule_from) if sessions else None


def signal_positions(dates: pd.DatetimeIndex, start: int = 0,
                     rule_from=LAST_SESSION_FILL_FROM) -> list[int]:
    """Row positions in `dates` of every month's signal from `start` on, in order.
    A month whose signal session is not held yet (still to come) gives none."""
    dates = pd.DatetimeIndex(dates)
    eligible = dates[start:]
    out: list[int] = []
    for month in pd.unique(eligible.to_period("M")):
        day = signal_day(month, dates, rule_from)
        if day is None:
            continue
        pos = int(dates.searchsorted(day))
        if pos < len(dates) and dates[pos] == day and pos >= start:
            out.append(pos)
    return out


def book_month(signal) -> pd.Period:
    """The calendar month a book signalled at `signal` holds (either rule)."""
    return pd.Timestamp(signal).to_period("M") + 1


def member_day(signal, rule_from=LAST_SESSION_FILL_FROM) -> pd.Timestamp:
    """The day whose index list a monthly book signalled at `signal` is ranked on.

    On the old rule the signal day (a list effective the 1st answers for the close before it,
    index_universe._stored). From the January 2027 book (S245) the first day of its book month: the
    signal is a session earlier, and NSE announces index changes about four weeks before they take
    effect, so the list the book will hold under is public on the signal day. The record
    (backtester._member_day) and Actions' sells (S198 (e) D6) both read it here.
    """
    month = book_month(signal)
    return month.start_time if last_session_fill(month, rule_from) else pd.Timestamp(signal)


def fill_book(fill) -> pd.Timestamp:
    """The first day of the book month a fill buys, under either rule: a fill in a month's first half is
    the old rule's first session (that month's book), one in its second half the new rule's last session
    (the next month's book). No NSE closure has run half a month, so the halves cannot be confused."""
    f = pd.Timestamp(fill)
    m = f.to_period("M") + (0 if f.day <= 15 else 1)
    return m.to_timestamp()


def next_rebalance(as_of, rule_from=LAST_SESSION_FILL_FROM) -> tuple[pd.Timestamp, pd.Timestamp]:
    """The next (signal, fill) on or after `as_of`, by NSE's calendar (weekdays for a year its list lacks).

    (A `held` argument no caller passed, filtered and never read, went on 2 Dec 2026: S264 C05-037.)"""
    as_of = pd.Timestamp(as_of).normalize()
    for k in range(0, 3):
        month = as_of.to_period("M") + k
        sessions = _calendar_sessions(month)
        if not sessions:
            continue
        sig = signal_of(month, sessions, rule_from)
        if sig < as_of:
            continue
        return sig, _next_session(sig)
    raise ValueError(f"no rebalance found after {as_of:%Y-%m-%d}")


def closes_month(as_of) -> bool:
    """`as_of` is its month's last session by NSE's calendar (weekdays for a year its list lacks), so a figure to
    that close is the whole month's and "so far" reads wrong (S284 (c): "up 0.9% so far in December" on the
    31 Dec evening, when December's book had been sold)."""
    if as_of is None:
        return False
    day = pd.Timestamp(as_of).normalize()
    sessions = _calendar_sessions(day.to_period("M"))
    return bool(sessions) and day >= sessions[-1]


def _calendar_sessions(month: pd.Period) -> list[pd.Timestamp]:
    """The days NSE's calendar says it trades in `month` (weekdays when its list lacks the year)."""
    return [pd.Timestamp(d) for d in pd.date_range(month.start_time, month.end_time.normalize(), freq="D")
            if not nse_calendar.not_a_session(d.date())]


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    d = pd.Timestamp(day).normalize() + timedelta(days=1)
    while nse_calendar.not_a_session(d.date()):
        d += timedelta(days=1)
    return d
