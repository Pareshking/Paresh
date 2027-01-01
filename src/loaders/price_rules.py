"""Which set of price rules a program reads with (S342, 2 Jan 2027).

Two sets stand side by side until the user has seen the ranks of both (docs/archive/S342_MERGE_PLAN_2026-12-28.md, part 6):

    the long file and the one price file   the newest: a demerger's locked days, bonus preference shares, a payout listed twice,
                                           rights issues under NSE's short words, every correction in notes.json
    the ranking, the record, its books     the rules of 31 December 2026

So a program reads the old set unless it asks for the newest at its start: scripts/build_nse_long_prices.py and the audits of its
file do. The app and the jobs that rank or freeze never do (tests/test_s342_price_rules.py). When part 6 is approved, this file goes and the newest is the
only set.
"""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

_newest = False


def newest() -> bool:
    return _newest


def use_newest(on: bool = True) -> None:
    """For a whole program: called once, before it reads an action or a price."""
    global _newest
    _newest = on


@contextmanager
def newest_rules(on: bool = True) -> Iterator[None]:
    """For a part of a program, and for tests."""
    before = _newest
    use_newest(on)
    try:
        yield
    finally:
        use_newest(before)
