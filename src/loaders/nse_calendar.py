"""Which days NSE can have traded: weekends, fixed holidays, NSE's own holiday list.

Owner, 2026-10-03: NSE never publishes a bhavcopy on a holiday, so a session
held for one is a mistake (a holiday filed as a copy of the day before, as the
GitHub mirror did for every holiday from 2021) or a day still to collect. A
weekend session must be one NSE announced (Muhurat trading, a Budget day, a
special Saturday): data/reference/nse/special_sessions.csv. Fixed-date
holidays (26 Jan, 1 May, 15 Aug, 2 Oct, 25 Dec) never trade.
data/reference/nse/holidays.csv is NSE's published list (its holiday-master
API); a day marked "muhurat" there is a holiday with an evening session.
"""

from __future__ import annotations

import calendar
from datetime import date
from functools import lru_cache
from pathlib import Path

import pandas as pd

REF = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse"
HOLIDAYS = REF / "holidays.csv"
SPECIAL = REF / "special_sessions.csv"
FIXED = {(1, 26): "Republic Day", (5, 1): "Maharashtra Day", (8, 15): "Independence Day",
         (10, 2): "Mahatma Gandhi Jayanti", (12, 25): "Christmas"}


@lru_cache(maxsize=1)
def _lists() -> tuple[dict[date, str], set[date], set[date]]:
    """(published holidays, their Muhurat days, announced special sessions)."""
    hol, muhurat, special = {}, set(), set()
    try:
        h = pd.read_csv(HOLIDAYS, dtype=str).fillna("")
        for r in h.itertuples():
            d = date.fromisoformat(r.date)
            hol[d] = r.description
            if r.special_session:
                muhurat.add(d)
    except (OSError, ValueError):
        pass
    try:
        special = {date.fromisoformat(d) for d in pd.read_csv(SPECIAL, dtype=str)["date"]}
    except (OSError, ValueError, KeyError):
        pass
    return hol, muhurat, special


def covers(year: int) -> bool:
    """Does NSE's published list (holidays.csv) cover `year`?

    NSE lists 14-20 trading holidays a year, so a year with none is a year we
    have no list for (the file is refreshed nightly by
    scripts/sync_nse_holidays.py; NSE posts next year's list in December).
    Where it does not, a weekday cannot be called a session, and callers say
    "cannot tell" rather than guess (owner, 15 Nov 2026).
    """
    hol, _m, _s = _lists()
    return any(d.year == year for d in hol)


def holiday_caveat(*days) -> str:
    """One sentence when a date shown depends on a year NSE's list does not cover; "" otherwise."""
    years = sorted({pd.Timestamp(d).year for d in days if d is not None and not pd.isna(d)})
    missing = [y for y in years if not covers(y)]
    if not missing:
        return ""
    return (f"NSE has not published its {' and '.join(map(str, missing))} holidays yet, "
            "so this date assumes none falls in between.")


def sessions(start, end) -> list[pd.Timestamp]:
    """NSE's sessions from `start` to `end`, both included: every day `not_a_session` does not rule out, so a
    weekday that is not a holiday, and an announced weekend or Muhurat session. The one answer to "which days are
    sessions" for counting them (S264 C02-017): two callers built a business-day calendar from the holiday list,
    which counted a Muhurat evening (8 Nov 2026) as closed and an announced Sunday (the Budget, 1 Feb 2026) as no
    session. A future session cannot be told from prices, so this reads NSE's lists, not the files.
    For a year holidays.csv does not cover (`covers`), only weekends and the fixed holidays are ruled out.
    The collectors' walks (`nse_history.weekdays`, `market_time.recent_trading_days`) are days to ask NSE for,
    not sessions: a holiday there costs one failed request."""
    days = pd.date_range(pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize(), freq="D")
    return [d for d in days if not not_a_session(d)]


def sessions_left(day: date) -> int:
    """Sessions of `day`'s month after it, by NSE's list (a year it does not cover: weekdays). Read by the look before a
    fetch (scripts/fetch_done.py) and the early settle (src/core/early_settle.py): both leave a month's last sessions alone."""
    last = calendar.monthrange(day.year, day.month)[1]
    later = (day.replace(day=n) for n in range(day.day + 1, last + 1))
    return sum(1 for d in later if d.weekday() < 5 and not not_a_session(d))


def announced_sessions() -> list[date]:
    """Holiday or weekend sessions NSE announced: its holiday list's Muhurat days
    and data/reference/nse/special_sessions.csv. The collector asks for these by
    date, since a weekday walk never reaches a Sunday (scripts/nse_collect.py)."""
    _hol, muhurat, special = _lists()
    return sorted(muhurat | special)


def not_a_session(day) -> str:
    """Why NSE cannot have traded on `day` ("" when it could)."""
    d = pd.Timestamp(day).date()
    hol, muhurat, special = _lists()
    if d in special or d in muhurat:
        return ""
    if d.weekday() >= 5:
        return "weekend"
    if (d.month, d.day) in FIXED:
        return FIXED[(d.month, d.day)]
    return hol.get(d, "")


def impossible_sessions(days) -> dict[date, str]:
    """{day: reason} for each held day NSE cannot have traded."""
    out = {}
    for day in days:
        why = not_a_session(day)
        if why:
            out[pd.Timestamp(day).date()] = why
    return out
