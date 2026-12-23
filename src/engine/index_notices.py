"""An index's list as NSE's notices make it, over NSE's own constituent file (S309 L0).

NSE announces each change to an index in a notice and then updates the index's constituent file. For the Nifty 1000
the file has lagged: on 23 Dec 2026 niftyindices.com still served a file byte-identical to the one committed on 1 Dec,
listing HINDWAREAP and not MPIMANIPAL, which ind_prs03122026_1.pdf swapped from 11 Dec 2026 ("on account scheme of
amalgamation of Hindware Home Innovation Ltd. into Hindware Ltd."). The daily sync recorded that file as it was, so the
history, the Nifty 1000 system and the Ultra Nano list ("outside the Nifty 1000") all followed it.

The list the site reads is therefore NSE's file with every due notice applied, in the order the notices take effect.
The notices are the ledger scripts/nifty1000_notices.py keeps (data/reference/nse/nifty1000_notices.json: each one's
URL, SHA-256 and the symbols it includes and excludes). Applying a notice NSE's file already carries changes nothing,
so the step falls silent once NSE catches up.

A notice is due for the list at the close of `day` when it takes effect on or before the next NSE session: NSE's
"effective from December 31, 2026 (close of December 30, 2026)" is the list after the close of the 30th, the close
the January book is ranked on (S245), as the daily sync records the Total Market's list on the evening NSE updates it.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from collections.abc import Iterable
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
NIFTY_1000_LEDGER = ROOT / "data" / "reference" / "nse" / "nifty1000_notices.json"


def load(path: Path | str | None = None) -> list[dict[str, Any]]:
    """The ledger's notices that change the index, in the order they take effect ([] without a ledger). The Nifty
    1000's ledger unless `path` names another."""
    path = NIFTY_1000_LEDGER if path is None else path
    try:
        ledger = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    said = [n for n in ledger.get("notices", [])
            if n.get("mentions") and n.get("effective") and (n.get("included") or n.get("excluded"))]
    return sorted(said, key=lambda n: (n["effective"], n.get("issued", ""), n.get("notice", "")))


def next_session(day: Any) -> date:
    """NSE's first session after `day` (src/loaders/nse_calendar.sessions: weekends and NSE's holidays skipped)."""
    from src.loaders.nse_calendar import sessions

    d = pd.Timestamp(day).date()
    after = sessions(d + timedelta(days=1), d + timedelta(days=21))
    return after[0].date() if after else d + timedelta(days=1)


def due(notices: Iterable[dict[str, Any]], day: Any) -> list[dict[str, Any]]:
    """The notices in force for the list at the close of `day`: those taking effect on or before the next session."""
    last = next_session(day).isoformat()
    return [n for n in notices if n["effective"] <= last]


def apply(symbols: Iterable[str], notices: Iterable[dict[str, Any]]) -> tuple[set[str], dict[str, dict[str, Any]]]:
    """(`symbols` with `notices` applied in order, {symbol: the notice that last moved it} for each symbol whose
    membership the notices changed against `symbols`)."""
    start = {str(s).strip().upper() for s in symbols}
    out, why = set(start), {}
    for n in notices:
        for s in n.get("excluded", []):
            out.discard(s)
            why[s] = n
        for s in n.get("included", []):
            out.add(s)
            why[s] = n
    return out, {s: why[s] for s in sorted(out ^ start)}


def members(symbols: Iterable[str], day: Any, path: Path | str | None = None) -> set[str]:
    """NSE's list `symbols` as its due notices make it at the close of `day`."""
    return apply(symbols, due(load(path), day))[0]


def change_dates(notices: Iterable[dict[str, Any]]) -> dict[tuple[str, str], str]:
    """{(symbol, "added" or "removed"): the effective date of the latest notice that moves it that way}."""
    out: dict[tuple[str, str], str] = {}
    for n in notices:
        for how, key in (("added", "included"), ("removed", "excluded")):
            for s in n.get(key, []):
                out[(s, how)] = n["effective"]
    return out
