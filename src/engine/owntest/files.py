"""The files behind a reader's own test as one `Panel` (S388): the prices, the lists, the sectors, the price limits, traded value.

The prices are those today's Backtest page reads, joined as it joins them (early_history.join_close): before 2010, and 2008 to date, out of
the one price file or the two old ones (config.ONE_PRICE_FILE, S402).

DATA, COUNTS and FETCHED name all of it: a result is kept, and a panel held, under what they hold (src/newlook/own_test.py, S456).

Read by the page, scripts/run_backtest_page_studies.py and scripts/build_backtest_page_figures.py. The files come as the site reads them (R2, then
the release); BACKTEST_PAGE_FILES names a folder that already holds them, and then nothing is fetched: the one price file when it is there.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pandas as pd

from src.core.config import DATA_DIR
from src.engine import backtest_page as bp
from src.engine import early_history as eh
from src.engine import index_universe as iu
from src.engine.owntest.panel import Panel
from nse_index_rebuild.shares import market_cap
from src.loaders import benchmark_store, nse_early, nse_indices, nse_long, own_test_tables, price_history

EARLY, EARLY_VALUE = nse_early.CLOSE_FILE, nse_early.VALUE_FILE
FROM_BENCHMARKS = {"nifty_500": "nifty500", "nifty_50": "nifty50"}
# under data/: the lists, the sectors, the indices' closes, the sessions, the companies' names and the page's last day. A file left out here is found by tests/test_s456_own_test_prices.py
DATA = ("backtest_page.json", benchmark_store.FILE.name, "indices/ind_nanocap_list.csv", "indices/ind_nifty1000_list.csv", "indices/ind_niftytotalmarket_list.csv", "membership_history.json",
        "nse_indices_history.parquet", "nse_indices_recent.csv", "nse_tv_classification.csv", "nse_tv_classification_changes.csv", "reference/early_lists.json", "reference/historical_industries.csv",
        "reference/nse/equity_l.csv", "reference/nse/holidays.csv", "reference/nse/isin_history.csv", "reference/nse/special_sessions.csv", "reference/nse/symbolchange.csv",
        "reference/nse_index_replaced.csv", "reference/nse_index_withheld.csv")
COUNTS = (market_cap.COUNTS, market_cap.COUNTS.with_name("old_tickers.csv"))            # the shares in issue (own_test_tables.company_values)
# kept in DATA_DIR as R2 or the release has them, each with its revision beside it: file -> its dataset on R2. The long file's report is read too, and no figure hangs on it.
# The two old files stay named beside the one price file: they are read while that one cannot be had (S402)
FETCHED = {**(price_history.R2_DATASETS if price_history.on() else {}),
           EARLY: nse_early.R2_DATASETS[EARLY], EARLY_VALUE: nse_early.R2_DATASETS[EARLY_VALUE], nse_long.CLOSE_FILE: nse_long.R2_DATASETS[nse_long.CLOSE_FILE],
           nse_long.VALUE_FILE: nse_long.R2_DATASETS[nse_long.VALUE_FILE], own_test_tables.FILE: own_test_tables.R2_DATASET}


def _file(name: str) -> Path | None:
    folder = os.environ.get("BACKTEST_PAGE_FILES")
    return Path(folder) / name if folder and (Path(folder) / name).exists() else None


def fetched() -> dict[str, str]:
    """FETCHED without the files no test reads now: a folder that holds the prices in one form is asked for no other."""
    one, two = {*price_history.R2_DATASETS}, {EARLY, EARLY_VALUE, nse_long.CLOSE_FILE, nse_long.VALUE_FILE}
    skip = two if _file(price_history.CLOSE_FILE) else one if _file(nse_long.CLOSE_FILE) else set()
    return {f: dataset for f, dataset in FETCHED.items() if f not in skip}


def _prices_read(one: str, *two: str) -> tuple[str, ...]:
    """Of the files that hold the same prices, those just read: the one price file; or the two old ones, and that the one was not there."""
    here = fetched()
    if one in here and (_file(one) or nse_long._held_revision(Path(DATA_DIR) / one)):
        return (one,)
    return tuple(f for f in (one, *two) if f in here)


def copies(*names: str) -> dict[str, str | None]:
    """The revision of this machine's copy of each, asked when it was just read: an older one than is published, when that could not be fetched."""
    return {n: nse_long._held_revision(Path(DATA_DIR) / n) for n in names if _file(n) is None}


def _closes(name: str) -> pd.DataFrame | None:
    path = _file(name)
    if path is None:
        return None
    frame = pd.read_parquet(path)
    return frame.set_axis(pd.DatetimeIndex(frame.index))


def closes() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(before 2010, 2008 on, the long file's report)."""
    if (one := price_history.read(_file(price_history.CLOSE_FILE))) is not None:
        before, late, report = price_history.until_2009(one), price_history.from_split(one), one[1]["report"]
        return before.astype("float32"), late.astype("float32"), report
    before, late = _closes(EARLY), _closes(nse_long.CLOSE_FILE)
    report = {"revision": "folder:" + hashlib.sha256(_file(nse_long.CLOSE_FILE).read_bytes()).hexdigest()[:16]} if late is not None else {}
    if late is None and (held := nse_long.load(with_value=False)) is not None:
        late, _, report = held
    before = nse_early.close() if before is None else before
    if late is None or before is None:
        raise FileNotFoundError("the prices from 2008 or those before 2010: neither R2 nor the release has them; BACKTEST_PAGE_FILES can name a folder that does")
    return before.astype("float32"), late.astype("float32"), report


def level(name: str) -> pd.Series | None:
    """An index's closes: the site's benchmarks for the Nifty 500 and 50, NSE's index files for the others."""
    if name in FROM_BENCHMARKS:
        x = benchmark_store.read()[FROM_BENCHMARKS[name]].dropna()
        return x if len(x) else None
    x = nse_indices.series(nse_indices.read_compact(), name)
    return x if len(x) else None


def lists(name: str):
    return eh.join_membership(name, iu.index_history(name), eh.lists())


def value() -> pd.DataFrame | None:
    if (one := price_history.read(_file(price_history.VALUE_FILE))) is not None:
        early, late = price_history.until_2009(one), price_history.from_split(one)
        return eh.join_value(early, late, sorted(set(early) | set(late)))
    early, late = _closes(EARLY_VALUE), _closes(nse_long.VALUE_FILE)
    early, late = nse_early.value() if early is None else early, nse_long.load_value() if late is None else late
    return None if late is None or early is None else eh.join_value(early, late, sorted(set(early) | set(late)))


def panel(key: str = "nifty_500", failed: float = 0.5) -> Panel:
    """`key`'s shares from their first price to their last, by the rules of the period before 2010 (early_history)."""
    early, late, report = closes()
    held, early_lists = iu.index_history(key), eh.lists()
    gate = None
    if eh.has(key, early_lists):
        held = eh.join_membership(key, held, early_lists)
        ever = set(iu.ever_members(held))
        px = early[[c for c in early if c in ever]], late[[c for c in late if c in ever]]
        px = eh.join_close(*px)[0]
        px = px[sorted(px)]
        px, gate, _ = eh.period_rules(px, None, stop_value=failed, paid=early_lists["paid"], nothing=early_lists["nothing"])
    else:
        ever = set(iu.ever_members(held))
        px = late[sorted(c for c in late if c in ever)].astype("float64")
    px = px.dropna(axis=1, how="all")
    now, _ = bp.industry_map(list(px), bp.index_file_industries())
    before = bp.industry_history(list(px), bp.index_file_industries(), now)
    path = _file(own_test_tables.FILE)
    tables = own_test_tables.Tables.read(path) if path is not None else own_test_tables.load(cache=DATA_DIR)
    read = copies(*_prices_read(price_history.CLOSE_FILE, EARLY, nse_long.CLOSE_FILE), own_test_tables.FILE)

    def traded() -> pd.DataFrame | None:
        got = value()
        read.update(copies(*_prices_read(price_history.VALUE_FILE, EARLY_VALUE, nse_long.VALUE_FILE)))
        return got
    p = Panel(px, held, eh.sectors(early_lists, list(px), now), gate=gate, sector_before=before, levels=level, large=lists, tables=tables, value=traded,
              caps=lambda q: own_test_tables.company_values(q.frame, q.ratio()))
    p.revision, p.read = str(report.get("revision")), read
    return p
