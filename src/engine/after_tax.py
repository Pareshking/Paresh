"""After tax, sold at the end: the share-lot replay of a backtest (S111, S124; S264 C10-018).

The Backtest page's stored after-tax figure (scripts/build_backtest_reference.py, weekly)
and the research scripts under scripts/research/ all read this one module, so the rates
and the rule they print are the ones the replay used.

The backtester runs the rule; a share-lot replay of every rebalance it strikes then
estimates Indian capital-gains tax for an investor with no other gains:
  short term (held 12 months or less) 20% + 4% cess = 20.8%; long term 12.5% + 4% = 13%
  above Rs 1.25 lakh a year; short-term losses offset either, long-term losses only
  long term; unused losses carry forward; tax paid at the first rebalance after 31 March.
Simplifications, said plainly: today's rates for every year (they were lower before
July 2024: 15% / 10% above Rs 1 lakh); no dividends; no surcharge; the account starts at
Rs 1 crore. The replay without tax is checked against the backtest's own return.

Offline only: `run` swaps two of the backtester's module functions for the length of one
run, so it must never be called from the app's server.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping

import numpy as np
import pandas as pd

from src.core.config import CRORE, DAYS_PER_YEAR
from src.engine import index_universe as iu
from src.engine import metrics
from src.engine.track_record import TRACK_RECORD_CONFIG

CAPITAL = 1.0 * CRORE           # Rs 1 crore
ST_RATE = 0.208                 # short term: 20% + 4% cess
LT_RATE = 0.13                  # long term: 12.5% + 4% cess
LT_EXEMPT = 125_000.0           # long-term gains free each year, Rs 1.25 lakh
LONG_TERM_MONTHS = 12          # held MORE than 12 months is long term (a calendar rule, not 365 days)
RATES = (f"STCG {ST_RATE:.1%}, LTCG {LT_RATE:.0%} above Rs {LT_EXEMPT / 1e5:g} lakh, "
         "today's rates for every year")

# The record's rebalancing rule (six-monthly reset, the hold cap, fixed buys), from the
# record's own config so the replay cannot drift from it. The cap applies throughout,
# as on the Backtest page.
LIVE_RULE = {"hold_cap": TRACK_RECORD_CONFIG["hold_cap"], "hold_cap_from": None,
             "buy_size": TRACK_RECORD_CONFIG["buy_size"],
             "weight_reset_months": tuple(TRACK_RECORD_CONFIG["weight_reset_months"])}


def one_way_cost(cost_bps: float) -> float:
    """The backtester charges `cost_bps` a round trip on one-way turnover (sum|dw|/2)."""
    return float(cost_bps) / 1e4 / 2


def fy(d: pd.Timestamp) -> int:
    """The Indian financial year a day falls in, by its starting year (Apr-Mar)."""
    return d.year if d.month >= 4 else d.year - 1


def long_term(sold: pd.Timestamp, bought: pd.Timestamp) -> bool:
    """Held more than 12 months: sold after the same calendar date a year on.

    It was `(sold - bought).days > 365`, which over a 29 February called a lot bought on 31 Mar 2023
    and sold on 31 Mar 2024 (366 days, exactly 12 months) long term (S264 C14-010).
    """
    return pd.Timestamp(sold) > pd.Timestamp(bought) + pd.DateOffset(months=LONG_TERM_MONTHS)


def cagr(v0: float, v1: float, years: float) -> float:
    """A year, compounded, in per cent: `metrics.cagr` of the value from `v0` to `v1` (S264 C05-005)."""
    return metrics.cagr(v1 / v0 - 1, years) * 100


class Replay:
    """Shares and lots through every rebalance the backtest strikes."""

    def __init__(self, start: pd.Timestamp, taxed: bool,
                 cost: float = one_way_cost(TRACK_RECORD_CONFIG["cost_bps"])):
        self.start, self.taxed, self.cost = start, taxed, cost
        self.lots: dict[str, list[list]] = {}
        self.cash = 0.0
        self.live = False
        self.fy = None
        self.gain = {"st": 0.0, "lt": 0.0}
        self.carry = {"st": 0.0, "lt": 0.0}      # losses carried forward (positive numbers)
        self.tax_paid = 0.0
        self.curve: dict[pd.Timestamp, float] = {}

    def value(self, px: pd.Series) -> float:
        held = sum(sh * float(px.get(s, np.nan)) if np.isfinite(px.get(s, np.nan)) else sh * cost
                   for s, lots in self.lots.items() for sh, cost, _ in lots)
        return self.cash + held

    def _settle(self) -> float:
        st, lt = self.gain["st"] - self.carry["st"], self.gain["lt"] - self.carry["lt"]
        self.carry = {"st": 0.0, "lt": 0.0}
        if lt < 0:
            self.carry["lt"] = -lt
            lt = 0.0
        if st < 0:                                # a short-term loss offsets long-term gains
            use = min(-st, lt)
            lt -= use
            st += use
            if st < 0:
                self.carry["st"] = -st
                st = 0.0
        self.gain = {"st": 0.0, "lt": 0.0}
        return ST_RATE * st + LT_RATE * max(lt - LT_EXEMPT, 0.0)

    def rebalance(self, date: pd.Timestamp, px: pd.Series, target: pd.Series) -> None:
        if not self.live:
            # By the month the fill buys, not its date: the new rule buys January 2010 on 31 Dec 2009 (S245).
            from src.engine.rebalance_calendar import fill_book
            if fill_book(date) < self.start:
                return
            self.live, self.cash, self.fy = True, CAPITAL, fy(date)
        value = self.value(px)
        if self.taxed and fy(date) != self.fy:
            tax = self._settle()
            self.tax_paid += tax
            self.cash -= tax
            value -= tax
        self.fy = fy(date)
        tgt = target[target > 0]
        tgt = tgt[[np.isfinite(px.get(s, np.nan)) and px.get(s) > 0 for s in tgt.index]]
        cur = {s: sum(sh for sh, _, _ in lots) * float(px.get(s)) for s, lots in self.lots.items()
               if np.isfinite(px.get(s, np.nan))}
        traded = sum(abs(float(tgt.get(s, 0.0)) * value - cur.get(s, 0.0)) for s in set(cur) | set(tgt.index))
        value_net = value - self.cost * traded
        self.cash -= self.cost * traded
        for s in list(self.lots):                     # sells first, oldest lot first
            p = px.get(s, np.nan)
            if not np.isfinite(p):
                continue
            want = float(tgt.get(s, 0.0)) * value_net / p
            have = sum(sh for sh, _, _ in self.lots[s])
            sell = have - want
            while sell > 1e-9 and self.lots[s]:
                sh, cost, when = self.lots[s][0]
                take = min(sh, sell)
                bucket = "lt" if long_term(date, when) else "st"
                self.gain[bucket] += take * (p - cost)
                self.cash += take * p
                sell -= take
                if take >= sh - 1e-12:
                    self.lots[s].pop(0)
                else:
                    self.lots[s][0][0] = sh - take
            if not self.lots[s]:
                del self.lots[s]
        for s, w in tgt.items():                      # then buys
            p = float(px[s])
            have = sum(sh for sh, _, _ in self.lots.get(s, []))
            buy = w * value_net / p - have
            if buy > 1e-9:
                self.lots.setdefault(s, []).append([buy, p, date])
                self.cash -= buy * p
        self.curve[date] = self.value(px)

    def finish(self, date: pd.Timestamp, px: pd.Series) -> dict:
        v = self.value(px)
        self.curve[date] = v
        out = {"value": v, "tax_paid": self.tax_paid}
        if self.taxed:                                # liquidate: tax on what is still unrealised
            # Gains of the last rebalance's year are settled on their own first, with their own
            # exemption: a run ending in April or May used to settle them with the liquidation,
            # one Rs 1.25 lakh exemption for two financial years (S264 C14-010).
            earlier = self._settle() if self.fy is not None and fy(date) != self.fy else 0.0
            gain = dict(self.gain)
            for s, lots in self.lots.items():
                p = px.get(s, np.nan)
                if np.isfinite(p):
                    for sh, cost, when in lots:
                        gain["lt" if long_term(date, when) else "st"] += sh * (p - cost)
            self.gain = gain
            out["after_liquidation"] = v - earlier - self._settle()
        return out


def run(close: pd.DataFrame, bench: pd.Series, key: str, start, rule: Mapping, *,
        fill_rule_from: str | None = None, members_only_scoring_from: str | None = None, cfg: Mapping | None = None,
        sector_map: Callable | None = None,
        settings: Mapping | None = None) -> tuple[dict, list[dict]]:
    """One backtest of `rule` on index `key` from `start`, replayed without and with tax.

    `cfg`: the selection settings (default the record's), passed as the Backtest page passes
    them: no `high_rule_from`, so the 52-week high is the rolling 365 days for every month
    (the weekly reference build, scripts/build_backtest_reference.py). `settings`: run_backtest's
    settings in full instead, `cfg` unread (the research scripts give the record's own,
    scripts/research/_engine_run.record_kwargs; S264 C14-003). `rule` goes on top of either, and
    the replay charges the run's `cost_bps`. `sector_map`: columns -> {symbol: sector}, default
    the record's map. `fill_rule_from`: the backtester's fill rule (S245), and `members_only_scoring_from`,
    its scoring field (audit D1); give the caller's, so the replay prices the same book. Returns the backtest's result and [before tax, after tax].
    """
    import src.engine.backtester as bt
    if cfg is None:
        cfg = TRACK_RECORD_CONFIG
    if sector_map is None:
        from src.engine.model_record import record_sector_map as sector_map
    membership = iu.index_history(key)
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    frame = close.loc[:, cols].astype("float64")
    months = (pd.Period(frame.index[-1], "M") - pd.Period(start, "M")).n
    fn = bt.run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    if settings is None:
        settings = dict(top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"], high_pct=cfg["high_pct"],
                        weight_method=cfg["weight_method"], config_weights=cfg["config_weights"],
                        cost_bps=cfg["cost_bps"], buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"],
                        sector_cap=cfg["sector_cap"])
        if cfg.get("exit_ema_period"):       # its own selling average, where the rules set one (S329)
            settings["exit_ema_period"] = cfg["exit_ema_period"]
    # The caller's fill rule over the settings' own: the record's settings carry one since S264 D2-002, and
    # passing both raised "got multiple values for fill_rule_from".
    own = {"fill_rule_from": fill_rule_from, "members_only_scoring_from": members_only_scoring_from}
    kwargs = {**settings, **dict(rule), **{k: v for k, v in own.items() if v is not None}}
    cost = one_way_cost(kwargs["cost_bps"])
    replays = [Replay(pd.Timestamp(start), taxed=False, cost=cost),
               Replay(pd.Timestamp(start), taxed=True, cost=cost)]
    orig_drift, orig_step = bt._drift_holdings, bt._step_portfolio_allocation
    drift, step = fill_hooks(orig_drift, orig_step, lambda d, px, w: [r.rebalance(d, px, w) for r in replays])
    bt._drift_holdings, bt._step_portfolio_allocation = drift, step
    try:
        res = fn(f"rr-{key}-{sorted(rule.items())}", frame, **kwargs, sector_map=sector_map(cols),
                 _benchmark_close=bench, backtest_months=months, _membership=membership,
                 stateful_history=True, history_start=pd.Timestamp(start), _actions=[])
    finally:
        bt._drift_holdings, bt._step_portfolio_allocation = orig_drift, orig_step
    filled = frame.ffill()
    end = valuation_day(frame, res, replays)
    return res, [r.finish(end, filled.loc[end]) for r in replays]


def valuation_day(frame: pd.DataFrame, res: dict | None, replays: list) -> pd.Timestamp:
    """The session the replays are valued on: the backtest curve's last, not the frame's (S310 F7).

    The reference cuts the frame at the first session of the month in progress, one past the curve, and under S245
    that session is still held in the previous book, so the after-tax "a year" carried a day the backtest's own
    figure does not. Never before a book a replay struck, whose lots would be valued before they were bought."""
    end = pd.Timestamp(frame.index[-1])
    curve = pd.Series((res or {}).get("equity_curve") if isinstance(res, dict) else None, dtype="float64").dropna()
    if not len(curve):
        return end
    last_day = pd.Timestamp(pd.DatetimeIndex(curve.index)[-1])
    struck = max((pd.Timestamp(d) for r in replays for d in r.curve), default=None)
    if last_day in frame.index and last_day < end and (struck is None or struck <= last_day):
        return last_day
    return end


def fill_hooks(orig_drift: Callable, orig_step: Callable, on_fill: Callable) -> tuple[Callable, Callable]:
    """Wrappers for the backtester's `_drift_holdings` and `_step_portfolio_allocation` that call
    `on_fill(date, prices, weights)` for every book the backtest strikes.

    The fill session is the one the last drift call moved the book to. That holds only while each
    step is given the weights that drift call returned (backtester: drift, then step, per fill),
    so the step checks it: a reordered engine, or a step with no drift before it, stops the run
    instead of pricing the replay on another session without a word (S264 C14-009).
    """
    seen: dict = {}

    def drift(prev_weights, prices, from_idx, to_idx):
        out = orig_drift(prev_weights, prices, from_idx, to_idx)
        seen["prices"], seen["idx"], seen["standing"] = prices, to_idx, out
        return out

    def step(wts, prev_weights, columns, cost_bps):
        if seen.get("standing") is None or prev_weights is not seen["standing"]:
            raise RuntimeError("the tax replay cannot tie this rebalance to its fill session: the step was not "
                               "given the book the last drift call returned (the backtester's call order changed)")
        out = orig_step(wts, prev_weights, columns, cost_bps)
        p, i = seen.pop("prices"), seen.pop("idx")
        seen["standing"] = None
        on_fill(pd.Timestamp(p.index[i]), p.iloc[i], out[0])
        return out

    return drift, step


def index_after_tax(bench: pd.Series, start, end) -> tuple[float, float, float]:
    """An index position bought at `start` and sold at `end`, taxed once (S124).

    Returns (value before tax, value after tax, years). Price only, no costs and no
    expense ratio, which flatters the index slightly.
    """
    b = bench.loc[start:end].dropna()
    v = CAPITAL * float(b.iloc[-1] / b.iloc[0])
    held_long = long_term(b.index[-1], b.index[0])
    gain = v - CAPITAL
    tax = (LT_RATE * max(gain - LT_EXEMPT, 0.0) if held_long else ST_RATE * max(gain, 0.0))
    return v, v - tax, (b.index[-1] - b.index[0]).days / DAYS_PER_YEAR
