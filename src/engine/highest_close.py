"""The highest close of a share since August 1997, and whether it is certain that this is the highest ever (S389, row 15; S368).

Counted from NSE's closes with the site's own rules for splits, parts split off and large payouts: the file before 2010 joined to the long file
(early_history.join_close), and the actions the published long file is known to miss (finding F79, nse_index_rebuild/live_price_corrections.csv) taken
out while it still misses them. Certain only when both hold:
  whole   the closes reach back to August 1997 or to the share's first day of trading, on NSE and, from 2008 on, on BSE;
  sure    nothing but splits and free shares, whose size the exchange states, lies between the high and today, and no other day comes near it through a
          step that had to be estimated (a part split off, a rights issue, a large payout); or the site's other list of highs agrees within 1%.

Pure functions: no files, no Streamlit.
"""
from __future__ import annotations

from fractions import Fraction

import pandas as pd

BEGIN = pd.Timestamp("1997-08-31")          # NSE's closes are held from this month
SECOND = pd.Timestamp("2008-01-15")         # a series that begins before it began with the file of 2008, not with the share
SOON, BEFORE = pd.Timedelta(days=15), pd.Timedelta(days=10)
STEP = 4e-3                                 # a change of the factor larger than this is a step; smaller ones are rounding
PARTS, ONE_MORE = 12, 21                    # a split or an issue of free shares makes a ratio of two small whole numbers; up to 20 held for one new
AGREE, NEAR = .01, .9


def simple(ratio: float) -> bool:
    r = min(ratio, 1 / ratio)
    near = [Fraction(r).limit_denominator(PARTS), *(Fraction(n - 1, n) for n in range(PARTS + 1, ONE_MORE + 1))]
    return any(abs(float(f) / r - 1) < 1e-4 for f in near)


def with_corrections(close: pd.Series, printed: pd.Series, missed: pd.DataFrame) -> pd.Series:
    """`close` with every action of `missed` (ex_date, factor) taken out that the file has not taken out itself: its factor does not step that day."""
    close = close.copy()
    k = (close / printed.reindex(close.index)).dropna()
    for r in missed.itertuples():
        a, b = k[k.index < r.ex_date], k[k.index >= r.ex_date]
        if len(a) and len(b) and abs(a.iloc[-1] / b.iloc[0] - 1) > STEP:
            continue                        # the file knows it by now
        close[close.index < r.ex_date] *= r.factor
    return close


def begins(first: pd.Timestamp, listed, other) -> bool:
    """Whether closes from `first` on are all there are. `listed`: its first day on NSE; `other`: the first day BSE's table has it (from 2008)."""
    if first <= BEGIN:
        return True
    if pd.isna(listed) or first > listed + SOON:
        return False
    if first < SECOND:                      # before BSE's table: NSE's own first day is what there is to go by
        return abs(first - listed) <= SOON
    return pd.isna(other) or other >= first - BEFORE


def certain(close: pd.Series, printed: pd.Series, high: float, day: pd.Timestamp, other_high) -> bool:
    if other_high is not None and other_high == other_high and abs(other_high / high - 1) < AGREE:
        return True
    k = (close / printed.reindex(close.index)).dropna()
    if k.empty or day < k.index[0]:
        return False
    step = (k / k.shift(1) - 1).abs() > STEP
    unsure = [d for d in k.index[step] if not simple(float(k[d] / k.shift(1)[d]))]
    return not any(d > day for d in unsure) and not (unsure and float(close[close.index < unsure[-1]].max()) >= NEAR * high)


def with_known(found: pd.DataFrame, known: pd.DataFrame, close: pd.DataFrame) -> pd.DataFrame:
    """`found` (counted's table) with the highs of `known`, counted once to one day (`to`) from rows this count does not read: NSE's before 2008 as printed,
    BSE's before a share came to NSE, and the shares the long file leaves out. A share of both keeps the higher of the two; the known one is brought to
    today's number of shares by its close of `to`. Where both have the same high, what the known one is certain of stands too: its closes reach back
    further. A share of `known` alone keeps the day it was counted to."""
    out = found.copy()
    out["to"] = pd.NaT
    for s, r in known.iterrows():
        row = {"high": r["high"], "day": r["day"], "since": r["since"], "whole": bool(r["whole"]), "sure": bool(r["sure"]), "last": r["last"], "to": r["to"]}
        if s in found.index:
            p = close[s].dropna()[:r["to"]] if s in close.columns else pd.Series(dtype=float)
            k = float(p.iloc[-1]) / r["last"] if len(p) and abs(p.iloc[-1] / r["last"] - 1) > AGREE else 1.0
            high, sure = r["high"] * k, bool(r["sure"]) and simple(k)
            if high <= found.at[s, "high"] * 1.001:
                out.at[s, "whole"] |= bool(r["whole"])
                if high >= found.at[s, "high"] * .999:
                    out.at[s, "sure"] = bool(r["sure"]) and (sure or bool(found.at[s, "sure"]))
                continue
            row |= {"high": round(high, 2), "sure": sure, "last": found.at[s, "last"], "to": pd.NaT}
        out.loc[s] = row
    return out


def counted(close: pd.DataFrame, printed: pd.DataFrame, missed: pd.DataFrame, listed: pd.Series, other: pd.Series, other_high: pd.Series, before=()) -> pd.DataFrame:
    """A row a share of `listed` that `close` has: high, day, since (its first close here), whole, sure, last (its newest close, for whoever reads the
    row after the next split). `before`: shares known to have stood higher before their first close here."""
    rows = {}
    for s in [s for s in listed.index if s in close.columns]:
        x = close[s].dropna()
        if x.empty:
            continue
        p = printed[s].dropna() if s in printed.columns else pd.Series(dtype=float)
        x = with_corrections(x, p, missed[missed["company"] == s])
        high, day = float(x.max()), x.idxmax()
        rows[s] = {"high": round(high, 2), "day": day, "since": x.index[0], "whole": begins(x.index[0], listed[s], other.get(s)) and s not in before,
                   "sure": certain(x, p, high, day, other_high.get(s)), "last": round(float(x.iloc[-1]), 2)}
    return pd.DataFrame.from_dict(rows, orient="index")
