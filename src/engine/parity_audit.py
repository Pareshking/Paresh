"""Diagnostics for comparing a recomputed backtest with the frozen monthly ledger.

The ledger remains authoritative. This module never edits it: it reports coverage
gaps and strategy/benchmark drift so a caller can distinguish a mismatch from
a missing comparison period.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.engine.track_record import calendar_month_returns


DEFAULT_TOLERANCE = 5e-4  # 0.05 percentage points
# Drifts the owner has looked at and accepted (frozen month kept as it is).
ACCEPTED_DRIFT_PATH = Path(__file__).with_name("parity_accepted_drift.json")


def load_accepted_drift(path: Path = ACCEPTED_DRIFT_PATH, system: str = "750") -> dict[str, Any]:
    """The accepted drifts by month for one record; empty when the file is absent.

    The Nifty 750's are under "months" (the original layout); every other
    record's under "systems" -> <system> -> "months", so an entry accepted for
    one record can never pass another's month (owner, 7 Nov 2026: Nano Cap's
    October accepted like the 750's).
    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if system == "750":
        return data.get("months", {})
    return data.get("systems", {}).get(system, {}).get("months", {})


def load_accepted_book(system: str, book: str, path: Path | None = None) -> dict[str, Any] | None:
    """The book of a month ("2026-12") the owner accepted although it moved since the freeze before formed it; None
    without one. Under "systems" -> <system> -> "books" -> <month>: "book" {symbol: weight as a fraction}, "reason" and
    "decided". An entry with no reason, or not yet decided, is not an acceptance. One record's entry never passes another's."""
    try:
        data = json.loads(Path(path or ACCEPTED_DRIFT_PATH).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    entry = data.get("systems", {}).get(system, {}).get("books", {}).get(book)
    return entry if entry and entry.get("book") and entry.get("reason") and entry.get("decided") else None


def _is_accepted(entry: Any, stored: float, current: float, tolerance: float) -> bool:
    """Accepted only for the exact stored value and a replay still at the
    accepted one: a different stored value or a further move fails again."""
    if not isinstance(entry, dict) or "stored" not in entry or "replay" not in entry:
        return False
    return (abs(float(entry["stored"]) - stored) <= 1e-9
            and abs(float(entry["replay"]) - current) <= tolerance)


def compare_monthly_ledger(
    ledger: dict[str, Any],
    strategy_curve: pd.Series,
    benchmark_curve: pd.Series,
    *,
    tolerance: float = DEFAULT_TOLERANCE,
    accepted: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compare recomputed calendar-month returns with frozen ledger rows.

    Returns a machine-readable report. Existing ledger rows are never changed.
    Missing months are reported separately from numerical drift. A month is
    within tolerance only when both stored series that exist can be compared.

    `accepted` (month -> {series: {"stored", "replay"}}) marks drifts the owner
    accepted; such a month reads "accepted" and does not fail the comparison.
    """
    if tolerance < 0 or not np.isfinite(tolerance):
        raise ValueError("tolerance must be a finite, non-negative number")

    strategy = calendar_month_returns(strategy_curve)
    benchmark = calendar_month_returns(benchmark_curve)
    months = ledger.get("months", {})
    accepted = accepted or {}
    rows: list[dict[str, Any]] = []

    for key, frozen in sorted(months.items()):
        period = pd.Period(key, freq="M")
        row: dict[str, Any] = {"month": key, "status": "match"}
        compared = 0
        missing: list[str] = []
        drifts: dict[str, float] = {}
        allowed: list[str] = []

        for field, curve in (("strategy", strategy), ("benchmark", benchmark)):
            stored = frozen.get(field)
            if stored is None:
                continue
            if period not in curve.index:
                missing.append(field)
                continue
            current = float(curve.loc[period])
            delta = current - float(stored)
            compared += 1
            row[f"{field}_stored"] = float(stored)
            row[f"{field}_recomputed"] = current
            row[f"{field}_drift"] = delta
            if abs(delta) > tolerance:
                if _is_accepted(accepted.get(key, {}).get(field), float(stored), current, tolerance):
                    allowed.append(field)
                else:
                    drifts[field] = delta

        if missing:
            row["status"] = "missing_recomputed_period"
            row["missing_series"] = missing
        elif drifts:
            row["status"] = "drift"
            row["drifted_series"] = sorted(drifts)
        elif compared == 0:
            row["status"] = "not_comparable"
        elif allowed:
            row["status"] = "accepted"
            row["accepted_series"] = sorted(allowed)

        rows.append(row)

    counts = {
        status: sum(1 for row in rows if row["status"] == status)
        for status in (
            "match", "accepted", "drift", "missing_recomputed_period", "not_comparable"
        )
    }
    return {
        "tolerance": tolerance,
        "ledger_months": len(months),
        "recomputed_strategy_months": len(strategy),
        "recomputed_benchmark_months": len(benchmark),
        "counts": counts,
        "passed": counts["drift"] == 0 and counts["missing_recomputed_period"] == 0
                  and counts["not_comparable"] == 0,
        "rows": rows,
    }


# Statuses that make the comparison red (the parity gate's `ledger_parity`).
_RED = ("drift", "missing_recomputed_period", "not_comparable")


def freeze_refusal(report: dict[str, Any]) -> str | None:
    """Why the month freeze must not strike a month, or None when it may.

    `report` is compare_monthly_ledger's, with the accepted drifts passed in.
    Any month the comparison marks red (a drift not accepted, a month the
    replay cannot cover, a row with nothing to compare) refuses the freeze:
    a replay that disagrees with the frozen months is a replay on different
    data, and the month about to be struck would be struck on it (S89/S92:
    October 2026 was frozen on 3 Nov on a store carrying BSE closes, with
    September already drifting). Accepted drifts (status "accepted") pass.
    """
    red = [row for row in report.get("rows", []) if row.get("status") in _RED]
    if not red:
        return None
    parts = []
    for row in red:
        if row["status"] == "drift":
            parts.append(row["month"] + " (" + ", ".join(
                f"{name} {row[f'{name}_drift'] * 100:+.3f} pp"
                for name in row.get("drifted_series", [])) + ")")
        else:
            parts.append(f"{row['month']} ({row['status'].replace('_', ' ')})")
    return ("ledger parity is red for " + "; ".join(parts)
            + ": no month frozen (accept the drift in parity_accepted_drift.json, "
            "or fix the prices, then re-run)")


def pins_refusal(stats: dict[str, Any]) -> str | None:
    """Why the freeze must not strike a month on the stored books it was given, or None (S185 phase 2).

    `stats` is run_backtest's. A stored name with no prices today (``pins_unmet``) would leave the
    stored book short; a stored fill date that is not a fill of this run (``pins_unused``) means the
    run's calendar no longer meets the record's. Either way the run did not hold the books the record
    holds, and the month struck on it would not follow from them. ``pins_changed`` (today's prices
    pick another book than the one stored) is listed by the caller and does not refuse: holding the
    stored book through it is what the pin is for.
    """
    parts = []
    if stats.get("pins_unmet"):
        parts.append("stored names without prices: " + ", ".join(stats["pins_unmet"]))
    if stats.get("pins_unused"):
        parts.append("stored books on days that are not a fill of this run: " + ", ".join(stats["pins_unused"]))
    return ("; ".join(parts) + ": no month frozen (find why, then re-run)") if parts else None


def drift_a_new_book_can_clear(report: dict[str, Any], stored_months: set[str]) -> list[str] | None:
    """The red months the freeze may strike past when the new month's book has not moved, or None (S185 phase 2).

    Owner, 10 Dec 2026: "Stop if new book moves". A month whose own book is not stored (the 750's January
    to September 2026) can drift on a path that no longer reaches a new month, since the stored books are
    held as stored; the freeze job then compares the new month's book with the one formed at the time
    (update_track_record.py) and strikes it only if they are the same. None, and the freeze stops as
    before, when any red month is not a drift (a missing period, nothing to compare) or is a month whose
    own book is stored (`stored_months`): its book cannot have moved, so a close inside it did.
    """
    red = [row for row in report.get("rows", []) if row.get("status") in _RED]
    if any(row["status"] != "drift" or row["month"] in stored_months for row in red):
        return None
    return [row["month"] for row in red]
