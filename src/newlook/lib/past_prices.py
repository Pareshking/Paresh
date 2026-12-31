"""Prices that reach back, and the studies of past prices the pages quote.

`daily` joins NSE's long daily file (src/loaders/nse_long.py, weekly, since 2008) to the site's own closes, so a reading "since
October 2021" counts sessions. `studies` reads the results that no server should work out while a reader waits: replays of the
January 2027 rules and counts over fifteen to thirty years. That file is not written yet: every figure in it is then missing, and the page
says "not here yet" in its place.

    data/reference/long_run_figures.json   about 15 KB; written once a month by a script still to be approved (the counts of the
    studio, docs/archive/S350_PANEL_2026-12-28), read by the Dashboard, the Stock page and the Backtest. See STUDIES for its keys.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = Path(__file__).resolve().parents[3] / "data" / "reference" / "long_run_figures.json"
# What the Dashboard reads from it. Replays of the rule: how far it fell and when it was back (deep, falls, back_on), its waits, the
# months that tell skill from luck, how many shares it changes. Counts on past prices: results days, halved and beaten-down shares,
# calm and jumpy ones, how many shares are enough, how long a place lasts, two shares that made the difference, one bet in a bad month.
STUDIES = ("deep", "falls", "back_on", "waits", "needed", "change", "step_usual", "bet", "jolt", "halved", "bargain", "jumpy", "many", "turn",
           "two", "again", "led_again", "slice", "bad_month", "list_fall", "rupees", "replay_weather")


def studies(path: Path = FILE) -> dict:
    """The file's figures by name; {} while there is none, or when it cannot be read."""
    if not path.exists():
        return {}
    try:
        return dict(json.loads(path.read_text(encoding="utf-8"))["figures"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.warning("%s not read (%s): the page says these figures are not here yet.", path.name, type(exc).__name__)
        return {}


def join(long: pd.DataFrame | None, own: pd.DataFrame) -> pd.DataFrame:
    """The long file's closes, then `own` after its last day. The two may stand on different splits, so each company's old part is
    put on `own`'s basis at the last day both have; a company the long file lacks keeps its own column."""
    if long is None or long.empty:
        return own
    long = long[long.index <= own.index[-1]].astype("float64")
    after = own[own.index > long.index[-1]]
    both = [c for c in own.columns if c in long.columns]
    a, b = long[both], own[both].reindex(long.index)
    common = a.where(b.notna()).ffill().iloc[-1]
    scale = (b.where(a.notna()).ffill().iloc[-1] / common).where(lambda s: s > 0).fillna(1.0)
    old = long.copy()
    old[both] = a * scale
    extra = own[[c for c in own.columns if c not in long.columns]].reindex(long.index)
    return pd.concat([pd.concat([old, extra], axis=1), after.reindex(columns=[*old.columns, *extra.columns])])


def daily(own: pd.DataFrame, wanted, since: str) -> tuple[pd.DataFrame, bool]:
    """(daily closes of `wanted` since `since`, whether the long file was read). Without it, the site's own closes alone, which are
    daily for about the last year."""
    from src.loaders import nse_long
    wanted = sorted(set(wanted) | set(own.columns))
    long = nse_long.load_columns(wanted, start=pd.Timestamp(since))
    return join(long, own), long is not None and not long.empty
