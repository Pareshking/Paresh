"""Point-in-time index membership: who was actually in the index, and when.

A backtest that scores January against today's constituent list has a known bias
in a known direction. Index additions skew toward stocks that have recently done
well, and a momentum screen preferentially buys exactly those, so applying
today's membership to a past month lets the strategy hold names it could not
have known to hold. The result flatters, by an amount nobody can state.

The fix is to know who was in the index at the time. That data was never
purchased -- it is accumulating for free, because the daily sync commits
data/indices/*.csv to git on every run. This module turns those snapshots into a
queryable timeline.

Storage is a baseline plus append-only diffs. Index membership changes rarely --
NSE reconstitutes semi-annually -- so a full list per day would be almost
entirely repetition. A baseline of ~750 symbols and a handful of small diffs
stays small enough to commit daily for years.

What it CANNOT do is reconstruct membership before the first snapshot. Ask for a
date before coverage and you get None, not a guess. A silent fallback to today's
list is precisely the bias this module exists to remove.
"""

from __future__ import annotations

import json
import os
from datetime import date, datetime
from pathlib import Path
from functools import lru_cache
from typing import Any
from collections.abc import Iterable

from src.core.logger import logger
from src.core.tickers import is_tradeable_symbol
from src.loaders.app_pack import resolve as _pack

# Repo-root anchored: see the note on LOG_PATH in corporate_actions.py. A
# missing history here silently returns None, which the backtester counts as
# "no point-in-time coverage" and falls back to TODAY's constituent list --
# reintroducing exactly the survivorship bias this module exists to remove.
HISTORY_PATH = Path(__file__).resolve().parents[2] / "data" / "membership_history.json"
SCHEMA_VERSION = 1
DEFAULT_INDEX = "NIFTY TOTAL MARKET"


def _as_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return _parse_day(str(value)[:10])


@lru_cache(maxsize=8192)
def _parse_day(text: str) -> date:
    """A run reads the same few hundred dates of one list at every rebalance (24,000 readings, S343)."""
    return datetime.strptime(text, "%Y-%m-%d").date()


def _clean(symbols: Iterable[str]) -> list[str]:
    """Real constituents only, deduplicated and sorted.

    Placeholders are filtered with the same predicate the index loader uses. If
    the two disagreed, every DUMMY row appearing or vanishing would register as
    a membership change and the diffs would fill with phantom churn.
    """
    return sorted({
        str(s).strip().upper() for s in symbols if is_tradeable_symbol(s)
    })


def empty_history(index: str = DEFAULT_INDEX) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "index": index,
        "baseline": None,
        "changes": [],
    }


def load_history(path: Path | str = HISTORY_PATH) -> dict[str, Any]:
    """Read the timeline, or an empty one. A corrupt file raises, never resets."""
    p = Path(path)
    if not p.exists():
        logger.warning(
            "No membership history at %s; point-in-time constituents are "
            "unavailable and the backtest will score against the CURRENT "
            "index membership.", p,
        )
        return empty_history()
    with Path(_pack(p)).open("r", encoding="utf-8") as fh:
        history = json.load(fh)
    if not isinstance(history, dict) or "changes" not in history:
        raise ValueError(f"{p} is not a membership history")
    _date_order(history, str(p))
    for key, sub in (history.get("indices") or {}).items():
        if isinstance(sub, dict):
            _date_order(sub, f"{p} [{key}]")
    return history


def _date_order(timeline: dict[str, Any], where: str) -> None:
    """Put a timeline's changes in date order, in place, and say so if they were not.

    members_on stops at the first change dated after its target, so it reads
    the changes in date order. record_snapshot keeps that order, but scripts
    write the file too (S264 C05-021). The sort is stable: changes on one date
    keep their order.
    """
    changes = timeline.get("changes") or []
    ordered = sorted(changes, key=lambda c: _as_date(c["date"]))
    if ordered != changes:
        logger.warning("Membership history %s: changes were out of date order; read in date order.", where)
        timeline["changes"] = ordered


def save_history(history: dict[str, Any], path: Path | str = HISTORY_PATH) -> None:
    """Write the timeline whole or not at all.

    The file is written beside the target and then moved over it, so a failure
    mid-write (a value json cannot write, a kill, a full disk) leaves the old
    file in place, not a truncated one (S264 C05-049).
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump(history, fh, indent=2)
            fh.write("\n")
        os.replace(tmp, p)
    finally:
        tmp.unlink(missing_ok=True)


def coverage(history: dict[str, Any]) -> tuple[date | None, date | None]:
    """First and last dates the timeline can answer for."""
    baseline = history.get("baseline")
    if not baseline:
        return None, None
    first = _as_date(baseline["date"])
    changes = history.get("changes") or []
    last = _as_date(changes[-1]["date"]) if changes else first
    return first, last


def record_snapshot(
    history: dict[str, Any], on: Any, symbols: Iterable[str]
) -> tuple[dict[str, Any], bool]:
    """Append one day's membership. Returns (history, changed).

    Append-only and chronological: a snapshot dated on or before the last
    recorded date is rejected rather than reordered or merged. A day whose
    membership matches the previous state writes nothing -- that is the normal
    case, and it is why the file stays small.
    """
    snap_date = _as_date(on)
    members = _clean(symbols)
    if not members:
        raise ValueError("refusing to record an empty membership snapshot")

    out = dict(history)
    out.setdefault("schema_version", SCHEMA_VERSION)
    out.setdefault("index", DEFAULT_INDEX)
    out["changes"] = list(out.get("changes") or [])

    if not out.get("baseline"):
        out["baseline"] = {"date": snap_date.isoformat(), "symbols": members}
        return out, True

    first, last = coverage(out)
    if snap_date <= last:
        raise ValueError(
            f"snapshot {snap_date} is not after the last recorded date {last}; "
            "membership history is append-only"
        )

    previous = members_on(out, last)
    assert previous is not None
    added = sorted(set(members) - previous)
    removed = sorted(previous - set(members))
    if not added and not removed:
        return out, False

    out["changes"].append(
        {"date": snap_date.isoformat(), "added": added, "removed": removed}
    )
    return out, True


def members_on(history: dict[str, Any], on: Any, *, canonical: bool = False) -> set[str] | None:
    """Constituents as of `on`, or None when the date predates coverage.

    `canonical=True` follows ticker changes recorded under ``history["aliases"]``
    ({"HEG": {"new_symbol": "HEGAM", ...}}): a name listed under an old ticker is
    returned under the one its prices are filed under. A ticker change is not an
    exit, and the price history lives under the current symbol (Yahoo serves a
    renamed stock's whole past under its new ticker), so the backtester asks for
    the canonical form. The default stays the raw record, which is what the daily
    sync diffs against.

    None is the honest answer, and callers must treat it as "unknown" rather
    than falling back to the current list. Returning today's membership for a
    date we have no record of would reintroduce exactly the bias this module
    removes, while looking like it had been removed.
    """
    baseline = history.get("baseline")
    if not baseline:
        return None
    target = _as_date(on)
    first = _as_date(baseline["date"])
    if target < first:
        return None

    members = set(baseline["symbols"])
    for change in history.get("changes") or []:
        if _as_date(change["date"]) > target:
            break
        members |= set(change.get("added") or [])
        members -= set(change.get("removed") or [])
    if canonical:
        aliases = history.get("aliases") or {}
        members = {(aliases[s]["new_symbol"] if s in aliases else s) for s in members}
    return members


def changes_in_force(history: dict[str, Any], on: Any) -> int | None:
    """How many of the record's changes `members_on` applies for `on`: two days with the same count have the same
    list. None when the date predates coverage, as there."""
    baseline = history.get("baseline")
    target = _as_date(on)
    if not baseline or target < _as_date(baseline["date"]):
        return None
    n = 0
    for change in history.get("changes") or []:
        if _as_date(change["date"]) > target:
            break
        n += 1
    return n


def describe(history: dict[str, Any]) -> dict[str, Any]:
    first, last = coverage(history)
    changes = history.get("changes") or []
    churn = sum(
        len(c.get("added") or []) + len(c.get("removed") or []) for c in changes
    )
    return {
        "index": history.get("index", DEFAULT_INDEX),
        "first": first.isoformat() if first else None,
        "last": last.isoformat() if last else None,
        "snapshots_with_changes": len(changes),
        "total_churn": churn,
        "current_size": len(members_on(history, last)) if last else 0,
    }


def load_history_or_none(path: Path | str = HISTORY_PATH) -> dict[str, Any] | None:
    """The timeline if one is usable, else None — for callers that pass it to the backtester.

    Every in-app caller of ``run_backtest`` previously omitted ``_membership``
    entirely, so ``_index_mask`` returned None on every rebalance and every
    month on screen was scored against TODAY's constituent list. The bias that
    produces is the one this module exists to remove, and it was reintroduced
    not by a fallback but by an argument nobody passed.

    A missing or empty history still yields None, because None is the honest
    answer and the backtester counts it (``current_universe_periods``) rather
    than hiding it. A corrupt file is reported by ``load_history`` and swallowed
    here only to the extent of returning None: the app must render, but it must
    not claim point-in-time coverage it does not have.
    """
    try:
        history = load_history(path)
    except (ValueError, OSError) as exc:
        # Said, not swallowed (S264 C05-020): the docstring promised a report that never came.
        logger.error("membership history %s cannot be read (%s: %s): point-in-time membership is OFF and "
                     "every month is scored against today's index list", path, type(exc).__name__, exc)
        return None
    return history if history.get("baseline") else None


def unreadable_reason(path: Path | str | None = None) -> str | None:
    """Why the timeline on disk cannot be read, or None when it reads or is absent.

    For a writer that must refuse rather than fall back: the record freezes a month
    scored on the members of its signal day, and a corrupt file would otherwise turn
    that into today's list without a word (S264 C05-020). A missing file is not
    "unreadable": load_history reports it, and the tests run with none.
    """
    p = Path(HISTORY_PATH if path is None else path)
    if not p.exists():
        return None
    try:
        load_history(p)
    except (ValueError, OSError) as exc:
        return f"{type(exc).__name__}: {exc}"
    return None
