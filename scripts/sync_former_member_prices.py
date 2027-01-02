#!/usr/bin/env python3
"""Fetch prices for stocks the index once held and no longer does.

    python scripts/sync_former_member_prices.py            # fetch and write
    python scripts/sync_former_member_prices.py --dry-run  # say what it would fetch
    python scripts/sync_former_member_prices.py --only-if-out-of-date   # nightly

Reads the membership record, takes every name it ever lists as a member that the
current universe lacks, takes their closes from Screener's store (the app's own
basis), NSE's committed closes for any Screener lacks, and writes
data/former_member_prices.parquet. No Yahoo (owner, 2026-10-02).
Run it before the monthly Track Record update so a name that has just left the
index still has prices for the sale. Idempotent: it rewrites the whole file.

--only-if-out-of-date (the nightly run, S135) rebuilds only when the file
disagrees with today's membership record: a name that left the index is neither
priced nor listed unavailable, or a name listed unavailable has rejoined it.
On every other night it changes nothing.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, UTC
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.engine.membership import load_history  # noqa: E402
from src.loaders.former_members import (  # noqa: E402
    META_FILE, MIN_SESSIONS, PRICES_FILE, dates_behind, load, out_of_date, symbols_needed, unavailable,
)
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402
from src.loaders import nse_prices  # noqa: E402

START = "2024-09-30"   # the deep frame's own start: a 12-month window before 2026
TAIL_DAYS = 120        # how far back a Screener series may stop and still be carried on by NSE's closes (S263 C-F1)


def nifty_1000_former(history: dict | None, current: list[str]) -> list[str]:
    """Names the Nifty 1000 ever listed that its own list does not hold today (S194 L2).

    The Nifty 1000 is scored on its own point-in-time list, so a name that left it
    needs a price for its sale just as a former 750 member does (ENNATURE and
    IGLSPIRITS, in and out in November 2026, had none). Empty without the list.

    `current` (the Total Market list) is not subtracted (S278, rehearsal 2): a name
    can leave the 1000 by NSE's notice while NSE's Total Market file still lists it
    for a night (INDIAGLYCO, ind_prs11122026.pdf, out of both from 31 Dec). The
    1000's frame is its own list plus these prices, so such a name had no close
    there and its book read it as unpriced. The 750's frame keeps its own column:
    `with_former_members` adds only the columns a frame lacks.
    `current` stays in the signature so the callers read alike. A list that cannot be
    read or holds no symbol adds none, as with no file: never "every name left".
    """
    from src.engine.index_universe import index_history
    from src.loaders.extra_universe_loader import NIFTY_1000_PATH

    h1000 = index_history("nifty_1000", history) if history else None
    if not h1000 or not Path(NIFTY_1000_PATH).exists():
        return []
    try:
        listed = pd.read_csv(NIFTY_1000_PATH)
        listed.columns = [str(c).strip() for c in listed.columns]
        now = set(listed["Symbol"].dropna().astype(str).str.strip().str.upper()) - {""}
    except (OSError, ValueError, KeyError) as exc:
        now, why = set(), type(exc).__name__
    else:
        why = "it holds no symbol"
    if not now:
        # Without the list every name the 1000 ever held would read as gone: add none, as with no file.
        print(f"::warning::The Nifty 1000's list could not be read ({why}); its former members are not added tonight")
        return []
    return symbols_needed(h1000, now)


def nano_former(current: list[str]) -> list[str]:
    """Names Nano Cap's month-end lists held from its record's first book that its list does not hold today (S261).

    Nano Cap is scored on its own point-in-time list, and its pages price the list of today: a stock
    that left only the Nano list had no prices, so a replay of a month it was eligible for could not buy it.
    STLNETWORK (a 30 Sep member, out on 30 Oct, back on 30 Nov) was unpriced at the October freeze of 3 Nov
    and priced again from the 30 Nov list, and October's replay moved by a point. Empty without the list.

    A former member the 750 holds today counts too (S198 (e), 5 Dec 2026): the Nano pages' frame is Nano's list
    only, so PFIZER (30 Sep list, now in the 750) had no price there. Lists before the record's first book (the
    31 Aug list) are left out: no replay reads them. `current` is the fallback when the list cannot be read.
    """
    from src.engine.extra_universe import SYSTEM_NANO
    from src.engine.membership import members_on
    from src.engine.systems import inception, nano_history
    from src.loaders.extra_universe_loader import members

    h = nano_history()
    if not h:
        return []
    try:
        listed = set(members()["Symbol"])
    except (OSError, ValueError, KeyError):
        listed = set()
    if not listed:
        return symbols_needed(h, set(current))
    dates = [h["baseline"]["date"]] + [c["date"] for c in h.get("changes") or []]
    start = str(inception(SYSTEM_NANO).start_time.date())
    first = max([d for d in dates if d < start], default=dates[0])
    held: set[str] = set()
    for d in dates:
        if d >= first:
            held |= members_on(h, d, canonical=True) or set()
    return sorted(held - listed)


def nifty_500_former() -> list[str]:
    """Names NSE's Nifty 500 held from its record's first book that its list does not hold today (S446).

    The pages price the Nifty 500 by the list of today, and many of those that left it are still in the 750: 33 of
    58 since the record's first book. Such a share had no price there, so from the day NSE took it off to the next check its portfolio could not be
    drawn. Lists before the record's first book are left out, as for Nano Cap. Empty without the list."""
    from src.engine.extra_universe import SYSTEM_500
    from src.engine.membership import members_on
    from src.engine.systems import inception, membership_for
    from src.loaders.extra_universe_loader import nifty_500_members

    h = membership_for(SYSTEM_500)
    try:
        listed = set(nifty_500_members()["Symbol"])
    except (OSError, ValueError, KeyError):
        listed = set()
    if not h or not listed:
        return []
    dates = [h["baseline"]["date"]] + [c["date"] for c in h.get("changes") or []]
    start = str(inception(SYSTEM_500).start_time.date())
    first = max([d for d in dates if d < start], default=dates[0])
    held: set[str] = set()
    for d in dates:
        if d >= first:
            held |= members_on(h, d, canonical=True) or set()
    return sorted(held - listed)


def nse_tail(symbols: list[str], since, until=None, read=None) -> pd.DataFrame | None:
    """NSE's closes for `symbols` from `since`, adjusted for the corporate actions in that window, or None.

    Read from the daily NSE files on R2 (nse_collect), which list every traded stock whatever our index lists
    say; None without R2 (a local run) or when nothing can be read."""
    from src.loaders import nse_adjusted as na
    from src.loaders import nse_history as nh

    read = read or nh.read_r2
    try:
        prices, actions, _ = read(pd.Timestamp(since).date(), pd.Timestamp(until or pd.Timestamp.today()).date())
    except Exception as exc:  # noqa: BLE001 - no R2 here: the Screener series stand as they are
        print(f"NSE tail not read ({type(exc).__name__}); former members keep Screener's last session")
        return None
    if prices is None or prices.empty:
        return None
    close = na.wide(prices)["close"]
    close.index = pd.DatetimeIndex(close.index).normalize()
    if actions is None or actions.empty:   # no action in the window: an empty table with the columns it is read by
        actions = pd.DataFrame(columns=["symbol", "series", "kind", "ex_date", "purpose", "price_factor", "face_value"])
    adj, _ = nse_prices.adjusted_close(close, actions, symbols)
    return adj


def extend_from_nse(series: pd.Series, nse: pd.Series | None) -> pd.Series:
    """`series` carried past its last close by NSE's moves, joined by the ratio at that session (S263 C-F1).

    Screener stops a stock the night it leaves our list, sometimes before the change takes effect (BAYERCROP:
    last close 28 Sep for a 30 Sep removal), and a sale at the next fill then read a stale close. The series is
    left as it is when NSE has no close on its last session (nothing to join on) or nothing after it."""
    s = series.dropna()
    if s.empty or nse is None:
        return series
    n = nse.dropna()
    last = s.index.max()
    if last not in n.index or not (n.index > last).any() or not n.loc[last] > 0:
        return series
    tail = n[n.index > last] * (float(s.loc[last]) / float(n.loc[last]))
    return pd.concat([series[series.index <= last], tail.astype(series.dtype if series.dtype.kind == "f" else float)])


def fetch(symbols: list[str], start: str = START, tail=nse_tail) -> tuple[pd.DataFrame, dict[str, str]]:
    """(closes from `start`, symbol -> source): Screener first, NSE for the rest, and NSE's moves after a
    Screener series stops (source "screener+nse")."""
    out, source = {}, {}
    store = nse_prices.screener_store()
    if store is not None and isinstance(store.columns, pd.MultiIndex):
        close = store.xs("Close", axis=1, level=-1)
        close.index = pd.DatetimeIndex(close.index).normalize()
        for s in symbols:
            if s in close.columns and close[s].notna().any():
                out[s] = close[s]
                source[s] = "screener"
    rest = [s for s in symbols if s not in out]
    nse = nse_prices.middle_close(rest) if rest else None
    if nse is not None:
        for s in nse.columns:
            if nse[s].notna().any():
                out[s] = nse[s]
                source[s] = "nse"
    newest = newest_close()
    # Recent leavers only: a series that ended long ago belongs to a stock merged or delisted, which NSE no longer
    # lists either, and reading every daily file back to it would cost each night minutes for nothing.
    recent = pd.Timestamp(newest) - pd.Timedelta(days=TAIL_DAYS) if newest is not None else None
    stale = [s for s, k in source.items() if k == "screener" and newest is not None
             and recent <= out[s].dropna().index.max() < pd.Timestamp(newest)]
    if stale and tail is not None:
        since = min(out[s].dropna().index.max() for s in stale)
        nse = tail(stale, since, newest)
        extended = []
        for s in stale:
            if nse is not None and s in nse.columns:
                longer = extend_from_nse(out[s], nse[s])
                if longer.dropna().index.max() > out[s].dropna().index.max():
                    out[s], source[s] = longer, "screener+nse"
                    extended.append(s)
        for s in stale:
            if s not in extended:
                source[s] = "screener (NSE has no later close)"
        print(f"{len(stale)} former members' Screener series end before {pd.Timestamp(newest):%Y-%m-%d}; "
              f"{len(extended)} carried on by NSE's closes" + (f": {', '.join(extended[:20])}" if extended else ""))
    frame = pd.DataFrame(out).sort_index()
    return frame[frame.index >= pd.Timestamp(start)], source


def keep_committed_tail(adj: pd.DataFrame, old: pd.DataFrame,
                        source: dict[str, str]) -> tuple[pd.DataFrame, list[str]]:
    """(the rebuild with each Screener-priced column's committed tail kept, the names kept) (S310, audit U04-04).

    fetch carries a Screener series on with NSE's closes only while it stopped within TAIL_DAYS of the newest close,
    and the rebuild rewrites the whole file: the first rebuild after that wrote the column back ending at Screener's
    last print (refused() does not look at a column's length), and a replay that sells the leaver at the fill after
    it left read that close again, S280's error (PASHUPATI sold at 30 Nov 34.60, not 1 Dec 32.87). A night R2 could
    not be read cut every recent leaver back the same way. Screener's store never shortens (merge_into_store), so the
    dates a committed column holds past the rebuilt one came from NSE: they are kept, when the two agree on the
    rebuilt column's last close (the same basis). One where they do not is left as rebuilt and named."""
    if old is None or old.empty or adj is None or adj.empty:
        return adj, []
    kept, moved = [], []
    for s in sorted(set(adj.columns) & set(old.columns)):
        if not str(source.get(s, "")).startswith("screener") or source.get(s) == "screener+nse":
            continue
        new, was = adj[s].dropna(), old[s].dropna()
        if new.empty or was.empty or was.index.max() <= new.index.max():
            continue
        last = new.index.max()
        if last not in was.index or abs(float(was.loc[last]) - float(new.loc[last])) > 1e-3 * abs(float(new.loc[last])):
            moved.append(s)
            continue
        tail = was[was.index > last]
        adj = adj.reindex(adj.index.union(tail.index))
        adj[s] = adj[s].combine_first(tail.astype(float))
        kept.append(s)
    if kept:
        print(f"{len(kept)} former members keep the NSE closes the committed file carried them on with after their "
              f"Screener series stopped: {', '.join(kept[:20])}")
    if moved:
        print(f"::warning::{len(moved)} former members' committed NSE tails dropped: the rebuilt Screener close "
              f"differs from the committed one at the junction: {', '.join(moved[:20])}")
    return adj, kept


def newest_close():
    """The newest NSE session on file: the Nifty 500's last close (daily_sync writes it first)."""
    try:
        return pd.to_datetime(pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "benchmarks.csv", usecols=["date"])["date"]).max()
    except (OSError, ValueError, KeyError):
        return None


def short_columns(frame: pd.DataFrame, newest) -> list[str]:
    """Columns of the stored file that stop within TAIL_DAYS before `newest`: a recent leaver NSE may carry on."""
    if frame is None or frame.empty or newest is None:
        return []
    newest = pd.Timestamp(newest)
    last = frame.apply(lambda c: c.last_valid_index())
    recent = newest - pd.Timedelta(days=TAIL_DAYS)
    return sorted(c for c, d in last.items() if d is not None and recent <= pd.Timestamp(d) < newest)


def refused(old: pd.DataFrame, needed: list[str], usable: list[str], source: dict[str, str],
            meta_file: Path = META_FILE) -> str:
    """Why this rebuild must not replace the committed file, or "" (S264 C07-032).

    The rebuild rewrites the whole file from what the sources return. With Screener's store unreachable, every
    Screener-priced name fell back to NSE's closes or was dropped, and the dropped ones were written into the
    meta file as unavailable, "cannot be selected", with no comparison against the committed file. So: a name
    the committed file prices and the record still needs must stay priced, and a file that had Screener-priced
    names is not rebuilt from a run where Screener priced none.
    """
    if old is None or old.empty:
        return ""
    lost = sorted((set(old.columns) & set(needed)) - set(usable))
    if lost:
        return (f"{len(lost)} former members the committed file prices would be dropped and listed unavailable: "
                f"{', '.join(lost[:10])}")
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    by = meta.get("by_source") or {}
    had = int(by.get("screener", 0)) + int(by.get("screener+nse", 0)) + len(meta.get("nse_not_carried") or [])
    now = sum(1 for s in usable if str(source.get(s, "")).startswith("screener"))
    if had and not now:
        return (f"Screener priced none of them (unreachable?), where it priced {had} in the committed file: "
                f"every one would be restated from NSE's closes or dropped")
    return ""


def _replace(write, path: Path) -> None:
    """`write(tmp)` beside `path`, then put it in place: an interrupted run leaves the old file whole."""
    tmp = path.with_name(path.name + ".tmp")
    write(tmp)
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--indices", nargs="+", default=["NIFTY TOTAL MARKET"])
    ap.add_argument("--only-if-out-of-date", action="store_true",
                    help="rebuild only when the file disagrees with the membership record")
    ap.add_argument("--allow-drop", action="store_true",
                    help="write a rebuild that drops names the committed file prices (once it is known why)")
    args = ap.parse_args()

    current = fetch_indices_data(args.indices)["Symbol"].unique().tolist()
    history = load_history()
    needed = sorted(set(symbols_needed(history, current)) | set(nifty_1000_former(history, current))
                    | set(nano_former(current)) | set(nifty_500_former()))
    print(f"{len(needed)} former members lack prices in the current {len(current)}-stock universe")
    old = load()
    if args.only_if_out_of_date:
        stale = out_of_date(needed, old.columns, unavailable())
        newest = newest_close()
        behind = dates_behind(old, newest)
        # A recent leaver whose column stops before the newest close, though the file's last row is current
        # (PASHUPATI, out on 30 Nov, sold at the 1 Dec fill; S263 C-F1): rebuild, so NSE carries it on.
        try:
            meta = json.loads(META_FILE.read_text(encoding="utf-8"))
            settled = set(meta.get("nse_not_carried") or []) | set(meta.get("nse_tail_kept") or [])
        except (OSError, ValueError, AttributeError):
            settled = set()
        short = [c for c in short_columns(old, newest) if c not in settled]
        if short:
            print(f"former-member file stops early for {', '.join(short[:10])}; rebuilding")
        if not stale and not behind and not short:
            print("former-member file is up to date: every former member is priced or listed unavailable, "
                  "and it reaches the newest close")
            return 0
        if stale:
            print(f"former-member file is out of date on: {', '.join(stale)}; rebuilding")
        if behind:
            print(f"former-member file ends {old.index.max():%Y-%m-%d}, before the newest close "
                  f"{pd.Timestamp(newest):%Y-%m-%d}; rebuilding")
    if args.dry_run or not needed:
        print(", ".join(needed))
        return 0

    adj, source = fetch(needed)
    adj, kept = keep_committed_tail(adj, old, source)
    # Past TAIL_DAYS no rebuild reads NSE for them again: their tail is settled, not a reason to rebuild (S310).
    tail_kept = sorted(s for s in kept if source.get(s) == "screener")
    source.update({s: "screener+nse" for s in kept})
    counts = adj.notna().sum()
    usable = sorted(s for s in adj.columns if counts[s] >= MIN_SESSIONS)
    missing = sorted(set(needed) - set(usable))
    adj = adj[usable].astype("float32").sort_index()
    # Say how much of the existing history the rebuild restates, so a source
    # change (S135: 904 BSE closes replaced by NSE's) shows in the log.
    if not old.empty:
        shared = [c for c in old.columns if c in adj.columns]
        a, b = old[shared], adj[shared].reindex(old.index)
        moved = ((b - a).abs() > 1e-3 * a.abs()) & a.notna() & b.notna()
        print(f"restated {int(moved.to_numpy().sum())} existing closes in "
              f"{int(moved.any().sum())} names: {', '.join(c for c in shared if moved[c].any()) or 'none'}")
    why = refused(old, needed, usable, source)
    if why and not args.allow_drop:
        print(f"::error::Former-member prices not rebuilt: {why}. The committed {PRICES_FILE.name} and "
              f"{META_FILE.name} are kept; --allow-drop writes the rebuild once the cause is known.")
        return 1
    _replace(adj.to_parquet, PRICES_FILE)
    meta = json.dumps({
        "fetched_on": datetime.now(UTC).strftime("%Y-%m-%d"),
        "source": "Screener closes, carried on by NSE's adjusted closes after a Screener series stops; NSE closes where Screener has none",
        "by_source": {k: sum(1 for s in usable if source.get(s) == k) for k in ("screener", "screener+nse", "nse")},
        # Read by --only-if-out-of-date: a column that stops early here is not a reason to rebuild again (S263 C-F1).
        "nse_not_carried": sorted(s for s in usable if source.get(s) == "screener (NSE has no later close)"),
        # Read by --only-if-out-of-date as well: the committed NSE tail kept past TAIL_DAYS (S310, keep_committed_tail).
        "nse_tail_kept": [s for s in tail_kept if s in usable],
        "symbols": len(usable),
        "first_session": str(adj.index[0].date()), "last_session": str(adj.index[-1].date()),
        "unavailable": missing,
        "note": ("No usable history on Screener or NSE (fewer than %d sessions): names merged "
                 "out of existence, or listed too recently to have that many. They stay "
                 "unpriceable and cannot be selected." % MIN_SESSIONS),
    }, indent=2) + "\n"
    _replace(lambda tmp: tmp.write_text(meta, encoding="utf-8"), META_FILE)
    print(f"wrote {PRICES_FILE.name}: {len(usable)} symbols, {len(adj)} sessions; "
          f"unavailable: {missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
