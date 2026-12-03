"""S264 C10-033: the "2010-2018 value is x 1e5" rule is written once (src/loaders/nse_value.py).

The long-file builder and the bar audit each typed it, with their own literals; one drifting from the other would
have the audit judge a day by a scale the long file did not use.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pandas as pd

from src.loaders import nse_value

ROOT = Path(__file__).resolve().parents[1]
USERS = ("scripts/build_nse_long_prices.py", "scripts/audit_raw_bars.py")


def test_both_readers_take_the_rule_from_one_place():
    for rel in USERS:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        numbers = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)}
        assert not numbers & {1e5, 1e3}, f"{rel} types the value-scale rule again: {sorted(numbers & {1e5, 1e3})}"
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)
                 and isinstance(n.value, ast.Name) and n.value.id == "nse_value"}
        assert {"is_scaled", "MIRROR_SCALE"} <= attrs, (rel, attrs)


def test_a_day_is_scaled_only_above_the_threshold():
    ratio = pd.Series([1.0, 999.9, 1000.0, 1000.1, 1e5, np.nan])
    assert nse_value.is_scaled(ratio).tolist() == [False, False, False, True, True, False]
    assert (nse_value.MIRROR_SCALE, nse_value.SCALED_ABOVE) == (1e5, 1e3)
