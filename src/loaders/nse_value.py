"""NSE's traded value, in rupees on every day (S264 C10-033).

R2's mirror rows for 2010-2018 carry the traded value x 1e5 (the mirror's TURNOVER_LACS held rupees then). A day's
value over close x volume is about 1 in rupees, so a day whose median ratio is above 1e3 is one of those and is
divided back. The long-file builder (scripts/build_nse_long_prices.py) and the bar audit (scripts/audit_raw_bars.py)
both read the rule from here. R2 is never rewritten.
"""
from __future__ import annotations

MIRROR_SCALE = 1e5   # what the mirror's 2010-2018 value was multiplied by
SCALED_ABOVE = 1e3   # a day's median value / (close x volume) above this is a scaled day


def is_scaled(day_ratio):
    """True for a day (or each day of a series) whose median value / (close x volume) shows the x 1e5 scale."""
    return day_ratio > SCALED_ABOVE
