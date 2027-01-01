"""Has today's session settled before 22:30 IST? The rule (S413, 1 Jan 2027). Pure: the clock and everything read come in.

Until S413 every daily source counted as settled at a fixed 22:30 IST (market_time.DOWNLOAD_SETTLES). Today's session may
now settle as soon as both hold, looked at between FROM and UNTIL:

  1. NSE's own file of the day is out and complete (file_problem): both of its daily files, written after the close and
     FILE_AGE old, agreeing with each other, with a row for nearly every share of our lists;
  2. Screener shows NSE's official close, to the paisa, for DRAW shares drawn by the date (shares_problem), half of them
     with futures, whose close comes from the closing auction since 3 Aug 2026.

Otherwise the session settles at 22:30, as before. `verdict` puts the two together and gives the proof: when NSE wrote the
later of its two files. That time is the same whoever asks and whenever, so "since the session settled" has one meaning.
market_time.session_is_downloadable is the one function that decides with it, and market_time.EARLY_SETTLE_FROM the one
switch. Twenty shares say that Screener has the official closes, not that it has all of them, so the walk made on a proof
compares every close it fetched with NSE's file before one is kept (walk_problem, scripts/sync_screener.py).

Never early (day_problem): a special session, a day NSE's holiday list does not know, and the last MONTH_END sessions of
a month, whose prices sign the next book.

Measured 1 Jan 2027: docs/archive/S413_EARLY_PRICES_2027-01-01.md.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

import pandas as pd

from src.core.market_time import INDIA_TZ
from src.loaders.nse_adjusted import SERIES_RANK

FROM = time(18, 0)                 # NSE's last write of a day's files was 17:52 at the latest in 148 sessions (Jun-Dec 2026)
UNTIL = time(21, 0)                # a walk takes an hour: one started later would still run at the 22:37 call, which then waits
FILE_AGE = timedelta(minutes=15)   # NSE writes its two files three minutes apart
DRAW = 20
FUTURES = 10                       # of them, at least: about one listed share in seven has futures, and chance could leave them out
SPARE = 5                          # more to ask in each half, for a share Screener does not answer for
MISSING_MAX = 0.01                 # of our listed shares NSE's file may lack (suspended, no trade): 5 of 1,178 at most, Oct-Dec 2026
PAISA = 0.0075                     # a paisa, less float noise (sync_screener.BAND_CHECK_PAISA)
OTHER_BASIS_MAX = 10               # shares a walk may hold on another price than NSE's, as the session before (the vote's limit)
VOLUME_MAX = 10                    # and with a volume below NSE's own: 1 of 1,630 at most in 48 sessions, Oct-Dec 2026
MONTH_END = 3                      # a month's last sessions: the list, the signal and the fill of the next book
MEMBERS = ("pd", "bc", "mcap")     # what the nightly jobs read from NSE's bundle: prices, book closures, market caps
SERIES = tuple(s for s in SERIES_RANK if s != "T0")   # a share's ordinary series; not the same-day trades, blocks or bonds


@dataclass(frozen=True)
class NseDay:
    """NSE's two files of one day, as read at one moment."""

    day: date
    written: datetime | None        # when NSE wrote the later of the two (their Last-Modified); None: it did not say
    full: pd.DataFrame              # the full bhavcopy (nse_bundle.parse_full_bhavcopy): symbol, series, close, prev_close, volume
    bundle: pd.DataFrame            # the bundle's price file (nse_bundle.parse_prices)
    members: tuple[str, ...] = ()   # which of MEMBERS the bundle holds


@dataclass(frozen=True)
class Shown:
    """Screener's newest row of one share."""

    day: date
    close: float
    volume: float


def _shares(rows: pd.DataFrame) -> pd.DataFrame:
    """One row per share and ordinary series that traded, by symbol."""
    r = rows[rows["series"].isin(SERIES) & (rows["symbol"].fillna("") != "") & (rows["volume"] > 0) & (rows["close"] > 0)]
    return r.set_index("symbol")[["series", "close", "prev_close", "volume"]]


def day_problem(day: date) -> str:
    """Why `day` waits for 22:30 whatever the files say; "" for a session that may settle early."""
    from src.loaders.nse_calendar import announced_sessions, covers, not_a_session, sessions_left

    if not covers(day.year):
        return f"NSE's holiday list does not cover {day.year}"
    if why := not_a_session(day):
        return f"no session: {why}"
    if day.weekday() >= 5 or day in announced_sessions():
        return "a special session"
    if sessions_left(day) < MONTH_END:
        return f"one of the last {MONTH_END} sessions of its month: the next book is priced on them"
    return ""


def hour_problem(day: date, now: datetime) -> str:
    """Why `now` is no time to look at `day`'s session; "" between FROM and UNTIL that evening."""
    at = now.astimezone(INDIA_TZ)
    if at.date() != day:
        return f"{day} is not today"
    return "" if FROM <= at.time() <= UNTIL else f"looked at {at:%H:%M}, outside {FROM:%H:%M} to {UNTIL:%H:%M}"


def file_problem(nse: NseDay, listed: set[str], now: datetime) -> str:
    """Why NSE's file of the day cannot be taken as out and complete; "" when it can."""
    if nse.written is None:
        return "NSE's file does not say when it was written"
    at = nse.written.astimezone(INDIA_TZ)
    if at.date() != nse.day or at.time() < time(15, 30):
        return f"NSE's file was written {at:%d %b %H:%M}, not after the close of {nse.day:%d %b}"
    if now - at < FILE_AGE:
        return f"NSE's file was written at {at:%H:%M}, under {FILE_AGE.seconds // 60} minutes ago"
    if missing := [m for m in MEMBERS if m not in nse.members]:
        return f"NSE's bundle lacks {', '.join(missing)}"
    full, bundle = _shares(nse.full), _shares(nse.bundle)
    if full.empty or bundle.empty:
        return "NSE's file holds no shares"
    gone = sorted(listed - set(nse.full["symbol"]))
    if len(gone) > MISSING_MAX * len(listed):
        return f"NSE's file lacks {len(gone)} of our {len(listed):,} listed shares: {', '.join(gone[:5])}"
    both = full.reset_index().merge(bundle.reset_index(), on=["symbol", "series"], suffixes=("", "_bundle"))
    off = both[((both["close"] - both["close_bundle"]).abs() >= PAISA) | (both["volume"] != both["volume_bundle"])]
    if len(off) or len(both) < (1 - MISSING_MAX) * len(full):
        return f"NSE's two files differ: {len(off)} closes or volumes, {len(full) - len(both)} shares in one only"
    return ""


def draw(day: date, nse: NseDay, listed: set[str], futures: set[str]) -> tuple[list[str], list[str]]:
    """(shares with futures, the others) to ask Screener for, in order: each half's quota, then its spares.

    Drawn by the date, so every look of an evening asks the same shares: a fresh draw at each look would sooner or later
    miss a wrong close. Only listed shares that traded in one series; NSE's file has no row for one without a trade."""
    rows = _shares(nse.full)
    once = rows.index[~rows.index.duplicated(keep=False)]
    pool = sorted(listed & set(once))
    rng = random.Random(day.isoformat())
    halves = [s for s in pool if s in futures], [s for s in pool if s not in futures]
    sizes = FUTURES + SPARE, DRAW - FUTURES + SPARE
    return tuple(rng.sample(h, min(n, len(h))) for h, n in zip(halves, sizes))


def shares_problem(nse: NseDay, shown: dict[str, Shown]) -> str:
    """Why Screener's closes cannot be taken as NSE's official ones; "" when they can. `shown`: the shares that answered."""
    if len(shown) < DRAW:
        return f"Screener answered for {len(shown)} of {DRAW} shares"
    rows = _shares(nse.full)
    for sym, s in shown.items():
        if s.day != nse.day:
            return f"Screener's newest close of {sym} is of {s.day}"
        row = rows.loc[sym]
        if not abs(s.close - row["close"]) < PAISA:
            return f"Screener shows {sym} at {s.close:g}, NSE's close is {row['close']:g}"
        if not s.volume >= row["volume"]:
            return f"Screener counts {s.volume:,.0f} shares of {sym}, under NSE's own {row['volume']:,.0f}: still being added up"
    return ""


def verdict(day: date, now: datetime, nse: NseDay | None, listed: set[str], shown: dict[str, Shown]) -> tuple[datetime | None, str]:
    """(when `day`'s session settled, why), or (None, why it waits for 22:30)."""
    if why := day_problem(day) or hour_problem(day, now):
        return None, why
    if nse is None or nse.day != day:
        return None, "NSE's file of the day is not out"
    if why := file_problem(nse, listed, now) or shares_problem(nse, shown):
        return None, why
    at = nse.written.astimezone(INDIA_TZ)
    return at, f"NSE's file of {at:%H:%M} is complete and Screener shows its close for {len(shown)} of {len(shown)} shares"


def walk_problem(nse: NseDay | None, close: pd.DataFrame, volume: pd.DataFrame, asked: set[str], *, cut_short: bool = False) -> str:
    """Why a walk made on a proof must not keep today's row; "" when it may. Every close it fetched against NSE's file.

    `close`, `volume`: the walk's own, dates by share, today's row last. A share whose close is not NSE's today and was the
    session before has a price that is not final: one is enough. A share already off NSE's price the session before stands on
    another basis (an exchange's own close, a split restated early) and is written as it would be at 22:30."""
    if cut_short:
        return "Screener stopped the walk partway"
    if nse is None:
        return "NSE's file could not be read again"
    today = pd.Timestamp(nse.day)
    if today not in close.index:
        return f"the walk has no row for {nse.day}"
    rows = _shares(nse.full)
    traded = asked & set(rows.index)
    c, v = close.loc[today].dropna(), volume.reindex(close.index).loc[today]
    without = sorted(traded - set(c.index))
    if len(without) > MISSING_MAX * max(len(traded), 1):
        return f"{len(without)} of {len(traded):,} shares NSE traded have no close: {', '.join(without[:5])}"
    before = close.loc[close.index < today]
    fresh, other, low = [], [], []
    for sym in sorted(traded & set(c.index)):
        own = rows.loc[[sym]]
        hit = own[(own["close"] - c[sym]).abs() < PAISA]
        if hit.empty:
            last = before[sym].dropna().tail(1)        # the share's own last close, as NSE's previous close is; no day is filled
            same = last.empty or ((own["prev_close"] - last.iloc[0]).abs() < PAISA).any()
            (fresh if same else other).append(sym)
        elif not v.get(sym, float("nan")) >= hit["volume"].min():
            low.append(sym)
    if fresh:
        return f"{len(fresh)} closes are not NSE's, though the session before was: {', '.join(fresh[:5])}"
    if len(other) > OTHER_BASIS_MAX:
        return f"{len(other)} shares stand on another price than NSE's: {', '.join(other[:5])}"
    if len(low) > VOLUME_MAX:
        return f"{len(low)} volumes are under NSE's own: {', '.join(low[:5])}"
    return ""
