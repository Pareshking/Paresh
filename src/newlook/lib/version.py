"""A name for everything a page's figures are made from: the store's revision, the files app.py watches, the lists of shares, the page's own files
and the code. What a file holds stands in it, not when it was written, so the name is the same on every machine that holds the same: the nightly job
makes the figures under it and the site finds them by it (lib/night.py, S393). A file is read for its name once, until it is written again; on R2 the
store and NSE's long file are named by their pointers and not loaded. So it is cheap enough for the first moment of a run (lib/kept.py, route.py).

scripts/newlook_night.py traces every file each page opens and leaves out a page that read one which is not in its name.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import time
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

from src.core import code_reload, disk_memo, once

ROOT = Path(__file__).resolve().parents[3]
# What the four lists and their order are made from, whatever page asks for them (lib/systems.py; the trace of 31 December 2026).
LISTS = ("benchmarks.csv", "corporate_actions_log.json", "highest_close.json", "membership_history.json", "nanocap_membership.json", "nse_all_time_highs.csv", "nse_trading_days.json",
         "nse_fo_symbols.json", "nse_market_caps.csv", "reference/nse/equity_l.csv", "nse_tv_classification.csv", "nse_tv_classification_changes.csv",
         "at_limit.csv", "price_limits.json",       # from February 2027's portfolio on who could be sold decides what a list holds (S390); its evening comes after the prices
         *(f"indices/ind_{n}.csv" for n in ("nanocap_list", "nifty1000_list", "nifty500list", "nifty50list", "niftymicrocap250_list", "niftymidcap150list",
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


def month() -> str:
    """The calendar's month as the names have it: it turns at 8 in the morning of the 1st. At midnight every kept page went out of date, and no job makes them
    anew before 8:15 (NSE reference feeds), so for a night each reader had to wait for his (S415)."""
    from src.core.market_time import ist_now
    return f"{ist_now() - timedelta(hours=8):%Y-%m}"


def counted(name: str, key: str, count: Callable[[], dict], slot: str) -> dict:
    """A long count, kept until its file changes. An empty answer is not kept: the file was named and did not come, and a minute later it may (it stood
    for a week)."""
    got: dict = {}
    once.step()

    def made() -> dict:
        got.update(count() or {})
        return got
    return disk_memo.get(name, key, made, keep=lambda: bool(got), slot=slot) or {}


def of(page: str, files: tuple[str, ...], *more) -> str:
    """`files`: under data/. The calendar's month is in it: on the first of a month the pages say that the month before is over
    (portfolio_view.live_month_state), though no new data has come."""
    from src.loaders import screener_cache, shared_prices
    # the published closes are named by what they hold; their note of where they came from differs from machine to machine
    watched = tuple((name, *stamp(path)) for name, path in shared_prices.watched_files().items() if not name.endswith(".revision"))
    own = tuple((f, *stamp(held(f))) for f in sorted({*files, *LISTS}))
    return disk_memo.digest(f"newlook_{page}", screener_cache.revision(), watched, own, long_file(), month(), *more, disk_memo.code_fingerprint(), tools())


def _when(told: str | None) -> float | None:
    try:
        return datetime.fromisoformat(str(told).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _committed() -> float | None:
    """When the files under data/ were last committed. Not their times on this disk: a restart writes them all anew."""
    now = time.monotonic()
    asked = _SEEN_COMMIT.get("data")
    if asked is None or now - asked[0] >= 60:
        try:
            done = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%ct", "--", "data"], capture_output=True, text=True, timeout=5, check=False)
            asked = (now, float(done.stdout.strip()))
        except (OSError, ValueError, subprocess.SubprocessError):
            asked = (now, None)
        _SEEN_COMMIT["data"] = asked
    return asked[1]


_SEEN_COMMIT: dict[str, tuple[float, float | None]] = {}


def newest() -> float | None:
    """When the newest of what the figures are made from was published: the store, NSE's long file, the app pack, the files under data/. By their
    own times, so that a restart does not make them new again. None when the store's is not known (it is on R2)."""
    from r2.consumers import r2_streamlit
    from src.loaders import app_pack, nse_long, screener_cache
    store = _when(r2_streamlit.PUBLISHED.get(screener_cache.revision())) if r2_streamlit.enabled() else None
    if store is None:
        return None
    return max(t for t in (store, _when(nse_long.PUBLISHED_AT.get(long_file())), app_pack._STATE.get("made"), _committed()) if t is not None)
