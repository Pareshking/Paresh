"""Whose each company is, in kind: the Government, a parent company by its name, a family, people, a trust (S400).

data/reference/nse/owner_kinds.csv, one row a company, written by scripts/build_owner_kinds.py from the files companies send the exchange each quarter.
Its rules, each with an example: docs/archive/S359_COMPANIES/rules.md, section 4. No private person's name stands in it.

Read by: src/newlook/figures/stock.py, whose words say "the main owners" where this file says nothing.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = "reference/nse/owner_kinds.csv"
COLUMNS = ["ticker", "kind", "name", "through", "part", "all", "day", "filed", "why"]
KINDS = ("government", "parent", "owner", "family", "persons", "person", "trust", "none", "unknown")
OLD = pd.DateOffset(months=15)          # a count older than this says nothing of today's owner


def rows(path: Path) -> pd.DataFrame:
    """The whole file, as written; empty where there is none."""
    try:
        d = pd.read_csv(path, dtype={"ticker": str, "name": str, "through": str, "why": str}, keep_default_na=False, usecols=COLUMNS)[COLUMNS]
    except FileNotFoundError:
        return pd.DataFrame(columns=COLUMNS)
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s: the kinds of owners could not be read (%s); the page says 'the main owners'.", Path(path).name, type(exc).__name__)
        return pd.DataFrame(columns=COLUMNS)
    for c in ("part", "all"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d[d["kind"].isin(KINDS)].drop_duplicates("ticker", keep="last").reset_index(drop=True)


def read(path: Path, day: pd.Timestamp) -> dict[str, dict]:
    """{code: its row} of each company whose count is not too old on `day`."""
    d = rows(path)
    at = pd.to_datetime(d["day"], format="%Y-%m-%d", errors="coerce")
    d = d[(at >= day - OLD) & (at <= day)]
    return {r["ticker"]: r for r in d.to_dict("records")}
