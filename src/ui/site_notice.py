"""The line at the top of every page naming the stocks the selected system cannot rank for lack of prices (S296).

Owner, 9 Dec 2026: "If our of what ever universe selected 10% stocks don't have price history we should show it. This
is valid for whatever is selected site wide", and option A: under 10% a quiet grey line names them, for every system,
in place of the line that named new index members with no Screener history; at 10% or more it is the amber band.

A stock counts when it is a member of the selected system (Nifty 750, Nifty 1000, > ₹2,000 Cr or Combined) and the
ranking has no row for it: the engine drops every stock it cannot score (`dropna(subset=["Score"])` in
src/engine/momentum.py), which is a stock with under 63 sessions of prices (MIN_OBSERVATIONS), none included. NSE's
DUMMY placeholder rows are not stocks and are not counted.

The grey line keeps the owner's approved sentence ("3 of 1,163 stocks have no price history yet, so they are not ranked:
A, B and C") but says "under 3 months of prices", the Screener footnote's reason (ranking_view.NOT_RANKED_REASON): on
9 Dec 2026 the 32 unranked stocks of the > ₹2,000 Cr list all had some prices, so "no price history" would be untrue.
"""
from __future__ import annotations

import html

from src.core.tickers import is_tradeable_symbol

SHARE = 0.10        # owner, 9 Dec 2026: the band from 10% of the selected system
NAMES_SHOWN = 5     # a line names this many stocks, then "and N more"
REASON = "under 3 months of prices"   # ranking_view.NOT_RANKED_REASON, the same words (a test holds them equal)


def members_of(symbols) -> list[str]:
    """The system's stocks: its members without NSE's placeholder rows, each once."""
    return sorted({str(s).strip().upper() for s in (symbols if symbols is not None else []) if is_tradeable_symbol(s)})


def unranked(members, rank_df) -> list[str]:
    """Members the ranking has no row for."""
    ranked = set()
    if rank_df is not None and "Symbol" in getattr(rank_df, "columns", ()):
        ranked = {str(s).strip().upper() for s in rank_df["Symbol"]}
    return [s for s in members_of(members) if s not in ranked]


def _names(symbols) -> str:
    """"HEG", "HEG and ICICIPRULI", "A, B, C, D, E and 3 more"."""
    symbols = list(symbols)
    shown, rest = symbols[:NAMES_SHOWN], len(symbols) - NAMES_SHOWN
    if rest > 0:
        return f"{', '.join(shown)} and {rest:,} more"
    return shown[0] if len(shown) == 1 else f"{', '.join(shown[:-1])} and {shown[-1]}"


def notice_html(members, rank_df) -> str:
    """The band (10% or more of the system), the grey line (fewer), or "" when every member is ranked."""
    total = len(members_of(members))
    missing = unranked(members, rank_df)
    n = len(missing)
    if not n or not total:
        return ""
    names = html.escape(_names(missing))
    if n / total >= SHARE:
        head = f"Data not available for {n:,} of {total:,} stocks ({round(n / total * 100):d}%)."
        return (f'<div class="stale-notice" role="status"><span class="warn-word">{html.escape(head)}</span> '
                f"They are not ranked until their prices arrive: {names}.</div>")
    verb, they = ("has", "it is") if n == 1 else ("have", "they are")
    return (f'<div class="stale-notice stale-notice-info" role="status">{n:,} of {total:,} stocks {verb} {REASON}, '
            f"so {they} not ranked yet: {names}.</div>")
