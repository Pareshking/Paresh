"""Build the extra universe list (src/engine/extra_universe.py) from NSE's market caps.

Runs every night in the daily sync; does nothing unless a new month-end
session has arrived in R2. When one has, it writes

  data/indices/ind_nanocap_list.csv   the current list, NSE index-file columns
  data/nanocap_membership.json        every month's list, point in time

and prints who joined and who left. The market caps are NSE's own file for
that session, read from R2 (nse/market_caps, written by nse_collect.py).

    python scripts/build_extra_universe.py            # only if due
    python scripts/build_extra_universe.py --force    # rebuild the current month

A list more than NANOCAP_SHRINK_LIMIT shorter than the month before is refused (S264 C10-026): a partial
market-cap file for the month-end session gave a short list, recorded point in time. --allow-shrink writes it
once a person has checked the fall is real.

From the January 2027 book (S198 (e), owner 22 Nov 2026) the list is Ultra Nano Cap's: every main-board stock of
₹1,000 Cr or more outside the Nifty 1000 (src/engine/ultra_nano.py). Its month entry says so ("rule":
"ultra_nano") and names the tracked stocks, former members at ₹500-1,000 Cr that are recorded but not ranked or
bought. The lists to December 2026 stay the ₹2,000 Cr list outside the 750, so the frozen months replay as struck.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd

from scripts.nse_collect import DATASETS, present_dates
from src.core.config import CRORE
from src.core.market_time import ist_today
from src.core.tickers import is_tradeable_symbol
from src.engine import extra_universe as xu
from src.engine import index_notices
from src.engine import ultra_nano as un

ROOT = Path(__file__).resolve().parents[1]
LIST_PATH = ROOT / "data" / "indices" / "ind_nanocap_list.csv"
HISTORY_PATH = ROOT / "data" / "nanocap_membership.json"
TOTAL_MARKET = ROOT / "data" / "indices" / "ind_niftytotalmarket_list.csv"
NIFTY_1000 = ROOT / "data" / "indices" / "ind_nifty1000_list.csv"   # the daily sync's download (S175)
BAND = ROOT / "data" / "indices" / "ind_ultra_nano_band.csv"         # scripts/build_ultra_nano_band.py, nightly
TV_FILE = ROOT / "data" / "nse_tv_classification.csv"
EQUITY_LIST = ROOT / "data" / "reference" / "nse" / "equity_l.csv"   # scripts/sync_nse_reference.py
# Decided by rule, owner to confirm (S264 C10-026): the most a month's list may fall against the month before.
# The repository's feed rule (scripts/sync_nse_reference.SHRINK_LIMIT, 10%) is too tight here: the list is
# every stock above a fixed market-cap floor, so it moves with the market, and a month like March 2020 (the
# Nifty 500 down 24%, data/benchmarks.csv) can take a real 10-20% off it. On file the largest fall is 4%
# (429 to 411, Sep to Oct 2026).
NANOCAP_SHRINK_LIMIT = 0.20
# Decided by rule, owner to confirm (S198 (e)): the fewest names the Nifty 1000 file may hold before an Ultra Nano
# list is built on it. A short file would put the missing Nifty 1000 stocks on the Ultra Nano list; the 10% is the
# repository's feed rule (scripts/sync_nse_reference.SHRINK_LIMIT).
NIFTY_1000_MIN = int(un.NIFTY_1000_SIZE * 0.90)
ULTRA_NANO = "ultra_nano"


def _symbols(path: Path) -> set[str]:
    frame = pd.read_csv(path)
    frame.columns = [c.strip() for c in frame.columns]
    syms = frame["Symbol"].astype(str).str.strip().str.upper()
    return {s for s in syms if is_tradeable_symbol(s)}


def _total_market(day=None) -> set[str]:
    """NSE's Total Market file, with the notices due at the close of `day` applied when one is given (S330), for the
    reason `_nifty_1000` gives: a stock NSE puts in the Total Market alone (DHOOTTRANS, 31 Dec 2026) is not Ultra Nano's."""
    listed = _symbols(TOTAL_MARKET)
    if day is None:
        return listed
    return {s for s in index_notices.members(listed, day, index_notices.TOTAL_MARKET_LEDGER) if is_tradeable_symbol(s)}


def _nifty_1000(day=None) -> set[str]:
    """NSE's Nifty 1000 file, with the notices due at the close of `day` applied when one is given (S309 L0).

    This step runs before the night's index download, so the file is last night's; on the signal session the
    notices due for the book it signals (11 Dec 2026's, effective 31 Dec: MILKYMIST in, INDIAGLYCO out) are applied
    here rather than waiting for tonight's history step to write them into the file."""
    if not NIFTY_1000.exists():
        return set()
    listed = _symbols(NIFTY_1000)
    return listed if day is None else {s for s in index_notices.members(listed, day) if is_tradeable_symbol(s)}


def band_eligible(path: Path | None = None) -> int:
    """How many stocks the committed nightly band holds at ₹1,000 Cr and more (0 without it).

    The first Ultra Nano Cap list is checked against this count, not December's ₹2,000 Cr list: that list follows
    another rule, and on 4 Dec 2026 it held 426 stocks against the band's 466, so a partial market-cap file would
    pass the shrink check by 9 points more (decided by rule, owner to confirm, S198 (e))."""
    path = BAND if path is None else path
    try:
        return int((pd.read_csv(path)["State"].astype(str) == un.ELIGIBLE).sum())
    except (OSError, KeyError, ValueError):
        return 0


def ultra_nano_rule(day) -> bool:
    """Whether the list built on `day` is Ultra Nano Cap's: the book it signals is January 2027's or later."""
    return pd.Timestamp(xu.effective_from(day)) >= un.SWITCH_BOOK


def previous_states(previous: list[dict]) -> dict[str, str]:
    """The last list's members as `ultra_nano` states, for the tracked band.

    An Ultra Nano month gives its eligible and tracked stocks. December 2026's ₹2,000 Cr list counts as eligible
    members, so a stock on it at ₹500-1,000 Cr on 30 Dec is tracked (decided by rule, owner to confirm, S198 (e)
    D5; display only: a tracked stock is not ranked, and a tracked holding is sold at the rebalance either way).
    """
    if not previous:
        return {}
    last = previous[-1]
    states = {s: un.ELIGIBLE for s in last.get("symbols") or []}
    states.update({s: un.TRACKED for s in last.get("tracked") or []})
    return states


def ultra_nano_list(caps: pd.DataFrame, outside: set[str], previous: dict[str, str],
                    classification: dict[str, dict[str, str]]) -> tuple[pd.DataFrame, list[str]]:
    """(the eligible stocks in the list's columns, largest first; the tracked stocks, largest first).

    `outside` is the Nifty 1000 with the 750: NSE builds the Nifty 1000 as the Total Market plus the next 250, so a
    Total Market stock its file does not list yet (HEGRAPHITE, 27 Nov 2026) is still in the 750's system.
    """
    exact = un.screened_caps(caps, floor_cr=un.TRACK_FLOOR_CR)
    states = un.classify(exact, outside, previous)
    listed = xu.members(caps, outside, classification, floor=un.BUY_FLOOR_CR * CRORE, permitted=un.PERMITTED)
    listed = listed[listed["Symbol"].map(states.get) == un.ELIGIBLE].reset_index(drop=True)
    tracked = sorted((s for s, v in states.items() if v == un.TRACKED), key=lambda s: -exact[s])
    return listed, tracked


def _classification() -> dict[str, dict[str, str]]:
    if not TV_FILE.exists():
        return {}
    frame = pd.read_csv(TV_FILE)
    frame["Symbol"] = frame["Symbol"].astype(str).str.strip().str.upper()
    return frame.drop_duplicates("Symbol").set_index("Symbol")[
        ["TV_Sector", "TV_Industry"]].to_dict("index")


def _replace(write, path: Path) -> None:
    """`write(tmp)` beside `path`, then put it in place: an interrupted run leaves the old file whole."""
    tmp = path.with_name(path.name + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def build(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--allow-shrink", action="store_true",
                    help=f"write a list more than {NANOCAP_SHRINK_LIMIT * 100:.0f}%% shorter than last month's")
    args = ap.parse_args(argv)

    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    archive = R2Archive(R2Config.from_env())
    dataset = DATASETS["market_caps"][0]
    day = xu.membership_day(present_dates(archive, dataset), ist_today())
    if day is None:
        print("NANOCAP no month-end market caps in R2 yet; nothing built")
        return 0

    history = json.loads(HISTORY_PATH.read_text()) if HISTORY_PATH.exists() else {
        "schema_version": 1, "name": xu.NAME, "floor_cr": xu.FLOOR_RUPEES / CRORE, "months": {}}
    months = history["months"]
    if day.isoformat() in months and LIST_PATH.exists() and not args.force:
        print(f"NANOCAP up to date: list from {day}, "
              f"in use since {months[day.isoformat()]['effective_from']}")
        return 0

    previous = [v for k, v in sorted(months.items()) if k < day.isoformat()]
    ultra = ultra_nano_rule(day)
    if ultra:
        n1000 = _nifty_1000(day)
        if len(n1000) < NIFTY_1000_MIN:
            print(f"::error::NANOCAP the Nifty 1000 file holds {len(n1000)} stocks, under {NIFTY_1000_MIN}; the "
                  f"Ultra Nano Cap list for {day} is not built on it, and the old list is kept")
            return 1

    reader = R2DatasetReader(archive)
    caps = reader.read_parquet(reader.resolve_current(dataset, as_of=day.isoformat()))
    tracked: list[str] = []
    if ultra:
        listed, tracked = ultra_nano_list(caps, _total_market(day) | n1000, previous_states(previous),
                                          _classification())
    else:
        listed = xu.members(caps, _total_market(), _classification())
    listed = xu.with_isins(listed, pd.read_csv(EQUITY_LIST) if EQUITY_LIST.exists() else None)
    print(f"NANOCAP ISINs from NSE's equity list: {int((listed['ISIN Code'] != '').sum())} of {len(listed)}")
    if listed.empty:
        print(f"::error::NANOCAP the market caps for {day} gave an empty list; keeping the old one")
        return 1

    last_count = len(previous[-1]["symbols"]) if previous else 0
    if ultra and previous and not previous[-1].get("rule"):
        last_count = band_eligible() or last_count     # the first Ultra Nano Cap list: the band, by the same rule
    if last_count and len(listed) < last_count * (1 - NANOCAP_SHRINK_LIMIT) and not args.allow_shrink:
        print(f"::error::NANOCAP the market caps for {day} gave {len(listed)} stocks against {last_count} the "
              f"month before, more than {NANOCAP_SHRINK_LIMIT:.0%} fewer (a partial market-cap file?); keeping "
              f"the old list. --allow-shrink writes it once the fall is checked.")
        return 1

    LIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    _replace(lambda tmp: listed.to_csv(tmp, index=False), LIST_PATH)

    before = set(previous[-1]["symbols"]) if previous else set()
    now = list(listed["Symbol"])
    unclassified = int((listed["Industry"] == xu.UNCLASSIFIED).sum())
    entry = {
        "effective_from": xu.effective_from(day).isoformat(),
        "count": len(now),
        "unclassified": unclassified,
        "symbols": now,
    }
    if ultra:
        entry.update({"rule": ULTRA_NANO, "floor_cr": un.BUY_FLOOR_CR, "tracked": tracked})
    months[day.isoformat()] = entry
    _replace(lambda tmp: tmp.write_text(json.dumps(history, indent=1) + "\n", encoding="utf-8"), HISTORY_PATH)

    joined, left = sorted(set(now) - before), sorted(before - set(now))
    if ultra:
        print(f"NANOCAP built by the Ultra Nano Cap rule from {day} market caps: {len(now)} stocks "
              f"≥ ₹{un.BUY_FLOOR_CR:,.0f} Cr outside the Nifty 1000, {len(tracked)} tracked at "
              f"₹{un.TRACK_FLOOR_CR:,.0f}-{un.BUY_FLOOR_CR:,.0f} Cr, in use from {xu.effective_from(day)}; "
              f"{unclassified} without a TradingView sector")
    else:
        print(f"NANOCAP built from {day} market caps: {len(now)} stocks "
              f"≥ ₹{xu.FLOOR_RUPEES / CRORE:,.0f} Cr outside the 750, in use from "
              f"{xu.effective_from(day)}; {unclassified} without a TradingView sector")
    print(f"  largest {listed['Symbol'].iloc[0]} ₹{listed['MarketCapCr'].iloc[0]:,.0f} Cr, "
          f"smallest {listed['Symbol'].iloc[-1]} ₹{listed['MarketCapCr'].iloc[-1]:,.0f} Cr")
    if previous:
        print(f"  joined {len(joined)}: {', '.join(joined[:40])}")
        print(f"  left {len(left)}: {', '.join(left[:40])}")
    return 0


# The daily sync's exit code for "the list this month's book is ranked on is missing" (S309, L3): kept apart from 1
# (a refusal the job may wait out), because the book is ranked that night.
LIST_MISSING = 2


def due_signal_day(now=None):
    """The signal session whose list should have been built by `now` (IST), or None (S309, L3).

    From the January 2027 book (S245) the list is built from the month's second-last session, the evening it signals
    the next book, once that session's closes are downloadable (22:30 IST). Before that rule, None: the month-end
    list may wait for the 1st, as it always did."""
    import pandas as pd

    from src.core.market_time import ist_now, session_is_downloadable
    from src.engine import rebalance_calendar as rc

    now = now or ist_now()
    month = pd.Period(pd.Timestamp(now.date()), "M")
    for m in (month, month - 1):
        if not rc.last_session_fill(m + 1):
            continue
        sessions = rc._calendar_sessions(m)
        if len(sessions) < 2:
            continue
        sig = rc.signal_of(m, sessions)
        if sig.date() <= now.date() and session_is_downloadable(sig.date(), now=now):
            return sig.date()
    return None


def list_missing(months: dict, now=None):
    """The due signal session when the history holds no list for it, else None."""
    due = due_signal_day(now)
    return due if due is not None and due.isoformat() not in months else None


def main(argv: list[str] | None = None) -> int:
    """`build`, then LIST_MISSING when the list the next book is ranked on is still not in the history (S309, L3).

    Market caps for the signal session not on R2 yet read "up to date" with the month before's list (exit 0), and the
    build's own refusals were turned into warnings by the workflow: January's Ultra Nano Cap book could be ranked on
    November's list, built under the old > ₹2,000 Cr rule, on a green run."""
    try:
        rc = build(argv)
    except Exception as exc:  # noqa: BLE001 -- the missing list is still said below; the job reads the exit code
        print(f"::warning::NANOCAP build failed: {type(exc).__name__}: {exc}")
        rc = 1
    history = json.loads(HISTORY_PATH.read_text()) if HISTORY_PATH.exists() else {"months": {}}
    missing = list_missing(history.get("months") or {})
    if missing is not None:
        print(f"::error::NANOCAP no list for the {missing:%d %b %Y} signal session: the next book would be ranked on "
              f"the list before it (build exit {rc})")
        return LIST_MISSING
    return rc


if __name__ == "__main__":
    sys.exit(main())
