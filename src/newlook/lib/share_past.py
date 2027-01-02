"""The shares inside an index, counted on each date from the members of that date: how the middle one did beside the index, how many are above
their average, how far below their highs, who came back, what became of the companies of 2010. `prices` is a daily frame with the companies
that left (past_prices.daily), `members` the same days' membership (pit_breadth.member_mask). A company that left the exchange keeps its last
price. Percent throughout.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.core import once
from src.engine.breadth import ema_warmup
from src.engine.peer_index import on_or_before, window_return
from src.newlook.lib.book_figures import iso, number, to_show

YEAR = 252
TEN = 10            # sessions a missing close is carried over at a start


def moved(prices: pd.DataFrame, symbols, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    """What each of `symbols` did from `start` to `end`, in percent: the rule of market_figures.three_ways."""
    once.step()
    px = prices.reindex(columns=[s for s in symbols if s in prices.columns])
    a, b = px[:start].tail(TEN).ffill(), px[start:end].ffill()
    return pd.Series(dtype=float) if a.empty or b.empty else ((b.iloc[-1] / a.iloc[-1] - 1) * 100).dropna()


def points_ahead(own: pd.Series, market: pd.Series, start: pd.Timestamp) -> pd.Series:
    """Day by day since `start`: the return of an index less the market's, in points, as every sentence of the page says it. One divided by the
    other would be another figure (-3.1% against -0.6%: 2.5 points, but 2.6%)."""
    days = own.index.intersection(market[start:].index)
    return (own[days] / own[:start].iloc[-1] - market[days] / market[start:].iloc[0]) * 100 if len(own[:start]) else pd.Series(dtype=float)


def by_chance(change: np.ndarray, shares: int, lists: int, rng: np.random.Generator) -> np.ndarray:
    """What each of `lists` lists of `shares` shares drawn by chance did, equal money in each: all of them shuffled and dealt out into lists, again
    and again, in one step."""
    hands = max(1, len(change) // shares)
    dealt = rng.permuted(np.tile(change, (-(-lists // hands), 1)), axis=1)[:, :hands * shares]
    return dealt.reshape(len(dealt) * hands, -1).mean(axis=1)[:lists]


def of_the_day(prices: pd.DataFrame, members: pd.Series, day: pd.Timestamp) -> dict | None:
    """How many of the day's members rose, fell and stood still on `day`."""
    i = prices.index.get_loc(day)
    cols = [c for c in members.index[members] if c in prices.columns]
    if not i or not cols:
        return None
    change = (prices[cols].iloc[i] / prices[cols].iloc[max(0, i - TEN):i].ffill().iloc[-1] - 1).dropna()
    return {"up": int((change > 0).sum()), "down": int((change < 0).sum()), "same": int((change == 0).sum()), "of": len(cols), "before": iso(prices.index[i - 1])}


def one_hundred(change: pd.Series, mine: float = -25) -> dict | None:
    """The shares of a year as a hundred, lowest first, and how many did worse than `mine` percent."""
    if len(change) < 100:
        return None
    whole = lambda v: number(v * 100, 0)  # noqa: E731
    return {"bars": [number(np.percentile(change, j - .5)) for j in range(1, 101)], "worse": whole((change < mine).mean()), "better": 100 - whole((change < mine).mean()),
            "middle": to_show(change.median(), 1), "fell": whole((change < 0).mean()), "gained": whole((change >= 20).mean()), "of": len(change), "mine": mine}


STEPS = (-1e9, -50, -30, -20, -10, 0, 10, 20, 50, 100, 1e9)


def spread(change: pd.Series) -> dict | None:
    """How many shares lie in each step from halved to doubled; how many are back at their price, and the middle one. None when no share is known."""
    if not len(change):
        return None
    n = pd.cut(change, STEPS, right=False).value_counts(sort=False)
    return {"rows": [int(v) for v in n], "of": len(change), "back": number((change >= 0).mean() * 100, 0), "middle": number(change.median(), 0)}


# ── above their average, by size ──────────────────────────────────────────────

def above_average(prices: pd.DataFrame, span: int = 200) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(above its own average, could be read) for each share and day: the site's average, recent days counting more, from
    as many closes on as breadth_history.csv asks (engine/breadth.ema_warmup: 160 for 200 days, 30 for 50; it asked 40 here, S259)."""
    average = prices.ewm(span=span, min_periods=ema_warmup(span)).mean()
    can = prices.notna() & average.notna()
    return (prices > average) & can, can


def share_of(above: pd.DataFrame, can: pd.DataFrame, members: pd.DataFrame) -> pd.Series:
    """Of 100 members of each day, how many are above; days on which fewer than half could be read are left out."""
    cols, days = members.columns, members.index
    m = members.to_numpy(bool)
    a, c = above.reindex(index=days, columns=cols).to_numpy(bool) & m, can.reindex(index=days, columns=cols).to_numpy(bool) & m
    n, of = c.sum(axis=1), m.sum(axis=1)
    return pd.Series(np.where(n * 2 >= np.maximum(of, 1), a.sum(axis=1) / np.maximum(n, 1) * 100, np.nan), index=days).dropna()


def unrounded(file: pd.DataFrame, prices: pd.DataFrame, members: pd.DataFrame) -> pd.DataFrame:
    """breadth_history.csv with its shares above the two averages as they were before the file cut them to two decimals: 345 of 742 stands there as
    46.50, and the page would round that to 47. How many members were read on a day comes from the closes, how many of them stood above from the
    file's figure; where the two do not give that figure again, it stays."""
    seen = prices.notna()
    have, inside, out = seen.cumsum(), members.to_numpy(bool), file.copy()
    for span in (200, 50):
        can = (seen & (have >= ema_warmup(span))).reindex(index=members.index, columns=members.columns, fill_value=False).to_numpy(bool)
        of = pd.Series((can & inside).sum(axis=1), index=members.index, dtype=float).reindex(file.index)
        held = file[f"above_{span}"]
        again = (held * of / 100).round() / of * 100
        out[f"above_{span}"] = again.where((again - held).abs() < .0051, held)
    return out


def to_day(file: pd.DataFrame, prices: pd.DataFrame, members: pd.DataFrame, day: pd.Timestamp) -> pd.DataFrame:
    """breadth_history.csv carried to `day`: the file is made again some minutes after the closes of an evening are in, and until then a page said "the count has
    not arrived" of a day whose closes it held and two other pages had counted (1 January 2027, S415). The days after the file's last one are counted
    here by the file's own rules: the shares above their two averages, and the new one-year highs and lows. A day on which fewer than half of
    the members have a price stays missing."""
    from src.engine.market_questions import _hl_flags
    if not len(file):
        return file
    days = members.index[(members.index > file.index[-1]) & (members.index <= day)]
    if not len(days):
        return file
    m, new = members.loc[days], pd.DataFrame(index=days)
    for span in (200, 50):
        new[f"above_{span}"] = share_of(*above_average(prices, span), m)
    year = prices.loc[prices.index[max(prices.index.get_loc(days[0]) - 300, 0)]:days[-1]]
    highs, lows, can = _hl_flags(year, members.reindex(year.index))
    enough = can.sum(axis=1)[days] * 2 >= m.sum(axis=1)
    for name, f in (("highs", highs), ("lows", lows), ("total", can)):
        if f"hl252_{name}" in file:
            new[f"hl252_{name}"] = f.sum(axis=1)[days].where(enough)
    new = new.dropna(subset=["above_200"])
    return pd.concat([file, new.reindex(columns=file.columns)]) if len(new) else file


def spells(share: pd.Series, below: float, back: float) -> dict:
    """The times fewer than `below` of 100 stood above, each until `back` was reached again: trading days, both ends counted; the one that
    runs, when one does."""
    s, seen, start = share.dropna(), [], None
    for i, v in enumerate(s):
        if start is None and v < below:
            start = i
        elif start is not None and v >= back:
            seen.append(i - start + 1)
            start = None
    return {"earlier": len(seen), "shortest": min(seen, default=None), "longest": max(seen, default=None), "middle": number(np.median(seen), 0) if seen else None,
            "since": None if start is None else iso(s.index[start]), "days": None if start is None else len(s) - start}


# ── below their highs: the index and its middle share ─────────────────────────

def gap_by_day(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series) -> pd.DataFrame:
    """middle, index, gap on each day: how far the middle member and the index stand below their own highest close of a year, and the
    points between them (the rule of market_figures.below_highs)."""
    from src.core.config import HIGH_52W_MIN_OBSERVATIONS
    from src.engine.calendar_momentum import rolling_year
    px = prices.reindex(columns=members.columns)
    d = ((px / rolling_year(px, HIGH_52W_MIN_OBSERVATIONS).max() - 1) * 100).reindex(members.index).where(members)
    middle, own = d.median(axis=1).dropna(), index.dropna()
    level = ((own / rolling_year(own, 1).max() - 1) * 100).reindex(middle.index)
    return pd.DataFrame({"middle": middle, "index": level, "gap": level - middle}).dropna()


def gaps(day: pd.DataFrame, prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series, wide: float = 17.5, near: float = -5) -> list[dict]:
    """The times the index stood within 5% of its high while the middle share was `wide` points further down, each until the gap was a usual
    one again: what the index and the middle share did in between. The last may still run (`to` None)."""
    usual, out, on = day["gap"].median(), [], None

    def row(a: pd.Timestamp, b: pd.Timestamp, over: bool) -> dict:
        r = moved(prices, members.columns[members.loc[a]], a, b)
        i = window_return(index, a, b, as_percent=True)
        return {"from": iso(a), "to": iso(b) if over else None, "index": number(i), "middle": number(r.median()), "caught_up": bool(r.median() > i) if over else None}
    for d, (_, level, gap) in zip(day.index, day.to_numpy()):
        if on is None:
            on = d if level >= near and gap >= wide else None
        elif gap <= usual:
            out.append(row(on, d, True))
            on = None
    if on is not None:
        out.append(row(on, day.index[-1], False))
    return out


# ── coming back ───────────────────────────────────────────────────────────────

FAR = ((10, 20), (20, 30), (30, 50), (50, 70), (70, 100))


def come_back(prices: pd.DataFrame, members: pd.DataFrame) -> dict:
    """Members at each month's end since 2010 by how far below their one-year high they were: how many touched that price again within one
    and three years. And for those 20 to 30% below: how many of all members of the same days rose as much within a year."""
    px, high = prices.to_numpy(float), prices.rolling(YEAR, min_periods=126).max().to_numpy(float)
    kept, at = prices.ffill(limit=TEN).to_numpy(float), pd.Series(np.arange(len(prices)), index=prices.index)
    ends = at[members.index[0]:members.index[-1]].groupby(lambda d: d.to_period("M")).last()
    seen, back, same = {(k, y): [] for k in FAR for y in (1, 3)}, [], []
    for i in ends:
        row = members.loc[prices.index[i]] if prices.index[i] in members.index else None
        if row is None:
            continue
        cols = prices.columns.get_indexer(members.columns[row])
        now, top = kept[i, cols], high[i, cols]
        ok = np.isfinite(now) & np.isfinite(top)
        cols, now, top = cols[ok], now[ok], top[ok]
        far = (1 - now / top) * 100
        for y, n in ((1, 248), (3, 744)):
            if i + n >= len(px):
                continue
            with np.errstate(all="ignore"):
                best = np.nanmax(np.vstack([px[i + 1:i + n + 1][:, cols], np.full(len(cols), -1.)]), axis=0)
            hit = best >= top * .9999
            for k in FAR:
                seen[(k, y)].append(hit[(far > k[0]) & (far <= k[1])])
            if y == 1:
                g = (far > 20) & (far <= 30)
                rose = np.sort(best / now)
                back.append(hit[g])
                same.append(1 - np.searchsorted(rose, top[g] * .9999 / now[g]) / max(1, len(rose)))
    pct = lambda x: number(np.concatenate(x).mean() * 100, 0) if len(x) and sum(map(len, x)) else None  # noqa: E731
    return {"rows": [[f"{a} to {b}" if b < 100 else f"{a} or more", pct(seen[((a, b), 1)]), pct(seen[((a, b), 3)])] for a, b in FAR],
            "back": pct(back), "rose_as_much": pct(same)}


# ── years ─────────────────────────────────────────────────────────────────────

def kept_for(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series, years=(1, 3, 5)) -> list[dict]:
    """The members at each quarter's end since 2010, held for so many years: in the middle case of these starts, how many of 100 were below
    their buying price, what the middle share made and what the index."""
    ends = pd.Series(members.index, index=members.index).groupby(members.index.to_period("Q")).last()
    ends = sorted({members.index[0], *ends})
    out, last = [], prices.index[-1]
    for y in years:
        seen = []
        for a in ends:
            if a + pd.DateOffset(years=y) > last:
                continue
            b = on_or_before(prices.index, a + pd.DateOffset(years=y))
            r = moved(prices, members.columns[members.loc[a]], a, b)
            i = window_return(index, a, b, as_percent=True)
            if len(r) and i is not None:
                seen.append(((r < 0).mean() * 100, r.median(), i))
        if seen:
            x = np.median(np.array(seen), axis=0)
            out.append({"years": y, "below": number(x[0], 0), "middle": number(x[1], 4), "index": number(x[2], 4), "starts": len(seen)})
    return out


def usual_beat(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series) -> dict | None:
    """Of 100 members how many beat the index over twelve months, in the middle case of the month ends since the index began."""
    own, seen = index.dropna(), []
    for b in pd.Series(members.index, index=members.index).groupby(members.index.to_period("M")).last():
        a = on_or_before(own.index, b - pd.DateOffset(years=1))
        if a is None or a < members.index[0]:
            continue
        r, i = moved(prices, members.columns[members.loc[on_or_before(members.index, a)]], a, b), window_return(own, a, b, as_percent=True)
        if len(r):
            seen.append((r > i).mean() * 100)
    return {"pct": number(np.median(seen), 0), "months": len(seen)} if len(seen) >= 12 else None


def flat_years(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series, flat: float = 5, mine: float = -25) -> dict | None:
    """In the twelve months to each month's end since 2011 in which the index moved by `flat` percent at most: of 100 members how many did
    worse than `mine` percent, on average."""
    own, seen = index.dropna(), []
    for b in pd.Series(members.index, index=members.index).groupby(members.index.to_period("M")).last():
        a = on_or_before(own.index, b - pd.DateOffset(years=1))
        i = None if a is None or a < members.index[0] else window_return(own, a, b, as_percent=True)
        if i is not None and abs(i) <= flat and len(r := moved(prices, members.columns[members.loc[on_or_before(members.index, a)]], a, b)):
            seen.append((r <= mine).mean() * 100)
    return {"pct": number(np.mean(seen), 0), "spans": len(seen)} if len(seen) >= 6 else None


def since_2010(prices: pd.DataFrame, members: pd.DataFrame, index: pd.Series) -> dict | None:
    """What became of the members of the first day of January 2010, beside the index: of 100, how many are ahead of it, up but behind it,
    down by less than half, down by half or more."""
    a, b = members.index[0], prices.index[-1]
    r, i = moved(prices, members.columns[members.loc[a]], a, b), window_return(index, a, b, as_percent=True)
    if len(r) < 100 or i is None:
        return None
    pct = lambda q: number(q.mean() * 100, 0)  # noqa: E731
    gone = int(sum(prices[s].last_valid_index() < b - pd.Timedelta(days=40) for s in r.index))
    return {"rows": [pct(r > i), pct((r <= i) & (r >= 0)), pct((r < 0) & (r > -50)), pct(r <= -50)], "below": pct(r < 0), "of": len(r), "gone": gone,
            "from": iso(a), "middle": number(r.median(), 0), "index": number(i, 0)}


def year_by_size(prices: pd.DataFrame, sizes: dict[str, pd.DataFrame], indices: dict[str, pd.Series], first: int = 2010) -> list[dict]:
    """For each year since `first` and each list: the worst tenth, the middle and the best tenth of the members of the last trading day before
    it, how many of 100 rose, and what the list's own index did. The running year to the last close."""
    days, out = prices.index, []
    for y in range(first, days[-1].year + 1):
        a, b = on_or_before(days, pd.Timestamp(y - 1, 12, 31)), on_or_before(days, pd.Timestamp(y, 12, 31))
        if b <= a:
            continue
        for name, m in sizes.items():
            on = m.index[m.index <= a]
            if not len(on) or (a - on[-1]).days > 7:
                if not (y == first and (m.index[0] - a).days <= 7):
                    continue
                on = m.index[:1]
            r = moved(prices, m.columns[m.loc[on[-1]]], a, b)
            if len(r) < 20:
                continue
            i = indices.get(name)
            i = None if i is None or i.dropna().empty or i.dropna().index[0] > a or i.dropna().index[-1] < b else window_return(i, a, b, as_percent=True)
            out.append({"y": y, "size": name, "n": len(r), "lo": to_show(r.quantile(.1), 1), "mid": to_show(r.median(), 1), "hi": to_show(r.quantile(.9), 1),
                        "rose": number((r > 0).mean() * 100, 0), "ix": number(i)})
    return out


# ── groups and money ──────────────────────────────────────────────────────────

def middles(change: pd.Series, groups: dict[str, str], enough: int = 10) -> list[list]:
    """[group, middle change, companies] of the groups with `enough` companies or more, best first."""
    g = change.groupby(change.index.map(groups)).agg(["median", "count"])
    g = g[g["count"] >= enough].sort_values("median", ascending=False)
    return [[k, to_show(m, 1), int(n)] for k, m, n in g.itertuples()]


def lately_new(is_high: pd.DataFrame, is_low: pd.DataFrame, today: list[str], groups: dict[str, str], sessions: int = 20) -> dict[str, list[int]]:
    """{group: [companies, how many closed at a one-year high within the last `sessions` trading days, how many at a low]}, today's members."""
    cols = [s for s in today if s in is_high.columns]
    hi, lo = is_high[cols].tail(sessions).any(), is_low[cols].tail(sessions).any()
    of = pd.Series(cols, index=cols).map(groups)
    return {k: [len(g), int(hi[g.index].sum()), int(lo[g.index].sum())] for k, g in of.dropna().groupby(of.dropna())}


def ten_made(value: pd.Series, change: pd.Series, top: int = 10) -> int | None:
    """How much of 100 of the members' net gain in value the `top` largest gains are. `value`: what each company is worth now, `change` in %."""
    v = value.reindex(change.index).dropna()
    gain = (v - v / (1 + change.reindex(v.index) / 100)).sort_values(ascending=False)
    return None if len(v) < .9 * len(change) or gain.sum() <= 0 else int(number(gain.head(top).sum() / gain.sum() * 100, 0))


def traded(close: pd.DataFrame, volume: pd.DataFrame, symbols, sessions: int = 20) -> float | None:
    """₹ crore traded on a usual day in the middle one of `symbols`: of each share the middle of its last `sessions` trading days, as every other page
    counts it. The average of the days made ₹52 Cr of what the Screener calls ₹31 Cr: a few large days weigh in it (S415)."""
    from src.newlook.lib import shares
    each = shares.usual_day(shares.rupees_traded(close[[s for s in symbols if s in close.columns]], volume), sessions).dropna()
    return number(each.median(), 0) if len(each) >= .8 * len(list(symbols)) else None
