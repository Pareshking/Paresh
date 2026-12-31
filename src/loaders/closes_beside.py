"""Two readings that lie beside the site's own prices (S389, rows 15 and 16). Written by scripts/build_closes_beside.py, in the job "NSE long price file".

  data/closes_beside.csv     symbol, then a column a trading day, eight of them: NSE's closes as printed of the listed shares its long file here leaves
                             out: about 1,080 no list of this site ranks and about 270 that one does. Every night. Read by lib/everybody.py for
                             Watchlist and Data
  data/highest_close.json    a line a share of the long file: its highest close since August 1997, the day, the month its closes here begin, whether they
                             reach back to its first day of trading, whether the high is certain, its newest close. Once a week. Read by Screener
                             (figures/screener.py) and Data. How it is counted: src/engine/highest_close.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.core.logger import logger

ROOT = Path(__file__).resolve().parents[2]
LATELY, HIGHEST = ROOT / "data" / "closes_beside.csv", ROOT / "data" / "highest_close.json"
COLUMNS = ("high", "day", "since", "whole", "sure", "last")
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
        d = pd.DataFrame.from_dict(held["shares"], orient="index", columns=list(COLUMNS))
        for c in ("day", "since"):
            d[c] = pd.to_datetime(d[c], format="%Y-%m-%d")
        d[["whole", "sure"]] = d[["whole", "sure"]].astype(bool)
    except FileNotFoundError:
        return None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("%s could not be read (%s); the pages say so.", Path(path).name, type(exc).__name__)
        return None
    return (to, d) if to <= until and (until - to).days <= OLD else None
