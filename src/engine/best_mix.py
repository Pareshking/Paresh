"""The practice book "Best mix" on today's list: what it would buy at the last close, holding nothing (S329).

User, 24 Dec 2026: "can I filter the stocks for best mix using screener on our site?"; 25 Dec: "best mix (removing
nifty 100)". The rules are the shadow book's own configuration (track_record.SHADOWS["best_mix"], fixed before its
first signal), and each step is the function the engine takes it with, so the Screener's list and the book's cannot
drift apart:

    score      backtester._composite_z_score, the live composite, at the live record's month weights, read `score_skip` sessions early
    filters    exit_watch.qualified_ranks: above the 50D EMA, within 20% of the 52-week high, a close that day
    size       backtester._off_index: not on the Nifty 100's dated list (index_universe.index_history)
    the 20     backtester._select_holdings from an empty book: best first, at most 8 from one industry

A reader's own Configuration weights move the site's ranking, never this list: it reads the ranking table for the two
filters only, which carry no weight.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.engine import rebalance_calendar
from src.engine.backtester import (MOMENTUM_WINDOWS, IndexListMissing, _composite_z_score, _off_index,
                                   _select_holdings, sector_slots)
from src.engine.calendar_momentum import anchor_frame, score_log_returns
from src.engine.exit_watch import qualified_ranks
from src.engine.pipeline import ranked_close
from src.engine.track_record import SHADOWS

BOOK = SHADOWS["best_mix"]
# All it reads of the ranking table (qualified_ranks): the names, the two filters and the price-gap mark.
RANKING_READS = ("Symbol", "Above 50 EMA", "Near 52W High", "Data Gap")
# Prices read for the score: its longest window (12 months) with room for the anchor before it.
SCORE_MONTHS = 17


@dataclass(frozen=True)
class BestMix:
    """`bought`: the picks in order. `rank`: every stock's place by the best mix among those it may buy, best first.
    `why` says why there is no list, when there is none."""
    bought: list[str] = field(default_factory=list)
    rank: pd.Series = field(default_factory=lambda: pd.Series(dtype=float))
    why: str = ""


def pick(close: pd.DataFrame, rank_df: pd.DataFrame, no_buy: dict | None,
         sector_map: dict[str, str] | None = None) -> BestMix:
    """What the best mix would buy at `close`'s ranked session with nothing held.

    `close` is the ranking's own frame (its columns are the list), `rank_df` its table, `no_buy` the dated list of the
    index it buys nothing from, `sector_map` the labels the record's industry cap reads (model_record.record_cap)."""
    cfg = BOOK.config
    if close is None or close.empty or rank_df is None or rank_df.empty:
        return BestMix(why="no ranking")
    prices = ranked_close(close)
    day = pd.Timestamp(prices.index[-1])
    try:
        may_buy = _off_index(cfg["no_buy_index"], no_buy, prices.columns, rebalance_calendar.member_day(day))
    except IndexListMissing as exc:
        logger.warning("Best mix: no list, %s.", exc)
        return BestMix(why="no index list")
    recent = prices.loc[day - pd.DateOffset(months=SCORE_MONTHS):].astype("float64")
    score = _composite_z_score(recent, score_log_returns(recent, day), max(len(recent) - 1 - cfg["score_skip"], 0), MOMENTUM_WINDOWS,
                               cfg["config_weights"], prices_anchor=anchor_frame(recent))
    passing = [s for s in qualified_ranks(rank_df).index if s in score.index and may_buy[s]]
    ranked = score.reindex(passing).dropna().sort_values(ascending=False)
    bought = _select_holdings(ranked, [], cfg["top_n"], cfg["buffer_n"], sector_map=sector_map or None,
                              max_per_sector=sector_slots(cfg["top_n"], cfg["stock_cap"], cfg["sector_cap"])
                              if sector_map else None)
    return BestMix(bought=bought, rank=pd.Series(np.arange(1, len(ranked) + 1), index=ranked.index))
