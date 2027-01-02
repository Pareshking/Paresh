"""One adjusted price file, 1 August 1997 to date (S342 A, S402).

scripts/build_price_history.py writes both files in the long file's own build (nse_long_prices.yml), from that build's closes
and the fixed file of the years before 2010, with every old price already on today's basis:

    nse_history_close.parquet   adjusted closes, a column a company, a row a session
    nse_history_value.parquet   traded value in Rs crore the same way, with ALL, the whole day's turnover, to 2009

**Who reads it: everybody, through the two doors they already used.** nse_long.load, load_columns, load_value and published, and
nse_early.close and value, ask here first while config.ONE_PRICE_FILE is on; so no page and no job has its own way to the prices, and
the way back is that one setting. While this file cannot be had they read the two old ones, as with the setting off.

**Two blocks of rows, before and from SPLIT**, so a reader of the later years does not read the earlier ones. The split is the
long file's first session, 1 Jan 2008, not later: the page reads its first month and its all-time highs from the first row of
what it is given, so a run from 2010 stays the run it was. A block a calendar year was measured and is worse: 1,900 companies
in 30 blocks is a 5.5 MB footer, and 2008 on took three times as long to read (docs/PRICE_PIPELINE.md).

What the build found, and which companies end before 2010, is in the file's own footer (META), so prices and report are never of two
builds. Fetching, revisions and the copy on disk are nse_long's: R2 first, then the release.

Each block comes back on one basis, so early_history.join_close, which puts two files on one, finds nothing to scale. It is still
what joins them: two blocks read a minute apart can be of two builds, with a split of that night between them, and then it does.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow.parquet as pq

from src.core import config
from src.core.config import DATA_DIR, NSE_LONG_BASE_URL
from src.core.logger import logger

CLOSE_FILE, VALUE_FILE = "nse_history_close.parquet", "nse_history_value.parquet"
REPORT_FILE = "nse_history_report.json"         # the same report in a file of its own, for a person; no code reads it
R2_DATASETS = {CLOSE_FILE: "prices/nse_history_close", VALUE_FILE: "prices/nse_history_value"}
# The fixed input: the years before 2010 by the rules of S342 (nse_early_prices.yml). nse_early_*.parquet stay as they were on
# 2 January 2027, for the way back.
EARLY_CLOSE, EARLY_VALUE, EARLY_FULL = "nse_before_2010_close.parquet", "nse_before_2010_value.parquet", "nse_before_2010_full.parquet"
SPLIT = pd.Timestamp("2008-01-01")              # the first row of the second block: nse_long.FIRST_DAY
OLD_TO = pd.Timestamp("2010-01-01")             # early_history.JOIN: `before` ends the day before
META = b"price_history"                         # {"early": [...], "ended": [...], "report": {...}} in the file's footer


def on() -> bool:
    """Whether the site reads this file (config.ONE_PRICE_FILE)."""
    return bool(config.ONE_PRICE_FILE)


def early_prefix() -> str:
    """The name the files of the years before 2010 begin with that go with the prices the site reads: for the jobs."""
    return EARLY_CLOSE.removesuffix("_close.parquet") if on() else "nse_early"


def _open(name: str, base: str, cache: Path | str) -> tuple[pq.ParquetFile, dict[str, Any], str] | None:
    """(the file, its META, its revision), or None when it cannot be had."""
    from src.loaders import nse_long

    return read(nse_long._fetch(name, base, Path(cache), dataset=R2_DATASETS[name]))


def read(path: Path | None) -> tuple[pq.ParquetFile, dict[str, Any], str] | None:
    """A file of the one price history on disk: (the file, its META, its revision); None when it is none."""
    if path is None:
        return None
    try:
        file = pq.ParquetFile(path)
        meta = json.loads(file.schema_arrow.metadata[META])
        return file, meta, str(meta["report"]["revision"])
    except Exception as exc:  # noqa: BLE001  the two old files are read then
        logger.warning("The one price file %s could not be read (%s: %s); the two old files are read instead.", path.name, type(exc).__name__, exc)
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


def late(file: pq.ParquetFile, meta: dict[str, Any]) -> list[str]:
    """The names with a price from SPLIT on that are not only a remainder of the years before: the long file's own. The companies that
    ended before 2010 are left out, as no list from 2010 names one."""
    skip = {*meta["ended"], "date", "ALL"}
    return [c for c in file.schema_arrow.names if c not in skip]


def from_split(got: tuple[pq.ParquetFile, dict[str, Any], str] | None, columns: list[str] | None = None) -> pd.DataFrame | None:
    """Every session from SPLIT on, of `columns` or of all `late` names; None without a file, or when it has none of them."""
    if got is None:
        return None
    file, meta, _ = got
    names = late(file, meta)
    if columns is not None:
        here = set(names)
        names = [c for c in columns if c in here]
    return _frame(file, blocks(file, first=SPLIT), names) if names else None


def until_2009(got: tuple[pq.ParquetFile, dict[str, Any], str] | None) -> pd.DataFrame | None:
    """Every session before 2010 of the companies NSE's early file holds, on today's basis (and ALL, of VALUE_FILE).
    `attrs["revision"]` is the build it came from."""
    if got is None:
        return None
    file, meta, revision = got
    parts = [_frame(file, [g], meta["early"]) for g in blocks(file, last=OLD_TO)]
    frame = pd.concat([p.loc[p.index < OLD_TO] for p in parts])
    frame.attrs["revision"] = revision
    return frame


def load(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> tuple[pd.DataFrame, None, dict[str, Any]] | None:
    """(adjusted closes from SPLIT to date, None, the build's report), the form of nse_long.load, or None."""
    got = _open(CLOSE_FILE, base, cache)
    frame = from_split(got)
    return None if got is None or frame is None else (frame, None, got[1]["report"])


def load_value(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Traded value from SPLIT to date in Rs crore, or None."""
    return from_split(_open(VALUE_FILE, base, cache))


def before_2010(name: str = CLOSE_FILE, base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Closes (or, of VALUE_FILE, traded value with ALL) before 2010, or None."""
    return until_2009(_open(name, base, cache))
