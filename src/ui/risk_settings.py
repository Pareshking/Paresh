"""The Backtest's caps and liquidity floor, set on Configuration's Portfolio limits.

One table, key -> (default, lowest, highest), read by app.py (which hands the values to the Backtest), by the
Configuration widgets' ranges and by their resolver, so a stored value out of range is rejected the same way
everywhere (S264 C01-006: app.py kept its own copy of the bounds). The model book on Portfolio and Actions keeps the
record's own limits and reads none of these.
"""
from __future__ import annotations

from typing import Any

from src.core.config import DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP
from src.engine.liquidity import DEFAULT_FLOOR_CR
from src.ui.widget_state import resolve

RISK: dict[str, tuple[Any, Any, Any]] = {
    "cfg_sc": (round(DEFAULT_SECTOR_CAP * 100), 15, 50),
    "cfg_stc": (round(DEFAULT_STOCK_CAP * 100), 2, 15),
    "cfg_lf": (False, None, None),
    "cfg_lfv": (DEFAULT_FLOOR_CR, 1, 500),
}


def risk(key: str) -> Any:
    """The live value of one cap or floor setting, resolved before it is rendered."""
    default, lo, hi = RISK[key]
    return resolve(key, default, lo=lo, hi=hi)
