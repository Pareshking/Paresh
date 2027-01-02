"""The shared price frames, built once per data state and kept on this machine's disk across cache drops (S304 A).

Owner, 17 Dec 2026: "A". Every data commit the app pulls drops st.cache_resource (#836), and the first
visit after it rebuilt these frames: the Screener store shaped, then filled from NSE's files, 6.9 s live
after the store's own fetch. Most data commits change none of the files this build reads (41 of the 52
on main from 12 to 16 Dec 2026), so `resolved` keeps the result on disk (src/core/disk_memo.py) under a
key built from everything the build reads:

- the Screener store's revision and the symbols (the caller's keys);
- the bytes of every file under data/nse_prices and data/reference;
- the Nano Cap lists and the Screener id map, as the app pack serves them;
- the published NSE closes on disk and their revision file (nse_prices.closes_path);
- the code under src/ and the Python, pandas, numpy and pyarrow versions.

tests/test_shared_prices.py runs the build under an open() audit and fails when it reads a data file
`watched_files` does not list, so a new input cannot be added without the key covering it.

The key is taken before the build and again after it; when a file changed while the build ran, the
result is used but not kept, so it can never be served for the files as they were before.

On a hit, the build's own facts (price_nse_cells and the like, startup_metrics) are not recorded
again: they stay as the last build this process ran left them. `resolved_prices_disk` says which.
"""

from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path

import pandas as pd

from src.core import config, disk_memo
from src.core import startup_metrics as metrics

NAME = "resolved_prices"
ROOT = Path(__file__).resolve().parents[2]
# Every file under these folders is part of the key, read or not (the weekly earnings table changes the
# key once a week for nothing; watching less would need the audit to list each file by name).
FOLDERS: tuple[str, ...] = ("data/nse_prices", "data/reference")
# Read through app_pack.resolve: the pack's copy when it holds one, else the committed file.
FILES: tuple[str, ...] = ("data/nanocap_membership.json", "data/screener_company_ids.json")
CLOSES = "published_closes"


def build(store: pd.DataFrame | None, symbols: list[str]):
    """(usable, frames, deep closes, deep fingerprint): the store shaped, then filled from NSE.

    keep_and_fill rewrites the PriceFrames it is given, which is why from_screener is called here,
    on a private object, and never on one another session can see. The deep history's whole-history
    price_fingerprint is computed here once per data state instead of by every page on every click (S208).
    """
    from src.engine import pipeline
    from src.loaders import nse_prices as _nse
    from src.loaders import price_source as _ps

    chosen = _ps.from_screener(store) if store is not None else None
    deep = None
    if chosen is not None:
        keep = [c for c in chosen.close.columns if c in set(symbols)]
        deep = chosen.close[keep].copy() if keep else None
    src = _ps.frames_from(chosen, symbols, _nse.middle_close(symbols))
    if src is not None and deep is None:
        deep = src.close
    return chosen is not None, src, deep, (pipeline.price_fingerprint(deep) if deep is not None else None)


def watched_files() -> dict[str, Path | None]:
    """{name: path} of every data file the build may read, in a fixed order; None where there is none."""
    from src.loaders import app_pack
    from src.loaders import nse_prices

    out: dict[str, Path | None] = {}
    for folder in FOLDERS:
        base = ROOT / folder
        for path in sorted(base.rglob("*")) if base.is_dir() else ():
            if path.is_file():
                out[path.relative_to(ROOT).as_posix()] = path
    for rel in FILES:
        out[rel] = Path(app_pack.resolve(ROOT / rel))
    closes = nse_prices.closes_path()
    out[CLOSES] = closes
    out[f"{CLOSES}.revision"] = closes.with_name(closes.name + ".revision") if closes is not None else None
    if config.RANKING_AS_BACKTEST:
        from src.loaders import nse_long
        out["nightly_report"] = nse_long.report_path()      # the steps since those closes end (nse_prices.middle_close)
        out["nightly_report.revision"] = Path(nse_long.DATA_DIR) / f"{nse_long.REPORT_FILE}.revision"
    return out


def _content(path: Path | None) -> str | None:
    if path is None:
        return None
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "unreadable"


def _versions() -> tuple[str, ...]:
    import numpy
    import pyarrow

    return sys.version, pd.__version__, numpy.__version__, pyarrow.__version__


def disk_key(store_revision: str, symbols_key: str) -> str:
    """The disk copy's key: the caller's keys, the bytes of every watched file, the code and the libraries.

    About 8 MB hashed, once per in-memory miss (after a cache drop or the hour's expiry), not per rerun."""
    files = tuple((name, _content(path)) for name, path in watched_files().items())
    return disk_memo.digest(NAME, store_revision, symbols_key, files, disk_memo.code_fingerprint(), _versions(), config.RANKING_AS_BACKTEST)


def resolved(store_revision: str, symbols_key: str, store: pd.DataFrame | None, symbols: list[str]):
    """build(store, symbols), from this machine's disk when it already built it for the same inputs."""
    started = time.perf_counter()
    key = disk_key(store_revision, symbols_key)
    outcome = ["hit"]

    def _build():
        outcome[0] = "built"
        return build(store, symbols)

    def _unchanged() -> bool:
        if disk_key(store_revision, symbols_key) == key:
            return True
        outcome[0] = "built, not kept: an input changed during the build"
        return False

    # One copy per universe (each system is its own symbols_key), not the newest two in all (S310 P1, U04-08).
    value = disk_memo.get(NAME, key, _build, keep=_unchanged, slot=symbols_key)
    metrics.note("resolved_prices_disk", outcome[0])
    metrics.note("resolved_prices_s", round(time.perf_counter() - started, 2))
    return value
