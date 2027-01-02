"""The 67 settings of a reader's own test on the Backtest page (S385, S388), and the plain numbers the engine reads.

A test is a text of the form the page keeps in its address: `1~set_middle~stop_15~from_126`. The first part is the form's number,
`set_` one of the twelve ready sets, every other part one setting and its value, as the approved drawing writes them. `read` turns
the text into `Rules` or raises `CannotRun` with the page's own sentence; `write` turns a choice back into the text. A setting that
is not named keeps today's rule. What each means is said once, in `SETTINGS`; docs/archive/S385_OWN_TEST_PLAN.md has the reasons.

Pure: no prices, no Streamlit.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace

import pandas as pd

FORM = "1"
FIRST_BOOK = pd.Period("1999-07", "M")          # `from` and `to` count months from here
WINDOWS = (1, 3, 6, 9, 12)
LIVE_WEIGHTS = (0.10, 0.30, 0.30, 0.20, 0.10)

# The page's name of a list -> (its key in the membership files, how many shares, the first month it can start in).
LISTS: dict[str, tuple[str, int, int]] = {
    "n500": ("nifty_500", 500, 0), "n50": ("nifty_50", 50, 0), "n100": ("nifty_100", 100, 7), "next50": ("nifty_next_50", 50, 7),
    "mid150": ("nifty_midcap_150", 150, 201), "small250": ("nifty_smallcap_250", 250, 201),
    "micro250": ("nifty_microcap_250", 250, 267), "n750": ("nifty_total_market", 750, 268),
    "n1000": ("nifty_1000", 1000, 328)}         # NSE began it in November 2026 and names nobody of the days before 30 October: a test opens in November 2027 (S454)
SHORTEST = 12                                   # months

# Which months count, and how much: 1, 3, 6, 9 and 12.
MONTHS: dict[str, tuple[float, ...]] = {
    "live": LIVE_WEIGHTS, "1": (1, 0, 0, 0, 0), "3": (0, 1, 0, 0, 0), "6": (0, 0, 1, 0, 0), "9": (0, 0, 0, 1, 0), "12": (0, 0, 0, 0, 1),
    "1-3": (.5, .5, 0, 0, 0), "3-6": (0, .5, .5, 0, 0), "3-6-9": (0, .25, .5, .25, 0), "6-12": (0, 0, .5, 0, .5), "allequal": (.2, .2, .2, .2, .2)}


class CannotRun(ValueError):
    """The mix has no meaning or cannot be run; the message is a sentence for the page. `setting`: which one to change."""

    def __init__(self, setting: str, words: str):
        super().__init__(words)
        self.setting = setting


@dataclass(frozen=True)
class Setting:
    id: str
    group: str
    default: str
    choices: tuple[str, ...]
    own: tuple[tuple, ...] = ()          # numbers of the reader's own: (letter before it, lowest, highest) or ("two", lowest, highest)
    says: str = ""


def _s(id_, group, default, choices, own=(), says=""):
    return Setting(id_, group, default, tuple(choices.split()) if isinstance(choices, str) else tuple(choices), tuple(own), says)


_ALL = [
    # today's rule
    _s("list", "now", "n500", list(LISTS), says="The list as it stood on each date."),
    _s("from", "now", "0", "0 126 246 269", [("month", 0, 10_000)], "First month held: 0 is July 1999. Its shares are bought at the end of the month before."),
    _s("to", "now", "", "329", [("month", 0, 10_000)], "Last month held: 1 is July 1999, 329 November 2026; the last whole month on file unless set."),
    _s("shares", "now", "auto", "auto 5 10 15 20 25 30 40", [("", 1, 200), ("p", 1, 50)], "20 on the Nifty 500; on another list 4% of it, at least 5."),
    _s("months", "now", "live", [*MONTHS, "calm"], [("weights", 0, 100)], "Which months' rises count. calm: no rise, the least swings of a year first."),
    _s("buyhigh", "now", "0-20", "0-20 0-5 0-10 0-30 off 5-20 10-20 20-40", [("two", 0, 90)], "Bought between these distances under the one-year high."),
    _s("buyavg", "now", "50", "50 off 20 100 200", [("", 2, 400)], "Bought above this average."),
    _s("place", "now", "auto", "auto 20 30 40 60 120 180 999", [("", 1, 750)], "Sold below this place; four and a half times the number of shares unless set."),
    _s("keephigh", "now", "20", "20 15 30 off", [("", .5, 90)], "Sold this far under the one-year high."),
    _s("keepavg", "now", "200", "200 50 100 150 250 off", [("", 2, 400)], "Sold below this average, unless it still passes the rule for buying."),
    _s("review", "now", "1", "1 2 3 6 12", [("d", 1, 250)], "Months between two reviews, or d and trading days."),
    _s("sector", "now", "40", "40 s2 s4 s6 off", [("", 5, 100), ("s", 1, 50)], "Most of the money in one sector, or s and a number of shares."),
    _s("cost", "now", "0.3", "0.3 0.1 0.5 1.0", [("", 0, 5)], "Per cent for a sale and its purchase, from 2010."),
    _s("locked", "now", "close", "close day any", says="A share at its price limit waits; day: only when stuck all day; any: trades anyway."),
    # ask more before buying
    _s("rsi", "buy", "off", "off 0-70 60-100 70-100 50-80 L55", [("two", 0, 100)], "RSI between two numbers; L55: at least 55 over 126 days."),
    _s("rsidays", "buy", "14", "14", [("", 2, 250)], "Days the RSI is read over, for buying and for selling."),
    _s("cross", "buy", "off", "off on", [("pair", (2, 3), (400, 500), 200)], "A short average above a long one, 50 and 200 days unless set."),
    _s("rise", "buy", "off", "off 5 25", [("pair", (0, 1), (300, 24), 6)], "Risen at least this much in so many months, six unless set."),
    _s("twice", "buy", "off", "off on", says="In the first places at the review before as well."),
    _s("ever", "buy", "off", "off", [("", 1, 90)], "At most this far under its highest close ever; a young share, see everyears, passes."),
    _s("everyears", "buy", "3", "3", [("", 0, 30)], "Years of prices before a share is held to its highest close ever, for buying and for keeping; at once when it was "
       "first dealt in after the prices begin, for then the whole of its life is on file."),
    _s("base", "buy", "off", "off", [("", 2, 52)], "A new one-year high, then so many weeks without another, then above its 200-day average again."),
    _s("half", "buy", "off", "off on", says="Half now, half at the next review it passes."),
    # leave out: only purchases; a share already held stays
    _s("wild", "out", "off", "off 20 50", [("", 1, 90)], "The part of the list that swings the most."),
    _s("dayjump", "out", "off", "off 10 15", [("", 1, 60)], "A move above this in one day of the last 21."),
    _s("monthjump", "out", "off", "off 30", [("", 1, 300)], "Up more than this in 21 days."),
    _s("stretch", "out", "off", "off 50", [("", 5, 400)], "Further than this above its 200-day average."),
    _s("traded", "out", "off", "off 10 20 40", [("", 1, 80)], "The most traded part of the list, median of 60 days."),
    _s("sectors", "out", "off", "off 3 5 8", [("", 1, 20)], "All but the sectors that rose most in six months, on average."),
    _s("large", "out", "off", "off n50 n100", says="The shares of the Nifty 50 or 100."),
    _s("value", "out", "off", "off", [("two", 0, 2_500_000)], "Companies worth less or more, in crore of the day."),
    _s("mintrade", "out", "off", "off", [("", .01, 1000), ("m", 1, 10_000)], "Traded less a day, in crore (mean of 20 days), or m and rupees of every 10 lakh dealt (median of 60)."),
    # how the strongest are found
    _s("skip", "pick", "off", "off 5 21", [("", 1, 60)], "The last days do not count in the rise."),
    _s("divide", "pick", "on", "on off", says="The rise is divided by its own swings."),
    # more reasons to sell
    _s("stop", "sell", "off", "off 5 10 15 20 25", [("", 1, 90)], "A close this far under the purchase price; sold at the next close."),
    _s("trail", "sell", "off", "off 10 15 20 25 30 v2.5", [("", 1, 90), ("v", .5, 10)], "This far under its best close since bought, or v times its own usual month."),
    _s("buybacks", "sell", "off", "off", [("", 0, 20)], "Bought back at most so many times after a stop."),
    _s("nogain", "sell", "off", "off 6", [("", 1, 60)], "Not above its purchase price after so many months."),
    _s("hold", "sell", "off", "off 12", [("", 1, 120)], "Held so many months."),
    _s("dbl", "sell", "off", "off on", says="Half sold once it has doubled."),
    _s("everkeep", "sell", "off", "off", [("", 1, 90)], "Sold this far under its highest close ever; a young share, see everyears, stays."),
    _s("rsikeep", "sell", "off", "off 40", [("", 1, 99)], "Sold when its RSI is below this."),
    _s("halves", "sell", "off", "off on", says="Half at this review, the rest at the next if it still fails."),
    _s("wait", "sell", "off", "off 30 90 180", [("", 1, 730)], "Days before a sold share may be bought back."),
    # the day
    _s("day", "when", "0", "0 3 6 9 12", [("", 1, 20), ("c", 1, 28)], "Trading days before the month's last, or c and a day of the month."),
    _s("start", "when", "0", "0", [("", 1, 12)], "The month the reviews are counted from."),
    _s("daily", "when", "off", "off avg all", says="Sold the day after a rule breaks: the average, or every rule."),
    _s("next", "when", "off", "off on", says="The money of a sale between two reviews buys the next share at the same close."),
    # the market
    _s("filter", "mkt", "off", "off buy half all", [("c", 1, 99)], "While the index is under its average: buy nothing, half in cash, all in cash, or c and a part in cash."),
    _s("fidx", "mkt", "n500", [k for k in LISTS if k != "n1000"], says="Which index."),
    _s("favg", "mkt", "200", "200", [("", 10, 500)], "Which average of it."),
    _s("rough", "mkt", "off", "off 20", [("", 5, 60)], "The part in shares falls so that swings are at most this a year."),
    # the money
    _s("parts", "money", "equal", "equal calm score", says="Equal parts, more in the calm shares, or more in the strongest."),
    _s("even", "money", "6", "6 1 12 off", [("", 1, 60)], "Months between two returns to equal parts, counted from March."),
    _s("maxshare", "money", "auto", "auto", [("", 1, 100)], "Most in one share when bought: an equal part unless set."),
    _s("grow", "money", "15", "15 off", [("", 2, 100)], "A winner above this is cut back to it; with few shares two and a half parts."),
    _s("amount", "money", "off", "off 50000 200000 300000", [("", 50_000, 1_000_000_000)], "Rupees to start with, in whole shares."),
    _s("left", "money", "off", "off on", says="Money too small for one share buys the next share it can pay for."),
    _s("idle", "money", "0", "0", [("", .1, 12)], "Interest a year on waiting money."),
    # costs, tax, orders
    _s("taxs", "cost", "20.8", "20.8", [("", 0, 45)], "Tax on a gain within a year."),
    _s("taxl", "cost", "13", "13", [("", 0, 45)], "Tax on a gain after a year."),
    _s("exempt", "cost", "1.25", "1.25", [("", 0, 10)], "Lakh of long gains free of tax a year."),
    _s("charges", "cost", "off", "off", [("b", .01, 3), ("f", 1, 100)], "The law's 0.22% and the broker's part of each deal, or a fee a sale."),
    _s("thin", "cost", "off", "off on", says="Dearer for the shares little traded."),
    _s("early", "cost", "on", "on off", says="The costs of the time before 2010."),
    _s("fail", "cost", "50", "50", [("", 0, 100)], "What a share that failed before 2010 was sold at, in per cent of its last price."),
    _s("fill", "cost", "close", "close open next", says="The price an order gets."),
]
SETTINGS: dict[str, Setting] = {s.id: s for s in _ALL}
# The ready sets: what each changes. Three have a way of their own that no setting says, `OWN_WAY`.
PRESETS: dict[str, dict[str, str]] = {
    "live": {}, "december": {"place": "40", "keepavg": "50"}, "bestmix": {"skip": "5", "large": "n100"}, "middle": {"place": "60", "keepavg": "100"},
    "thirty": {"shares": "30", "buyavg": "200", "place": "90"}, "nearhigh": {"buyhigh": "0-10", "keephigh": "10", "place": "40", "keepavg": "50"},
    "week_december": {"skip": "5", "place": "40", "keepavg": "50"}, "week_live": {"skip": "5"},
    "calmhalf": {"wild": "50"}, "plain12": {}, "calmest": {}, "likeindex": {}}
PRESET_NAMES = {"live": "Live rules", "december": "Until December 2026", "bestmix": "Best mix (practice)", "middle": "Middle exit",
                "thirty": "30 shares by the 200-day average", "nearhigh": "Close to the one-year high",
                "week_december": "Until December 2026, last week left out", "week_live": "Live rules, last week left out",
                "calmhalf": "Low-volatility momentum", "plain12": "Plain return, 12 months", "calmest": "Calmest 20 shares", "likeindex": "Like a momentum index"}
_NO_FILTERS = {"buy_average": 0, "buy_far": None, "keep_average": 0, "keep_far": None}
OWN_WAY: dict[str, dict] = {
    "thirty": {"buys": 0.05},                   # as its practice book buys: 5% of the money, though an equal part of thirty is 3.3%
    "plain12": {**_NO_FILTERS, "score": "plain12"}, "calmest": {**_NO_FILTERS, "score": "calm"},
    "likeindex": {**_NO_FILTERS, "weights": MONTHS["6-12"], "shares": 30, "place": 45, "every": 6}}
# The settings a set with its own way answers itself: naming one of them beside it replaces its answer.
_ANSWERS = {"months": ("score", "weights"), "buyhigh": ("buy_far",), "buyavg": ("buy_average",), "keephigh": ("keep_far",),
            "keepavg": ("keep_average",), "place": ("place",), "shares": ("shares", "place", "buys"), "review": ("every",), "maxshare": ("buys",)}


@dataclass(frozen=True)
class Rules:
    """What the engine reads. Parts of a whole are fractions; 0 or None is off."""
    list: str = "nifty_500"
    first: int = 0                              # months from FIRST_BOOK
    last: int | None = None                     # the last month held, from FIRST_BOOK too; None: the last whole one on file
    shares: int = 20
    place: int = 90
    weights: tuple[float, ...] = LIVE_WEIGHTS
    score: str = "sharpe"                       # sharpe, return, calm, plain12
    skip: int = 0
    buy_near: float = 0.0
    buy_far: float | None = 0.20
    buy_average: int = 50
    keep_far: float | None = 0.20
    keep_average: int = 200
    every: int = 1
    every_days: int = 0
    counted_from: int = 0
    day_back: int = 0
    day_of_month: int = 0
    sector_part: float | None = 0.40
    sector_shares: int = 0
    cost: float = 0.003                         # a sale and its purchase, from 2010
    fee: float = 0.0                            # rupees a sale
    early_costs: bool = True
    thin: bool = False
    locked: str = "close"                       # close, day, "" (trades anyway)
    fill: str = "close"
    failed: float = 0.5
    rsi_buy: tuple[float, float] | None = None
    rsi_days: int = 14
    rsi_keep: float = 0.0
    cross: tuple[int, int] | None = None
    rise: tuple[float, float] | None = None
    twice: bool = False
    ever: float = 0.0
    ever_keep: float = 0.0
    ever_years: float = 3.0
    base_weeks: int = 0
    half: bool = False
    wild: float = 0.0
    day_jump: float = 0.0
    month_jump: float = 0.0
    stretch: float = 0.0
    traded: float = 0.0
    sectors: int = 0
    large: str = ""
    value: tuple[float, float] | None = None
    min_trade: float = 0.0
    min_part: float = 0.0
    stop: float = 0.0
    trail: float = 0.0
    trail_swings: float = 0.0
    buybacks: int | None = None
    no_gain: int = 0
    hold: int = 0
    doubled: bool = False
    halves: bool = False
    wait: int = 0
    daily: str = ""                             # "", avg, all
    buy_next: bool = False
    market: str = ""                            # "", buy, all, cash
    market_cash: float = 0.0
    market_index: str = "nifty_500"
    market_average: int = 200
    rough: float = 0.0
    parts: str = "equal"
    even: int = 6                               # 0: never
    max_share: float = 0.0                      # 0: an equal part
    buys: float = 0.0                           # a purchase between two returns to equal parts; 0: an equal part
    grow: float | None = 0.15                   # None: no limit
    amount: float = 0.0
    left: bool = False
    idle: float = 0.0
    tax_short: float = 0.208
    tax_long: float = 0.13
    exempt: float = 125_000.0

    @property
    def part(self) -> float:
        """An equal part of the money."""
        return 1 / self.shares

    @property
    def share_cap(self) -> float:
        return self.max_share or max(self.part, 0.05)

    @property
    def buy_size(self) -> float:
        return self.buys or (min(self.max_share, self.part) if self.max_share else self.part)

    @property
    def hold_cap(self) -> float:
        return 1.0 if self.grow is None else self.grow if self.grow != 0.15 else max(0.15, 2.5 / self.shares)

    @property
    def sector_cap(self) -> float | None:
        if self.sector_shares:
            return max(0.40, min(1.0, self.sector_shares * self.part))
        return self.sector_part

    @property
    def sector_slots(self) -> int | None:
        if self.sector_part is None and not self.sector_shares:
            return None
        if self.sector_shares:
            return self.sector_shares
        return max(1, int(self.sector_part / min(self.part, self.share_cap) + 1e-9))

    @property
    def between(self) -> bool:
        """Whether a sale can fall between two reviews."""
        return bool(self.stop or self.trail or self.trail_swings or self.daily)


@dataclass(frozen=True)
class Test:
    """A reader's choice as it was read: the ready set, the settings changed, the rules they make, and what does nothing in it."""
    preset: str
    changes: dict[str, str]
    rules: Rules = field(compare=False)
    idle: tuple[str, ...] = ()

    @property
    def text(self) -> str:
        return write(self.changes, self.preset)

    @property
    def key(self) -> str:
        """The same mix has the same key, however it was put together: what a kept result is filed under."""
        return ";".join(f"{f.name}={getattr(self.rules, f.name)!r}" for f in fields(Rules) if getattr(self.rules, f.name) != f.default)


_NUMBER = r"(\d+(?:\.\d+)?)"
# The numbers of a reader's own that count days, months, shares or places, by the letter before them: whole ones only. (page.js, whole())
WHOLE = {("shares", ""), ("buyavg", ""), ("place", ""), ("keepavg", ""), ("review", "d"), ("sector", "s"), ("rsidays", ""), ("base", ""), ("sectors", ""), ("skip", ""), ("buybacks", ""),
         ("nogain", ""), ("hold", ""), ("wait", ""), ("day", ""), ("day", "c"), ("start", ""), ("favg", ""), ("even", "")}
WHOLE_OF_TWO = {"cross": (0, 1), "rise": (1,)}


def own_number(s: Setting, value: str) -> tuple[int, tuple[float, ...]] | None:
    """(which of the setting's own forms the value is in, its numbers), or None; the ranges are not checked here."""
    for i, form in enumerate(s.own):
        kind = form[0]
        if kind == "month":
            m = re.fullmatch(r"(\d+)", value)
        elif kind == "weights":
            m = re.fullmatch(r"w(\d+)\.(\d+)\.(\d+)\.(\d+)\.(\d+)", value)
        elif kind == "two":
            m = re.fullmatch(_NUMBER + "-" + _NUMBER, value)
        elif kind == "pair":
            m = re.fullmatch(_NUMBER + "(?:-" + _NUMBER + ")?", value)
            if m:
                return i, (float(m[1]), float(m[2]) if m[2] else float(form[3]))
        else:
            m = re.fullmatch(re.escape(kind) + _NUMBER, value)
        if m:
            return i, tuple(float(x) for x in m.groups())
    return None


def _check(s: Setting, value: str) -> None:
    if value in s.choices:
        return
    got = own_number(s, value)
    if got is None:
        raise CannotRun(s.id, f"“{value}” is not a value of the setting “{s.id}”.")
    form, x = s.own[got[0]], got[1]
    if form[0] == "weights":
        if round(sum(x), 6) != 100:
            raise CannotRun(s.id, f"The five weights must add up to 100; they add up to {sum(x):g}.")
        return
    if form[0] == "pair":
        for n, lo, hi, which in zip(x, form[1], form[2], ("first", "second"), strict=True):
            if not lo <= n <= hi:
                raise CannotRun(s.id, f"The {which} number can go from {lo} to {hi}.")
        if any(x[i] % 1 for i in WHOLE_OF_TWO[s.id]):
            raise CannotRun(s.id, "This setting needs whole numbers.")
        if s.id == "cross" and x[0] >= x[1]:
            raise CannotRun(s.id, "The short line must be shorter than the long one.")
        return
    lo, hi = form[1], form[2]
    if any(not lo <= n <= hi for n in x):
        raise CannotRun(s.id, f"This number can go from {lo:,} to {hi:,}.")
    if (s.id, form[0]) in WHOLE and x[0] % 1:
        raise CannotRun(s.id, f"This needs a whole number from {lo:,} to {hi:,}.")
    if form[0] == "two" and x[0] >= x[1]:
        raise CannotRun(s.id, f"No share can pass: {x[0]:g} is not below {x[1]:g}.")


def parse(text: str) -> tuple[str, dict[str, str]]:
    """(ready set, {setting: value}) of an address's text. A part the page does not know raises CannotRun."""
    preset, out = "live", {}
    head, *rest = str(text).strip().split("~")
    if head != FORM:
        raise CannotRun("", "This link is not one of ours.")
    for part in rest:
        k, _, v = part.partition("_")
        if k == "set":
            if v not in PRESETS:
                raise CannotRun("", f"There is no ready set “{v}”.")
            preset = v
        elif k in SETTINGS:
            _check(SETTINGS[k], v)
            out[k] = v
        else:
            raise CannotRun("", f"There is no setting “{re.sub(r'[^a-z0-9 ]', '', k)}”.")
    return preset, out


def write(changes: Mapping[str, str], preset: str = "live") -> str:
    return "~".join([FORM, *([f"set_{preset}"] if preset != "live" else []), *(f"{k}_{changes[k]}" for k in SETTINGS if k in changes)])


def _pair(value: str, s: str) -> tuple[float, ...]:
    return own_number(SETTINGS[s], value)[1]


def sold_below(shares: int) -> int:
    """The place a share is sold below when the reader names none: four and a half times the number of shares, as it was tested."""
    return TESTED_PLACE.get(shares, int(4.5 * shares + .5))


def _percent(text: str) -> float:
    return round(float(text) / 100, 8)


def _numbers(v: Mapping[str, str], preset: str) -> dict:
    """The fields of Rules that `v` (every setting, its value) stands for."""
    size = LISTS[v["list"]][1]
    shares = (20 if v["list"] in ("n500", "n1000") else max(5, round(size * .04))) if v["shares"] == "auto" else \
        max(1, round(size * _percent(v["shares"][1:]))) if v["shares"][0] == "p" else int(float(v["shares"]))
    o = dict(list=LISTS[v["list"]][0], first=int(v["from"]), last=int(v["to"]) - 1 if v.get("to") else None, shares=shares,
             place=sold_below(shares) if v["place"] == "auto" else int(float(v["place"])))
    if v["months"] == "calm":
        o["score"] = "calm"
    else:
        w = MONTHS.get(v["months"]) or tuple(x / 100 for x in own_number(SETTINGS["months"], v["months"])[1])
        o |= dict(weights=tuple(float(x) for x in w), score="sharpe" if v["divide"] == "on" else "return")
    if v["buyhigh"] == "off":
        o["buy_far"] = None
    else:
        near, far = (_percent(x) for x in v["buyhigh"].split("-"))
        o |= dict(buy_near=near, buy_far=far)
    o["buy_average"] = 0 if v["buyavg"] == "off" else int(float(v["buyavg"]))
    o["keep_far"] = None if v["keephigh"] == "off" else _percent(v["keephigh"])
    o["keep_average"] = 0 if v["keepavg"] == "off" else int(float(v["keepavg"]))
    if v["review"][0] == "d":
        o["every_days"] = int(float(v["review"][1:]))
    else:
        o["every"] = int(v["review"])
    if v["sector"] == "off":
        o["sector_part"] = None
    elif v["sector"][0] == "s":
        o["sector_shares"] = int(float(v["sector"][1:]))
    else:
        o["sector_part"] = _percent(v["sector"])
    o["cost"] = _percent(v["cost"])
    if v["charges"][0] == "b":
        o["cost"] = LAW_CHARGES + 2 * _percent(v["charges"][1:])
    elif v["charges"][0] == "f":
        o |= dict(cost=LAW_CHARGES, fee=float(v["charges"][1:]))
    o |= dict(locked={"close": "close", "day": "day", "any": ""}[v["locked"]], early_costs=v["early"] == "on", thin=v["thin"] == "on",
              failed=_percent(v["fail"]), fill=v["fill"], rsi_days=int(float(v["rsidays"])))
    if v["rsi"] == "L55":
        o |= dict(rsi_buy=(55.0, 100.0), rsi_days=126)
    elif v["rsi"] != "off":
        o["rsi_buy"] = tuple(float(x) for x in v["rsi"].split("-"))
    if v["cross"] != "off":
        o["cross"] = (50, 200) if v["cross"] == "on" else tuple(int(x) for x in _pair(v["cross"], "cross"))
    if v["rise"] != "off":
        up, months = _pair(v["rise"], "rise")
        o["rise"] = (up / 100, months)
    for k, name in (("twice", "twice"), ("half", "half"), ("dbl", "doubled"), ("halves", "halves"), ("next", "buy_next"), ("left", "left")):
        o[name] = v[k] == "on"
    for k, name in (("ever", "ever"), ("everkeep", "ever_keep"), ("wild", "wild"), ("dayjump", "day_jump"), ("monthjump", "month_jump"), ("stretch", "stretch"), ("traded", "traded"),
                    ("stop", "stop"), ("rough", "rough")):
        o[name] = 0.0 if v[k] == "off" else _percent(v[k])
    for k, name in (("base", "base_weeks"), ("sectors", "sectors"), ("nogain", "no_gain"), ("hold", "hold"), ("wait", "wait"), ("even", "even")):
        o[name] = 0 if v[k] == "off" else int(float(v[k]))
    o["ever_years"] = float(v["everyears"])
    o["rsi_keep"] = 0.0 if v["rsikeep"] == "off" else float(v["rsikeep"])
    if v["large"] != "off":
        o["large"] = LISTS[v["large"]][0]
    if v["value"] != "off":
        o["value"] = _pair(v["value"], "value")
    if v["mintrade"] != "off":
        o["min_part" if v["mintrade"][0] == "m" else "min_trade"] = float(v["mintrade"].lstrip("m"))
    o["skip"] = 0 if v["skip"] == "off" else int(float(v["skip"]))
    if v["trail"] != "off":
        o |= dict(trail_swings=float(v["trail"][1:])) if v["trail"][0] == "v" else dict(trail=_percent(v["trail"]))
    o["buybacks"] = None if v["buybacks"] == "off" else int(float(v["buybacks"]))
    if v["day"][0] == "c":
        o["day_of_month"] = int(float(v["day"][1:]))
    else:
        o["day_back"] = int(float(v["day"]))
    o |= dict(counted_from=int(float(v["start"])), daily="" if v["daily"] == "off" else v["daily"])
    if v["filter"] in ("buy", "all"):
        o["market"] = v["filter"]
    elif v["filter"] != "off":
        o |= dict(market="cash", market_cash=.5 if v["filter"] == "half" else _percent(v["filter"][1:]))
    o |= dict(market_index=LISTS[v["fidx"]][0], market_average=int(float(v["favg"])), parts=v["parts"],
              max_share=0.0 if v["maxshare"] == "auto" else _percent(v["maxshare"]), grow=None if v["grow"] == "off" else _percent(v["grow"]),
              amount=0.0 if v["amount"] == "off" else float(v["amount"]), idle=_percent(v["idle"]),
              tax_short=_percent(v["taxs"]), tax_long=_percent(v["taxl"]), exempt=float(v["exempt"]) * 1e5)
    return o


TESTED_PLACE = {5: 22, 25: 112}              # a half rounded down there
LAW_CHARGES = 0.0022        # of a sale and its purchase: securities tax 0.2, stamp 0.015, exchange, SEBI and GST on them


def make(changes: Mapping[str, str] | None = None, preset: str = "live") -> Test:
    """The choice as `Rules`, or CannotRun with the reason."""
    changes = dict(changes or {})
    for k, x in changes.items():
        if k not in SETTINGS:
            raise CannotRun("", f"There is no setting “{k}”.")
        _check(SETTINGS[k], x)
    v = {k: s.default for k, s in SETTINGS.items()} | {"to": ""} | PRESETS[preset] | changes
    o = _numbers(v, preset)
    own = dict(OWN_WAY.get(preset, {}))
    for k in changes:
        for name in _ANSWERS.get(k, ()):
            own.pop(name, None)
    if "shares" in own and v["list"] != "n500":
        own.pop("shares"), own.pop("place", None)
    rules = Rules(**(o | own))
    first = max(rules.first, LISTS[v["list"]][2])
    rules = replace(rules, first=first)
    _possible(v, rules, changes)
    return Test(preset, changes, rules, tuple(_does_nothing(v, changes)))


TOO_SHORT = "The test needs at least twelve months."


def long_enough(t: Test, last: pd.Timestamp) -> None:
    """CannotRun when the months to `last`, the last day on file, are too few: the same bound as for a last month that was named (`_possible`)."""
    through = (pd.Period(last, "M") - FIRST_BOOK).n
    if (through if t.rules.last is None else min(through, t.rules.last)) - t.rules.first < SHORTEST - 1:
        late = [k for k in LISTS if LISTS[k][0] == t.rules.list and LISTS[k][2] == t.rules.first]
        raise CannotRun("list" if late else "from", f"{TOO_SHORT} This index’s list begins in {FIRST_BOOK + t.rules.first:%B %Y}." if late else TOO_SHORT)


def _possible(v: Mapping[str, str], r: Rules, changes: Mapping[str, str]) -> None:
    if r.last is not None:
        if r.first >= r.last:
            raise CannotRun("from", "The first month comes after the last, or the index starts later than your last month.")
        if r.last - r.first < SHORTEST - 1:
            raise CannotRun("from", TOO_SHORT)
    if r.place < r.shares:
        raise CannotRun("place", f"It would sell what it has just bought: {r.shares} shares are bought, and all below place {r.place} are sold.")
    if r.rsi_buy and r.rsi_keep and v["rsi"] != "L55" and r.rsi_buy[1] <= r.rsi_keep:
        raise CannotRun("rsi", f"It would sell what it has just bought: bought at an RSI of at most {r.rsi_buy[1]:g}, sold below {r.rsi_keep:g}.")
    if (r.large, r.list) in {("nifty_50", "nifty_50"), ("nifty_100", "nifty_50"), ("nifty_100", "nifty_100"), ("nifty_100", "nifty_next_50")}:
        raise CannotRun("large", "No share is left: the index holds only the companies this setting takes out.")


def _does_nothing(v: Mapping[str, str], changes: Mapping[str, str]) -> list[str]:
    """The settings changed that need another one to do anything."""
    stops = v["stop"] != "off" or v["trail"] != "off"
    needs = {"buybacks": stops, "left": v["amount"] != "off", "fidx": v["filter"] != "off", "favg": v["filter"] != "off",
             "rsidays": v["rsi"] not in ("off", "L55") or v["rsikeep"] != "off", "start": v["review"] != "1" and v["review"][0] != "d",
             "next": stops or v["daily"] != "off", "everyears": v["ever"] != "off" or v["everkeep"] != "off", "thin": True}
    return [k for k in changes if k in needs and not needs[k] and changes[k] != SETTINGS[k].default]


def read(text: str) -> Test:
    """The test an address asks for."""
    preset, changes = parse(text)
    return make(changes, preset)
