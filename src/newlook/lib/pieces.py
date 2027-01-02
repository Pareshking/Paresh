"""Figures in files of their own, for what a page would otherwise send to every reader on every visit.

    data["_each"] = pieces.each("watchlist", rows)                  # {code: row}: the frame fetches the reader's own shares only
    data["_with"] = {"NAMES": pieces.table("names", names)}         # one table several pages share

The files lie in static/newlook/made/ (never committed), each under a name made from what it holds and packed, as Streamlit sends files of
static/ as they are. Rows are cut into PARTS pieces by the code, about twenty shares each; frame.js finds the piece by the same sum (`piece`). A row {"to": [codes]} sends the reader on: a company
that became two shares, a code that changed. The reader's list itself is never sent to the server.

Where the folder cannot be written the rows travel with the figures, as they would without this file.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import time
from pathlib import Path
from typing import Any

from src.core.logger import logger
from src.engine import compute_gate
from src.newlook import pages

PARTS = 64
KEEP = 3                    # versions of each name; an older one goes once nobody can still have its page open
KEEP_S = 2 * 86400


def _made() -> Path:
    return pages.STATIC / "made"


def piece(code: str) -> int:
    """The piece a code's row lies in; frame.js has the same sum."""
    h = 0
    for c in code:
        h = (h * 31 + ord(c)) % 65521
    return h % PARTS


def _packed(value: Any) -> bytes:
    return gzip.compress(json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode(), mtime=0)


def _sweep(name: str, now: str) -> None:
    old = sorted((p for p in _made().glob(f"{name}-*") if p.name != now), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in old[KEEP - 1:]:
        if time.time() - p.stat().st_mtime > KEEP_S:
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink(missing_ok=True)


def _write(name: str, files: dict[str, bytes]) -> str | None:
    """The folder with these files, its address; None when it could not be written."""
    mark = hashlib.sha256(b"\0".join(k.encode() + v for k, v in sorted(files.items()))).hexdigest()[:12]
    folder = _made() / f"{name}-{mark}"
    part = folder.with_name(f".{folder.name}.{time.time_ns()}")
    try:
        if not all((folder / f).is_file() for f in files):
            part.mkdir(parents=True)
            for f, packed in files.items():
                (part / f).write_bytes(packed)
            shutil.rmtree(folder, ignore_errors=True)
            part.rename(folder)
            _sweep(name, folder.name)
        return f"{pages.URL}/made/{folder.name}"
    except OSError as exc:
        shutil.rmtree(part, ignore_errors=True)         # else each try on a full disk fills it further
        logger.warning("New look: %s could not be written (%s); its rows travel with the figures.", folder.name, type(exc).__name__)
        return None


def each(name: str, rows: dict[str, Any], first: tuple[str, ...] = (), own: bool = True) -> dict:
    """What the frame needs to find a share's row. `first`: codes every reader needs at once; `own`: the reader's own list too."""
    cut: dict[int, dict] = {i: {} for i in range(PARTS)}
    for code, row in rows.items():
        cut[piece(code)][code] = row
    at = _write(name, {f"{i}.bin": _packed(c) for i, c in cut.items()})
    return {"at": at, "of": PARTS, "first": list(first), "own": own} if at else {"at": "", "of": PARTS, "rows": rows}


def table(name: str, value: Any) -> Any:
    """The address of one table, or the table itself."""
    at = _write(name, {"0.bin": _packed(value)})
    return f"{at}/0.bin" if at else value


def there(data: dict) -> bool:
    """Whether every file these figures name is still on this machine (a new checkout has none)."""
    named = [t for t in (data.get("_with") or {}).values() if isinstance(t, str)]
    at = (data.get("_each") or {}).get("at")
    named += [f"{at}/{i}.bin" for i in range(PARTS)] if at else []
    return all((_made() / n.removeprefix(f"{pages.URL}/made/")).is_file() for n in named)


def figures(kept: Any, make: Any, first: Any = None, show: Any = None) -> dict:
    """A page's kept figures (lib/kept.py) with their files; made again when a file is gone. `first`, `show`: as there, a part made sooner."""
    held = kept.figures(make, first, show)
    if not there(held):
        kept.files_again()
    if not there(held):
        with compute_gate.turn("New look: the files of a page"):
            made = make()          # the same figures write the same files
        if not there(held):        # they cannot be written here: the figures with the rows inside take the place of those that only name them
            held = kept.instead(made)
    return held


def ready(kept: Any) -> tuple[dict, bool] | None:
    held = kept.ready()
    if held is not None and not there(held[0]):
        kept.files_again()
    return held if held is not None and there(held[0]) else None
