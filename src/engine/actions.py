"""What the strategy would do at the next rebalance, from today's ranking.

A preview, not a prediction: it runs the strategy's own selection
(backtester._select_holdings: keep a holding while it ranks inside the buffer,
then fill from the top of the qualified list) and its own weighting
(apply_caps on an equal-weight book) on today's closes. The real orders are
struck at the rebalance close, so a name can still move in or out before then.
"""
from __future__ import annotations

from collections import Counter

from dataclasses import dataclass, field

import pandas as pd

from src.core.config import DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP
from src.engine.backtester import _select_holdings, sector_slots
from src.engine.exit_watch import BUY_EMA, Rules, qualified_ranks
from src.engine.portfolio import apply_caps


@dataclass
class Plan:
    sells: list[str]
    buys: list[str]
    holds: list[str]
    next_in_line: list[str]
    weights: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    off_list: dict[str, str] = field(default_factory=dict)   # sells by the list rule: {holding: why} (S198 (e) D6)
    ended: str = ""   # the system ends before the book this plan would buy: no trade, and why (S198 (e) D4)
    no_close: list[str] = field(default_factory=list)   # sells the ranking has no row for: no close on its session (S458)
    locked: list[str] = field(default_factory=list)   # held until the sale of the last review goes through (S390): in none of the lists above


def off_list_reasons(off: list[str], system: str, day, *, list_name: str, rule: str = "",
                     larger: set[str] | frozenset = frozenset(),
                     states: dict[str, str] | None = None) -> dict[str, str]:
    """{holding: why} for model-book holdings that are not on the list their next book is ranked on.

    The record ranks a system's members only (backtester._index_mask, on rebalance_calendar.member_day), so such a
    holding is sold at that rebalance whatever its rank (S198 (e) D6). Each reason reads after "it is", as
    exit_watch's sell reasons do. `larger` is the index the stock may have moved into (the Nifty 1000 for Ultra Nano
    Cap); `states` the Ultra Nano list's stocks as ultra_nano states, for its own reasons (ultra_nano.sell_at_rebalance).
    """
    from src.engine import extra_universe as xu
    from src.engine import ultra_nano as un

    when = f"from {pd.Timestamp(day).day} {pd.Timestamp(day):%b %Y}"
    if system == xu.SYSTEM_750:
        return {s: f"not in Nifty Total Market {when}" for s in off}
    if system in (xu.SYSTEM_1000, xu.SYSTEM_500):
        return {s: f"not in the {xu.SYSTEM_NAMES[system]} {when}" for s in off}
    if system != xu.SYSTEM_NANO:
        return {s: f"not in the {list_name} {when}" for s in off}
    if rule == "ultra_nano":
        why = un.sell_at_rebalance(off, states or {}, set(larger))
        cause = {un.SOLD_INTO_1000: "in the Nifty 1000", un.SOLD_BELOW_FLOOR: un.SOLD_BELOW_FLOOR,
                 un.SOLD_NO_CAP: un.SOLD_NO_CAP}
        return {s: f"{cause.get(why.get(s), un.SOLD_BELOW_FLOOR)}, so off the {list_name} {when}" for s in off}
    return {s: (f"in the 750, so off the {list_name} {when}" if s in larger else f"off the {list_name} {when}")
            for s in off}


def system_industry(industry: pd.Series, tv_sector: pd.Series, system: str,
                    nse_sector: pd.Series | None = None) -> pd.Series:
    """The group each stock is read under on a system's pages and in its sector cap. Nano Cap and Combined group by
    TradingView's sector, the list's industry where TradingView has none: NSE's industry names exist only for the
    750, so Combined would mix two taxonomies. The 750 and the 1000 keep NSE's industry (S175). app.py and
    scripts/s226_measure.py both read it here (S264 C12-031).

    `nse_sector`: NSE's sector by row (loaders/nse_classification.sector_map), given by app.py once the book the plan
    previews caps on it (model_record.nse_cap_since: Nano Cap from the January 2027 book, S226). Nano Cap then groups
    by it where it names one, as the record does (model_record.record_cap); Combined never does."""
    from src.engine.extra_universe import SYSTEM_COMBINED, SYSTEM_NANO
    if system not in (SYSTEM_NANO, SYSTEM_COMBINED):
        return industry
    tv = tv_sector.fillna("")
    out = tv.where(tv != "", industry)
    if system == SYSTEM_NANO and nse_sector is not None:
        nse = nse_sector.fillna("").astype(str)
        out = nse.where(nse != "", out)
    return out


def plan_rebalance(
    rank_df: pd.DataFrame,
    holdings: list[str],
    *,
    top_n: int = 20,
    buffer_n: int = 40,
    stock_cap: float = DEFAULT_STOCK_CAP,
    sector_cap: float = DEFAULT_SECTOR_CAP,
    spare: int = 4,
    standing: pd.Series | None = None,
    hold_cap: float | None = None,
    buy_weight: float | None = None,
    exit_ema: int = BUY_EMA,
) -> Plan:
    """Sells, buys and holds if the rebalance were struck at today's close.

    `holdings` not in the ranking cannot be judged and are left out of the
    plan (the page lists them separately); model_plan adds the ones the record
    sells because the ranking's session has no close of them. Weights are the strategy's equal
    weight projected onto the stock and sector caps.

    `exit_ema`: the average a holding is kept above, as `buffer_n` is the place it is kept to
    (track_record.live_config_at(the check)). A holding above it that could not be bought is ranked with the rest.
    """
    q = qualified_ranks(rank_df, held=holdings, rules=Rules(buffer_n=buffer_n, exit_ema=int(exit_ema)))
    # _select_holdings reads position in a best-first index; qualified_ranks is
    # already best first, so its index is the ranking.
    full_ranked = pd.Series(range(len(q), 0, -1), index=q.index, dtype=float)
    ranked = set(rank_df["Symbol"])
    known = [s for s in holdings if s in ranked]
    # A stock with no industry (blank, NaN or "Other") is a group of its own, as the record's
    # `backtest_page.industry_map` places it (owner, 2 Dec 2026, S263 C-F3/F4), so the plan
    # buys what the record buys; one shared "Other" made the cap bind on them jointly here only
    # (S264 C04-002). NaN is not an absent key, so it is mapped, not left to `.get` (C04-018).
    sector_map = ({s: v if not pd.isna(v) and str(v).strip() not in ("", "Other") else f"Unlabelled · {s}"
                   for s, v in rank_df.drop_duplicates("Symbol").set_index("Symbol")["Industry"].items()}
                  if "Industry" in rank_df.columns else {})
    # The same hard industry limit the backtest's selection applies.
    slots = sector_slots(top_n, stock_cap, sector_cap) if sector_map else None
    new_book = _select_holdings(full_ranked, known, top_n, buffer_n,
                                sector_map=sector_map or None, max_per_sector=slots)
    sells = [s for s in known if s not in new_book]
    buys = [s for s in new_book if s not in known]
    holds = [s for s in known if s in new_book]
    in_book = set(new_book)
    filled = Counter(sector_map.get(s, f"Unlabelled · {s}") for s in new_book)
    can_buy = q.index if int(exit_ema) == BUY_EMA else set(qualified_ranks(rank_df).index)   # a holding ranked only to be kept is no buy
    nxt = [s for s in q.index if s not in in_book and s in can_buy
           and (slots is None or filled[sector_map.get(s, f"Unlabelled · {s}")] < slots)][:spare]

    weights = pd.Series(dtype=float)
    if new_book:
        equal = pd.Series(1.0 / len(new_book), index=new_book)
        weights = apply_caps(equal, sector_map, sector_cap=sector_cap, stock_cap=stock_cap)
        # From the 30 Nov 2026 signal the record runs the six-monthly reset
        # (owner, 8 Nov 2026): between resets the plan strikes the record's
        # weights from the book as it stands (kept names keep their drift up to
        # `hold_cap`; each buy gets `buy_weight` from cash), so the Kite basket
        # buys what the record buys. At a reset month the caller passes no
        # `standing`, and every name is equal weight as above.
        if hold_cap is not None and standing is not None:
            from src.engine.backtester import _fixed_buys, _let_winners_run
            if buy_weight is not None:
                weights = _fixed_buys(weights, standing, known, hold_cap, buy_weight,
                                      sector_map or None, sector_cap)
            else:
                weights = _let_winners_run(weights, standing, known, hold_cap,
                                           sector_map or None, sector_cap)
    return Plan(sells=sells, buys=buys, holds=holds, next_in_line=nxt, weights=weights)


def standing_weights(book: pd.DataFrame, prices: pd.DataFrame | None) -> pd.Series | None:
    """The model book as it stands today: each name's struck weight carried from
    the last fill by its price, cash at 0% (the record's `_drift_holdings`)."""
    # The book is checked before its attrs are read: a None book raised AttributeError here, and
    # model_plan's own "no fill date" message never showed (S264 C04-015).
    if book is None or book.empty or prices is None or prices.empty:
        return None
    fill = pd.to_datetime(book.attrs.get("fill_date"), errors="coerce")
    if pd.isna(fill):
        return None
    w = pd.to_numeric(book.set_index("Symbol")["Weight %"], errors="coerce").fillna(0.0) / 100.0
    px = prices.reindex(columns=w.index).ffill()
    # The record's own drift, not a copy of it (S264 C04-016; owner, 4 Dec 2026): the copy kept an inf
    # growth from a 0 fill price, so one bad close made every weight NaN. From the last session on or
    # before the fill to the latest.
    from_idx = int(px.index.searchsorted(fill, side="right")) - 1
    if from_idx < 0:
        return None
    from src.engine.backtester import _drift_holdings
    return _drift_holdings(w, px, from_idx, len(px) - 1)


def fixed_buy_weight(equity: pd.Series | None, reset_months, buy_size: float) -> float | None:
    """A new buy's weight today under the six-monthly reset: `buy_size` of the
    account at the last reset fill (the session after a reset month's signal),
    over the account now. None without an equity curve."""
    eq = pd.Series(equity).dropna() if equity is not None else pd.Series(dtype=float)
    if eq.empty:
        return None
    eq.index = pd.DatetimeIndex(eq.index)
    months = set(reset_months or ())
    # The fill of each reset month's book: the session after its signal (S245: the
    # last session of the reset month from the January 2027 book, the first after it before).
    from src.engine import rebalance_calendar as rc
    fills = []
    for m in pd.unique(eq.index.to_period("M")):
        if m.month not in months:
            continue
        sig = rc.signal_day(m, eq.index)
        if sig is not None and (eq.index > sig).any():
            fills.append(eq.index[eq.index > sig][0])
    base = float(eq.loc[fills[-1]]) if fills else float(eq.iloc[0])
    now = float(eq.iloc[-1])
    return buy_size * base / now if now > 0 else None
