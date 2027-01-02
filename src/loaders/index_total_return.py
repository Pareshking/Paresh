"""NSE's index levels with every dividend put back in (its total return index), beside the price index on the Backtest.

data/reference/nse/index_total_return.csv, and index_total_return_styles.csv for the style indices of the Indices page (S461), each
from its first public day. Both are written by scripts/sync_index_total_return.py (daily, nse_reference_sync.yml).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.core.logger import read_failed

FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "nse" / "index_total_return.csv"

STYLES_FILE = FILE.with_name("index_total_return_styles.csv")

# The Backtest's universes (backtest_page.UNIVERSE_INDEX) and the name NSE's site answers to.
INDICES: dict[str, str] = {
    "nifty_500": "NIFTY 500", "nifty_50": "NIFTY 50", "nifty_100": "NIFTY 100", "nifty_midcap_150": "NIFTY MIDCAP 150",
    "nifty_smallcap_250": "NIFTY SMALLCAP 250", "nifty_microcap_250": "NIFTY MICROCAP 250", "nifty_total_market": "NIFTY TOTAL MARKET",
}
LATE_DAYS = 7      # a level this old still stands for a run's last session


def read(path: Path = FILE) -> pd.DataFrame:
    """One column per index, by date; empty when the file is missing or broken."""
    try:
        f = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
        if not isinstance(f.index, pd.DatetimeIndex) or not set(INDICES) <= set(f.columns):
            raise ValueError("not the expected columns")
    except (OSError, ValueError, KeyError) as exc:
        read_failed(path, exc, "the index with dividends is not shown")
        return pd.DataFrame(columns=list(INDICES), index=pd.DatetimeIndex([], name="date"), dtype=float)
    return f


def read_styles(path: Path = STYLES_FILE) -> pd.DataFrame:
    """One column per style index, by date, blank before its first public day; empty when the file is missing or broken: the page then estimates."""
    try:
        f = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
        if not isinstance(f.index, pd.DatetimeIndex) or f.index.has_duplicates or any(f[k].dtype.kind not in "fi" for k in f):
            raise ValueError("not the expected columns")
    except (OSError, ValueError, KeyError) as exc:
        read_failed(path, exc, "the dividends of the style indices are estimated from their yield")
        return pd.DataFrame(index=pd.DatetimeIndex([], name="date"), dtype=float)
    return f


def raw(path: Path = FILE) -> bytes:
    """The file's bytes, for the keys of what the page keeps; empty when there is none."""
    try:
        return path.read_bytes()
    except OSError:
        return b""


def over(key: str, first: pd.Timestamp, last: pd.Timestamp) -> pd.Series | None:
    """The index's level with dividends, when it covers a run from `first` to `last`; None when it does not."""
    s = read()[key].dropna()
    if s.empty or s.index[0] > first or s.index[-1] < last - pd.Timedelta(days=LATE_DAYS):
        return None
    return s
