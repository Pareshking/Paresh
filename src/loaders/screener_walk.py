"""Whether Screener let the walk behind the store finish: a record in the store's own file (S311, audit U04-03).

The store alone cannot tell a walk cut short from a smaller list, so a session held for part of the stocks read as
reached and the catch-up let it be until the next night. The nightly sync (scripts/sync_screener.py) writes the session
here when Screener stopped the walk that was fetching it, in the parquet's metadata, which no reader of the prices
sees; the catch-up (scripts/screener_catchup.py) reads it from the copy it downloads anyway. Nothing is written after a
complete walk, so that file is byte for byte what it was, and every pandas write of the store drops the record: it
holds until the next walk stores its prices.

A second record of the same kind (S413): when the store's newest session was settled before 22:30 IST, the time it settled
(NSE's file of the day, src/core/early_settle.py). Whoever reads the store later the same night, or the long file's nightly
build, then knows that the session in it is settled and since when. A session settled at 22:30 has no record.

Kept apart from screener_loader, which needs `requests`: the looks before a fetch (scripts/fetch_done.py) install pandas and
pyarrow only.
"""
from __future__ import annotations

import os
from datetime import date, datetime

import pyarrow.parquet as pq

_KEY = b"screener_walk_cut_short"
_EARLY = b"screener_settled_early"


def cut_short_session(path: str) -> date | None:
    """The session whose walk Screener cut short, or None (a complete walk, or no readable record)."""
    try:
        note = (pq.read_schema(path).metadata or {}).get(_KEY)
        return date.fromisoformat(note.decode()) if note else None
    except Exception:  # noqa: BLE001  (an unreadable record reads as none: the catch-up as before it existed)
        return None


def settled_early(path: str) -> datetime | None:
    """When the store's newest session was proven settled before 22:30 IST, or None (it was not, or no readable record)."""
    from src.core.market_time import parse_instant
    try:
        return parse_instant(((pq.read_schema(path).metadata or {}).get(_EARLY) or b"").decode())
    except Exception:  # noqa: BLE001  (an unreadable record reads as none: the session settles at 22:30)
        return None


def mark_cut_short(path: str, session: date) -> None:
    """Record in the store at `path` that the walk fetching `session` was cut short; no price is touched."""
    _mark(path, _KEY, session.isoformat())


def mark_early(path: str, at: datetime) -> None:
    """Record in the store at `path` when its newest session was proven settled (S413); no price is touched."""
    _mark(path, _EARLY, at.isoformat())


def _mark(path: str, key: bytes, text: str) -> None:
    table = pq.read_table(path)
    meta = {**(table.schema.metadata or {}), key: text.encode()}
    tmp = path + ".tmp"
    try:
        pq.write_table(table.replace_schema_metadata(meta), tmp, compression="zstd")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
