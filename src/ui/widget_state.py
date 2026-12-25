"""Settings that survive Streamlit's widget-state garbage collection.

Two independent faults met in the Configuration tab. Both are confirmed. The
AppTest probes of the time drew every section on every run, so they showed
neither, which is why three rounds of repairs missed them; the tests now run
the real app and leave the page and come back (tests/_config_page.py), which
shows the first.

1. EVICTION. Streamlit discards widget state for any key whose widget did not
   render on the previous run. The Configuration tab then drew one section per
   run from a left-nav, so opening Portfolio Risk evicted every `cfg_w*` key and
   a reader's custom weights silently reverted to the documented defaults --
   while the engine carried on ranking, and the panel carried on describing the
   configuration the reader chose. The page draws all five sections on every
   run now, but a run of any other page draws none of them (st.navigation draws
   one page per run), so leaving Configuration evicts them just the same.

2. NO EXPLICIT VALUE. A slider declared with `key=` and no `value=` renders at
   its MINIMUM on the deployed frontend even when session state holds the right
   number. Measured against https://paresh.streamlit.app/ on 2026-09-11:
   fourteen sliders in one DOM, and the only five that rendered wrong were the
   only five that passed no explicit value. The Backtest tab's five lookback
   sliders, identical in range and step but given `float(weights[i])`, rendered
   correctly in the same frame.

So every setting here carries a plain MIRROR key that no widget owns and
nothing evicts, and every widget is handed an explicit value resolved from it.
The widget's own key stays authoritative while it exists, because it is the
fresher of the two the instant someone drags a slider.
"""
from __future__ import annotations

import math
from typing import Any

import streamlit as st

MIRROR_SUFFIX = "__v"


def mirror_key(key: str) -> str:
    return f"{key}{MIRROR_SUFFIX}"


def _coerce(candidate: Any, default: Any, lo: Any, hi: Any) -> Any | None:
    """The candidate as the default's type, or None if it cannot stand in.

    Out-of-range is treated as no value at all. A key that is PRESENT and wrong
    is the case every absence-guarded repair before this one could not fix.
    """
    if candidate is None:
        return None
    if isinstance(default, bool):
        return bool(candidate) if isinstance(candidate, (bool, int)) else None
    if isinstance(candidate, bool):
        return None
    try:
        value = type(default)(candidate)
    except (TypeError, ValueError):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if lo is not None and value < lo:
        return None
    if hi is not None and value > hi:
        return None
    return value


def resolve(key: str, default: Any, *, lo: Any = None, hi: Any = None) -> Any:
    """The live value of a setting: widget, then mirror, then the default."""
    for candidate in (st.session_state.get(key), st.session_state.get(mirror_key(key))):
        value = _coerce(candidate, default, lo, hi)
        if value is not None:
            return value
    return default


def remember(key: str, value: Any) -> None:
    """Record a widget's value where eviction cannot reach it.

    The mirror is never a widget key, so this is always legal -- unlike writing
    `st.session_state[key]` after the widget exists, which raises
    StreamlitWidgetAlreadyInstantiatedError and took the whole tab down when a
    reader set all five weights to zero.
    """
    st.session_state[mirror_key(key)] = value


def put(key: str, value: Any) -> None:
    """Move a widget to `value` from a button's or a pill's callback, and only from there.

    Dropping the widget's state instead left the browser on the old number: Streamlit now knows a widget by its key alone,
    so a new `value=` under the same key does not reach a box already on the page (seen 25 Dec 2026: "Now: Best mix" over
    boxes that still read 40 and 50). A value written in a callback does, and prints no warning beside a default.
    """
    remember(key, value)
    st.session_state[key] = value
