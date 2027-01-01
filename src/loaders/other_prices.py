"""What lies beside shares, by day: the fear index, gold, government bonds, money at the overnight rate (S389). Read by Dashboard and Market.

  data/fear_bonds_cash.csv   date, vix, bonds, cash: closes. `vix`: India VIX since July 2010. `bonds`: government bonds of four to eight years, interest
                             counted in (since 2015 or 2016). `cash`: money lent overnight, interest counted in (since 2018 or so). From the exchange's
                             index file, the same one that gives the site its index closes; the fear index before 2012 from the exchange's own history
  data/gold.csv              date, close: one unit of the oldest gold fund, in today's units (it split one into a hundred on 19 December 2019)

Written by scripts/build_other_prices.py. A fund or a real deposit earns a little less than the two indices: they carry no costs and no tax.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger

ROOT = Path(__file__).resolve().parents[2]
READINGS = ROOT / "data" / "fear_bonds_cash.csv"
GOLD = ROOT / "data" / "gold.csv"
KEYS = {"vix": "india_vix", "bonds": "nifty_4_8_yr_g_sec_index", "cash": "nifty_1d_rate_index"}


def series(name: str, until=None, path: Path | None = None) -> pd.Series:
    """The closes of "vix", "bonds", "cash" or "gold", oldest first; empty when the file is not there or cannot be read."""
    from src.loaders import app_pack
    path, column = path or (GOLD if name == "gold" else READINGS), "close" if name == "gold" else name
    try:
        d = pd.read_csv(app_pack.resolve(path), usecols=["date", column])
        s = pd.Series(pd.to_numeric(d[column], errors="coerce").to_numpy("float64"), index=pd.to_datetime(d["date"], format="%Y-%m-%d", errors="coerce"))
        s = s[s.index.notna() & (s > 0)].sort_index()
        s = s[~s.index.duplicated(keep="last")]
        return s if until is None else s[:pd.Timestamp(until)]
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s: %s could not be read (%s); the pages say so.", Path(path).name, name, type(exc).__name__)
    return pd.Series(dtype="float64", index=pd.DatetimeIndex([]))
