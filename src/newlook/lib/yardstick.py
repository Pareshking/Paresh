"""The index a list's result stands beside (S372; docs/PAGE_MOVES.md, "Which index stands beside a figure"): the one place for every page.

The Nifty 1000 list changes its index once. NSE's own Nifty 1000 is in our files since 16 November 2026 only, the list's record since 2 November, so
until the close of JOIN the list stands beside the Nifty Total Market and from there beside the Nifty 1000. Its yardstick is one line of levels, the
one index to that close and the other's own changes after it: a span that ends by JOIN reads the Nifty Total Market alone, one that begins
there or later the Nifty 1000 alone, and one that crosses it both, which the page says in a line of its own (`words`).
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

MARKET, MARKET_NAME = "nifty_total_market", "Nifty Total Market"
MICRO, MICRO_NAME = "nifty_microcap_250", "Nifty Microcap 250"
OWN, OWN_NAME = "nifty_1000", "Nifty 1000"
LIST = "nifty_1000"                         # the list that changes its index; the others keep theirs
INDEX = {"total_market": (MARKET, MARKET_NAME), LIST: (MARKET, MARKET_NAME), "nifty_500": ("nifty_500", "Nifty 500"), "smaller_companies": (MICRO, MICRO_NAME)}
JOIN = pd.Timestamp("2026-12-31")           # the close the two are linked at: the last one before 1 January 2027


@dataclass(frozen=True)
class Yardstick:
    levels: pd.Series                       # every change a page sets beside the list's is read from this
    name: str                               # the index that counts at its end
    day: pd.Timestamp                       # the page's day; the levels end before it while the index's close has not come
    changes: bool = False                   # whether the index changed at JOIN

    def joined(self, since: pd.Timestamp) -> bool:
        """Whether a result from the close of `since` to the page's day is measured on both."""
        return self.changes and pd.Timestamp(since) < JOIN

    def words(self, since: pd.Timestamp, key: str = "index") -> dict:
        """What goes with such a result: {`key`: its index, or the one that counts now}, and when it is measured on both also {"joined": [the day
        of the change, the index before it, the line that says so]}."""
        if not self.joined(since):
            return {key: self.name}
        year = f" {JOIN.year}" if self.day >= JOIN + pd.DateOffset(months=11) else ""      # by then "31 December" may be another one
        return {key: self.name, "joined": [f"{JOIN:%Y-%m-%d}", MARKET_NAME, f"To {JOIN.day}\u00a0{JOIN:%B}{year} against the {MARKET_NAME}, since then against the {self.name}."]}


def there(name: str, closes: pd.DataFrame) -> bool:
    """Whether the index the list `name` stands beside has a column of closes here; `of` needs it (S446)."""
    return INDEX[name][0] in closes


def of(name: str, closes: pd.DataFrame, day: pd.Timestamp) -> Yardstick:
    """The yardstick of the list `name` on `day`. Without the Nifty 1000's closes after JOIN, or without its close of JOIN to link at, the levels end
    at that close: a page then says that the index's figure has not come, it does not take another index instead."""
    code, title = INDEX[name]
    levels = closes[code].dropna()[:day]
    if name != LIST or day <= JOIN:
        return Yardstick(levels, title, day)
    levels, own = levels[:JOIN], closes[OWN].dropna()[:day] if OWN in closes else pd.Series(dtype=float)
    if JOIN in levels.index and JOIN in own.index:
        levels = pd.concat([levels, own[own.index > JOIN] * (levels[JOIN] / own[JOIN])])
    return Yardstick(levels, OWN_NAME, day, True)
