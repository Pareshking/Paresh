"""One stock a second from GitHub: does Screener serve the whole nightly list at that pace? (S326; owner, 24 Dec 2026: "Let it
run using GitHub", until 15 January, "and after that we will add"; 26 Dec: the site's owner is fine with it "if it works", so both
full tests are on 2 and 3 January.)

Read-only: the nightly sync's own fetch (screener_loader.fetch_universe) over the nightly sync's own lists, in its order, with a
shorter pause. Nothing is stored or published. The first 403 or 429 stops it, and it says how far it got. `--against` compares the
closes with a copy of the published store. Exit 1 only when Screener refuses, or serves fewer than 98 stocks in 100.

    python scripts/screener_pace_trial.py [--stocks 600] [--against screener_prices.parquet]

Run by .github/workflows/screener_pace_trial.yml. Both go when the pace is taken or dropped (docs/TODO.md S326).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import sync_screener as sync  # noqa: E402
from src.core import startup_metrics as metrics  # noqa: E402
from src.core.market_time import ist_now  # noqa: E402
from src.loaders import former_members, screener_loader as sl  # noqa: E402

# With the walk's own random 0-0.8 s and about 0.3 s a request, one stock a second (24 Dec 2026: 1,557 in 27.3 min).
PAUSE_S = 0.34
FIRST_DAY = date(2027, 1, 2)      # nothing is asked before the launch nights of 30 and 31 December are over
LAST_DAY = date(2027, 1, 15)
SERVED = 0.98


def nightly_list() -> list[str]:
    """The stocks the nightly sync walks: the 750, the rest of the Nifty 1000, the extra list, the Ultra Nano band."""
    core = sync._tradable_universe_symbols(pd.read_csv(former_members.INDEX_FILE)["Symbol"].dropna().tolist())
    ranked = sync.gated_universe(core)
    extras = sync.extra_symbols(ranked)
    return ranked + extras + sync.band_symbols(ranked + extras)[0]


def differing(got: pd.DataFrame, store: pd.DataFrame) -> tuple[int, int, list[str]]:
    """(closes both have, those more than 0.05% apart, the stocks they are in)."""
    a, b = sl.closes(got), sl.closes(store)
    days, stocks = a.index.intersection(b.index), a.columns.intersection(b.columns)
    a, b = a.loc[days, stocks], b.loc[days, stocks]
    both = a.notna() & b.notna()
    off = both & ((a / b - 1).abs() > 0.0005)
    return int(both.to_numpy().sum()), int(off.to_numpy().sum()), sorted(off.columns[off.any()])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stocks", type=int, help="only the first N of the list")
    ap.add_argument("--against", type=Path, help="the published store to compare closes with")
    o = ap.parse_args(argv)
    if ist_now().date() < FIRST_DAY:
        print(f"::notice::The trial starts on {FIRST_DAY:%d %b %Y}: Screener was asked for nothing.")
        return 0
    if ist_now().date() > LAST_DAY:
        print(f"::notice::The trial ended on {LAST_DAY:%d %b %Y}: take the pace or drop it, then remove this job (TODO S326).")
        return 0
    stocks = nightly_list()[:o.stocks]
    began = time.monotonic()
    got, _, missing = sl.fetch_universe(stocks, delay_s=PAUSE_S)
    took = time.monotonic() - began
    facts = metrics.snapshot().get("facts", {})
    refused, served = str(facts.get("screener_run_complete")) == "no", 0 if got.empty else got.shape[1] // 2
    lines = [f"Screener at one stock a second: {'REFUSED' if refused else 'not refused'}; {served} of {len(stocks)} stocks in "
             f"{took / 60:.1f} min ({took / max(served, 1):.2f} s a stock); not served {len(missing)} {missing[:20]}"]
    if refused:
        lines.append(f"It stopped us after {facts.get('screener_blocked_after')} stocks.")
    if o.against and o.against.exists() and served:
        shared, off, names = differing(got, pd.read_parquet(o.against))
        lines.append(f"Against the published store: {off} of {shared} closes differ {names[:20]} (a split or bonus since moves a whole stock)")
    text = "\n".join(lines)
    print(text)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text.replace("\n", "\n\n") + "\n")
    if refused or served < SERVED * len(stocks):
        print("::error::Screener did not serve the list at one stock a second. The nightly sync keeps its own pause; nothing was stored.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
