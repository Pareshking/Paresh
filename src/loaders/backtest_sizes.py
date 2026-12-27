"""What was paid for a share, what a company was worth, and all of NSE's trading, for the Backtest's size settings (S343).

The price files are adjusted for later splits; a market cap and a number of whole shares need the price of the day.
`actual_closes.parquet` holds one actual close at the start of every stretch between two actions
(scripts/build_backtest_sizes.py): that close over the run's own adjusted one, carried forward, is the day's ratio. A
split made after the table was built moves every ratio before it by itself; only the days after `through` are then
unknown for that share, and they are left blank.

Shares in issue: nse_index_rebuild/shares (S335). A count that is not proven leaves the cap blank, never a guess.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REFERENCE = Path(__file__).resolve().parents[2] / "data" / "reference"
CLOSES_FILE, TURNOVER_FILE = REFERENCE / "actual_closes.parquet", REFERENCE / "nse_turnover.parquet"
SAME = 2e-3          # a ratio nearer to 1 than this is the same price


def _read(path: Path) -> pd.DataFrame:
    frame = pd.read_parquet(path)
    frame["date"] = pd.DatetimeIndex(frame["date"]).as_unit("ns")
    return frame


@lru_cache(maxsize=1)
def actual_closes() -> pd.DataFrame:
    """symbol, date, close, through. Read, never written."""
    return _read(CLOSES_FILE)


def turnover(early_all: pd.Series | None = None) -> pd.Series:
    """Rs crore dealt a day. `early_all`: the early value file's ALL (NSE and BSE), used before 2010, as the values
    beside it count both exchanges; from 2010 both are NSE's alone. Each share of trading is so read on one basis."""
    late = _read(TURNOVER_FILE).set_index("date")["crore"].astype("float64")
    if early_all is None:
        return late
    from src.engine.early_history import JOIN
    old = pd.to_numeric(early_all, errors="coerce").dropna()
    return pd.concat([old[old.index < JOIN], late[late.index >= JOIN]])


def actual_ratio(close: pd.DataFrame, table: pd.DataFrame | None = None) -> pd.DataFrame:
    """Actual over adjusted price for every cell of `close` (a run's own frame); blank where it is not known."""
    t = actual_closes() if table is None else table
    t = t[t["symbol"].isin(close.columns) & t["date"].isin(close.index)]
    out = np.full(close.shape, np.nan, "float32")
    i, j = close.index.get_indexer(t["date"]), close.columns.get_indexer(t["symbol"])
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = t["close"].to_numpy(float) / close.to_numpy(float)[i, j]
    out[i, j] = np.where(np.isfinite(ratio), ratio, np.inf)          # inf: a stretch begins here and is not known
    out = pd.DataFrame(out, index=close.index, columns=close.columns, copy=False).ffill()
    values = out.to_numpy(copy=True)
    values[~np.isfinite(values)] = np.nan
    if len(t):
        after = close.index > pd.Timestamp(str(t["through"].iloc[0]))
        late = values[after]
        late[np.abs(late - 1) > SAME] = np.nan                       # an action since the table was built, day unknown
        values[after] = late
    return pd.DataFrame(values, index=close.index, columns=close.columns)


@lru_cache(maxsize=1)
def _ticker_of_today() -> dict[str, str]:
    """An old ticker -> the one the share counts are filed under, by the rule that filed them (shares/readings.py)."""
    from nse_index_rebuild.shares import market_cap
    from src.loaders import nse_identity

    t = nse_identity.resolve()
    to = {r.old: r.new for r in t.itertuples() if not r.conflict}
    old = dict(pd.read_csv(Path(market_cap.__file__).with_name("old_tickers.csv")).itertuples(index=False, name=None))
    return {**old, **{s: old.get(n, n) for s, n in to.items()}}


def market_caps(close: pd.DataFrame, ratio: pd.DataFrame | None = None) -> pd.DataFrame:
    """Rs crore, on every day of the run's frame: the price of the day times the shares in issue that day."""
    from nse_index_rebuild.shares.market_cap import shares_on

    ratio = actual_ratio(close) if ratio is None else ratio
    names = {c: _ticker_of_today().get(c, c) for c in close.columns}
    listed: dict[str, pd.Timestamp] = {}
    opens = close.index[0] + pd.Timedelta(days=31)        # already trading in the first month: not a listing (market_cap.py)
    for c, first in close.apply(pd.Series.first_valid_index).items():
        if first is not None and pd.notna(first):
            listed[names[c]] = min(first, listed.get(names[c], first))
    listed = {t: d for t, d in listed.items() if d > opens}
    shares = shares_on(close.index, sorted(set(names.values())), first_trade=listed)
    out = close.to_numpy("float64") * ratio.to_numpy("float64") * shares[[names[c] for c in close.columns]].to_numpy("float64") / 1e7
    return pd.DataFrame(out.astype("float32"), index=close.index, columns=close.columns)


def size_ranks(caps: pd.DataFrame, membership: dict) -> pd.DataFrame:
    """Place by market cap (1 = the largest) among the members of `membership` on each day; blank for others and where
    the cap is not known. For a run on a small list whose sizes should be read in a wider one's order."""
    from src.engine.membership import changes_in_force, members_on

    keys = [changes_in_force(membership, d.date()) for d in caps.index]
    keep = np.zeros(caps.shape, bool)
    masks: dict = {}
    for row, (d, key) in enumerate(zip(caps.index, keys, strict=True)):
        if key not in masks:
            masks[key] = caps.columns.isin(members_on(membership, d.date(), canonical=True) or [])
        keep[row] = masks[key]
    return caps.where(keep).rank(axis=1, ascending=False).astype("float32")
