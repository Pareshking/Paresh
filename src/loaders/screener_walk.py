"""Whether Screener let the walk behind the store finish: a record in the store's own file (S311, audit U04-03).

The store alone cannot tell a walk cut short from a smaller list, so a session held for part of the stocks read as
reached and the catch-up let it be until the next night. The nightly sync (scripts/sync_screener.py) writes the session
here when Screener stopped the walk that was fetching it, in the parquet's metadata, which no reader of the prices
sees; the catch-up (scripts/screener_catchup.py) reads it from the copy it downloads anyway. Nothing is written after a
complete walk, so that file is byte for byte what it was, and every pandas write of the store drops the record: it
holds until the next walk stores its prices.

Kept apart from screener_loader, which needs `requests`: the catch-up job installs pandas and pyarrow only.
"""
from __future__ import annotations

import os
from datetime import date

import pyarrow.parquet as pq

_KEY = b"screener_walk_cut_short"


def cut_short_session(path: str) -> date | None:
    """The session whose walk Screener cut short, or None (a complete walk, or no readable record)."""
    try:
        note = (pq.read_schema(path).metadata or {}).get(_KEY)
        return date.fromisoformat(note.decode()) if note else None
    except Exception:  # noqa: BLE001  (an unreadable record reads as none: the catch-up as before it existed)
        return None


def mark_cut_short(path: str, session: date) -> None:
    """Record in the store at `path` that the walk fetching `session` was cut short; no price is touched."""
    table = pq.read_table(path)
    meta = {**(table.schema.metadata or {}), _KEY: session.isoformat().encode()}
    tmp = path + ".tmp"
    try:
        pq.write_table(table.replace_schema_metadata(meta), tmp, compression="zstd")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
