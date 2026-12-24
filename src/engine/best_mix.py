"""The practice book "Best mix" on today's list: what it would buy at the last close, holding nothing (S329).

User, 24 Dec 2026: "can I filter the stocks for best mix using screener on our site?". The rules are the shadow
book's own configuration (track_record.SHADOWS["best_mix"], written down in
docs/archive/S327_STRATEGIES_2026-12-24.md section 10 before its first signal), and each step is the function the
engine takes it with, so the Screener's list and the book's cannot drift apart:

    score      backtester._composite_z_score, the live composite, on 3, 6 and 9 months at 25 / 50 / 25
    filters    exit_watch.qualified_ranks: above the 50D EMA, within 20% of the 52-week high, a close that day
    busy       liquidity.below_most_traded: not in the most traded 20% of the list, by the 60-session median
    the 20     backtester._select_holdings from an empty book: best first, at most 8 from one industry

A reader's own Configuration weights move the site's ranking, never this list: it reads the ranking table for the two
filters only, which carry no weight.

The traded value is the page's own price x volume. The book reads NSE's traded value file (24 MB, too heavy for a
page): the volume here counts both exchanges, so it stands about 7% higher and the odd stock near the line differs.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.core.logger import logger
from src.engine import liquidity
from src.engine.backtester import MOMENTUM_WINDOWS, _composite_z_score, _select_holdings, sector_slots
from src.engine.calendar_momentum import anchor_frame, score_log_returns
from src.engine.exit_watch import qualified_ranks
from src.engine.pipeline import ranked_close
from src.engine.track_record import SHADOWS

BOOK = SHADOWS["best_mix"]
# All it reads of the ranking table (qualified_ranks): the names, the two filters and the price-gap mark.
RANKING_READS = ("Symbol", "Above 50 EMA", "Near 52W High", "Data Gap")
# Prices read for the score: its longest window (9 months) with room for the anchor before it.
SCORE_MONTHS = 14
# A week whose last session "traded" at least as much as all its other sessions together, for more than half of the
# stocks, holds the week's total there and not the day's: the price store's re-read of its whole history, one night
# in 30, is weekly (sync_screener's deep check), and it writes the week's volume over the day's until the next run.
# On 24 Dec 2026 that was 71 to 75% of the stocks in every week, 0 to 6% after the next run; in ordinary weeks of
# three sessions or more, NSE's own volumes since 2015, 24% at most.
WEEK_TOTAL_SHARE = 0.5


@dataclass(frozen=True)
class BestMix:
    """`bought`: the picks in order. `rank`: every stock's place by the best mix among those it may buy, best first.
    `value_cr`: each stock's median daily traded value, ₹ crore. `cut_cr`: the least of the most traded part's, where
    "too traded" starts. `why` says why there is no list, when there is none."""
    bought: list[str] = field(default_factory=list)
    rank: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    value_cr: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    cut_cr: float | None = None
    why: str = ""


def day_volumes(volume: pd.DataFrame) -> pd.DataFrame:
    """`volume` with each week's total put back to its last session's own (WEEK_TOTAL_SHARE): the total less the week's
    other sessions. A stock whose last session is below that sum was stored as a day and is left as it is."""
    out = volume.copy()
    found = 0
    for _, week in volume.groupby(volume.index.to_period("W")):
        if len(week) < 3:            # with one other session, half the stocks trade more on the second of the two
            continue
        rest, last = week.iloc[:-1].sum(min_count=1), week.iloc[-1]
        total = last >= rest         # False where either is missing
        if total.sum() > WEEK_TOTAL_SHARE * int((last.notna() & rest.notna()).sum()):
            out.loc[week.index[-1]] = last.where(~total, last - rest)
            found += 1
    if found:
        logger.info("Best mix: the last session of %d week(s) held the week's volume; the day's own is read.", found)
    return out


def daily_value(close: pd.DataFrame, volume: pd.DataFrame | None) -> pd.DataFrame | None:
    """Price x volume, ₹ crore, over the last TRADED_WINDOW sessions of `close`; None without volume."""
    if volume is None or volume.empty or close is None or close.empty:
        return None
    tail = close.iloc[-(liquidity.TRADED_WINDOW + 7):]      # a week more, so the first week read is whole
    value = tail * day_volumes(volume.reindex(index=tail.index, columns=tail.columns).astype("float64")) / CRORE
    return value.iloc[-liquidity.TRADED_WINDOW:] if value.notna().to_numpy().any() else None


def pick(close: pd.DataFrame, rank_df: pd.DataFrame, value_cr: pd.DataFrame | None,
         sector_map: dict[str, str] | None = None) -> BestMix:
    """What the best mix would buy at `close`'s ranked session with nothing held.

    `close` is the ranking's own frame (its columns are the list), `rank_df` its table, `value_cr` the daily traded
    value in ₹ crore, `sector_map` the labels the record's industry cap reads (model_record.record_cap)."""
    cfg = BOOK.config
    if close is None or close.empty or rank_df is None or rank_df.empty:
        return BestMix(why="no ranking")
    prices = ranked_close(close)
    day = pd.Timestamp(prices.index[-1])
    try:
        value = None if value_cr is None else value_cr.loc[:day]
        may_buy = liquidity.below_most_traded(value, prices.columns, day, cfg["max_traded_pct"])
        median = liquidity.median_traded_value(value, day).reindex(prices.columns)
    except liquidity.TradedValueMissing as exc:
        logger.warning("Best mix: no list, %s.", exc)
        return BestMix(why="no traded value")
    recent = prices.loc[day - pd.DateOffset(months=SCORE_MONTHS):].astype("float64")
    score = _composite_z_score(recent, score_log_returns(recent, day), len(recent) - 1, MOMENTUM_WINDOWS,
                               cfg["config_weights"], prices_anchor=anchor_frame(recent))
    passing = [s for s in qualified_ranks(rank_df).index if s in score.index]
    ranked = score.reindex(passing)[may_buy.reindex(passing).fillna(False).astype(bool)].dropna()
    ranked = ranked.sort_values(ascending=False)
    bought = _select_holdings(ranked, [], cfg["top_n"], cfg["buffer_n"], sector_map=sector_map or None,
                              max_per_sector=sector_slots(cfg["top_n"], cfg["stock_cap"], cfg["sector_cap"])
                              if sector_map else None)
    # A stock with no known traded value is neither: it is not bought, and it does not set the line.
    busy = median[median.notna() & ~may_buy]
    return BestMix(bought=bought, rank=pd.Series(np.arange(1, len(ranked) + 1), index=ranked.index),
                   value_cr=median, cut_cr=float(busy.min()) if len(busy) else None)
