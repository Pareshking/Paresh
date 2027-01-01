"""An NSE constituent file (its text) with NSE's due notices applied (S309 L0, S330).

One place for the two that read NSE's file as served: the nightly history step (scripts/update_membership_history.py) and
the app, when its committed copy is over a day old and it downloads the list itself (indices_loader, a weekend).
Which notices are due, and for whom: src/engine/index_notices.py.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any

import pandas as pd

from src.core.config import INDICES_LOCAL
from src.engine import index_notices

ROOT = Path(__file__).resolve().parents[2]
TOTAL_MARKET_FILE = INDICES_LOCAL["NIFTY TOTAL MARKET"]
EQUITY_LIST = ROOT / "data" / "reference" / "nse" / "equity_l.csv"          # scripts/sync_nse_reference.py
CLASSIFICATION = ROOT / "data" / "reference" / "nse_classification.csv"     # scripts/nse_classification.py


def _frame(path) -> pd.DataFrame:
    try:
        f = pd.read_csv(path, dtype=str).fillna("")
    except (OSError, ValueError):
        return pd.DataFrame()
    f.columns = [str(c).strip() for c in f.columns]
    return f


def list_row(symbol: str, columns: list[str], lists: tuple = (TOTAL_MARKET_FILE,), equity=EQUITY_LIST,
             classification=CLASSIFICATION) -> dict[str, str]:
    """A row of an NSE list file for `symbol`, a stock a notice adds and NSE's file lacks: its row in the first of the
    list files in `lists` that has it (the same columns), else its name, series and ISIN from NSE's equity list and its
    sector (the lists' "Industry": INDIAGLYCO's is "Fast Moving Consumer Goods" in both) from the classification file. A
    field no source holds is left empty, which the readers take as unclassified."""
    for path in lists:
        f = _frame(path)
        if "Symbol" in f.columns and symbol in set(f["Symbol"].str.strip().str.upper()):
            row = f[f["Symbol"].str.strip().str.upper() == symbol].iloc[0]
            return {c: str(row.get(c, "")).strip() for c in columns}
    out = {c: "" for c in columns}
    out["Symbol"] = symbol
    eq = _frame(equity)
    if "SYMBOL" in eq.columns:
        hit = eq[eq["SYMBOL"].str.strip().str.upper() == symbol]
        if not hit.empty:
            out.update({"Company Name": hit.iloc[0].get("NAME OF COMPANY", "").strip(),
                        "Series": hit.iloc[0].get("SERIES", "").strip(),
                        "ISIN Code": hit.iloc[0].get("ISIN NUMBER", "").strip()})
    cl = _frame(classification)
    if "Symbol" in cl.columns:
        hit = cl[cl["Symbol"].str.strip().str.upper() == symbol]
        if not hit.empty:
            out["Industry"] = hit.iloc[0].get("Sector", "").strip()
    return {c: out.get(c, "") for c in columns}


def with_notices(raw: str, notices: list[dict[str, Any]], row=list_row
                 ) -> tuple[str, dict[str, dict[str, Any]], set[str]]:
    """(NSE's file `raw` with `notices` applied, {symbol: the notice that moved it}, the symbols taken out). NSE's own
    rows and line ends are kept as served; `row(symbol, columns)` gives a stock the file lacks."""
    lines = raw.splitlines(keepends=True)
    if not lines or not notices:
        return raw, {}, set()
    header = next(csv.reader([lines[0]]))
    columns = [c.strip() for c in header]
    if "Symbol" not in columns:
        return raw, {}, set()
    at = columns.index("Symbol")

    def symbol(line):
        cells = next(csv.reader([line]), [])
        return cells[at].strip().upper() if len(cells) > at else ""
    listed = {symbol(line) for line in lines[1:] if line.strip()}
    _now, changed = index_notices.follow(listed, notices)
    if not changed:
        return raw, {}, set()
    gone = {s for s in changed if s in listed}
    kept = [lines[0]] + [line for line in lines[1:] if line.strip() and symbol(line) not in gone]
    end = "\r\n" if lines[0].endswith("\r\n") else "\n"
    if not kept[-1].endswith(("\n", "\r")):
        kept[-1] += end
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator=end)
    for s in sorted(set(changed) - gone):
        cells = row(s, columns)
        writer.writerow([cells[c] for c in columns])
    return "".join(kept) + buf.getvalue(), changed, gone


def total_market_text(raw: str, day) -> str:
    """NSE's Total Market file `raw`, downloaded by a reader, as its notices make it at the close of `day`. A stock it
    lacks takes its row from the other lists on disk. NSE's file as it is when the ledger or the change list fails."""
    from src.core.config import RECORDED_INDICES_LOCAL
    from src.core.logger import logger

    try:
        notices = index_notices.due(index_notices.load(index_notices.TOTAL_MARKET_LEDGER), day)
        lists = tuple(RECORDED_INDICES_LOCAL.values())
        text, changed, gone = with_notices(raw, notices, lambda s, c: list_row(s, c, lists))
    except Exception as exc:  # noqa: BLE001 - a page never fails for a notice: it reads NSE's file, as it did before
        logger.warning("NSE's Total Market notices were not applied (%s): %s", type(exc).__name__, exc)
        return raw
    if changed:
        logger.info("NIFTY TOTAL MARKET: NSE's notices put in %s and take out %s, which its file does not carry yet",
                    sorted(set(changed) - gone), sorted(gone))
    return text
