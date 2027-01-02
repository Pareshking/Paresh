"""Five questions asked of past prices, for any page: does a halved share come back, is a beaten-down one a bargain, is a jumpy one a
bigger chance, how many shares are enough, does a top place last. And one of the selling rules: what a look a few days early is worth.

All from what the site holds: NSE's long daily file (weekly) and the dated member lists of the Nifty 500 since 2010. `prices` is a daily
frame with the companies that left (past_prices.daily), `members` the same days' membership (pit_breadth.member_mask). A company that left
the exchange keeps its last price. The answers move once a week at most, so a page keeps them by the long file's version.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.newlook.lib.book_figures import number
from src.newlook.lib.share_past import by_chance

YEAR = 252
FIRST = "2010-01-01"


def _kept(prices: pd.DataFrame) -> pd.DataFrame:
    """A company that left the exchange keeps its last price."""
    return prices.ffill()


def on_days(index: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """The index on the shares' own days."""
    return index.reindex(days).ffill()


def _starts(index: pd.DatetimeIndex, ahead: int = YEAR) -> list[int]:
    """Row numbers of the month ends since 2010 that have `ahead` sessions after them."""
    days = pd.Series(np.arange(len(index)), index=index)[FIRST:]
    last = days.groupby(days.index.to_period("M")).last()
    return [int(i) for i in last if i + ahead < len(index)]


def _year_after(prices: pd.DataFrame, members: pd.DataFrame, read: pd.DataFrame) -> pd.DataFrame:
    """One row per member and month end since 2010: `read` that day and the share's change over the next 252 sessions."""
    px, kept, on, m = prices.to_numpy(float), _kept(prices).to_numpy(float), read.to_numpy(float), members.to_numpy(bool)
    out = []
    for i in _starts(prices.index):
        ok = m[i] & ~np.isnan(px[i]) & ~np.isnan(on[i])
        out.append(pd.DataFrame({"at": i, "read": on[i][ok], "moved": kept[i + YEAR][ok] / px[i][ok] - 1}))
    return pd.concat(out, ignore_index=True)


def halved(prices: pd.DataFrame, members: pd.DataFrame) -> dict:
    """Shares that fell to half their highest close of two years: how many were back at that price within one, three and five years,
    how many halved again within three. Each fall counted once, until the old price is back."""
    n, first = len(prices), prices.index.searchsorted(pd.Timestamp(FIRST))
    px, high = prices.to_numpy(float), prices.rolling(2 * YEAR, min_periods=250).max().to_numpy(float)
    kept, m, rows = _kept(prices).to_numpy(float), members.to_numpy(bool), []
    for j in np.flatnonzero(m.any(axis=0)):
        p, h, k = px[:, j], high[:, j], kept[:, j]
        with np.errstate(invalid="ignore"):
            falls = np.flatnonzero((p <= h / 2) & m[:, j])
        i = first
        while (at := np.searchsorted(falls, i)) < len(falls):
            i = int(falls[at])
            back = np.flatnonzero(k[i + 1:] >= h[i])
            again = np.flatnonzero(k[i + 1:] <= p[i] / 2)
            rows.append((i, back[0] + 1 if len(back) else np.inf, again[0] + 1 if len(again) else np.inf))
            if not len(back):
                break
            i += int(back[0]) + 1
    z = pd.DataFrame(rows, columns=["at", "back", "again"])
    within = lambda f, s: number((f["back"] <= s).mean() * 100, 0) if len(f) else None  # noqa: E731
    three = z[z["at"] + 3 * YEAR < n]
    split = prices.index.searchsorted(pd.Timestamp("2016-01-01"))
    today = (px[-1] <= high[-1] / 2) & m[-1]
    return {"back_1y": within(z[z["at"] + YEAR < n], YEAR), "back_3y": within(three, 3 * YEAR), "back_5y": within(z[z["at"] + 5 * YEAR < n], 5 * YEAR),
            "again_3y": number((three["again"] <= 3 * YEAR).mean() * 100, 0), "cases": len(z), "today": int(today.sum()),
            "early": within(three[three["at"] < split], 3 * YEAR), "late": within(three[three["at"] >= split], 3 * YEAR)}


def beaten_down(prices: pd.DataFrame, members: pd.DataFrame) -> dict:
    """Shares 40% or more below their one-year high beside those within 10% of it: how many lost, and gained, 30% within a year."""
    x = _year_after(prices, members, prices / prices.rolling(YEAR, min_periods=200).max() - 1)
    far, near = x[x["read"] <= -.4]["moved"], x[x["read"] >= -.1]["moved"]
    return {"far_fell": number((far <= -.3).mean() * 100, 4), "near_fell": number((near <= -.3).mean() * 100, 4),
            "far_rose": number((far >= .3).mean() * 100), "near_rose": number((near >= .3).mean() * 100)}


def swings(prices: pd.DataFrame) -> pd.DataFrame:
    """Each share's daily swings over the last year, as a yearly figure; 200 sessions needed."""
    return prices.pct_change(fill_method=None).rolling(YEAR, min_periods=200).std(ddof=0) * np.sqrt(YEAR)


def jumpy(prices: pd.DataFrame, members: pd.DataFrame) -> dict:
    """The fifth of the members with the largest daily swings beside the fifth with the smallest: how many lost, gained 30% and doubled
    within a year; and the swing that makes a share jumpy today."""
    s = swings(prices)
    x = _year_after(prices, members, s)
    fifth = np.ceil(x.groupby("at")["read"].rank(pct=True) * 5)
    wild, calm = x[fifth == 5]["moved"], x[fifth == 1]["moved"]
    now = s.iloc[-1][members.iloc[-1]].dropna()
    out = {f"{n}_{k}": number(v, 0 if k != "doubled" else 4) for n, g in (("jumpy", wild), ("calm", calm)) for k, v in
           (("lost", (g <= -.3).mean() * 100), ("gained", (g >= .3).mean() * 100), ("doubled", (g >= 1).mean() * 100))}
    return {**out, "above_pct": number(now.quantile(.8) * 100)}


def how_many(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series, sizes=(1, 5, 10, 20, 50), draws: int = 50_000) -> dict:
    """Random members bought with equal money at the start of each year since 2010 and held for a year: how often they trailed the
    index by 10 points or more. The draws are always the same ones, and so many that ten other sets of them say the same whole numbers."""
    rng, kept, own = np.random.default_rng(7), _kept(prices).to_numpy(float), on_days(index, prices.index).to_numpy(float)
    out: dict[int, list[float]] = {k: [] for k in sizes}
    for y in range(2010, prices.index[-1].year + 1):
        i = int(prices.index.searchsorted(pd.Timestamp(f"{y}-01-01")))
        if i + YEAR >= len(prices):
            break
        r = (kept[i + YEAR] / prices.to_numpy(float)[i] - 1)[members.to_numpy(bool)[i]]
        r, level = r[~np.isnan(r)], own[i + YEAR] / own[i] - 1
        for k in sizes:
            out[k].append(float((by_chance(r, k, draws, rng) <= level - .10).mean() * 100))
    return {str(k): number(np.mean(v), 0) for k, v in out.items()} | {"years": len(out[sizes[0]])}


def early_look(prices: pd.DataFrame, ends: pd.DataFrame, early: pd.DataFrame, rules, top: int = 20) -> dict | None:
    """What a look at the selling rules a few days early is worth. The 20 strongest shares of a month's end are judged by `rules`
    (exit_watch.Rules) at the next month's end and on `early`'s day before it: how many of those that broke a rule early broke one at
    the end too, and how many of those that broke none did. `ends`, `early`: rank_history.snapshots of those days."""
    high = prices.rolling(YEAR, min_periods=120).max()
    below = (prices < prices.ewm(span=50).mean()) & (prices < prices.ewm(span=rules.exit_ema).mean())
    broken = lambda d, held, place: (prices.loc[d, held] < rules.high_pct * high.loc[d, held]) | below.loc[d, held] | (place.reindex(held) > rules.buffer_n)  # noqa: E731
    place = lambda f: {d: g.set_index("symbol")["rank"] for d, g in f.groupby("date")}  # noqa: E731
    at, before, seen = place(ends), place(early), []
    for a, b in zip(sorted(at), sorted(at)[1:]):
        c = max((d for d in before if a < d < b), default=None)
        if c is None:
            continue
        held = at[a].dropna().nsmallest(top).index
        seen.append(pd.DataFrame({"early": broken(c, held, before[c]), "end": broken(b, held, at[b])}))
    if not seen:
        return None
    x = pd.concat(seen)
    return {"failed_then_left_pct": number(x[x["early"]]["end"].mean() * 100, 0), "passed_then_left_pct": number(x[~x["early"]]["end"].mean() * 100, 0),
            "failed": int(x["early"].sum()), "passed": int((~x["early"]).sum())}


def _best(ranked: pd.DataFrame, top: int = 20) -> dict[pd.Timestamp, list[str]]:
    return {d: g.nlargest(top, "score")["symbol"].tolist() for d, g in ranked[ranked["in_index"]].dropna(subset=["score"]).groupby("date")}


def month_ends(index: pd.DatetimeIndex) -> pd.Series:
    """The last session of each month, by month."""
    days = pd.Series(index, index=index.to_period("M"))
    return days.groupby(level=0).last()


def bad_months(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series, best: dict, limit: float = -.05) -> dict | None:
    """In the months in which the index fell 5% or more: how many of the 20 strongest shares of the month before fell with it (half of the
    months: at least so many; a quarter of them: at most so many), and how many of any 20 members would have."""
    ends, kept = month_ends(prices.index), _kept(prices)
    own, seen = on_days(index, prices.index), []
    for a, b in zip(ends, ends[1:]):
        if a not in best or own[b] / own[a] - 1 > limit:
            continue
        moved = kept.loc[b] / prices.loc[a] - 1
        seen.append((int((moved[best[a]] < 0).sum()), float((moved[members.loc[a]].dropna() < 0).mean() * 20)))
    if len(seen) < 8:
        return None
    x = pd.DataFrame(seen, columns=["best", "any"])
    return {"months": len(x), "half_at_least": int(x["best"].quantile(.5, interpolation="lower")), "quarter_at_most": int(x["best"].quantile(.25, interpolation="lower")),
            "any_20": number(x["any"].median(), 0)}


def best_two(prices: pd.DataFrame, index: pd.Series, best: dict) -> dict | None:
    """The 20 strongest shares at a year's end, held through the next year: in how many years they beat the index, and in how many without
    the two that did best."""
    from src.engine.rebalance_calendar import closes_month
    ends, kept, rows = month_ends(prices.index), _kept(prices), []
    own = on_days(index, prices.index)
    for y in range(2010, prices.index[-1].year + 1):
        a, b = ends.get(pd.Period(f"{y - 1}-12", "M")), ends.get(pd.Period(f"{y}-12", "M"))
        if a not in best or b is None or (b == prices.index[-1] and not closes_month(b)):
            continue
        r, level = (kept.loc[b, best[a]] / prices.loc[a, best[a]] - 1).sort_values(), own[b] / own[a] - 1
        rows.append((r.mean() > level, r.iloc[:-2].mean() > level))
    if len(rows) < 8:
        return None
    return {"years": len(rows), "beat": int(sum(r[0] for r in rows)), "without_best_two": int(sum(r[1] for r in rows))}


SECTORS = ("nifty_auto", "nifty_bank", "nifty_energy", "nifty_fmcg", "nifty_it", "nifty_media", "nifty_metal", "nifty_pharma", "nifty_realty")


def led_again(closes: pd.DataFrame, sectors=SECTORS) -> dict | None:
    """In how many years the sector index that did best the year before did best again. NSE's nine sector indices the site has since 2012."""
    from src.engine.rebalance_calendar import closes_month
    have = [s for s in sectors if s in closes]
    year = closes[have].dropna(how="all").ffill()
    if year.empty:                       # none of them is here today: this one sentence is left out
        return None
    last = year.groupby(year.index.year).last()
    if year.index[-1].month < 12 or not closes_month(year.index[-1]):
        last = last.iloc[:-1]
    first = last.pct_change().dropna().idxmax(axis=1)
    again = int((first == first.shift()).sum())
    return {"years": len(first) - 1, "times": again, "by_chance": number((len(first) - 1) / len(have), 4), "from_year": int(first.index[0])} if len(first) > 5 else None


def top_places(ranked: pd.DataFrame, top: int = 20) -> dict | None:
    """How many of the `top` strongest shares were still among them one, three and twelve months later, on average. `ranked`: rows of
    (date, symbol, score) at month ends (rank_history.snapshots)."""
    best = {d: set(g.nlargest(top, "score")["symbol"]) for d, g in ranked.dropna(subset=["score"]).groupby("date")}
    days = sorted(best)
    if len(days) < 25:
        return None
    return {f"after_{h}": number(np.mean([len(best[a] & best[b]) for a, b in zip(days, days[h:])]), 4) for h in (1, 3, 12)} | {"months": len(days)}
