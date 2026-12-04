"""Nifty Total Market's daily close, for the pages and the breadth builder.

It lived in a page view (src/ui/views/market_questions_view.py), so scripts/build_breadth_history.py, a data
builder, imported a Streamlit view to read it (S264 C10-024). The view and the Sectors page still import it from
there, by the same name.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.loaders.app_pack import resolve as _pack

TOTAL_MARKET_CSV = Path(__file__).resolve().parents[2] / "data" / "nse_total_market.csv"


def total_market() -> pd.Series:
    """Nifty Total Market's daily close: NSE's archive (data/nse_total_market.csv, from its first session) joined
    with data/benchmark_indices.csv for the latest sessions."""
    from src.loaders import benchmark_indices as bi
    f = Path(_pack(TOTAL_MARKET_CSV))   # the pack's copy when it has one, as it is read
    nse = pd.Series(dtype=float)
    if f.exists():
        t = pd.read_csv(f, parse_dates=["date"])
        nse = pd.Series(pd.to_numeric(t["close"], errors="coerce").values, index=t["date"]).dropna()
    ours = bi.series(bi.TOTAL_MARKET).dropna()
    # The archive's close wins where it has one; every other session comes from the index file, not only those
    # after the archive ends: the archive lacks NSE's seven weekend sessions (Muhurat and Budget days, 12 Nov 2023
    # to 8 Nov 2026), which the index file holds from NSE's own files (S154, found 24 Nov 2026).
    return nse.combine_first(ours).sort_index()
