"""The model book's plan for the next rebalance, one function for every page (S154).

The Dashboard's "What happens on 30 Nov" and Actions both show the plan; they
built it separately, and only Actions passed the record's held weights, hold cap
and buy size (found 20 Nov 2026). The lists agreed that day, the weights did not
have to. Both now call `model_plan`.
"""
from __future__ import annotations

import pandas as pd

from src.engine import buy_after_sale
from src.engine.actions import Plan, fixed_buy_weight, plan_rebalance, standing_weights
from src.engine.track_record import live_config_at
from src.ui.formats import session_of
from src.ui.sell_rules import exit_ema


def model_plan(book: pd.DataFrame, record: dict | None, rank_df: pd.DataFrame, adj_close: pd.DataFrame,
               benchmark_close: pd.Series | None, system: str, check: pd.Timestamp, ledger: dict | None = None) -> Plan:
    """What the record would do at `check` on today's closes: sells, buys, holds and the
    weights it strikes. Between the six-monthly resets the kept names keep their drift up
    to the hold cap and each buy gets the record's buy size (owner, 8 Nov 2026)."""
    from src.engine.backtester import hold_cap_on
    from src.ui.book_series import book_equity

    from src.engine.systems import no_rebalance_line

    cfg = live_config_at(check)     # the rules that check applies: the selling rule changed on 30 Dec 2026 (S329)
    symbols = [] if book is None or book.empty else book["Symbol"].tolist()
    # A system that ends before this book (Combined at the 30 Dec 2026 check, S198 (e) D4) trades nothing there: the
    # pages say so, not a January book the record never buys.
    ended = no_rebalance_line(system, check)
    if ended:
        return Plan(sells=[], buys=[], holds=list(symbols), next_in_line=[], ended=ended)
    resets = tuple(cfg.get("weight_reset_months") or ())
    held = (hold_cap_on(cfg.get("hold_cap"), cfg.get("hold_cap_from"), check)
            and pd.Timestamp(check).month not in resets)
    standing = standing_weights(book, adj_close) if held else None
    # Between two reviews a sale can still wait for a close above its lowest price allowed, and a purchase for that sale (S390). Both belong to the last
    # review: for the next one the book is the one they leave behind. On the evening of a check what still waits is judged afresh, with all the others.
    waits = buy_after_sale.still(record)
    if waits and pd.Timestamp(check) <= session_of(adj_close):
        waits = None
    coming = [b["share"] for b in waits["still"]["waiting"] if b["share"] not in symbols] if waits else []
    if waits:
        locked = waits["still"]["locked"]
        symbols = [s for s in symbols if s not in locked] + coming
        if standing is not None:
            standing = pd.concat([standing.drop(locked, errors="ignore"), pd.Series({s: float(waits["plan"][s]) for s in coming}, dtype=float)])
    if held and standing is None:
        raise ValueError("The model book has no fill date, so its held weights cannot be read; "
                         "the plan would fall back to equal weight (current_book sets book.attrs['fill_date'])")
    # The record's buy size as set: `or 0.05` turned a size of 0 into 5% (S264 C06-021).
    buy_w = (fixed_buy_weight(book_equity(book, record, rank_df, adj_close, benchmark_close, system, ledger),
                              resets, float(cfg["buy_size"])) if held else None)
    # A holding off the list the next book is ranked on is sold there whatever its rank (S198 (e) D6): it takes no
    # place in the plan, as the record ranks members only.
    off = off_list_sells(symbols, system, check)
    ranked = rank_df[~rank_df["Symbol"].astype(str).isin(off)] if off and "Symbol" in rank_df.columns else rank_df
    plan = plan_rebalance(ranked, [s for s in symbols if s not in off], top_n=int(cfg["top_n"]),
                          buffer_n=int(cfg["buffer_n"]), exit_ema=exit_ema(cfg), stock_cap=float(cfg["stock_cap"]),
                          sector_cap=float(cfg["sector_cap"]), standing=standing,
                          hold_cap=cfg.get("hold_cap") if held else None, buy_weight=buy_w)
    plan.no_close = [s for s in without_a_close(symbols, rank_df, adj_close) if s not in off]
    plan.sells = [s for s in symbols if s in off] + plan.no_close + plan.sells
    plan.off_list, plan.locked = off, list(waits["still"]["locked"]) if waits else []
    for s in coming:            # not held yet. One that is past a selling limit by now, or has no close, is not bought: the sale it waits for buys the first that would come in
        if s in plan.holds:
            plan.holds.remove(s)
            continue
        plan.sells, plan.no_close, plan.buys = [x for x in plan.sells if x != s], [x for x in plan.no_close if x != s], plan.buys[1:]
        off.pop(s, None)
    return plan


def without_a_close(symbols: list[str], rank_df: pd.DataFrame, prices: pd.DataFrame | None, day=None) -> list[str]:
    """The holdings the ranking has no row for because its session has no close of them. The record sells them: its filters
    read that session's close (S309 L4). A stock ranked on its last print (pipeline.carried_symbols) has a row and is not
    here; but one stock without prices for weeks stops that for its whole list, as ELCIDIN does among the smaller companies.
    The plan then named neither a sale nor a hold: nineteen of twenty, with a purchase in the twentieth's place (S458).
    `day`: the session the ranking is of (default: the one these prices are ranked on)."""
    from src.ui.formats import session_of

    absent = [s for s in symbols if s not in set(rank_df["Symbol"].astype(str))] if "Symbol" in rank_df.columns else []
    if not absent or prices is None:
        return []
    day = session_of(prices) if day is None else pd.Timestamp(day)
    if day is None or day not in prices.index:
        return []
    return [s for s in absent if s in prices.columns and pd.isna(prices.at[day, s])]      # one that is not in the frame left the list: `off_list_sells`


def off_list_sells(symbols: list[str], system: str, check: pd.Timestamp) -> dict[str, str]:
    """{holding: why} for the model book's holdings that are not on the list its book signalled at `check` is ranked
    on (rebalance_calendar.member_day, as backtester._index_mask reads it). {} when that day's list is not known:
    a holding is never called a sale on a guess."""
    from src.engine import rebalance_calendar
    from src.engine.actions import off_list_reasons
    from src.engine.extra_universe import SYSTEM_750, SYSTEM_NANO, UNIVERSE_SHORT
    from src.engine.membership import members_on
    from src.engine.systems import membership_for

    if not symbols:
        return {}
    day = rebalance_calendar.member_day(check)
    history = membership_for(system)
    members = members_on(history, day.date(), canonical=True) if history else None
    if members is None:
        return {}
    off = [s for s in symbols if s not in members]
    if not off:
        return {}
    rule, larger, states = "", set(), None
    if system == SYSTEM_NANO:
        from src.loaders import extra_universe_loader as xl
        rule = xl.list_rule()
        if rule == xl.ULTRA_NANO:
            larger, states = set(xl.nifty_1000_members()["Symbol"].astype(str)), xl.list_states()
        else:
            larger = members_on(membership_for(SYSTEM_750), day.date(), canonical=True) or set()
    return off_list_reasons(off, system, day, list_name=UNIVERSE_SHORT[system], rule=rule, larger=larger,
                            states=states)
