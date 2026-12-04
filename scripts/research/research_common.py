"""Helpers the research scripts share, so a copy cannot drift (S264 C14-006, C14-016). Read-only research.

The scripts import it as a sibling (`from research_common import ...`), as they import each other.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# The pass rule the exit and gate scripts fixed before reading a result: at least +0.5 points a year over the whole
# run and in both halves, and a worst fall no deeper than the base's.
SPANS = ("a year %", "2010-17 %", "2018-26 %")
PASS_GAIN = 0.5


def curve(res) -> pd.Series:
    """A run_backtest result's equity curve, on a DatetimeIndex, without blanks."""
    e = pd.Series(res["equity_curve"]).dropna()
    e.index = pd.DatetimeIndex(e.index)
    return e


def period_bounds(tb: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Each tradebook row's holding period: its start, and its end read from the "Period" label ("d Mon YYYY →
    d Mon YYYY"), the only place the engine writes the end (backtester.py; a machine column waits for the freeze)."""
    start = pd.to_datetime(tb["Period Start"])
    end = pd.to_datetime(tb["Period"].str.split("→").str[1].str.strip(), format="%d %b %Y")
    return start, end


def gains(x: dict, base: dict) -> dict[str, float]:
    """A run's points a year over the base, for the whole run and each half."""
    return {k: x[k] - base[k] for k in SPANS}


def clears(x: dict, base: dict) -> bool:
    """The gain half of the pass rule: +PASS_GAIN points or more in the run and both halves."""
    return all(v >= PASS_GAIN for v in gains(x, base).values())


def beats(x: dict, base: dict) -> bool:
    """The pass rule: +PASS_GAIN points in the run and both halves, and a worst fall no deeper."""
    return clears(x, base) and x["worst fall %"] >= base["worst fall %"]


def months_back(idx: pd.DatetimeIndex, months: int) -> np.ndarray:
    """Position of the last session on or before each date's same date `months` earlier; -1 where none."""
    return idx.searchsorted(idx - pd.DateOffset(months=months), side="right") - 1
