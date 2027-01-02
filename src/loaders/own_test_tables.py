"""What a reader's own test on the Backtest page reads beside the closes (S388): three small tables, one file.

    own_test_tables.parquet   kind, symbol, date, value    written with the long price file by scripts/build_own_test_tables.py

`kind`
    lock      the share closed at its price limit that day: -1 its lower one (nobody can sell), +1 its upper one (nobody can buy);
              -2 and +2 when it stood there all day
    price     the price as printed, at the start of every stretch between two actions: over the adjusted close it gives the actual
              price of any day, which a number of whole shares and a company's value need
    turnover  all of NSE's trading that day, in Rs crore (symbol "ALL")

Limits: an exchange's list of bands is not on file before 2026, so a lock is read from the day's own bar: the close is the day's
lowest (or highest) price and stands a band's width from the close before (docs/archive/S349_PRICE_LIMIT_PLAN_2026-12-28.md). The bands
a period had are BANDS. A day without a high and a low on file counts as not locked.

`share_locks` and `stretches` build, `Tables` reads. The file is fetched as the long file is: R2 first, then the release.

And one file of its own, read only for a test that buys and sells at the next day's open (S425):

    own_test_opens.parquet    a column a share, a row a session: the day's first price over its close, both as printed; blank without one

The part and not the price: a split, a bonus, a demerger or a large payout moves a day's first price and its close alike, so the part
stays true whatever is taken out of the closes later, and a file that is a night behind cannot stand on another basis than they do.
Times the corrected close it is the corrected open. Written by scripts/build_own_test_opens.py, read by `open_parts`.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from src.core.config import CRORE, DATA_DIR, NSE_LONG_BASE_URL

FILE = "own_test_tables.parquet"
R2_DATASET = "prices/own_test_tables"
OPENS_FILE, OPENS_DATASET = "own_test_opens.parquet", "prices/own_test_opens"
OPENS_DECIMALS = 4                                      # within 0.005% of the price, one way as often as the other; a fifth decimal makes 25 MB of 16
ASK_AGAIN_S = 600                                       # so often the page asks whether the opens are there, until they are
# From, to, and the widths of the bands in per cent (S349: where locked closes pile up, period by period).
BANDS = (("1990-01-01", "1998-07-01", (7, 8, 10)), ("1998-07-01", "2001-07-01", (8, 10, 12, 16)),
         ("2001-07-01", "2003-01-01", (4, 5, 8, 10, 16, 20)), ("2003-01-01", "2100-01-01", (2, 5, 10, 20)))
TICK, TICK_FROM, TICK_PART = 0.051, 2025, 6e-4          # half a paisa over the old tick; the tick by price since 2025
STEP = 5e-4                                             # a change of actual over adjusted above this is an action
SAME = 2e-3                                             # a ratio nearer to 1 than this is the same price
ALL = "ALL"


def share_locks(prev, close, high, low, raw, years, widths) -> tuple[np.ndarray, np.ndarray]:
    """(-1, 0, +1 by the close; the same when locked all day). `prev`, `close`, `high`, `low` on one basis, `raw` as printed."""
    f = raw / close
    before, h, l_ = prev * f, high * f, low * f
    near = np.maximum(TICK, np.where(years >= TICK_FROM, raw * TICK_PART, 0.0)) + before * 2e-6
    out = np.zeros(len(raw), np.int8)
    with np.errstate(invalid="ignore"):
        at_low, at_high = raw <= l_ + 1e-3 + raw * 1e-6, raw >= h - 1e-3 - raw * 1e-6
        for b in widths:
            out[at_low & (np.abs(raw - before * (1 - b / 100)) <= near) & (raw < before)] = -1
            out[at_high & (np.abs(raw - before * (1 + b / 100)) <= near) & (raw > before)] = 1
        still = np.abs(h - l_) <= 1e-3 + raw * 1e-6
    return out, np.where(still, out, 0).astype(np.int8)


def locks(bars: pd.DataFrame) -> pd.DataFrame:
    """symbol, date, value for every locked day of `bars`: symbol, date, high, low, close (one basis), raw_close."""
    d = bars.sort_values(["symbol", "date"], kind="stable").reset_index(drop=True)
    by = d.groupby("symbol", observed=True)
    prev, printed = (by[c].shift().to_numpy("float64") for c in ("close", "raw_close"))
    close, raw = d["close"].to_numpy("float64"), d["raw_close"].to_numpy("float64")
    # The days a share stands at its lower limit straight after a demerger are part of the demerger's fall, so the adjusted close does not move on them
    # (nse_adjusted.locked_moves); nobody could sell all the same. Such a day, and never the ex-date itself, is read from the close printed the day before.
    with np.errstate(invalid="ignore", divide="ignore"):
        taken = (np.abs(close / prev - 1) < 1e-5) & (np.abs(np.log(raw / printed)) > STEP)
    after = pd.Series(taken).groupby(d["symbol"], observed=True).shift(fill_value=False).to_numpy(bool)
    prev = np.where(taken & after, printed * close / raw, prev)
    side, whole = np.zeros(len(d), np.int8), np.zeros(len(d), np.int8)
    years = d["date"].dt.year.to_numpy()
    for a, b, widths in BANDS:
        m = ((d["date"] >= a) & (d["date"] < b)).to_numpy()
        if m.any():
            side[m], whole[m] = share_locks(prev[m], *(d.loc[m, c].to_numpy("float64") for c in ("close", "high", "low", "raw_close")), years[m], widths)
    value = side + whole
    keep = value != 0
    return pd.DataFrame({"symbol": d.loc[keep, "symbol"].astype(str), "date": d.loc[keep, "date"], "value": value[keep].astype("float32")})


def stretches(actual: pd.DataFrame, adjusted: pd.DataFrame) -> pd.DataFrame:
    """symbol, date, value: the printed price at the first session of every flat stretch of actual over adjusted."""
    rows = []
    for s in adjusted.columns.intersection(actual.columns):
        a, b = actual[s].reindex(adjusted.index).to_numpy(float), adjusted[s].to_numpy(float)
        at = np.flatnonzero(np.isfinite(a) & np.isfinite(b) & (b > 0) & (a > 0))
        if len(at):
            r = np.log(a[at] / b[at])
            new = np.r_[True, np.abs(np.diff(r)) > STEP]
            rows.append(pd.DataFrame({"symbol": s, "date": adjusted.index[at[new]], "value": a[at[new]]}))
    return pd.concat(rows, ignore_index=True)


def write(path: Path, through: pd.Timestamp, **kinds: pd.DataFrame) -> int:
    """All the tables in one file; `through`, the last session they answer for, in its footer. Returns the rows."""
    out = pd.concat([k.assign(kind=name) for name, k in kinds.items()], ignore_index=True)[["kind", "symbol", "date", "value"]]
    out["date"], out["value"] = out["date"].astype("datetime64[ms]").dt.date, out["value"].astype("float32")
    table = pa.Table.from_pandas(out.sort_values(["kind", "symbol", "date"], ignore_index=True), preserve_index=False)
    table = table.replace_schema_metadata({b"through": f"{through:%Y-%m-%d}".encode()})
    pq.write_table(table, path, compression="zstd", compression_level=9)
    return len(out)


@dataclass(frozen=True)
class Tables:
    rows: pd.DataFrame            # kind, symbol, date, value
    through: pd.Timestamp

    @classmethod
    def read(cls, path: Path | str) -> Tables:
        t = pq.read_table(path)
        d = t.to_pandas()
        d["date"] = pd.DatetimeIndex(d["date"]).as_unit("ns")
        return cls(d, pd.Timestamp((t.schema.metadata or {})[b"through"].decode()))

    def of(self, kind: str) -> pd.DataFrame:
        return self.rows[self.rows["kind"] == kind]

    def lock_grid(self, dates: pd.DatetimeIndex, columns: pd.Index) -> np.ndarray:
        """int8, a row a session: -2, -1, 0, 1, 2 as in the file."""
        t, out = self.of("lock"), np.zeros((len(dates), len(columns)), np.int8)
        r, c = dates.get_indexer(t["date"]), columns.get_indexer(t["symbol"])
        k = (r >= 0) & (c >= 0)
        out[r[k], c[k]] = t["value"].to_numpy()[k]
        return out

    def turnover(self) -> pd.Series:
        t = self.of("turnover")
        return pd.Series(t["value"].to_numpy("float64"), index=pd.DatetimeIndex(t["date"])).sort_index()

    def ratio(self, close: np.ndarray, dates: pd.DatetimeIndex, columns: pd.Index) -> np.ndarray:
        """Actual over adjusted price for every cell; blank where it is not known. An action after `through` is not on file:
        there a share whose ratio was not 1 is left blank rather than guessed."""
        t = self.of("price")
        r, c = dates.get_indexer(t["date"]), columns.get_indexer(t["symbol"])
        k = (r >= 0) & (c >= 0)
        out = np.full(close.shape, np.nan, "float32")
        with np.errstate(divide="ignore", invalid="ignore"):
            q = t["value"].to_numpy("float64")[k] / close[r[k], c[k]]
        out[r[k], c[k]] = np.where(np.isfinite(q), q, np.inf)
        out = pd.DataFrame(out).ffill().to_numpy(copy=True)
        out[~np.isfinite(out)] = np.nan
        late = dates > self.through
        if late.any():
            x = out[late]
            x[np.abs(x - 1) > SAME] = np.nan
            out[late] = x
        return out


def load(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> Tables | None:
    """The published file, or None: the page then says that shares trade anyway, never that none was locked."""
    from src.loaders import nse_long

    path = nse_long._fetch(FILE, base, Path(cache), dataset=R2_DATASET)
    try:
        return None if path is None else Tables.read(path)
    except (OSError, ValueError, KeyError):
        return None


def write_opens(path: Path, parts: pd.DataFrame) -> None:
    """`parts`: the day's first price over its close, a column a share."""
    out = parts.round(OPENS_DECIMALS).astype("float32")
    out.index = pd.DatetimeIndex(out.index).as_unit("ms")
    out.to_parquet(path, compression="zstd", compression_level=9)


def open_parts(dates: pd.DatetimeIndex, columns: pd.Index, path: Path | str | None = None, base: str = NSE_LONG_BASE_URL,
               cache: Path | str = DATA_DIR) -> np.ndarray | None:
    """The day's first price over its close, float32, a row a session of `dates`: blank without one; None when there is no file.

    Only the shares asked for are read, some at a time: 43 MB for the Nifty 500's 1,400, where the whole file twice over is 130."""
    from src.loaders import nse_long

    try:
        path = path or nse_long._fetch(OPENS_FILE, base, Path(cache), dataset=OPENS_DATASET)
        if path is None:
            return None
        names, out = set(pq.read_schema(path).names), np.full((len(dates), len(columns)), np.nan, "float32")
        at = [(j, str(c)) for j, c in enumerate(columns) if str(c) in names]
        with pq.ParquetFile(path) as file:
            for k in range(0, len(at), 128):
                t = file.read(columns=[c for _, c in at[k:k + 128]], use_pandas_metadata=True).to_pandas()
                r = pd.DatetimeIndex(t.index).as_unit("ns").get_indexer(dates)
                x = t[[c for _, c in at[k:k + 128]]].to_numpy("float32")
                out[np.ix_(r >= 0, [j for j, _ in at[k:k + 128]])] = x[r[r >= 0]]
        return out
    except (OSError, ValueError, KeyError):
        return None


_OPENS: dict[str, float | bool] = {"there": False, "asked": -np.inf}


def opens_there(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR, wait: float = 1.5) -> bool:
    """Whether a test could read the opens now; nothing is downloaded. Asked every ten minutes until they are there, and then no more.
    A page waits `wait` seconds for the answer at the most; one that comes later holds for the next page."""
    from src.loaders import nse_long

    if not _OPENS["there"] and time.monotonic() - _OPENS["asked"] >= ASK_AGAIN_S:
        def ask() -> None:
            _OPENS["there"] = nse_long.there(OPENS_FILE, OPENS_DATASET, base, cache)
        _OPENS["asked"] = time.monotonic()
        asking = threading.Thread(target=ask, name="own-test-opens", daemon=True)
        asking.start()
        asking.join(wait)
    return bool(_OPENS["there"])


def _ticker_of_today() -> dict[str, str]:
    """An old ticker -> the one the share counts are filed under, by the rule that filed them (nse_index_rebuild/shares/readings.py)."""
    from nse_index_rebuild.shares import market_cap
    from src.loaders import nse_identity

    to = {r.old: r.new for r in nse_identity.resolve().itertuples() if not r.conflict}
    old = dict(pd.read_csv(Path(market_cap.__file__).with_name("old_tickers.csv")).itertuples(index=False, name=None))
    return {**old, **{s: old.get(n, n) for s, n in to.items()}}


def company_values(close: pd.DataFrame, ratio: np.ndarray) -> pd.DataFrame:
    """Rs crore, on every day of `close`: the price as printed times the shares in issue that day (S335). A count that is not proven
    leaves the value blank, never a guess."""
    from nse_index_rebuild.shares.market_cap import shares_on

    now = _ticker_of_today()
    names = {c: now.get(c, c) for c in close.columns}
    listed: dict[str, pd.Timestamp] = {}
    opens = close.index[0] + pd.Timedelta(days=31)        # already trading in the first month: not a listing (market_cap.py)
    for c, first in close.apply(pd.Series.first_valid_index).items():
        if first is not None and pd.notna(first):
            listed[names[c]] = min(first, listed.get(names[c], first))
    listed = {t: d for t, d in listed.items() if d > opens}
    shares = shares_on(close.index, sorted(set(names.values())), first_trade=listed)
    out = close.to_numpy("float64") * ratio * shares[[names[c] for c in close.columns]].to_numpy("float64") / CRORE
    return pd.DataFrame(out.astype("float32"), index=close.index, columns=close.columns)
