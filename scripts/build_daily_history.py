"""Build the Sectors and Market pages' daily history for the R2 publish (S304 B).

Owner, 13 Dec 2026: "Build it in the nightly job and publish it". Run by nse_long_prices.yml straight
after it publishes the long NSE file, never by the daily sync: the fill reads that file, and the nightly
long build adds the new session after the daily sync has run, so a copy built inside the daily sync
would carry the night before's long file and the app, which reads the new one, would never use it.

The frame is the 750's ranking frame, built by scripts/sync_data.ranking_source (the precompute's own
code) from the committed member list, as the app builds it. src/loaders/daily_history_store.py holds the
contract that lets the app read this copy instead of filling the frame itself.

Never fails the job: without the file the app builds the history itself, as before. A failure is a
GitHub warning, and the live metric daily_history_published reads miss_none.

Usage: python scripts/build_daily_history.py --out data_cache/daily_history.parquet
"""
from __future__ import annotations

import argparse
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def symbols_750() -> list[str]:
    """The 750 as the app ranks it: the committed NIFTY TOTAL MARKET list."""
    from src.loaders.indices_loader import fetch_indices_data

    universe = fetch_indices_data(["NIFTY TOTAL MARKET"])
    if universe.empty:
        raise RuntimeError("the NIFTY TOTAL MARKET list is empty")
    return universe["Symbol"].unique().tolist()


def build(out: str) -> dict[str, str] | None:
    """Write the daily history to `out`; its contract, or None (and no file) when nothing was built."""
    from scripts.sync_data import ranking_source
    from src.loaders import daily_history_store

    if os.path.exists(out):
        os.remove(out)          # never publish an earlier night's copy as tonight's (S85)
    try:
        _src, frames, _applied = ranking_source(symbols_750())
        terms = daily_history_store.build(frames["adj_close"], out)
    except Exception as exc:  # noqa: BLE001  the app builds it instead
        if os.path.exists(out):
            os.remove(out)
        print(f"::warning::Daily history not built: {type(exc).__name__}: {exc}")
        return None
    if terms is None:
        print("::warning::Daily history not built: the long NSE file could not be read or added nothing.")
        return None
    print(f"Daily history built: {os.path.getsize(out) / 1024**2:.2f} MB -> {out} "
          f"(frame {terms['frame_fingerprint']}, long {terms['long_fingerprint']}, as of {terms['as_of']})")
    return terms


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=os.path.join("data_cache", "daily_history.parquet"))
    build(parser.parse_args(argv).out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
