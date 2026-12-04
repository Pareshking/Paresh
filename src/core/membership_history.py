"""Point-in-time membership history for the canonical NSE index snapshots.

The history is derived from the actual constituent CSVs written by the index
sync. It intentionally excludes NSE's DUMMY* placeholders, so membership
history and the tradable universe share one symbol-eligibility rule.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from src.core.tickers import is_tradeable_symbol

HISTORY_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "data",
    "membership_history.json",
)
SCHEMA_VERSION = 2
INDIA = ZoneInfo("Asia/Kolkata")


def india_today() -> str:
    return datetime.now(INDIA).date().isoformat()


def _clean(symbols) -> list[str]:
    return sorted({
        str(symbol).strip().upper()
        for symbol in symbols
        if is_tradeable_symbol(symbol)
    })


def load_history() -> dict:
    if not os.path.exists(HISTORY_FILE):
        return {"schema_version": SCHEMA_VERSION, "indices": {}}
    with open(HISTORY_FILE, encoding="utf-8") as fh:
        raw = json.load(fh)

    # Migrate the old single-index shape without losing its existing history.
    if "index" in raw and "indices" not in raw:
        name = str(raw["index"]).strip()
        return {
            "schema_version": SCHEMA_VERSION,
            "indices": {name: {
                "baseline": {
                    "date": raw.get("baseline", {}).get("date"),
                    "symbols": _clean(raw.get("baseline", {}).get("symbols", [])),
                },
                "changes": raw.get("changes", []),
            }},
        }

    raw["schema_version"] = SCHEMA_VERSION
    raw.setdefault("indices", {})
    return raw


def save_history(history: dict) -> None:
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    tmp = HISTORY_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(history, fh, indent=2, sort_keys=False)
        fh.write("\n")
    os.replace(tmp, HISTORY_FILE)

