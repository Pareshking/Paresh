"""Results kept on this machine's disk across cache clears (S233 (2); owner, 26 Nov 2026: "Ensure web pages
should now load faster, if required let's save calculated values").

Every pull of a new revision clears st.cache_data and st.cache_resource (app.py), so a result that took
seconds is rebuilt by the next reader even when nothing it was built from changed. `get` keeps such a
result in the temp directory under a key that the caller builds from every input (whole-value
fingerprints, not dates) and the code (code_fingerprint), so a changed input or a code
change is a different key and is rebuilt. Written and read by this process only, never fetched from
elsewhere, so pickle is safe here. Two keys per name are kept, or, when the caller names a slot (one per
system for the shared price frames), the newest key of each of up to SLOTS slots; older ones are removed. Never
raises: a memo that cannot be read or written only costs the rebuild it would have saved.
"""

from __future__ import annotations

import hashlib
import os
import pickle
import tempfile
import threading
import time
from pathlib import Path
from typing import Any
from collections.abc import Callable

import pandas as pd

from src.core.logger import logger

KEEP = 2
# With a slot (S310 P1, audit U04-08): the newest copy of each slot, up to this many slots per name. The shared price
# frames name one slot per system, so visits to the 750, Nano, the 1000 and Combined between two cache drops no
# longer push each other's copy out of two shared places, as KEEP = 2 did (each system's first visit rebuilt).
SLOTS = 4
# A write's temporary file older than this is a leftover of a write that failed or was killed: removed. A younger one
# may still be being written by another thread.
PART_STALE_S = 3600
ROOT = Path(__file__).resolve().parents[2]
_CODE: dict[str, str] = {}


def code_fingerprint(root: Path = ROOT) -> str:
    """Every .py file under src/, path and bytes, in path order. Once per module load: code_reload drops this
    module on a pull that changed src/, so a new revision is fingerprinted afresh."""
    if str(root) not in _CODE:
        h = hashlib.sha256()
        for p in sorted((root / "src").rglob("*.py")):
            h.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
        _CODE[str(root)] = h.hexdigest()
    return _CODE[str(root)]


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


_UNHASHABLE = iter(range(1, 1 << 62))


def value_fingerprint(obj) -> str:
    """A stable digest of an input: a frame or series by its whole values (pipeline.price_fingerprint), a
    mapping or sequence item by item, a set in sorted order (a set's own order changes from process to
    process), anything else by repr."""
    from src.engine.pipeline import price_fingerprint

    if obj is None:
        return "-"
    if isinstance(obj, pd.Series):
        obj = obj.to_frame()
    if isinstance(obj, pd.DataFrame):
        # A price frame (dates down, numbers across) keeps the price fingerprint's contract.
        # Anything else (a symbol-indexed map, a frame with text) is hashed cell by cell: the
        # price fingerprint gave every symbol-indexed frame "unknown" and read text as NaN, so
        # two different industry maps were the same key (S264 C01-017).
        if isinstance(obj.index, pd.DatetimeIndex) and all(pd.api.types.is_numeric_dtype(t) for t in obj.dtypes):
            return price_fingerprint(obj)
        try:
            cells = pd.util.hash_pandas_object(obj, index=True).to_numpy()
            layout = repr(([str(c) for c in obj.columns], [str(t) for t in obj.dtypes], obj.shape)).encode()
            return _sha(layout + cells.tobytes())
        except Exception:  # noqa: BLE001  a frame that cannot be fingerprinted never matches
            return f"unhashable-{id(obj)}-{next(_UNHASHABLE)}"
    if isinstance(obj, dict):
        items = sorted(((repr(k), value_fingerprint(v)) for k, v in obj.items()))
        return _sha(repr(items).encode())
    if isinstance(obj, (set, frozenset)):
        return _sha(repr(sorted(repr(v) for v in obj)).encode())
    if isinstance(obj, (list, tuple)):
        return _sha(repr([value_fingerprint(v) for v in obj]).encode())
    return _sha(repr(obj).encode())


def _dir(name: str) -> Path:
    base = os.environ.get("APP_DISK_MEMO_DIR") or Path(tempfile.gettempdir()) / "app_disk_memo"
    return Path(base) / name


def digest(*parts: Any) -> str:
    return hashlib.sha256(repr(parts).encode()).hexdigest()


def _slot_tag(slot: str) -> str:
    return hashlib.sha256(slot.encode()).hexdigest()[:12]


def _mtime(p: Path) -> float:
    try:
        return p.stat().st_mtime
    except OSError:
        return 0.0


def _drop_stale_parts(d: Path) -> None:
    """Remove the temporary files of writes that never finished (U04-08: neither eviction nor `clear` saw them)."""
    cutoff = time.time() - PART_STALE_S
    for part in d.glob("*.part"):
        if _mtime(part) < cutoff:
            part.unlink(missing_ok=True)


def _evict(d: Path, slot: str | None) -> None:
    kept = sorted(d.glob("*.pkl"), key=_mtime, reverse=True)
    if slot is None:
        drop = kept[KEEP:]
    else:
        # The part before "-" names the slot; a file written without one is its own.
        seen: set[str] = set()
        drop = []
        for p in kept:
            group = p.stem.split("-", 1)[0]
            if group in seen or len(seen) >= SLOTS:
                drop.append(p)
            else:
                seen.add(group)
    for old in drop:
        old.unlink(missing_ok=True)
    _drop_stale_parts(d)


def get(name: str, key: str, build: Callable[[], Any], keep: Callable[[], bool] | None = None,
        slot: str | None = None) -> Any:
    """`build()`'s result for `key`, from disk when this machine already built it.

    `keep`, when given, is asked after a build: False means the result is returned but not written (an
    input changed while it was built, so `key` no longer describes it; src/loaders/shared_prices.py).
    `slot`, when given, keeps the newest copy per slot (up to SLOTS) instead of the newest KEEP of the name."""
    d = _dir(name)
    path = d / (f"{key[:40]}.pkl" if slot is None else f"{_slot_tag(slot)}-{key[:40]}.pkl")
    try:
        if path.is_file():
            with path.open("rb") as fh:
                stored_key, value = pickle.load(fh)
            if stored_key == key:
                os.utime(path)
                logger.info("Disk memo %s: %s served.", name, key[:12])
                return value
    except Exception as exc:  # noqa: BLE001  an unreadable memo is rebuilt
        logger.info("Disk memo %s unreadable (%s); rebuilding.", name, type(exc).__name__)
    value = build()
    if keep is not None and not keep():
        logger.info("Disk memo %s: %s not kept, an input changed during the build.", name, key[:12])
        return value
    tmp: Path | None = None
    try:
        d.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}.part")
        with tmp.open("wb") as fh:
            pickle.dump((key, value), fh, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
        _evict(d, slot)
    except Exception as exc:  # noqa: BLE001
        logger.info("Disk memo %s not written (%s).", name, type(exc).__name__)
        if tmp is not None:
            try:
                tmp.unlink(missing_ok=True)   # a failed write leaves no part file behind (U04-08)
            except OSError:
                pass
    return value


def newest(name: str, slot: str) -> tuple[str, Any] | None:
    """(key, result) of the newest copy kept in a slot, whatever its key; None when there is none. For a page that shows its last
    figures, under their date, while the new ones are built (src/newlook/lib/kept.py)."""
    try:
        path = max(_dir(name).glob(f"{_slot_tag(slot)}-*.pkl"), key=_mtime, default=None)
        if path is not None:
            with path.open("rb") as fh:
                return pickle.load(fh)
    except Exception as exc:  # noqa: BLE001
        logger.info("Disk memo %s unreadable (%s).", name, type(exc).__name__)
    return None


def clear(*names: str) -> int:
    """Remove the kept results of `names`; the number removed. Never raises (Configuration's "Clear cached
    files" promises the prices are loaded again, S304 A)."""
    removed = 0
    for name in names:
        try:
            for path in _dir(name).glob("*.pkl"):
                path.unlink(missing_ok=True)
                removed += 1
            _drop_stale_parts(_dir(name))
        except OSError as exc:
            logger.info("Disk memo %s not cleared (%s).", name, type(exc).__name__)
    return removed
