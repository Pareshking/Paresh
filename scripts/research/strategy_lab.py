"""A fast long-only portfolio simulator for rule research: momentum and mean reversion on one set of accounts
(S327; user, 24 Dec 2026: "need additional filters or rules to improve my return", "we haven't tested mean reversion
portfolio as seperate one"). Read-only research: nothing on the site imports it.

What it shares with the Backtest page: the long NSE close file, the dated Nifty 500 (or other) membership, 30 bps a
round trip, the fill one close after the signal, prices without dividends. What is simpler: no sector cap, no March and
September reset. `python scripts/research/strategy_lab.py DIR` prints three known books beside the Backtest engine's own figures.
The tests are in strategy_lab_runs.py.

A stock is a candidate only on days it was in the index. A position whose price stops is sold at its last close after 20
silent sessions, with `gone` (default 50%) taken off it: a mean reversion book buys falling stocks, and selling a
suspended one at its last print would flatter it.

After-tax figures here are about a point a year too high: a part-sale (the cut above 15%, a reset) lowers a holding's cost but its gain
is not taxed, and the 4% cess is left out. Two reviewers found it on 24 Dec 2026 (S329); full_test.py taxes both. The order of the rules
does not change with it. The figures in S317, S320 and S327 were not run again.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
RF = 0.065
WEIGHTS = {1: 0.10, 3: 0.30, 6: 0.30, 9: 0.20, 12: 0.10}


class Lab:
    def __init__(self, close_path, value_path=None, key="nifty_500", start="2010-01-01"):
        from src.engine import index_universe as iu
        from src.engine.backtester import _index_mask
        hist = iu.index_history(key)
        c = pd.read_parquet(close_path)
        c.index = pd.DatetimeIndex(c.index)
        c = c[[x for x in c.columns if x in iu.ever_members(hist)]].astype("float64")
        self.close = c
        self.dates, self.cols = c.index, c.columns
        self.start = int(c.index.searchsorted(pd.Timestamp(start)))
        memo: dict = {}
        m = np.zeros(c.shape, bool)
        for i in range(max(self.start - 5, 0), len(c)):
            s = _index_mask(hist, c.columns, c.index[i], memo)
            if s is not None:
                m[i] = s.to_numpy(bool)
        self.member = m
        self.px = c.ffill().to_numpy()
        self.fresh = c.notna().to_numpy()
        row = pd.DataFrame(np.where(self.fresh, np.arange(len(c))[:, None], np.nan)).ffill().fillna(-1).to_numpy()
        self.silent = np.arange(len(c))[:, None] - row          # sessions since the last price
        self.logret = np.log(pd.DataFrame(self.px)).diff().to_numpy()
        if value_path:
            v = pd.read_parquet(value_path)
            v.index = pd.DatetimeIndex(v.index)
            self.value = v.reindex(index=c.index, columns=c.columns).astype("float64")
        per = c.index.to_period("M")
        self.month_last = np.flatnonzero(np.r_[per[1:] != per[:-1], False])
        self._memo: dict = {}

    # ── signals, each a (day, stock) array ────────────────────────────────
    def memo(self, k, f):
        if k not in self._memo:
            self._memo[k] = f()
        return self._memo[k]

    def ago(self, n):
        """Prices n sessions earlier; blank for the first n rows (np.roll would hand them the file's last prices)."""
        def f():
            x = np.roll(self.px, n, 0)
            x[:n] = np.nan
            return x
        return self.memo(("ago", n), f)

    def ret(self, n):
        return self.memo(("ret", n), lambda: self.px / self.ago(n) - 1)

    def ema(self, n):
        return self.memo(("ema", n), lambda: self.close.ewm(span=n, adjust=False, min_periods=n).mean().ffill().to_numpy())

    def sma(self, n):
        return self.memo(("sma", n), lambda: pd.DataFrame(self.px).rolling(n, min_periods=int(n * .8)).mean().to_numpy())

    def vol(self, n):
        return self.memo(("vol", n), lambda: pd.DataFrame(self.logret).rolling(n, min_periods=int(n * .8)).std(ddof=0).to_numpy())

    def high(self, n=250):
        return self.memo(("high", n), lambda: pd.DataFrame(self.px).rolling(n, min_periods=60).max().to_numpy())

    def low(self, n=250):
        return self.memo(("low", n), lambda: pd.DataFrame(self.px).rolling(n, min_periods=min(n, 60)).min().to_numpy())

    def rsi(self, n):
        def f():
            d = pd.DataFrame(self.px).diff()
            up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
            dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
            return (100 - 100 / (1 + up / dn.replace(0, 1e-9))).to_numpy()
        return self.memo(("rsi", n), f)

    def med_value(self, n=60):
        return self.memo(("mv", n), lambda: self.value.rolling(n, min_periods=n // 2).median().to_numpy())

    def opens(self, i, months):
        """The row a window of `months` opens on: the last session on or before that calendar date back."""
        return int(self.dates.searchsorted(self.dates[i] - pd.DateOffset(months=months), side="right")) - 1

    def z(self, x, who):
        v = np.where(who & np.isfinite(x), x, np.nan)
        return (v - np.nanmean(v)) / np.nanstd(v, ddof=0)

    def momentum(self, i, weights=None, power=1.0, skip=0):
        """The site's composite at row i: each window's return over its volatility, scored among that day's members."""
        out = np.zeros(len(self.cols))
        end = i - skip
        for m, w in (weights or WEIGHTS).items():
            a = self.opens(end, m)
            seg = self.logret[a + 1:end + 1]
            sd = np.nanstd(seg, 0, ddof=0)
            r = np.log(self.px[end] / self.px[a])
            ok = self.fresh[max(a - 5, 0):a + 1].any(0)
            out += w * self.z(np.where(ok & (sd > 0), r / np.where(sd > 0, sd, 1) ** power, np.nan), self.member[i])
        return out

    # ── the accounts ──────────────────────────────────────────────────────
    def run(self, signal, review, n=20, delay=1, max_hold=None, exit_at=None, cost=0.0015, size=None, cap=None,
            gone=0.5, tax=False, end=None, exposure=None, funding=0.0, idle=0.0):
        """signal(i, held) -> (keep: set of columns to keep, ranked buys) on review rows; exit_at[i, j]: sell on any day.
        Trades at the close `delay` sessions after the signal. Returns the equity curve and a dict of counts."""
        px, T = self.px, (end or len(self.dates))
        rv = np.zeros(len(self.dates), bool)
        rv[review] = True
        size = size or 1 / n
        cash, eq = 1.0, np.full(T, np.nan)
        units: dict[int, float] = {}
        born: dict[int, int] = {}
        basis: dict[int, float] = {}
        traded = trades = wins = dead = 0.0
        holds, rets, invested = [], [], []
        self.log = []                               # (stock, fill row, sale row, return after costs) of every closed trade
        self.bought: dict[int, list] = {}           # fill row -> the stocks bought
        st = lt = carry_st = carry_lt = 0.0
        eq_now = 1.0
        eq[self.start - 1] = 1.0
        lever = 1.0

        def sell(j, t, off=0.0):
            nonlocal cash, traded, trades, wins, st, lt
            p = px[t, j] * (1 - off)
            got = units.pop(j) * p
            cash += got * (1 - cost)
            traded += got / eq_now
            g = got * (1 - cost) - basis.pop(j)
            b = born.pop(j)
            rets.append(p * (1 - cost) / (entry.pop(j) * (1 + cost)) - 1)
            holds.append(t - b)
            self.log.append((j, b, t, rets[-1]))
            trades += 1
            wins += g > 0
            if (self.dates[t] - self.dates[b]).days > 365:
                lt += g
            else:
                st += g

        entry: dict[int, float] = {}
        for t in range(self.start, T):
            days = (self.dates[t] - self.dates[t - 1]).days
            cash *= 1 + (idle if cash > 0 else funding) * days / 365
            held = list(units)
            eq_now = cash + sum(units[j] * px[t, j] for j in held)
            s = t - delay
            for j in held:
                if self.silent[t, j] >= 20:
                    dead += 1
                    sell(j, t, gone)
            out = set()
            if exit_at is not None:
                out |= {j for j in units if exit_at[s, j]}
            if max_hold:
                out |= {j for j in units if t - born[j] >= max_hold}
            buys: list[int] = []
            if rv[s]:
                keep, buys = signal(s, set(units))
                if keep is not None:
                    out |= {j for j in units if j not in keep}
            for j in out:
                sell(j, t)
            if rv[s]:
                lever = float(exposure[s]) if exposure is not None else 1.0
                room = n - len(units)
                buys = [j for j in buys if j not in units and j not in out and self.silent[t, j] == 0][:max(room, 0)]
                eq_now = cash + sum(units[j] * px[t, j] for j in units)
                if exposure is not None:            # hold the book at `lever` times equity: scale what is kept, then buy
                    gross = sum(units[j] * px[t, j] for j in units)
                    want = lever * eq_now * (len(units) / n)
                    k = want / gross if gross > 0 else 1.0
                    for j in list(units):
                        d = units[j] * px[t, j] * (k - 1)
                        cash -= d + abs(d) * cost
                        traded += abs(d) / eq_now
                        basis[j] += d
                        units[j] *= k
                if cap:
                    for j in list(units):
                        w = units[j] * px[t, j] / eq_now
                        if w > cap:
                            d = (w - cap) * eq_now
                            units[j] -= d / px[t, j]
                            basis[j] *= 1 - d / (w * eq_now)
                            cash += d * (1 - cost)
                            traded += d / eq_now
                if buys:
                    each = size * eq_now * lever
                    if exposure is None:
                        each = min(each, cash / (len(buys) * (1 + cost)))
                    if each > 0:
                        self.bought[t] = list(buys)
                        for j in buys:
                            units[j] = each / px[t, j]
                            basis[j] = each * (1 + cost)
                            entry[j] = px[t, j]
                            born[j] = t
                            cash -= each * (1 + cost)
                            traded += each / eq_now
            if tax and self.dates[t].month == 3 and (t + 1 >= T or self.dates[t + 1].month == 4):
                carry_st, carry_lt = carry_st + st, carry_lt + lt
                st = lt = 0.0
                if carry_st < 0 < carry_lt:         # a short-term loss sets off a long-term gain too
                    k = min(-carry_st, carry_lt)
                    carry_st, carry_lt = carry_st + k, carry_lt - k
                due = 0.20 * max(carry_st, 0) + 0.125 * max(carry_lt, 0)
                carry_st, carry_lt = min(carry_st, 0), min(carry_lt, 0)
                gross = sum(units[j] * px[t, j] for j in units)
                short = max(due - max(cash, 0), 0)
                if short and gross:                 # pay from the book, pro rata
                    k = 1 - min(short / gross, 1)
                    for j in units:
                        units[j] *= k
                        basis[j] *= k
                    cash += short
                cash -= due
            gross = sum(units[j] * px[t, j] for j in units)
            eq[t] = cash + gross
            invested.append(gross / eq[t])
        e = pd.Series(eq, index=self.dates[:T]).dropna()
        yrs = (e.index[-1] - e.index[0]).days / 365.25
        return e, {"turn_yr": traded / 2 / yrs, "trades": int(trades), "win": wins / trades if trades else np.nan,
                   "hold": float(np.mean(holds)) if holds else np.nan, "avg_trade": float(np.mean(rets)) if rets else np.nan,
                   "worst_trade": float(np.min(rets)) if rets else np.nan, "dead": int(dead), "invested": float(np.mean(invested))}


def cagr(e):
    return (e.iloc[-1] / e.iloc[0]) ** (365.25 / (e.index[-1] - e.index[0]).days) - 1


def cut(e, a, b):
    x = e.loc[a:b]
    before = e.loc[:pd.Timestamp(a) - pd.Timedelta(days=1)]
    return pd.concat([before.iloc[-1:], x])


def stats(e):
    from src.engine.metrics import drawdown
    r = e.pct_change().dropna()
    v = r.std(ddof=0) * 252 ** .5
    dd = float(drawdown(e).min())
    h = [cagr(cut(e, a, b)) for a, b in (("2010-01-01", "2017-12-31"), ("2018-01-01", "2026-12-31"))]
    y = cagr(cut(e, "2020-01-01", "2026-12-31"))
    return {"a year": cagr(e), "vol": v, "Sharpe": (cagr(e) - RF) / v, "max DD": dd, "2010-17": h[0], "2018-26": h[1], "2020-26": y}


def review_rows(lab, early=0, every=None):
    """The site's signal day, a month's second-last close (`early` sessions before it), or every `every` sessions."""
    if every:
        return np.arange(lab.start - 1, len(lab.dates), every)
    r = lab.month_last - 1 - early
    return r[r >= lab.start - 25]


def momentum_rule(lab, n=20, keep=40, buy_ema=50, exit_ema=None, high=0.80, weights=None, power=1.0, skip=0, extra=None, gate=None):
    """The record's rule and its variants. `extra(i)` adds to the score; `gate(i)` must be true to buy."""
    buy, sell = lab.ema(buy_ema), lab.ema(exit_ema or buy_ema)
    top = lab.high(247)
    cache: dict = {}

    def signal(i, held):
        if i not in cache:
            s = lab.momentum(i, weights, power, skip)
            if extra is not None:
                s = s + extra(i)
            base = lab.member[i] & np.isfinite(s) & (lab.silent[i] <= 5) & (lab.px[i] >= high * top[i])
            ok = base & (lab.px[i] > buy[i])
            if gate is not None:
                ok &= gate(i)
            stay = base & (lab.px[i] > sell[i])
            order = np.argsort(-np.where(base, s, -np.inf))[:base.sum()]
            cache[i] = ok, stay, order
        ok, stay, order = cache[i]
        kept = {int(j) for j in order[:keep] if j in held and stay[j]}
        return kept, [int(j) for j in order if ok[j]]
    return signal


if __name__ == "__main__":
    import time
    d = sys.argv[1]
    L = Lab(f"{d}/nse_long_close.parquet", f"{d}/nse_long_value.parquet")
    end = int(L.dates.searchsorted(pd.Timestamp("2026-12-01")))
    for nm, k in {"record 20.7%": {}, "loose exits 24.6%": {"keep": 90, "exit_ema": 200},
                  "recommendation 24.8%": {"n": 30, "keep": 90, "buy_ema": 200, "exit_ema": 200}}.items():
        t0 = time.time()
        n = k.get("n", 20)
        e, x = L.run(momentum_rule(L, **k), review_rows(L), n=n, cap=0.15, end=end)
        print(nm, {a: round(b, 3) for a, b in stats(e).items()}, {a: round(b, 3) for a, b in x.items()}, f"{time.time() - t0:.1f}s")
