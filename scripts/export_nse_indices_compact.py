#!/usr/bin/env python3
"""Write the app's copy of the NSE indices store (S168/S170).

    python scripts/export_nse_indices_compact.py --store nse_indices.parquet
        # the nightly run: sessions after data/nse_indices_history.parquet's last
        # day go to data/nse_indices_recent.csv
    python scripts/export_nse_indices_compact.py --store nse_indices.parquet --freeze
        # roll everything into the history file (once a year, or after a backfill)

Stock indices only (data/reference/nse_index_groups.csv), from each index's launch,
with close, P/E, P/B, dividend yield and the derived flag. Prints
`NSE_INDICES_COMPACT history=... recent=... last=...`, and a warning naming the rows
dated within the frozen history that the store holds new or changed (they wait for a
freeze).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.loaders import nse_indices as ni  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--store", type=Path, required=True)
    ap.add_argument("--freeze", action="store_true")
    args = ap.parse_args()
    store = pd.read_parquet(args.store)
    # Rows for days the frozen history already covers (a derived day listed later, a corrected
    # value) are not carried by a nightly run; they are named so a freeze is run (S264 C02-026).
    # Measured before writing: a freeze leaves none.
    stale = pd.DataFrame() if args.freeze else ni.unfrozen_changes(store)
    h, r = ni.write_compact(store, freeze=args.freeze)
    print(f"NSE_INDICES_COMPACT history={h} recent={r} last={store['date'].max():%Y-%m-%d}")
    if len(stale):
        first = ", ".join(f"{d:%Y-%m-%d} {k} ({w})" for d, k, w in stale.head(5).itertuples(index=False))
        print(f"::warning::{len(stale)} row(s) dated within the frozen history are new or changed in the store "
              f"and do not reach the app's copy until a --freeze run: {first}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
