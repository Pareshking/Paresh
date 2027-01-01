"""All-time highs, read from the snapshot the daily sync job commits.

A true all-time high needs a decade of prices; the screener pipeline runs on a
two-year window because every calendar-momentum pass walks that frame row by
row, so lengthening it multiplies the cold start rather than the storage.

The daily sync job on GitHub Actions has neither constraint -- nobody is
waiting on it -- so it computes the highs once a day from Screener's whole
store (about ten years of closes, the basis the ranking uses; no Yahoo since
2026-10-02), its weekly years filled with NSE's daily closes (S193 B), and
commits one small row per symbol. Production reads that file
in milliseconds.

When the snapshot is missing the caller falls back to the high water mark of
whatever history is already in memory. That is NOT an all-time high, and the
loader says so rather than letting a two-year high be labelled as one.
"""

from __future__ import annotations

import os
import threading

import pandas as pd

from src.core import startup_metrics as metrics
from src.core.config import REPO_ATH_FILE
from src.core.logger import logger
from src.loaders.app_pack import resolve as _pack


# One engine build reads this file three times -- ath_series once and
# ath_date_series twice, at each of the two ATH sites in momentum.py -- and
# every read re-parsed the same 750-row CSV from disk.
#
# Keyed on the file's identity rather than just its path, so the daily sync
# rewriting the snapshot invalidates the entry instead of serving yesterday's
# highs for the life of the process. Lock because Streamlit serves concurrent
# sessions from one process; the worst a race costs is a duplicate read, but
# the dict must not be mutated from two threads at once.
_SNAPSHOT_CACHE: dict[tuple, pd.DataFrame] = {}
_SNAPSHOT_LOCK = threading.Lock()


def _file_identity(target: str) -> tuple:
    """(path, mtime, size), or (path,) when the file is not there."""
    try:
        st = os.stat(target)
        return (target, st.st_mtime_ns, st.st_size)
    except OSError:
        return (target,)


def clear_snapshot_cache() -> None:
    """For tests, and for any caller that rewrites the file in-process."""
    with _SNAPSHOT_LOCK:
        _SNAPSHOT_CACHE.clear()


def load_ath_snapshot(path: str | None = None) -> pd.DataFrame:
    """Per-symbol all-time highs, or an empty frame when unavailable.

    Columns: Symbol, ATH, ATHDate, AsOf. Never raises -- a missing or malformed
    snapshot degrades to the in-memory fallback rather than taking the app down.

    Memoised on the file's identity. Returns a COPY: callers set an index on
    the result, and handing out the cached frame would let one caller's
    set_index reshape what every later caller receives.
    """
    # The R2 pack's copy when it holds one (S172), else the path given; keyed on the file read, so a
    # new pack is read without waiting for a pull to touch the repo's copy.
    target = str(_pack(path or REPO_ATH_FILE))
    key = _file_identity(target)
    with _SNAPSHOT_LOCK:
        hit = _SNAPSHOT_CACHE.get(key)
    if hit is not None:
        metrics.incr("ath_snapshot_cache_hit")
        return hit.copy()
    frame = _read_ath_snapshot(target)
    with _SNAPSHOT_LOCK:
        _SNAPSHOT_CACHE[key] = frame
        # The path only ever has one live identity; drop stale generations so
        # a long-running process does not accumulate old snapshots.
        name = os.path.basename(target)   # a new pack is a new folder: drop the old pack's copy too
        for stale in [k for k in _SNAPSHOT_CACHE if os.path.basename(k[0]) == name and k != key]:
            del _SNAPSHOT_CACHE[stale]
    return frame.copy()


def _read_ath_snapshot(target: str) -> pd.DataFrame:
    if not os.path.exists(target):
        metrics.note("ath_path", "absent")
        return pd.DataFrame(columns=["Symbol", "ATH", "ATHDate", "AsOf"])
    try:
        df = pd.read_csv(target)
    except Exception as exc:
        logger.warning(f"All-time-high snapshot unreadable ({exc}); falling back.")
        metrics.note("ath_path", "unreadable")
        return pd.DataFrame(columns=["Symbol", "ATH", "ATHDate", "AsOf"])

    if "Symbol" not in df.columns or "ATH" not in df.columns:
        metrics.note("ath_path", "malformed")
        return pd.DataFrame(columns=["Symbol", "ATH", "ATHDate", "AsOf"])

    df["Symbol"] = df["Symbol"].astype(str).str.strip().str.upper()
    df["ATH"] = pd.to_numeric(df["ATH"], errors="coerce")
    df = df[df["ATH"] > 0].dropna(subset=["Symbol", "ATH"])

    metrics.note("ath_path", "repo_snapshot")
    metrics.note("ath_symbols", int(len(df)))
    if "AsOf" in df.columns and len(df):
        # The newest AsOf, not the first row's (S303 F3; Production QA compares the site with the newest).
        stamped = [str(v).strip() for v in df["AsOf"].dropna() if str(v).strip()]
        if stamped:
            metrics.note("ath_as_of", max(stamped))
    logger.info(f"All-time-high snapshot: {len(df)} symbols")
    return df


def ath_series(path: str | None = None) -> pd.Series:
    """All-time high per symbol, indexed by symbol."""
    df = load_ath_snapshot(path)
    if df.empty:
        return pd.Series(dtype=float)
    return df.set_index("Symbol")["ATH"]


def ath_date_series(path: str | None = None) -> pd.Series:
    """When each all-time high was printed, indexed by symbol.

    Shown on hover over % ATH. One spurious print in a long history sets a
    permanent phantom high (Yahoo's old NSE history, the source until 2 Oct
    2026, carried such ticks); a stock reading -90% from a peak dated 2007 is a
    very different claim from one dated last month, and the reader should be
    able to tell them apart.
    """
    df = load_ath_snapshot(path)
    if df.empty or "ATHDate" not in df.columns:
        return pd.Series(dtype=object)
    return df.set_index("Symbol")["ATHDate"]


JUNCTION_CLOSES = 5      # the first closes two files share, whose median ratio puts the older file on the newer one's level


def older_peaks(closes: pd.DataFrame, older: pd.DataFrame | None) -> pd.DataFrame:
    """Each stock's highest close in `older` before `closes` starts, on `closes`' own level (F94):
    columns peak, date and the ratio that put it there.

    Screener's store opens in September 2016, so a high before it was not in it: the site called Rs 120.91 of July 2024
    MMTC's all-time closing high, 90% under its close of 18 January 2010. The older file has its own adjustment, so it is
    joined by ratio: the median over the first JUNCTION_CLOSES sessions both hold. A stock that shares no session within
    its first 60 closes, or has no older close, gets no row: its high stays that of the newer file."""
    rows = {}
    if older is not None and not older.empty and not closes.empty:
        older = older.set_axis(pd.DatetimeIndex(older.index), axis=0)
        for sym in closes.columns.intersection(older.columns):
            mine = closes[sym].dropna()
            theirs = older[sym].dropna().astype("float64")
            before = theirs[theirs.index < mine.index[0]] if len(mine) else theirs.iloc[:0]
            shared = mine.index[:60].intersection(theirs.index)[:JUNCTION_CLOSES]
            if before.empty or not len(shared):
                continue
            ratio = float((mine[shared] / theirs[shared]).median())
            if ratio > 0:
                rows[sym] = (float(before.max()) * ratio, before.idxmax(), ratio)
    return pd.DataFrame.from_dict(rows, orient="index", columns=["peak", "date", "ratio"])


def build_ath_snapshot(symbols: list[str], store: pd.DataFrame | None = None,
                       nse_daily: pd.DataFrame | None = None, nse_early: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per-symbol all-time highs from Screener's whole close history.

    Run by the daily sync job on GitHub Actions, never by the app.

    THE ADJUSTMENT BASIS MUST MATCH THE APP'S. The ranking now reads
    Screener's closes (split and bonus adjusted, not dividends), so the high
    is taken from the same series: a high on any other basis would put a stock
    that split 1:5 at ~80% below a high it never had. Screener carries closes
    only, so this is a closing high. The store reaches back to September 2016
    (weekly through 2023-24); before it the high is read from NSE's own closes.

    `store` is the Screener store (columns (symbol, field)); None fetches the
    published one. `nse_daily` is NSE's long daily file (src/loaders/nse_long.py):
    Screener's weekly years are filled from it by ratio between Screener's own
    closes (price_source.daily_history, S193 B), so a high set between two
    weekly closes is found. RELIANCE's read Rs 1,597 on 12 Jul 2024 from the
    weekly closes; NSE's daily high is Rs 1,600.90 on 8 Jul 2024. Every
    Screener close is kept, so the basis is still Screener's. The same file's years
    before the store (2008 on), and `nse_early`'s before those (src/loaders/nse_early.py,
    1997 to 2009), give the highs older than the store, by ratio at the join (older_peaks).
    """
    empty = pd.DataFrame(columns=["Symbol", "ATH", "ATHDate", "AsOf"])
    if store is None:  # pragma: no cover - exercised only against the network
        from src.loaders import price_source

        store = price_source.fetch_screener_store()
    if store is None or store.empty or not isinstance(store.columns, pd.MultiIndex):
        return empty
    try:
        closes = store.xs("Close", axis=1, level=-1)
    except Exception:  # noqa: BLE001
        return empty
    wanted = [s for s in dict.fromkeys(str(x).upper() for x in symbols) if s in closes.columns]
    closes = closes[wanted].apply(pd.to_numeric, errors="coerce")
    if closes.empty:
        return empty
    raw = closes
    if nse_daily is not None and not nse_daily.empty:
        from src.loaders.price_source import daily_history

        closes, report = daily_history(closes, nse_daily)
        logger.info("All-time highs: %s weekly-stretch closes filled from NSE's daily file for %s stocks.",
                    report.get("cells"), report.get("symbols"))
    ath = closes.max()
    ath = ath[ath > 0].dropna()
    if ath.empty:
        return empty
    peak_date = closes[ath.index].idxmax()
    older = older_peaks(raw, nse_daily)
    if len(older) and nse_early is not None:
        # 1997 to 2009 joins the 2008 file, and through its ratio the store.
        first = older_peaks(nse_daily[[c for c in nse_daily.columns if c in older.index]], nse_early)
        for sym, row in first.iterrows():
            peak = row["peak"] * older.at[sym, "ratio"]
            if peak > older.at[sym, "peak"]:
                older.loc[sym, ["peak", "date"]] = [peak, row["date"]]
    for sym, row in older.iterrows():
        if row["peak"] > ath.get(sym, float("inf")):
            ath[sym], peak_date[sym] = float(row["peak"]), row["date"]
    index = pd.DatetimeIndex(closes.index)
    logger.info("All-time highs from Screener: %d symbols, %d sessions, %s to %s",
                len(ath), len(index), index[0].date(), index[-1].date())
    return pd.DataFrame({
        "Symbol": ath.index,
        "ATH": ath.values,
        "ATHDate": [str(pd.Timestamp(d).date()) if pd.notna(d) else "" for d in peak_date.values],
        "AsOf": str(index[-1].date()),
    }).sort_values("Symbol").reset_index(drop=True)
