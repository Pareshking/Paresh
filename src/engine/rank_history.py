"""The ranking as it stood at each month start and end, for the record's own book.

A Track Record month says what the book returned. This says why it held what it
held: for every name in a month's book, its rank and its entry gates (above the
50D EMA, within 20% of its 52-week high, in the index) on the signal date that
opened the month, and again on the date that closed it, with what the next
rebalance then did with it. The scores are the backtester's own
(`_composite_z_score`) read at the same dates from the same prices, on today's
windows and each date's own list. So a rank here is the rank the book was struck on
only from the 30 Dec 2026 signal: earlier books were struck on the old month windows
(TRACK_RECORD_CONFIG["window_rule_from"]), which this does not re-create (at the
30 Nov 2026 signal 270 of 291 ranks differ, S311, audit U01-05). A holding the
January 2027 rule keeps below its 50D EMA (track_record.live_config) has no rank here: this ranks what could be bought. No page shows these
ranks; pass `_composite_z_score` its `legacy_start` before one does. Nothing is scored
on a later date than it is labelled with.

A month starts at its signal date (the last session of the month before, filled at
the next close) and ends at the next signal date, which is also the next month's
start. The month in progress ends at the latest session.
"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

from src.core.config import MOMENTUM_WINDOWS
from src.engine.backtester import EMA_MIN_PRINTS, EMA_WARMUP_FROM, _warmup_cutoff_rows
from src.engine.backtester import _composite_z_score, _index_mask
from src.engine.calendar_momentum import (GAP_RETURNS_FROM, anchor_frame, composite_at, daily_log_returns, gap_log_returns,
                                         rank_by_score)
from src.engine.track_record import TRACK_RECORD_CONFIG

COLUMNS = ["date", "symbol", "rank", "score", "above_ema", "pct_of_high", "in_index", "qualifies"]


def snapshots(prices: pd.DataFrame, dates: Sequence[pd.Timestamp], *, membership=None,
              ema_period: int = TRACK_RECORD_CONFIG["ema_period"],
              high_pct: float = TRACK_RECORD_CONFIG["high_pct"],
              config_weights: Sequence[float] = tuple(TRACK_RECORD_CONFIG["config_weights"])) -> pd.DataFrame:
    """One row per (signal date, stock): rank among qualifiers, score, gates.

    `rank` is NaN for a stock that fails a gate (it is not in the ranking that day).
    """
    prices = prices.dropna(axis=1, how="all")
    total = float(sum(config_weights))
    weights = [w / total for w in config_weights] if total > 0 else [0.2] * len(config_weights)
    anchor = anchor_frame(prices)
    log_ret = daily_log_returns(prices)
    # From GAP_RETURNS_FROM the scorer's volatility reads the move across a hole (S264 C04-031), as the backtester's
    # and the Screener's do; an earlier date keeps the daily returns its book was struck on.
    gap_from = pd.Timestamp(GAP_RETURNS_FROM).normalize() if GAP_RETURNS_FROM else None
    gap_ret = gap_log_returns(prices) if gap_from is not None and len(prices.index) and prices.index[-1] >= gap_from else None
    ema = prices.ewm(span=ema_period).mean()
    # The screener's warm-up, from the date the rule takes effect (owner,
    # 10 Nov 2026). This module reports "the rank the book was struck on", so
    # it must apply the gate the book applied -- with no warm-up it certified
    # names as above their EMA that the Screener would not quote one for.
    warm_rows = _warmup_cutoff_rows(prices, EMA_MIN_PRINTS)
    warm_from = pd.Timestamp(EMA_WARMUP_FROM).normalize() if EMA_WARMUP_FROM else None
    # The same minimum the screener's gate reads (duplicate audit, 10 Nov
    # 2026): it was hardcoded here and in the backtester while
    # config.HIGH_52W_MIN_OBSERVATIONS held the number, so a test that
    # moved the constant proved nothing about either.
    # The 52-week high as the book read it on each date: the last 365 days, rolling (owner, 24 Nov 2026), or the
    # last 252 rows for a date before the record's go-live (TRACK_RECORD_CONFIG["high_rule_from"]).
    from src.engine.backtester import _rolling_high_at
    _hf = TRACK_RECORD_CONFIG.get("high_rule_from")
    high_from = pd.Timestamp(_hf).normalize() if _hf else None
    # Plain arrays from here on, a row a stock and a column a session: a table for each of the 400 days the Screener and the Guide look back at
    # cost ten times the counting (S393). Closes in a narrower type than float64 go through the tables, which round to that type.
    plain = bool((prices.dtypes == np.float64).all())
    px, mean = prices.to_numpy().T, ema.to_numpy().T
    at, lists, everyone = [], {}, np.ones(len(prices.columns), dtype=bool)
    cols: dict[str, list] = {c: [] for c in COLUMNS[2:]}
    arrays = {id(f): f.to_numpy().T for f in (anchor, log_ret, gap_ret) if f is not None} if plain else {}
    for d in dict.fromkeys(pd.Timestamp(x) for x in dates):
        pos = prices.index.searchsorted(d, side="right") - 1
        if pos < 0:
            continue
        day = prices.index[pos]
        p, e = px[:, pos], mean[:, pos]
        h = _rolling_high_at(prices, pos, legacy=high_from is not None and pd.Timestamp(day).normalize() < high_from).to_numpy()
        if warm_from is not None and pd.Timestamp(day).normalize() >= warm_from:
            e = np.where(warm_rows <= pos, e, np.nan)
        above = p > e
        near = p >= h * high_pct
        idx_mask = _index_mask(membership, prices.columns, day, lists)
        in_idx = everyone if idx_mask is None else idx_mask.to_numpy(dtype=bool)
        qualifies = above & near & (p > 0) & in_idx
        # Scored among that day's index members only, as the Screener scores
        # its 750 (owner, 7 Nov 2026: "any rank used must be originated from
        # screener"). Scoring the whole frame -- which carries the stocks that
        # have since left the index -- moved every z-score a little and swapped
        # neighbours: ACUTAAS ranked 44th of the qualified here and 45th on the
        # Screener on 6 Nov (62 adjacent swaps; same set of 239, same gates).
        ret = gap_ret if gap_ret is not None and pd.Timestamp(day).normalize() >= gap_from else log_ret
        who, score, rank = np.flatnonzero(in_idx), np.full(len(p), np.nan), np.full(len(p), np.nan)
        if plain:
            score[who] = composite_at(px, arrays[id(anchor)], arrays[id(ret)], who, prices.index, pos, MOMENTUM_WINDOWS, weights)
        else:
            members = prices.columns[who]
            score[who] = _composite_z_score(prices[members], ret[members], pos, MOMENTUM_WINDOWS, weights, prices_anchor=anchor[members]).to_numpy()
        ranked = qualifies & ~np.isnan(score)
        rank[ranked] = rank_by_score(pd.Series(score[ranked], index=prices.columns[ranked])).to_numpy()     # a tie ordered by symbol (S264 C05-014)
        at.append(pos)
        with np.errstate(divide="ignore", invalid="ignore"):
            row = (rank, score, above, p / h, in_idx, qualifies)
        for c, v in zip(cols, row, strict=True):
            cols[c].append(v)
    if not at:
        return pd.DataFrame(columns=COLUMNS)
    n = len(prices.columns)
    return pd.DataFrame({"date": prices.index[np.repeat(at, n)], "symbol": prices.columns[np.tile(np.arange(n), len(at))],
                         **{c: np.concatenate(v) for c, v in cols.items()}})


def _signal_dates(prices: pd.DataFrame, tradebook: pd.DataFrame) -> dict[pd.Timestamp, pd.Timestamp]:
    """{period start (the fill) -> its signal date, the session before}."""
    out = {}
    for start in sorted(pd.to_datetime(tradebook["Period Start"]).dropna().unique()):
        pos = prices.index.searchsorted(pd.Timestamp(start))
        if 0 < pos < len(prices.index):
            out[pd.Timestamp(start)] = prices.index[pos - 1]
    return out


def month_books(prices: pd.DataFrame, tradebook: pd.DataFrame, *, membership=None, **kw
                ) -> dict[str, pd.DataFrame]:
    """{"2026-03": the book that month with start and end ranks and gates}.

    Rows: every name bought or retained at the month's signal date. Columns hold the
    start and end rank, whether each gate held at start and end, and what the next
    rebalance did (HOLD, SELL, or "Held to date" for the month in progress).

    A month's book is the one its review struck. A locked share sold on a later evening of it (S390, the rows with
    a "Review") reads "Sold" with that sale's reason; what was bought for it is in the trade history alone.
    """
    if tradebook is None or tradebook.empty:
        return {}
    tb = tradebook.copy()
    tb["Period Start"] = pd.to_datetime(tb["Period Start"])
    later = tb.iloc[0:0]
    if "Review" in tb.columns:
        later, tb = tb[tb["Review"].notna()], tb[tb["Review"].isna()]
    sig = _signal_dates(prices, tb)
    starts = sorted(sig)
    last_day = prices.index[-1]
    snap = snapshots(prices, list(sig.values()) + [last_day], membership=membership, **kw)
    at = {d: {c: dict(zip(g["symbol"], g[c], strict=True)) for c in ("rank", "above_ema", "pct_of_high", "in_index")} for d, g in snap.groupby("date")}
    ends = {s: (sig[starts[i + 1]] if i + 1 < len(starts) else last_day) for i, s in enumerate(starts)}
    out: dict[str, pd.DataFrame] = {}
    for i, s in enumerate(starts):
        rows = tb[tb["Period Start"] == s]
        book = rows[rows["Action"].str.contains("BUY|HOLD", na=False)]
        nxt = tb[tb["Period Start"] == starts[i + 1]] if i + 1 < len(starts) else tb.iloc[0:0]
        a, b = at[sig[s]], at[ends[s]]
        recs = []
        fates = {f["Symbol"]: f for f in reversed(nxt.to_dict("records"))}
        if len(later):
            gone = later[(pd.to_datetime(later["Review"]) == s) & later["Action"].str.contains("SELL", na=False)]
            fates |= {f["Symbol"]: f for f in gone.to_dict("records")}
        for r in book.to_dict("records"):
            sym = r["Symbol"]
            fate = fates.get(sym)
            recs.append({
                "Symbol": sym,
                "Action": "Bought" if "BUY" in r["Action"] else "Held",
                "Weight %": r.get("Weight %"),
                "Rank at start": a["rank"].get(sym, np.nan),
                "Rank at end": b["rank"].get(sym, np.nan),
                "Above 50D EMA start": bool(a["above_ema"].get(sym, False)),
                "Above 50D EMA end": bool(b["above_ema"].get(sym, False)),
                "% of 52W high start": a["pct_of_high"].get(sym, np.nan),
                "% of 52W high end": b["pct_of_high"].get(sym, np.nan),
                "In index end": bool(b["in_index"].get(sym, False)),
                "Next rebalance": (("Held on" if "HOLD" in fate["Action"] else "Sold")
                                   if fate else ("Held to date" if i + 1 >= len(starts) else "–")),
                "Why": fate["Reason / Signal"] if fate else "",
            })
        # The book's month, not the fill's: from the January 2027 book a month's book is bought at the last close
        # of the month before, and January's overwrote December's under "2026-12" (S309 L6, U02-03).
        from src.engine.rebalance_calendar import fill_book
        key = f"{fill_book(s):%Y-%m}"
        out[key] = pd.DataFrame(recs)
        out[key].attrs.update(start=str(sig[s].date()), end=str(ends[s].date()),
                              in_progress=i + 1 >= len(starts))
    return out
