#!/usr/bin/env python3
"""Build or extend the store of every NSE index (S168, src/loaders/nse_indices.py).

    python scripts/collect_nse_indices.py --store nse_indices.parquet --raw-dir DIR
        # build from NSE's files already downloaded, named ind_close_all_DDMMYYYY
        # or YYYYMMDD so each is checked against its session
    python scripts/collect_nse_indices.py --store nse_indices.parquet --fetch --from-r2
        # start from the published store in R2, download every session after its
        # last date, then add them (the nightly run)
    python scripts/collect_nse_indices.py --store nse_indices.parquet --fetch --backfill
        # no store yet: every session from 21 Feb 2012 (about 3,800 requests, once)

The nightly run never backfills by itself: a store it cannot read from R2 is a
failure, not an invitation to download fourteen years again.

Writes the store only when no index is printed twice in one session (else exit 1,
nothing written). A stored close is never changed: a row that would move one by more
than a paisa is refused with an ::error:: line, everything else is written, and the
step output `restated` fails the workflow after its commit (S322 G2). A day NSE has no file for (a holiday, 404) is
skipped; an answer that is not that session's CSV (an HTML page, or a file
dated another day) is reported and skipped. But a session NSE's calendar
expects (src/loaders/nse_calendar.py, in a year its holiday list covers, and not
in data/reference/nse_index_missing_sessions.csv) that has no file while a later
day does is refused (exit 1, nothing written): the next run asks only from the
store's last day, so storing the later day made the gap permanent
(S264 C11-006). The next run asks for it again.

The store's last day is asked for again on every run, and so is every day from
a short session among its last ten (S269). NSE's file for a session can be short
when the nightly run reads it: on 3 Dec 2026 it held 146 rows at 22:03 IST (run
47151847076) and 169 later, and the 23 it lacked, among them Nifty Capital Goods
and Nifty Telecommunications, would never have been asked for again. A session
is short when it lacks an index the session before it listed; the ten-session
window means a later run that stored the next day does not end the retry. The
merge keeps every stored row and refuses a changed close, so a second read adds
only the indices the store lacks; each short session left is a warning.

Every stored row's key is read again from its name and the alias table before the
new sessions are added (S290, `ni.rekey`): a renamed index whose old name is added
to data/reference/nse_index_aliases.csv joins its series on the next run. Each key
moved prints a `REKEY old -> new rows=... first to last` line, and the step output
`rekeyed` (rows moved) tells the workflow to roll the app's copy into its history
file, since the rows moved are dated inside it. A re-key that would hold an index
twice in one session is refused with a warning and the stored keys are kept.

Prints one summary line, `NSE_INDICES rows=... keys=... first=... last=... added=...`,
and the rename seams with whether each is continuous (points change equals the
close difference).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import nse_web  # noqa: E402
from src.core.http_headers import NSE as NSE_HEADERS  # noqa: E402
from src.loaders import nse_calendar  # noqa: E402
from src.loaders import nse_indices as ni  # noqa: E402

# Measured 21 Nov 2026 from a cloud machine: 160 requests, four at a time, in 20 s
# with no refusal (0.12 s a day); one at a time 0.52 s. The first backfill ran one
# at a time with a 1.2 s pause and needed about three hours for 2012-2026.
WORKERS = 4
SHORT_WINDOW = 10   # sessions back in which a short one is asked for again (S269)
DELAY_S = 0.1


def _ask(url: str) -> SimpleNamespace:
    """urllib's answer in the shape `nse_web.archive_get` reads."""
    try:
        req = urllib.request.Request(url, headers=NSE_HEADERS)
        return SimpleNamespace(status_code=200, content=urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as exc:
        return SimpleNamespace(status_code=exc.code, content=b"")
    except Exception as exc:  # noqa: BLE001 -- a dropped connection
        raise requests.ConnectionError(str(exc)) from exc


def _fetch(day: pd.Timestamp) -> bytes | None:
    url = ni.URL.format(d=day)
    for attempt in range(5):
        try:
            r = nse_web.archive_get(url, _ask, nse_web.has_header(b"Index Name"))
        except requests.RequestException:  # a dropped connection: try again
            time.sleep(5 * 2 ** attempt)
            continue
        if r.status_code == 200:
            time.sleep(DELAY_S)
            return r.content
        if r.status_code == 404:
            return None
        # 403/429/5xx: NSE asking us to slow down, or a bad moment; back off.
        time.sleep(5 * 2 ** attempt)
    raise RuntimeError(f"NSE did not answer for {day:%d %b %Y}")


def from_dir(directory: Path, aliases: dict) -> tuple[pd.DataFrame, list[str]]:
    frames, skipped = [], []
    for path in sorted(directory.glob("*.csv")):
        try:
            frames.append(ni.parse_file(path.read_bytes(), aliases, ni.session_from_name(path.stem)))
        except ni.NotAnIndexFile as exc:
            skipped.append(f"{path.name}: {exc}")
    return (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=ni.STORE_COLUMNS)), skipped


def expected_session(day: pd.Timestamp, known_missing: set[pd.Timestamp]) -> bool:
    """A day NSE's calendar says traded, in a year its holiday list covers, and not a day known to have no file."""
    return (not nse_calendar.not_a_session(day) and nse_calendar.covers(day.year)
            and pd.Timestamp(day).normalize() not in known_missing)


def gaps_before_stored(days: list[pd.Timestamp], stored: list[bool],
                       known_missing: set[pd.Timestamp] | None = None) -> list[pd.Timestamp]:
    """Expected sessions with no file that a later stored day would leave behind for good."""
    if known_missing is None:
        known_missing = {pd.Timestamp(d) for d in pd.read_csv(ni.MISSING, dtype=str)["date"]} if ni.MISSING.exists() else set()
    last_stored = max((d for d, ok in zip(days, stored) if ok), default=None)
    if last_stored is None:
        return []
    return [d for d, ok in zip(days, stored) if not ok and d < last_stored and expected_session(d, known_missing)]


def fetch_since(last: pd.Timestamp | None, aliases: dict, until: pd.Timestamp,
                workers: int = WORKERS, gaps: list | None = None) -> tuple[pd.DataFrame, list[str]]:
    start = ni.FIRST_SESSION if last is None else last + pd.Timedelta(days=1)
    frames, skipped = [], []
    # Weekend sessions happen (Muhurat, budget days), so every day is asked;
    # a day without a session is a 404 and costs one request. Fetched `workers` at
    # a time; read in date order, so the result does not depend on who answered first.
    days = list(pd.date_range(start, until, freq="D"))
    with ThreadPoolExecutor(max(1, workers)) as pool:
        answers = list(pool.map(_fetch, days))
    stored = []
    for day, raw in zip(days, answers):
        stored.append(False)
        if raw is None:
            continue
        try:
            frames.append(ni.parse_file(raw, aliases, day))
            stored[-1] = True
        except ni.NotAnIndexFile as exc:
            skipped.append(f"{day:%Y-%m-%d}: {exc}")
    if gaps is not None:
        gaps.extend(gaps_before_stored(days, stored))
    return (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=ni.STORE_COLUMNS)), skipped


def _step_output(name: str, value: object) -> None:
    """One `name=value` line for the workflow's next steps (GITHUB_OUTPUT), when run there."""
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{name}={value}\n")


def rekey_stored(stored: pd.DataFrame | None, aliases: dict) -> tuple[pd.DataFrame | None, int]:
    """The stored rows keyed by the current alias table, and how many rows moved (S290).
    A re-key the loader refuses keeps the stored keys, with a warning: the night's
    sessions are still added."""
    try:
        out, moved = ni.rekey(stored, aliases)
    except ValueError as exc:
        print(f"::warning::NSE indices store NOT re-keyed, the stored keys are kept: {exc}")
        return stored, 0
    for r in moved.itertuples(index=False):
        print(f"REKEY {r.key} -> {r.new_key} rows={r.rows} {r.first:%Y-%m-%d} to {r.last:%Y-%m-%d}")
    return out, int(moved["rows"].sum()) if len(moved) else 0


def short_days(store: pd.DataFrame | None) -> list[tuple[pd.Timestamp, pd.Timestamp, list[str]]]:
    """(session, the session before it, the keys it lacks) for each of the store's last SHORT_WINDOW sessions
    that lacks an index the session before it listed (S269). Derived rows do not count."""
    if store is None or store.empty:
        return []
    real = store[~store["derived"].astype(bool)] if "derived" in store.columns else store
    days = sorted(real["date"].unique())[-(SHORT_WINDOW + 1):]
    keys = {d: set(real.loc[real["date"] == d, "key"]) for d in days}
    return [(pd.Timestamp(day), pd.Timestamp(before), sorted(keys[before] - keys[day]))
            for before, day in zip(days, days[1:]) if keys[before] - keys[day]]


def short_sessions(store: pd.DataFrame) -> list[str]:
    """A warning line for each short session short_days finds."""
    lines = []
    for day, before, lacking in short_days(store):
        shown = ", ".join(lacking[:6]) + (f" and {len(lacking) - 6} more" if len(lacking) > 6 else "")
        lines.append(f"NSE's file for {day:%d %b %Y} lacks {len(lacking)} of the indices it listed on {before:%d %b %Y} "
                     f"({shown}); the next run asks for {day:%d %b %Y} again and adds any NSE has posted since.")
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--store", type=Path, required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--raw-dir", type=Path)
    src.add_argument("--fetch", action="store_true")
    ap.add_argument("--until", default=None, help="last day to ask for (default: today); a backfill in batches "
                    "passes a year end, publishes, and the next run continues from the published store")
    ap.add_argument("--workers", type=int, default=WORKERS, help="requests at a time")
    ap.add_argument("--from-r2", action="store_true", help="read the published store from R2 first")
    ap.add_argument("--backfill", action="store_true", help="allow starting with no store (from 21 Feb 2012)")
    args = ap.parse_args()

    aliases = ni.load_aliases()
    if args.from_r2 and not args.store.exists():
        try:
            from src.storage.r2 import R2Archive, R2Config
            from src.storage.reader import R2DatasetReader
            reader = R2DatasetReader(R2Archive(R2Config.from_env()))
            reader.read_parquet(reader.resolve_current(ni.DATASET)).to_parquet(args.store, index=False)
        except Exception as exc:  # noqa: BLE001
            if not args.backfill:
                print(f"::error::the published NSE indices store could not be read ({type(exc).__name__}); "
                      "run with --backfill to build it from 21 Feb 2012")
                return 1
            print(f"::warning::no published store ({type(exc).__name__}); backfilling from 21 Feb 2012")
    stored = pd.read_parquet(args.store) if args.store.exists() else None
    stored, rekeyed = rekey_stored(stored, aliases)
    if args.fetch and stored is None and not args.backfill:
        print("::error::no store to extend; pass --backfill to build it from 21 Feb 2012")
        return 1
    if args.raw_dir:
        new, skipped = from_dir(args.raw_dir, aliases)
    else:
        last = None if stored is None or stored.empty else pd.Timestamp(stored["date"].max())
        until = pd.Timestamp(args.until) if args.until else pd.Timestamp.now().normalize()
        gaps: list[pd.Timestamp] = []
        # From the store's last day, or its earliest recent short session, not the day after the last: NSE adds to
        # a session's file after the nightly run has read it (S269, above).
        short = short_days(stored)
        first = last if not short else min(last, short[0][0])
        again = None if last is None else first - pd.Timedelta(days=1)
        new, skipped = fetch_since(again, aliases, until, args.workers, gaps=gaps)
        # A day the store already holds is not a gap, whatever NSE answers for it now.
        gaps = [d for d in gaps if last is None or d > last]
    for line in skipped:
        print(f"::warning::not an index file, skipped: {line}")
    if not args.raw_dir and gaps:
        print(f"::error::NSE indices NOT written: no file for {len(gaps)} session(s) NSE's calendar expects, "
              f"before a later day that has one ({', '.join(f'{d:%Y-%m-%d}' for d in gaps[:10])}); storing the "
              "later day would leave them out for good. The next run asks again; a session NSE never published "
              "goes in data/reference/nse_index_missing_sessions.csv with its evidence.")
        return 1
    # A close NSE now gives differently for a session already stored (S322 G2): the stored one is kept and said,
    # the rest of the night is written, and the workflow fails after its commit. It used to refuse the whole night,
    # and as the store's last day is asked for again, every night after it too.
    restated = ni.disagreements(stored, new)
    if len(restated):
        for r in restated.head(20).itertuples():
            print(f"::error::Refused, NSE now gives {r.key} {r.date:%Y-%m-%d} another close: {r.close_stored} -> "
                  f"{r.close}; the stored close is kept")
        print(f"::error::{len(restated)} restated close(s) refused; everything else is written")
        keys = ["date", "key"]
        new = new[~new.set_index(keys).index.isin(restated.set_index(keys).index)]
        _step_output("restated", len(restated))
    try:
        out = ni.merge(stored, new)
    except ValueError as exc:
        print(f"::error::NSE indices NOT written: {exc}")
        return 1
    # Decision B (owner, 21 Nov 2026): days NSE has no file for, derived and marked.
    out = ni.derive_missing(out)
    added = len(out) - (0 if stored is None else len(stored))
    out.to_parquet(args.store, index=False)
    print(f"NSE_INDICES rows={len(out)} keys={out['key'].nunique()} first={out['date'].min():%Y-%m-%d} "
          f"last={out['date'].max():%Y-%m-%d} added={added} derived={int(out['derived'].sum())} rekeyed={rekeyed}")
    _step_output("rekeyed", rekeyed)
    for line in short_sessions(out):
        print(f"::warning::{line}")
    sm = ni.seams(out)
    for r in sm.itertuples():
        print(f"SEAM {r.key} {r.date:%Y-%m-%d} {r.old!r} -> {r.new!r} continuous={r.continuous}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
