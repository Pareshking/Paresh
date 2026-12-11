"""Collect NSE's daily bundle into R2, one file per trading day, and check it.

What it feeds: once a month, scripts/sync_nse_prices.py --update --source r2
extends data/nse_prices/closes.parquet from these sessions and publishes it (R2
nse/closes_2y and the data-latest release, S178), which the track record and the
ranking's middle source use. Only monthly_track_record.yml runs it, on the 1st
to 5th; daily_sync does not (it runs this script with --recent 3 for its
benchmark closes). Each night the long NSE file (build_nse_long_prices.py, after
daily_sync) reads every session, and daily_sync's former-member prices, when
rebuilt, carry a leaver on from them (sync_former_member_prices.nse_tail);
ss_sync's weekly three-source check judges with them. Screener stays the price
the ranking uses first (owner, 2026-09-27).

Three datasets, each one small file per trading day, written once through the
same immutable publisher as every other archive dataset:

  nse/prices_daily       every security's OHLC, previous close, value, volume
  nse/corporate_actions  the book closures NSE listed that day, parsed
  nse/market_caps        every listed security's market cap
  nse/closed_days        a day NSE has no bundle for, a week or more after it
                         (a holiday): remembered so it is never asked again

Modes (combinable; each stops the whole run on the first refusal from NSE):

  --recent N     the last N weekdays NSE may have published and R2 lacks
  --backfill N   up to N older weekdays R2 lacks (neither a trading day nor a
                 known closed day), newest first, back to --since; NSE's
                 bundle archive reaches back to January 2010
  --max-minutes  stop starting new days after this long (inside the job limit)
  --check        compare the newest NSE day with Screener
  --probe DATE   print what a bundle holds and how it parses; writes nothing

    python scripts/nse_collect.py --recent 7 --backfill 120 --check
    python scripts/nse_collect.py --probe 2026-09-25 --probe 2017-03-15
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests

from src.core.market_time import ist_now
from src.engine import source_check
from src.loaders import nse_bundle, nse_calendar
from src.loaders.nse_history import r2_days
from src.loaders.nse_history import weekdays as nse_weekdays

DATASETS = {
    "prices": ("nse/prices_daily", "archive/nse/prices_daily"),
    "corporate_actions": ("nse/corporate_actions", "archive/nse/corporate_actions"),
    "market_caps": ("nse/market_caps", "archive/nse/market_caps"),
    "closed_days": ("nse/closed_days", "archive/nse/closed_days"),
}
SOURCE = "nse_pr_bundle"
PIPELINE = "nse-ledger-v1"
DELAY_S = 2.5
HISTORY_START = date(2023, 10, 1)
ARCHIVE_START = date(2010, 1, 1)   # NSE's PR bundles exist from here (probed 2026-10-02)
CLOSED_AFTER_DAYS = 7              # no bundle this long after the day: NSE was closed


class NotABundle(Exception):
    """NSE answered for a day with neither a bundle nor a 404: a 5xx, or a 200 that is not a zip (S264 C11-029).
    Such a day is a failed fetch, asked again, never a closed day."""


class _StatusSession:
    """A requests session that keeps the status of its last answer.

    nse_bundle.fetch_bundle returns None for a 404 and for a 500 or a 200 that is not a zip alike; this tells
    them apart without changing it (its status-returning twin, S264 C02-021, is held for after the freeze)."""

    def __init__(self, session):
        self._session = session
        self.status: int | None = None

    def get(self, *args, **kwargs):
        resp = self._session.get(*args, **kwargs)
        self.status = resp.status_code
        return resp


# ── What R2 already holds ────────────────────────────────────────────────────

def present_dates(archive, dataset: str = DATASETS["prices"][0]) -> set[date]:
    """The session dates R2 already holds for `dataset`.

    One implementation, in the loader: this function and
    nse_history.r2_days were the same eleven lines, and the loader's default
    dataset (R2_PRICES) is this module's DATASETS["prices"][0].
    """
    return r2_days(archive, dataset)


def recent_weekdays(n: int, today: date) -> list[date]:
    """The last `n` weekdays up to `today`, newest first."""
    out, d = [], today
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d -= timedelta(days=1)
    return out


def recent_weekend_days(n: int, today: date) -> list[date]:
    """Saturdays and Sundays among the last `n` days up to `today`, newest first.

    NSE sometimes trades on a weekend (Muhurat at Diwali, special Saturday
    sessions), and its special-session list is only known after the fact, so the
    daily run asks for recent weekend days too: an absent one costs one request.
    """
    return [today - timedelta(days=k) for k in range(n)
            if (today - timedelta(days=k)).weekday() >= 5]


ANNOUNCED_WINDOW_DAYS = 14


def recent_announced_sessions(today: date, window: int = ANNOUNCED_WINDOW_DAYS,
                              announced: list[date] | None = None) -> list[date]:
    """Sessions NSE announced (Muhurat, a Budget Sunday, special Saturdays) in the
    last `window` days up to `today`, newest first. --recent walks weekdays only,
    so without this a Sunday Muhurat was never collected unless typed in by hand."""
    days = nse_calendar.announced_sessions() if announced is None else announced
    lo = today - timedelta(days=window)
    return sorted((d for d in days if lo <= d <= today), reverse=True)


def load_calendar(path: str | None) -> list[date]:
    """Trading sessions from a price archive's index, when one is given."""
    if not path or not Path(path).exists():
        return []
    frame = pd.read_parquet(path, columns=[])
    idx = pd.DatetimeIndex(frame.index).normalize().unique()
    return sorted(d.date() for d in idx)


# Every weekday from `start` to `end` (nse_history.weekdays, one copy: S264 C02-017): the calendar
# when none is given. A holiday costs one request, once: it is then recorded in nse/closed_days.
weekdays = nse_weekdays


def backfill_dates(calendar: list[date], have: set[date], n: int,
                   start: date = HISTORY_START) -> list[date]:
    """Up to `n` calendar sessions R2 lacks, newest first."""
    missing = [d for d in calendar if d >= start and d not in have]
    return sorted(missing, reverse=True)[:n]


# ── Publishing ───────────────────────────────────────────────────────────────

def save_bundle(directory: str | Path, day: date, files: dict[str, bytes]) -> Path:
    """Keep a bundle this run fetched, so a later step in the same run can read it.

    TODO C8: `daily_sync` fetches the newest PR bundle twice -- here with
    `--recent 3`, and again minutes later in `build_benchmarks --update`, which
    wants the Pd<ddmmyy>.csv rows out of the same zip. The files are written
    under their own names, so nse_bundle.member() finds the same members in the
    same bytes it would have downloaded.
    """
    folder = Path(directory) / day.isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (folder / name.rsplit("/", 1)[-1]).write_bytes(body)
    return folder


def publish_tables(tables: dict[str, pd.DataFrame], day: date, workdir: Path,
                   publish) -> list[str]:
    """Write each non-empty table for `day` and publish it. Returns what went."""
    done = []
    for key, frame in tables.items():
        if frame is None or frame.empty:
            continue
        dataset, root = DATASETS[key]
        folder = workdir / day.isoformat()
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{key}.parquet"
        frame.to_parquet(path, index=False, compression="zstd")
        publish(path, dataset=dataset, source=SOURCE, key_root=root,
                pipeline_version=PIPELINE)
        done.append(key)
    return done


def with_full_rows(prices: pd.DataFrame, day: date, fetch_full, log=print) -> tuple[pd.DataFrame, int | None]:
    """(Pd's rows plus the rows NSE's full bhavcopy has and Pd left out, how many were added; None when the full
    file could not be read). S276: Pd280325.csv left out ATGL, BHEL, IRCTC, NHPC and UNIONBANK, which traded that
    day (BHEL closed at 216.43 in the full file). The added rows carry MKT "F" (nse_bundle.FULL_MKT); Pd's own rows
    are never replaced. The full file is extra: when it cannot be read the day is still published from Pd alone,
    with a warning naming it, and scripts/nse_full_extra.py can add it to the committed extras later."""
    try:
        body = fetch_full(day)
        full = nse_bundle.parse_full_bhavcopy(body, day) if body is not None else None
    except nse_bundle.NSEBlocked as exc:
        log(f"::warning::NSE_FULL {day}: refused ({exc}); published from Pd alone")
        return prices, None
    except Exception as exc:                     # noqa: BLE001  the full file never fails the day
        log(f"::warning::NSE_FULL {day}: {type(exc).__name__}: {exc}"[:300] + "; published from Pd alone")
        return prices, None
    if full is None or full.empty:
        log(f"::warning::NSE_FULL {day}: no full bhavcopy; published from Pd alone")
        return prices, None
    extra = nse_bundle.missing_from_pd(prices, full)
    if len(extra):
        log(f"NSE_FULL {day}: {len(extra)} traded rows Pd left out, added as MKT F: "
            + ", ".join(extra["symbol"].astype(str).head(12)) + (" ..." if len(extra) > 12 else ""))
        prices = pd.concat([prices, extra.reindex(columns=prices.columns)], ignore_index=True)
    return prices, int(len(extra))


def collect(days: list[date], *, fetch, publish, workdir: Path,
            delay_s: float = DELAY_S, sleep=time.sleep, log=print,
            deadline: float | None = None, today: date | None = None,
            clock=time.monotonic, fetch_full=None, held=None) -> dict:
    """Fetch, parse and publish each day. Stops at the first refusal, or once
    `deadline` (a `clock` reading) has passed. A day with no bundle a week or
    more after it is published to nse/closed_days. With `fetch_full`, each day's
    prices also get the traded rows NSE's full bhavcopy has and Pd left out
    (with_full_rows, S276). With `held`, a day that another run published while
    this one fetched it is not published again (S264 K01-021)."""
    stats = {"published": [], "absent": [], "failed": [], "blocked": False,
             "closed": [], "out_of_time": False, "full_added": 0, "full_unread": [],
             "held": []}
    for i, day in enumerate(days):
        if deadline is not None and clock() >= deadline:
            log(f"NSE_TIME budget spent; {len(days) - i} days left for the next run")
            stats["out_of_time"] = True
            break
        if i:
            sleep(delay_s)
        try:
            files = fetch(day)
        except nse_bundle.NSEBlocked as exc:
            log(f"NSE_BLOCKED at {day} ({exc}); stopping this run")
            stats["blocked"] = True
            break
        except (requests.RequestException, NotABundle) as exc:
            log(f"FETCH_ERROR {day}: {type(exc).__name__}" + (f": {exc}" if isinstance(exc, NotABundle) else ""))
            stats["failed"].append(day)
            continue
        if files is None:
            stats["absent"].append(day)
            if today is not None and (today - day).days >= CLOSED_AFTER_DAYS:
                # A year NSE's holiday list covers says whether the day could have traded: a session day
                # with no bundle is a question for a person, never recorded closed and skipped for good.
                if nse_calendar.covers(day.year) and not nse_calendar.not_a_session(day):
                    log(f"::warning::NSE has no bundle for {day}, {(today - day).days} days on, though its "
                        f"holiday list names it a session; not recorded as closed, asked again next run.")
                    stats.setdefault("unexplained", []).append(day)
                    continue
                closed = pd.DataFrame({"date": [day], "reason": ["no NSE bundle"]})
                publish_tables({"closed_days": closed}, day, workdir, publish)
                stats["closed"].append(day)
            continue
        try:
            tables = nse_bundle.parse_bundle(files, day)
        except Exception as exc:                 # one bad file never stops the run
            log(f"PARSE_ERROR {day}: {type(exc).__name__}: {exc}"[:300])
            stats["failed"].append(day)
            continue
        if "prices" not in tables or tables["prices"].empty:
            log(f"NO_PRICES {day}: bundle has {sorted(files)}")
            stats["failed"].append(day)
            continue
        if fetch_full is not None:
            sleep(delay_s)
            tables["prices"], added = with_full_rows(tables["prices"], day, fetch_full, log)
            if added is None:
                stats["full_unread"].append(day)
            else:
                stats["full_added"] += added
        # The daily sync and nse_collect.yml run this loop in different concurrency groups, and GitHub starts both
        # late, by hours on some days, so both can be on the same day at once (they overlapped 4 Dec 2026, 22:11 UTC).
        # Readers follow the day's current.json, the last one written: a copy without the full file's rows could
        # replace one with them. Asked again here, just before publishing (owner, 11 Dec 2026: "Re-check first").
        if held is not None and held(day):
            log(f"NSE_HELD {day}: another run published it while this one fetched it; not published again")
            stats["held"].append(day)
            continue
        sent = publish_tables(tables, day, workdir, publish)
        log(f"NSE_DAY {day} " + " ".join(f"{k}={len(tables[k])}" for k in sorted(tables))
            + f" published={','.join(sent)}")
        stats["published"].append(day)
    return stats


# ── Cross-source check ───────────────────────────────────────────────────────

def _closes(path: str | None, field: str = "Close") -> pd.DataFrame | None:
    if not path or not Path(path).exists():
        return None
    frame = pd.read_parquet(path)
    if not isinstance(frame.columns, pd.MultiIndex):
        return None
    out = frame.xs(field, axis=1, level=1)
    out.index = pd.DatetimeIndex(out.index).normalize()
    return out


def run_check(nse_prices: pd.DataFrame, screener_path: str | None) -> pd.DataFrame:
    screener = _closes(screener_path)
    symbols = set(screener.columns) if screener is not None else set()
    return source_check.compare(nse_prices, screener, sorted(symbols - renamed_twins(symbols)))


def renamed_twins(symbols: set[str]) -> set[str]:
    """Old tickers whose NSE successor is also in the store: one company, already explained.

    Screener's store keeps a renamed stock's dead series under its old ticker beside the new one (HEG/HEGAM,
    ICICIPRULI/ICICILIFE, SHUKRAPHAR/SHUKRAMED: DATA_CORRECTNESS, 24 Nov 2026). NSE prints only the new
    ticker, so the old one read as "missing at NSE" every night and was investigated again on 1 Dec (S257).
    """
    from src.loaders import nse_identity
    ch = nse_identity.symbol_changes()
    return {o for o, n in zip(ch["old"], ch["new"]) if o in symbols and n in symbols}


# ── Probe ────────────────────────────────────────────────────────────────────

def probe(day: date, fetch) -> None:
    files = fetch(day)
    if files is None:
        print(f"PROBE {day}: no bundle (404 or not a zip)")
        return
    print(f"PROBE {day}: {len(files)} files")
    for name in sorted(files):
        body = files[name]
        print(f"  {name}  {len(body):,} bytes")
        if name.lower().endswith(".csv"):
            for line in body.decode("utf-8", "replace").splitlines()[:3]:
                print(f"      | {line[:200]}")
    for key, frame in nse_bundle.parse_bundle(files, day).items():
        print(f"  PARSED {key}: {len(frame)} rows")
        print(frame.head(3).to_string(max_colwidth=40))
        if key == "corporate_actions" and len(frame):
            print(frame["kind"].value_counts().to_string())


# ── Entry point ──────────────────────────────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--recent", type=int, default=0)
    ap.add_argument("--weekends", type=int, default=0,
                    help="also ask for Saturdays and Sundays among the last N days "
                         "(weekend special sessions, e.g. Muhurat)")
    ap.add_argument("--backfill", type=int, default=0)
    ap.add_argument("--calendar", help="parquet whose index lists trading sessions "
                                       "(default: weekdays, less known closed days)")
    ap.add_argument("--since", default=HISTORY_START.isoformat(),
                    help="oldest trading day the backfill may reach (YYYY-MM-DD)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--screener", help="Screener store parquet, for --check")
    ap.add_argument("--max-minutes", type=float, default=None,
                    help="stop starting new days after this many minutes")
    ap.add_argument("--probe", action="append", default=[],
                    help="YYYY-MM-DD, or 'latest'; repeatable")
    ap.add_argument("--delay", type=float, default=DELAY_S)
    ap.add_argument("--save-bundles", default=None,
                    help="directory to keep each bundle fetched this run in, as "
                         "<dir>/<YYYY-MM-DD>/<member>, for a later step of the "
                         "same job (build_benchmarks --bundles)")
    ap.add_argument("--dates", default="",
                    help="YYYY-MM-DD days to collect if R2 lacks them, space- or "
                         "comma-separated; weekend special sessions included "
                         "(a Budget Sunday, a muhurat session)")
    ap.add_argument("--no-full", action="store_true",
                    help="publish Pd's rows alone, without the full bhavcopy's (S276)")
    args = ap.parse_args(argv)

    session = _StatusSession(requests.Session())

    def fetch(day):
        files = nse_bundle.fetch_bundle(day, session=session)
        if files and args.save_bundles:
            save_bundle(args.save_bundles, day, files)
        return files

    def fetch_checked(day):
        """None only for NSE's 404; any other answer without a bundle is a failed fetch (S264 C11-029)."""
        files = fetch(day)
        if files is None and session.status != 404:
            raise NotABundle(f"HTTP {session.status}" + (", not a zip" if session.status == 200 else ""))
        return files

    today = ist_now().date()
    for p in args.probe:
        if p == "latest":
            for d in recent_weekdays(5, today):
                files = fetch(d)
                if files is not None:
                    p = d.isoformat()
                    break
        probe(datetime.strptime(p, "%Y-%m-%d").date(), fetch)
        time.sleep(args.delay)
    if not (args.recent or args.weekends or args.backfill or args.check or args.dates.strip()):
        return 0

    from scripts.r2_publish import publish
    from src.storage.r2 import R2Archive, R2Config

    archive = R2Archive(R2Config.from_env())
    have = present_dates(archive)
    print(f"NSE_ARCHIVE holds {len(have)} days"
          + (f", {min(have)} to {max(have)}" if have else ""))

    # Days NSE has already been asked for and had no bundle a week later (holidays,
    # weekends): never asked again. No holiday list is needed for this: a day with no
    # bundle is "absent", and after CLOSED_AFTER_DAYS it is recorded closed.
    closed = present_dates(archive, DATASETS["closed_days"][0]) if (args.recent or args.weekends) else set()
    skip = have | closed
    days = [d for d in recent_weekdays(args.recent, today) if d not in skip] if args.recent else []
    if args.recent:
        days += [d for d in recent_announced_sessions(today) if d not in skip and d not in days]
    days += [d for d in recent_weekend_days(args.weekends, today) if d not in skip and d not in days]
    extra = [date.fromisoformat(x) for x in args.dates.replace(",", " ").split()]
    days += [d for d in extra if d not in have and d not in days]
    if args.backfill:
        since = date.fromisoformat(args.since)
        closed = present_dates(archive, DATASETS["closed_days"][0])
        cal = load_calendar(args.calendar) or weekdays(since, today - timedelta(days=1))
        known = have | closed | set(days)
        days += [d for d in backfill_dates(cal, known, args.backfill, start=since)]
        print(f"NSE_BACKFILL since {since}: {sum(1 for d in cal if d >= since and d not in known)} "
              f"days to go ({len(closed)} known closed days), {len(days)} this run")

    blocked = False
    with tempfile.TemporaryDirectory() as tmp:
        deadline = time.monotonic() + args.max_minutes * 60 if args.max_minutes else None
        stats = collect(days, fetch=fetch_checked, publish=publish, workdir=Path(tmp),
                        delay_s=args.delay, deadline=deadline, today=today,
                        fetch_full=None if args.no_full else
                        (lambda d: nse_bundle.fetch_full_bhavcopy(d, session=session)),
                        held=lambda d: archive.exists(
                            f"archive/manifests/{DATASETS['prices'][0]}/{d.isoformat()}/current.json"))
        blocked = stats["blocked"]
        print(f"NSE_COLLECT published={len(stats['published'])} "
              f"absent={len(stats['absent'])} closed={len(stats['closed'])} "
              f"failed={len(stats['failed'])} "
              f"blocked={int(blocked)} full_added={stats.get('full_added', 0)} "
              f"full_unread={len(stats.get('full_unread', []))} "
              f"held={len(stats.get('held', []))}")
        if stats.get("full_unread"):
            print("  full bhavcopy not read (add with scripts/nse_full_extra.py): "
                  + ", ".join(d.isoformat() for d in stats["full_unread"][:20]))
        if stats["absent"]:
            print("  no bundle: " + ", ".join(d.isoformat() for d in stats["absent"][:20]))

        if args.check:
            have = present_dates(archive)
            if not have:
                print("NSE_CHECK skipped: no NSE day in the archive")
            else:
                from src.storage.reader import R2DatasetReader
                newest = max(have)
                reader = R2DatasetReader(archive)
                prices = reader.read_parquet(
                    reader.resolve_current(DATASETS["prices"][0], as_of=newest.isoformat()))
                flags = run_check(prices, args.screener)
                counts = flags["check"].value_counts().to_dict() if len(flags) else {}
                print(f"NSE_CHECK {newest} flags={len(flags)} {counts}")
                if len(flags):
                    # Printed only: the R2 copy (nse/source_checks) had no reader and is retired (S224 (d)).
                    print(flags.head(40).to_string(index=False))

    if blocked:
        print("::warning::NSE refused this runner; the rest resumes on the next run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
