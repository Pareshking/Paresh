"""Two readings that lie beside the site's own prices (S389, rows 15 and 16). Written by scripts/build_closes_beside.py, in the job "NSE long price file".

  data/closes_beside.csv     symbol, then a column a trading day, eight of them: NSE's closes as printed of the listed shares its long file here leaves
                             out: about 1,080 no list of this site ranks and about 270 that one does. Every night. Read by lib/everybody.py for
                             Watchlist and Data
  data/highest_close.json    a line a ranked share: its highest close since August 1997, the day, the month its closes here begin, whether they reach back to
                             its first day of trading, whether the high is certain, its newest close, and the day it was counted to where that is not the
                             file's own. Once a week, and the night a correction changes. How it is counted: src/engine/highest_close.py

The one source of the all-time high for every page, old and new (S368): `carried` carries the week's file on with the closes since, and the live table
(src/engine/momentum.py), the Screener and the Stock page all take its answer. No rank, list or record rests on it.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.core.logger import logger
from src.engine import highest_close

ROOT = Path(__file__).resolve().parents[2]
LATELY, HIGHEST = ROOT / "data" / "closes_beside.csv", ROOT / "data" / "highest_close.json"
COLUMNS = ("high", "day", "since", "whole", "sure", "last", "to")
APART, SOON = .01, pd.Timedelta(days=15)        # a change of the newest counted close by more than this is a split since; a share that did not trade on the day itself
OLD = 45            # days the weekly file may end before the day it is read for


def lately(until: pd.Timestamp, path: Path | None = None) -> pd.DataFrame:
    """The last closes as printed, a column a share, to `until`; empty when the file is not there or cannot be read."""
    from src.loaders import app_pack
    path = path or LATELY
    try:
        d = pd.read_csv(app_pack.resolve(path), index_col="symbol", keep_default_na=False, na_values=[""]).T
        d.index = pd.to_datetime(d.index, format="%Y-%m-%d")
        return d.astype("float64").sort_index()[:until]
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s could not be read (%s); the pages say so.", Path(path).name, type(exc).__name__)
    return pd.DataFrame(index=pd.DatetimeIndex([]))


def highest(until: pd.Timestamp, path: Path | None = None) -> tuple[pd.Timestamp, pd.DataFrame] | None:
    """(the day the file was counted to, a row a share: COLUMNS); None when it is missing, unreadable, later than `until` or older than OLD days."""
    from src.loaders import app_pack
    path = path or HIGHEST
    try:
        held = json.loads(Path(app_pack.resolve(path)).read_text(encoding="utf-8"))
        to = pd.Timestamp(held["to"])
        d = pd.DataFrame.from_dict({s: [*r, None][:len(COLUMNS)] for s, r in held["shares"].items()}, orient="index", columns=list(COLUMNS))
        d["to"] = d["to"].fillna(held["to"])
        for c in ("day", "since", "to"):
            d[c] = pd.to_datetime(d[c], format="%Y-%m-%d")
        d[["whole", "sure"]] = d[["whole", "sure"]].astype(bool)
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("%s could not be read (%s); the pages say so.", Path(path).name, type(exc).__name__)
        return None
    return (to, d) if to <= until and (until - to).days <= OLD else None


def carried(until: pd.Timestamp, closes: pd.DataFrame, path: Path | None = None) -> pd.DataFrame | None:
    """A row a share of `closes` that the weekly file has: `high`, its highest close ever up to `until`, `day`, and `why` it is not certain: "2008-01", our
    closes of it begin in that month and it may have stood higher before; "step", it rests on our own measure of a part split off, a rights issue or a
    large payout; None, it is certain. `closes`: in today's number of shares, one column a share, back to the day the file was counted to. None without
    the file."""
    held = highest(until, path)
    if held is None:
        return None
    parts = [held[1].iloc[:0].assign(why=None)]
    for to, h in held[1].loc[closes.columns.intersection(held[1].index)].groupby("to"):
        h, p = h.copy(), closes.loc[to - SOON:until, h.index]
        k = p[:to].groupby(lambda _: 0).last().T.squeeze(axis=1).reindex(h.index) / h["last"] if len(p[:to]) else pd.Series(float("nan"), h.index)
        # A split since it was counted: today's number of shares. Without a close on the very day the two may be closes of two days, a fall or a rise
        # between them: then only the ratio of a split is taken for one.
        there = p.loc[to].notna() if to in p.index else pd.Series(False, h.index)
        split = (k - 1).abs() > APART
        split &= there.reindex(h.index, fill_value=False) | k.map(lambda v: v == v and highest_close.simple(v))
        h["high"] = h["high"].where(~split, h["high"] * k)
        h["sure"] &= ~split | k.map(lambda v: v == v and highest_close.simple(v))
        later = p[p.index > to].dropna(axis=1, how="all")
        top = later.max().reindex(h.index)
        new = top > h["high"]
        h["day"] = h["day"].where(~new, later.idxmax().reindex(h.index)) if len(later.columns) else h["day"]
        h["high"] = h["high"].where(~new, top).round(2)
        h["why"] = pd.Series(["step" if not (s or n) else None if w else f"{d:%Y-%m}" for s, n, w, d in zip(h["sure"], new, h["whole"], h["since"])], h.index, dtype=object)
        parts.append(h)
    got = pd.concat(parts[1:] or parts)
    return got.reindex(closes.columns.intersection(got.index))[["high", "day", "why"]]


def with_highs(ranking: pd.DataFrame, closes: pd.DataFrame | None, path: Path | None = None) -> pd.DataFrame:
    """A ranking, published or made here, with the one all-time high every page shows (S368). Only its columns ATH, % ATH, At ATH, ATH Date and ATH
    Source change, and no rank, score or list reads them. `closes`: to the session it ranks. Source: "counted", or with why the high is not certain,
    "counted:2008-01", "counted:step". A share the count has not, and every share without its file, keeps what the ranking holds: the list of highs and
    the window of its own closes, which keep prices from before a part was split off (ITC: 490.03, not 480.47)."""
    if closes is None or closes.empty or ranking.empty or "ATH" not in ranking.columns:
        return ranking
    got = carried(closes.index[-1], closes[closes.columns.intersection(ranking["Symbol"])], path)
    if got is None or got.empty:
        return ranking
    from src.engine.momentum import ATH_NEAR_PCT
    got, out = got.reindex(ranking["Symbol"]).set_axis(ranking.index), ranking.copy(deep=False)
    has = got["high"].notna()
    below = (pd.to_numeric(out["CMP"], errors="coerce") / got["high"] - 1) * 100
    for c, v in (("ATH", got["high"]), ("% ATH", below), ("At ATH", below >= -ATH_NEAR_PCT), ("ATH Date", got["day"].dt.strftime("%Y-%m-%d")),
                 ("ATH Source", "counted" + got["why"].map(lambda w: f":{w}" if isinstance(w, str) else ""))):
        out[c] = v.where(has, out[c] if c in out.columns else None)
    return out
