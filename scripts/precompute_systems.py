"""Precompute every other system's ranking, as sync_data does for the 750.

Owner, 2026-09-27: "nightly precompute for all systems". Each table is ranked
by the same function as the 750's (sync_data._precompute_rankings), from the
frame the app would build for that system, and stamped with the same
contract -- so production uses it only when every input matches, and computes
the ranking itself otherwise, exactly as it does without this file.

The frame, as the app builds it (app.load_all_data):
  universe  extra_universe_loader.system_universe over the 750's index list
            and the system's own list (added_list); the Nifty 500 is the 750's own rows (S446)
  prices    price_source.ranking_frames: Screener's store (it holds both the
            750 and the Nano Cap list), NSE for what it lacks; no Yahoo
  caps      the 750's cached market caps, the Nano Cap list's for the rest

Runs after scripts/sync_data.py in the daily sync; writes
data_cache/rankings_<system>.parquet for the publish steps.
A failure costs a slower first load in the app, and fails the daily sync at
its last step (S85), after everything else is published.
"""

from __future__ import annotations

import argparse
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.sync_data import _precompute_rankings, record_precompute_failure  # noqa: E402
from src.engine.extra_universe import SYSTEM_500, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NANO  # noqa: E402
from src.loaders import extra_universe_loader as xl  # noqa: E402
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402
from src.loaders.mcap_loader import fetch_market_caps  # noqa: E402
from src.loaders.ranking_store import asset_name  # noqa: E402

DEFAULT_INDICES = ["NIFTY TOTAL MARKET"]
# The Nifty 500 last: a failure of the newest system comes after the others are written (S446).
NIGHTLY = (SYSTEM_NANO, SYSTEM_COMBINED, SYSTEM_1000, SYSTEM_500)


def run(system: str) -> None:
    # The 750 has priority even for Nano: effective_nano() removes current 750 members, and from the January 2027
    # list (Ultra Nano Cap, S198 (e)) outside_nifty_1000() the current Nifty 1000's.
    base = fetch_indices_data(DEFAULT_INDICES)
    idx_info = xl.system_universe(system, base, xl.added_list(system))
    if idx_info.empty:
        # A failure, not a skip (S264 C11-032): a return left the table the cache step restored to be published
        # as today's (the S85 pattern). main() notes it and drops that table.
        raise RuntimeError("empty universe")
    symbols = idx_info["Symbol"].unique().tolist()
    core, extra = xl.split_symbols(system, idx_info)

    caps = fetch_market_caps(core, force_refresh=False) if core else pd.Series(dtype=float)
    # NSE's daily file first, the month-end list only for a stock it lacks (S236), as app.py does.
    mcaps = pd.concat([caps, xl.system_market_caps(extra)]) if extra else caps
    print(f"[{system}] {len(symbols)} symbols ({len(core)} by NSE's market caps, {len(extra)} by NSE's daily file or the ₹2,000 Cr list)")
    _precompute_rankings(symbols, idx_info, mcaps, out_name=asset_name(system))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--system", action="append", choices=NIGHTLY)
    args = ap.parse_args()
    for system in args.system or NIGHTLY:
        try:
            run(system)
        except Exception as exc:
            print(f"[{system}] precompute skipped: {type(exc).__name__}: {exc}")
            record_precompute_failure(system, exc, asset_name(system))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
