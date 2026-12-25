#!/usr/bin/env python3
"""Write the app's copy of the NSE indices store (S168/S170).

    python scripts/export_nse_indices_compact.py --store nse_indices.parquet
        # the nightly run: sessions after data/nse_indices_history.parquet's last
        # day go to data/nse_indices_recent.csv
    python scripts/export_nse_indices_compact.py --store nse_indices.parquet --freeze
        # roll everything into the history file (once a year, or after a backfill)

Stock indices only (data/reference/nse_index_groups.csv), from each index's launch,
with close, P/E, P/B, dividend yield and the derived flag. Prints
`NSE_INDICES_COMPACT history=... recent=... last=...`.

A row dated within the frozen history that the store holds new or changed (by a paisa
or more) is refused (owner, S264 C02-026): the frozen row stays, the new one is not
written, an ::error:: line names index, date, old and new value, and the exit code is 3.
Everything else is written first, so the workflow commits it and fails the run after.
A row the history holds that the store's copy no longer has is a warning.

An intended correction goes in by a freeze, after reading the lines above, on a
machine with the R2 secrets, then committing the two data/nse_indices_* files:

    python scripts/collect_nse_indices.py --store nse_indices.parquet --fetch --from-r2
    python scripts/export_nse_indices_compact.py --store nse_indices.parquet --freeze

A freeze takes every difference the store holds, not only the one intended.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

REFUSED = 3   # exit code: everything else was written, a change inside the frozen history was not
SHOWN = 20    # refused rows named one a line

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
    # value) are not written by a nightly run (S264 C02-026). Measured before writing: a freeze leaves none.
    stale = pd.DataFrame() if args.freeze else ni.unfrozen_changes(store, values=True)
    h, r = ni.write_compact(store, freeze=args.freeze)
    print(f"NSE_INDICES_COMPACT history={h} recent={r} last={store['date'].max():%Y-%m-%d}")
    if not len(stale):
        return 0
    gone = stale[stale["what"] == "removed"]
    if len(gone):
        first = ", ".join(f"{x.date:%Y-%m-%d} {x.key}" for x in gone.head(5).itertuples())
        print(f"::warning::{len(gone)} row(s) of the frozen history are no longer in the store's copy and stay "
              f"until a --freeze run: {first}")
    refused = stale[stale["what"] != "removed"]
    if refused.empty:
        return 0
    for x in refused.head(SHOWN).itertuples():
        print(f"::error::Refused, {x.what} row inside the frozen index history: {x.key} {x.date:%Y-%m-%d}: {x.detail}")
    print(f"::error::{len(refused)} row(s) refused; the frozen rows are kept and everything else was written. "
          "If the change is intended: export_nse_indices_compact.py --freeze (see its docstring).")
    return REFUSED

if __name__ == "__main__":
    raise SystemExit(main())
