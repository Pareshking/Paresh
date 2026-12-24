#!/usr/bin/env python3
"""Decide whether the nightly price chain needs a catch-up run (owner, 24 Nov 2026).

GitHub's scheduler sometimes drops the nightly Screener sync outright: on 23 Nov
2026 the 17:07 UTC slot and both daily-sync slots (17:30, 02:00 UTC) never
started, and the site kept 20 Nov's closes into the next morning.
`.github/workflows/screener_catchup.yml` runs this every 3 hours (S252, 9 Dec 2026) and acts only
when the published data is behind:

  screener  the published Screener store does not reach the newest session NSE
            has settled -> dispatch the Screener sync (the daily sync chains
            after it, as on a normal night);
  daily     the store reaches it but no daily sync has succeeded since the
            store was last published -> dispatch the daily sync;
  none      both are current -> the run ends green with nothing to do.

The target is the newest weekday past its settle window (22:30 IST) that NSE's
published list does not mark as a holiday, so a holiday or a weekend asks for
nothing. When the list does not cover the year, every weekday counts as a session
(S248, 1 Dec 2026: before, the answer was "cannot tell" and the Screener sync was
dispatched in every slot; the committed list ends with 2026). A weekday holiday then
reads as due: a Screener sync that succeeded after it settled counts as done, so it
costs one run that night, not one a slot.

The index closes (S246) and every other file the pages read (S248) are caught up by
`scripts/data_catchup.py`, the step after this one; it reuses `target_session` below.

After two walks of one session whose store was refused (outvoted, most often), the catch-up waits for the next
night's run rather than walk Screener again in every slot (S310 P3).

Usage:
  screener_catchup.py --store PATH --store-published ISO --daily-success ISO|"" [--screener-success ISO|""]
                      [--refused "ISO ISO ..."]
Prints one word (screener, daily or none) and a reason on stderr.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def target_session(now: datetime | None = None, *, weekdays_if_unknown: bool = False) -> date | None:
    """The newest session the published closes should already hold, or None (cannot tell).

    weekdays_if_unknown (S248): when NSE's list does not reach the year, take every weekday as a session
    instead of answering None. A holiday then reads as a session late (one wasted run) rather than every
    slot dispatching every job; from 15 Dec an issue asks for next year's list (scripts/data_catchup.py)."""
    from src.core.market_time import ist_now, recent_trading_days, session_is_downloadable
    from src.loaders.nse_calendar import covers, not_a_session

    reference = now or ist_now()
    for day in recent_trading_days(count=10, as_of=reference.date(), max_lookback_days=30):
        if not covers(day.year):
            if not weekdays_if_unknown:
                return None
        elif not_a_session(day):
            continue
        if session_is_downloadable(day, now=reference):
            return day
    return None


def store_last_session(path: str) -> date | None:
    """The last date in the Screener store, read from its index only."""
    import pandas as pd

    p = Path(path)
    if not p.exists():
        return None
    try:
        frame = pd.read_parquet(p, columns=[])
    except Exception:  # noqa: BLE001  (a store we cannot read is a store to rebuild)
        return None
    if not len(frame.index):
        return None
    return pd.Timestamp(frame.index.max()).date()


def _when(text: str | None) -> datetime | None:
    """`text` as an aware time, or None: market_time.parse_instant, shared with data_catchup (S264 C12-034)."""
    from src.core.market_time import parse_instant
    return parse_instant(text)


def settled_at(day: date) -> datetime:
    """When `day`'s session is settled: DOWNLOAD_SETTLES (22:30 IST) that evening, session_is_downloadable's
    window, read from market_time rather than typed again (S264 C12-034)."""
    from src.core.market_time import DOWNLOAD_SETTLES, INDIA_TZ
    return datetime.combine(day, DOWNLOAD_SETTLES, tzinfo=INDIA_TZ)


# Walks of one session whose store was refused (outvoted, or the ranking or row check), after which the catch-up waits
# for the next night's run (S310 P3, audit U04-06).
REFUSED_WALKS_MAX = 2


def decide(target: date | None, store_last: date | None, store_published: datetime | None,
           daily_success: datetime | None, *, screener_success: datetime | None = None,
           assumed: bool = False, refused: list[datetime] | tuple = ()) -> tuple[str, str]:
    """assumed: `target` is a weekday standing in for a session (NSE's list does not reach its year, S248). Then a
    Screener sync that succeeded after it settled counts as done, so a weekday holiday costs one run, not one a slot.

    refused: when each recent Screener sync whose store was refused started. After REFUSED_WALKS_MAX of them since
    `target` settled, no further walk is dispatched for it: a refusal (outvoted by the three-source vote, most often)
    lasts days, and each slot walked Screener again for ~52 minutes, eight slots a day. The next night's scheduled
    sync walks again. Given up: a same-day retry when the refusal clears by itself; the next night's run or a run
    started by hand then publishes."""
    if target is None:
        return "screener", "cannot tell which session is due (NSE's holiday list does not cover the year); running as before"
    if store_last is None or store_last < target:
        if assumed and store_last is not None and screener_success is not None and screener_success >= settled_at(target):
            return "none", (f"the store ends {store_last}, but a Screener sync succeeded after {target} settled and NSE's "
                            f"list does not reach {target.year}: {target} was likely a holiday")
        since = [t for t in refused if t is not None and t >= settled_at(target)]
        if len(since) >= REFUSED_WALKS_MAX:
            return "none", (f"the Screener store ends {store_last or 'nowhere'}, but {len(since)} Screener syncs since {target} "
                            "settled had their store refused: waiting for the next night's run (S310 P3)")
        return "screener", f"the Screener store ends {store_last or 'nowhere'}; {target} is due"
    if store_published is not None and (daily_success is None or daily_success < store_published):
        return "daily", (f"the store reaches {target} (published {store_published:%d %b %H:%M} UTC) but no daily sync has "
                         "succeeded since")
    return "none", f"the store reaches {target} and a daily sync has run since it was published: nothing to catch up"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", required=True, help="the published Screener store")
    ap.add_argument("--store-published", default="")
    ap.add_argument("--daily-success", default="")
    ap.add_argument("--screener-success", default="", help="when the newest successful Screener sync started")
    ap.add_argument("--refused", default="", help="when each recent Screener sync whose store was refused started, "
                                                   "space-separated (S310 P3)")
    a = ap.parse_args()
    from src.loaders.nse_calendar import covers

    target = target_session(weekdays_if_unknown=True)
    action, why = decide(target, store_last_session(a.store), _when(a.store_published), _when(a.daily_success),
                         screener_success=_when(a.screener_success),
                         assumed=target is not None and not covers(target.year),
                         refused=[_when(t) for t in a.refused.split()])
    print(why, file=sys.stderr)
    print(action)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
