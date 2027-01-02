"""One account run through the years by a set of rules: who is bought and sold, what waits at a price limit, what is left (S388).

The order of the day is the live engine's (backtester.run_backtest): a review ranks on the close of one session, its orders fill at
the next one's, weights are set at the fill, the cost comes off the first day the book can earn. With waiting off and today's rules
the line is that engine's to the last figures (tests/test_own_test_engine.py). What this file adds, each off or as the live rule
unless asked for: orders that wait, sales between reviews, the money of a sale put to work, whole shares, interest, the tax.

**A share at its price limit** (docs/archive/S349_PRICE_LIMIT_PLAN_2026-12-28.md). On a day it closed at its lower limit nobody could
sell it, at its upper one nobody could buy it. The day that counts is the day of the fill, not of the review.
- A sale waits, its money with it, until the first close away from the limit. The next review looks at the share afresh.
- The purchases its money was for wait too, the last ranked first, and one can be made in part.
- A purchase waits with its money, and is dropped at the next review.
- A holding cut back or topped up keeps its size when it stands at that limit; not even the fee is taken from it.

**The book** is kept as parts of the account: after a fill it is worth 1, `units[j]` times a price is a part, and `line` is what one
rupee became. **The tax** goes by a ledger of lots in rupees, at the rates and by the rules of after_tax.Replay, on the days the orders
were filled; what is due for a year is paid at the first review after 31 March by selling the same part of every holding.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.core.config import CRORE
from src.engine import early_history as eh
from src.engine.after_tax import fy, long_term
from src.engine.owntest.panel import MONTH, Missing, Panel
from src.engine.owntest.settings import Rules
from src.engine.portfolio import apply_caps

NOTHING = 1e-9                                  # a part of the account under this is no holding, only rounding
CAPITAL = 1.0 * CRORE                           # what the account starts with when no amount is asked for (after_tax.CAPITAL)
THIN = ((0.25, 2.0), (0.50, 1.5))               # the cost of the least traded quarter of the list twice, of the next one and a half times
SCORE_LEAST = 0.1                               # "more in the strongest": a score under this counts as this
ROUGH_DAYS = 63
# Why a share was sold, in the order the page names them.
WHY = {"list": "left the list", "both": "20% below its high and below its average", "high": "far below its one-year high", "ever": "far below its highest price ever", "average": "below its average line",
       "place": "below the place it is kept to", "sector": "its sector was full", "line": "another share of the company is held", "full": "stronger shares took its room",
       "no_price": "no price that day", "rsi": "its RSI fell below the number", "no_gain": "no gain in time", "hold": "held as long as allowed", "market": "the market was below its average",
       "stop": "its stop, from the price paid", "trail": "its stop, from its best close", "daily": "a rule broke between two reviews"}


# The securities transaction tax on a share bought or sold on the exchange and delivered, a side, from the day given (Finance (No. 2) Act 2004, chapter VII, and its
# later changes). It is no cost in the sum of a capital gain (Income-tax Act 1961, section 48, last proviso). All four days and rates were checked by a second reader on
# 31 Dec 2026 (the last: Finance Act 2012 and an exchange's notice of 20 June 2012; June 2013 changed fund units and futures only).
SECURITIES_TAX = (("2004-10-01", 0.00075), ("2005-06-01", 0.001), ("2006-06-01", 0.00125), ("2012-07-01", 0.001))

NET = "law"          # how every after-tax figure of the page, of its tables and of a reader's own test is counted: one place, so that no two counts stand side by side


def securities_tax(day: pd.Timestamp) -> float:
    return next((rate for since, rate in reversed(SECURITIES_TAX) if day >= pd.Timestamp(since)), 0.0)


@dataclass(slots=True)
class Trade:
    share: int
    asked: int                      # the row of the evening the purchase was ranked on
    bought: int                     # the row of its first fill
    paid: float
    place: int                      # 1 is the strongest
    below_high: float
    size: float                     # part of the account at the first fill
    waited_for: str = ""            # "limit" or "money": what its first fill waited for
    sale_asked: int | None = None   # the row of the evening that first asked for the sale it ended in
    sold: int | None = None         # None: still held
    price: float = np.nan
    why: str = ""
    broke: tuple[str, ...] = ()     # every rule it had broken
    sold_place: int = 0
    instead: tuple[int, ...] = ()   # the shares bought at the review it was sold at

    @property
    def result(self) -> float:
        return self.price / self.paid - 1


@dataclass
class Account:
    dates: pd.DatetimeIndex
    line: pd.Series                                    # what one rupee became, a session a row, from the first fill
    taxed: pd.Series | None                            # the same after tax, sold at the end
    trades: list[Trade]
    reviews: list[dict]                                # a review: at, fill, able, bought, sold, held, cash, cost, turnover
    waits: list[tuple]                                 # (kind, share, asked row, fill row, move until then, part of the account)
    books: list[tuple] = field(default_factory=list)   # (row, {share: part}, cash, line, cost) after every fill
    owed: float = 0.0                                  # the most the account was short for a fee while its shares were locked
    locks: bool = False                                # whether the days at a price limit were known
    whole: dict = field(default_factory=dict)
    tax_paid: float = 0.0
    cash: pd.Series | None = None                      # the part of the account in cash at every close, 0 to 1
    many: pd.Series | None = None                      # the shares held at every close


class Ledger:
    """Lots in rupees and the tax on them; the rules of after_tax.Replay with the reader's own rates.

    What a deal cost lowers the gain, all but the securities transaction tax (`net`: "law"; True: all of it; False: nothing). Replay taxes the
    gain between the two closes; at today's 0.3% that is the same to a tenth of a point, at the 1 to 3% of the years before 2010 it taxes money never made."""

    def __init__(self, r: Rules, net: bool | str = NET):
        self.r, self.net, self.lots = r, net, {}
        self.gain, self.carry = {"st": 0.0, "lt": 0.0}, {"st": 0.0, "lt": 0.0}
        self.year, self.paid = None, 0.0

    def move(self, j: int, units: float, price: float, day: pd.Timestamp, side: float) -> None:
        """The holding of `j` brought to `units`, oldest lots sold first; `side`: what a rupee dealt costs."""
        lots = self.lots.setdefault(j, [])
        more = units - sum(x[0] for x in lots)
        price *= 1 + self.counts(side, day) * (1 if more > 0 else -1)
        if more > 1e-9:
            lots.append([more, price, day])
        while more < -1e-9 and lots:
            n, cost, when = lots[0]
            take = min(n, -more)
            self.gain["lt" if long_term(day, when) else "st"] += take * (price - cost)
            more += take
            if take >= n - 1e-12:
                lots.pop(0)
            else:
                lots[0][0] = n - take
        if not lots:
            del self.lots[j]

    def counts(self, side: float, day: pd.Timestamp) -> float:
        """The part of a deal's cost `side` that lowers the gain. "law": all of it but the securities transaction tax."""
        return max(side - securities_tax(day), 0.0) if self.net == "law" else side * bool(self.net)

    def settle(self) -> float:
        st, lt = self.gain["st"] - self.carry["st"], self.gain["lt"] - self.carry["lt"]
        self.carry = {"st": 0.0, "lt": 0.0}
        if lt < 0:
            self.carry["lt"], lt = -lt, 0.0
        if st < 0:
            use = min(-st, lt)
            lt, st = lt - use, st + use
            if st < 0:
                self.carry["st"], st = -st, 0.0
        self.gain = {"st": 0.0, "lt": 0.0}
        return self.r.tax_short * st + self.r.tax_long * max(lt - self.r.exempt, 0.0)

    def due(self, day: pd.Timestamp) -> float:
        """The tax of the years closed before `day`."""
        out = self.settle() if self.year is not None and fy(day) != self.year else 0.0
        self.year = fy(day)
        self.paid += out
        return out

    def end(self, day: pd.Timestamp, price: np.ndarray, side: float) -> float:
        """The tax still to come if everything were sold on `day`: a year already closed on its own first."""
        earlier = self.settle() if self.year is not None and fy(day) != self.year else 0.0
        for j, lots in self.lots.items():
            for n, cost, when in lots:
                self.gain["lt" if long_term(day, when) else "st"] += n * (price[j] * (1 - self.counts(side, day)) - cost)
        out = earlier + self.settle()
        self.paid += out
        return out


# ── the money ─────────────────────────────────────────────────────────────────

def fund(names: list[int], stands: dict[int, float], asks: dict[int, float], hold_cap: float, sector: np.ndarray, sector_cap: float | None) -> dict[int, float]:
    """The parts after a fill that is no return to equal parts (backtester._fixed_buys): a holding keeps its part, cut back only above
    `hold_cap` or where its sector is over its limit; each purchase gets what it asks, all less in step when the money is short."""
    w = {j: min(stands.get(j, 0.0), hold_cap) if stands.get(j, 0.0) > NOTHING else 0.0 for j in names}
    if sector_cap is not None:
        by: dict[int, float] = {}
        for j, x in w.items():
            by[sector[j]] = by.get(sector[j], 0.0) + x
        for g, total in by.items():
            if total > sector_cap:
                for j in names:
                    if sector[j] == g:
                        w[j] *= sector_cap / total
    asks = {j: x for j, x in asks.items() if x > 0}
    if asks:
        free = max(1.0 - sum(w.values()), 0.0)
        total = sum(asks.values())
        part = min(1.0, free / total)
        same = len(set(asks.values())) == 1
        for j, x in asks.items():
            give = min(min(x, free / len(asks)) if same else x * part, hold_cap)
            if sector_cap is not None:
                give = max(min(give, sector_cap - sum(y for k, y in w.items() if sector[k] == sector[j])), 0.0)
            w[j] = w.get(j, 0.0) + give
    return w


def equal_parts(raw: np.ndarray, names: list[int], share_cap: float, sector: np.ndarray, sector_cap: float | None) -> dict[int, float]:
    """The parts at a return to them: `raw` (adding up to 1) under the limits of one share and one sector, cash for the rest."""
    if not names:
        return {}
    w = np.minimum(raw, share_cap)
    if raw.max() <= share_cap + 1e-15 or np.ptp(raw) == 0:
        by = np.bincount(sector[names], weights=w)
        if sector_cap is None or by.max() <= sector_cap + 1e-12:
            return dict(zip(names, w.tolist(), strict=True))
    got = apply_caps(pd.Series(raw, index=names), {j: str(sector[j]) for j in names} if sector_cap is not None else {},
                     sector_cap=sector_cap or 1.0, stock_cap=share_cap)
    return {int(j): float(x) for j, x in got.items()}


def whole_parts(w: dict[int, float], stands: dict[int, float], printed: np.ndarray, account: float, side: np.ndarray, order: list[int],
                stuck: set[int], spare: list[int]) -> tuple[dict[int, float], float, list[int]]:
    """(the parts in whole shares, what the deals cost as a part, the purchases one share of which was too dear).

    A cut is rounded up to a whole share, a purchase down, and purchases stop where the money left after costs does. Money too small for
    one share goes to the next of `spare` it can pay for, when there are any. A share of `stuck` is left alone."""
    have = {j: stands.get(j, 0.0) * account for j in dict.fromkeys([*w, *stands])}
    now, spent, dear = {}, 0.0, []
    for j in have:
        want, p = w.get(j, 0.0) * account, printed[j]
        if want >= have[j] or j in stuck:
            now[j] = have[j]
        elif want <= 0 or not p > 0:
            now[j] = max(want, 0.0)
        else:
            now[j] = max(have[j] - np.ceil((have[j] - want) / p - 1e-9) * p, 0.0)
        spent += (have[j] - now[j]) * side[j]
    cash = account - sum(now.values()) - spent
    asks = {j: w[j] * account - now[j] for j in order if j not in stuck and w.get(j, 0.0) * account - now[j] > account * 1e-12}
    part = min(1.0, max(cash, 0.0) / sum(x * (1 + side[j]) for j, x in asks.items())) if asks else 0.0

    def buy(j: int, n: float) -> None:
        nonlocal cash, spent
        now[j] = now.get(j, 0.0) + n * printed[j]
        cash -= n * printed[j] * (1 + side[j])
        spent += n * printed[j] * side[j]

    for j, x in asks.items():
        n = np.floor(x * part / printed[j] + 1e-9) if printed[j] > 0 else 0
        if n > 0:
            buy(j, n)
        elif have[j] <= 0:
            dear.append(j)
            for k in spare:
                n = np.floor(min(x * part, cash / (1 + side[k])) / printed[k] + 1e-9) if printed[k] > 0 else 0
                if n > 0:
                    buy(k, n)
                    spare.remove(k)
                    break
    after = account - spent
    return {j: x / after for j, x in now.items() if x > 0}, spent / account, dear


# ── who may be bought and who stays, at every review ──────────────────────────

@dataclass
class Readings:
    score: np.ndarray
    good: np.ndarray            # on the list, with a score and a price
    passes: np.ndarray          # and near enough its high, above its average: what is asked for buying
    keeps: np.ndarray           # not broken a rule for selling
    stays: np.ndarray           # may stay in the book: `keeps`, or it still passes what is asked for buying
    may: np.ndarray             # may be bought: `passes` and everything else that is asked or left out
    high: np.ndarray
    broken: dict[str, np.ndarray]


def readings(p: Panel, r: Rules, at: np.ndarray, days: list[pd.Timestamp]) -> Readings:
    px, who = p.px[at], p.members(at, days)
    score, high = p.score(r, at, days), p.high(at)
    with np.errstate(invalid="ignore"):
        good = who & np.isfinite(score) & (px > 0)
        passes = good.copy()
        if r.buy_far is not None:
            passes &= px >= high * (1 - r.buy_far)
        if r.buy_average:
            passes &= px > p.average(r.buy_average, at)
        broken = {"list": ~who, "no_price": ~(px > 0)}
        keeps = good.copy()
        if r.keep_far is not None:
            broken["high"] = ~(px >= high * (1 - r.keep_far))
            keeps &= ~broken["high"]
        if r.keep_average:
            broken["average"] = ~(px > p.average(r.keep_average, at))
            keeps &= ~broken["average"]
        may = passes & (True if p.gate is None else p.gate[at])
        if r.fill != "close" and p.gate is not None:            # the gate asks for a trade on the day of the order
            may &= p.traded[np.minimum(at + p.lag(r), len(p.dates) - 1)] | (p.dates[at] >= eh.JOIN)[:, None]
        if r.buy_near:
            may &= px <= high * (1 - r.buy_near)
        if r.rsi_buy:
            x = p.rsi(r.rsi_days, at)
            may &= (x >= r.rsi_buy[0]) & (x <= r.rsi_buy[1])
        if r.cross:
            may &= p.average(r.cross[0], at) > p.average(r.cross[1], at)
        if r.rise:
            may &= p.rise(int(round(MONTH * r.rise[1])), at) >= r.rise[0]
        near_ever = None
        if r.ever or r.ever_keep:                               # a young share is blank there, so no comparison leaves it out
            top = p.ever(at, r.ever_years)
            near_ever = ~(px < top * (1 - r.ever))
            may &= near_ever if r.ever else True
            if r.ever_keep:
                broken["ever"] = px < top * (1 - r.ever_keep)
        if r.base_weeks:
            may &= p.rested(r.base_weeks, at)
        if r.wild:
            x = p.swings(at)
            may &= x <= _cut(x, who, 1 - r.wild)
        if r.day_jump:
            may &= p.day_move(at) <= r.day_jump + 1e-12
        if r.month_jump:
            may &= p.rise(MONTH, at) <= r.month_jump
        if r.stretch:
            may &= px <= p.average(200, at) * (1 + r.stretch)
        if r.traded:
            x = p.value_middle(at)
            may &= ~(x > _cut(x, who, 1 - r.traded))
        if r.sectors:
            may &= p.strong_sectors(r.sectors, at, days)
        if r.large:
            may &= ~p.in_large(r.large, at, days)
        if r.value:
            x = p.company_value(at)
            may &= (x >= r.value[0]) & (x <= r.value[1])
        if r.min_trade:
            may &= p.value_usual(at) >= r.min_trade
        if r.min_part:
            may &= p.value_middle(at, share=True) >= r.min_part
        if r.rsi_keep:
            broken["rsi"] = ~(p.rsi(r.rsi_days, at) >= r.rsi_keep)
    return Readings(score, good, passes, keeps, _stays(r, passes, keeps, near_ever, broken.get("ever")), may, high, broken)


def _stays(r: Rules, passes: np.ndarray, keeps: np.ndarray, near_ever: np.ndarray | None, far_ever: np.ndarray | None) -> np.ndarray:
    """A holding stays while it breaks no rule for keeping, or still passes the rules for buying (backtester's `buy | keep`). A sale asked for
    nearer the high than the purchase decides alone, or it would never sell; so does the same rule for the highest price ever."""
    nearer = r.keep_far is not None and (r.buy_far is None or r.keep_far < r.buy_far)
    again = np.zeros_like(passes) if nearer else passes & near_ever if r.ever and r.ever_keep else passes
    out = keeps | again
    return out & ~far_ever if r.ever_keep else out


def _cut(x: np.ndarray, who: np.ndarray, part: float) -> np.ndarray:
    """Each review's quantile of the list's own shares, a column."""
    y = np.where(who & np.isfinite(x), x, np.nan)
    some = np.isfinite(y).any(axis=1)
    out = np.full((len(x), 1), np.nan)
    if some.any():
        out[some, 0] = np.nanquantile(y[some], part, axis=1)
    return out


def costs(p: Panel, r: Rules) -> np.ndarray:
    """The cost of a sale and its purchase, a session."""
    out = np.full(len(p.dates), r.cost)
    if r.early_costs:
        for since, bps in eh.COSTS:
            out[(p.dates >= since) & (p.dates < eh.JOIN)] = bps / 1e4
        out[p.dates < eh.COSTS[0][0]] = eh.COSTS[0][1] / 1e4
    return out


# ── the run ───────────────────────────────────────────────────────────────────

@dataclass(slots=True)
class Order:
    """A purchase that waits: for the share to leave its limit, or for the money of a sale that waits itself."""
    share: int
    part: float
    waits_for: str                  # "limit", "money"; "next": the money of a sale between two reviews
    price: float                    # what it would have been bought at
    asked: int
    place: int
    below_high: float


class _Room:
    """What still fits in the book: one line of a company, and so many shares of a sector."""

    def __init__(self, p: Panel, code: np.ndarray, slots: int | None):
        self.same, self.code, self.slots, self.used, self.tata = p.same, code, slots, {}, False

    def takes(self, j: int) -> bool:
        if self.same[j] and self.tata:
            return False
        if self.slots is not None:
            g = self.code[j]
            if self.used.get(g, 0) >= self.slots:
                return False
            self.used[g] = self.used.get(g, 0) + 1
        self.tata |= bool(self.same[j])
        return True


class _Run:
    def __init__(self, p: Panel, r: Rules, end, tax: bool, times: float, books: bool, after_tax_money: bool, pick, net: bool | str):
        self.p, self.r, self.pick, self.keep_books, self.after_tax_money = p, r, pick, books, after_tax_money
        self.at, self.last, days = p.days(r, end)
        self.fill = self.at + p.lag(r)
        self.F = readings(p, r, self.at, days)
        self.price = p.open_prices(self.fill[self.fill < self.last]) if r.fill == "open" else p.ff
        self.side = costs(p, r) * times / 2
        self.thin = _thin(p, r, self.at, self.F.good) if r.thin else None
        self.locks = bool(r.locked) and p.lock is not None
        self.up = p.market_up(r.market_index, r.market_average) if r.market else None
        self.swing = p.swings(self.at) if r.trail_swings or r.parts == "calm" else None
        self.capital = r.amount or CAPITAL
        self.printed = p.ratio() if r.amount else None
        self.ledger = Ledger(r, net) if tax else None
        self.due = _reviews_due(r, p.dates[self.at])
        self.reset = _resets_due(r, p.dates[self.at], self.due)
        self.daily = _Daily(p, r, self.F) if r.daily == "all" else None
        self.units: dict[int, float] = {}
        self.chosen: set[int] = set()                       # in the book with no money yet: they keep their place (as run_backtest's holdings of weight 0)
        self.cash = self.value = 1.0                        # `value`: the book's worth, 1 after a fill
        self.now, self.fee_due, self.fac = 1.0, 0.0, 1.0    # what one rupee became; the cost not yet taken off; the part the tax left
        self.acct, self.base, self.year = 1.0, None, None   # run_backtest's acct and base_acct: the account now and at the last return to equal parts
        self.scale = self.capital
        self.open: dict[int, Trade] = {}
        self.trades: list[Trade] = []
        self.done: list[dict] = []
        self.waits: list[tuple] = []
        self.books: list[tuple] = []
        self.line, self.taxed = np.full(self.last + 1, np.nan), np.full(self.last + 1, np.nan)
        self.idle, self.many = np.zeros(self.last + 1), np.zeros(self.last + 1, int)      # a close: the part in cash, the shares held; a sale between two reviews leaves cash that no review sees
        self.best: dict[int, float] = {}                    # best close since bought
        self.first_places: set[int] | None = None
        self.half_bought, self.half_sold, self.cut_once = set(), set(), set()
        self.left_on: dict[int, int] = {}                   # a share's last sale, its row
        self.stops: dict[int, int] = {}                     # how often a stop sold it
        self.barred: set[int] = set()                       # sold between two reviews: not bought at the next
        self.sells: dict[int, float] = {}                   # sales waiting, and the price they were due at
        self.buys: list[Order] = []
        self.asked_for: dict[int, int] = {}                 # a sale asked for and not made: the evening that first asked
        self.owed, self.dear = 0.0, 0
        self.code, self.m = p.sector, 0

    # the state of a share on the day of a fill
    def low(self, t: int, j: int) -> bool:
        return self.locks and (self.p.lock[t, j] < 0 if self.r.locked == "close" else self.p.lock[t, j] == -2)

    def high(self, t: int, j: int) -> bool:
        return self.locks and (self.p.lock[t, j] > 0 if self.r.locked == "close" else self.p.lock[t, j] == 2)

    def half_cost(self, t: int, j: int) -> float:
        return float(self.side[t] if self.thin is None else self.side[t] * self.thin[self.m, j])

    def fee(self) -> float:
        """The fixed fee of one sale, as a part of the book."""
        return self.r.fee * self.value / (self.capital * self.now) if self.r.fee else 0.0

    # ── the books of the trades ────────────────────────────────────────────────

    def opened(self, j: int, asked: int, t: int, place: int, below: float, size: float, waited_for: str = "") -> None:
        self.open[j] = Trade(j, asked, t, float(self.price[t, j]), place, below, size, waited_for)
        self.best[j] = float(self.p.ff[t, j])

    def closed(self, j: int, t: int, broke, place: int, instead, asked: int) -> None:
        x = self.open.pop(j)
        x.sold, x.price, x.broke, x.why, x.sold_place, x.instead = t, float(self.price[t, j]), tuple(broke), _name(broke), place, tuple(instead)
        x.sale_asked = self.asked_for.pop(j, asked)
        self.trades.append(x)
        self.left_on[j] = t
        self.best.pop(j, None)
        for s in (self.half_bought, self.half_sold, self.cut_once):
            s.discard(j)

    # ── a review ───────────────────────────────────────────────────────────────

    def able(self, m: int, i: int) -> tuple[np.ndarray, dict[int, list[str]]]:
        """Who can be in the book: what may be bought, and what is held and has broken no rule; and the rules only a holding breaks."""
        p, r, F, dates = self.p, self.r, self.F, self.p.dates
        out = F.may[m].copy()
        if self.up is not None and r.market in ("buy", "all") and not self.up[i]:
            out[:] = False
        for j in self.barred:
            out[j] = False
        for j, d in self.left_on.items():
            if r.wait and (dates[i] - dates[d]).days < _wait_days(r.wait):
                out[j] = False
            if r.buybacks is not None and self.stops.get(j, 0) > r.buybacks:
                out[j] = False
        more: dict[int, list[str]] = {}
        for j in [*self.units, *self.chosen]:
            stay = F.stays[m, j]
            x, age = [], i - self.open[j].bought if j in self.open else 0
            if r.rsi_keep and stay and F.broken["rsi"][m, j]:
                x.append("rsi")
            if r.no_gain and age >= MONTH * r.no_gain and p.px[i, j] <= self.open[j].paid:
                x.append("no_gain")
            if r.hold and age >= MONTH * r.hold - 5:
                x.append("hold")
            if r.market == "all" and not self.up[i]:
                x.append("market")
            out[j] = bool(stay) and not x
            if x:
                more[j] = x
        return out, more

    def choose(self, m: int, i: int, able: np.ndarray) -> tuple[list[int], dict[int, int], list[int], set[int]]:
        """(the new book, each share's place, the ranking, the holdings cut in half): backtester._select_holdings' order."""
        r, n = self.r, self.r.shares
        s = self.F.score[m] if self.pick is None else self.pick.score(m, self.F.score[m])
        who = np.flatnonzero(able)
        rank = [int(j) for j in who[ranked(s[who])]]
        place = {j: k + 1 for k, j in enumerate(rank)}
        room, book, half = _Room(self.p, self.code, r.sector_slots), [], set()
        held = [*self.units, *self.chosen]
        in_order = sorted(held, key=lambda j: place.get(j, len(place) + 2))
        if self.pick is not None:
            book = self.pick.keep(m, in_order, place, room, n)
        for j in in_order if self.pick is None else ():
            if len(book) >= n:
                break
            if place.get(j, 10 ** 9) <= r.place:
                if room.takes(j):
                    book.append(j)
            elif r.halves and j in self.units and j not in self.half_sold and self.p.px[i, j] > 0 and room.takes(j):
                book.append(j)
                half.add(j)
        # one that fails again is out; one that passes again stays, at the half it has
        self.half_sold = {j for j in self.half_sold if j in book and place.get(j, 10 ** 9) > r.place} | half
        first, self.first_places = self.first_places, set(rank[:n])
        for j in rank:
            if len(book) >= n + len(self.half_sold) // 2:
                break
            if j in book or (j not in held and r.twice and first is not None and j not in first):
                continue
            if self.pick is not None and not self.pick.new(m, j, self.units):
                continue
            if room.takes(j):
                book.append(j)
        return book, place, rank, half

    def parts(self, m: int, i: int, book: list[int], before: dict[int, float], half: set[int]) -> tuple[dict[int, float], bool]:
        """(what part of the account each share gets, whether every share was brought back to its part)."""
        p, r, back = self.p, self.r, bool(self.reset[m])
        new = [j for j in book if j not in self.units]
        # what a purchase gets is a part of the account at the last return to equal parts; where that is over a year apart, or never,
        # at the last end of March (run_backtest's rule without reset months)
        year = fy(p.dates[i] + pd.offsets.MonthBegin(1))
        if back or self.base is None or (not 0 < r.even <= 12 and year != self.year):
            self.base, self.year = self.acct, year
        if r.parts == "equal":
            goal = dict.fromkeys(book, r.buy_size)
            target = equal_parts(np.full(len(book), 1 / max(len(book), 1)), book, r.share_cap, self.code, r.sector_cap) if back else {}
        else:
            target = goal = equal_parts(_tilt(r, book, self.F.score[m], None if self.swing is None else self.swing[m]), book, r.share_cap, self.code, r.sector_cap)
        halves = r.half and bool(self.done)             # the first book is bought in full, whatever month it is
        if back:
            w, self.half_bought = dict(target), set()
            if halves:
                self.half_bought = set(new)
                w |= {j: w[j] / 2 for j in new}
        else:
            step = self.base / self.acct
            asks = {j: goal[j] * step / (2 if halves else 1) for j in new}
            if halves:
                again = {j for j in self.half_bought if j in book and self.F.passes[m, j]}
                asks |= {j: goal[j] * step / 2 for j in again}
                self.half_bought = (self.half_bought - again) | set(new)
            w = fund(book, before, asks, r.hold_cap, self.code, r.sector_cap)
        for j in half:
            w[j] = min(w[j], before[j] / 2)
        if r.doubled:
            for j in book:
                if j in self.units and j not in self.cut_once and p.px[i, j] >= 2 * self.open[j].paid:
                    w[j] /= 2
                    self.cut_once.add(j)
        if r.rough and w:
            x = _moves(p.ff, i, list(w)) @ np.array(list(w.values()))
            w = {j: y * min(1.0, r.rough / max(float(x.std(ddof=0)) * np.sqrt(252), 1e-9)) for j, y in w.items()}
        if r.market == "cash" and not self.up[i] and sum(w.values()) > 1 - r.market_cash:
            f = (1 - r.market_cash) / sum(w.values())
            w = {j: x * f for j, x in w.items()}
        return w, back

    def hold_back(self, i: int, t: int, w: dict[int, float], before: dict[int, float], new: list[int], gone: list[int], place: dict[int, int]) -> set[int]:
        """Take out of `w` what cannot be dealt at this close and put it with what waits. Returns the holdings nobody can sell today."""
        def order(j: int, part: float, why: str) -> Order:
            return Order(j, part, why, float(self.price[t, j]), i, place.get(j, 0), float(self.p.px[i, j] / self.F.high[self.m, j] - 1))

        for j in gone:
            if self.low(t, j):
                self.sells[j] = float(self.price[t, j])
        for j in list(w):
            if j in before and ((w[j] < before[j] and self.low(t, j)) or (w[j] > before[j] and self.high(t, j))):
                w[j] = before[j]
        for j in new:
            if w.get(j, 0.0) > 0 and self.high(t, j):
                self.buys.append(order(j, w.pop(j), "limit"))
        over = sum(w.values()) + sum(before[j] for j in self.sells) - 1
        for j in reversed(new):                                      # money not free yet: the last ranked wait for it
            if over <= 1e-12:
                break
            if w.get(j, 0.0) > 0:
                x = min(w[j], over)
                over, w[j] = over - x, w[j] - x
                self.buys.append(order(j, x, "money"))
                if w[j] <= 1e-12:
                    w.pop(j)
        if over > 1e-12:                                             # a return to equal parts: the top-ups share what there is
            more = {j: w[j] - before[j] for j in w if j in before and w[j] > before[j]}
            f = min(1.0, over / max(sum(more.values()), 1e-12))
            for j, x in more.items():
                w[j] -= x * f
        w |= {j: before[j] for j in self.sells}
        self.buys.sort(key=lambda b: b.place)
        return {j for j in w if j in before and self.low(t, j)}

    def review(self, m: int) -> None:
        p, r, i, t = self.p, self.r, int(self.at[m]), int(self.fill[m])
        price, dates = self.price, p.dates
        labels = p.sector_map(dates[i])
        self.code = p.sector if labels is p.sectors else _codes(p, labels)
        total = self.cash + sum(u * price[t, j] for j, u in self.units.items())
        before = {j: u * price[t, j] / total for j, u in self.units.items()}
        self.acct *= total
        # what still waited since the last review is dropped, or looked at afresh
        self.waits += [("sale not made", j, self.asked_for[j], t, price[t, j] / x - 1, before.get(j, 0.0)) for j, x in self.sells.items()]
        self.waits += [("purchase dropped" if b.waits_for == "limit" else "no money", b.share, b.asked, t, price[t, b.share] / b.price - 1, 0.0) for b in self.buys]
        self.sells, self.buys = {}, []
        able, more = self.able(m, i)
        self.barred = set()
        book, place, rank, half = self.choose(m, i, able)
        new, gone = [j for j in book if j not in self.units], [j for j in self.units if j not in book]
        w, back = self.parts(m, i, book, before, half)
        broke = {j: _why(p, r, self.F, m, j, place, self.code, book, more) for j in gone}
        stuck = self.hold_back(i, t, w, before, new, gone, place) if self.locks else set()
        tax = 0.0
        if self.ledger is not None:
            tax = self.ledger.due(dates[t]) / (self.capital * self.now * self.fac)
            self.fac *= 1 - tax
        each = self.side[t] if self.thin is None else self.side[t] * self.thin[m]
        if self.printed is not None:
            room = _Room(p, self.code, r.sector_slots)
            for j in w:
                room.takes(j)
            spare = [j for j in rank if j not in w and j not in self.units and self.F.may[m, j] and not (self.locks and self.high(t, j)) and room.takes(j)] if r.left else []
            w, cost, dear = whole_parts(w, before, price[t] * self.printed[t], self.capital * self.now * (self.fac if self.after_tax_money else 1.0),
                                        np.broadcast_to(each, len(p.cols)), [j for j in book if j in w], stuck, spare)
            self.dear += len(set(dear) & set(new))
            new = [j for j in new if j not in dear] + [j for j in w if j not in self.units and j not in new]
        moves = {j: abs(w.get(j, 0.0) - before.get(j, 0.0)) for j in {*w, *before}}
        moved = sum(moves.values()) / 2
        if self.printed is None:
            cost = moved * (2 * each) if self.thin is None else sum(x * each[j] for j, x in moves.items())
        if r.fee:
            cost += r.fee * sum(w.get(j, 0.0) < x * (1 - 1e-9) for j, x in before.items()) / (self.capital * self.now)
        if stuck:                                                    # not even the fee is taken from a share nobody can sell
            w |= {j: before[j] / (1 - cost) for j in stuck}
            free = sum(x for j, x in w.items() if j not in stuck)
            short = sum(w.values()) - 1
            if short > 0 and free > 0:
                w = {j: x if j in stuck else x * max(1 - short / free, 0.0) for j, x in w.items()}
            self.owed = min(self.owed, 1 - sum(w.values()))
        for j in gone:
            if j in self.sells:
                self.asked_for.setdefault(j, i)
                x = self.open[j]
                x.broke, x.sold_place, x.instead = tuple(broke[j]), place.get(j, 0), tuple(new)
            else:
                self.closed(j, t, broke[j], place.get(j, 0), new, i)
        self.asked_for = {j: x for j, x in self.asked_for.items() if j in self.sells}
        for j in new:
            if w.get(j, 0.0) > NOTHING:
                self.opened(j, i, t, place.get(j, 0), float(p.px[i, j] / self.F.high[m, j] - 1), w[j])
        self.units = {j: x / price[t, j] for j, x in w.items() if x > NOTHING and price[t, j] > 0}
        self.chosen = {j for j in book if j not in self.units} - {b.share for b in self.buys} if self.printed is None else set()
        self.cash = 1.0 - sum(u * price[t, j] for j, u in self.units.items())
        self.acct *= 1 - cost
        self.value, self.fee_due = 1.0, cost
        self.scale = self.capital * self.now * (1 - cost) * self.fac
        if self.ledger is not None:
            for j in {*self.ledger.lots, *self.units}:
                self.ledger.move(j, self.units.get(j, 0.0) * self.scale, float(price[t, j]), dates[t], self.half_cost(t, j))
        self.taxed[t] = self.now * self.fac
        self.done.append(dict(at=i, fill=t, able=len(rank), bought=tuple(new), sold=tuple(gone), held=len(self.units), cash=self.cash, cost=cost, turnover=moved, tax=tax,
                              reset=back, waiting=tuple(self.sells), asked=tuple(b.share for b in self.buys)))
        if self.keep_books:
            self.books.append((t, dict(self.units), self.cash, self.now, cost))
        if r.fill == "open":                                         # the book already earns from the open to the close
            self.mark(t)

    # ── the days between ───────────────────────────────────────────────────────

    def mark(self, d: int) -> None:
        worth = self.cash + sum(u * self.p.ff[d, j] for j, u in self.units.items())
        self.now *= worth / self.value - self.fee_due
        self.value, self.fee_due = worth, 0.0
        self.line[d], self.taxed[d] = self.now, self.now * self.fac
        self.idle[d], self.many[d] = self.cash / worth, len(self.units)

    def sell(self, j: int, d: int) -> float:
        """All of `j` at today's price; the part of the book it was."""
        x = self.units.pop(j) * float(self.price[d, j])
        self.cash += x * (1 - self.half_cost(d, j)) - self.fee()
        if self.ledger is not None:
            self.ledger.move(j, 0.0, float(self.price[d, j]), self.p.dates[d], self.half_cost(d, j))
        return x / self.value

    def buy(self, b: Order, d: int) -> None:
        """A waiting purchase made today, with what money there is."""
        j, price = b.share, float(self.price[d, b.share])
        x = min(b.part, max(self.cash, 0.0))
        got = x * (1 - self.half_cost(d, j)) / price
        if self.printed is not None:
            one = price * float(self.printed[d, j]) * self.value / (self.capital * self.now)      # one share, as a part of the book
            got = np.floor(got * price / one + 1e-9) * one / price if one > 0 else 0.0
            x = got * price / (1 - self.half_cost(d, j))
        if x <= 1e-9:
            self.dear += self.printed is not None
            self.waits.append(("no money", j, b.asked, d, price / b.price - 1, 0.0))
            return
        if j not in self.units:
            self.opened(j, b.asked, d, b.place, b.below_high, x / self.value, "" if b.waits_for == "next" else b.waits_for)
        self.units[j] = self.units.get(j, 0.0) + got
        self.cash -= x
        if b.waits_for != "next":
            self.waits.append(("purchase" if b.waits_for == "limit" else "money", j, b.asked, d, price / b.price - 1, x / self.value))
        if self.ledger is not None:
            self.ledger.move(j, sum(z[0] for z in self.ledger.lots.get(j, [])) + got * self.scale, price, self.p.dates[d], self.half_cost(d, j))

    def orders(self, d: int, cutting: dict[int, str], last_day: bool) -> bool:
        """What is dealt today: yesterday evening's sales, then what waited. On the day of a review the review decides the rest."""
        lag, held = self.p.lag(self.r), len(self.units)
        dealt = [j for j in cutting if not self.low(d, j)]           # a locked one the rule finds again tonight
        for j in dealt:
            self.sell(j, d)
            if cutting[j] in ("stop", "trail"):
                self.stops[j] = self.stops.get(j, 0) + 1
            self.closed(j, d, (cutting[j],), 0, (), d - lag)
            self.barred.add(j)
        again = [b for b in self.buys if b.share in dealt]           # what still waited for money of a share just sold is not bought again
        self.waits += [("purchase dropped", b.share, b.asked, d, float(self.price[d, b.share]) / b.price - 1, 0.0) for b in again]
        self.buys = [b for b in self.buys if b not in again]
        if dealt and self.r.buy_next and not last_day:
            self.buys += self.next_shares(d, len(dealt))
        before = (len(dealt), len(self.sells), len(self.buys))
        if not last_day:
            for j in [j for j in self.sells if self.p.traded[d, j] and not self.low(d, j)]:
                x, due = self.open[j], self.sells.pop(j)
                part = self.sell(j, d)
                self.waits.append(("sale", j, self.asked_for[j], d, float(self.price[d, j]) / due - 1, part))
                self.closed(j, d, x.broke, x.sold_place, x.instead, self.asked_for[j])
            for b in list(self.buys):
                if self.p.traded[d, b.share] and not self.high(d, b.share) and b.share not in cutting and not (b.waits_for != "next" and self.sells and self.cash < .98 * b.part):   # its money may still be in a stuck sale
                    self.buys.remove(b)
                    self.buy(b, d)
        return before != (0, len(self.sells), len(self.buys)) or held != len(self.units)

    def next_shares(self, d: int, many: int) -> list[Order]:
        """The purchases a sale between two reviews pays for: the best shares not held, by the ranking of the evening it was decided."""
        p, r, i, dates = self.p, self.r, d - self.p.lag(self.r), self.p.dates
        F = readings(p, r, np.array([i]), [dates[i]])
        ok = F.may[0].copy()
        if r.market in ("buy", "all") and not self.up[i]:
            ok[:] = False
        room, out = _Room(p, self.code, r.sector_slots), []
        taken = {*self.units, *(b.share for b in self.buys)}
        for j in taken:
            room.takes(j)
        who = np.flatnonzero(ok)
        for k, j in enumerate(int(x) for x in who[ranked(F.score[0][who])]):
            if len(out) >= many:
                break
            waits = r.wait and j in self.left_on and (dates[i] - dates[self.left_on[j]]).days < _wait_days(r.wait)
            if j in taken or j in self.barred or waits or not room.takes(j):
                continue
            out.append(Order(j, r.buy_size * self.base / self.acct, "next", float(self.price[d, j]), i, k + 1, float(p.px[i, j] / F.high[0, j] - 1)))
        return out

    def broken_today(self, d: int) -> dict[int, str]:
        """The holdings a rule between reviews sells, by the close of day `d`; one bought at this close is not looked at yet."""
        p, r, out = self.p, self.r, {}
        for j in self.units:
            x, y = float(p.ff[d, j]), self.open[j]
            self.best[j] = max(self.best.get(j, x), x)
            if j in self.sells or y.bought == d:
                continue
            width = r.trail or (float(np.clip(r.trail_swings * np.nan_to_num(self.swing[self.m, j], nan=.03) * np.sqrt(MONTH), .08, .6)) if r.trail_swings else 0.0)
            if r.stop and x <= y.paid * (1 - r.stop):
                out[j] = "stop"
            elif width and x <= self.best[j] * (1 - width):
                out[j] = "trail"
            elif r.daily == "avg" and x < p.one_average(r.keep_average or 200, j)[d]:
                out[j] = "average"
            elif self.daily is not None and self.daily.broken(d, j, self.m, y):
                out[j] = "daily"
        return out

    def go(self, beat) -> Account:
        p, r, dates = self.p, self.r, self.p.dates
        for m, t in enumerate(int(x) for x in self.fill):
            if t >= self.last:
                break
            if beat is not None and m % 12 == 0:
                beat(m / len(self.at))
            self.m = m
            if np.isnan(self.line[t]):
                self.line[t], self.taxed[t] = self.now, self.now * self.fac
            if self.due[m]:
                self.review(m)
                if r.fill != "open":                                 # the new book stands from this close on
                    self.idle[t], self.many[t] = self.cash, len(self.units)
            stop = min(int(self.fill[m + 1]), self.last) if m + 1 < len(self.fill) else self.last
            cutting = self.broken_today(t) if r.between and self.units else {}
            js = us = None
            for d in range(t + 1, stop + 1):
                if r.idle and self.cash > 0:
                    self.cash *= (1 + r.idle) ** ((dates[d] - dates[d - 1]).days / 365)
                dealt = bool(cutting or self.sells or self.buys) and self.orders(d, cutting, d == stop and stop < self.last)
                if js is None or dealt:
                    js = np.fromiter(self.units, int, len(self.units))
                    us = np.array([self.units[j] for j in js])
                price = self.price if d == stop and stop < self.last and self.due[m + 1] else p.ff     # orders at the open: valued there first
                worth = self.cash + (float(us @ price[d, js]) if len(js) else 0.0)
                self.now *= worth / self.value - self.fee_due
                self.value, self.fee_due = worth, 0.0
                self.line[d], self.taxed[d] = self.now, self.now * self.fac
                self.idle[d], self.many[d] = self.cash / worth, len(js)
                if dealt and self.keep_books:
                    self.books.append((d, dict(self.units), self.cash, self.now, 0.0))
                cutting = self.broken_today(d) if r.between and d < stop and self.units else {}
        if not self.done:
            raise Missing("there are too few prices for this test")
        first = self.done[0]["fill"]
        if r.fill == "open":                    # its first day is its own: bought at the open, it earns from there to the close and pays its cost that day
            first -= 1                          # so the rupee is counted from the evening before, as the index beside it is
            self.line[first] = self.taxed[first] = 1.0
        cut = slice(first, self.last + 1)
        out = Account(dates, pd.Series(self.line[cut], index=dates[cut]), None, self.trades + list(self.open.values()), self.done, self.waits, self.books,
                      self.owed, self.locks, dict(too_dear=self.dear) if r.amount else {})
        out.cash, out.many = (pd.Series(v[cut], index=dates[cut]) for v in (np.maximum(self.idle, 0.0), self.many))
        for x in self.open.values():
            x.price = float(p.ff[self.last, x.share])
        if self.ledger is not None:
            self.taxed[self.last] *= 1 - self.ledger.end(dates[self.last], p.ff[self.last], float(self.side[self.last])) / (self.capital * self.now * self.fac)
            out.taxed, out.tax_paid = pd.Series(self.taxed[cut], index=dates[cut]), self.ledger.paid
        return out


def run(p: Panel, r: Rules, *, end: pd.Timestamp | None = None, tax: bool = True, times: float = 1.0, books: bool = False,
        after_tax_money: bool = False, beat=None, pick=None, net: bool | str = NET) -> Account:
    """One run. `end`: count to this day instead of a whole month. `times`: costs so many times over. `after_tax_money`: whole shares
    are counted on what the tax leaves (the second pass of a test with an amount). `beat`: called now and then with the part done; it
    may raise to stop the run. `net`: which costs of a deal lower its gain (Ledger). `pick`: a study's own ranking and sales (scripts/research), never the page's."""
    return _Run(p, r, end, tax, times, books, after_tax_money, pick, net).go(beat)


def ranked(score: np.ndarray) -> np.ndarray:
    """The order of the scores, best first, two alike as run_backtest leaves them (a single span's best are cut to one height)."""
    return pd.Series(score).sort_values(ascending=False).index.to_numpy()


def _wait_days(days: int) -> int:
    """A wait counts from the sale's day to the evening of a review: a month's wait must outlast the month between two of them."""
    return days + 2 + days // 180


def _reviews_due(r: Rules, evenings: pd.DatetimeIndex) -> np.ndarray:
    """Which of the reviews are held: all of them, or one in `every` months counted from the first or from the month named."""
    out = np.ones(len(evenings), bool)
    if r.every_days or r.every == 1:
        return out
    months = evenings.year.to_numpy() * 12 + evenings.month.to_numpy()
    out = (months - (r.counted_from or months[0])) % r.every == 0
    out[0] = True
    return out


def _resets_due(r: Rules, evenings: pd.DatetimeIndex, due: np.ndarray) -> np.ndarray:
    """At which reviews every share is brought back to its part: the first one held at or after each month counted from March."""
    out = np.zeros(len(evenings), bool)
    if not r.even:
        return out
    if r.even == 1:
        return due.copy()
    months = evenings.year.to_numpy() * 12 + evenings.month.to_numpy()
    asked, seen = False, months[0] - 1
    for m, x in enumerate(months):
        asked |= any((k - (1999 * 12 + 3)) % r.even == 0 for k in range(seen + 1, x + 1))
        seen = x
        if due[m]:
            out[m], asked = asked, False
    return out


def _codes(p: Panel, labels) -> np.ndarray:
    names = {s: k for k, s in enumerate(dict.fromkeys(labels.get(c, "Other") for c in p.cols))}
    return np.array([names[labels.get(c, "Other")] for c in p.cols], np.int32)


def _thin(p: Panel, r: Rules, at: np.ndarray, who: np.ndarray) -> np.ndarray:
    """How many times the usual cost, a review and a share: by its place in the list by traded value (THIN, our own assumption)."""
    x = p.value_middle(at)
    out = np.ones(x.shape)
    for part, times in reversed(THIN):
        with np.errstate(invalid="ignore"):
            out = np.where(x <= _cut(x, who, part), times, out)
    return np.where(np.isfinite(x), out, THIN[0][1])


def _tilt(r: Rules, book: list[int], score: np.ndarray, swing: np.ndarray | None) -> np.ndarray:
    """Parts adding up to 1: in step with the score, or with one over a share's own swings."""
    if not book:
        return np.zeros(0)
    if r.parts == "calm":
        x = 1 / np.maximum(swing[book], .005)
        x = np.where(np.isfinite(x), x, np.nanmedian(x) if np.isfinite(x).any() else 1.0)
    else:
        x = np.maximum(np.nan_to_num(score[book]), SCORE_LEAST)
    return x / x.sum()


def _moves(ff: np.ndarray, i: int, js: list[int]) -> np.ndarray:
    a = max(i - ROUGH_DAYS + 1, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.log(ff[a:i + 1][:, js] / ff[a - 1:i][:, js])
    return np.where(np.isfinite(x), x, 0.0)


def _why(p: Panel, r: Rules, F: Readings, m: int, j: int, place: dict[int, int], code: np.ndarray, book: list[int], more) -> list[str]:
    """Every rule a share sold at a review had broken."""
    if j in place:
        if place[j] > r.place:
            return ["place"]
        if p.same[j] and any(p.same[k] for k in book):
            return ["line"]
        return ["sector"] if r.sector_slots is not None and sum(code[k] == code[j] for k in book) >= r.sector_slots else ["full"]
    if j in more:
        return more[j]
    if F.broken["no_price"][m, j]:                  # a company taken over leaves the list and has no price: the list is the reason
        return ["list"] if F.broken["list"][m, j] else ["no_price"]
    return [k for k in ("list", "high", "ever", "average", "rsi") if k in F.broken and F.broken[k][m, j]] or ["no_price"]


def _name(broke) -> str:
    """The one name a sale is filed under."""
    if "list" in broke:
        return "list"
    return "both" if {"high", "average"} <= set(broke) else broke[0]


class _Daily:
    """Every rule for selling, read at every close: the block of days between two reviews at a time."""

    def __init__(self, p: Panel, r: Rules, F: Readings):
        self.p, self.r, self.F, self.at = p, r, F, None
        self.rows = None

    def broken(self, d: int, j: int, m: int, trade: Trade) -> bool:
        if self.rows is None or not self.rows[0] <= d < self.rows[1]:
            a = d
            b = min(a + 24, len(self.p.dates))
            self.rows, (self.passes, self.stays, self.score) = (a, b), daily_readings(self.p, self.r, a, b)
        k, r = d - self.rows[0], self.r
        if not self.stays[k, j]:
            return True
        # the other things a purchase asks for are read at reviews; its place is counted among the shares that passed them then
        ahead = self.passes[k] & (self.F.may[m] | ~self.F.passes[m]) & (self.score[k] > self.score[k, j])
        if int(ahead.sum()) + 1 > r.place:
            return True
        return bool((r.hold and d - trade.bought >= MONTH * r.hold - 5) or (r.no_gain and d - trade.bought >= MONTH * r.no_gain and self.p.ff[d, j] <= trade.paid))


def daily_readings(p: Panel, r: Rules, a: int, b: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(passes, stays, score) for each day of rows a..b-1: the rules of `readings`, by whole blocks."""
    rows = np.arange(a, b)
    who, px = p.members_daily(rows), p.ff[a:b]
    score = p.score_daily(r, rows, who)
    high = p.long_high()[a:b]
    with np.errstate(invalid="ignore"):
        good = who & np.isfinite(score) & (px > 0)
        passes, keeps = good.copy(), good.copy()
        if r.buy_far is not None:
            passes &= px >= high * (1 - r.buy_far) * (1 - 1e-6)
        if r.buy_average:
            passes &= px > p.long_average(r.buy_average)[a:b]
        if r.keep_far is not None:
            keeps &= px >= high * (1 - r.keep_far) * (1 - 1e-6)
        if r.keep_average:
            keeps &= px > p.long_average(r.keep_average)[a:b]
        if r.rsi_keep:
            low = p.long_rsi(r.rsi_days)[a:b] < r.rsi_keep
            passes, keeps = passes & ~low, keeps & ~low
        near_ever = far_ever = None
        if r.ever or r.ever_keep:
            top = p.ever_daily(a, b, r.ever_years)
            near_ever, far_ever = ~(px < top * (1 - r.ever) * (1 - 1e-6)), px < top * (1 - r.ever_keep) * (1 - 1e-6)
    return passes, _stays(r, passes, keeps, near_ever, far_ever), score
