"""Two readings that lie beside the site's own prices (S389, rows 15 and 16). Written by scripts/build_closes_beside.py, in the job "NSE long price file".

  data/closes_beside.csv     symbol, then a column a trading day, eight of them: NSE's closes as printed of the listed shares its long file here leaves
                             out: about 1,080 no list of this site ranks and about 270 that one does. Every night. Read by lib/everybody.py for
                             Watchlist and Data
  data/highest_close.json    a line a ranked share: its highest close since August 1997, the day, the month its closes here begin, whether they reach back to
                             its first day of trading, whether the high is certain, its newest close, and the day it was counted to where that is not the
                             file's own. Once a week. How it is counted: src/engine/highest_close.py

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
    rows = {}
    for s in closes.columns.intersection(held[1].index):
        r, p = held[1].loc[s], closes[s].dropna()[:until]
        top, on, known = float(r["high"]), r["day"], p[:r["to"]]
        sure = r["sure"]
        if len(known) and known.index[-1] > r["to"] - SOON and abs(known.iloc[-1] / r["last"] - 1) > APART:        # a split since: today's number of shares
            k = float(known.iloc[-1]) / r["last"]
            top, sure = top * k, sure and highest_close.simple(k)
        later = p[p.index > r["to"]]
        if len(later) and later.max() > top:
            top, on = float(later.max()), later.idxmax()
        rows[s] = (round(top, 2), on, "step" if on <= r["to"] and not sure else None if r["whole"] else f"{r['since']:%Y-%m}")
    got = pd.DataFrame.from_dict(rows, orient="index", columns=["high", "day", "why"])
    return got.assign(why=pd.Series([r[2] for r in rows.values()], index=got.index, dtype=object))         # None stays None, never NaN
