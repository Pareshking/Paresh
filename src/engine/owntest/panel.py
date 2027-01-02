"""One list's prices and everything a review reads from them, worked out once and kept between runs (S388).

A `Panel` is a list of shares from its first price to its last: every start month reads the same one, so a second test of the same
list scores nothing again. The figures come from the engine's own functions (backtester, calendar_momentum), so a rank here is the
rank of the live rules (tests/test_own_test_engine.py holds the two together); only the settings the engine lacks are worked out here.

Every reading is a row of an array: `at` are the rows of the reviews, and nothing after a review's row is read for it.
"""
from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Mapping
from typing import Any

import numpy as np
import pandas as pd

from src.engine import index_universe as iu
from src.engine import rebalance_calendar as rc
from src.core.config import DAYS_PER_YEAR
from src.engine.backtester import (EMA_MIN_PRINTS, EMA_WARMUP_FROM, GAP_RETURNS_FROM, HIGH_52W_MIN_OBSERVATIONS, SAME_COMPANY, _calendar_period_sharpe,
                                   _rolling_high_at, _warmup_cutoff_rows)
from src.engine.calendar_momentum import (_winsorise_z_matrix, anchor_frame, daily_log_returns, gap_log_returns,
                                          rolling_year, winsorised_z, year_window_start)
from src.engine.owntest.settings import FIRST_BOOK, WINDOWS, Rules

MONTH = 21                          # sessions
SWING_DAYS, SWING_MIN = 126, 60     # a share's swings: the last 126 days, 60 at least
CALM_DAYS, CALM_MIN = 252, 200      # for "the calmest first"
RISE_SECTORS, SECTOR_MIN = 6, 3     # months a sector's rise is read over; the shares a sector needs
VALUE_DAYS, VALUE_MIN = 60, 30
USUAL_DAYS, USUAL_MIN = 20, 15      # the site's own traded value a day (liquidity.WINDOW)
WHOLE_LIFE = 5                      # a share first dealt in later than this row of the file has its whole life on file (backtester.ath_history)
MARKET_MIN = 100
OPENS_LEAST = .5                    # of a day's shares with a price must have a first price too, or the day is not in the file of opens
AT_ONCE = 500                       # reviews whose five spans are held at a time: a look every day since 1999 is 6,900 of them, 290 MB
# NSE writes two sectors in two ways; counted as two, a book can hold more of one than its limit. Joined here only, so no live book moves.
ONE_SECTOR = {"Oil Gas & Consumable Fuels": "Oil, Gas & Consumable Fuels",
              "Media Entertainment & Publication": "Media, Entertainment & Publication"}


class Missing(ValueError):
    """A setting reads a file that is not at hand. Said on the page, never skipped."""


class _Opens:
    """Opening prices, worked out as they are asked for: `part` of the close, 43 MB, in place of a second table of 86."""

    def __init__(self, part: np.ndarray, close: np.ndarray):
        self.part, self.close = part, close

    def __getitem__(self, at):
        close = self.close[at]
        x = self.part[at] * close
        return np.where(np.isfinite(x), x, close)[()]


class _Line:
    """pandas' exponential mean (`ewm`) of every share, carried on from the last evening asked for. A test that puts the money of a
    sale to work the next day asks for one evening after another: the whole table anew for each of them took minutes (S385)."""

    def __init__(self, alpha: float, adjust: bool, least: int, row: Callable[[int], np.ndarray]):
        self.keep, self.new, self.adjust, self.least, self.row = 1.0 - alpha, 1.0 if adjust else alpha, adjust, least, row
        self.i = -1

    def on(self, i: int) -> np.ndarray:
        if self.i < 0 or i < self.i:
            self.i, self.mean = 0, self.row(0).astype("float64")
            self.weight, self.seen = np.ones(len(self.mean)), np.isfinite(self.mean).astype(int)
        for k in range(self.i + 1, i + 1):
            x, begun = self.row(k), ~np.isnan(self.mean)
            there = ~np.isnan(x)
            self.seen += there
            self.weight[begun] *= self.keep
            on = begun & there
            old, was, now = self.weight[on], self.mean[on], x[on]
            self.mean[on] = np.where(was == now, was, (old * was + self.new * now) / (old + self.new))
            self.weight[on] = old + self.new if self.adjust else 1.0
            first = there & ~begun
            self.mean[first] = x[first]
        self.i = i
        return np.where(self.seen >= self.least, self.mean, np.nan)


class Panel:
    def __init__(self, prices: pd.DataFrame, membership: Mapping[str, Any] | None, sectors: Mapping[str, str], *, gate: pd.DataFrame | None = None,
                 sector_before: Mapping[str, Mapping[str, str]] | None = None, levels: Callable[[str], pd.Series | None] | None = None,
                 large: Callable[[str], Mapping[str, Any] | None] | None = None, tables=None, value: Callable[[], pd.DataFrame | None] | None = None,
                 caps: Callable[[Panel], pd.DataFrame | None] | None = None, opens: Callable[[Panel], np.ndarray | None] | None = None,
                 join_labels: bool = True, keep: int = 160_000_000):
        """`prices`: adjusted closes (early_history.period_rules' before 2010), a column a share. `gate`: which shares may be bought.
        The callables fetch what only some settings read: an index's level, a list, traded value in crore, company values, and each
        day's first price as a part of its close (own_test_tables.open_parts)."""
        self.dates = pd.DatetimeIndex(prices.index).as_unit("ns")
        self.cols = pd.Index(prices.columns.astype(str))
        self.px = np.array(prices.to_numpy(dtype="float64"), order="C")        # one block: a frame in pieces costs ten times the time
        self.frame = pd.DataFrame(self.px, index=self.dates, columns=self.cols, copy=False)
        self.ff = self.frame.ffill().to_numpy()
        self.gate = None if gate is None else gate.reindex(index=prices.index, columns=prices.columns).fillna(False).to_numpy(dtype=bool)
        self.membership, self.tables = membership, tables
        self._levels, self._large, self._value, self._caps, self._opens = levels, large, value, caps, opens
        one = (lambda s: ONE_SECTOR.get(s, s)) if join_labels else (lambda s: s)
        self.sectors = {c: one(sectors.get(c, "Other")) for c in self.cols}
        self.names, codes = np.unique([self.sectors[c] for c in self.cols], return_inverse=True)
        self.sector = codes.astype(np.int32)
        self._before = sorted(((pd.Timestamp(d), {**self.sectors, **{k: one(v) for k, v in m.items()}}) for d, m in (sector_before or {}).items() if m))
        self.same = np.array([c in SAME_COMPANY for c in self.cols])
        self._warm = _warmup_cutoff_rows(self.frame, EMA_MIN_PRINTS)
        self._log = self._gap = self._anchor = None
        self._kept: OrderedDict[tuple, Any] = OrderedDict()
        self._room, self._keep = 0, keep
        self.beat: Callable[[], None] | None = None                 # asks whether the reader is still there; may raise (results.own_run)
        self._masks: dict = {}
        self._long: dict[tuple, Any] = {}
        self.lock = None if tables is None else tables.lock_grid(self.dates, self.cols)
        self.traded = np.isfinite(self.px)
        self.first = self.traded.argmax(axis=0)                     # the row of a share's first price
        self._ever: tuple[int, np.ndarray] = (0, np.full(len(self.cols), np.nan))

    # ── what is kept between runs ─────────────────────────────────────────────

    def _hold(self, key: tuple, make: Callable[[], np.ndarray]) -> np.ndarray:
        """The array under `key`, worked out at its first use; the oldest are dropped when they pass `keep` bytes."""
        if key in self._kept:
            self._kept.move_to_end(key)
            return self._kept[key]
        got = make()
        self._kept[key] = got
        self._room += getattr(got, "nbytes", 0)
        while self._room > self._keep and len(self._kept) > 1:
            _, old = self._kept.popitem(last=False)
            self._room -= getattr(old, "nbytes", 0)
        return got

    @property
    def log(self) -> np.ndarray:
        if self._log is None:
            self._log = daily_log_returns(self.frame).to_numpy()
        return self._log

    @property
    def anchor(self) -> np.ndarray:
        if self._anchor is None:
            self._anchor = anchor_frame(self.frame).to_numpy()
        return self._anchor

    def rest(self) -> None:
        """Drop what only a first scoring needs."""
        self._log = self._gap = self._anchor = None
        self._long.clear()

    # ── the days ──────────────────────────────────────────────────────────────

    def last_book(self) -> int:
        """The last whole month on file, in months from FIRST_BOOK; the file's month itself once its last session is in."""
        end = self.dates[-1]
        month = end.to_period("M")
        return (month - FIRST_BOOK).n - (0 if rc.closes_month(end) else 1)

    def month_ends(self) -> np.ndarray:
        """Every month's review row: the session before its last, whose order fills at the month's last close (S245)."""
        return np.array(rc.signal_positions(self.dates, 0, rc.THROUGHOUT), dtype=int)

    def days(self, r: Rules, end: pd.Timestamp | None = None) -> tuple[np.ndarray, int, list[pd.Timestamp]]:
        """(the review rows, the last row counted, the day whose list each review reads)."""
        months = self.month_ends()
        book = np.array([(rc.book_month(self.dates[i]) - FIRST_BOOK).n for i in months])
        if end is not None:
            last = int(self.dates.searchsorted(pd.Timestamp(end), side="right")) - 1
            stop = (self.dates[last].to_period("M") - FIRST_BOOK).n
        else:
            stop = self.last_book() if r.last is None else min(r.last, self.last_book())
            last = int(self.dates.searchsorted((FIRST_BOOK + stop).end_time, side="right")) - 1
        own = months[(book >= r.first) & (book <= stop)]
        if not len(own):
            raise Missing("there are no prices for these months")
        if r.every_days:
            at = np.arange(own[0], last, r.every_days)
            return at, last, [self.dates[i] for i in at]
        if r.day_of_month:
            at = []
            for m in (FIRST_BOOK + k - 1 for k in range(r.first, stop + 1)):
                i = int(self.dates.searchsorted(m.start_time + pd.Timedelta(days=r.day_of_month - 1)))
                if i < len(self.dates) and self.dates[i].to_period("M") == m:
                    at.append(i)
            at = np.array(at, dtype=int)
            return at[at + 1 < last], last, [self.dates[i] for i in at[at + 1 < last]]
        at = own - r.day_back
        fit = at + self.lag(r) < last
        at, own = at[fit], own[fit]
        if r.day_back:
            return at, last, [self.dates[i] for i in at]
        return at, last, [rc.member_day(self.dates[i], rc.THROUGHOUT) for i in own]

    @staticmethod
    def lag(r: Rules) -> int:
        """Sessions from the evening a review ranks on to its orders: the next one, or the one after."""
        return 1 if r.fill == "close" else 2

    # ── the lists ─────────────────────────────────────────────────────────────

    def members(self, at: np.ndarray, days: list[pd.Timestamp]) -> np.ndarray:
        """Who is on the list, a row a review."""
        from src.engine.backtester import _index_mask

        key = ("list", _tag(at, days))
        return self._hold(key, lambda: np.array([(lambda m: np.ones(len(self.cols), bool) if m is None else m.to_numpy(dtype=bool))(
            _index_mask(self.membership, self.frame.columns, d, self._masks)) for d in days]))

    def in_large(self, name: str, at: np.ndarray, days: list[pd.Timestamp]) -> np.ndarray:
        from src.engine.backtester import _index_mask

        def make():
            history = None if self._large is None else self._large(name)
            memo: dict = {}
            rows = [_index_mask(history, self.frame.columns, d, memo) for d in days]
            if history is None or all(x is None for x in rows):
                raise Missing(f"the list of the {iu.INDICES.get(name, name)}")
            blank = np.zeros(len(self.cols), bool)          # before the list begins nothing is left out
            return np.array([blank if x is None else x.to_numpy(dtype=bool) for x in rows])
        return self._hold(("large", name, _tag(at, days)), make)

    def sector_map(self, day: pd.Timestamp) -> Mapping[str, str]:
        for since, labels in self._before:
            if day < since:
                return labels
        return self.sectors

    # ── the scores ────────────────────────────────────────────────────────────

    def windows(self, at: np.ndarray, days: list[pd.Timestamp], skip: int, metric: str) -> np.ndarray:
        """The five spans' scores among the list's shares, [span, review, share], as backtester._signal_scores reads them."""
        return self._hold(("z", skip, metric, _tag(at, days)), lambda: self._spans(at, self.members(at, days), skip, metric))

    def _spans(self, at: np.ndarray, who: np.ndarray, skip: int, metric: str) -> np.ndarray:
        out = np.full((len(WINDOWS), len(at), len(self.cols)), np.nan)
        ends = [max(int(i) - skip, 0) for i in at]
        for q, (i, j) in enumerate(zip(at, ends, strict=True)):
            if self.beat is not None and q % 12 == 0:
                self.beat()
            first = year_window_start(self.dates, j, months=max(WINDOWS) + 1)
            rows, w = slice(first, j + 1), np.flatnonzero(who[q])
            gap = self.dates[i].normalize() >= pd.Timestamp(GAP_RETURNS_FROM)
            if gap and self._gap is None:
                self._gap = gap_log_returns(self.frame).to_numpy()
            p, a, ret = (pd.DataFrame(x[rows][:, w], index=self.dates[rows]) for x in (self.px, self.anchor, self._gap if gap else self.log))
            for n, months in enumerate(WINDOWS):
                raw, _ = _calendar_period_sharpe(p, ret, j - first, months, prices_anchor=a, metric=metric)
                out[n, q, w] = winsorised_z(raw).to_numpy()
        return out

    def score(self, r: Rules, at: np.ndarray, days: list[pd.Timestamp]) -> np.ndarray:
        """What each review ranks on, [review, share]; blank for a share off the list."""
        if r.score == "plain12":
            back = np.maximum(at - 252, 0)
            with np.errstate(invalid="ignore", divide="ignore"):
                s = self.ff[at - MONTH] / self.ff[back] - 1
            s[at < 252] = np.nan
        elif r.score == "calm":
            s = -self.swings(at, CALM_DAYS, CALM_MIN, carried=True)
        elif len(at) <= AT_ONCE:
            s = _weighed(self.windows(at, days, r.skip, r.score), r.weights)
        else:                               # a part of the reviews after another: kept is what they weigh to, not the spans
            def make():
                who, out = self.members(at, days), np.empty((len(at), len(self.cols)))
                for k in range(0, len(at), AT_ONCE):
                    part = slice(k, k + AT_ONCE)
                    out[part] = np.where(who[part], _weighed(self._spans(at[part], who[part], r.skip, r.score), r.weights), np.nan)
                self._log = self._gap = self._anchor = None     # 160 MB only a scoring reads, and the rules ask for as much next
                return out
            return self._hold(("score", r.score, r.skip, tuple(r.weights), _tag(at, days)), make)
        return np.where(self.members(at, days), s, np.nan)

    # ── readings a rule asks for, a row a review ──────────────────────────────

    def average(self, span: int, at: np.ndarray) -> np.ndarray:
        """The average line (the engine's: exponential, from the first price on file), blank for a share with under 30 prices."""
        def make():
            if len(at) == 1:
                out = self._line(("average on", span), lambda: _Line(1 / (1 + (span - 1) / 2), True, 1, self.px.__getitem__)).on(int(at[0]))[None, :]
            else:
                out = np.empty((len(at), len(self.cols)))
                for a in range(0, len(self.cols), 256):      # a part of the shares at a time: the whole table is another 66 MB
                    out[:, a:a + 256] = self.frame.iloc[:, a:a + 256].ewm(span=span).mean().to_numpy()[at]
            late = self.dates[at].normalize() >= pd.Timestamp(EMA_WARMUP_FROM)
            out[late] = np.where(self._warm[None, :] <= at[late, None], out[late], np.nan)
            return out
        return self._hold(("average", span, _tag(at)), make)

    def _line(self, key: tuple, make: Callable[[], Any]) -> Any:
        if key not in self._long:
            self._long[key] = make()
        return self._long[key]

    def one_average(self, span: int, j: int) -> np.ndarray:
        """One share's average line, every day."""
        key = ("line", span, j)
        if key not in self._long:
            self._long[key] = self.frame.iloc[:, j].ewm(span=span).mean().to_numpy()
        return self._long[key]

    def high(self, at: np.ndarray) -> np.ndarray:
        return self._hold(("high", _tag(at)), lambda: np.array([_rolling_high_at(self.frame, int(i)).to_numpy() for i in at]))

    def swings(self, at: np.ndarray, days: int = SWING_DAYS, least: int = SWING_MIN, carried: bool = False) -> np.ndarray:
        """The standard deviation of a day's move over the last `days`; blank under `least` moves. `carried`: a day without a
        trade counts as no move and the deviation is the sample's, as the study's calmest shares were ranked."""
        def make():
            out = np.full((len(at), len(self.cols)), np.nan)
            for q, i in enumerate(at):
                a = max(int(i) - days + 1, 1)
                with np.errstate(invalid="ignore", divide="ignore"):
                    x = np.log(self.ff[a:i + 1] / self.ff[a - 1:i]) if carried else np.log(self.px[a:i + 1] / self.px[a - 1:i])
                ok = np.isfinite(x)
                n = ok.sum(0)
                x = np.where(ok, x, 0.0)
                with np.errstate(invalid="ignore", divide="ignore"):
                    mean = x.sum(0) / n
                    sd = np.sqrt((np.where(ok, x - mean, 0.0) ** 2).sum(0) / (n - 1 if carried else n))
                out[q] = np.where(n >= least, sd, np.nan)
            return out
        return self._hold(("swings", days, carried, _tag(at)), make)

    def rsi(self, days: int, at: np.ndarray) -> np.ndarray:
        def make():
            if len(at) == 1:
                px = self.px                                 # not `self`: kept in the panel's own store it would keep the panel, 570 MB, when it is let go

                def move(k: int) -> np.ndarray:
                    return px[k] - px[k - 1] if k else np.full(px.shape[1], np.nan)
                up = self._line(("rises", days), lambda: _Line(1 / days, False, days, lambda k: np.maximum(move(k), 0))).on(int(at[0]))
                down = self._line(("falls", days), lambda: _Line(1 / days, False, days, lambda k: np.maximum(-move(k), 0))).on(int(at[0]))
                with np.errstate(invalid="ignore", divide="ignore"):
                    return (100 - 100 / (1 + up / down)).astype("float32")[None, :]
            out = np.empty((len(at), len(self.cols)), "float32")
            for a in range(0, len(self.cols), 256):
                out[:, a:a + 256] = rsi(self.frame.iloc[:, a:a + 256], days).to_numpy()[at]
            return out
        return self._hold(("rsi", days, _tag(at)), make)

    def rise(self, sessions: int, at: np.ndarray) -> np.ndarray:
        with np.errstate(invalid="ignore", divide="ignore"):
            return self.ff[at] / self.ff[np.maximum(at - sessions, 0)] - 1

    def day_move(self, at: np.ndarray) -> np.ndarray:
        """The largest move of one day in the last 21, up or down, as a part of the price."""
        def make():
            out = np.full((len(at), len(self.cols)), np.nan)
            for q, i in enumerate(at):
                a = max(int(i) - MONTH + 1, 1)
                with np.errstate(invalid="ignore", divide="ignore"):
                    x = np.abs(np.log(self.ff[a:i + 1] / self.ff[a - 1:i]))
                out[q] = np.expm1(np.where(np.isfinite(x), x, 0.0).max(0))
            return out
        return self._hold(("move", _tag(at)), make)

    def _held_to_it(self, years: float, i: int) -> np.ndarray:
        """Whose highest close on file is its highest ever, by the day of row `i`: all of its life is on file, or it has the years asked for."""
        return (self.first > WHOLE_LIFE) | ((self.dates[i] - self.dates[self.first]).days.to_numpy() >= years * DAYS_PER_YEAR)

    def ever(self, at: np.ndarray, years: float) -> np.ndarray:
        """The highest close on file, blank for a share that is not held to it yet (backtester.ath_trusted): it may have stood higher before the file begins."""
        def make():
            out, high, read = np.empty((len(at), len(self.cols))), np.full(len(self.cols), np.nan), 0
            for q, i in enumerate(at):
                if i + 1 > read:
                    high = np.fmax(high, np.fmax.reduce(self.px[read:i + 1], axis=0))
                    read = int(i) + 1
                out[q] = np.where(self._held_to_it(years, int(i)), high, np.nan)
            return out
        return self._hold(("ever", years, _tag(at)), make)

    def ever_daily(self, a: int, b: int, years: float) -> np.ndarray:
        """The same for each day of rows a..b-1; asked for in the order of the days, so what was read before is not read again."""
        read, high = self._ever if self._ever[0] <= a else (0, np.full(len(self.cols), np.nan))
        if a > read:
            high = np.fmax(high, np.fmax.reduce(self.px[read:a], axis=0))
        self._ever = (a, high)
        out = np.fmax.accumulate(np.vstack([high[None, :], self.px[a:b]]), axis=0)[1:]
        for q, i in enumerate(range(a, b)):
            out[q, ~self._held_to_it(years, i)] = np.nan
        return out

    def rested(self, weeks: int, at: np.ndarray) -> np.ndarray:
        """A new high, a rest, up again: the year's highest close is at least `weeks` old, the share has since closed under its
        200-day average, and in the last 21 days it has come back above it."""
        def make():
            out, over = np.zeros((len(at), len(self.cols)), bool), self._line(("over 200",), self._over_200)
            for q, i in enumerate(at):
                f = year_window_start(self.dates, int(i))
                x = np.where(np.isfinite(self.ff[f:i + 1]), self.ff[f:i + 1], -np.inf)
                top = len(x) - 1 - np.argmax(x[::-1], axis=0)                  # the last day the year's high was reached
                age = len(x) - 1 - top
                under = ~over[f:i + 1]
                since = np.arange(len(x))[:, None] > top
                back = under[max(len(x) - MONTH - 1, 0):-1].any(0) if len(x) > 1 else np.zeros(x.shape[1], bool)
                out[q] = over[i] & (age >= 5 * weeks) & (under & since).any(0) & back
            return out
        return self._hold(("rested", weeks, _tag(at)), make)

    def _over_200(self) -> np.ndarray:
        """Whether a share stands over its 200-day average, every day: kept, 11 MB, as one evening asks for it after another."""
        out = np.empty(self.ff.shape, bool)
        for a in range(0, len(self.cols), 256):
            with np.errstate(invalid="ignore"):
                out[:, a:a + 256] = self.ff[:, a:a + 256] > self.frame.iloc[:, a:a + 256].ewm(span=200).mean().to_numpy()
        return out

    def strong_sectors(self, n: int, at: np.ndarray, days: list[pd.Timestamp]) -> np.ndarray:
        """The shares of the `n` sectors whose members on the list rose most in six months, on average."""
        rise, who = self.rise(RISE_SECTORS * MONTH, at), self.members(at, days)
        out = np.zeros(rise.shape, bool)
        for q in range(len(at)):
            ok = who[q] & np.isfinite(rise[q])
            count = np.bincount(self.sector[ok], minlength=len(self.names))
            total = np.bincount(self.sector[ok], weights=rise[q][ok], minlength=len(self.names))
            with np.errstate(invalid="ignore", divide="ignore"):
                mean = np.where(count >= SECTOR_MIN, total / count, -np.inf)
            best = [g for g in np.argsort(-mean, kind="stable")[:n] if np.isfinite(mean[g])]
            out[q] = np.isin(self.sector, best)
        return out

    def _worth(self) -> np.ndarray:
        """Traded value in crore, a row a session."""
        if ("value",) not in self._long:
            v = None if self._value is None else self._value()
            if v is None:
                raise Missing("traded value")
            self._long[("value",)] = v.reindex(index=self.dates, columns=self.cols).to_numpy("float32")
        return self._long[("value",)]

    def value_middle(self, at: np.ndarray, share: bool = False) -> np.ndarray:
        """The median traded value of the last 60 days, in crore; `share`: in rupees of every million dealt."""
        def make():
            v, out = self._worth(), np.full((len(at), len(self.cols)), np.nan)
            whole = self.tables.turnover() if share and self.tables is not None else None
            if share and whole is None:
                raise Missing("all of a day's trading")
            if share:
                whole = whole.reindex(self.dates).to_numpy()[:, None]
            for q, i in enumerate(at):
                rows = slice(max(int(i) - VALUE_DAYS + 1, 0), i + 1)
                x = v[rows].astype("float64")
                if share:
                    x = np.nan_to_num(x) / whole[rows] * 1e6
                out[q] = _middle(x, VALUE_MIN)
            return out
        return self._hold(("value", share, _tag(at)), make)

    def value_usual(self, at: np.ndarray) -> np.ndarray:
        """The mean traded value of the last 20 days, in crore (the site's floor, liquidity.average_traded_value)."""
        def make():
            v, out = self._worth(), np.full((len(at), len(self.cols)), np.nan)
            for q, i in enumerate(at):
                x = v[max(int(i) - USUAL_DAYS + 1, 0):i + 1].astype("float64")
                n = np.isfinite(x).sum(0)
                with np.errstate(invalid="ignore", divide="ignore"):
                    out[q] = np.where(n >= USUAL_MIN, np.nansum(x, 0) / n, np.nan)
            return out
        return self._hold(("usual", _tag(at)), make)

    def company_value(self, at: np.ndarray) -> np.ndarray:
        def table() -> np.ndarray:
            v = None if self._caps is None else self._caps(self)
            if v is None:
                raise Missing("the companies' values")
            return v.reindex(columns=self.cols).to_numpy()
        # one evening after another: the table is kept (44 MB) and not made anew for each
        return self._hold(("company", _tag(at)), lambda: (self._line(("company",), table) if len(at) == 1 else table())[at].astype("float64"))

    def ratio(self) -> np.ndarray:
        """Printed over adjusted price, every day."""
        if self.tables is None:
            raise Missing("the prices as printed")
        if "ratio" not in self._masks:
            self._masks["ratio"] = self.tables.ratio(self.px, self.dates, self.cols)
        return self._masks["ratio"]

    def open_prices(self, rows: np.ndarray) -> _Opens:
        """The day's first price on the closes' basis, read as an array; the close where a share has none on file. `rows`: the days of the
        orders. A day on which most shares have none is not in the file, and the test is not run: it would be one at the close, unsaid."""
        def part() -> np.ndarray:
            o = None if self._opens is None else self._opens(self)
            if o is None:
                raise Missing("opening prices")
            return o
        o = self._hold(("open",), part)                 # let go with the oldest readings when the room is needed
        for t in rows:
            if np.isfinite(o[t, self.traded[t]]).mean() < OPENS_LEAST:
                raise Missing(f"opening prices of {self.dates[t].day} {self.dates[t]:%B %Y}")
        return _Opens(o, self.ff)

    def level(self, name: str) -> np.ndarray:
        """An index's close on every session, the last one carried; blank before its first."""
        x = None if self._levels is None else self._levels(name)
        if x is None or not len(x.dropna()):
            raise Missing(f"the {iu.INDICES.get(name, 'index')}'s closes")
        x = pd.to_numeric(x, errors="coerce").dropna()
        return x.reindex(self.dates.union(x.index)).ffill().reindex(self.dates).to_numpy()

    def market_up(self, name: str, days: int) -> np.ndarray:
        """Each day, whether the index closed above its average; so before the average can be read."""
        level = pd.Series(self.level(name))
        mean = level.ewm(span=days, min_periods=min(MARKET_MIN, days)).mean()
        return ((level > mean) | mean.isna()).to_numpy()

    # ── every day at once, for a sale the day after any rule breaks ───────────

    def _whole(self, key: tuple, make: Callable[[pd.DataFrame], pd.DataFrame]) -> np.ndarray:
        """A reading of every share on every day, in half the usual precision to save room; dropped by `rest`."""
        if key not in self._long:
            out = np.empty(self.px.shape, "float32")
            for a in range(0, len(self.cols), 256):
                out[:, a:a + 256] = make(self.frame.iloc[:, a:a + 256]).to_numpy()
            self._long[key] = out
        return self._long[key]

    def long_average(self, span: int) -> np.ndarray:
        return self._whole(("average", span), lambda x: x.ewm(span=span).mean())

    def long_rsi(self, days: int) -> np.ndarray:
        return self._whole(("rsi", days), lambda x: rsi(x, days))

    def long_high(self) -> np.ndarray:
        return self._whole(("high",), lambda x: rolling_year(x, HIGH_52W_MIN_OBSERVATIONS).max())

    def members_daily(self, rows: np.ndarray) -> np.ndarray:
        from src.engine.backtester import _index_mask

        return np.array([(lambda m: np.ones(len(self.cols), bool) if m is None else m.to_numpy(dtype=bool))(
            _index_mask(self.membership, self.frame.columns, self.dates[i], self._masks)) for i in rows])

    def score_daily(self, r: Rules, rows: np.ndarray, who: np.ndarray) -> np.ndarray:
        """`score` for days in a row, among each day's own list, from running sums: the same rule, the last decimals aside."""
        if r.score in ("plain12", "calm"):
            return self.score(r, rows, [self.dates[i] for i in rows])
        w = np.flatnonzero(who.any(axis=0))
        ends = np.maximum(rows - r.skip, 0)
        first = max(year_window_start(self.dates, int(ends[0]), months=max(WINDOWS) + 1) - 1, 0)
        gap = self.dates[rows[-1]].normalize() >= pd.Timestamp(GAP_RETURNS_FROM)
        if gap and self._gap is None:
            self._gap = gap_log_returns(self.frame).to_numpy()
        x = (self._gap if gap else self.log)[first:ends[-1] + 1][:, w]
        ok = np.isfinite(x)
        x = np.where(ok, x, 0.0)
        n, s1, s2 = (np.vstack([np.zeros(len(w)), np.cumsum(v, axis=0)]) for v in (ok, x, x * x))
        total, out, have = sum(r.weights), np.zeros((len(rows), len(w))), np.zeros((len(rows), len(w)))
        anchor = self.anchor
        for months, weight in zip(WINDOWS, r.weights, strict=True):
            if weight <= 0:
                continue
            starts = np.array([year_window_start(self.dates, int(e), months=months) for e in ends])
            a, b = starts + 1 - first, ends + 1 - first
            with np.errstate(invalid="ignore", divide="ignore"):
                raw = np.log(np.maximum(self.px[ends][:, w] / anchor[starts][:, w], 0.001))
                if r.score == "sharpe":
                    count = n[b] - n[a]
                    mean = (s1[b] - s1[a]) / count
                    swing = np.sqrt(np.maximum((s2[b] - s2[a]) / count - mean * mean, 0.0) * count)
                    raw = raw / np.where(swing > 0, swing, np.nan)
            z = _winsorise_z_matrix(np.where(who[:, w], raw, np.nan))
            fine = np.isfinite(z)
            out += np.where(fine, z, 0.0) * weight / total
            have += fine * weight / total
        back = np.full((len(rows), len(self.cols)), np.nan)
        with np.errstate(invalid="ignore", divide="ignore"):
            back[:, w] = np.where(have > 0, out / have, np.nan)
        return back


def _weighed(z: np.ndarray, weights) -> np.ndarray:
    """The spans' scores as one: the weights of those a share has, brought back to a whole."""
    total = sum(weights)
    s, have = np.zeros(z.shape[1:]), np.zeros(z.shape[1:])
    for n, w in enumerate(weights):
        if w > 0:
            w = float(w) / total
            ok = ~np.isnan(z[n])
            s += np.where(ok, z[n], 0.0) * w
            have += ok * w
    have[have == 0.0] = np.nan
    return s / have


def _middle(x: np.ndarray, least: int) -> np.ndarray:
    """Each column's median, blank under `least` values."""
    y = np.sort(x, axis=0)                                  # blanks sort last
    n = np.isfinite(y).sum(axis=0)
    pick = lambda k: np.take_along_axis(y, np.clip(k, 0, len(y) - 1)[None, :], axis=0)[0]     # noqa: E731
    return np.where(n >= least, (pick((n - 1) // 2) + pick(n // 2)) / 2, np.nan)


def _tag(at: np.ndarray, days=None) -> int:
    return hash((np.asarray(at, dtype=np.int64).tobytes(), None if days is None else tuple(d.value for d in days)))


def rsi(close: pd.DataFrame, days: int) -> pd.DataFrame:
    """Wilder's RSI on daily changes; blank for the first `days` of them."""
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / days, adjust=False, min_periods=days).mean()
    down = (-d.clip(upper=0)).ewm(alpha=1 / days, adjust=False, min_periods=days).mean()
    return 100 - 100 / (1 + up / down)
