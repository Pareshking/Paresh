"""Refresh data/nse_fo_symbols.json: the stocks NSE currently trades in F&O.

Why it matters: the corporate-actions detector reads a one-day move beyond
+/-35% as a split, bonus or demerger because NSE circuit limits (20% at most)
make it impossible as a price move -- but F&O stocks have no circuit limit.
For them a move that matches no split/bonus ratio is treated as real until
Screener restates the history (src/engine/corporate_actions.needs_confirmation).

Source: NSE's market-lot file, one row per F&O underlying (index rows dropped).
A short or unreadable download leaves the committed list untouched.

    python scripts/sync_fo_symbols.py
"""

from __future__ import annotations

import csv
import io
import json
import sys
import time
from datetime import date
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/ (http_headers), however the script is started
from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402

URL = "https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv"
OUT = Path(__file__).resolve().parents[1] / "data" / "nse_fo_symbols.json"
MIN_SYMBOLS = 100  # NSE lists ~200 stock underlyings; fewer means a bad download
INDEX_SYMBOLS = {"NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "NIFTYNXT50"}
# The file lists the index contracts first and the stocks under this heading. A contract NSE adds is an index by its
# place, not by a name kept here: NIFTYFPI (Nifty FPI 150) was read as a stock in December 2026 (F94).
STOCKS_HEADING = "INDIVIDUAL SECURITIES"


def parse(text: str) -> list[str]:
    """Stock symbols from the market-lot CSV: the rows under the stocks' heading, or, in a file without it, every row
    but the header and the known indices."""
    rows = list(csv.reader(io.StringIO(text)))
    start = next((i + 1 for i, row in enumerate(rows) if row and STOCKS_HEADING in row[0].upper()), 0)
    out = set()
    for row in rows[start:]:
        if len(row) < 2:
            continue
        symbol = row[1].strip().upper()
        if not symbol or symbol == "SYMBOL" or symbol in INDEX_SYMBOLS:
            continue
        out.add(symbol)
    return sorted(out)


def main() -> int:
    symbols: list[str] = []
    for attempt in range(1, 4):  # nsearchives answers intermittently
        try:
            resp = nse_web.archive_get(URL, requests.get, nse_web.has_header(b"SYMBOL"),
                                       headers=NSE_HEADERS, timeout=30)
            resp.raise_for_status()
            symbols = parse(resp.text)
            break
        except requests.RequestException as exc:
            print(f"attempt {attempt}: {type(exc).__name__}")
            time.sleep(5 * attempt)
    else:
        print(f"::warning::F&O list not refreshed; keeping {OUT.name}.")
        return 0
    if len(symbols) < MIN_SYMBOLS:
        print(f"::warning::F&O list has only {len(symbols)} symbols; keeping {OUT.name}.")
        return 0
    OUT.write_text(json.dumps({"as_of": date.today().isoformat(), "source": URL,
                               "symbols": symbols}, indent=1) + "\n", encoding="utf-8")
    print(f"F&O symbols: {len(symbols)} -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
