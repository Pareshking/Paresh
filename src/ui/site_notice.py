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

S309 F23 (audit of 23 Dec 2026, U11-03): the engine also drops a stock with years of prices when the ranking's session
has no close for it (the end of each window is read on that session, never carried forward; a straggler is carried only
within pipeline.carried_symbols' limits). A suspension or a lost feed then read "under 3 months of prices". Such a member
(MIN_OBSERVATIONS closes or more) is now named with its last close: "no recent close (last close 10 Nov 2026)". Decided
by rule, owner to confirm the words.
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


def no_recent_close(symbols, prices) -> dict[str, object]:
    """{symbol: its last close} for each of `symbols` with prices enough to rank (MIN_OBSERVATIONS closes) up to the
    ranking's session, which has no close for it: the reason it is not ranked is a missing close, not a short history
    (S309 F23). {} without prices."""
    if prices is None or not len(getattr(prices, "index", ())) or not symbols:
        return {}
    import pandas as pd

    from src.engine.momentum import MIN_OBSERVATIONS
    from src.ui.formats import session_of, to_session
    session = session_of(prices)
    upto = to_session(prices, session)
    cols = {str(c).strip().upper(): c for c in upto.columns}
    out = {}
    for s in symbols:
        c = cols.get(str(s).strip().upper())
        if c is None:
            continue
        col = upto[c]
        last = col.last_valid_index()
        if last is not None and pd.Timestamp(last) < session and int(col.notna().sum()) >= MIN_OBSERVATIONS:
            out[s] = pd.Timestamp(last)
    return out


def last_close_names(dated: dict) -> list[str]:
    """["S00 (last close 10 Nov 2026)", ...] in the order given."""
    from src.ui.formats import date
    return [f"{s} (last close {date(d)})" for s, d in dated.items()]


def _names(symbols) -> str:
    """"HEG", "HEG and ICICIPRULI", "A, B, C, D, E and 3 more"."""
    symbols = list(symbols)
    shown, rest = symbols[:NAMES_SHOWN], len(symbols) - NAMES_SHOWN
    if rest > 0:
        return f"{', '.join(shown)} and {rest:,} more"
    return shown[0] if len(shown) == 1 else f"{', '.join(shown[:-1])} and {shown[-1]}"


def notice_html(members, rank_df, prices=None) -> str:
    """The band (10% or more of the system), the grey line (fewer), or "" when every member is ranked. `prices`: the
    ranking's frame, to tell a member with no recent close from one too new to rank (S309 F23)."""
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
    stale = no_recent_close(missing, prices)
    new = [s for s in missing if s not in stale]
    open_ = '<div class="stale-notice stale-notice-info" role="status">'
    if not stale:
        verb, they = ("has", "it is") if n == 1 else ("have", "they are")
        return f"{open_}{n:,} of {total:,} stocks {verb} {REASON}, so {they} not ranked yet: {names}.</div>"
    dated = html.escape(_names(last_close_names(stale)))
    if not new:
        verb, they = ("has", "it is") if n == 1 else ("have", "they are")
        return f"{open_}{n:,} of {total:,} stocks {verb} no recent close, so {they} not ranked: {dated}.</div>"
    v1, v2 = ("has" if len(stale) == 1 else "have"), ("has" if len(new) == 1 else "have")
    return (f"{open_}{n:,} of {total:,} stocks are not ranked: {dated} {v1} no recent close, and "
            f"{html.escape(_names(new))} {v2} {REASON}.</div>")
