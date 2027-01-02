"""Per-system facts the strategy runs on: ledger, inception and membership.

Owner, 2026-09-27: three systems in one app -- Nifty 750, Nano Cap and
Combined -- each ranked, booked and recorded on its own. The strategy
(src/engine/backtester, the record's pinned configuration) is the same for
all three; what differs is who may be held, since when, and where the frozen
months are kept. Those three answers live here and nowhere else.

Membership is point in time for every system:
  Nifty 750  NSE's constituents, from data/membership_history.json
  Nano Cap   each month-end list (data/nanocap_membership.json), in force from
             the session it was built on -- the close that signals the next
             month's book -- until the next list
  Combined   the union of the two on every date both answer for, Nano Cap's
             lists to December 2026 only: Combined is retired with the
             January 2027 switch (S198, owner 22 Nov 2026), its last month
             December 2026
  Nifty 1000 NSE's constituents, data/membership_history.json indices.nifty_1000,
             reconstructed from 30 Oct 2026 until NSE's first list (S175)
  Nifty 500  NSE's constituents, data/membership_history.json indices.nifty_500, from
             31 Dec 2009 (S446; known to the programs, on no page yet)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.engine.extra_universe import (
    RECORDED_FROM,
    SYSTEM_500,
    SYSTEM_750,
    SYSTEM_1000,
    SYSTEM_COMBINED,
    SYSTEM_INCEPTION,
    SYSTEM_NAMES,
    SYSTEM_NANO,
    known,
)
from src.engine.ultra_nano import SWITCH_BOOK
from src.engine.membership import (
    load_history_or_none,
    members_on,
    record_snapshot,
)
from src.engine.track_record import INCEPTION, LEDGER_PATH
from src.loaders.app_pack import resolve as _pack
from src.loaders.nse_identity import price_tickers

DATA = Path(__file__).resolve().parents[2] / "data"
NANO_HISTORY_PATH = DATA / "nanocap_membership.json"

LEDGERS = {
    SYSTEM_750: LEDGER_PATH,
    SYSTEM_1000: DATA / "track_record_1000.json",
    SYSTEM_NANO: DATA / "track_record_nano.json",
    SYSTEM_COMBINED: DATA / "track_record_combined.json",
    SYSTEM_500: DATA / "track_record_500.json",
}


# The last month a retired system's record holds (S198 (e) D4): Combined ends with the
# month before the Ultra Nano Cap switch. Its ledger stays, read-only.
LAST_MONTH = {SYSTEM_COMBINED: pd.Period(SWITCH_BOOK, freq="M") - 1}


def ledger_path(system: str) -> Path:
    return LEDGERS[system]


def last_month(system: str) -> pd.Period | None:
    """The last month a system's record may hold, or None while it runs."""
    return LAST_MONTH.get(system)


def retired(system: str, today=None) -> bool:
    """Has the system's record ended, its last month behind today's (IST)? Combined from January 2027 (S198 (e) D4)."""
    last = last_month(system)
    if last is None:
        return False
    if today is None:
        from src.core.market_time import ist_now
        today = ist_now().date()
    return pd.Period(pd.Timestamp(today), freq="M") > last


def others_running(system: str, order: tuple[str, ...], today=None) -> list[str]:
    """The systems in `order` other than `system` whose record still runs. A stock page's "See it in Combined →"
    landed on the 750 from 1 Jan 2027, and "Ranks 12 in Combined" named a ranking no page shows (S278 rehearsal 1)."""
    return [s for s in order if s != system and not retired(s, today)]


def retired_line(system: str) -> str:
    """The one line a page shows when the address asks for a system that has ended (S198 (e) D4)."""
    return (f"{SYSTEM_NAMES[system]} ended with {last_month(system):%B %Y}; its record stays on Portfolio. "
            f"The pages show the {SYSTEM_NAMES[SYSTEM_750]}.")


def no_rebalance_line(system: str, check) -> str:
    """The plan's line when the book signalled at `check` falls after the system's last month: Combined at the 30 Dec
    2026 check has no January book (S198 (e) D4). "" while the system trades."""
    from src.engine.rebalance_calendar import book_month
    last = last_month(system)
    if last is None or book_month(check) <= last:
        return ""
    day = pd.Timestamp(check)
    return (f"{SYSTEM_NAMES[system]} ends with {last:%B %Y}, so there is no rebalance on {day.day} {day:%b}. "
            f"From {(last + 1).start_time:%-d %b} the pages show the {SYSTEM_NAMES[SYSTEM_750]}; "
            "its record stays on Portfolio.")


def successor_line(system: str, check) -> str:
    """With no_rebalance_line: the Nifty 750, which the pages show once the system has ended, does trade at `check`,
    from its own book (owner, 5 Dec 2026, Combined at the 30 Dec check: "Leave out + 750 link"). "" while the system
    trades."""
    if not no_rebalance_line(system, check):
        return ""
    day, new = pd.Timestamp(check), SYSTEM_NAMES[SYSTEM_750]
    return (f"The {new} does trade at the {day.day} {day:%b} check. Its sells and buys are worked from the {new}'s "
            f"own book, not {SYSTEM_NAMES[system]}'s.")


def inception(system: str) -> pd.Period:
    """The first month a system's live record may hold."""
    return (INCEPTION if system == SYSTEM_750
            else pd.Period(SYSTEM_INCEPTION[system], freq="M"))


def recorded_from(system: str) -> pd.Period | None:
    """The first month a system was live; every earlier one is worked out, whenever it is frozen. None: no such date, the
    month that has just closed is recorded as it happened (track_record.finalize_months)."""
    month = RECORDED_FROM.get(known(system))
    return None if month is None else pd.Period(month, freq="M")


def nano_history(path: Path | str = NANO_HISTORY_PATH, *,
                 before_switch: bool = False) -> dict[str, Any] | None:
    """Nano Cap's month-end lists as a membership timeline, or None without any.

    `before_switch`: the ₹2,000 Cr lists only, without the Ultra Nano Cap lists from 30 Dec 2026 (a month entry
    with a "rule", scripts/build_extra_universe.py), for Combined, which ends with December 2026.
    """
    try:
        months = json.loads(Path(_pack(path)).read_text(encoding="utf-8")).get("months", {})
    except (OSError, ValueError):
        return None
    if before_switch:
        months = {k: v for k, v in months.items() if not v.get("rule")}
    history: dict[str, Any] = {"schema_version": 1, "index": "NANO CAP",
                               "baseline": None, "changes": []}
    for as_of in sorted(months):
        symbols = months[as_of].get("symbols") or []
        if symbols:
            history, _ = record_snapshot(history, as_of, symbols)
    if not history.get("baseline"):
        return None
    listed = {s for m in months.values() for s in (m.get("symbols") or [])}
    history["aliases"] = price_tickers(listed)   # src/loaders/nse_identity.price_tickers (S227)
    return history



def _dates(history: dict[str, Any]) -> list[str]:
    return [history["baseline"]["date"]] + [c["date"] for c in history.get("changes") or []]


def combined_history(h750: dict[str, Any] | None,
                     hnano: dict[str, Any] | None) -> dict[str, Any] | None:
    """The union of the two timelines, from the first date both answer for."""
    if not h750 or not hnano:
        return None
    start = max(h750["baseline"]["date"], hnano["baseline"]["date"])
    dates = sorted({d for d in _dates(h750) + _dates(hnano) if d >= start} | {start})
    history: dict[str, Any] = {"schema_version": 1, "index": "COMBINED",
                               "baseline": None, "changes": []}
    for d in dates:
        a, b = members_on(h750, d, canonical=True), members_on(hnano, d, canonical=True)
        if a is None or b is None:
            continue
        history, _ = record_snapshot(history, d, a | b)
    if not history.get("baseline"):
        return None
    # Both timelines' ticker changes (S227). The members above are canonical already, so this moves no
    # book; it lets a name stored under its old ticker (a book in data/record_books.json, S185 phase 2)
    # find its prices, as it does in the Nano Cap timeline.
    aliases = {**(h750.get("aliases") or {}), **(hnano.get("aliases") or {})}
    return history | {"aliases": aliases} if aliases else history


def membership_for(system: str) -> dict[str, Any] | None:
    """The point-in-time membership timeline the backtest scores a system on. An unknown key is an error (S446)."""
    known(system)
    h750 = load_history_or_none()
    if system == SYSTEM_750:
        return h750
    if system in (SYSTEM_1000, SYSTEM_500):
        # NSE's Nifty 1000, recorded from 30 Oct 2026 (S175), and its Nifty 500. Imported here:
        # index_universe imports this module.
        from src.engine.index_universe import index_history
        return index_history("nifty_1000" if system == SYSTEM_1000 else "nifty_500", h750)
    if system == SYSTEM_NANO:
        return nano_history()
    # Combined never takes an Ultra Nano Cap list: its December 2026 book is replayed, and its last rebalance
    # costed, as the 750 with the ₹2,000 Cr list it was (S198 (e) D4).
    return combined_history(h750, nano_history(before_switch=True))


def prices_of_a_year_ago(system: str, adj_close: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame | None:
    """Closes of the members of a year before `as_of`, those that have since left included (S351 rows 4 and 11:
    today's list holds the winners and has dropped the losers). None where the system's membership record does not
    reach that far back, or under nine in ten of those members can be priced. The rows run from a little before
    that date."""
    from src.engine.membership import members_on
    from src.loaders import former_members

    history = membership_for(system)
    ago = members_on(history, as_of - pd.DateOffset(years=1), canonical=True) if history else None
    if not ago:
        return None
    # The 12-month window and the week before its first day: no need to widen the whole history.
    recent = adj_close[(adj_close.index >= as_of - pd.Timedelta(days=430)) & (adj_close.index <= as_of)]
    pool = former_members.with_former_members(recent, history)
    cols = [c for c in pool.columns if c in ago]
    return pool[cols] if len(cols) >= 0.9 * len(ago) else None


def unpriced_members(adj_close: pd.DataFrame, membership: dict[str, Any] | None, start: pd.Period,
                     months: int, skip=()) -> dict[str, list[str]]:
    """{signal session: members with no close that session} for each month from `start`.

    A month's book is formed at the session that signals it (the last before it,
    from the January 2027 book the second-last, S245); a member with no close
    there would be silently left out of the ranking it is scored on
    (S175). `skip` holds months ("YYYY-MM") not to check: those already frozen.
    The monthly freeze refuses the Nifty 1000 on any gap; the live record names
    them on the page.
    """
    if membership is None or adj_close is None or adj_close.empty:
        return {}
    idx = pd.DatetimeIndex(adj_close.index)
    skip = {str(k) for k in skip}
    out: dict[str, list[str]] = {}
    for k in range(months):
        month = start + k
        if str(month) in skip:
            continue
        # The session that signals `month`'s book (S245: from the January 2027 book
        # the second-last of the month before), on the list that book is ranked on.
        from src.engine import rebalance_calendar as rc
        day = rc.signal_day(month - 1, idx)
        if day is None or day not in idx:
            continue
        on = month.start_time if rc.last_session_fill(month) else day
        members = members_on(membership, on, canonical=True) or set()
        row = adj_close.loc[day]
        if isinstance(row, pd.DataFrame):          # a duplicated session: its last row
            row = row.iloc[-1]
        missing = sorted(s for s in members if s not in row.index or pd.isna(row[s]))
        if missing:
            out[f"{day:%Y-%m-%d}"] = missing
    return out
