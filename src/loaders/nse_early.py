"""NSE's prices of 1997 to 2009, read for a Backtest run that starts before 2010 (S334).

nse_index_rebuild/pre2010/publish_files.py writes the files and nse_early_prices.yml publishes them, to R2 and to the
data-latest release, when their rules change; they hold no new session, so nothing rebuilds them on a clock. Fetching,
revisions and the copy on disk are nse_long's: R2 first, then the release. The page reads the closes (7 MB), and the traded
values (10 MB) when a floor is set; the full record beside them is for research and for settings not built yet.

With config.ONE_PRICE_FILE on, both answers come from the one price file, 1997 to date (src/loaders/price_history.py); these
files are read when it is off or that file cannot be had, and stay as they were on 2 January 2027.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.config import DATA_DIR, NSE_LONG_BASE_URL
from src.core.logger import logger
from src.loaders import nse_long, price_history

CLOSE_FILE, VALUE_FILE = "nse_early_close.parquet", "nse_early_value.parquet"
R2_DATASETS = {CLOSE_FILE: "prices/nse_early_close", VALUE_FILE: "prices/nse_early_value"}
ALL = "ALL"                 # the whole day's turnover, a column of the value file


def _read(name: str, base: str, cache: Path | str) -> pd.DataFrame | None:
    path = nse_long._fetch(name, base, Path(cache), dataset=R2_DATASETS[name])
    if path is None:
        return None
    try:
        frame = pd.read_parquet(path)
    except Exception as exc:  # noqa: BLE001  the page then starts in 2010, as before
        logger.info("Early NSE file %s unreadable (%s).", name, type(exc).__name__)
        return None
    frame.index = pd.DatetimeIndex(frame.index)
    return None if frame.empty else frame.astype("float32")


def close(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Adjusted closes, a column a share, blank on a day without a trade; None when they cannot be had."""
    one = price_history.before_2010(price_history.CLOSE_FILE, base, cache) if price_history.on() else None
    return _read(CLOSE_FILE, base, cache) if one is None else one


def value(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """Traded value in Rs crore on NSE and BSE, with ALL for the whole of both; None when it cannot be had."""
    one = price_history.before_2010(price_history.VALUE_FILE, base, cache) if price_history.on() else None
    return _read(VALUE_FILE, base, cache) if one is None else one


def share(traded: pd.DataFrame) -> pd.DataFrame:
    """Each share's part of all trading that day, in millionths."""
    return traded.drop(columns=ALL).div(traded[ALL], axis=0) * 1e6
