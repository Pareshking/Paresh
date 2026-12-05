"""Month-to-date prices and figures for the Portfolio page's record (portfolio_page.py).

What is left of the old Track Record tab: each system's own price frame
(`comparison_price_frame`) and the running month under the record's pinned
configuration (`record_mtd`). The frozen months are read from the ledgers in
data/ and never recomputed here.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.core.logger import logger
from src.engine.extra_universe import SYSTEM_750
from src.engine.model_record import record_run
from src.engine.systems import membership_for


def comparison_price_frame(system: str, selected_system: str, _fallback: pd.DataFrame) -> pd.DataFrame:
    """Build the MTD price frame from the system's own canonical universe.

    The Portfolio page normally loads the selected system's prices. That frame
    is valid for Nifty 750, but it cannot be reused for Nano Cap because Nano
    is deliberately disjoint from the 750; Combined may contain both. The
    comparison must therefore resolve each system independently.

    Another system's closes come from the shared Screener store, for its
    current members only, as the page builds the selected system's frame; its
    former members come from the former-member file inside record_run(), on
    both paths (S280). record_run() then strikes the Nifty 750's month on
    NSE's closes as published, when nse_prices.basis_frame can build them, and
    the other systems' on this frame as given.
    Membership comes from the same point-in-time system timeline used by
    record_run(). No fallback to another system is allowed: doing so would
    silently report a wrong MTD portfolio under the right system name.
    """
    # For the system currently selected in Portfolio, use the exact same
    # validated price frame already consumed by record_run(). This keeps the
    # headline MTD and the side-by-side MTD numerically identical. Other systems
    # still resolve their own independent canonical price frame below.
    #
    # Returned directly, never through a cache: this branch used to sit inside
    # an st.cache_data keyed on the two system names only, so after the prices
    # moved on the comparison kept serving the frame it had pickled, for up to
    # an hour (and held a 28 MB copy of it).
    if system == selected_system:
        return _fallback
    try:
        from src.loaders import screener_cache

        store, revision = screener_cache.configured()
        if store is None:
            return pd.DataFrame()
        frame = _system_prices(system, revision, store)
    except (OSError, ValueError) as exc:
        # A missing canonical source is a data condition, not permission to
        # substitute the currently selected system's prices.
        logger.warning("Record: %s prices not read (%s: %s)", system, type(exc).__name__, exc)
        return pd.DataFrame()
    except Exception:  # noqa: BLE001 -- the same empty frame, but a coding fault is named with its trace
        # S264 C09-017: a KeyError in the store or the membership code read as "no data", and the system's month
        # in progress dropped out of the Systems table with no word.
        logger.exception("Record: %s prices failed", system)
        return pd.DataFrame()
    return frame.copy(deep=False)


@st.cache_resource(show_spinner=False, ttl=3600, max_entries=4)
def _system_prices(system: str, store_revision: str, _store: pd.DataFrame) -> pd.DataFrame:
    """One system's closes from the shared Screener store, once per revision.

    The store is the app's own (src/loaders/screener_cache.py), not a second
    download; callers get a shallow copy, which pandas copy-on-write keeps
    from reaching this one.
    """
    history = membership_for(system)
    if not history:
        return pd.DataFrame()
    from src.loaders import price_source

    chosen = price_source.from_screener(_store)
    if chosen is None or chosen.close.empty:
        return pd.DataFrame()

    # The system's current members, as the page's own frame holds them (app.load_all_data: today's list).
    # record_run() adds each former member it needs from the former-member file, which carries a leaver
    # on by NSE's closes after Screener stops it. Every member ever, as here until 5 Dec 2026, put the
    # store's column in first, stopped on the leaver's last listed day, and with_former_members adds only
    # the columns a frame lacks: viewed from the 750, the > ₹2,000 Cr row sold PASHUPATI at its 30 Nov
    # close (34.60) where the page, the file and BSE's settlement have 1 Dec's (32.87; BSE 32.72), and
    # read +1.4% for December against +1.3% on its own page (S280). Joiners are current members, so
    # S194 F1 (ENNATURE unpriced) stays fixed.
    from src.engine.membership import members_on

    current = members_on(history, pd.Timestamp.max.normalize(), canonical=True) or set()
    symbols = {str(s).upper() for s in current}
    if not symbols:
        return pd.DataFrame()

    available = [c for c in chosen.close.columns
                 if str(c).upper() in symbols]
    return chosen.close.loc[:, available] if available else pd.DataFrame()


def record_mtd(
    adj_close: pd.DataFrame, benchmark_close: pd.Series | None, system: str = SYSTEM_750
) -> dict:
    """Month-to-date under the RECORD's configuration, not the Backtest tab's.

    The Backtest tab's sliders are for exploring. If MTD were taken from
    whatever they happen to be set to, the running month would be measured on a
    different strategy from every frozen month beside it, and the year-to-date
    column would silently mix the two. So run the pinned configuration.
    """
    return record_run(adj_close, benchmark_close, system).get("live_meta", {}) or {}
