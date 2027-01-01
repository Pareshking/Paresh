"""Numbers in few letters: a year of closes, or what is usual for a share, as text the browser reads back (un3 and two2 in the pages' scripts)."""
from __future__ import annotations

import numpy as np

SIGNS = [c for c in map(chr, range(33, 127)) if c not in '"\\<&'][:90]
TOP = 728_999           # three signs of 90


def closes(values) -> list:
    """[lowest, highest, three signs a value]; three blanks where there is none."""
    v = np.asarray(values, dtype=float)
    there = np.isfinite(v)
    if not there.any():
        return [0, 0, ""]
    lo, hi = float(v[there].min()), float(v[there].max())
    k = np.where(there, np.rint((np.where(there, v, lo) - lo) / ((hi - lo) or 1) * TOP), -1).astype(int)
    return [round(lo, 2), round(hi, 2), "".join("   " if x < 0 else SIGNS[x // 8100] + SIGNS[x // 90 % 90] + SIGNS[x % 90] for x in k)]


def percent(v: float) -> str:
    """A percentage between -100 and +710 with one decimal, in two signs; two blanks for none. A value just off a half stays on its own
    side of it, so that a whole number printed from it is the right one."""
    if not np.isfinite(v):
        return "  "
    k = round(v * 10)
    if k % 10 == 5 and v * 10 != k:
        k += -1 if v * 10 < k else 1
    k = int(min(8099, max(0, k + 1000)))
    return SIGNS[k // 90] + SIGNS[k % 90]
