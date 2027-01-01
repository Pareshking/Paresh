"""The app's copy of NSE's index files as the Indices page's frames, cached (S170).
Shared by the Indices page and the Dashboard's "Valuation and styles" card."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.core.logger import logger
from src.engine import indices_page as ip
from src.loaders import nse_indices as ni
from src.loaders.app_pack import resolve as _pack


def _stamp() -> str:
    """The files read, the R2 pack's copy where it has one (a new pack is a new path), so a
    refreshed pack changes the key without waiting for a pull."""
    files = [Path(_pack(p)) for p in (ni.COMPACT_HISTORY, ni.COMPACT_RECENT)]
    return "|".join(f"{p}:{p.stat().st_mtime_ns}" if p.exists() else "-" for p in files)


def _groups() -> pd.DataFrame:
    """The list of the indices' names and groups; without rows when it is not here (S409): the closes stand, and who needs a name or a group says so."""
    try:
        return ni.groups()[["key", "group", "name"]]
    except (OSError, ValueError, KeyError) as exc:
        logger.warning("%s could not be read (%s): the indices have no names and no groups.", ni.GROUPS.name, type(exc).__name__)
        return pd.DataFrame(columns=["key", "group", "name"], dtype=str)


# Plain fields in the cache, the Frames built outside it (S232): st.cache_data pickles what it
# keeps, and a pull that re-imports src/ between building an object and writing it made pickle find
# another class under the same name ("PicklingError: ... it's not the same object", 24 Nov log).
@st.cache_data(show_spinner=False, ttl=3600)
def _frame_fields(stamp: str) -> dict | None:
    store = ni.read_compact()
    if store.empty:
        return None
    f = ip.frames(store, _groups())
    return {"close": f.close, "pe": f.pe, "pb": f.pb, "dy": f.dy, "names": dict(f.names), "groups": dict(f.groups)}


def _frames(stamp: str) -> ip.Frames | None:
    fields = _frame_fields(stamp)
    return None if fields is None else ip.Frames(**fields)


_frames.clear = _frame_fields.clear  # type: ignore[attr-defined]


def frames() -> ip.Frames | None:
    """None when the copy is missing (the page then says so)."""
    return _frames(_stamp())
