"""One adjusted price file, 1 August 1997 to date, for every Backtest (S342 A).

scripts/build_price_history.py writes both files in the long file's own build (nse_long_prices.yml), from that build's closes
and the fixed file of the years before 2010 (nse_early.py), with every old price already on today's basis:

    nse_history_close.parquet   adjusted closes, a column a company, a row a session
    nse_history_value.parquet   traded value in Rs crore the same way, with ALL, the whole day's turnover, to 2009

**Two blocks of rows, before and from SPLIT**, so a reader of the later years does not read the earlier ones. The split is the
long file's first session, 1 Jan 2008, not later: the page reads its first month and its all-time highs from the first row of
what it is given, so a run from 2010 stays the run it was. A block a calendar year was measured and is worse: 1,900 companies
in 30 blocks is a 5.5 MB footer, and 2008 on took three times as long to read (docs/PRICE_PIPELINE.md).

What the build found, and which companies end before 2010, is in the file's own footer (META), so prices and report are never of two
builds. Fetching, revisions and the copy on disk are nse_long's: R2 first, then the release.

On since 2 January 2027 (S342, S388; the user's yes of 31 December). UMIYA_ONE_PRICE_FILE=0 is the way back (Streamlit Cloud: a line in
the app's secrets): then nothing here runs and the page joins nse_long and nse_early at run time, as it also does while this file cannot be had.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow.parquet as pq

from src.core.config import DATA_DIR, NSE_LONG_BASE_URL
from src.core.logger import logger
from src.loaders import nse_long

CLOSE_FILE, VALUE_FILE = "nse_history_close.parquet", "nse_history_value.parquet"
REPORT_FILE = "nse_history_report.json"         # the same report in a file of its own, for a person; no code reads it
R2_DATASETS = {CLOSE_FILE: "prices/nse_history_close", VALUE_FILE: "prices/nse_history_value"}
SPLIT = nse_long.FIRST_DAY                      # the first row of the second block
OLD_TO = pd.Timestamp("2010-01-01")             # early_history.JOIN: `before` ends the day before
META = b"price_history"                         # {"early": [...], "ended": [...], "report": {...}} in the file's footer
SWITCH = "UMIYA_ONE_PRICE_FILE"


def on() -> bool:
    """Whether the Backtest page reads this file: yes, unless the environment says no."""
    return os.environ.get(SWITCH, "1").strip().lower() not in ("0", "false", "off", "no", "")


def _open(name: str, base: str, cache: Path | str) -> tuple[pq.ParquetFile, dict[str, Any], str] | None:
    """(the file, its META, its revision), or None when it cannot be had."""
    path = nse_long._fetch(name, base, Path(cache), dataset=R2_DATASETS[name])
    if path is None:
        return None
    try:
        file = pq.ParquetFile(path)
        meta = json.loads(file.schema_arrow.metadata[META])
        return file, meta, str(meta["report"]["revision"])
    except Exception as exc:  # noqa: BLE001  the page says the prices are not available
        logger.info("Price history %s unreadable (%s).", name, type(exc).__name__)
        return None


def blocks(file: pq.ParquetFile, first: pd.Timestamp | None = None, last: pd.Timestamp | None = None) -> list[int]:
    """The row groups holding a session from `first` and before `last`, by the footer's own dates: nothing is read."""
    at = file.schema_arrow.names.index("date")
    out = []
    for i in range(file.metadata.num_row_groups):
        s = file.metadata.row_group(i).column(at).statistics
        if (first is None or pd.Timestamp(s.max) >= first) and (last is None or pd.Timestamp(s.min) < last):
            out.append(i)
    return out


def _frame(file: pq.ParquetFile, groups: list[int], columns: list[str]) -> pd.DataFrame:
    frame = file.read_row_groups(groups, columns=[*columns, "date"]).to_pandas()
    frame.index = pd.DatetimeIndex(frame.index)
    return frame


def _from_split(name: str, base: str, cache: Path | str) -> tuple[pd.DataFrame, dict[str, Any]] | None:
    got = _open(name, base, cache)
    if got is None:
        return None
    file, meta, _ = got
    skip = {*meta["ended"], "date", "ALL"}
    return _frame(file, blocks(file, first=SPLIT), [c for c in file.schema_arrow.names if c not in skip]), meta["report"]


def load(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> tuple[pd.DataFrame, None, dict[str, Any]] | None:
    """(adjusted closes from SPLIT to date, None, the build's report), the form of nse_long.load, or None.

    The companies that ended before 2010 are left out: no list from 2010 names one."""
    got = _from_split(CLOSE_FILE, base, cache)
    return None if got is None else (got[0], None, got[1])


def load_value(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Traded value from SPLIT to date in Rs crore, or None."""
    got = _from_split(VALUE_FILE, base, cache)
    return None if got is None else got[0]


def before_2010(name: str = CLOSE_FILE, base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Every session before 2010 of the companies NSE's early file holds, on today's basis (and ALL, of VALUE_FILE); or None.

    `attrs["revision"]` is the build it came from: two blocks of two builds are on two bases when a share split in between."""
    got = _open(name, base, cache)
    if got is None:
        return None
    file, meta, revision = got
    parts = [_frame(file, [g], meta["early"]) for g in blocks(file, last=OLD_TO)]
    frame = pd.concat([p.loc[p.index < OLD_TO] for p in parts])
    frame.attrs["revision"] = revision
    return frame
