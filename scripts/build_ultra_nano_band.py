"""The Ultra Nano Cap price band (S198 (c)): every main-board stock of ₹800 Cr or more outside the Nifty 1000.

Runs every night in the daily sync, after nse_collect.py has put the night's market caps in R2
(nse/market_caps). It writes

  data/indices/ind_ultra_nano_band.csv   Symbol, Series, MarketCapCr, State, AsOf

and scripts/sync_screener.py reads it: the stocks not already collected for the 750, the Nifty 1000 or the
> ₹2,000 Cr list get their Screener prices in the store the app loads (S198 (e) D1), so a stock that joins Ultra Nano
Cap at the January 2027 switch has its history where the ranking reads, and a stock Screener cannot serve is named
weeks before the 30 Dec signal. Nothing ranks off them before the switch.

The rule is src/engine/ultra_nano.py's (owner, 22 Nov 2026, "Tracked only"): eligible from ₹1,000 Cr, a former
eligible stock tracked down to ₹500 Cr, prices from ₹800 Cr. The caps are the newest session in R2, not the
month-end's: this list says what to collect, not who is a member, so it follows the market every night.

A band more than build_extra_universe.NANOCAP_SHRINK_LIMIT shorter than the committed one is refused, as a partial
market-cap file would give a short band; the committed band stays.

    python scripts/build_ultra_nano_band.py
"""

from __future__ import annotations

import os
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.config import CRORE  # noqa: E402
from src.core.tickers import is_tradeable_symbol  # noqa: E402
from src.engine import extra_universe as xu  # noqa: E402
from src.engine import ultra_nano as un  # noqa: E402

BAND_PATH = ROOT / "data" / "indices" / "ind_ultra_nano_band.csv"
NIFTY_1000 = ROOT / "data" / "indices" / "ind_nifty1000_list.csv"
COLUMNS = ["Symbol", "Series", "MarketCapCr", "State", "AsOf"]


def _symbols(path: Path) -> set[str]:
    frame = pd.read_csv(path)
    frame.columns = [str(c).strip() for c in frame.columns]
    syms = frame["Symbol"].dropna().astype(str).str.strip().str.upper()
    return {s for s in syms if is_tradeable_symbol(s)}


def previous_states(path: Path = BAND_PATH) -> dict[str, str]:
    """The committed band's states, so a stock that was eligible stays tracked down to ₹500 Cr."""
    if not path.exists():
        return {}
    frame = pd.read_csv(path)
    return dict(zip(frame["Symbol"].astype(str), frame["State"].astype(str)))


def build_band(market_caps: pd.DataFrame, nifty_1000: set[str], previous: dict[str, str],
               as_of: date) -> pd.DataFrame:
    """The band as written: largest first. `market_caps` is NSE's file for one session (nse/market_caps)."""
    caps = un.screened_caps(market_caps, floor_cr=un.TRACK_FLOOR_CR)
    states = un.classify(caps, nifty_1000, previous)
    if not states:
        return pd.DataFrame(columns=COLUMNS)
    # The series the list's own screen kept (EQ before BE), not a second rule.
    listed = xu.members(market_caps, set(), floor=un.TRACK_FLOOR_CR * CRORE, permitted=un.PERMITTED)
    series = dict(zip(listed["Symbol"].astype(str), listed["Series"].astype(str)))
    syms = sorted(states, key=lambda s: -caps[s])
    return pd.DataFrame({
        "Symbol": syms,
        "Series": [series[s] for s in syms],
        "MarketCapCr": [round(float(caps[s]), 2) for s in syms],
        "State": [states[s] for s in syms],
        "AsOf": as_of.isoformat(),
    }, columns=COLUMNS)


def shrink_refusal(new_count: int, old_count: int, limit: float) -> str | None:
    if old_count and new_count < old_count * (1 - limit):
        return (f"::error::ULTRA NANO BAND the newest market caps gave {new_count} stocks against {old_count} in the "
                f"committed band, more than {limit:.0%} fewer (a partial market-cap file?); keeping the committed band.")
    return None


def main() -> int:
    from scripts.build_extra_universe import NANOCAP_SHRINK_LIMIT, _replace
    from scripts.nse_collect import DATASETS, present_dates
    from src.core.market_time import ist_today
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    if not NIFTY_1000.exists():
        print(f"::warning::ULTRA NANO BAND no Nifty 1000 list at {NIFTY_1000}; nothing built")
        return 0
    archive = R2Archive(R2Config.from_env())
    dataset = DATASETS["market_caps"][0]
    today = ist_today()
    days = sorted(d for d in present_dates(archive, dataset) if d <= today)
    if not days:
        print("ULTRA NANO BAND no market caps in R2; nothing built")
        return 0
    day = days[-1]
    previous = previous_states()
    reader = R2DatasetReader(archive)
    caps = reader.read_parquet(reader.resolve_current(dataset, as_of=day.isoformat()))
    # NSE's file as its due notices make it (S309 L0): the band read MPIMANIPAL as eligible for weeks after NSE's
    # 3 Dec notice put it in the Nifty 1000, because NSE's file had not caught up.
    from src.engine import index_notices
    band = build_band(caps, index_notices.members(_symbols(NIFTY_1000), day), previous, day)
    refusal = shrink_refusal(len(band), len(previous), NANOCAP_SHRINK_LIMIT)
    if band.empty or refusal:
        print(refusal or f"::error::ULTRA NANO BAND the market caps for {day} gave an empty band; keeping the "
                         "committed one")
        return 1
    BAND_PATH.parent.mkdir(parents=True, exist_ok=True)
    _replace(lambda tmp: band.to_csv(tmp, index=False), BAND_PATH)
    counts = band["State"].value_counts().to_dict()
    joined, left = sorted(set(band["Symbol"]) - set(previous)), sorted(set(previous) - set(band["Symbol"]))
    print(f"ULTRA NANO BAND built from {day} market caps: {len(band)} stocks outside the Nifty 1000 "
          f"({counts.get(un.ELIGIBLE, 0)} from ₹1,000 Cr, {counts.get(un.TRACKED, 0)} tracked, "
          f"{counts.get(un.PRICED, 0)} at ₹800-1,000 Cr); joined {len(joined)}, left {len(left)}"
          + (f": +{', '.join(joined[:20])} -{', '.join(left[:20])}" if previous and (joined or left) else ""))
    return 0


if __name__ == "__main__":
    os.environ.setdefault("PYTHONPATH", str(ROOT))
    sys.exit(main())
