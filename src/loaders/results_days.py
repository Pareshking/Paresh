"""The days each company's board met on its results, thirteen months back (S389, rows 17 and 19).

  data/results_days.csv      symbol, days (YYYY-MM-DD, a space between two), a line a company. From the exchange's list of board meetings: a year back asked
                             for once, then carried on every night from data/results_calendar.csv. Written by scripts/collect_results_days.py in the job
                             "Results calendar". Read by the Watchlist ("results last year") and Indices (when half the companies had reported).

A meeting is what the exchange lists. One put off after it was announced can stand there with both days: of two meetings within PAIR days the later one
counts, when no other says better.
"""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = Path(__file__).resolve().parents[2] / "data" / "results_days.csv"
YEAR, AHEAD, PAIR = pd.DateOffset(years=1), pd.Timedelta(days=100), pd.Timedelta(days=12)
STALE = pd.Timedelta(days=75)               # results come in every month of the year: a file without a day for longer has stopped
MOST = .6                                   # of a list's companies that must have a day before "half of them" is said


def read(until: pd.Timestamp, path: Path | None = None) -> dict[str, pd.DatetimeIndex]:
    """{share: its results days}, by today's codes; {} when the file is missing, unreadable, too short to reach a year back, or has stopped."""
    from src.loaders import app_pack
    from src.loaders.nse_identity import auto_renames
    path = path or FILE
    try:
        d = pd.read_csv(app_pack.resolve(path), keep_default_na=False)
        rows = d.assign(day=d["days"].str.split()).explode("day").dropna(subset=["day"])
        rows["day"] = pd.to_datetime(rows["day"], format="%Y-%m-%d")
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, KeyError, AttributeError) as exc:
        logger.warning("%s could not be read (%s); the pages say so.", Path(path).name, type(exc).__name__)
        return {}
    rows = rows[rows["day"] <= until]
    if rows.empty or rows["day"].min() > until - YEAR or rows["day"].max() < until - STALE:
        return {}
    new = {old: v["new_symbol"] for old, v in auto_renames(set(rows["symbol"])).items()}
    return {s: pd.DatetimeIndex(sorted(set(g))) for s, g in rows["day"].groupby(rows["symbol"].map(lambda s: new.get(s, s)))}


def first_after(days: pd.DatetimeIndex, start: pd.Timestamp, end: pd.Timestamp) -> pd.Timestamp | None:
    """The first meeting after `start` and to `end`; the later one when it was held in two sittings or put off by a few days."""
    d = days[(days > start) & (days <= end)]
    if not len(d):
        return None
    return d[d <= d[0] + PAIR][-1]


def a_year_ago(held: dict[str, pd.DatetimeIndex], day: pd.Timestamp) -> dict[str, pd.Timestamp]:
    """{share: the day its results came a year ago}, of the results that come next: the first within 100 days from this day of last year."""
    found = {s: first_after(d, day - YEAR, day - YEAR + AHEAD) for s, d in held.items()}
    return {s: d for s, d in found.items() if d is not None}


def pace(held: dict[str, pd.DatetimeIndex], who: Iterable[str], quarter: pd.Timestamp) -> dict | None:
    """When half and three in four of `who` had reported the quarter that ended a year before `quarter`: {"half", "most": days, "n", "of"}. None when
    fewer than MOST of them have a day."""
    who, end = list(who), pd.Timestamp(quarter) - YEAR + pd.offsets.MonthEnd(0)
    came = sorted(d for s in who if s in held and (d := first_after(held[s], end, end + AHEAD)) is not None)
    if not who or len(came) < MOST * len(who):
        return None
    return {"half": came[(len(came) + 1) // 2 - 1], "most": came[-(-3 * len(came) // 4) - 1], "n": len(came), "of": len(who)}
