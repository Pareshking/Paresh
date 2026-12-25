"""Published long-only momentum refinements, each blended into the site's own score and run in the engine (S317).

Each idea is one number per stock at the signal close, read from prices up to that close only, higher = better. It is
standardised among that date's members (clipped at 3 SD), and the book ranks on

    z(site's score) + BLEND x z(idea)        BLEND = 0.5, fixed before any run; 0.25 and 1.0 are its neighbours

so the gates, keep zone, caps, fills and costs are the engine's own. The papers and what each found are in the dated
S317 report in docs/archive/. A window with too little history gives no value, which counts as average (0), so an
idea never removes a stock.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BLEND = 0.5
D = {"1M": 21, "3M": 63, "6M": 126, "12M": 252}


def _w(lr, i, a, b=0):
    """Daily log returns from `a` to `b` sessions before the signal row (b=0: up to the signal close)."""
    return lr.iloc[max(i - a + 1, 1):i - b + 1]


def _enough(v, w, share=0.8):
    return v.where(w.notna().mean() >= share)


def frog(p, lr, i, ctx):
    """Frog in the pan (Da, Gurun, Warachka 2014): a gain made of many small days, not a few jumps; 12 months less 1."""
    w = _w(lr, i, 252, 21)
    return _enough(-(np.sign(w.sum()) * ((w < 0).mean() - (w > 0).mean())), w)


def middle(p, lr, i, ctx):
    """Intermediate momentum (Novy-Marx 2012): the return from 12 to 7 months ago."""
    w = _w(lr, i, 252, 126)
    return _enough(w.sum(), w)


def ma_distance(p, lr, i, ctx):
    """Moving-average distance (Avramov, Kaplanski, Subrahmanyam 2021): 21-day over 200-day average."""
    f = p.iloc[max(i - 199, 0):i + 1].ffill()
    return (f.iloc[-21:].mean() / f.mean() - 1).where(f.notna().mean() >= 0.8)


def near_high(p, lr, i, ctx):
    """The 52-week high (George, Hwang 2004): the close over the year's highest close."""
    f = p.iloc[max(i - 251, 0):i + 1].ffill()
    return f.iloc[-1] / f.max()


def no_lottery(p, lr, i, ctx):
    """MAX (Bali, Cakici, Whitelaw 2011): against the mean of the month's five largest daily gains."""
    w = _w(lr, i, 21)
    return _enough(-pd.Series(np.sort(w.fillna(-1).to_numpy(), axis=0)[-5:].mean(axis=0), index=w.columns), w)


def low_vol(p, lr, i, ctx):
    """Low volatility (Blitz, van Vliet 2007 and later): against the year's daily volatility."""
    w = _w(lr, i, 252)
    return _enough(-w.std(ddof=0), w)


def residual(p, lr, i, ctx):
    """Residual momentum (Blitz, Huij, Martens 2011): 12 months less 1 of returns the market does not explain, over
    their volatility; the market is the members' mean, the beta from three years."""
    w = _w(lr, i, 756)
    m = w.mean(axis=1)
    w = w.where(np.isfinite(w))
    b = w.apply(lambda s: s.cov(m)) / m.var()
    e = w.iloc[-252:-21].sub(m.iloc[-252:-21].to_numpy()[:, None] * b.to_numpy()[None, :])
    return _enough(e.sum() / e.std(ddof=0), w.iloc[-252:])


def speeding_up(p, lr, i, ctx):
    """Acceleration (Gettleman, Marks 2006; Chen, Yu 2014): the last six months less the six before."""
    a, b = _w(lr, i, 126), _w(lr, i, 252, 126)
    return _enough(a.sum() - b.sum(), pd.concat([a, b]))


def same_month(p, lr, i, ctx):
    """Seasonality (Heston, Sadka 2008): the stock's mean return in the coming calendar month, last five years,
    less the members' mean that month."""
    nxt = (p.index[i] + pd.offsets.MonthBegin(1)).month
    out = []
    for y in range(1, 6):
        t = p.index[i] + pd.offsets.MonthBegin(1) - pd.DateOffset(years=y)
        w = lr.loc[t:t + pd.offsets.MonthEnd(0)]
        assert not len(w) or w.index[0].month == nxt
        if len(w):
            r = w.sum().where(w.notna().mean() >= 0.8)
            out.append(r - r.mean())
    return pd.concat(out, axis=1).mean(axis=1) if out else None


def dip(p, lr, i, ctx):
    """Short-term reversal (Jegadeesh 1990): against the last month's return."""
    w = _w(lr, i, 21)
    return _enough(-w.sum(), w)


def smooth_trend(p, lr, i, ctx):
    """Trend clarity (Clenow 2015): the yearly slope of log price over 90 sessions, times its R squared."""
    f = np.log(p.iloc[max(i - 89, 0):i + 1].ffill())
    x = np.arange(len(f)) - (len(f) - 1) / 2
    y = f - f.mean()
    slope = y.mul(x, axis=0).sum() / (x ** 2).sum()
    r2 = (slope ** 2 * (x ** 2).sum()) / (y ** 2).sum()
    return (slope * 252 * r2).where(f.notna().all())


def long_reversal(p, lr, i, ctx):
    """Long-term reversal (De Bondt, Thaler 1985): against the return from three years to one year ago."""
    w = _w(lr, i, 756, 252)
    return _enough(-w.sum(), w)


def industry(p, lr, i, ctx):
    """Industry momentum (Moskowitz, Grinblatt 1999): the mean six-month return of the stock's industry."""
    w = _w(lr, i, 126)
    r = _enough(w.sum(), w)
    g = pd.Series({c: ctx["industry"].get(c) for c in p.columns})
    n = r.groupby(g).transform("count")
    return r.groupby(g).transform("mean").where(n >= 3)


def low_downside(p, lr, i, ctx):
    """Downside risk (Ang, Chen, Xing 2006; Atilgan et al. 2020): against the mean of the year's worst 5% of days."""
    w = _w(lr, i, 252)
    k = max(int(len(w) * 0.05), 1)
    return _enough(pd.Series(np.sort(w.fillna(0).to_numpy(), axis=0)[:k].mean(axis=0), index=w.columns), w)


def year_return(p, lr, i, ctx):
    """The plain 12-month return, not divided by volatility (Thakker 2026; Vijaykumar 2026: ahead in India after 2019)."""
    w = _w(lr, i, 252)
    return _enough(w.sum(), w)


def fading_weights(p, lr, i, ctx):
    """Barra relative strength (USE4, CNE5; as Vijaykumar 2026 runs it in India): two years of daily log returns, the
    last 21 sessions left out, each day's weight halving every 126. The risk-free rate is the same for every stock on a
    day, so leaving it out moves no rank among stocks with full history."""
    w = _w(lr, i, 525, 21)
    k = pd.Series(0.5 ** (np.arange(len(w))[::-1] / 126), index=w.index)
    have = w.notna().mul(k, axis=0).sum()
    return (w.mul(k, axis=0).sum() / have.replace(0, np.nan)).where(w.iloc[-231:].notna().mean() >= 0.8)


def three_year_vol(p, lr, i, ctx):
    """MSCI's momentum score (methodology of Jul 2025; Vijaykumar 2026): the 6- and 12-month returns to one month ago,
    less the bill rate, each over three years of weekly volatility, standardised and averaged."""
    f = p.iloc[max(i - 756, 0):i + 1].ffill()
    wk = np.log(f.iloc[::-1].iloc[::5].iloc[::-1]).diff().iloc[1:]
    sd = wk.std(ddof=0).where(wk.notna().sum() >= 50) * np.sqrt(52)
    legs = [_enough(np.expm1(_w(lr, i, n, 21).sum()) - 0.065 * (n - 21) / 252, _w(lr, i, n, 21)) / sd for n in (126 + 21, 252 + 21)]
    return (z(legs[0]) + z(legs[1])) / 2


def _months(lr, i, n=12):
    """The last n months' log returns, a month being 21 sessions, the newest last."""
    w = _w(lr, i, 21 * n)
    if len(w) < 21 * n:
        return None
    m = w.fillna(0).groupby(np.arange(len(w)) // 21).sum()
    return m.where(w.notna().groupby(np.arange(len(w)) // 21).mean() >= 0.8)


def year_over_vol(p, lr, i, ctx):
    """Raju 2024 ("Shades of momentum"): the 12-month return less the last month, over the SD of 12 monthly returns."""
    m = _months(lr, i)
    return None if m is None else (np.expm1(m.iloc[:-1].sum()) / m.std(ddof=0).replace(0, np.nan)).where(m.notna().all())


def even_months(p, lr, i, ctx):
    """Raju 2024's information discreteness: the 12-month return less the last month, times the share of rising less the
    share of falling months (monthly signs; `frog` counts days and leaves the return's size out)."""
    m = _months(lr, i)
    if m is None:
        return None
    r = np.expm1(m.iloc[:-1].sum())
    even = np.sign(m.sum()) * ((m > 0).mean() - (m < 0).mean())
    return (r * even).where(m.notna().all())


def window_average(p, lr, i, ctx, k=8):
    """Calluzzo, Moneta, Topaloglu 2025, "blended k": the mean of the returns from 12, 11 ... 13-k months ago to one."""
    return _enough(sum(np.expm1(_w(lr, i, 21 * n, 21).sum()) for n in range(12, 12 - k, -1)) / k, _w(lr, i, 252, 21))


IDEAS = {f.__name__: f for f in (year_return, fading_weights, three_year_vol, year_over_vol, even_months, window_average, frog, middle, ma_distance, near_high, no_lottery, low_vol, residual, speeding_up,
                                 same_month, dip, smooth_trend, long_reversal, industry, low_downside)}


def z(v: pd.Series) -> pd.Series:
    v = v.astype(float).replace([np.inf, -np.inf], np.nan)
    s = ((v - v.mean()) / v.std(ddof=0)).clip(-3, 3)
    return s


def wrap(orig, blends: dict[str, float], ctx: dict, instead: str | None = None):
    """backtester._signal_scores with the ideas blended in, among the day's members. `instead` names one idea to rank
    on alone, in place of the site's score; a stock without a value for it is then not ranked."""
    def scores(prices, log_ret, idx, *a, **k):
        base = orig(prices, log_ret, idx, *a, **k)
        have = base[base.notna()].index
        if instead:
            return z(IDEAS[instead](prices[have], log_ret[have], idx, ctx)).reindex(base.index)
        out = z(base[have])
        for name, w in blends.items():
            v = IDEAS[name](prices[have], log_ret[have], idx, ctx)
            if v is not None:
                out = out + w * z(v.reindex(have)).fillna(0)
        return out.reindex(base.index)
    return scores


# ── Vetoes: a new buy is refused; a stock already held is never sold for one ────────────────────────────────────

def agree(p, lr, i, held, ranked, ctx, x=0.10):
    """Buy only what is in the top x of the index on both the 6- and the 12-month return, the last month skipped."""
    a, b = _w(lr, i, 126, 21).sum(), _w(lr, i, 252, 21).sum()
    m = ctx["members"]
    ok = (a[m].rank(pct=True) > 1 - x) & (b[m].rank(pct=True) > 1 - x)
    return set(ok.index[~ok])


def stale_winner(p, lr, i, held, ranked, ctx, x=0.20):
    """Not a stock that was also in the top x two years ago to one year ago (months 24 to 13)."""
    v = _enough(*(lambda w: (w.sum(), w))(_w(lr, i, 504, 252)))[ctx["members"]]
    return set(v.index[v.rank(pct=True) > 1 - x])


def jumpiest(p, lr, i, held, ranked, ctx, x=0.20):
    """Not the x of the top 100 whose gain came in the fewest days (Da, Gurun, Warachka's measure, as an exclusion)."""
    top = list(ranked.index[:100])
    v = frog(p[top], lr[top], i, ctx)
    return set(v.index[v.rank(pct=True) <= x])


def old_high(p, lr, i, held, ranked, ctx, x=0.30):
    """Not the x of the top 100 whose 52-week high is the oldest (Bhootra, Hur 2013: the high's recency)."""
    top = list(ranked.index[:100])
    f = p[top].iloc[max(i - 251, 0):i + 1].ffill()
    age = pd.Series(len(f) - 1 - np.nanargmax(f.fillna(0).to_numpy(), axis=0), index=top)
    return set(age.index[age.rank(pct=True) > 1 - x])


def persist(p, lr, i, held, ranked, ctx, k=8):
    """Calluzzo, Moneta, Topaloglu 2025, "filter k": buy only what is in the top tenth on every return from 12, 11 ...
    13-k months ago to one month ago."""
    m, out = ctx["members"], set()
    for n in range(12, 12 - int(k), -1):
        r = _w(lr, i, 21 * n, 21).sum()[m].rank(pct=True)
        out |= set(r.index[~(r > 0.9)])
    return out


VETOES = {f.__name__: f for f in (persist, agree, stale_winner, jumpiest, old_high)}


def wrap_select(orig, vetoes: dict[str, float], ctx: dict, frame):
    """backtester._select_holdings with the vetoed names taken out of the ranking unless they are held. `frame()`
    gives the caller's (prices, log returns, signal row, members)."""
    def select(full_ranked, prev_holdings, *a, **k):
        ctx["ranked"] = full_ranked
        got = frame() if vetoes else None
        if got is None or not len(full_ranked):
            return orig(full_ranked, prev_holdings, *a, **k)
        p, lr, i, members = got
        ctx["members"] = list(members)
        out = set()
        for name, x in vetoes.items():
            out |= VETOES[name](p, lr, i, prev_holdings, full_ranked, ctx, x)
        held = set(prev_holdings)
        return orig(full_ranked[[s for s in full_ranked.index if s in held or s not in out]], prev_holdings, *a, **k)
    return select


def wrap_weights(orig, tilt: float, ctx: dict):
    """backtester._compute_weights tilted in a straight line from 1+tilt (best rank) to 1-tilt (last) of its own."""
    def weights(holdings, *a, **k):
        w = orig(holdings, *a, **k)
        if len(w) < 2:
            return w
        order = [s for s in ctx["ranked"].index if s in w.index]
        m = pd.Series(np.linspace(1 + tilt, 1 - tilt, len(order)), index=order).reindex(w.index).fillna(1.0)
        out = w * m
        out = out * (w.sum() / out.sum())
        out.attrs = dict(w.attrs)
        return out
    return weights


def wrap_inverse_vol(orig, months: int, caps):
    """backtester._compute_weights as one over the SD of the last `months` monthly returns (Raju 2023, "Watch your
    weight"), then the engine's own caps. A stock with too little history takes the mean of the others."""
    def weights(holdings, log_ret, start_idx, weight_method, *, sector_map=None, stock_cap=1.0, sector_cap=1.0):
        m = _months(log_ret[list(holdings)], start_idx, months) if len(holdings) else None
        if m is None:
            return orig(holdings, log_ret, start_idx, weight_method, sector_map=sector_map, stock_cap=stock_cap, sector_cap=sector_cap)
        inv = (1 / m.std(ddof=0).replace(0, np.nan)).where(m.notna().all())
        inv = inv.fillna(inv.mean()) if inv.notna().any() else inv.fillna(1.0)
        return caps(inv / inv.sum(), sector_map or {}, sector_cap=sector_cap, stock_cap=stock_cap)
    return weights


def wrap_period(orig, power: float | None, to_high: tuple[int, ...]):
    """calendar_momentum.period_sharpe_at with the volatility raised to `power` (1 is the site's score, 0 the plain
    return), or the return of the windows in `to_high` measured to the window's high instead of its last close."""
    def period(prices, lr, end_idx, months, **k):
        raw, s = orig(prices, lr, end_idx, months, **k)
        if power is not None or months in to_high:
            w = lr.iloc[s + 1:end_idx + 1]
            sd = w.where(np.isfinite(w)).std(ddof=0).replace(0, np.nan)
            if months in to_high:
                f = prices.iloc[s:end_idx + 1].ffill()
                gain = np.log(f.max() / f.iloc[0])
                raw = (gain / sd).where(raw.notna())
            if power is not None:
                raw = raw * sd ** (1 - power)
        return raw, s
    return period
