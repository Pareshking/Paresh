"""The Backtest's added settings (S343): what each means, its range, and how one signal reads it.

`BacktestOptions` holds the settings, every one off by default; `run_backtest(options=...)` with every setting off runs
exactly as without it. `OptionState` is one run's reader: the engine asks it, at the close of a signal, which shares may
be bought, which held ones are sold and why, how many are held and at what size. Every answer reads closes up to and
including that signal's; tests/test_s343_backtest_options.py changes every later price and asks again.

Definitions are those the research used (docs/archive/S337_MONTE_CARLO_PLAN_2026-12-26.md, S327_STRATEGIES_2026-12-24.md).
Where a setting cannot be answered for a share (no market cap on file, no traded value), the share is not bought, a held
one stays, and the run says how many there were (`result["options"]`): never passed or failed without a word.
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, fields
from typing import Any

import numpy as np
import pandas as pd

from src.core.config import DAYS_PER_YEAR

VALUE_WINDOW = 60            # sessions of trading a median is taken over (S334's floor, S327's "most traded")
VALUE_MIN_SHARE, VALUE_MIN_RANK = 50, 30
VOLATILITY_WINDOW, VOLATILITY_MIN = 126, 60
MONTH = 21                   # sessions, for "up over x% in a month"
MARKET_MIN = 100             # sessions of the index before its average is read; until then buying is open
SECTOR_MIN = 3               # members a sector needs before it can be one of the strongest
MONTH_SLACK = 7              # days: a review a few days short of n months counts as n months
# Places by market cap among the list's members: SEBI's large (1-100) and mid (101-250), and NSE's bands under them.
SIZE_CLASSES = {"large": (1, 100), "mid": (101, 250), "small": (251, 500), "micro": (501, None)}
# The keys these rules add to the engine's SELL_RULES in `sale_rules`, and the words of each.
SELL_WORDS = {"stop": "Stop: {x:.0%} below its purchase price", "trail": "Trailing stop: {x:.0%} below its best close since bought",
              "age": "Held {x:g} months", "no_gain": "No gain after {x:g} months", "market": "The index is below its {x:g}-day average",
              "rsi": "RSI({x:g}) outside the range to keep", "cross": "The fast average is below the slow one",
              "average": "Trend Breakdown (< {x:g} EMA)", "high": "Failed 52W High Filter (< {x:.0%})"}


def _f(default, kind: str, lo, hi, words: str):
    return field(default=default, metadata={"kind": kind, "range": (lo, hi), "words": words})


@dataclass(frozen=True)
class BacktestOptions:
    """Every setting off by default. Shares of a whole are fractions (0.15 = 15%) unless the name ends in _pct."""
    # 1 Number of stocks
    holdings_pct: float | None = _f(None, "percent", 0.2, 50, "Hold this % of the list's members, not a fixed number. The keep place and the size of a purchase move with it.")
    size_by_count: bool = _f(False, "switch", None, None, "Size a purchase to the number of stocks (10 stocks: 10% each), with the caps moved to match.")
    # 2, 3 Trading
    min_trading_share: float = _f(0.0, "millionths", 0, 10_000, "Buy only if the stock's part of all trading (median of 60 sessions) is at least this, in every year.")
    skip_most_traded_pct: float = _f(0.0, "percent", 0, 90, "Do not buy the most traded x% of the list (median traded value of 60 sessions).")
    # 4 Indicators
    rsi_period: int = _f(14, "sessions", 2, 250, "Sessions the RSI is read over (Wilder's smoothing).")
    rsi_buy_min: float | None = _f(None, "level", 0, 100, "Buy only at or above this RSI.")
    rsi_buy_max: float | None = _f(None, "level", 0, 100, "Buy only at or below this RSI.")
    rsi_keep_min: float | None = _f(None, "level", 0, 100, "Sell a holding whose RSI is below this.")
    rsi_keep_max: float | None = _f(None, "level", 0, 100, "Sell a holding whose RSI is above this.")
    fast_average: int = _f(50, "sessions", 2, 400, "The fast average of the pair.")
    slow_average: int = _f(200, "sessions", 3, 500, "The slow average of the pair.")
    cross_buy: bool = _f(False, "switch", None, None, "Buy only while the fast average is above the slow one.")
    cross_keep: bool = _f(False, "switch", None, None, "Sell a holding once the fast average is not above the slow one.")
    # 5 Coming back
    rebuy_wait_days: int = _f(0, "calendar days", 0, 730, "Do not buy a stock back within this many days of its sale.")
    first_places_reviews: int = _f(1, "reviews", 1, 6, "Buy only a stock that was in the first places at this many reviews running.")
    # 7 Each rule on or off
    buy_average_on: bool = _f(True, "switch", None, None, "The average as a buying rule.")
    buy_high_on: bool = _f(True, "switch", None, None, "The distance from the 52-week high as a buying rule.")
    keep_average_on: bool = _f(True, "switch", None, None, "The average as a selling rule.")
    keep_high_on: bool = _f(True, "switch", None, None, "The distance from the 52-week high as a selling rule.")
    # 8 Selling between reviews
    sell_on_trigger: bool = _f(False, "switch", None, None, "Sell the session after a price rule breaks, not at the next review. The place in the ranking is read at reviews only.")
    refill: str = _f("review", "choice", None, ("review", "now"), "After a sale between reviews: wait in cash for the next review, or buy the best stock not held at the same close.")
    # 9 Market and sectors
    market_rule: str = _f("off", "choice", None, ("off", "no_buying", "all_out"), "While the index is below its average: buy nothing, or sell everything.")
    market_average: int = _f(200, "sessions", 5, 500, "The index average the market rule reads.")
    sector_max_stocks: int | None = _f(None, "stocks", 1, 50, "Most stocks from one sector, under the run's own sector cap.")
    strongest_sectors: int | None = _f(None, "sectors", 1, 30, "Buy only from the n sectors whose members rose most, on average.")
    sector_months: int = _f(6, "months", 1, 12, "Months the sectors' rise is read over.")
    # 11 Other ways to buy
    min_below_high: float | None = _f(None, "fraction", 0.01, 0.9, "Buy only a stock at least this far below its 52-week high (away from the high).")
    skip_wildest_pct: float = _f(0.0, "percent", 0, 90, "Do not buy the x% of the list whose daily returns moved most over 126 sessions.")
    max_month_gain: float | None = _f(None, "fraction", 0.01, 5, "Do not buy a stock that rose more than this in 21 sessions.")
    max_above_average: float | None = _f(None, "fraction", 0.01, 5, "Do not buy a stock more than this above its own average.")
    stretch_average: int = _f(200, "sessions", 5, 500, "The average that distance is read from.")
    # 13 Other ways to sell
    stop_loss: float | None = _f(None, "fraction", 0.01, 0.9, "Sell the session after a close this far below the purchase price.")
    trailing_stop: float | None = _f(None, "fraction", 0.01, 0.9, "Sell the session after a close this far below the best close since bought.")
    max_hold_months: int | None = _f(None, "months", 1, 120, "Sell at the first review after this many months, whatever it did.")
    no_gain_months: int | None = _f(None, "months", 1, 120, "Sell at the first review after this many months if it is not above its purchase price.")
    buy_in_halves: bool = _f(False, "switch", None, None, "Buy half now and half at a later review, once it passes the buying rules again.")
    # 16 Company size, for purchases
    cap_min_cr: float | None = _f(None, "Rs crore", 0, 1e8, "Smallest market cap that may be bought, in the rupees of the day.")
    cap_max_cr: float | None = _f(None, "Rs crore", 0, 1e8, "Largest market cap that may be bought, in the rupees of the day.")
    cap_rank_from: int | None = _f(None, "place", 1, 2000, "First place by market cap that may be bought (1 = the largest member).")
    cap_rank_to: int | None = _f(None, "place", 1, 2000, "Last place by market cap that may be bought.")
    size_classes: tuple[str, ...] = _f((), "choices", None, tuple(SIZE_CLASSES), "Buy only these sizes: large = places 1-100, mid 101-250, small 251-500, micro 501 on.")
    # 18 and idle cash
    cash_interest: float = _f(0.0, "fraction a year", 0, 0.2, "Interest on money not invested, one rate for every year.")
    start_amount: float = _f(1e7, "Rs", 1_000, 1e10, "Rupees the account starts with. It changes the result only with whole shares, and the tax.")
    whole_shares: bool = _f(False, "switch", None, None, "Buy and sell whole shares only, at the price of the day.")

    def __post_init__(self):
        for f in fields(self):
            v, (lo, hi) = getattr(self, f.name), f.metadata["range"]
            kind = f.metadata["kind"]
            if kind == "switch":
                if not isinstance(v, bool):
                    raise ValueError(f"{f.name} must be True or False, not {v!r}")
            elif kind == "choice":
                if v not in hi:
                    raise ValueError(f"{f.name} must be one of {hi}, not {v!r}")
            elif kind == "choices":
                object.__setattr__(self, f.name, tuple(v))
                if set(v) - set(hi):
                    raise ValueError(f"{f.name} must be from {hi}, not {v!r}")
            elif v is None:
                if f.default is not None:
                    raise ValueError(f"{f.name} must be given")
            elif v != f.default and not lo <= v <= hi:
                raise ValueError(f"{f.name} must be between {lo:g} and {hi:g}, not {v!r}")
        for lo, hi in (("rsi_buy_min", "rsi_buy_max"), ("rsi_keep_min", "rsi_keep_max"), ("cap_min_cr", "cap_max_cr"), ("cap_rank_from", "cap_rank_to")):
            a, b = getattr(self, lo), getattr(self, hi)
            if a is not None and b is not None and a > b:
                raise ValueError(f"{lo} ({a:g}) is above {hi} ({b:g})")
        if (self.cross_buy or self.cross_keep) and self.fast_average >= self.slow_average:
            raise ValueError("fast_average must be shorter than slow_average")

    @property
    def active(self) -> bool:
        """Whether any setting is on: False for the default object, whose run is the run without options."""
        return self != BacktestOptions()

    @property
    def scaled(self) -> bool:
        return self.holdings_pct is not None or self.size_by_count

    @property
    def needs_value(self) -> bool:
        return bool(self.min_trading_share or self.skip_most_traded_pct)

    @property
    def needs_cap(self) -> bool:
        return bool(self.size_classes) or any(v is not None for v in (self.cap_min_cr, self.cap_max_cr, self.cap_rank_from, self.cap_rank_to))

    @property
    def ranks_size(self) -> bool:
        return bool(self.size_classes) or self.cap_rank_from is not None or self.cap_rank_to is not None

    @property
    def between_reviews(self) -> bool:
        """Whether a sale can fall between two reviews."""
        return self.sell_on_trigger or self.stop_loss is not None or self.trailing_stop is not None


def describe() -> list[dict[str, Any]]:
    """Every setting: name, kind, range or choices, default, one plain sentence. For the page and the report."""
    return [{"name": f.name, "kind": f.metadata["kind"], "range": f.metadata["range"], "default": f.default, "words": f.metadata["words"]}
            for f in fields(BacktestOptions)]


@dataclass
class OptionData:
    """What a setting reads beyond the run's own prices; only what is asked for is needed (`OptionState` says what is missing).
    run_backtest takes it as `_option_data`, which its cache does not hash: put its fingerprint in `prices_hash`."""
    value: pd.DataFrame | None = None        # traded value a day in Rs crore, a column a share (early_history.join_value)
    turnover: pd.Series | None = None        # all trading a day in Rs crore (backtest_sizes.turnover)
    ratio: pd.DataFrame | None = None        # actual over adjusted price (backtest_sizes.actual_ratio)
    caps: pd.DataFrame | None = None         # Rs crore (backtest_sizes.market_caps)
    ranks: pd.DataFrame | None = None        # places in a wider list (backtest_sizes.size_ranks); None: among the run's own members
    market: pd.Series | None = None          # the index the market rule reads; None: the run's benchmark


class OptionDataMissing(ValueError):
    """A setting is on and what it reads was not given. Raised, never skipped."""


def rsi(close: pd.DataFrame, period: int) -> pd.DataFrame:
    """Wilder's RSI on daily changes; blank for the first `period` of them (scripts/research/strategy_lab.Lab.rsi)."""
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    down = (-d.clip(upper=0)).ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    return 100 - 100 / (1 + up / down.replace(0, 1e-9))


def market_up(level: pd.Series, average: int) -> pd.Series:
    """True on a day the index closes above its average, and before the average can be read."""
    mean = level.ewm(span=average, min_periods=min(MARKET_MIN, average)).mean()
    return (level > mean) | mean.isna()


def whole_shares(target: pd.Series, standing: pd.Series, price: pd.Series, account: float, cost_rate: float) -> tuple[pd.Series, list[str], list[str]]:
    """(the weights after trading whole shares only, new stocks one share of which was too dear, new ones with no price on file).

    `target`, `standing`: shares of the account before this fill; `price`: rupees a share as printed that day; `cost_rate`: the
    cost of a rupee dealt. A part-sale is rounded up to a whole share, a purchase down, and purchases stop where the
    money left after costs does. A holding not traded keeps its count, which a bonus or a demerger can leave uneven.
    Weights are of the account after costs."""
    names = list(dict.fromkeys([*target.index, *standing.index[standing != 0]]))
    want, have = target.reindex(names).fillna(0.0) * account, standing.reindex(names).fillna(0.0) * account
    p = price.reindex(names).astype(float)
    now, dealt, dear, unpriced = {}, 0.0, [], []
    for s in names:
        if want[s] >= have[s]:
            now[s] = have[s]
        elif want[s] <= 0 or not p[s] > 0:
            now[s] = max(want[s], 0.0)
        else:
            now[s] = max(have[s] - np.ceil((have[s] - want[s]) / p[s] - 1e-9) * p[s], 0.0)
        dealt += have[s] - now[s]
    cash = account - sum(have) + dealt
    asks = {s: want[s] - now[s] for s in target.index if want[s] - now[s] > account * 1e-12 and want[s] > have[s]}
    if asks:
        spend = cash - cost_rate * dealt
        share = min(1.0, max(spend, 0.0) / (sum(asks.values()) * (1 + cost_rate)))
        for s, x in asks.items():
            if not p[s] > 0:
                (unpriced.append(s) if have[s] <= 0 else None)
                continue
            n = np.floor(x * share / p[s] + 1e-9)
            if n <= 0 and have[s] <= 0:
                dear.append(s)
            now[s] += n * p[s]
            dealt += n * p[s]
    after = account - cost_rate * dealt
    out = pd.Series({s: now[s] / after for s in target.index if now.get(s, 0.0) > 0}, dtype=float)
    out.attrs = {**target.attrs, "cash": max(1.0 - float(out.sum()), 0.0)}
    return out, dear, unpriced


class OptionState:
    """One run's reader. `prices` are the engine's closes, `held_prices` the same carried over days without a trade."""

    def __init__(self, options: BacktestOptions, data: OptionData | None, prices: pd.DataFrame, held_prices: pd.DataFrame,
                 log_returns: pd.DataFrame, benchmark: pd.Series | None):
        self.o, self.data = options, data or OptionData()
        self.prices, self.ff, self.log_returns = prices, held_prices, log_returns
        self.columns, self.dates = prices.columns, pd.DatetimeIndex(prices.index)
        self.ff_values = held_prices.to_numpy(dtype=float)
        self._averages: dict[int, pd.DataFrame] = {}
        self.half: set[str] = set()                    # holdings bought in part, the rest still to come
        self.sold: dict[str, int] = {}                 # each share's last sale, the row it was filled on
        self.since_review: set[str] = set()            # sold between the last review and the next
        self.firsts: list[set[str]] = []               # the first places at the reviews so far
        self.unknown: dict[str, list[tuple[str, int]]] = {}       # what could not be answered -> [(signal day, how many)]
        self.asked: dict[str, int] = {}
        self.names_unknown: dict[str, set[str]] = {}
        self.dear: dict[str, int] = {}
        self.account = float(options.start_amount)
        o, d = options, self.data
        need = [("traded value (OptionData.value)", o.needs_value and d.value is None),
                ("all trading (OptionData.turnover)", o.min_trading_share and d.turnover is None),
                ("market caps (OptionData.caps)", o.needs_cap and (d.caps is None and not (d.ranks is not None and o.cap_min_cr is None and o.cap_max_cr is None))),
                ("actual prices (OptionData.ratio)", o.whole_shares and d.ratio is None)]
        missing = [name for name, gone in need if gone]
        if missing:
            raise OptionDataMissing("not given: " + ", ".join(missing))
        self.up = None
        if o.market_rule != "off":
            level = d.market if d.market is not None else benchmark
            if level is None or level.dropna().empty:
                raise OptionDataMissing("not given: an index for the market rule")
            level = pd.to_numeric(level, errors="coerce").dropna().sort_index()
            self.up = market_up(level.reindex(self.dates).ffill(), o.market_average).to_numpy()
        self.rsi = rsi(held_prices, o.rsi_period).astype("float32") if any(
            v is not None for v in (o.rsi_buy_min, o.rsi_buy_max, o.rsi_keep_min, o.rsi_keep_max)) else None
        self.cross = (self.average(o.fast_average) > self.average(o.slow_average)) if o.cross_buy or o.cross_keep else None

    def average(self, span: int) -> pd.DataFrame:
        if span not in self._averages:
            self._averages[span] = self.prices.ewm(span=int(span)).mean()
        return self._averages[span]

    # ── How many, how large ───────────────────────────────────────────────────

    def sizes(self, members: pd.Series | None, top_n: int, keep_to: int, stock_cap: float, hold_cap: float | None, buy_size: float | None) -> tuple:
        """(stocks, keep place, stock cap, hold cap, purchase) at one signal: the run's own unless they follow the list."""
        o, n = self.o, top_n
        if o.holdings_pct is not None:
            size = len(self.columns) if members is None else int(members.sum())
            n = max(1, int(np.floor(o.holdings_pct / 100 * size + 0.5)))
        if o.scaled:
            keep_to = max(n, int(round(keep_to / top_n * n)))
            stock_cap = max(stock_cap, 1 / n)
            hold_cap = None if hold_cap is None else max(hold_cap, 2.5 / n)
            buy_size = None if buy_size is None else 1 / n
        return n, keep_to, stock_cap, hold_cap, buy_size

    def sector_slots(self, slots: int | None, sectors: dict | None) -> int | None:
        most = self.o.sector_max_stocks
        return slots if most is None or not sectors else most if slots is None else min(slots, most)

    # ── What may be bought ────────────────────────────────────────────────────

    def _unknown(self, what: str, i: int, blank: np.ndarray, asked: np.ndarray) -> None:
        self.asked[what] = self.asked.get(what, 0) + int(asked.sum())
        n = int((blank & asked).sum())
        if n:
            self.unknown.setdefault(what, []).append((f"{self.dates[i]:%Y-%m-%d}", n))
            self.names_unknown.setdefault(what, set()).update(self.columns[blank & asked])

    def buyable(self, i: int, members: pd.Series | None, high: pd.Series, sectors: dict[str, str] | None) -> np.ndarray:
        """Which columns may be bought at the close of row `i`, by the added rules alone."""
        o, d = self.o, self.data
        price = self.prices.iloc[i].to_numpy(dtype=float)
        who = (np.ones(len(self.columns), bool) if members is None else members.to_numpy(dtype=bool)) & (price > 0)
        ok = np.ones(len(self.columns), bool)
        with np.errstate(invalid="ignore", divide="ignore"):
            if o.needs_value:
                first = max(i - VALUE_WINDOW + 1, 0)
                value = d.value.reindex(index=self.dates[first:i + 1], columns=self.columns).to_numpy(dtype=float)
                seen = np.isfinite(value).sum(axis=0)
                if o.min_trading_share:
                    whole = pd.Series(d.turnover).reindex(self.dates[first:i + 1]).to_numpy(dtype=float)[:, None]
                    part = np.where(np.isfinite(whole), np.nan_to_num(value) / whole * 1e6, np.nan)
                    days = np.isfinite(whole).sum()
                    middle = np.nanmedian(part, axis=0) if days else np.full(len(self.columns), np.nan)
                    ok &= (middle >= o.min_trading_share) & (days >= VALUE_MIN_SHARE)
                    self._unknown("trading share", i, (seen == 0) | (days < VALUE_MIN_SHARE), who)
                if o.skip_most_traded_pct:
                    middle = np.full(len(self.columns), np.nan)
                    enough = seen >= VALUE_MIN_RANK
                    middle[enough] = np.nanmedian(value[:, enough], axis=0)
                    pool = middle[who & np.isfinite(middle)]
                    ok &= middle <= (np.quantile(pool, 1 - o.skip_most_traded_pct / 100) if len(pool) else -1)
                    self._unknown("traded value", i, ~np.isfinite(middle), who)
            if self.rsi is not None and (o.rsi_buy_min is not None or o.rsi_buy_max is not None):
                r = self.rsi.iloc[i].to_numpy(dtype=float)
                ok &= np.isfinite(r) & (r >= (o.rsi_buy_min if o.rsi_buy_min is not None else 0)) & (r <= (o.rsi_buy_max if o.rsi_buy_max is not None else 100))
            if o.cross_buy:
                ok &= self.cross.iloc[i].to_numpy()
            if o.market_rule != "off" and not self.up[i]:
                ok[:] = False
            if o.min_below_high is not None:
                ok &= price <= high.to_numpy(dtype=float) * (1 - o.min_below_high)
            if o.skip_wildest_pct:
                r = self.log_returns.iloc[max(i - VOLATILITY_WINDOW + 1, 0):i + 1].to_numpy(dtype=float)
                sd = np.full(len(self.columns), np.nan)
                enough = np.isfinite(r).sum(axis=0) >= VOLATILITY_MIN
                sd[enough] = np.nanstd(r[:, enough], axis=0)
                pool = sd[who & np.isfinite(sd)]
                ok &= sd <= (np.quantile(pool, 1 - o.skip_wildest_pct / 100) if len(pool) else -1)
                self._unknown("volatility", i, ~np.isfinite(sd), who)
            if o.max_month_gain is not None:
                ok &= (self.ff_values[i] / self.ff_values[i - MONTH] - 1 <= o.max_month_gain) if i >= MONTH else False
            if o.max_above_average is not None:
                ok &= price <= self.average(o.stretch_average).iloc[i].to_numpy(dtype=float) * (1 + o.max_above_average)
            if o.needs_cap:
                ok &= self._size_ok(i, who)
            if o.strongest_sectors is not None:
                ok &= self._strong(i, who, sectors or {})
        if o.rebuy_wait_days:
            for s, row in self.sold.items():
                if self.dates[i] < self.dates[row] + pd.Timedelta(days=o.rebuy_wait_days):
                    ok[self.columns.get_loc(s)] = False
        return ok

    def _size_ok(self, i: int, who: np.ndarray) -> np.ndarray:
        o, d = self.o, self.data
        day, ok, blank = self.dates[i], np.ones(len(self.columns), bool), np.zeros(len(self.columns), bool)
        cap = None if d.caps is None else d.caps.loc[day].reindex(self.columns).to_numpy(dtype=float)
        if o.cap_min_cr is not None or o.cap_max_cr is not None:
            blank |= ~np.isfinite(cap)
            ok &= (cap >= (o.cap_min_cr or 0)) & (cap <= (np.inf if o.cap_max_cr is None else o.cap_max_cr))
        if o.ranks_size:
            if d.ranks is not None:
                place = d.ranks.loc[day].reindex(self.columns).to_numpy(dtype=float)
            else:
                place = pd.Series(np.where(who, cap, np.nan)).rank(ascending=False).to_numpy(dtype=float)
            blank |= ~np.isfinite(place)
            if o.cap_rank_from is not None or o.cap_rank_to is not None:
                ok &= (place >= (o.cap_rank_from or 1)) & (place <= (o.cap_rank_to or np.inf))
            if o.size_classes:
                ok &= np.any([(place >= a) & (place <= (b or np.inf)) for a, b in (SIZE_CLASSES[c] for c in o.size_classes)], axis=0)
        self._unknown("market cap", i, blank, who)
        return ok & ~blank

    def _strong(self, i: int, who: np.ndarray, sectors: dict[str, str]) -> np.ndarray:
        back = int(self.dates.searchsorted(self.dates[i] - pd.DateOffset(months=self.o.sector_months), side="right")) - 1
        label = pd.Series([sectors.get(c, "Other") for c in self.columns])
        if back < 0:
            return np.zeros(len(self.columns), bool)
        rise = pd.Series(np.where(who, self.ff_values[i] / self.ff_values[back] - 1, np.nan))
        named = ~label.str.startswith("Unlabelled") & (label != "Other")
        by = rise[named].groupby(label[named]).agg(["mean", "count"])
        best = by[by["count"] >= SECTOR_MIN]["mean"].nlargest(self.o.strongest_sectors).index
        return label.isin(best).to_numpy()

    def not_yet(self, ranked: pd.Series, n: int) -> set[str]:
        """The ranked stocks that were not in the first places at each of the reviews before this one. A review the run
        does not hold is not asked for. Called once a review: it also files this review's first places."""
        ask = self.o.first_places_reviews - 1
        past = self.firsts[-ask:] if ask else []
        self.firsts.append(set(ranked.index[:n]))
        return {s for s in ranked.index if any(s not in f for f in past)}

    # ── What is sold ──────────────────────────────────────────────────────────

    def _reason(self, key: str) -> str:
        o = self.o
        x = {"stop": o.stop_loss, "trail": o.trailing_stop, "age": o.max_hold_months, "no_gain": o.no_gain_months, "market": o.market_average,
             "rsi": o.rsi_period}.get(key, 0)
        return SELL_WORDS[key].format(x=x)

    def _hits(self, a: int, b: int, held: Sequence[str], entries: dict[str, dict], price_rules: Iterable[tuple[str, np.ndarray]] = ()) -> list[tuple[str, np.ndarray]]:
        """Each added selling rule over the closes of rows a..b: (rule, days x held, True where broken)."""
        o, at = self.o, self.columns.get_indexer(list(held))
        seen, out = self.ff_values[a:b + 1][:, at], []
        if o.market_rule == "all_out":
            out.append(("market", np.repeat(~self.up[a:b + 1][:, None], len(at), axis=1)))
        if o.stop_loss is not None:
            out.append(("stop", seen <= np.array([entries[s]["entry_price"] for s in held]) * (1 - o.stop_loss)))
        if o.trailing_stop is not None:
            best = [np.nanmax(self.ff_values[min(entries[s]["entry_idx"], a):a + 1, j]) for s, j in zip(held, at, strict=True)]
            top = np.maximum.accumulate(np.vstack([best, seen]), axis=0)[1:]
            out.append(("trail", seen <= top * (1 - o.trailing_stop)))
        if self.rsi is not None and (o.rsi_keep_min is not None or o.rsi_keep_max is not None):
            r = self.rsi.to_numpy()[a:b + 1][:, at]
            out.append(("rsi", (r < (o.rsi_keep_min if o.rsi_keep_min is not None else -1)) | (r > (o.rsi_keep_max if o.rsi_keep_max is not None else 101))))
        if o.cross_keep:
            out.append(("cross", ~self.cross.to_numpy()[a:b + 1][:, at]))
        return out + [(k, m[a:b + 1][:, at]) for k, m in price_rules]

    def sales(self, i: int, held: Sequence[str], entries: dict[str, dict]) -> dict[str, dict]:
        """At a review: held stock -> {"keys": every added rule it broke, "text": the first one's words}. They are neither
        kept nor bought at this review."""
        held = [s for s in held if s in entries]
        if not held:
            return {}
        out: dict[str, list[str]] = {}
        for key, hit in self._hits(i, i, held, entries):
            for s, broke in zip(held, hit[0], strict=True):
                if broke:
                    out.setdefault(s, []).append(key)
        day, now = self.dates[i] + pd.Timedelta(days=MONTH_SLACK), self.ff_values[i]
        for s in held:
            since, paid = pd.Timestamp(entries[s]["entry_date"]), entries[s]["entry_price"]
            if self.o.max_hold_months and day >= since + pd.DateOffset(months=self.o.max_hold_months):
                out.setdefault(s, []).append("age")
            if self.o.no_gain_months and day >= since + pd.DateOffset(months=self.o.no_gain_months) and now[self.columns.get_loc(s)] <= paid:
                out.setdefault(s, []).append("no_gain")
        return {s: {"keys": tuple(k), "text": self._reason(k[0])} for s, k in out.items()}

    def next_sale(self, a: int, b: int, held: Sequence[str], entries: dict[str, dict], price_rules: Sequence[tuple[str, np.ndarray, str]] = ()) -> tuple[int, dict[str, dict]] | None:
        """Between reviews: the first row of a..b at whose close a held stock broke a rule, and which did. Sold a session later.
        `price_rules`: (key, True where broken, its words) for the engine's own average and 52-week rules."""
        if b < a or not held:
            return None
        words = {k: w for k, _, w in price_rules}
        hits = self._hits(a, b, held, entries, [(k, m) for k, m, _ in price_rules] if self.o.sell_on_trigger else ())
        if not self.o.sell_on_trigger:               # only the stops are read every day
            hits = [(k, m) for k, m in hits if k in ("stop", "trail")]
        if not hits:
            return None
        anyone = np.any([m for _, m in hits], axis=0)
        rows = np.flatnonzero(anyone.any(axis=1))
        if not len(rows):
            return None
        r = int(rows[0])
        out: dict[str, list[str]] = {}
        for key, m in hits:
            for s, broke in zip(held, m[r], strict=True):
                if broke:
                    out.setdefault(s, []).append(key)
        return a + r, {s: {"keys": tuple(k), "text": words.get(k[0]) or self._reason(k[0])} for s, k in out.items()}

    # ── Weights ───────────────────────────────────────────────────────────────

    @staticmethod
    def _place(v: dict[str, float], asks: dict[str, float], sectors: dict | None, sector_cap: float | None) -> dict[str, float]:
        free = max(1.0 - sum(v.values()), 0.0)
        share = min(1.0, free / sum(asks.values())) if sum(asks.values()) > 0 else 0.0
        group = {s: (sectors or {}).get(s, f"_{s}") for s in {*v, *asks}}
        for s, x in asks.items():
            give = x * share
            if sectors and sector_cap is not None:
                give = min(give, max(sector_cap - sum(y for q, y in v.items() if group[q] == group[s]), 0.0))
            v[s] = v.get(s, 0.0) + give
        return v

    def halves(self, w: pd.Series, new: Sequence[str], may_buy: np.ndarray, *, reset: bool, purchase: float, sectors: dict | None, sector_cap: float | None) -> pd.Series:
        """Half a purchase now, the other half at a later review at which the stock passes the buying rules. `reset`: the
        holdings go to their full weight at this review, so a half bought before is made whole by it."""
        self.half &= set(w.index)
        v = {s: float(x) for s, x in w.items()}
        if reset:
            self.half = set(new)
            v = {s: x / 2 if s in self.half else x for s, x in v.items()}
        else:
            second = [s for s in self.half if s not in new and may_buy[self.columns.get_loc(s)]]
            v = self._place({s: x for s, x in v.items() if s not in new}, {s: purchase / 2 for s in [*second, *new]}, sectors, sector_cap)
            self.half = (self.half - set(second)) | set(new)
        out = pd.Series([v[s] for s in w.index], index=w.index, dtype=float)
        out.attrs = {**w.attrs, "cash": max(1.0 - float(out.sum()), 0.0)}
        return out

    def between(self, holdings: Sequence[str], standing: pd.Series, held: Sequence[str], purchase: float, sectors: dict | None, sector_cap: float | None) -> pd.Series:
        """Weights after a sale between reviews: nobody kept is touched; a replacement is bought from the cash there is."""
        v = self._place({s: float(standing.get(s, 0.0)) for s in holdings if s in held}, {s: purchase for s in holdings if s not in held}, sectors, sector_cap)
        out = pd.Series([v[s] for s in holdings], index=list(holdings), dtype=float)
        out.attrs["cash"] = max(1.0 - float(out.sum()), 0.0)
        return out

    def growth(self, a: int, b: int) -> float:
        """What a rupee of cash becomes between the closes of rows a and b."""
        return float((1 + self.o.cash_interest) ** ((self.dates[b] - self.dates[a]).days / DAYS_PER_YEAR))

    def rounded(self, target: pd.Series, standing: pd.Series, row: int, cost_bps: float) -> pd.Series:
        """`target` in whole shares at the fill of `row` (whole_shares), on the account as it stands."""
        price = self.ff.iloc[row] * self.data.ratio.loc[self.dates[row]].reindex(self.columns)
        out, dear, unpriced = whole_shares(target, standing, price, self.account, cost_bps / 1e4 / 2)
        for s in dear:
            self.dear[s] = self.dear.get(s, 0) + 1
        if unpriced:
            self.unknown.setdefault("actual price", []).append((f"{self.dates[row]:%Y-%m-%d}", len(unpriced)))
            self.names_unknown.setdefault("actual price", set()).update(unpriced)
        return out

    # ── What the run must say ─────────────────────────────────────────────────

    def report(self, sales_between: int) -> dict[str, Any]:
        o, warnings = self.o, []
        if o.sector_max_stocks is not None or o.strongest_sectors is not None:
            warnings.append("Sectors are today's labels, not each year's: a company that changed its business is read under the sector it has now.")
        for what, rows in self.unknown.items():
            n, asked = sum(k for _, k in rows), self.asked.get(what, 0)
            of = f" of {asked:,}" if asked else ""
            warnings.append(f"No {what} on file for {n:,}{of} readings of a stock at a review ({len(self.names_unknown[what])} stocks): not bought there, a held one stays.")
        if o.size_classes and "micro" in o.size_classes and self.data.ranks is None:
            warnings.append("Sizes are places inside this list: a list of 500 has no micro caps.")
        if self.dear:
            warnings.append(f"One share cost more than a purchase {sum(self.dear.values())} times ({len(self.dear)} stocks): that money stayed in cash.")
        if o.cash_interest:
            warnings.append("Interest on cash is one rate for every year, not each year's own.")
        if o.whole_shares:
            warnings.append("A share count can be uneven after a bonus, a demerger or a large dividend: the price file reinvests those.")
        return {"options": {f.name: getattr(o, f.name) for f in fields(o) if getattr(o, f.name) != f.default},
                "warnings": warnings, "sales_between_reviews": sales_between, "end_amount": self.account,
                "unknown": {k: {"count": sum(n for _, n in v), "asked": self.asked.get(k, 0), "stocks": sorted(self.names_unknown[k]), "by_signal": v}
                            for k, v in self.unknown.items()},
                "too_dear": dict(self.dear)}
