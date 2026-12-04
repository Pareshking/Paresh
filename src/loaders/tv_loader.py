"""
TradingView 119-industry and 20-sector taxonomy loader with automatic auto-reconciliation.
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from src.core.config import TV_CLASSIFICATION_CHANGES_FILE, TV_CLASSIFICATION_FILE
from src.core.logger import logger
from src.loaders.app_pack import resolve as _pack


@st.cache_data(show_spinner=False, ttl=86400)
def load_tv_classification() -> dict[str, dict[str, str]]:
    """
    Loads TradingView industry and sector classification from static CSV.
    Returns: {SYMBOL: {"TV_Sector": str, "TV_Industry": str}}
    """
    if not os.path.exists(TV_CLASSIFICATION_FILE):
        logger.warning("TV classification CSV not found — falling back to NSE industry")
        return {}

    try:
        df = pd.read_csv(_pack(TV_CLASSIFICATION_FILE))
        df["Symbol"] = df["Symbol"].astype(str).str.strip().str.upper()
        df = df.dropna(subset=["TV_Sector", "TV_Industry"]).drop_duplicates("Symbol")
        result: dict[str, dict[str, str]] = df.set_index("Symbol")[
            ["TV_Sector", "TV_Industry"]
        ].to_dict("index")
        logger.debug(
            f"Loaded TV classification: {len(result)} stocks, "
            f"{df['TV_Sector'].nunique()} sectors, {df['TV_Industry'].nunique()} industries"
        )
        return result
    except Exception as e:
        logger.error(f"Failed to load TV classification: {e}")
        return {}


def reconcile_and_update_tv_classification(universe_df: pd.DataFrame) -> None:
    """
    Append each universe stock missing from nse_tv_classification.csv with blank
    TradingView labels, so new additions, IPOs and rebalanced stocks are listed.

    Blank, not NSE's industry (S264 C02-034): NSE's names in the TradingView columns
    mixed two taxonomies on the Sectors page until TradingView was asked, and gave
    former_members.industry_for a vote of an NSE name for itself. The next run of
    scripts/classify_missing.py, which asks about every blank row, fills them; until
    then the app reads the stock as unclassified (load_tv_classification drops it).
    """
    if universe_df is None or universe_df.empty or "Symbol" not in universe_df.columns:
        return

    try:
        existing: set[str] = set()
        if os.path.exists(TV_CLASSIFICATION_FILE):
            df_exist = pd.read_csv(TV_CLASSIFICATION_FILE)
            df_exist["Symbol"] = df_exist["Symbol"].astype(str).str.strip().str.upper()
            existing = set(df_exist["Symbol"].tolist())
        else:
            df_exist = pd.DataFrame(columns=["Symbol", "TV_Sector", "TV_Industry"])

        new_rows: list[dict[str, str]] = []
        for _, row in universe_df.iterrows():
            sym = str(row["Symbol"]).strip().upper()
            if sym not in existing and len(sym) >= 2 and sym != "NAN":
                new_rows.append({"Symbol": sym, "TV_Sector": "", "TV_Industry": ""})
                existing.add(sym)

        if new_rows:
            os.makedirs(os.path.dirname(TV_CLASSIFICATION_FILE), exist_ok=True)
            updated_df = pd.concat(
                [df_exist, pd.DataFrame(new_rows)], ignore_index=True
            )
            updated_df.drop_duplicates("Symbol", inplace=True)
            updated_df.to_csv(TV_CLASSIFICATION_FILE, index=False)
            logger.info(
                f"[RECONCILE] Added {len(new_rows)} new stocks to TV classification on disk, "
                "unclassified until scripts/classify_missing.py asks TradingView"
            )
    except Exception as e:
        logger.warning(f"Could not reconcile TV classification: {e}")


# ── Label changes, with their dates (S264 C10-047) ─────────────────────────────────────────────────
# The weekly refresh and the nightly fill rewrite labels in place, and the backtest's industry cap
# reads them (former_members.industry_for), so a relabel used to change every replayed month with no
# record of when. Each change is now appended here; the replays read the labels in force at each
# month's signal (labels_as_of), as an index provider keeps a point-in-time classification.
CHANGE_COLUMNS = ["date", "Symbol", "old_sector", "old_industry", "new_sector", "new_industry"]


def _text(value) -> str:
    return "" if value is None or pd.isna(value) else str(value).strip()


def record_changes(changes, on: str, path: str = TV_CLASSIFICATION_CHANGES_FILE) -> int:
    """Append each (symbol, (old sector, old industry), (new sector, new industry)) dated `on` (ISO).

    A blank old label is a stock first classified that day. Returns the rows written."""
    rows = [{"date": str(on), "Symbol": str(sym), "old_sector": _text(old[0]), "old_industry": _text(old[1]),
             "new_sector": _text(new[0]), "new_industry": _text(new[1])}
            for sym, old, new in changes if (_text(old[0]), _text(old[1])) != (_text(new[0]), _text(new[1]))]
    if not rows:
        return 0
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    pd.DataFrame(rows, columns=CHANGE_COLUMNS).to_csv(path, mode="a", header=not os.path.exists(path), index=False)
    return len(rows)


def read_changes(path: str = TV_CLASSIFICATION_CHANGES_FILE) -> pd.DataFrame:
    """The recorded changes, in the order they were made; none (an empty frame) before the first."""
    if not os.path.exists(path):
        return pd.DataFrame(columns=CHANGE_COLUMNS)
    return pd.read_csv(path, dtype=str, keep_default_na=False).reindex(columns=CHANGE_COLUMNS, fill_value="")


def labels_as_of(classification: pd.DataFrame, changes: pd.DataFrame, day) -> pd.DataFrame:
    """The classification file as it stood at the end of `day`.

    A row that a change dated after `day` touched is put back to the labels before the earliest such
    change; a change dated `day` is in force on it. With no change recorded, the file as it is."""
    if changes is None or changes.empty:
        return classification
    later = changes[pd.to_datetime(changes["date"]) > pd.Timestamp(day)]
    if later.empty:
        return classification
    # The file's own order breaks a tie within a day (the nightly fill runs before the weekly refresh).
    first = later.sort_values("date", kind="stable").drop_duplicates("Symbol", keep="first").set_index("Symbol")
    out = classification.copy()
    sym = out["Symbol"].astype(str)
    hit = sym.isin(first.index)
    out["TV_Sector"] = out["TV_Sector"].astype(object)
    out["TV_Industry"] = out["TV_Industry"].astype(object)
    out.loc[hit, "TV_Sector"] = sym[hit].map(first["old_sector"]).to_numpy()
    out.loc[hit, "TV_Industry"] = sym[hit].map(first["old_industry"]).to_numpy()
    return out
