"""Build and extend data/benchmarks.csv (Nifty 500, Nifty 50) without Yahoo.

    python scripts/build_benchmarks.py --seed      # Screener history, then NSE days
    python scripts/build_benchmarks.py --update    # NSE days since the last row
    python scripts/build_benchmarks.py --seed --ss --nse-days 0
                                                   # SS' whole daily history
    python scripts/build_benchmarks.py --backfill-from 2021-10-01 --nse-days 400
                                                   # weekdays the file lacks (weekly era)
    python scripts/build_benchmarks.py --kaggle nse_kaggle_raw/Datasets/INDEX --nse-days 0
                                                   # daily history back to 1999
    python scripts/build_benchmarks.py --nse-history --nse-days 0
                                                   # NSE's own closes from 21 Feb 2012 (S168)
    python scripts/build_benchmarks.py --audit     # check the file (audit()); daily_sync runs it nightly

NSE's daily bundle (the index rows of Pd<ddmmyy>.csv) is the record. SS'
index chart (daily, back to the index's start) and Screener's fill what NSE
does not give: the seed's older history, which
Screener serves weekly beyond its last year, and any recent session NSE
refuses. An NSE row always replaces a Screener row for the same date.

--nse-days bounds how many NSE bundles one run asks for (one request each,
DELAY_S apart). Days NSE has no bundle for are holidays and are skipped.
See src/loaders/benchmark_store.py.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

from src.core.market_time import ist_now
from src.loaders import benchmark_store as bs
from src.loaders import nse_bundle
from src.loaders.nse_history import weekdays as nse_weekdays

DELAY_S = 1.5
SEED_DAYS = 1825  # Screener's chart window for the seed (weekly beyond a year)


def screener_rows(days: int, session: requests.Session | None = None) -> pd.DataFrame:
    """Both indices from Screener's charts, as benchmark rows."""
    from src.loaders.screener_loader import fetch_series, resolve_id

    session = session or requests.Session()
    cols = {}
    for column, slug in bs.SCREENER_IDS.items():
        cid = resolve_id(slug, session)
        got = fetch_series(cid, session, days=days) if cid else None
        if got is not None:
            close = got[0].dropna()
            close.index = pd.DatetimeIndex(close.index).normalize()
            cols[column] = close[~close.index.duplicated(keep="last")]
    if not cols:
        return pd.DataFrame(columns=bs.FIELDS[1:])
    frame = pd.DataFrame(cols).dropna(how="all")
    frame.index.name = "date"
    frame["source"] = "screener"
    return frame


def ss_rows(pages: int | None = None) -> pd.DataFrame:
    """Both indices from SS, daily (pages=None: back to the index's start)."""
    from src.loaders import ss_prices

    cols = {}
    for i, (column, symbol) in enumerate(bs.SS_IDS.items()):
        if i:
            time.sleep(ss_prices.DELAY_S)
        rows, _ = ss_prices.fetch_history(symbol, pages)
        if ss_prices.quality_problems(rows):
            continue
        cols[column] = pd.Series(rows["close"].astype(float).values,
                                 index=pd.DatetimeIndex(pd.to_datetime(rows["date"])))
    if not cols:
        return pd.DataFrame(columns=bs.FIELDS[1:])
    frame = pd.DataFrame(cols).dropna(how="all")
    frame.index.name = "date"
    frame["source"] = "ss"
    return frame


def kaggle_rows(directory) -> pd.DataFrame:
    """Both indices from the Kaggle dataset's INDEX folder (NIFTY 500.csv, NIFTY 50.csv)."""
    from pathlib import Path

    cols = {}
    for column, name in (("nifty500", "NIFTY 500"), ("nifty50", "NIFTY 50")):
        path = Path(directory) / f"{name}.csv"
        if not path.exists():
            continue
        raw = pd.read_csv(path)
        raw.columns = [c.strip().lower() for c in raw.columns]
        s = pd.Series(pd.to_numeric(raw["close"], errors="coerce").values,
                      index=pd.DatetimeIndex(pd.to_datetime(raw["date"])).normalize())
        cols[column] = s[~s.index.duplicated(keep="last")].dropna()
    if not cols:
        return pd.DataFrame(columns=bs.FIELDS[1:])
    frame = pd.DataFrame(cols).dropna(subset=["nifty500"]) if "nifty500" in cols else pd.DataFrame(cols)
    frame.index.name = "date"
    frame["source"] = "kaggle"
    return frame


def nse_rows(days: list[date], *, fetch=nse_bundle.fetch_bundle, sleep=time.sleep,
             log=print) -> pd.DataFrame:
    """One row per day NSE published, from the bundle's index rows."""
    rows = {}
    session = requests.Session()
    for i, day in enumerate(days):
        if i:
            sleep(DELAY_S)
        try:
            files = fetch(day, session)
        except nse_bundle.NSEBlocked as exc:
            log(f"NSE refused ({exc}); stopping after {len(rows)} days")
            break
        except Exception as exc:  # noqa: BLE001  one bad day must not end the run
            log(f"{day}: {type(exc).__name__}")
            continue
        if (i + 1) % 50 == 0:
            log(f"  {i + 1}/{len(days)} days asked, {len(rows)} sessions so far")
        if not files:
            continue  # a holiday, or not published yet
        body = nse_bundle.member(files, "pd")
        if body is None:
            continue
        closes = bs.index_closes(nse_bundle.parse_prices(body, day))
        if closes:
            rows[pd.Timestamp(day)] = closes
    frame = pd.DataFrame.from_dict(rows, orient="index", columns=bs.FIELDS[1:3])
    frame.index.name = "date"
    frame["source"] = "nse"
    return frame.dropna(how="all", subset=bs.FIELDS[1:3])


def bundle_reader(directory, fetch=nse_bundle.fetch_bundle):
    """Read a day's bundle from `directory` when it holds one; ask NSE otherwise.

    TODO C8: in one `daily_sync` run, `nse_collect --recent 3` downloads the
    newest PR bundle and this script downloaded it again minutes later. With
    `--save-bundles`/`--bundles` pointed at the same directory the zip is asked
    for once a run; a day the collector did not fetch (R2 already had it, NSE
    had none) is still asked for here, exactly as before.
    """
    from pathlib import Path

    root = Path(directory)

    def _fetch(day, session=None, *a, **kw):
        folder = root / day.isoformat()
        if folder.is_dir():
            files = {p.name: p.read_bytes() for p in sorted(folder.iterdir()) if p.is_file()}
            if nse_bundle.member(files, "pd") is not None:
                print(f"  {day}: bundle read from {folder} (already fetched this run)")
                return files
        return fetch(day, session, *a, **kw)

    return _fetch


# Every weekday from `start` to `end` inclusive: nse_history's, one copy (S264 C02-017).
weekdays_between = nse_weekdays


def settled_only(frame: pd.DataFrame, now=None) -> pd.DataFrame:
    """Drop Screener rows for a session not yet settled (S251, 1 Dec 2026).

    Screener's chart carries the day's moving price during market hours. On 1 Dec a daily sync dispatched by
    hand at 11:25 IST (run 46586553605) stored Nifty 50 25,898.60 as 1 Dec's close. The catch-up (S248) and the
    owner's button (S249) can start it in market hours too, so the rule must hold whenever it runs. A row is
    a close only once its session has settled (market_time.session_is_complete); NSE's rows are closes by
    construction and are kept. An earlier run's unsettled Screener row goes too, so a later run cleans it.
    build_benchmark_indices.py has kept the same rule since 20 Nov."""
    from src.core.market_time import session_is_complete

    if frame.empty:
        return frame
    keep = [not (src == "screener" and not session_is_complete(d.date(), now=now))
            for d, src in zip(frame.index, frame["source"])]
    return frame[keep]


def days_to_ask(frame: pd.DataFrame, today: date, limit: int) -> list[date]:
    """The NSE days this run asks for, oldest first, at most `limit` (S264 C10-021).

    Every weekday after the newest NSE row, and every earlier weekday of the last `limit` weekdays' span that
    has no row at all and NSE's holiday list does not rule out. Only the days after the newest NSE row were
    asked: a weekday whose request raised was never asked again once a later day came in, and after a stall
    longer than `limit` weekdays only the newest were asked, so the older ones were skipped for good. Oldest
    first, a stall is filled a run at a time. A row from another source (Screener's daily year) is a close for
    its date, as --backfill-from has it, so its date is not asked.
    """
    from src.loaders.nse_calendar import not_a_session

    if not limit:
        return []
    last_nse = frame.index[frame["source"] == "nse"].max() if len(frame) else None
    last = None if last_nse is None or pd.isna(last_nse) else last_nse.date()
    since = today - timedelta(days=limit * 7 // 5 + 7)
    after = weekdays_between(last + timedelta(days=1), today) if last else weekdays_between(since, today)
    have = set(frame.index.date)
    holes = [d for d in weekdays_between(since, last) if d not in have and not not_a_session(d)] if last else []
    return sorted(set(after) | set(holes))[:limit]


def unreadable(path: Path) -> bool:
    """Whether `path` is on disk with rows that bs.read() could not use: cut off or corrupt, not absent."""
    if not path.exists():
        return False
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return sum(1 for line in fh if line.strip()) > 1
    except OSError:
        return True


def write_guarded(frame: pd.DataFrame, start: pd.DataFrame, path: Path | None = None) -> bool:
    """Write `frame` over the file unless it lacks a date the file held (S264 C10-020).

    `start` is what the file held when the run began, less the rows the run rightly drops (an unsettled
    Screener row). The file was replaced with a plain write of whatever the run held: from an empty start
    (a file read() could not use) `--update` would put about a year of rows over daily history from 1999.
    Written beside the file and then put in place, so an interrupted run leaves it whole.
    """
    path = path or bs.FILE
    lost = start.index.difference(frame.index)
    if len(lost):
        print(f"::error::{path.name} not written: this run's rows lack {len(lost)} of the {len(start)} dates on "
              f"file (from {lost.min():%Y-%m-%d} to {lost.max():%Y-%m-%d}); the file is kept as it was.")
        return False
    tmp = path.with_name(path.name + ".tmp")
    bs.write(frame, tmp)
    os.replace(tmp, path)
    return True


# The audit's rules (S264 T02-012, moved from tests/test_no_yahoo_price_source.py): the unit suite runs on every
# commit, old ones too, so it can judge the code but not the file the sync has just written.
FIRST_DAY = pd.Timestamp("2009-01-02")   # daily from here, before the first ranking (January 2010)
STALE_SESSIONS = 3                       # data_catchup holds the file to the newest settled session; this is
                                         # the backstop when neither the sync nor the catch-up has brought it


def audit(frame: pd.DataFrame, today: date) -> list[str]:
    """What is wrong with the benchmark file, one line each; [] when nothing is.

    Daily for the last year (the 200-day regime average) and for the last five years (no gap longer than a
    long weekend), daily through 2009 from its first session, some rows from NSE, and the last row within
    STALE_SESSIONS NSE sessions of `today` (India's date; `datasets.sessions_between`, the count the catch-up
    uses). Run on every sync by `--audit` (daily_sync.yml)."""
    from src.core.datasets import sessions_between

    if frame.empty or "nifty500" not in frame:
        return ["the file is missing or unreadable"]
    n500 = frame["nifty500"].dropna()
    if n500.empty:
        return ["no Nifty 500 close"]
    last = n500.index[-1]
    problems = []
    last_year = n500[n500.index >= last - pd.DateOffset(years=1)]
    if len(last_year) < 200:
        problems.append(f"{len(last_year)} rows in the year to {last:%d %b %Y}; the 200-day regime average "
                        "needs a daily year (200 or more)")
    gaps = n500[n500.index >= last - pd.DateOffset(years=5)].index.to_series().diff().dt.days
    if gaps.max() > 6:
        problems.append(f"a gap of {int(gaps.max())} days to {gaps.idxmax():%d %b %Y} in the last five years "
                        "(longer than a long weekend)")
    if n500.index[0] > FIRST_DAY:
        problems.append(f"starts {n500.index[0]:%d %b %Y}, after {FIRST_DAY:%d %b %Y}")
    if (n500.index.year == 2009).sum() < 240:
        problems.append(f"{int((n500.index.year == 2009).sum())} rows in 2009; daily is 240 or more")
    if not (frame["source"] == "nse").any():
        problems.append("no row from NSE")
    behind = sessions_between(last, pd.Timestamp(today))
    if behind > STALE_SESSIONS:
        problems.append(f"ends {last:%d %b %Y}, {behind} NSE sessions before {today:%d %b %Y} "
                        f"(the audit allows {STALE_SESSIONS})")
    return problems


def lag_warning(frame: pd.DataFrame, now=None) -> str | None:
    """What to warn of when the file misses a settled session but is not past STALE_SESSIONS (S310 F20), else None.

    `audit` names a file more than STALE_SESSIONS sessions behind. Under that, an NSE refusal and a failed
    Screener top-up printed plain lines, which the green-run alert does not read, so a file one to three
    sessions short passed silently: on 1-5 Jan that is the window the freeze needs 31 Dec's Nifty 500 close in.
    The session due is the newest one whose files have settled (screener_catchup.target_session, the catch-up's).
    """
    from scripts.screener_catchup import target_session
    from src.core.datasets import sessions_between

    n500 = frame["nifty500"].dropna() if not frame.empty and "nifty500" in frame else pd.Series(dtype=float)
    due = target_session(now, weekdays_if_unknown=True)
    if n500.empty or due is None:
        return None
    last = n500.index[-1]
    behind = sessions_between(last, pd.Timestamp(due))
    if not 0 < behind <= STALE_SESSIONS:
        return None
    return (f"ends {last:%d %b %Y}, {behind} NSE session{'s' if behind > 1 else ''} short of {due:%d %b %Y}, "
            f"whose close has settled: NSE did not give it and Screener's top-up did not bring it (read the "
            f"benchmark step's log); the audit fails past {STALE_SESSIONS}")


NSE_HISTORY = bs.FILE.parent / "nse_indices_history.parquet"
NSE_HISTORY_KEYS = {"nifty500": "nifty_500", "nifty50": "nifty_50"}


def nse_history_rows(path=NSE_HISTORY) -> pd.DataFrame:
    """Both indices from NSE's own daily index file (S168: every index from 21 Feb 2012), as "nse" rows.

    A date is taken only when NSE gives both closes and neither is derived, so a
    row never mixes sources or leaves a column empty."""
    h = pd.read_parquet(path, columns=["date", "key", "close", "derived"])
    h = h[h["key"].isin(NSE_HISTORY_KEYS.values()) & ~h["derived"].astype(bool)]
    wide = h.pivot_table(index="date", columns="key", values="close", aggfunc="last")
    wide = wide.rename(columns={v: k for k, v in NSE_HISTORY_KEYS.items()})
    wide = wide.reindex(columns=list(NSE_HISTORY_KEYS)).dropna()
    wide.index = pd.DatetimeIndex(wide.index).normalize()
    wide.index.name = "date"
    wide["source"] = "nse"
    return wide


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", action="store_true", help="start from Screener's history")
    ap.add_argument("--ss", action="store_true",
                    help="add SS' daily index history (whole history with --seed)")
    ap.add_argument("--update", action="store_true", help="add the NSE days since the last row")
    ap.add_argument("--kaggle", default=None,
                    help="the Kaggle dataset's INDEX folder: daily closes back to 1999 for dates the file lacks")
    ap.add_argument("--nse-history", action="store_true",
                    help="NSE's own closes from data/nse_indices_history.parquet (from 21 Feb 2012) "
                         "replace the other sources' on those dates")
    ap.add_argument("--backfill-from", type=date.fromisoformat, default=None,
                    help="also ask NSE for weekdays from this date that have no row "
                         "(Screener's older history is weekly), newest first")
    ap.add_argument("--nse-days", type=int, default=30,
                    help="most NSE bundles to request this run (default 30)")
    ap.add_argument("--bundles", default=None,
                    help="directory of bundles already fetched by this job "
                         "(nse_collect --save-bundles): a day found there is not "
                         "downloaded again")
    ap.add_argument("--audit", action="store_true",
                    help="audit the file only (audit()): one ::warning:: per problem, exit 1 when there is one")
    args = ap.parse_args(argv)
    if args.audit:
        on_file, now = bs.read(bs.FILE), ist_now()
        problems = audit(on_file, now.date())
        for problem in problems:
            print(f"::warning::{bs.FILE.name}: {problem}")
        # One to three sessions short is not a failure of the audit, but it is said where the alert reads it.
        if lag := lag_warning(on_file, now):
            print(f"::warning::{bs.FILE.name}: {lag}")
        if not problems:
            print(f"{bs.FILE.name}: audit passed")
        return 1 if problems else 0
    nse_fetch = bundle_reader(args.bundles) if args.bundles else nse_bundle.fetch_bundle
    if not (args.seed or args.update or args.backfill_from or args.ss or args.kaggle or args.nse_history):
        ap.error("pass --seed, --update, --backfill-from, --ss, --kaggle, --nse-history or --audit")

    frame = bs.read(bs.FILE)
    if frame.empty and unreadable(bs.FILE):
        print(f"::error::{bs.FILE.name} has rows but none could be read (cut off or corrupt); nothing is "
              f"written over it. Restore it from git and run again.")
        return 1
    start = frame                     # what the file held: no date of it may be lost (S264 C10-020)
    before = len(frame)
    if args.seed:
        frame = bs.merge(frame, screener_rows(SEED_DAYS))
        frame = bs.merge(frame, screener_rows(365))  # daily for the last year
    if args.kaggle:
        frame = bs.merge(frame, kaggle_rows(args.kaggle))
    if args.nse_history:
        frame = bs.merge(frame, nse_history_rows())
    if args.ss:
        try:
            frame = bs.merge(frame, ss_rows(None if args.seed else 1))
        except Exception as exc:  # noqa: BLE001  NSE and Screener still serve
            print(f"SS skipped: {type(exc).__name__}: {exc}")
    today = ist_now().date()
    days = days_to_ask(frame, today, args.nse_days)
    if days:
        frame = bs.merge(frame, nse_rows(days, fetch=nse_fetch))
    if args.backfill_from:
        # Weekdays with no row at all: a Screener row (daily for its last year,
        # Fridays before) already carries the right close for its date.
        have = set(frame.index.date)
        gaps = [d for d in weekdays_between(args.backfill_from, today) if d not in have]
        gaps = sorted(gaps, reverse=True)[: args.nse_days]
        print(f"Backfill: {len(gaps)} weekdays with no row, newest first")
        if gaps:
            frame = bs.merge(frame, nse_rows(sorted(gaps), fetch=nse_fetch))
            if not write_guarded(frame, start):  # keep what was fetched even if a later step fails
                return 1
    if args.update and not args.seed:
        # Anything NSE did not give (a refusal, a late bundle) from Screener's
        # last year; an NSE row for the same date still wins.
        try:
            now = ist_now()
            frame = settled_only(frame, now=now)
            start = settled_only(start, now=now)     # an unsettled row on file goes rightly
            recent = settled_only(screener_rows(365), now=now)
            newest = frame.index.max() if len(frame) else None
            if newest is not None:
                recent = recent[recent.index > newest]
            frame = bs.merge(frame, recent)
        except Exception as exc:  # noqa: BLE001
            print(f"Screener top-up skipped: {type(exc).__name__}")
    if frame.empty:
        print("::error::no benchmark rows from NSE or Screener")
        return 1
    if not write_guarded(frame, start):
        return 1
    counts = frame["source"].value_counts()
    print(f"BENCHMARKS rows={len(frame)} (+{len(frame) - before}) "
          + " ".join(f"{k}={int(counts.get(k, 0))}" for k in bs.SOURCE_RANK)
          + f" first={frame.index.min().date()} last={frame.index.max().date()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
