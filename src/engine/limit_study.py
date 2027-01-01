"""What became of shares that closed at their lowest price allowed, since April 2016 (S389). Read by Market and the Guide, written once a week by
scripts/build_price_limits.py into data/at_limit_study.json.

Definitions, as approved with the drawings of 30 December 2026:
  stuck          one price all day, the lowest allowed. The other kind: the share still moved that day and closed at its lowest price allowed.
  free           it did not close at its lowest price allowed on its next session. Every share of the main board, those since gone too; a share that
                 did not trade within five sessions after is left out (it was suspended, or its last day has no next one yet).
  a spell        sessions running that closed at the lowest price allowed, both kinds, counted from a day on which the share was in the 150 middle, 250
                 small or 250 micro companies (micro from October 2021).
  a year after   248 sessions after the last day of a spell of three or more, on adjusted closes; each company once, by its first such
                 spell (eight companies have a quarter of them)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine import index_universe, membership
from src.loaders.price_limits import MAIN

NEXT_WITHIN, YEAR = 5, 248
WORST = pd.Timestamp("2020-03-23")
BY_SIZE = {"Nifty 100": ("nifty_50", "nifty_next_50"), "150 middle-sized": ("nifty_midcap_150",), "250 small": ("nifty_smallcap_250",)}
SPELLS = ("nifty_midcap_150", "nifty_smallcap_250", "nifty_microcap_250")


def chain(changes: pd.DataFrame, symbols) -> dict[str, str]:
    """{code: today's code} by the exchange's list of changes."""
    then, out = dict(zip(changes["old"], changes["new"])), {}
    for s in set(symbols):
        now, seen = s, {s}
        while then.get(now) and then[now] not in seen:
            now = then[now]
            seen.add(now)
        out[s] = now
    return out


def _mask(keys, days: pd.DatetimeIndex, codes: dict[str, str], names: pd.Index) -> pd.DataFrame:
    """Member or not on each day, by today's code; no list yet: nobody."""
    out = np.zeros((len(days), len(names)), bool)
    at = {n: i for i, n in enumerate(names)}
    for key in keys:
        history = index_universe.index_history(key)
        if not history:
            continue
        starts = sorted({pd.Timestamp(history["baseline"]["date"]), *(pd.Timestamp(c["date"]) for c in history["changes"])})
        for a, b in zip(starts, [*starts[1:], pd.Timestamp.max], strict=True):
            span = (days >= a) & (days < b)
            if span.any():
                who = [at[c] for c in {codes.get(s, s) for s in membership.members_on(history, a, canonical=True) or ()} if c in at]
                out[np.ix_(span, who)] = True
    return pd.DataFrame(out, index=days, columns=names)


def runs(stuck: np.ndarray) -> list[tuple[int, int]]:
    """(first, length) of each unbroken run of True."""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], stuck.astype("int8"), [0]])))
    return [(int(a), int(b - a)) for a, b in zip(edge[::2], edge[1::2], strict=True)]


def count(raw: pd.DataFrame, events: pd.DataFrame, changes: pd.DataFrame, closes: pd.DataFrame | None = None) -> dict:
    """`raw`: date, symbol, series, volume of every session; `events`: price_limits.events(); `closes`: the long file's adjusted closes."""
    traded = raw.loc[raw["series"].isin(MAIN) & (raw["volume"] > 0), ["date", "symbol"]]
    days = pd.DatetimeIndex(sorted(traded["date"].unique()))
    codes = chain(changes, [*traded["symbol"].unique(), *events["symbol"].unique()])
    t = traded.assign(key=traded["symbol"].map(codes), i=days.get_indexer(traded["date"])).sort_values(["key", "i"]).drop_duplicates(["key", "i"])
    low = events[(events["side"] == "L") & events["series"].isin(MAIN) & events["date"].isin(days)]
    low = low.assign(key=low["symbol"].map(codes), i=days.get_indexer(low["date"])).drop_duplicates(["key", "i"], keep="last")
    t = t.merge(low[["key", "i", "all_day"]], on=["key", "i"], how="left")
    g = t.groupby("key", sort=False)
    t["next"], t["gap"] = g["all_day"].shift(-1), g["i"].shift(-1) - t["i"]
    q = t[t["all_day"].notna() & (t["gap"] <= NEXT_WITHIN)]
    free = q["next"].isna().groupby(q["all_day"]).agg(["mean", "size"])
    of = lambda k: (round(float(free.at[k, "mean"]) * 100), int(free.at[k, "size"])) if k in free.index else (None, 0)  # noqa: E731
    out = {"from": f"{days[0]:%Y-%m-%d}", "to": f"{days[-1]:%Y-%m-%d}", "shares": int(t["key"].nunique()),
           "one_price": of(1)[0], "one_price_days": of(1)[1], "moved": of(0)[0], "moved_days": of(0)[1]}

    names = pd.Index(sorted(low["key"].unique()))
    grid = np.zeros((len(days), len(names)), bool)
    grid[low["i"].to_numpy(), names.get_indexer(low["key"])] = True
    # the worst day by size: of the members that traded that day
    worst = {}
    if WORST in days:
        who = pd.Index(sorted(t.loc[t["i"] == days.get_loc(WORST), "key"]))
        hit = set(low.loc[low["date"] == WORST, "key"])
        for size, keys in BY_SIZE.items():
            m = _mask(keys, pd.DatetimeIndex([WORST]), codes, who).iloc[0]
            if m.any():
                worst[size] = round(sum(s in hit for s in m.index[m]) / int(m.sum()) * 100)
        out["worst_day"] = {"on": f"{WORST:%Y-%m-%d}", "of_100": worst}

    member = _mask(SPELLS, days, codes, names).to_numpy()
    spells = [(names[j], i, n) for j in np.flatnonzero(grid.any(axis=0)) for i, n in runs(grid[:, j]) if member[i, j] and i + n < len(days)]
    if spells:
        s = pd.DataFrame(spells, columns=["key", "i", "n"])
        part = lambda a, b=10**6: round(float(s["n"].between(a, b).mean()) * 100)  # noqa: E731
        out["spells"] = {"n": len(s), "companies": int(s["key"].nunique()), "one": part(1, 1), "two": part(2, 2), "three_four": part(3, 4), "five": part(5)}
        if closes is not None and len(closes):
            out["spells"].update(_year_after(s[s["n"] >= 3], closes, days, codes, member, names))
    return out


def _year_after(s: pd.DataFrame, closes: pd.DataFrame, days: pd.DatetimeIndex, codes: dict, member: np.ndarray, names: pd.Index) -> dict:
    px = closes.rename(columns=lambda c: codes.get(c, c))
    px = px.loc[:, ~px.columns.duplicated(keep="last")].reindex(days).ffill(limit=10)
    size = {k: _mask((k,), days, codes, px.columns).to_numpy() for k in SPELLS}
    every = px.to_numpy("float64")
    rows = []
    for x in s.sort_values(["key", "i"]).itertuples():
        end = x.i + x.n - 1
        if end + YEAR >= len(days) or x.key not in px.columns:
            continue
        j = px.columns.get_loc(x.key)
        ret = every[end + YEAR] / every[end] - 1
        own = next((m for m in size.values() if m[x.i, j]), None)
        usual = np.nanmedian(np.where(own[end], ret, np.nan)) if own is not None and np.isfinite(np.where(own[end], ret, np.nan)).any() else np.nan
        if np.isfinite(ret[j]) and np.isfinite(usual):
            rows.append((x.key, ret[j], usual))
    if len(rows) < 30:
        return {}
    r = pd.DataFrame(rows, columns=["key", "ret", "usual"]).groupby("key").first()
    return {"year_after": round(float(r["ret"].median()) * 100), "usual_after": round(float(r["usual"].median()) * 100), "year_companies": len(r), "year_cases": len(rows)}
