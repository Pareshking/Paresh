"""The selling rule a page states: the one the next check applies (S329, owner 25 Dec 2026).

From the January 2027 book a holding is kept above its 200-day average and in the first 90 of the qualified; to the
December 2026 book it was the 50-day and 40. The buying rule did not change: above the 50-day average, within 20% of
the 52-week high; a holding below its 200-day average but above its 50-day one still passes it, and is kept. A page
about the next check reads its rule here, by the check's date, so none types a number; a page that shows a past sale
keeps the reason that sale was made for (`exit_average`).
"""
from __future__ import annotations

from functools import lru_cache

import pandas as pd

from src.engine import rebalance_calendar
from src.engine.track_record import LATER_FROM, TRACK_RECORD_CONFIG, live_config, live_config_at


@lru_cache(maxsize=64)
def _check_on(day: pd.Timestamp) -> pd.Timestamp:
    try:
        return rebalance_calendar.next_rebalance(day)[0]
    except ValueError:
        return day


def next_check(as_of=None) -> pd.Timestamp:
    """The next check on or after `as_of` (today when None); `as_of` itself where NSE's calendar gives none."""
    from src.core.market_time import ist_now
    return _check_on(pd.Timestamp(as_of if as_of is not None else ist_now().date()).normalize())


def config_at_next_check(as_of=None) -> dict:
    """The live system's rules at the next check on or after `as_of`: what sells a holding there."""
    return live_config_at(next_check(as_of))


def exit_ema(cfg: dict) -> int:
    """The average a holding is sold below: its own when the rules set one, else the buying rule's."""
    return int(cfg.get("exit_ema_period") or cfg.get("ema_period", TRACK_RECORD_CONFIG["ema_period"]))


def exit_config(exit_date) -> dict:
    """The live rules a sale filled on `exit_date` was made under. The fill's book month names the rule: a sale filled
    on 31 December 2026 was checked on the 30th, under the January 2027 book's rule."""
    try:
        book = rebalance_calendar.fill_book(pd.Timestamp(exit_date))
    except ValueError:
        book = pd.Timestamp(exit_date)
    return live_config(pd.Timestamp(book).to_period("M"))


def change_sentence() -> str:
    """When and why the selling rule changed, for the Guide and Configuration; its numbers are read from the rules."""
    old, new = live_config(LATER_FROM - 1), live_config(LATER_FROM)
    return (f"The selling rule changed with the {LATER_FROM.strftime('%B %Y')} book: from {exit_ema(old)}D EMA and the top "
            f"{int(old['buffer_n'])} to {exit_ema(new)}D EMA and the top {int(new['buffer_n'])}, because in the tests from 2010 the "
            "old rule sold many stocks that went on rising. The months before keep the rule they were made under.")
