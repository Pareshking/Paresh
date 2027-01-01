"""India-market time helpers.

Every "today" in this application is a question about an NSE trading day, so
it has to be answered in Asia/Kolkata rather than in the server's timezone.
Streamlit Cloud runs in UTC, 5h30m behind IST: between 18:30 and 24:00 UTC the
Indian date is already tomorrow. A naive datetime.now() therefore disagreed
with the IST-aware paths for five and a half hours of every day, and the two
notions of "today" sat in the same module in one case.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

INDIA_TZ = ZoneInfo("Asia/Kolkata")

# When a session's daily bar can be trusted as final. NSE's equity close is
# 15:30 IST; the extra half hour is slack for the data provider, whose daily
# bar settles a few minutes after the bell.
#
# Until then a row dated today is an IN-PROGRESS quote, not a close. Treating
# the two as the same thing is what let the price cache freeze at whatever
# minute a container first fetched it, while the page went on calling the
# number "today".
SESSION_SETTLES = time(16, 0)

# Filled on first use by _confirmed_weekend_sessions().
_WEEKEND_SESSIONS: frozenset[str] | None = None


def ist_now() -> datetime:
    """Current time in Indian market time, timezone-aware."""
    return datetime.now(INDIA_TZ)


def _ist(now: datetime | None) -> datetime:
    """`now` on India's clock: None is now; an aware time is converted; a naive one is read as IST.

    The session checks used to read an aware time's own date and clock, so 20:00 UTC (01:30 IST the
    next day) was judged as 20:00 of the UTC day, and a naive time raised a TypeError in
    last_due_session's comparison with an aware one (S264 C01-018)."""
    if now is None:
        return ist_now()
    if now.tzinfo is None:
        return now.replace(tzinfo=INDIA_TZ)
    return now.astimezone(INDIA_TZ)


def parse_instant(text: str | None) -> datetime | None:
    """An ISO-8601 time stamp (GitHub's `2026-12-03T17:07:00Z`, git's `%cI`) as an aware datetime; None for no
    text or text that is not a time. A stamp with no zone is read as UTC, the clock of GitHub and its runners,
    so comparing it with an aware time cannot raise a TypeError (S264 C12-034). The catch-up scripts' one copy."""
    if not text:
        return None
    try:
        when = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return when if when.tzinfo is not None else when.replace(tzinfo=UTC)


def ist_today() -> date:
    """Today's date as the Indian market sees it."""
    return ist_now().date()


def _confirmed_weekend_sessions() -> frozenset[str]:
    """Weekend dates NSE confirmed as trading days (Muhurat trading).

    Read once per process: the record only grows, and this sits on the path
    every page takes. A missing or unreadable file means no special sessions,
    which is the behaviour this module had before them.
    """
    global _WEEKEND_SESSIONS
    if _WEEKEND_SESSIONS is None:
        try:
            from src.loaders.trading_days import load_confirmed
            _WEEKEND_SESSIONS = frozenset(
                d for d in load_confirmed()
                if date.fromisoformat(d).weekday() >= 5)
        except Exception:      # noqa: BLE001 - a theme of this module: never raise on a date
            _WEEKEND_SESSIONS = frozenset()
    return _WEEKEND_SESSIONS


def recent_trading_days(
    count: int = 6,
    *,
    as_of: date | None = None,
    max_lookback_days: int = 21,
    probe_weekends: bool = False,
) -> list[date]:
    """Most recent candidate trading days, newest first, weekends excluded.

    Includes ``as_of`` itself, because a caller asking at 09:00 IST should
    still try today before falling back -- and if today's file is not
    published yet the caller simply moves to the next candidate.

    NSE holidays are deliberately NOT enumerated here. A hardcoded holiday
    calendar goes stale and then fails silently on exactly the day it matters.
    Callers instead walk this list and stop at the first date that actually
    returns data, so a holiday costs one failed lookup rather than a wrong
    answer. The calendar-day budget is wide enough to clear a multi-day
    festival cluster sitting next to a weekend (Diwali, Holi), which a
    seven-calendar-day window could not.

    A weekend day is skipped UNLESS NSE has confirmed a session on it. Muhurat
    trading falls on Diwali, whatever the weekday: on Sunday 8 Nov 2026 NSE
    published a bhavcopy of 3,551 rows while Saturday the 7th answered 404.
    Blanket-skipping weekends made that session unplaceable, so the freshest
    prices the site had were reported as stale (owner, 9 Nov 2026). The
    confirmations come from the nightly sync's own 200s
    (src/loaders/trading_days.py); an unconfirmed weekend day stays skipped,
    because absence of a confirmation is not evidence of a session.

    ``probe_weekends`` offers weekend days as candidates even unconfirmed. A
    collector that is going to ask the exchange anyway passes it, because the
    exchange is the only thing that can turn an unknown weekend into a
    confirmed session; a 404 costs one request. Without it the record could
    never learn about a Muhurat session, since the walk that would confirm it
    was the same walk that skipped it.
    """
    if count <= 0:
        return []
    cursor = as_of or ist_today()
    special = _confirmed_weekend_sessions()
    days: list[date] = []
    for offset in range(max_lookback_days):
        day = cursor - timedelta(days=offset)
        if day.weekday() >= 5 and not probe_weekends and day.isoformat() not in special:
            continue
        days.append(day)
        if len(days) >= count:
            break
    return days


def trading_days_behind(as_of: date, *, today: date | None = None, horizon: int = 30) -> int | None:
    """How many trading days old ``as_of`` is.

    0 means it is the most recent trading day, 1 the one before, and so on.
    Counting in trading days rather than calendar days is what makes the
    answer usable: a Monday showing Friday's figures is current, not stale,
    and a festival cluster must not read as a data outage.

    Returns None when ``as_of`` is not among the recent trading days at all --
    either far older than the horizon, or in the future.

    NSE's published holidays are taken out of the count here, which
    :func:`recent_trading_days` deliberately does not do. The walk back keeps
    offering a holiday because only the exchange can prove it was one; the
    *age* of a figure is a different question, and counting a day NSE itself
    lists as closed makes the freshest data look stale. On 10 November 2026,
    Diwali-Balipratipada (``data/reference/nse/holidays.csv``, from NSE's own
    holiday-master API), the ribbon read "Prices: 9 Nov -- 1 trading day
    behind" when 9 Nov was the latest session there was.

    ``as_of`` itself is never removed, whatever the calendar says. A stale or
    wrong holiday file can then only make this count slightly short; it can
    never turn a real session into "age unknown", which the ribbon shows as
    stale -- the failure the calendar was kept out of the walk to avoid.
    """
    from src.loaders.nse_calendar import not_a_session

    days = recent_trading_days(horizon, as_of=today or ist_today(), max_lookback_days=horizon * 2)
    sessions = [d for d in days if d == as_of or not not_a_session(d)]
    try:
        return sessions.index(as_of)
    except ValueError:
        return None


def session_is_complete(day: date, *, now: datetime | None = None) -> bool:
    """Has the trading session dated ``day`` finished producing its daily bar?

    Any past date is settled. A future date never is. Today's is settled only
    once the close is comfortably behind us -- before that, the row exists but
    its Close is the last traded price and still moving.

    This is the distinction the price cache needs. Its old freshness gate asked
    only "does the cache hold a row dated today?", so the FIRST fetch of the
    morning satisfied it and no later fetch ever ran: the screener served the
    09:20 price at 15:20 and the header dated it today, which is true of the
    row and false of the number.
    """
    reference = _ist(now)
    today = reference.date()
    if day < today:
        return True
    if day > today:
        return False
    return reference.time() >= SESSION_SETTLES


# ── When the vendor's daily bar is worth ASKING FOR ──────────────────────────
#
# SESSION_SETTLES above answers "is this row final?". This answers a different
# and more expensive question: "is there any point making the request at all?"
#
# They are not the same moment. NSE's bell is 15:30 IST, but a daily close
# fetched soon after it can still be revised (the Yahoo bar this gate was
# written for moved for hours). Asking before the open gets nothing at all
# while still costing the full round trip.
#
# That last case is what this constant exists for. Production logged a
# 25-second download of 750 tickers at 06:43 IST on 2026-09-16 -- before the
# market had opened -- which returned no new rows, because the session it was
# asking about had not happened yet. (The vendor then was Yahoo, removed on
# 13 Oct 2026; Screener's sync and catch-up use the same gate:
# scripts/screener_catchup.target_session, scripts/sync_screener.py.)
#
# 15:30 close + 7 hours. Deliberately generous: a late bar costs one stale
# session, an early fetch costs a wrong price on every page that quotes it.
DOWNLOAD_SETTLES = time(22, 30)


# ── The same evening, earlier (S413, 1 Jan 2027) ─────────────────────────────
#
# The first session that may settle before DOWNLOAD_SETTLES, or None: 22:30 IST for every session, as before S413.
# This is the whole switch: with None every proof is ignored, one already written in the published store included.
# A session then settles as soon as it is proven: NSE's own file of the day is out and complete, and Screener shows
# NSE's official close (src/core/early_settle.py has the rule and its limits, scripts/early_look.py reads the two
# sites). Off until a week of evenings has been watched: docs/archive/S413_EARLY_PRICES_2027-01-01.md.
EARLY_SETTLE_FROM: date | None = None


def proven_settled(day: date, early: datetime | None, *, now: datetime | None = None) -> bool:
    """Has ``day``'s session been proven settled before 22:30? ``early`` is the proof: when NSE wrote that day's file."""
    if EARLY_SETTLE_FROM is None or early is None or day < EARLY_SETTLE_FROM:
        return False
    at = _ist(early)
    return at.date() == day and at <= _ist(now)


def session_is_downloadable(day: date, *, now: datetime | None = None, early: datetime | None = None) -> bool:
    """Is ``day``'s session settled: is its daily bar worth requesting from the vendor, and keeping?

    The one answer for every place that asks (the catch-up, the Screener sync, the look before a fetch, the long
    file's nightly build, the month-end list). Today's is settled from DOWNLOAD_SETTLES on, or earlier when ``early``
    proves it (proven_settled). A caller that must wait for 22:30 whatever was proven passes no ``early``: the
    month-end list does (scripts/build_extra_universe.due_signal_day).

    Stricter than :func:`session_is_complete`, and for a different caller. That
    one guards how a row already in hand may be DESCRIBED; this one guards
    whether a network request is made at all.
    """
    reference = _ist(now)
    today = reference.date()
    if day > today:
        return False
    if day < today:
        return True
    return reference.time() >= DOWNLOAD_SETTLES or proven_settled(day, early, now=reference)


# ── When the published prices should reach a session ────────────────────────
#
# The nightly Screener sync is scheduled for 18:37 IST (13:07 UTC, S252; 22:37 from 19 Nov 2026, 00:15 before)
# and GitHub's scheduler starts it 5-9 h late, about 45 minutes a run to the site. By
# 09:00 IST the next day a session's closes are overdue, not merely late. A flat
# "one trading day behind is fine" let 8 Oct prices read as current all of
# Saturday 10 Oct after the 9 Oct sync failed.
PRICES_DUE = time(9, 0)


def last_due_session(*, now: datetime | None = None) -> date | None:
    """The newest session whose closes the published prices should hold by now.

    Weekends and NSE's published holidays (``nse_calendar``) are not sessions.
    None when no candidate in the window qualifies: "cannot tell".

    A day in a year NSE's holiday list does not cover is never called due
    (owner, 15 Nov 2026: "we don't know NSE calendar for even 2027"): any
    weekday could then be an unlisted holiday, and calling it due would turn
    the header's price chip amber the morning after it -- prices called stale
    when nothing was wrong. Such days are passed over and the newest session
    the list does cover is judged instead (31 Dec in early January). Returning
    None there handed the check to the flat "trading days behind" rule, which
    counts a session before its closes are due: amber at 01:00 on Tue 5 Jan
    2027 over Friday's prices (S309 L12). The list is refreshed nightly
    (scripts/sync_nse_holidays.py), which warns while a needed year is missing.
    """
    from src.loaders.nse_calendar import covers, not_a_session

    reference = _ist(now)
    for day in recent_trading_days(count=30, as_of=reference.date(), max_lookback_days=50):
        if not_a_session(day) or not covers(day.year):
            continue
        if reference >= datetime.combine(day + timedelta(days=1), PRICES_DUE, tzinfo=INDIA_TZ):
            return day
    return None
