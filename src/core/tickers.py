"""Canonical ticker labels.

Every cache, snapshot and frame in this app stores the bare NSE symbol ("INDIGO"); an exchange suffix
(".NS", from the Yahoo era and some older caches) is dropped on the way in. The conversion is one
expression, which is why it was once written twelve times, spelled differently.

That was not a style problem. It is the surface the duplicate-column bug lived on: the incremental
price merge normalised one frame and not the other, the labels disagreed, and a vertical concat
silently produced 7,500 columns where 3,750 belonged.

Two frames can only be merged safely if they were labelled by the same code, so there is one
`normalise_symbol`, here, and everything calls it.
"""

from __future__ import annotations


NSE_SUFFIX = ".NS"


def normalise_symbol(value: object) -> str:
    """"indigo.ns " -> "INDIGO". Idempotent, and safe on any object.

    Case is folded BEFORE the suffix is removed. Every inline copy of this did
    it the other way round -- .replace(".NS", "").strip().upper() -- which
    leaves a lowercase ".ns" untouched and yields "INDIGO.NS". Yahoo happens to
    send uppercase, so the flaw never fired; it was still one casing change
    away from producing two labels for one stock.

    removesuffix, not replace: a ".NS" occurring anywhere but the end is part
    of the name, not a market suffix.
    """
    return str(value).strip().upper().removesuffix(NSE_SUFFIX).strip()


def is_tradeable_symbol(value: object) -> bool:
    """False for NSE's placeholder and junk rows, True for a real ticker.

    NSE ships DUMMY rows in its constituent files for corporate actions in
    flight -- "Dummy Triveni Ltd.,Capital Goods,DUMMYTRVN,EQ,DUM256C01024" is a
    real line in ind_niftytotalmarket_list.csv. They have no price history, so a
    universe carrying one could rank and buy a ticker that cannot be traded.

    Defined once, here, because the index loader and the point-in-time
    membership store must agree on what counts as a constituent. If they
    disagreed, membership diffs would show phantom additions and removals every
    time a placeholder came or went.
    """
    # A missing value is not a ticker: str(None) is "NONE" and str(pd.NA) is "<NA>", which passed
    # as four-letter symbols (S264 C01-022). The text "NAT" is left alone: it could be a real ticker.
    if value is None or (not isinstance(value, str) and _is_missing(value)):
        return False
    symbol = str(value).strip().upper()
    return bool(symbol) and not (
        symbol.startswith("DUMMY") or len(symbol) < 2 or symbol in ("NAN", "NONE", "<NA>")
    )


def _is_missing(value: object) -> bool:
    try:
        import pandas as pd
        return bool(pd.isna(value)) if pd.api.types.is_scalar(value) else False
    except (TypeError, ValueError):
        return False
