"""Append-only monthly track record: what the strategy ACTUALLY posted, month by month.

The backtest recomputes everything from live price data on every run. That is
correct for a backtest and useless as a track record: survivorship in the
universe file, a vendor's price revision, a changed weight slider -- any of them
silently rewrites what "January" returned, and a record that changes when you
change your mind is not a record. It is a rolling opinion.

So a closed month is written ONCE and then frozen. `finalize_months` refuses to
touch a month it has already stored; nothing short of a deliberate, explicit
recompute can alter history. Each entry carries the configuration fingerprint
that produced it, so a later parameter change is visible as a discontinuity in
the record rather than a silent rewrite of everything before it.

Month-to-date is deliberately NOT stored. It moves every session, so it is
computed live and shown beside the frozen months, never folded into them.

Conventions match the reference tracker:
  Q1 = Jan·Feb·Mar, Q2 = Apr·May·Jun, Q3 = Jul·Aug·Sep, Q4 = Oct·Nov·Dec
  CY = Jan..Dec compounded;  FY = Apr(Y)..Mar(Y+1) compounded (Indian FY)
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, UTC
from pathlib import Path
from typing import Any
from collections.abc import Iterable

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.core.config import BENCHMARK_SYMBOL, BUY_AFTER_SALE, BUY_AFTER_SALE_FROM, RISK_FREE_RATE, SESSIONS_PER_YEAR
from src.engine import rebalance_calendar
from src.engine.calendar_momentum import GAP_RETURNS_FROM
from src.engine.metrics import hit_rate, max_drawdown

# Nothing before this month is ever recorded. The strategy's live history
# starts here; earlier "returns" would be pure hindsight simulation presented
# beside real ones.
INCEPTION = pd.Period("2026-01", freq="M")

# Repo-root anchored: see the note on LOG_PATH in corporate_actions.py. A
# missing ledger reads as an empty track record rather than an error.
LEDGER_PATH = Path(__file__).resolve().parents[2] / "data" / "track_record.json"
SCHEMA_VERSION = 1


# The configuration the record is kept under. It mirrors the Backtest tab's
# defaults, and it is pinned HERE rather than read from the UI on purpose: a
# track record has to be produced by one fixed setup, or its months are not
# comparable with each other. Changing anything in this dict changes the
# fingerprint, which marks every month written afterwards as a new regime and
# leaves the months before it untouched.
TRACK_RECORD_CONFIG: dict[str, Any] = {
    "top_n": 20,
    "rebal_freq": 21,
    "ema_period": 50,
    "high_pct": 0.80,
    "weight_method": "Equal Weight",
    "config_weights": [0.10, 0.30, 0.30, 0.20, 0.10],
    "cost_bps": 30.0,
    "buffer_n": 40,
    # From this signal the model scores the day's index members only, as the
    # Screener does (owner, 7 Nov 2026; backtester.MEMBERS_ONLY_SCORING_FROM).
    # A forward-dated rule: months it does not govern keep their fingerprint
    # (config_fingerprint_for_month), so no frozen month changes regime.
    "members_only_scoring_from": "2026-11-30",
    # The screener's 30-print EMA warm-up, from the same signal (owner,
    # 10 Nov 2026). Forward-dated, so every frozen month keeps its
    # fingerprint and replays unchanged.
    "ema_warmup_from": "2026-11-30",
    # The 52-week high over the last 365 days, rolling (owner, 24 Nov 2026: "Use calendar date everywhere"; it was
    # the last 252 rows), for the record from this signal. Forward-dated: a replay of a month signalled
    # earlier keeps the 252-row high it was struck under, so frozen months replay unchanged. The live
    # Screener and the research Backtest use the rolling 365 days throughout.
    "high_rule_from": "2026-11-30",
    # The fill day (owner, 1 Dec 2026, S245): from the January 2027 book the model ranks on the month's
    # second-last close and buys at its last close; before it, on the last close and at the next month's
    # first session. A BOOK MONTH, not a signal date (BOOK_MONTH_KEYS below). In the record's configuration so
    # January 2027 carries a fingerprint of its own; from 2027-01, so no frozen month changes (S264 D2-002;
    # owner, 4 Dec 2026).
    "fill_rule_from": rebalance_calendar.LAST_SESSION_FILL_FROM,
    # S211's window rule: a return window opens on the last session ON OR BEFORE the date it reaches back
    # to (it was the first session on or after), for the record from the January 2027 book (owner, 23 Nov
    # 2026: "from December we can monitor and from Jan onwards records are straight"). That book is ranked
    # at the 30 Dec close under S245, so the rule starts at that signal. Forward-dated: a replay of a month
    # signalled earlier keeps the rule it was struck under. The live Screener and the research Backtest use
    # on or before throughout.
    "window_rule_from": "2026-12-30",
    # The Sharpe's volatility reads the move across a hole in a stock's prices, as its return does (S264 C04-031;
    # owner, 4 Dec 2026: "rankings from then on"). The engine has scored on it from this date since 5 Dec; named here
    # so the months it governs say so (S309, U03_record-06; user, 24 Dec 2026: "yes, add it to January's record").
    # Not itself a signal day: the December book was signalled the day before it (30 Nov) on the old returns, and the
    # first signal on or after it is January's (30 Dec), so January 2027 is the first month to carry it.
    "gap_returns_from": GAP_RETURNS_FROM,
    # Six-monthly reset (owner, 8 Nov 2026: "6 monthly reset final", after TODO
    # S111's tests of four rules with a tax estimate: Nifty 500 2010-26 after
    # tax, monthly reset 15.41% a year, six-monthly 15.30%, the owner's fixed
    # buys 14.69%, yearly 14.58%; 2026 six-monthly best). From the 30 Nov 2026
    # signal:
    #   - at the March and September signals every holding goes back to 5%;
    #   - between them a kept holding keeps the weight the market gave it,
    #     trimmed only above 15%, and each new buy is 5% of the account at the
    #     last reset, paid from cash (fewer shares when cash is short; no kept
    #     name is sold to fund a buy; leftover stays cash)
    #   (backtester._fixed_buys, buy_size, weight_reset_months).
    # At the change-over the last reset is the 30 Sep 2026 signal's (the 1 Oct fill),
    # not the 2 Nov monthly one (owner, 2 Dec 2026, S264 D2-005: "Keep 1 Oct").
    # Forward-dated like the rule above, with its companions: earlier months
    # keep the monthly reset to 5% and their fingerprints.
    "hold_cap": 0.15,
    "buy_size": 0.05,
    "weight_reset_months": [3, 9],
    "hold_cap_from": "2026-11-30",
    # Position and industry caps (owner, 2026-10-02), HARD: no stock above 5%
    # and no NSE industry above 40% of the book at any rebalance. Enforced at
    # selection (at most 8 of 20 names per industry; the rest go to the
    # next-ranked name) and never relaxed by the weight projection. Between
    # rebalances the book is held (accrual buy_and_hold), so price moves can
    # carry an industry past 40% until the next rebalance trims it.
    # Industry labels are the NSE index file's, with TradingView mapped onto them
    # for former members (loaders/former_members.industry_for) -- today's labels.
    # From 4 Dec 2026 a TradingView change is kept with its date and a month's
    # signal caps under the label in force then (S264 C10-047); the NSE file's
    # own labels are still today's.
    "stock_cap": 0.05,
    "sector_cap": 0.40,
    "caps": "hard_at_rebalance",
    "sector_labels": "nse_index_industry_tv_fallback",
    # nano's industry cap on NSE's sector from the January 2027 book (S226; owner, 24 Nov 2026: "Ok", the cap
    # switches with S198's January change): NSE's sector where Screener names one
    # (loaders/nse_classification.sector_map), today's label where it names none, as scripts/s226_measure.py
    # measured it. A BOOK MONTH (BOOK_MONTH_KEYS); model_record.record_cap keeps every book signalled before it on
    # the labels it was struck with. The 750's and the Nifty 1000's labels are their lists' own, NSE's already,
    # so only nano's move (121 of 411 stocks on 24 Nov).
    "nse_sector_cap_from": "2027-01",
    "benchmark": BENCHMARK_SYMBOL,
    # Not a run_backtest argument: it names the ACCOUNTING, so the fingerprint
    # changes with it. From 2026-09-25 the backtest holds each book between
    # fills (buy and hold) instead of re-weighting it to target every session;
    # months frozen before that stay as they are and read as a separate regime.
    "accrual": "buy_and_hold",
    # The price basis, also not a run_backtest argument. From 2026-10-01 the 750's record
    # is struck on Screener's closes, as the live ranking is, with NSE's closes as
    # published only where Screener has none (src/loaders/nse_prices.py; Yahoo's
    # filled what neither had until Yahoo was retired on 2 Oct 2026).
    # Not a vendor's restated adjusted closes: a rebuilt month ranks on what was published,
    # and a stock that has since merged away keeps its prices.
    # scripts/update_track_record.py records the basis it actually used.
    "prices": "screener_primary",
}


# "Sell later" as the live rule, from the January 2027 book (owner, 25 Dec 2026; every figure: docs/BACKTEST_RECORD.md
# sections 4 and 5). A holding is kept while its close is above its 200-day average (it was the 50-day, the buying rule's)
# and it ranks in the first 90 (it was 40). Buying is unchanged: above the 50-day average, within 20% of the 52-week high.
# Forward-dated like every rule above: the first signal struck under it is 30 Dec 2026, so every month before January 2027
# keeps its fingerprint and replays unchanged. Kept out of TRACK_RECORD_CONFIG, because the shadow records are built on
# that and theirs do not move: the record itself runs on RECORD_CONFIG, and a page that shows the rule asks live_config.
LATER_SIGNAL = "2026-12-30"                              # its first signal
LATER_FROM = pd.Period(LATER_SIGNAL, freq="M") + 1       # and that signal's BOOK month, January 2027
LATER_EXIT = {"exit_ema_period": 200, "buffer_n": 90}
# What the record is run and fingerprinted on. `exit_rule_from` dates the two keys beside it (FORWARD_DATED_COMPANIONS),
# so one run crosses the change: signals before it sell below the 50-day average or past `buffer_n` 40.
RECORD_CONFIG: dict[str, Any] = {**TRACK_RECORD_CONFIG, "exit_rule_from": LATER_SIGNAL,
                                 "exit_ema_period": LATER_EXIT["exit_ema_period"], "exit_buffer_n": LATER_EXIT["buffer_n"]}
# "New buy only after existing shares sold" (S390): a key, and so a fingerprint of its own, from that month on (the switch: core/config.py). A BOOK MONTH
# (BOOK_MONTH_KEYS), read by engine/buy_after_sale.for_run; not a run_backtest setting. The practice books do not take it.
if BUY_AFTER_SALE:
    RECORD_CONFIG["buy_after_sale_from"] = BUY_AFTER_SALE_FROM
# Every dated change to the live rules, oldest first: (its first book month, the settings it changes). A later change is added
# here, and the Backtest page then opens on it by itself (user, 26 Dec 2026, S334). `live_config_at` and RECORD_CONFIG
# still name theirs one by one.
LIVE_RULE_CHANGES: tuple[tuple[pd.Period, dict[str, Any]], ...] = ((LATER_FROM, LATER_EXIT),)


def live_config(month) -> dict[str, Any]:
    """The live system's rules for the book of `month` (a Period, or anything pd.Period reads): TRACK_RECORD_CONFIG as it
    is before LATER_FROM; from it, with `exit_ema_period` 200 and `buffer_n` 90; and so for each of LIVE_RULE_CHANGES."""
    cfg, month = dict(TRACK_RECORD_CONFIG), pd.Period(month, freq="M")
    for since, change in LIVE_RULE_CHANGES:
        if month >= since:
            cfg |= change
    return cfg


def newest_rules_from() -> pd.Period:
    """The book month the newest live rules begin with."""
    return LIVE_RULE_CHANGES[-1][0]


def newest_live_config() -> dict[str, Any]:
    """The live rules as last decided, begun or not: what the Backtest page opens on."""
    return live_config(newest_rules_from())


def live_config_at(signal) -> dict[str, Any]:
    """live_config for the book struck at the `signal` close, and for each day it is held until the next signal: a day before
    30 Dec 2026 is judged by the old rule, that day and every one after it by the new."""
    return live_config(LATER_FROM if pd.Timestamp(signal).normalize() >= pd.Timestamp(LATER_SIGNAL) else LATER_FROM - 1)


# The Recommendation, recorded forward beside the live system and never traded
# (owner, 12 Oct 2026, TODO 6 and 9; docs/archive/REGIME_SETTINGS_2026-10-12.md): the
# live record's setup with 30 holdings, keep while in the top 90 and a 200-day
# EMA. On the Nifty 750, from the book signalled at the 30 Oct 2026 close.
# Reviewed after 12 months: turnover about half the live record's, max drawdown
# no worse, return not clearly behind. The live record is not changed by it.
SHADOW_CONFIG: dict[str, Any] = {**TRACK_RECORD_CONFIG, "top_n": 30, "buffer_n": 90,
                                 "ema_period": 200}
SHADOW_INCEPTION = pd.Period("2026-11", freq="M")
SHADOW_LEDGER_PATH = LEDGER_PATH.with_name("track_record_shadow.json")
SHADOW_NAME = "Recommendation (shadow)"


# ── Every shadow record, in one table ───────────────────────────────────────
#
# Two more beside the Recommendation (owner, 19 Nov 2026: "Both, separately"),
# from the leads of the risk-overlay study of 19 Nov 2026 (TODO S144). Neither
# passed that study's fixed bar; they are recorded forward so they are judged
# on months nobody could tune them on. Each on the Nifty 750 like the live
# record, from the book signalled at the 30 Nov 2026 close, reviewed after 12
# months. None is traded and none changes a live record.
#
# breadth_rule (threshold, low_exposure): the engine's month is frozen as it
# is ("strategy", so ledger parity stays the engine's), and beside it the
# overlay -- invested `low_exposure` instead of 100% for a month whose signal
# close had at most `threshold` of the point-in-time Nifty 500 above its
# 200-day simple average (200D SMA, `breadth_on`; the Market page's breadth
# is the 200D EMA); the rest earns SHADOW_CASH_YIELD; a change of exposure pays
# SHADOW_SWITCH_COST on the share moved. As in the study (scratchpad
# overlays.apply): the mix is kept daily at that exposure.
SHADOW_CASH_YIELD = RISK_FREE_RATE   # the site's one 6.5% a year (S264 C05-015)
SHADOW_SWITCH_COST = 0.003
BREADTH_INDEX = "nifty_500"
BREADTH_DMA = 200
BREADTH_MIN_NAMES = 100


class Shadow:
    """One shadow record: its name, settings, start, ledger and optional overlay."""

    def __init__(self, key: str, name: str, note: str, config: dict[str, Any],
                 inception: pd.Period, ledger_path: Path,
                 breadth_rule: tuple[float, float] | None = None):
        self.key, self.name, self.note = key, name, note
        self.config, self.inception, self.ledger_path = config, inception, ledger_path
        self.breadth_rule = breadth_rule


LONG_HEAVY_WEIGHTS = [0.0, 0.10, 0.20, 0.30, 0.40]
# Said of each shadow that differs from the live book in one buying or scoring rule: from January 2027 it differs in the
# selling rule too, so its lead over the live book is not that one rule's.
OLD_EXIT_NOTE = "sells by the live rule to December 2026 (50D EMA, top 40)"
SHADOWS: dict[str, Shadow] = {
    "recommendation": Shadow(
        "recommendation", SHADOW_NAME, "30 holdings · keep while in the top 90 · 200D EMA",
        SHADOW_CONFIG, SHADOW_INCEPTION, SHADOW_LEDGER_PATH),
    "high90": Shadow(
        "high90", "Near-high 90% (shadow)",
        "buy only within 10% of the 52-week high (live: 20%) · " + OLD_EXIT_NOTE,
        {**TRACK_RECORD_CONFIG, "high_pct": 0.90},
        pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_high90.json")),
    "breadth_long": Shadow(
        "breadth_long", "Breadth + long lookback (shadow)",
        "within 10% of the high · lookback weights 0/10/20/30/40 · 50% invested when "
        "60% or fewer of the Nifty 500 are above their 200D SMA · " + OLD_EXIT_NOTE,
        {**TRACK_RECORD_CONFIG, "high_pct": 0.90, "config_weights": LONG_HEAVY_WEIGHTS},
        pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_breadth_long.json"),
        breadth_rule=(0.60, 0.50)),
    # Owner, 20 Nov 2026 ("Record skip 5 as a shadow book"; TODO S160,
    # docs/archive/MOMENTUM_ABC_2026-11-20.md): the live configuration with the
    # composite read 5 sessions before the signal (run_backtest `score_skip`);
    # gates, membership and the fill stay on the signal date. In the engine
    # from 2010 it passed the study's bar by a hair (23.3% a year vs 19.3%,
    # Sharpe +0.103 in 2018-26 against +0.10), on the same history it was
    # picked on, so it is judged forward. From the December 2026 book.
    "skip5": Shadow(
        "skip5", "Skip 5 days (shadow)",
        "score read 5 sessions before the signal; gates and fills on the signal day · " + OLD_EXIT_NOTE,
        {**TRACK_RECORD_CONFIG, "score_skip": 5},
        pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_skip5.json")),
    # Owner, 28 Nov 2026 ("Both (a) and (b) as separate shadows"; TODO S243,
    # docs/archive/INDICATOR_SEARCH_2026-11-28.md round 3): the live buying rules
    # with looser keep rules -- a holding is sold only below its 200-day EMA (live
    # then: 50) or once it falls out of the top 90 (live then: 40). The live rule itself from January 2027. Month-end sales were about
    # neutral in the book's history; from 2010 in the engine +5.6 pts a year in both
    # halves, turnover about half, on the same history it was found on. The second
    # adds skip 5. From the December 2026 book.
    "loose_exit": Shadow(
        "loose_exit", "Loose exits (shadow)",
        "buying unchanged; a holding is sold below its 200D EMA or out of the top 90: the live rule from January 2027, "
        "recorded here a month earlier (live in December 2026: 50D, top 40)",
        {**TRACK_RECORD_CONFIG, "exit_ema_period": 200, "buffer_n": 90},
        pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_loose_exit.json")),
    "loose_exit_skip5": Shadow(
        "loose_exit_skip5", "Loose exits + skip 5 days (shadow)",
        "loose exits as above, and the score read 5 sessions before the signal",
        {**TRACK_RECORD_CONFIG, "exit_ema_period": 200, "buffer_n": 90, "score_skip": 5},
        pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_loose_exit_skip5.json")),
    # Owner, 9 Dec 2026 ("A"; TODO S292): candidates B and E of the 7 Dec rule-set search
    # (scripts/research/strategy_search.py, 402 of 1,296 rule sets on the Nifty 500 2010-26, PBO 18.8%),
    # recorded forward beside the Recommendation (D). Each was ahead of the record after tax (record 15.6%
    # a year; B 20.3%, E 21.6%) on the same history it was picked from, so expect a smaller lead live.
    # Labels: B "mid|25|3x|EMA200|20%|monthly", E "long|20|3x|EMA200|30%|drift"; strategy_search.kwargs
    # turns each into these settings (tests/test_shadow_books.py checks it). On the Nifty 750 like every
    # shadow, from the January 2027 book. None is traded and none changes a live record.
    "mid25": Shadow(
        "mid25", "Mid lookback, 25 names (shadow)",
        "25 holdings · lookback weights 0/25/50/25/0 · keep while in the top 75 · 200D EMA · "
        "every holding back to its target each month",
        {**TRACK_RECORD_CONFIG, "config_weights": [0.0, 0.25, 0.50, 0.25, 0.0], "top_n": 25, "buffer_n": 75,
         "ema_period": 200,
         # "monthly" in the search: every holding back to its target at each rebalance, no drift.
         "hold_cap": None, "hold_cap_from": None, "buy_size": None, "weight_reset_months": None},
        pd.Period("2027-01", freq="M"), LEDGER_PATH.with_name("track_record_shadow_mid25.json")),
    "long20": Shadow(
        "long20", "Long lookback, 20 names (shadow)",
        "20 holdings · lookback weights 0/0/30/30/40 · keep while in the top 60 · 200D EMA · "
        "buy only within 30% of the 52-week high (live: 20%)",
        {**TRACK_RECORD_CONFIG, "config_weights": [0.0, 0.0, 0.30, 0.30, 0.40], "buffer_n": 60,
         "ema_period": 200, "high_pct": 0.70},
        pd.Period("2027-01", freq="M"), LEDGER_PATH.with_name("track_record_shadow_long20.json")),
    # User, 24 and 25 Dec 2026 ("Have it from Jan 01 onwards"; "best mix (removing nifty 100)"; TODO S329): the live
    # score read 5 sessions early, selling later, and no new buy among the Nifty 100's stocks: "loose_exit_skip5" with
    # that one rule more, so the two records side by side measure it. The rule of 24 Dec scored 3, 6 and 9 months and
    # left out the most traded 20%; the user took both back on 25 Dec, after the figures, and asked for the version
    # that earned most ("Use best of all, in practice book to maximize return"). Fixed that day, before
    # the 30 Dec signal of its first month, and not changed after it (docs/BACKTEST_RECORD.md, section 4: the figures,
    # on the history it was found on). The Screener's "Best mix" pill lists what these rules would buy
    # (src/engine/best_mix.py). From the January 2027 book.
    "best_mix": Shadow(
        "best_mix", "Best mix (shadow)",
        "the live score read 5 sessions before the signal · nothing bought from the Nifty 100 · a holding is sold below "
        "its 200D EMA or out of the top 90",
        {**TRACK_RECORD_CONFIG, "exit_ema_period": 200, "buffer_n": 90, "score_skip": 5, "no_buy_index": "nifty_100"},
        pd.Period("2027-01", freq="M"), LEDGER_PATH.with_name("track_record_shadow_best_mix.json")),
}


def breadth_on(closes: pd.DataFrame, membership: dict[str, Any] | None, on: Any,
               n: int = BREADTH_DMA, min_names: int = BREADTH_MIN_NAMES) -> float | None:
    """Share of `membership`'s members on `on` closing above their n-day average.

    None when fewer than `min_names` members have both a close and an average
    (the study's rule). Closes are carried over at most 5 sessions.
    """
    from src.engine.membership import members_on

    if membership is None or closes is None or closes.empty:
        return None
    px = closes.astype("float64").sort_index().ffill(limit=5)
    on = pd.Timestamp(on)
    px = px.loc[:on]
    if len(px) < n:
        return None
    day = px.index[-1]
    members = [c for c in (members_on(membership, day) or []) if c in px.columns]
    if not members:
        return None
    ma = px[members].iloc[-n:].mean()
    last = px[members].iloc[-1]
    has = ma.notna() & last.notna() & (px[members].iloc[-n:].notna().sum() >= n)
    if int(has.sum()) < min_names:
        return None
    return float((last[has] > ma[has]).mean())


def overlay_month(curve: pd.Series, period: pd.Period, exposure: float,
                  prev_exposure: float, cash_yield: float = SHADOW_CASH_YIELD,
                  switch_cost: float = SHADOW_SWITCH_COST) -> float | None:
    """The month's return at `exposure` (rest in cash), kept daily, less the switch cost."""
    curve = curve.dropna().sort_index()
    if curve.empty:
        return None
    curve.index = pd.DatetimeIndex(curve.index)
    month = curve[curve.index.to_period("M") == period]
    before = curve[curve.index.to_period("M") < period]
    if month.empty:
        return None
    # From the previous month's last close; a curve's first month from its base
    # point, as calendar_month_returns measures the engine's own month.
    path = pd.concat([before.iloc[-1:], month]) if not before.empty else month
    daily = path.pct_change().dropna()
    cash_d = (1 + cash_yield) ** (1 / SESSIONS_PER_YEAR) - 1
    growth = float(np.prod(1 + exposure * daily.to_numpy() + (1 - exposure) * cash_d))
    return growth * (1 - abs(exposure - prev_exposure) * switch_cost) - 1


# ── Ledger I/O ───────────────────────────────────────────────────────────────

def ledger_inception(ledger: dict[str, Any] | None) -> pd.Period:
    """The first month this ledger may hold: its own, else the 750's INCEPTION.

    Nano Cap and Combined keep their own ledgers from October 2026 (owner,
    2026-09-27); reading the start from the ledger keeps one set of functions
    for all three records.
    """
    raw = (ledger or {}).get("inception")
    return pd.Period(raw, freq="M") if raw else INCEPTION


def awaiting_freeze(ledger: dict[str, Any] | None, live_meta: dict[str, Any] | None) -> dict[str, dict]:
    """Closed months the ledger does not hold yet, read off the record's daily curve (S286).

    A month closes at its last session and is frozen once the next month's first session is on
    file (`monthly_track_record.yml`). In between, the record's re-run has it in its curve
    (`live_meta["curve_months"]`, the freeze's own `calendar_month_returns`), so pages chain it
    instead of dropping it (owner, 6 Dec 2026: "A: Read off curve"). Only months after the
    last frozen one, from inception, before the month in progress, and without a gap.
    """
    meta = live_meta or {}
    got = meta.get("curve_months") or {}
    if not got or not ledger:
        return {}
    frozen = [pd.Period(k, freq="M") for k in (ledger.get("months") or {})]
    nxt = max(frozen) + 1 if frozen else ledger_inception(ledger)
    live = pd.Period(meta["mtd_period"], freq="M") if meta.get("mtd_period") else None
    out: dict[str, dict] = {}
    while str(nxt) in got and (live is None or nxt < live):
        entry = got[str(nxt)] or {}
        if entry.get("strategy") is None or not np.isfinite(float(entry["strategy"])):
            break
        # Rounded as finalize_months stores them, so the freeze changes nothing on the same prices.
        b = entry.get("benchmark")
        out[str(nxt)] = {"strategy": round(float(entry["strategy"]), 6),
                         "benchmark": round(float(b), 6) if b is not None and np.isfinite(float(b)) else None}
        nxt += 1
    return out


def empty_ledger(inception: pd.Period = INCEPTION) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "inception": str(inception),
        "benchmark": BENCHMARK_SYMBOL,
        "months": {},
    }


_NOT_YET_LOGGED: set[str] = set()
# Its own set: a ledger that logged "no frozen month yet" in its first month must still
# warn once it is overdue (S194 F6).
_MISSING_WARNED: set[str] = set()


def _current_month() -> pd.Period:
    """Current UTC calendar month used only to classify missing ledgers."""
    # The UTC wall clock, made naive first: to_period on an aware timestamp warns
    # that it drops the timezone (log, 7 Oct 2026); the month is the same.
    return pd.Timestamp.now(tz="UTC").tz_localize(None).to_period("M")


def load_ledger(path: Path | str = LEDGER_PATH,
                inception: pd.Period | None = None) -> dict[str, Any]:
    """Read the ledger, or an empty one. A corrupt file is never silently reset.

    Returning a fresh ledger on a JSON error would let one bad write erase the
    entire history on the next successful run, which is the one failure mode
    this file exists to prevent.
    """
    p = Path(path)
    if not p.exists():
        expected_start = pd.Period(inception, freq="M") if inception is not None else None
        # No ledger is expected until the first month has closed and been frozen
        # (1st - 5th of the next month): Nano Cap and Combined started in Oct 2026
        # and warned every day of October.
        if expected_start is not None and _current_month() <= expected_start:
            # Once per file per process: every Streamlit rerun reads the
            # ledgers, and the same line repeated on each click (log, 20 Nov
            # 2026) said nothing new.
            if str(p) not in _NOT_YET_LOGGED:
                _NOT_YET_LOGGED.add(str(p))
                logger.info(
                    "Track-record ledger %s has no frozen month yet; first month is %s.",
                    p,
                    expected_start,
                )
        elif str(p) not in _MISSING_WARNED:
            # Once per file per process too: every rerun reads every system's ledger, and a
            # system whose first month is not frozen yet (Nifty 1000 in December 2026 if
            # November is refused) would log this on each click (S194 F6).
            _MISSING_WARNED.add(str(p))
            logger.warning("No track-record ledger at %s; reporting an empty record.", p)
        return empty_ledger(expected_start or INCEPTION)
    with p.open("r", encoding="utf-8") as fh:
        ledger = json.load(fh)
    if not isinstance(ledger, dict) or "months" not in ledger:
        raise ValueError(f"{p} is not a track-record ledger")
    return ledger


def save_ledger(ledger: dict[str, Any], path: Path | str = LEDGER_PATH) -> None:
    """Write the ledger whole or not at all, months in order.

    The file is written beside the target and then moved over it, so a failure
    mid-write (a value json cannot write, a kill, a full disk) leaves the frozen
    record as it was, not truncated (S264 C05-049).
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = dict(ledger)
    payload["months"] = dict(sorted(payload.get("months", {}).items()))
    tmp = p.with_name(p.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, sort_keys=False)
            fh.write("\n")
        os.replace(tmp, p)
    finally:
        tmp.unlink(missing_ok=True)


def run_backtest_kwargs(cfg: dict[str, Any]) -> dict[str, Any]:
    """The run_backtest arguments a record config supplies, in one place.

    The live replay (engine/model_record.py) and the monthly freeze
    (scripts/update_track_record.py) each spelled these fourteen arguments out,
    so a new setting had to be added twice and a month frozen by the script
    could silently be replayed by the app under different rules. Everything
    else those two pass -- the prices, the benchmark, the membership, the
    sector map, the stateful history -- is per-caller and stays at the call
    site.
    """
    return {
        "top_n": cfg["top_n"],
        "rebal_freq": cfg["rebal_freq"],
        "ema_period": cfg["ema_period"],
        "high_pct": cfg["high_pct"],
        "weight_method": cfg["weight_method"],
        "config_weights": cfg["config_weights"],
        "cost_bps": cfg["cost_bps"],
        "buffer_n": cfg["buffer_n"],
        "members_only_scoring_from": cfg.get("members_only_scoring_from"),
        "ema_warmup_from": cfg.get("ema_warmup_from"),
        "high_rule_from": cfg.get("high_rule_from"),
        "window_rule_from": cfg.get("window_rule_from"),
        "gap_returns_from": cfg.get("gap_returns_from", GAP_RETURNS_FROM),
        # A config without the key (a shadow typed out, an old bundle's) runs on the engine's own default.
        "fill_rule_from": cfg.get("fill_rule_from", rebalance_calendar.LAST_SESSION_FILL_FROM),
        "hold_cap": cfg.get("hold_cap"),
        "hold_cap_from": cfg.get("hold_cap_from"),
        "buy_size": cfg.get("buy_size"),
        "weight_reset_months": tuple(cfg.get("weight_reset_months") or ()) or None,
        "stock_cap": cfg["stock_cap"],
        "sector_cap": cfg["sector_cap"],
        # Research option, set only by a shadow book (SHADOWS["skip5"]). It is
        # not in TRACK_RECORD_CONFIG, so no live month's fingerprint changes.
        "score_skip": int(cfg.get("score_skip", 0)),
        # The keep rule's own EMA and place, and the signal they start at: RECORD_CONFIG's from 30 Dec 2026. A shadow
        # book (SHADOWS["loose_exit"]) sets the EMA with no date, and its place is its `buffer_n`. None = the buy
        # rule's EMA and `buffer_n`. Not in TRACK_RECORD_CONFIG.
        "exit_ema_period": cfg.get("exit_ema_period"),
        "exit_buffer_n": cfg.get("exit_buffer_n"),
        "exit_rule_from": cfg.get("exit_rule_from"),
        # An index whose stocks are not bought, set only by a shadow book (SHADOWS["best_mix"]); None = no such
        # rule, as in every live record. Not in TRACK_RECORD_CONFIG. That index's dated list (`_no_buy_list`) is
        # per-caller, as the membership is.
        "no_buy_index": cfg.get("no_buy_index"),
    }


def config_fingerprint(**params: Any) -> str:
    """Short stable hash of the strategy configuration behind a month's return.

    Two months produced by different settings are not the same series. Storing
    the fingerprint makes that visible instead of leaving a step change in the
    numbers unexplained.
    """
    blob = json.dumps(params, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:12]


# Rules that start on a date: signals on or after it are struck under them. A month governed by an earlier signal was
# not struck under them, so they are left out of that month's fingerprint.
FORWARD_DATED_KEYS = ("members_only_scoring_from", "hold_cap_from", "ema_warmup_from", "high_rule_from",
                      "window_rule_from", "gap_returns_from", "exit_rule_from")
# Settings that exist only with a forward-dated rule: left out with it.
FORWARD_DATED_COMPANIONS = {"hold_cap_from": ("hold_cap", "buy_size", "weight_reset_months"),
                            "exit_rule_from": ("exit_ema_period", "exit_buffer_n")}
# Rules that start with a book month ("2027-01": the January 2027 book and every one after it): the fill rule,
# as run_backtest takes it, nano's NSE sector cap, which model_record.record_cap reads, and the purchases that wait
# for a sale (buy_after_sale.for_run). Left out of the fingerprint of every month before that one.
BOOK_MONTH_KEYS = ("fill_rule_from", "nse_sector_cap_from", "buy_after_sale_from")


def config_for_month(cfg: dict[str, Any], period) -> dict[str, Any]:
    """The configuration that governed one calendar month.

    A month is governed by the book signalled in the month before: on its last session up to the
    December 2026 book, on its second-last from the January 2027 book (S245). So a rule dated D
    (FORWARD_DATED_KEYS) governs the months that start after D, and a rule keyed by book
    month M (BOOK_MONTH_KEYS) governs M and the months after it."""
    month = pd.Period(period, freq="M")
    start = month.start_time.normalize()
    later = [k for k in FORWARD_DATED_KEYS if cfg.get(k) and start <= pd.Timestamp(cfg[k]).normalize()]
    later += [k for k in BOOK_MONTH_KEYS if cfg.get(k) and month < pd.Period(cfg[k], freq="M")]
    drop = set(later) | {c for k in later for c in FORWARD_DATED_COMPANIONS.get(k, ())}
    return {k: v for k, v in cfg.items() if k not in drop}


def config_fingerprint_for_month(cfg: dict[str, Any], period) -> str:
    return config_fingerprint(**config_for_month(cfg, period))


# ── Deriving calendar-month returns ──────────────────────────────────────────

def calendar_month_returns(curve: pd.Series, *, base: bool = True) -> pd.Series:
    """Month-over-month returns of an equity curve, indexed by calendar month, as fractions.

    The backtest's own period table runs fill-to-fill (03 Aug -> 31 Aug), which
    is right for attributing a rebalance and wrong for a column headed AUG. A
    track record wants the calendar month, so take month-end closes off the
    curve. The first month is measured from the curve's base point -- the value
    it is indexed at, before any P&L -- so no partial period is dropped.

    `base=False` leaves that first month out, for a price series whose first
    close is only where the file starts, not a base (the Dashboard's market
    months, S264 C04-037).
    """
    s = pd.Series(curve).dropna()
    if s.empty:
        return pd.Series(dtype=float)
    s.index = pd.DatetimeIndex(s.index)
    month_last = s.resample("ME").last().dropna()
    if month_last.empty:
        return pd.Series(dtype=float)
    prev = month_last.shift(1)
    prev.iloc[0] = s.iloc[0] if base else np.nan
    rets = (month_last / prev.replace(0, np.nan)) - 1.0
    rets.index = month_last.index.to_period("M")
    return rets.dropna()


def ledger_from_curves(strategy_curve: pd.Series, benchmark_curve: pd.Series | None = None) -> dict[str, Any]:
    """A ledger-shaped dict of calendar-month returns, built from two equity curves.

    A backtest has no ledger, only curves; this gives it the ledger's shape.
    Alpha is the month's
    strategy return minus its benchmark return, as in the ledger. The ledger's
    inception is the first month of the curve, so the grid starts there and not
    at the record's own inception.
    """
    s = calendar_month_returns(strategy_curve)
    b = (calendar_month_returns(benchmark_curve)
         if benchmark_curve is not None and len(benchmark_curve) else pd.Series(dtype=float))
    months: dict[str, dict[str, float]] = {}
    for period, value in s.items():
        entry = {"strategy": float(value)}
        if period in b.index:
            entry["benchmark"] = float(b.loc[period])
            entry["alpha"] = float(value) - float(b.loc[period])
        months[str(period)] = entry
    return {"inception": str(s.index.min()) if len(s) else None, "months": months}


def compound(returns: Iterable[float]) -> float | None:
    """Chain-link a run of monthly returns. None when there is nothing to chain, or when a month in the
    run is missing (None or NaN): a run with a hole has no figure, rather than the compounded return of
    the months either side of it (S264 C05-035). A caller that means "to date" passes only the months
    that have happened."""
    vals = list(returns)
    if not vals or any(r is None or not np.isfinite(r) for r in vals):
        return None
    return float(np.prod([1.0 + float(v) for v in vals]) - 1.0)


# ── Append-only finalisation ─────────────────────────────────────────────────

def finalize_months(
    ledger: dict[str, Any],
    strategy_curve: pd.Series,
    benchmark_curve: pd.Series,
    fingerprint: Any,
    as_of: pd.Timestamp,
    data_as_of: pd.Timestamp | None = None,
    pit_from: str | None = None,
    force: bool = False,
    until: pd.Period | None = None,
    recorded_from: pd.Period | None = None,
) -> tuple[dict[str, Any], list[str], list[str]]:
    """Write newly CLOSED months into the ledger. Never rewrite a stored one.

    `recorded_from`: the first month a system was live (systems.recorded_from; the Nifty 500's is January 2027, S446). An
    earlier month is worked out, also when it is the one that has just closed.

    `until`: the last month a retired system's record holds (systems.last_month; Combined's is December 2026,
    S198 (e)); no later month is written.

    Returns (ledger, added, skipped). `skipped` names months that were eligible
    but already recorded -- the normal case on a re-run, and the whole point:
    running this twice must not change a single stored number.

    `force` exists for a deliberate rebuild and is never used by the scheduled
    updater. It rewrites history, which is exactly what everything else here is
    built to prevent, so it is opt-in and loud.
    """
    strat = calendar_month_returns(strategy_curve)
    bench = calendar_month_returns(benchmark_curve)

    current_month = pd.Period(pd.Timestamp(as_of), freq="M")
    start = ledger_inception(ledger)
    months = dict(ledger.get("months", {}))
    added: list[str] = []
    skipped: list[str] = []

    for period in strat.index:
        if period < start:
            continue  # pre-inception is not this strategy's record
        if period >= current_month:
            continue  # the month in progress is not closed; MTD covers it
        if until is not None and period > until:
            continue  # the system was retired before this month
        key = str(period)
        if key in months and not force:
            skipped.append(key)
            continue

        s_ret = float(strat.loc[period])
        b_ret = float(bench.loc[period]) if period in bench.index else None
        # How this month came to be recorded, which is not a detail. A month
        # frozen the moment it closed was struck from the data as it stood then.
        # A month RECONSTRUCTED later is computed from today's universe file and
        # today's prices, so it carries the backtest's own biases -- today's
        # index constituents applied to a month before some of them joined it.
        # Both are frozen once written; they are not equally strong evidence,
        # and the record should say which is which rather than leave it to be
        # inferred from a finalisation date.
        # A forced rewrite is a reconstruction by definition, whatever the month:
        # nothing it writes was frozen as that month closed.
        live = recorded_from is None or period >= recorded_from
        origin = "recorded" if (period == current_month - 1 and live and not force) else "backfill"
        # Which universe the month was scored against. A month whose rebalances
        # knew the real index membership is survivorship-free; one scored
        # against today's constituent list is not, and the difference is worth
        # more than the return itself when judging the record.
        #
        # `pit_from` is the first SIGNAL date with membership behind it. A
        # signal on 27 Feb governs March, so a month qualifies when its first
        # day falls on or after that signal.
        universe = "current"
        if pit_from:
            if pd.Timestamp(pit_from).date() <= period.start_time.date():
                universe = "point_in_time"
        months[key] = {
            "strategy": round(s_ret, 6),
            "benchmark": round(b_ret, 6) if b_ret is not None else None,
            "alpha": round(s_ret - b_ret, 6) if b_ret is not None else None,
            "origin": origin,
            "universe": universe,
            "finalized_on": datetime.now(UTC).strftime("%Y-%m-%d"),
            "config": fingerprint(period) if callable(fingerprint) else fingerprint,
            "data_as_of": (
                pd.Timestamp(data_as_of).strftime("%Y-%m-%d")
                if data_as_of is not None
                else None
            ),
        }
        added.append(key)

    out = dict(ledger)
    out["months"] = months
    out.setdefault("schema_version", SCHEMA_VERSION)
    out.setdefault("inception", str(start))
    return out, added, skipped


def drift_report(
    ledger: dict[str, Any], strategy_curve: pd.Series
) -> list[dict[str, Any]]:
    """Where a recompute now disagrees with what was frozen. Stored always wins.

    Not an error: prices get revised, universes change. It is a diagnostic --
    a large drift means the recomputed backtest and the record have parted
    company, which is worth knowing even though the record does not move.
    """
    # The parity audit's tolerance, one definition (S264 C05-026); imported here because that module
    # imports this one.
    from src.engine.parity_audit import DEFAULT_TOLERANCE

    recomputed = calendar_month_returns(strategy_curve)
    out: list[dict[str, Any]] = []
    for key, entry in sorted(ledger.get("months", {}).items()):
        period = pd.Period(key, freq="M")
        if period not in recomputed.index:
            continue
        now = float(recomputed.loc[period])
        was = entry.get("strategy")
        if was is None:
            continue
        if abs(now - float(was)) > DEFAULT_TOLERANCE:
            out.append(
                {"month": key, "stored": float(was), "recomputed": now,
                 "drift": now - float(was)}
            )
    return out


# ── Presentation ─────────────────────────────────────────────────────────────

def _series_from(ledger: dict[str, Any], field: str) -> pd.Series:
    rows = {}
    for key, entry in ledger.get("months", {}).items():
        val = entry.get(field)
        if val is not None:
            rows[pd.Period(key, freq="M")] = float(val)
    if not rows:
        return pd.Series(dtype=float)
    return pd.Series(rows).sort_index()


def _elapsed_fraction(period: pd.Period, as_of: Any | None) -> float:
    """How much of `period` has actually happened, as a fraction of the month.

    Three days into September is 0.1 of a month, not 1.0. Annualising as though
    a whole month had passed divides the return by more time than has elapsed.
    """
    if as_of is None:
        return 1.0
    stamp = pd.Timestamp(as_of).normalize()
    start = period.start_time.normalize()
    end = period.end_time.normalize()
    if stamp >= end:
        return 1.0
    if stamp < start:
        return 0.0
    total = (end - start).days + 1
    return float(((stamp - start).days + 1) / total)


def summary_stats(
    ledger: dict[str, Any], mtd: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Headline figures. Pass `mtd` to include the running month.

    The month in progress is real money. Excluding it from the headline while
    the grid below compounds it into CY produced two different answers to the
    same question -- "+38.7% since inception" beside "CY +37.2%" for what is,
    in the first year, exactly the same period. Whichever convention is chosen,
    it has to be the same one everywhere.

    `mtd` is {"period", "strategy", "benchmark", "as_of"}. It is NOT read from
    the ledger, because it is never stored there: it moves every session.

    For annualisation the running month counts as the FRACTION of it elapsed,
    not as a whole month. Treating three days as a full month would divide the
    return by more time than has actually passed and understate the annualised
    figure. Under a year of elapsed time there is no annualised figure (None):
    GIPS does not annualise a record shorter than a year, and one month of +8.2%
    read as about +157% "a year" (S264 C05-002).

    `positive_months` is a count; `win_rate` and `beat_rate` are shares
    (metrics.hit_rate) of the calendar months both sides have, the running month
    included when `mtd` is passed; `rate_basis` says which (S264 C05-003). The
    backtest's rates of the same names are shares of fill-to-fill periods.
    """
    strat = _series_from(ledger, "strategy")
    bench = _series_from(ledger, "benchmark")

    frozen_months = len(strat)
    partial = 0.0
    mtd_period = None
    if mtd:
        mtd_period = mtd.get("period")
        s_mtd, b_mtd = mtd.get("strategy"), mtd.get("benchmark")
        if mtd_period is not None and s_mtd is not None:
            strat.loc[mtd_period] = float(s_mtd)
            strat = strat.sort_index()
            partial = _elapsed_fraction(mtd_period, mtd.get("as_of"))
        if mtd_period is not None and b_mtd is not None:
            bench.loc[mtd_period] = float(b_mtd)
            bench = bench.sort_index()

    if strat.empty:
        return {"months": 0, "frozen_months": 0, "includes_mtd": False}

    # Over every calendar month from the first to the last: a month the ledger lacks, on either side, is no
    # total rather than the months either side of it compounded (S264 C05-035).
    span = pd.period_range(strat.index.min(), strat.index.max(), freq="M")
    total_s = compound(strat.reindex(span).values)
    total_b = compound(bench.reindex(span).values) if not bench.empty else None
    n = frozen_months + partial
    ann_s = (1 + total_s) ** (12.0 / n) - 1 if total_s is not None and n >= 12 else None
    ann_b = (1 + total_b) ** (12.0 / n) - 1 if total_b is not None and n >= 12 else None

    # From the starting capital, as Portfolio counts it: a first month's loss is a drawdown too (S259 item 6;
    # Nano Cap's Oct -5.72% then Nov -1.86% read -1.86% without the start, -7.47% with it).
    equity = pd.concat([pd.Series([1.0]), (1 + strat).cumprod().reset_index(drop=True)], ignore_index=True)
    max_dd = max_drawdown(equity) if n else 0.0
    beat = hit_rate(strat, bench) if not bench.empty else None
    entries = list(ledger.get("months", {}).values())
    origins = [e.get("origin", "backfill") for e in entries]
    universes = [e.get("universe", "current") for e in entries]
    return {
        "months": len(strat),
        "frozen_months": frozen_months,
        "includes_mtd": partial > 0,
        "mtd_period": str(mtd_period) if mtd_period is not None else None,
        "elapsed_months": n,
        "backfilled": sum(1 for o in origins if o == "backfill"),
        "recorded": sum(1 for o in origins if o == "recorded"),
        "point_in_time": sum(1 for u in universes if u == "point_in_time"),
        "current_universe": sum(1 for u in universes if u != "point_in_time"),
        "first": str(strat.index.min()),
        "last": str(strat.index.max()),
        "total_return": total_s,
        "bench_return": total_b,
        "alpha": (total_s - total_b) if (total_s is not None and total_b is not None) else None,
        "ann_return": ann_s,
        "ann_bench": ann_b,
        "max_drawdown": max_dd,
        "best_month": float(strat.max()),
        "worst_month": float(strat.min()),
        "positive_months": int((strat > 0).sum()),
        "win_rate": hit_rate(strat),
        "beat_rate": beat,
        "rate_basis": "calendar months" + (", the month in progress included" if partial > 0 else ""),
        "configs": sorted(
            {e.get("config") for e in ledger.get("months", {}).values() if e.get("config")}
        ),
    }


def months_to_cover(as_of: pd.Timestamp, inception: pd.Period = INCEPTION) -> int:
    """How many completed months a backtest must report to reach inception.

    The backtest window is counted back from the month in progress, so covering
    January from September means asking for the eight completed months Jan-Aug.
    """
    current = pd.Period(pd.Timestamp(as_of), freq="M")
    return max(int((current - inception).n), 0)
