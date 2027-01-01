"""BSE's daily bhavcopy, 2008 to today, as one table.

BSE is the second exchange for the same stocks, so it can say whether a day
NSE has no row for was a day the stock did not trade at all or only a day NSE
did not publish it (scripts/audit_gaps_against_bse.py).

    python scripts/bse_bhavcopy.py --mode download --out data_cache/bse_raw
    python scripts/bse_bhavcopy.py --mode build --raw data_cache/bse_raw --out data_cache/bse_daily.parquet

Two file formats, both public, both need a browser-like User-Agent and the
BhavCopy page as Referer (without them BSE answers with an HTML page):

  EQ<DDMMYY>_CSV.ZIP                              2008-01-01 to 2024-07-05
  BhavCopy_BSE_CM_0_0_0_<YYYYMMDD>_F_0000.CSV     2024-07-05 onward (UDiFF)

An HTML answer means the day has no file in that format. 20 sessions between
June 2008 and January 2010 have none in either (NSE traded normally on all of
them); the audit treats them as unknown, not as "BSE closed". The old format
carries no ISIN (the UDiFF one does, from 2024); the BSE scrip code (SC_CODE,
FinInstrmId) is the key that is stable throughout.

Three refusals (exit 1), because the weekly refresh (bse_daily.yml) starts after
the published table's last day, so a session left out is never asked again
(S264 C10-016):
  download  more than MAX_NO_FILE_RUN days in a row, from February 2010, that
            NSE could have traded and BSE answered with no file: that is BSE
            serving a block page, not BSE having no file;
  build     a downloaded file that does not parse: nothing is written;
  build     a weekday NSE traded, from February 2010, inside the range the run
            adds, with no BSE file (lost_sessions): BSE served a page for it
            (1 to MAX_NO_FILE_RUN in a row pass the download), and the next run
            would start after it. Nothing is written, so the next run asks again.

Before the monthly copy goes to R2, the table is compared with R2's newest copy, not the release's (user, 28 Dec 2026):
    python scripts/bse_bhavcopy.py --mode check --out bse_daily.parquet --base r2/bse_daily.parquet
A lost session, a session with fewer rows, or old closes that changed on more than CHANGED_SESSIONS of the sessions stops
the run (exit 1): the three copies R2 keeps are then all older, and good.

Columns of the table: date, code, name, group, open, high, low, close,
prev_close, trades, shares, value (rupees), isin (2024 onward only).
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import glob
import os
import subprocess
import time
import zipfile

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # src/ (http_headers), however the script is started
from src.core.http_headers import BSE_REFERER, curl_args  # noqa: E402
from src.loaders.nse_calendar import announced_sessions, covers, not_a_session  # noqa: E402

HEADERS = curl_args(BSE_REFERER)
BASE = "https://www.bseindia.com/download/BhavCopy/Equity/"
LAST_LEGACY_DAY = pd.Timestamp("2024-07-05")
# BSE's own no-file days end in January 2010. Since then the longest run of weekdays with no NSE session is three
# (2, 3 and 6 Oct 2014: Gandhi Jayanti, Dussehra, Bakri Id; data/benchmarks.csv), so a longer run with no file is
# BSE refusing us.
NO_FILE_CHECK_FROM = pd.Timestamp("2010-02-01")
MAX_NO_FILE_RUN = 3
# A full re-read from BSE may bring a corrected file or two; a table that differs on more of its old sessions is damaged.
CHANGED_SESSIONS = .001
# NSE's own record of the days it traded: its index levels, one row a session.
NSE_SESSIONS = ROOT / "data" / "benchmarks.csv"


def _get(url: str, dest: str) -> bool | None:
    """True: saved. False: BSE has no file for the day. None: the request failed."""
    for attempt in range(3):
        r = subprocess.run(["curl", "-sS", "-m", "90", *HEADERS, "-o", dest + ".tmp", "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout.strip() == "200" and os.path.exists(dest + ".tmp"):
            with open(dest + ".tmp", "rb") as f:
                head = f.read(5)
            is_file = head[:2] == b"PK" if dest.endswith(".zip") else head[:4] != b"<!DO" and head[:5] != b"<html"
            if is_file and os.path.getsize(dest + ".tmp") > 5000:
                os.replace(dest + ".tmp", dest)
                return True
            os.remove(dest + ".tmp")
            return False
        time.sleep(2 * (attempt + 1))
    return None


def fetch_day(day: pd.Timestamp, out: str) -> str:
    legacy = os.path.join(out, f"EQ{day:%d%m%y}.zip")
    udiff = os.path.join(out, f"U{day:%Y%m%d}.csv")
    if os.path.exists(legacy) or os.path.exists(udiff):
        return "cached"
    if day <= LAST_LEGACY_DAY and _get(f"{BASE}EQ{day:%d%m%y}_CSV.ZIP", legacy):
        return "legacy"
    got = _get(f"{BASE}BhavCopy_BSE_CM_0_0_0_{day:%Y%m%d}_F_0000.CSV", udiff)
    return "udiff" if got else ("none" if got is False else "error")


def sessions(start: str, end: str, calendar: str | None) -> list[pd.Timestamp]:
    """NSE's sessions when a long-price file is given (BSE's are the same but for a few days), else every weekday and
    the weekend sessions the exchanges announced (F98: 8 Nov 2026 was never asked for)."""
    if calendar:
        idx = pd.read_parquet(calendar).index
        days = [d for d in idx if pd.Timestamp(start) <= d <= pd.Timestamp(end)]
    else:
        days = sorted({*pd.bdate_range(start, end), *weekend_sessions(start, end)})
    return days


def weekend_sessions(start, end) -> list[pd.Timestamp]:
    """The Saturdays and Sundays from `start` to `end` that were announced as sessions (a Budget, a Muhurat)."""
    return [d for d in map(pd.Timestamp, announced_sessions())
            if d.weekday() >= 5 and pd.Timestamp(start) <= d <= pd.Timestamp(end)]


def missed_weekend_sessions(base: Path | str, end) -> list[pd.Timestamp]:
    """Announced weekend sessions inside the table `base` that it lacks: the weekly run asks for them again."""
    have = pd.DatetimeIndex(pd.read_parquet(base, columns=["date"])["date"].unique()).normalize()
    return [d for d in weekend_sessions(max(have.min(), NO_FILE_CHECK_FROM), min(have.max(), pd.Timestamp(end)))
            if d not in have]


def no_file_runs(status: pd.Series) -> list[list[pd.Timestamp]]:
    """Runs of days, from NO_FILE_CHECK_FROM, that NSE could have traded (src/loaders/nse_calendar.py) and BSE
    answered with no file; a day NSE cannot have traded neither counts nor breaks a run."""
    runs, run = [], []
    for d, s in status.sort_index().items():
        if d < NO_FILE_CHECK_FROM or not_a_session(d):
            continue
        if s == "none":
            run.append(d)
        elif run:
            runs.append(run)
            run = []
    return runs + [run] if run else runs


def nse_weekday_sessions(start: pd.Timestamp, end: pd.Timestamp, path: Path | str = NSE_SESSIONS) -> list[pd.Timestamp]:
    """The weekdays from `start` to `end` that NSE traded: the days of `path` (data/benchmarks.csv) up to its last
    one, then the weekdays NSE's holiday list calls sessions (none in a year it does not cover). Weekend sessions
    are left out: missed_weekend_sessions asks for one again each week, so none is lost for good."""
    held = pd.DatetimeIndex(pd.read_csv(path, usecols=[0], index_col=0, parse_dates=True).index).normalize()
    last = held.max()
    known = {d for d in held if start <= d <= end and d.weekday() < 5}
    after = {d for d in pd.bdate_range(max(start, last + pd.Timedelta(days=1)), end)
             if covers(d.year) and not not_a_session(d)}
    return sorted(known | after)


def lost_sessions(new_days, start: pd.Timestamp | None, path: Path | str = NSE_SESSIONS) -> list[pd.Timestamp]:
    """NSE weekday sessions, from NO_FILE_CHECK_FROM, between `start` (the day after the table being extended, or
    the first day read) and the last day read, that no file read covers. The next run starts after the last day
    read, so each would be left out for good (S264 C10-016). Every NSE session from February 2010 to 24 Dec 2026
    is in BSE's table but the Sunday Muhurat session of 8 Nov 2026, not asked for until F98."""
    days = pd.DatetimeIndex(sorted(set(pd.to_datetime(list(new_days))))).normalize()
    if days.empty:
        return []
    first = max(start if start is not None else days.min(), NO_FILE_CHECK_FROM)
    have = set(days)
    return [d for d in nse_weekday_sessions(first, days.max(), path) if d not in have]


def download(args: argparse.Namespace) -> None:
    os.makedirs(args.out, exist_ok=True)
    days = sessions(args.start, args.end, args.calendar)
    if getattr(args, "base", None) and os.path.exists(args.base):
        days = sorted({*days, *missed_weekend_sessions(args.base, args.end)})
    with cf.ThreadPoolExecutor(args.workers) as ex:
        status = dict(zip(days, ex.map(lambda d: fetch_day(d, args.out), days)))
    s = pd.Series(status)
    s.to_csv(os.path.join(args.out, "status.csv"))
    print(s.value_counts().to_dict())
    print("days with no BSE file:", ", ".join(f"{d:%Y-%m-%d}" for d in s[s == "none"].index) or "none")
    long_runs = [r for r in no_file_runs(s) if len(r) > MAX_NO_FILE_RUN]
    if long_runs:
        print("::error::BSE answered with no file on " + "; ".join(
            f"{len(r)} sessions in a row, {r[0]:%d %b %Y} to {r[-1]:%d %b %Y}" for r in long_runs)
            + f" (more than {MAX_NO_FILE_RUN} means BSE served a page instead of the files); nothing to publish")
        raise SystemExit(1)


def read_file(path: str) -> pd.DataFrame:
    name = os.path.basename(path)
    if name.startswith("EQ"):
        day = pd.to_datetime(name[2:8], format="%d%m%y")
        z = zipfile.ZipFile(path)
        x = pd.read_csv(z.open(z.namelist()[0]), on_bad_lines="skip")   # EQ291221 has a malformed row
        x.columns = [c.strip() for c in x.columns]
        return pd.DataFrame({
            "date": day, "code": x.SC_CODE.astype("int64"), "name": x.SC_NAME.astype(str).str.strip(),
            "group": x.SC_GROUP.astype(str).str.strip(), "open": x.OPEN, "high": x.HIGH, "low": x.LOW,
            "close": x.CLOSE, "prev_close": x.PREVCLOSE, "trades": x.NO_TRADES, "shares": x.NO_OF_SHRS,
            "value": x.NET_TURNOV, "isin": None})
    day = pd.to_datetime(name[1:9], format="%Y%m%d")
    x = pd.read_csv(path)
    x.columns = [c.strip() for c in x.columns]
    return pd.DataFrame({
        "date": day, "code": x.FinInstrmId.astype("int64"), "name": x.FinInstrmNm.astype(str).str.strip(),
        "group": x.SctySrs.astype(str).str.strip(), "open": x.OpnPric, "high": x.HghPric, "low": x.LwPric,
        "close": x.ClsPric, "prev_close": x.PrvsClsgPric, "trades": x.TtlNbOfTxsExctd, "shares": x.TtlTradgVol,
        "value": x.TtlTrfVal, "isin": x.ISIN.astype(str).str.strip()})


def extend(base: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """The table `base` with `new`'s sessions added; a session in both takes `new`'s rows.

    The weekly refresh (bse_daily.yml) downloads only the sessions after the
    published table's last and extends it, so the table never has to be rebuilt
    from 4,600 files again. It never loses a session the base had.
    """
    if base is None or base.empty:
        return new.reset_index(drop=True)
    if new.empty:
        return base.reset_index(drop=True)
    base = base[~pd.to_datetime(base["date"]).isin(set(pd.to_datetime(new["date"])))].copy()
    new = new.copy()
    cols = list(dict.fromkeys([*base.columns, *new.columns]))
    for f in (base, new):                               # one dtype across the two parts
        f["date"] = pd.to_datetime(f["date"]).astype("datetime64[ns]")
        for c in ("group", "name", "isin"):
            if c in f:
                f[c] = f[c].astype(object)
    out = pd.concat([base.reindex(columns=cols), new.reindex(columns=cols)], ignore_index=True)
    return out.sort_values(["date", "code"], kind="stable").reset_index(drop=True)


def build(args: argparse.Namespace) -> None:
    frames, failed = [], []
    for path in sorted(glob.glob(os.path.join(args.raw, "*"))):
        if not os.path.basename(path).startswith(("EQ", "U")):
            continue
        try:
            frames.append(read_file(path))
        except Exception as exc:   # read every file, so the refusal below names all the bad ones at once
            failed.append((os.path.basename(path), str(exc)[:80]))
    if failed:
        # A day left out is never asked again (the next run starts after the table's last day), so write nothing.
        print(f"::error::{len(failed)} BSE files did not parse, nothing written: {failed}")
        raise SystemExit(1)
    table = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    base = pd.read_parquet(args.base) if args.base else None
    if not table.empty:
        start = None if base is None or base.empty else pd.to_datetime(base["date"]).max() + pd.Timedelta(days=1)
        lost = lost_sessions(table["date"].unique(), start, getattr(args, "sessions", None) or NSE_SESSIONS)
        if lost:
            print(f"::error::{len(lost)} NSE sessions have no BSE file, nothing written: "
                  + ", ".join(f"{d:%Y-%m-%d}" for d in lost)
                  + " (BSE served a page; the next run starts after the last day read, so it would never ask again)")
            raise SystemExit(1)
    if base is not None:
        before = base["date"].nunique()
        table = extend(base, table)
        print(f"extended {args.base}: {before} sessions -> {table['date'].nunique()}")
    table["group"] = table["group"].astype(str).astype("category")
    table.to_parquet(args.out, index=False, compression="zstd")
    print(f"{len(table):,} rows, {table.date.nunique()} days, {table.code.nunique()} codes, "
          f"{table.date.min():%Y-%m-%d} to {table.date.max():%Y-%m-%d}")


def faults(new: pd.DataFrame, old: pd.DataFrame) -> list[str]:
    """What is wrong with `new` against the last good copy: `old`'s sessions must all be there, as full, with the same closes."""
    def by_day(d: pd.DataFrame) -> pd.DataFrame:
        return d.groupby("date")["close"].agg(["size", "count", "sum"])

    n, o = by_day(new), by_day(old)
    if o.empty:
        return ["the copy it is compared with is empty"]
    out, days = [], lambda x: ", ".join(str(d.date()) for d in x[:5]) + (" ..." if len(x) > 5 else "")
    lost = o.index.difference(n.index)
    if len(lost):
        out.append(f"{len(lost)} sessions lost: {days(lost)}")
    both = o.index.intersection(n.index)
    n, o = n.loc[both], o.loc[both]
    fewer = both[(n["size"] < o["size"]) | (n["count"] < o["count"])]
    if len(fewer):
        out.append(f"{len(fewer)} sessions with fewer rows or closes: {days(fewer)}")
    changed = both[(n["sum"] - o["sum"]).abs() > .005 + 1e-9 * o["sum"].abs()]
    if len(changed) > CHANGED_SESSIONS * len(o):
        out.append(f"closes changed on {len(changed)} of {len(o)} old sessions: {days(changed)}")
    return out


def check(args: argparse.Namespace) -> None:
    new, old = (pd.read_parquet(p, columns=["date", "close"]) for p in (args.out, args.base))
    bad = faults(new, old)
    if bad:
        raise SystemExit("::error::Not copied to R2, the last good copy stays: " + "; ".join(bad))
    print(f"every session of the last copy is there, unchanged: {old['date'].nunique()} of now {new['date'].nunique()}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mode", choices=["download", "build", "check"], required=True)
    ap.add_argument("--out", required=True, help="download: the folder for the raw files; build: the parquet file; check: the table to be copied")
    ap.add_argument("--raw", help="build: the folder the download wrote")
    ap.add_argument("--base", help="an earlier table: build extends it with the sessions in --raw; download "
                    "also asks for announced weekend sessions it lacks; check: the last good copy")
    ap.add_argument("--sessions", default=str(NSE_SESSIONS),
                    help="build: NSE's sessions (a CSV indexed by date), to find a session with no BSE file")
    ap.add_argument("--start", default="2008-01-01")
    ap.add_argument("--end", default=str(pd.Timestamp.today().date()))
    ap.add_argument("--calendar", help="nse_long_close.parquet: use its sessions instead of every weekday")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    if args.mode == "build":
        if not args.raw:
            ap.error("--mode build needs --raw")
        build(args)
    elif args.mode == "check":
        if not args.base:
            ap.error("--mode check needs --base")
        check(args)
    else:
        download(args)


if __name__ == "__main__":
    main()
