"""What the Data page says is right and what it says is wrong, found by holding the site's own files against each other: the closes the
places are counted from, NSE's long daily file, the all-time highs, the steps our own rule took out. No share has code of its own: a fault
that is mended leaves the page by itself, a new one comes on it."""
from __future__ import annotations

import pandas as pd

from src.newlook.lib import past_prices
from src.newlook.lib.book_figures import iso, number, to_show

APART = .01             # two files that differ by more than this are not one price
HALVES = pd.Timedelta(days=7)


def equal_closes(cmp_: pd.Series, exchange: pd.DataFrame, day: pd.Timestamp) -> dict:
    """Of the ranked shares' closes: how many NSE's long file holds for that day too, and which of them are not the same."""
    if exchange.empty or exchange.index[-1] != day:
        return {"held": 0, "not": [], "to": iso(exchange.index[-1]) if len(exchange) else None}
    theirs = exchange.loc[day].reindex(cmp_.index).dropna()
    return {"held": len(theirs), "not": [s for s in theirs.index if not abs(theirs[s] - cmp_[s]) < .006], "to": iso(day)}


def high_faults(ranking: pd.DataFrame, exchange: pd.DataFrame, older: pd.DataFrame | None = None) -> tuple[dict[str, list], int, int, int]:
    """({code: [the high the site shows, the highest close of the long file, its day]} where the two part by over 1%, how many stand too low,
    how many too high, how many could be compared). Too low: a close of the long file is higher. Too high: on the very day of the
    high the long file's close is lower; without that day in the file nothing is said. `older`: the highest closes since 1997 (closes_beside.highest),
    for a share whose own is older than the long file (IFCI, GMR Airports). A high of the one count (S368) is compared and right: it was counted from
    this very file, less what the file still has wrong (SIYSIL: 1,011.86, where the file says 1,134.50)."""
    out, low, high, can = {}, 0, 0, 0
    for s, h, d, source in zip(ranking["Symbol"], ranking["ATH"], ranking["ATH Date"], ranking.get("ATH Source", ranking["Symbol"])):
        if s not in exchange.columns or h is None or h != h:
            continue
        p = exchange[s].dropna()
        if p.empty:
            continue
        can += 1
        if str(source).startswith("counted"):
            continue
        top, day = float(p.max()), p.idxmax()
        if older is not None and s in older.index and older.at[s, "day"] < p.index[0] and older.at[s, "high"] > top:
            top, day = float(older.at[s, "high"]), older.at[s, "day"]
        if h / top < 1 - APART:
            low += 1
        elif h / top > 1 + APART and pd.notna(d) and pd.Timestamp(d) in p.index and h / float(p[pd.Timestamp(d)]) > 1 + APART:
            high += 1
        else:
            continue
        out[s] = [number(h, 2), number(top, 2), iso(day)]
    return out, low, high, can


def two_files(prices: pd.DataFrame, exchange: pd.DataFrame, day: pd.Timestamp) -> dict[str, list[float]]:
    """{code: [a year ago by the long file, by the file the places are counted from]} where the two part by over 1%."""
    ago = day - pd.DateOffset(years=1)
    a, b = exchange[ago - HALVES:ago].ffill(), prices[ago - HALVES:ago].ffill()
    both = [s for s in prices.columns if s in exchange.columns]
    if a.empty or b.empty:
        return {}
    a, b = a.iloc[-1][both], b.iloc[-1][both]
    apart = ((a / b - 1).abs() > APART) & a.notna() & b.notna()
    return {s: [number(a[s], 2), number(b[s], 2)] for s in apart.index[apart]}


def place_with(prices: pd.DataFrame, codes: list[str], right: pd.DataFrame, day: pd.Timestamp) -> dict[str, int]:
    """The place each of `codes` would have had on `day` if its own prices stood as in `right`, all others unchanged. Its own stand where `right` has
    none yet: the exchange's file is later than the site's prices on most evenings. A share that has no place then is left out."""
    from src.engine.rank_history import snapshots
    out = {}
    for s in codes:
        mended, last = prices.copy(), right[s].last_valid_index()
        if last is None:
            continue
        mended[s] = right[s].reindex(prices.index).where(prices.index <= last, prices[s])
        score = snapshots(past_prices.one_block(mended), [day]).set_index("symbol")["score"]
        if pd.notna(score.get(s)):
            out[s] = int(score.rank(ascending=False, method="first")[s])
    return out


def steps_taken_out(events: list[dict], exchange: pd.DataFrame, now: dict[str, str]) -> list[list]:
    """[day, code, move in %, 1 for what looked like a split or free shares, 1 when the move still stands in the long file (it was real), None without that file],
    newest first; one step under two codes is one. `now`: {a code of then: today's}."""
    seen, out = set(), []
    for e in sorted(events, key=lambda e: e["date"], reverse=True):
        s = now.get(e["symbol"], e["symbol"])
        if (s, e["date"]) in seen or e.get("move") is None:
            continue
        seen.add((s, e["date"]))
        p = next((exchange[c].dropna() for c in (s, e["symbol"]) if c in exchange.columns), pd.Series(dtype=float))
        d = pd.Timestamp(e["date"])
        real = d in p.index and len(p[:d]) > 1 and abs(float(p[d] / p[:d].iloc[-2] - 1) - e["move"]) < .005
        out.append([e["date"], s, number(e["move"] * 100), int(e.get("kind") == "split/bonus"), int(real) if len(exchange) else None])
    return out


def still_a_fall(exchange: pd.DataFrame, code: str, day: str) -> float | None:
    """The change of a share on one old day in the long file, in percent; None without that day."""
    p = exchange[code].dropna() if code in exchange.columns else pd.Series(dtype=float)
    d = pd.Timestamp(day)
    return number((p[d] / p[:d].iloc[-2] - 1) * 100) if d in p.index and len(p[:d]) > 1 else None


def then_and_now(closes: pd.DataFrame, members: pd.DataFrame, today: set[str], first: str = "2009-12-31") -> dict | None:
    """Equal parts of an index since `first` = 100, set new at each month's end: with its members of the time (a share that stopped trading
    keeps its last price for that month), and with today's members alone, as soon as each has a price. The same with the failed ones left
    out says how much of the gap they make. Before costs, without dividends."""
    ends = pd.Series(closes.index, index=closes.index).groupby(closes.index.to_period("M")).last()
    ends = [d for d in ends if d >= pd.Timestamp(first) - pd.Timedelta(days=5)]
    if len(ends) < 24:
        return None
    kept = closes.ffill()
    a, b, c = [100.0], [100.0], [100.0]
    failed = failures(closes)
    now = [s for s in closes.columns if s in today]
    for d0, d1 in zip(ends, ends[1:]):
        r = kept.loc[d1] / kept.loc[d0] - 1
        there = closes.loc[:d0].tail(10).notna().any()
        then = members.loc[d0] & there.reindex(members.columns, fill_value=False)
        mine = then.index[then]
        for line, of in ((a, mine), (b, [s for s in now if there[s]]), (c, [s for s in mine if s not in failed])):
            line.append(line[-1] * (1 + (float(r[of].mean()) if len(of) else 0.0)))
    years = (ends[-1] - ends[0]).days / 365.25
    rate = lambda v: number(((v[-1] / 100) ** (1 / years) - 1) * 100, 4)  # noqa: E731
    return {"d": [iso(d)[:7] for d in ends], "m": [to_show(v, 2) for v in a], "t": [to_show(v, 2) for v in b], "rates": [rate(a), rate(b), rate(c)]}


def stopped(closes: pd.DataFrame, still: set[str]) -> pd.Series:
    """The companies whose prices ended over a month before the file does and that are not among the ones still listed: the last close as
    a part of the highest."""
    last = closes.apply(pd.Series.last_valid_index)
    ended = [s for s in closes.columns if last[s] is not None and last[s] < closes.index[-1] - pd.Timedelta(days=31) and s not in still]
    return pd.Series({s: float(closes[s].dropna().iloc[-1] / closes[s].max()) for s in ended}, dtype=float)


def failures(closes: pd.DataFrame, still: set[str] = frozenset()) -> set[str]:
    """Those of them that ended below a tenth of their high."""
    s = stopped(closes, still)
    return set(s.index[s < .1])

