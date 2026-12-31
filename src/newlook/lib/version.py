"""A name for everything a page's figures are made from: the store's revision, the files app.py watches, the lists of shares, the page's own files
and the code. What a file holds stands in it, not when it was written, so the name is the same on every machine that holds the same: the nightly job
makes the figures under it and the site finds them by it (lib/night.py, S393). A file is read for its name once, until it is written again; on R2 the
store and NSE's long file are named by their pointers and not loaded. So it is cheap enough for the first moment of a run (lib/kept.py, route.py).

scripts/newlook_night.py traces every file each page opens and leaves out a page that read one which is not in its name.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from src.core import code_reload, disk_memo

ROOT = Path(__file__).resolve().parents[3]
# What the three lists and their order are made from, whatever page asks for them (lib/systems.py; the trace of 31 December 2026).
LISTS = ("benchmarks.csv", "corporate_actions_log.json", "membership_history.json", "nanocap_membership.json", "nse_all_time_highs.csv",
         "nse_fo_symbols.json", "nse_market_caps.csv", "nse_tv_classification.csv", "nse_tv_classification_changes.csv",
         *(f"indices/ind_{n}.csv" for n in ("nanocap_list", "nifty1000_list", "nifty50list", "niftymicrocap250_list", "niftymidcap150list",
                                            "niftynext50list", "niftysmallcap250list", "niftytotalmarket_list")))
# Read while a page is made, and no figure of it hangs on them: when the lists of members were last fetched (their files are named above).
APART = ("indices_sync_meta.json",)
_SEEN: dict[str, tuple[tuple, str]] = code_reload.PERSISTENT.setdefault("newlook_files", {})      # path -> (its state, what it holds)


def _state(path: Path) -> tuple:
    s = os.stat(path)
    return s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino


def stamp(path: Path | None) -> tuple:
    """What the file holds, in a few letters; (None,) when there is none."""
    try:
        state, key = _state(path), str(path)
        held = _SEEN.get(key)
        if held is None or held[0] != state:
            with open(path, "rb") as fh:
                held = (state, hashlib.file_digest(fh, "sha256").hexdigest())
            if _state(path) != state:       # written while it was read: not remembered, and no name another state could have
                return (held[1], "being written")
            _SEEN[key] = held
        return (held[1],)
    except (OSError, TypeError):
        return (None,)


def held(name: str) -> Path:
    """Where a file under data/ lies on this machine."""
    from src.loaders import app_pack
    return Path(app_pack.resolve(ROOT / "data" / name))


def long_file() -> str:
    """The revision of NSE's long file of daily closes that a page made now would read."""
    from src.loaders import nse_long
    return nse_long.published() or "none"


def tools() -> tuple[str, str]:
    """What counts: another version may round another way."""
    import numpy
    import pandas
    return numpy.__version__, pandas.__version__


def of(page: str, files: tuple[str, ...], *more) -> str:
    """`files`: under data/."""
    from src.loaders import screener_cache, shared_prices
    # the published closes are named by what they hold; their note of where they came from differs from machine to machine
    watched = tuple((name, *stamp(path)) for name, path in shared_prices.watched_files().items() if not name.endswith(".revision"))
    own = tuple((f, *stamp(held(f))) for f in sorted({*files, *LISTS}))
    return disk_memo.digest(f"newlook_{page}", screener_cache.revision(), watched, own, long_file(), *more, disk_memo.code_fingerprint(), tools())
