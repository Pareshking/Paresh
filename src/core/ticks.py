"""The one decoder of a qualification cell's tick ("Above 50 EMA", "Near 52W High").

The ranking writes tick marks, not booleans, so every consumer has to decode them. A leaf module, so
the engine (exit_watch) and the UI (theme's callers, the row renderers) read the same set: the copies
drifted apart before (one omitted .strip(); the vectorised ones used .map(), which keeps the source
dtype on an empty frame and gave a str-dtype mask that crashed the Qualified tab), and exit_watch kept
its own copy of the set until S264 C07-008.
"""
from __future__ import annotations

TICK_TRUE = frozenset({"✅", "✓", "TRUE", "1", "YES", "Y"})


def is_tick_true(value) -> bool:
    """Whether a qualification cell means "yes": True (or numpy's), or one of TICK_TRUE in any case."""
    return value is True or (
        value is not None and str(value).strip().upper() in TICK_TRUE
    )
