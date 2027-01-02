#!/usr/bin/env python3
"""Refuse to publish a long NSE price file that is smaller than the one it replaces.

    python scripts/check_long_publish.py --new data_cache/nse_long --old published/

Owner, 2026-10-07: the data built over weeks must not be lost to a bad run.
`nse_long_prices.yml` uploads with --clobber, so a build that read fewer
sessions (an R2 read failing, a dispatch with a later `since`) would replace
the full file. Run before the upload; exit 1 refuses it.

All four files the publish replaces must be in --old (the close and value
files, the raw and actions packs), unless --first-build says there is nothing
published yet. The workflow fills --old with `gh release download ... || echo`,
so a failed download used to leave --old without the file, and the check on it
passed; the value file and the actions pack were not downloaded at all
(S264 C10-043; owner, 4 Dec 2026: the size step downloads them too).

Checks, new against old:
  the close file starts on the same first session or earlier, and ends no earlier;
  it holds at least as many sessions, and symbols to within SYMBOL_SLACK;
  the raw pack holds at least as many rows and sessions;
  the value file holds as many sessions and symbols, the actions pack as many rows.

--ohlcv checks nse_long_ohlcv.parquet instead (S338), or the file named with it, in a step of its own: that file is held back
alone and never holds up the closes. It must hold every session of the build's close file, at least as many sessions as
the published one, and as many rows and stocks to within SYMBOL_SLACK; every year needs an open on OPEN_SHARE of its rows (a pack written before S338 has none,
so it is not published until every session has been read again); and no bar's high may be under its low.

--history checks the one price file instead, 1997 to date (S342, scripts/build_price_history.py), also in a step of its own: the
close and value files must be of one build and hold every session of the build's close file, no fewer sessions and prices than the
published ones, and as many companies to within SYMBOL_SLACK. And every close of the long file must stand in it unchanged, to the last
bit: so what the Saturday audits find of the long file is true of this one, from its first session of 2008 on.

With --require-bse (the nightly build, S310 F22), the build's report must also say it read BSE's
table: the gaps NSE's files leave are filled from it (src/loaders/bse_fill.py), and a failed
download left them empty in a file of the same shape, which the nightly, running no audit,
published. The night keeps the published file instead.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # src, for the one price file's footer

OHLCV = "nse_long_ohlcv.parquet"
OPEN_SHARE = 0.99            # Aug 1997 to 2009: at least 0.9986 of a year's rows; 2008 to date: all of them
CLOSE, PACK = "nse_long_close.parquet", "nse_raw_pack.parquet"
VALUE, ACTIONS = "nse_long_value.parquet", "nse_actions_pack.parquet"
REQUIRED_OLD = (CLOSE, PACK, VALUE, ACTIONS)
SYMBOL_SLACK = 0.01          # a few symbols may leave when a rename is joined
HISTORY = ("nse_history_close.parquet", "nse_history_value.parquet")
REPORT = "nse_long_report.json"
BSE_READ = "BSE table read"  # bse_fill.summary's status when the build read BSE's table


def bse_problem(new: Path) -> str | None:
    """Why the build in `new` did not fill NSE's gaps from BSE's table, or None when it did."""
    try:
        status = (json.loads((new / REPORT).read_text(encoding="utf-8")).get("bse_fill") or {}).get("status")
    except (OSError, ValueError, AttributeError) as exc:
        return (f"the build report {new / REPORT} could not be read ({type(exc).__name__}), so whether BSE's "
                "table filled NSE's gaps is unknown")
    if status != BSE_READ:
        return (f"the build did not read BSE's table (report: {status!r}): the NSE-only gaps it fills would be "
                "empty, so yesterday's long file stays live")
    return None


def close_shape(path: Path) -> dict:
    c = pd.read_parquet(path)
    return {"first": c.index.min(), "last": c.index.max(), "sessions": len(c), "symbols": c.shape[1]}


def ohlcv_shape(path: Path) -> dict:
    f = pq.ParquetFile(path)
    d = f.read(columns=["ticker", "date"]).to_pandas()
    return {"rows": len(d), "sessions": int(d["date"].nunique()), "stocks": int(d["ticker"].nunique()), "first": d["date"].min(),
            "last": d["date"].max()}


def ohlcv_problems(new: Path, old: Path, first_build: bool = False, name: str = OHLCV) -> list[str]:
    """Why the adjusted open-to-volume file `name` in `new` may not replace the one in `old`."""
    if not (new / name).exists():
        return [f"no {name} was built"]
    out, n = [], ohlcv_shape(new / name)
    d = pd.read_parquet(new / name, columns=["date", "open", "high", "low"])
    by_year = d["open"].notna().groupby(d["date"].dt.year).mean()
    if len(short := by_year[by_year < OPEN_SHARE]):
        out.append(f"{name} has no open on {1 - float(short.min()):.0%} of {int(short.idxmin())}'s rows ({len(short)} years are short): "
                   "read every session again (full=yes)")
    if int((d["high"] < d["low"]).sum()):
        out.append(f"{name} has a high under the low on {int((d['high'] < d['low']).sum())} rows")
    if name == OHLCV and (new / CLOSE).exists():
        c = close_shape(new / CLOSE)
        if (n["sessions"], n["last"].date()) != (c["sessions"], c["last"].date()):
            out.append(f"{name} has {n['sessions']} sessions to {n['last'].date()}, the close file {c['sessions']} to {c['last'].date()}")
    if not (old / name).exists():
        if not first_build:
            out.append(f"{name} is not in {old}, so nothing was compared; a failed download is not a first build")
        return out
    o = ohlcv_shape(old / name)
    if n["first"] > o["first"] or n["last"] < o["last"] or n["sessions"] < o["sessions"]:
        out.append(f"{name} covers {n['first'].date()} to {n['last'].date()} ({n['sessions']} sessions), the published one "
                   f"{o['first'].date()} to {o['last'].date()} ({o['sessions']})")
    if n["rows"] < o["rows"] * (1 - SYMBOL_SLACK) or n["stocks"] < o["stocks"] * (1 - SYMBOL_SLACK):
        out.append(f"{name} has {n['rows']:,} rows / {n['stocks']} stocks, the published one {o['rows']:,} / {o['stocks']}")
    return out


def history_shape(path: Path) -> dict:
    """What a file of the one price history says of itself, and the rows and columns it has."""
    from src.loaders.price_history import META

    f = pq.ParquetFile(path)
    report = json.loads(f.schema_arrow.metadata[META])["report"]
    h = report["history"]
    return {"rows": f.metadata.num_rows, "columns": len(f.schema_arrow.names), "revision": report["revision"], "sessions": h["sessions"],
            "companies": h["companies"], "prices": h["prices"], "first": h["first_session"], "last": h["last_session"]}


def not_a_price(path: Path) -> list[str]:
    """The names with a close of nought or below, by the file's own footer: nothing is read."""
    f = pq.ParquetFile(path)
    at = [(i, c) for i, c in enumerate(f.schema_arrow.names) if c != "date"]
    groups = [f.metadata.row_group(g) for g in range(f.metadata.num_row_groups)]
    return [c for i, c in at if any((s := g.column(i).statistics) is not None and s.has_min_max and s.min <= 0 for g in groups)]


def other_closes(one: Path, long: Path) -> int:
    """How many closes of the long file are another in the one price file, or not in it."""
    from src.loaders import price_history as ph

    a, b = pd.read_parquet(long), ph.from_split(ph.read(one))
    days = lambda f: f.set_axis(pd.DatetimeIndex(f.index).as_unit("ns"), axis=0)  # noqa: E731
    a, b = days(a), days(b)
    b = b.reindex(index=a.index, columns=a.columns).to_numpy("float32")
    a = a.to_numpy("float32")
    return int(((a == a) & (a != b)).sum())


def history_problems(new: Path, old: Path, first_build: bool = False) -> list[str]:
    """Why the one price file in `new` may not replace the one in `old`."""
    if missing := [f for f in HISTORY if not (new / f).exists()]:
        return [f"no {' or '.join(missing)} was built"]
    c, v = (history_shape(new / f) for f in HISTORY)
    out = []
    if c["revision"] != v["revision"] or c["rows"] != v["rows"] or c["rows"] != c["sessions"]:
        out.append(f"the two files are not of one build: {c['revision']} with {c['rows']} rows, {v['revision']} with {v['rows']}")
    if (new / CLOSE).exists() and (last := str(close_shape(new / CLOSE)["last"].date())) != c["last"]:
        out.append(f"{HISTORY[0]} ends {c['last']}, the close file {last}")
    if (new / CLOSE).exists() and (n := other_closes(new / HISTORY[0], new / CLOSE)):
        out.append(f"{n:,} closes of {CLOSE} are others in {HISTORY[0]}, or not in it: the audits would not speak for it")
    if bad := not_a_price(new / HISTORY[0]):
        out.append(f"{HISTORY[0]} has a close of nought or below for {', '.join(bad[:10])}{' and others' if len(bad) > 10 else ''}")
    for f, n in zip(HISTORY, (c, v), strict=True):
        if not (old / f).exists():
            if not first_build:
                out.append(f"{f} is not in {old}, so nothing was compared; a failed download is not a first build")
            continue
        o = history_shape(old / f)
        if n["first"] > o["first"] or n["last"] < o["last"] or n["sessions"] < o["sessions"] or n["prices"] < o["prices"] * (1 - SYMBOL_SLACK):
            out.append(f"{f} covers {n['first']} to {n['last']} ({n['sessions']} sessions, {n['prices']:,} prices), the published one "
                       f"{o['first']} to {o['last']} ({o['sessions']}, {o['prices']:,})")
        if n["companies"] < o["companies"] * (1 - SYMBOL_SLACK):
            out.append(f"{f} has {n['companies']} companies, the published one {o['companies']}")
    return out


def pack_shape(path: Path) -> dict:
    rows = pq.ParquetFile(path).metadata.num_rows
    dates = pd.read_parquet(path, columns=["date"])["date"]
    return {"rows": rows, "sessions": int(pd.to_datetime(dates).nunique())}


def opens(path: Path) -> int:
    """Rows with an open in a raw pack; 0 for one written before S338, which has no such column."""
    f = pq.ParquetFile(path)
    if "open" not in f.schema_arrow.names:
        return 0
    c = f.read(columns=["open"])["open"]
    return len(c) - c.null_count


def problems(new: Path, old: Path, first_build: bool = False, require_bse: bool = False) -> list[str]:
    out = []
    if require_bse and (why := bse_problem(new)):
        out.append(why)
    if not first_build:
        for name in REQUIRED_OLD:
            if not (old / name).exists():
                out.append(f"{name} is not in {old}, so nothing was compared; a failed download is not "
                           "a first build (--first-build says there is nothing published)")
    if (old / CLOSE).exists():
        n, o = close_shape(new / CLOSE), close_shape(old / CLOSE)
        if n["first"] > o["first"]:
            out.append(f"close file starts {n['first'].date()}, the published one {o['first'].date()}")
        if n["last"] < o["last"]:
            out.append(f"close file ends {n['last'].date()}, the published one {o['last'].date()}")
        if n["sessions"] < o["sessions"]:
            out.append(f"close file has {n['sessions']} sessions, the published one {o['sessions']}")
        if n["symbols"] < o["symbols"] * (1 - SYMBOL_SLACK):
            out.append(f"close file has {n['symbols']} symbols, the published one {o['symbols']}")
    if (old / PACK).exists():
        n, o = pack_shape(new / PACK), pack_shape(old / PACK)
        if n["rows"] < o["rows"] or n["sessions"] < o["sessions"]:
            out.append(f"raw pack has {n['rows']:,} rows / {n['sessions']} sessions, "
                       f"the published one {o['rows']:,} / {o['sessions']}")
        n_open, o_open = opens(new / PACK), opens(old / PACK)
        if n_open < o_open:
            out.append(f"raw pack has {n_open:,} opens, the published one {o_open:,}")
    # Uploaded with the close file and replaced with it, so held to the same rule.
    if (old / VALUE).exists():
        if not (new / VALUE).exists():
            out.append(f"no {VALUE} was built, and one is published")
        else:
            n, o = close_shape(new / VALUE), close_shape(old / VALUE)
            if n["sessions"] < o["sessions"] or n["symbols"] < o["symbols"] * (1 - SYMBOL_SLACK):
                out.append(f"value file has {n['sessions']} sessions / {n['symbols']} symbols, "
                           f"the published one {o['sessions']} / {o['symbols']}")
    if (old / ACTIONS).exists():
        if not (new / ACTIONS).exists():
            out.append(f"no {ACTIONS} was built, and one is published")
        else:
            n_rows, o_rows = (pq.ParquetFile(p).metadata.num_rows for p in (new / ACTIONS, old / ACTIONS))
            if n_rows < o_rows:
                out.append(f"actions pack has {n_rows:,} rows, the published one {o_rows:,}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--old", type=Path, required=True)
    ap.add_argument("--first-build", action="store_true",
                    help="nothing is published yet, so a file missing from --old is expected")
    ap.add_argument("--require-bse", action="store_true",
                    help="refuse a build whose report says it did not read BSE's table (the nightly build)")
    ap.add_argument("--ohlcv", nargs="?", const=OHLCV, default=None, metavar="FILE",
                    help=f"check only the adjusted open-to-volume file ({OHLCV}, or the one named)")
    ap.add_argument("--history", action="store_true", help="check only the one price file, 1997 to date (S342)")
    args = ap.parse_args(argv)
    if args.history:
        found = history_problems(args.new, args.old, first_build=args.first_build)
    elif args.ohlcv:
        found = ohlcv_problems(args.new, args.old, first_build=args.first_build, name=args.ohlcv)
    else:
        found = problems(args.new, args.old, first_build=args.first_build, require_bse=args.require_bse)
    for p in found:
        print(f"::error::{p}; not published")
    if not found:
        print(f"The new {'one price file' if args.history else args.ohlcv or 'long file'} is no smaller than the published one.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
