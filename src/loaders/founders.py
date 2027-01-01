"""The part of each company its founders (promoters) hold, by day: what an index leaves out when it counts a company's size (S389).

  nse_index_rebuild/shares/promoters.csv    December 2015 to 23 December 2026, from the exchange's list of filings (S335, its README)
  data/reference/nse/founders.csv           filings since, written each night by scripts/collect_founders_part.py

Both hold ticker, date (the day the filing speaks of), promoter_pct, filed; a row only where the part changed.

An index also leaves out shares that others may not sell, and rounds; those are not in the filings' first figure. Counted this way, the weights of 31
December 2026 lie within 0.7 points of the index company's own sheet for every sector but consumer services (5.5 against 4.6 of the Total Market).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger
from src.loaders.share_counts import later_codes

ROOT = Path(__file__).resolve().parents[2]
BY_HAND = ROOT / "nse_index_rebuild" / "shares" / "promoters.csv"
RECENT = ROOT / "data" / "reference" / "nse" / "founders.csv"
COLUMNS = ["ticker", "date", "promoter_pct", "filed"]
OLD = 200                       # days without any new filing: a whole quarter's filings are missing


def rows(by_hand: Path | None = BY_HAND, recent: Path = RECENT) -> pd.DataFrame:
    parts = []
    for path in filter(None, (by_hand, recent)):
        try:
            d = pd.read_csv(path, usecols=COLUMNS, keep_default_na=False)[COLUMNS]
            for c in ("date", "filed"):
                d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
            d["promoter_pct"] = pd.to_numeric(d["promoter_pct"], errors="coerce")
            parts.append(d[d["promoter_pct"].between(0, 100) & d["date"].notna() & d["filed"].notna()])
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError) as exc:
            logger.warning("%s: the founders' parts could not be read (%s); the pages say so.", path.name, type(exc).__name__)
    if not any(len(x) for x in parts):
        return pd.DataFrame({"ticker": pd.Series(dtype=str), "date": pd.Series(dtype="datetime64[ns]"), "promoter_pct": pd.Series(dtype="float64"), "filed": pd.Series(dtype="datetime64[ns]")})
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["ticker"] = d["ticker"].replace(later_codes())
    return d.drop_duplicates(["ticker", "date"], keep="last").sort_values(["ticker", "date"], kind="stable").reset_index(drop=True)


def on(day, held: pd.DataFrame | None = None) -> pd.Series:
    """{share: % its founders held on `day`}, by the newest filing that speaks of that day or an earlier one. Empty when the lists are older than
    `OLD` days on `day`: a page then says it does not know."""
    d = rows() if held is None else held
    day = pd.Timestamp(day)
    if d.empty or d["filed"].max() < day - pd.Timedelta(days=OLD):
        return pd.Series(dtype="float64")
    return d[d["date"] <= day].groupby("ticker")["promoter_pct"].last()
