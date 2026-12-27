"""BSE's closes on the days NSE did not deal in a share, 1997 to 2009 (S331, F92).

NSE's files leave a share out on a day it did not trade there. BSE traded it on about half of those days between August 1998
and 2009, so a holder had a price, and could sell. build_prices.py adds these rows, marked `exchange` BSE, before any action
is taken out: every factor then reaches them as it reaches NSE's own (as src/loaders/bse_fill.py does from 2010).

The rules, set before any backtest was run on the result:
- **only a day without an NSE row**: NSE's close is never replaced;
- **the same share**: on the nearest days both exchanges traded it (up to 10 on each side of the hole, within 60 sessions, 3 at
  least) the middle difference between the two closes is at most 5%. The two differ by 1.2% in an ordinary day of 1998 to 2000;
- **or a thinly traded one, after NSE's last session or in a hole of over 5 sessions** (F95; 20 until 27 Dec 2026): the middle difference is at most 15%, but
  it goes both ways: over up to 60 such days on each side (within 250 sessions, 20 at least) the middle of BSE's close over
  NSE's is within 5% of 1. After 20 silent sessions the Backtest values a share at half its last close, about 50% away from the
  price. BSE's is 5.3% away in a hole and 3.4% after the end in the middle, and 16% and 14% in one day of ten (days NSE did trade,
  hidden and filled by this file). On the day NSE came back from a real hole, BSE's last close was nearer to NSE's than NSE's own
  last after 6 to 10 sessions (8.4% off against 11.0%, 73 holes), about level after 11 to 20 (12.8 and 11.9; in one of ten 32 and
  45, 25 holes), and further after 1 to 5 (7 to 9% against 6%, 1,571 holes): those stay holes, and the last NSE close stands;
- **not within 15 days of an action NSE traded through**: until July 2001 the two exchanges had different ex-dates. An action
  of a day NSE did not deal in the share is dated by BSE's ex-date in actions.csv, and BSE's own price shows it;
- **the 375 days before the share's first NSE session**, so that a share NSE took in late has the year its ranking needs. Counted back
  until BSE is silent for over 10 sessions, or moves by over 30% in a day that actions.csv does not name: a share that began
  in a restructuring (Larsen & Toubro 2004, Bajaj Holdings 2008) has no earlier life as itself;
- **after NSE's last session**, for 500 sessions at most: a share NSE withdrew or suspended while BSE went on. It ends
  before the first silence of over 10 sessions on BSE: a restructuring hides in one, and no table here covers a share that left.
  One that endings.csv calls restructured is not continued at all: BSE kept the code for what was left of it (Wockhardt closed at
  906.80, then 260.40 on 17 Jan 2000, when its drug business had gone);
- **no lone spike**: a day closing over 35% away from both the five closes before and the five after;
- **not 1 January 1998**: BSE's file of that day is wrong for a third of the shares (F91).
Nothing is filled where BSE did not trade either, nor where one of these fails: the hole stays a hole.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NEAR, WITHIN, LEAST, APART = 10, 60, 3, .05
LONG, THIN_APART, LEVEL, LEVEL_NEAR, LEVEL_WITHIN, LEVEL_LEAST = 5, .15, .05, 60, 250, 20
ACTION_DAYS, BEFORE_DAYS, AFTER_END, SILENT = 15, 375, 500, 10
STRAY = 1.35
WRONG = pd.Timestamp("1998-01-01")


def _nearest(both: np.ndarray, i: int, j: int, near: int = NEAR, within: int = WITHIN) -> np.ndarray:
    """Positions of the sessions both exchanges traded, the nearest to the hole [i, j) on each side."""
    a, b = np.searchsorted(both, [i, j])
    before, after = both[max(a - near, 0):a], both[b:b + near]
    return np.r_[before[before >= i - within], after[after < j + within]]


def _thin(c: np.ndarray, own: np.ndarray, both: np.ndarray, i: int, j: int, apart: float) -> bool:
    """The same share, its two closes scattered by thin trading: they differ both ways, and by 5% at most in the middle."""
    at = _nearest(both, i, j, LEVEL_NEAR, LEVEL_WITHIN)
    return bool(apart <= THIN_APART and len(at) >= LEVEL_LEAST and abs(np.median(c[at] / own[at]) - 1) <= LEVEL)


def _stray(close: np.ndarray, filled: np.ndarray) -> np.ndarray:
    """Filled days that are one odd trade; `close` holds the days with a price only."""
    c = pd.Series(close)
    before = pd.concat([c.shift(k) for k in range(1, 6)], axis=1).median(axis=1).to_numpy()
    after = pd.concat([c.shift(-k) for k in range(1, 6)], axis=1).median(axis=1).to_numpy()
    with np.errstate(invalid="ignore"):
        far = ((close * STRAY < before) & (close * STRAY < after)) | ((close > STRAY * before) & (close > STRAY * after))
    return filled & far


def _back(k: np.ndarray, first: int, c: np.ndarray, own: np.ndarray, action: np.ndarray) -> np.ndarray:
    """Of the days `k` before the share's first NSE session, those of the same life of the share, counted back from it."""
    days = np.r_[k, first]
    quiet = np.diff(days) > SILENT + 1
    move = np.r_[c[k][1:], own[first]] / c[k]
    named = np.array([action[a + 1:b + 1].any() for a, b in zip(days[:-1], days[1:], strict=True)], bool)
    stop = np.flatnonzero(quiet | (((move < .7) | (move > 1.3)) & ~named))
    return k[stop[-1] + 1:] if len(stop) else k


def one(nse: pd.Series, codes: dict[str, pd.DataFrame], sessions: pd.DatetimeIndex, actions: pd.DatetimeIndex, goes_on: bool = True) -> tuple[pd.DataFrame, list]:
    """(the days to add: date, close, volume, value, code; every hole's [first day, sessions, days BSE traded, filled, why not]).

    `nse`: the share's closes on NSE by date. `codes`: BSE's rows by code, indexed by date."""
    own = nse.reindex(sessions).to_numpy(dtype="float64")
    have = ~np.isnan(own)
    theirs = {}
    for code, d in codes.items():
        d = d[(d["close"] > 0) & (d["volume"] > 0)].reindex(sessions)
        c = d["close"].to_numpy(dtype="float64")
        theirs[code] = (d, c, np.flatnonzero(have & ~np.isnan(c)))
    first, last = np.flatnonzero(have)[[0, -1]]
    end = min(last + 1 + (AFTER_END if goes_on else 0), len(sessions))
    begin = max(int(sessions.searchsorted(sessions[first] - pd.Timedelta(days=BEFORE_DAYS))), 0)
    hole = ~have
    hole[:begin] = hole[end:] = False
    starts = np.flatnonzero(hole & ~np.r_[False, hole[:-1]])
    stops = np.flatnonzero(hole & ~np.r_[hole[1:], False]) + 1
    near_action = np.zeros(len(sessions), bool)
    for day in actions[actions.isin(sessions[have])]:
        near_action |= np.abs((sessions - day).days.to_numpy()) <= ACTION_DAYS
    px, vol, take, log = own.copy(), np.full(len(sessions), np.inf), np.full(len(sessions), "", dtype=object), []
    for i, j in zip(starts, stops, strict=True):
        best = None
        for code, (_, c, both) in theirs.items():
            at = _nearest(both, i, j)
            apart = np.median(np.abs(c[at] / own[at] - 1)) if len(at) >= LEAST else np.inf
            if apart < (best[0] if best else np.inf):
                best = (apart, code)
        traded = max((int((~np.isnan(c[i:j])).sum()) for _, c, _ in theirs.values()), default=0)
        why = "" if traded else "BSE did not trade"
        if traded and best is None:
            why = "no day to compare"
        elif traded and best[0] > APART and not (
                j != first and (i > last or j - i > LONG) and _thin(theirs[best[1]][1], own, theirs[best[1]][2], i, j, best[0])):
            why = "prices differ"
        got = 0
        if not why:
            d, c, _ = theirs[best[1]]
            k = np.arange(i, j)[~np.isnan(c[i:j])]
            if i > last:
                quiet = np.flatnonzero(np.diff(np.r_[i - 1, k]) > SILENT + 1)
                k = k[:quiet[0]] if len(quiet) else k
            if j == first:
                k = _back(k, j, c, own, np.isin(np.arange(len(sessions)), sessions.get_indexer(actions)))
            k = k[~near_action[k]]
            px[k], vol[k], take[k], got = c[k], d["volume"].to_numpy()[k], best[1], len(k)
            why = "" if got else "near an action, or BSE was silent first"
        log.append([sessions[i], j - i, traded, got, why])
    at = np.flatnonzero(~np.isnan(px))
    odd = at[_stray(px[at], take[at] != "")]
    take[odd] = ""
    k = np.flatnonzero(take != "")
    value = [theirs[take[x]][0]["value"].iloc[x] for x in k]
    return pd.DataFrame({"date": sessions[k], "close": px[k], "volume": vol[k], "value": value, "code": take[k]}), log


def add(rows: pd.DataFrame, bse: pd.DataFrame, actions: pd.DataFrame, key: dict[str, str], restructured: frozenset[str] = frozenset()) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(NSE's rows with BSE's between them, `exchange` naming whose each is; the holes, one a row).

    Each row also gets `bse_value`, the money BSE traded in the share that day: a rule on traded value can then count both.
    `restructured`: the companies whose share ended in a restructuring."""
    sessions = pd.DatetimeIndex(sorted(rows["date"].unique()))
    bse = bse[bse["date"].between(sessions[0], sessions[-1]) & bse["date"].ne(WRONG) & bse["company"].astype(str).str.strip().ne("")]   # blank: a company of later years
    names = bse["company"].astype(str)
    of = {n: sorted({key.get(t, t) for t in n.split()}) for n in names.unique()}      # one code, two of our companies: L&T before and after 2004
    bse = bse.assign(company=names.map(of), code=bse["code"].astype(str)).explode("company")
    held = {c: {k: x.drop_duplicates("date").set_index("date") for k, x in g.groupby("code")} for c, g in bse.groupby("company")}
    when = {c: pd.DatetimeIndex(d) for c, d in actions.assign(company=actions["ticker"].map(key)).groupby("company")["date"]}
    new, holes = [], []
    for company, g in rows.groupby("company"):
        extra, log = one(g.set_index("date")["close"], held.get(company, {}), sessions, when.get(company, pd.DatetimeIndex([])), company not in restructured)
        holes += [[company, *x] for x in log]
        if len(extra):
            names = g.set_index("date")["symbol"].reindex(sessions).ffill()
            new.append(extra.assign(company=company, symbol=names.reindex(extra["date"]).to_numpy(), series="BSE", exchange="BSE"))
    out = pd.concat([rows.assign(exchange="NSE"), *new], ignore_index=True) if new else rows.assign(exchange="NSE")
    # One label can hold two companies' codes (IDBI and IDBI Bank): the money is of the code whose close is nearest the row's.
    money = out[["company", "date", "close"]].merge(bse[["company", "date", "close", "value"]], on=["company", "date"], suffixes=("", "_bse"))
    money = money.assign(off=(money["close_bse"] / money["close"] - 1).abs()).sort_values("off", kind="stable").drop_duplicates(["company", "date"])
    money = money.rename(columns={"value": "bse_value"})[["company", "date", "bse_value"]]
    mine = out["exchange"].eq("BSE")
    out.loc[mine, "value"] = 0.0          # nothing traded on NSE; the money is in bse_value
    out = out.drop(columns="code", errors="ignore").merge(money, on=["company", "date"], how="left")
    out = out.sort_values(["company", "date"], kind="stable").reset_index(drop=True)
    out["gap_days"] = out.groupby("company")["date"].diff().dt.days
    return out, pd.DataFrame(holes, columns=["company", "from", "sessions", "bse_traded", "filled", "why"])
