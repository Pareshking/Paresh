#!/usr/bin/env python3
"""The adjusted open, high, low and volume beside the published closes, one row a stock and session, 2008 to date (S338).

    python scripts/build_nse_long_ohlcv.py --site site --pack pack --bse bse/bse_daily.parquet --out out     # needs the R2 secrets

What the columns mean: src/loaders/nse_ohlcv.py. Run by nse_long_ohlcv.yml after the price job (nse_long_prices.yml), and it takes that
job's word for everything: the closes are its published file (`--site`: nse_long_close.parquet and nse_long_report.json), the rows its raw
pack and the sessions R2 has since (`--pack`: nse_raw_pack.parquet, nse_actions_pack.parquet), read and joined by its own functions. What
comes out must be each published close to the last bit, or nothing is written and the exit code is 1. Writes to `--out`:

    nse_long_ohlcv.parquet        the bars
    nse_long_ohlcv_report.json    last_session, counts, faults as printed, `repeats` (an old ticker -> the one its rows stand under),
                                  the file's sha256 and what it was made from
    nse_open_pack.parquet         only when it changed: the open of every row of the raw pack, which has none itself. The first run reads
                                  each session of R2 for it (about 4,780, some seven minutes); later ones only what the raw pack gained or
                                  what was revised since (nse_ohlcv.day_marks). It is written before anything can stop the run, so that work
                                  is not done twice.

Read only on R2. Nothing is asked of any exchange.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import src.engine.pipeline  # noqa: E402,F401  (import order: avoids a circular import)
from scripts import build_nse_long_prices as job  # noqa: E402
from scripts.nse_history_audit import read_actions, read_bc_rows, read_history  # noqa: E402
from src.loaders import bse_fill, nse_ohlcv  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_history as nh  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402

BARS_FROM_BSE = ["date", "code", "open", "high", "low", "shares", "value"]


class Stop(RuntimeError):
    """Why the file is not made tonight, in words for the log; the one before stays."""


def sha256(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def published(folder: Path) -> tuple[pd.DataFrame, dict]:
    """(the closes on the release, the price job's report), of one build."""
    try:
        closes = pd.read_parquet(folder / job.CLOSE_FILE)
        report = json.loads((folder / job.REPORT_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Stop(f"the published closes or their report could not be read ({type(exc).__name__}: {exc})") from exc
    last = str(closes.index[-1].date())
    if (report["last_session"], report["sessions"], report["symbols_priced"]) != (last, *closes.shape):
        raise Stop(f"the closes ({closes.shape[1]} names, {len(closes)} sessions to {last}) and the report ({report['symbols_priced']}, "
                   f"{report['sessions']} to {report['last_session']}) are not of one build: the price job was publishing. Start this again")
    return closes, report


def pack_marks(path: Path) -> dict[pd.Timestamp, int]:
    """nse_ohlcv.day_marks of every session of the raw pack, a part of the file at a time."""
    out: dict[pd.Timestamp, int] = {}
    f = pq.ParquetFile(path)
    for part in f.iter_batches(batch_size=1_000_000, columns=["date", "symbol", "series", "close", "high", "low", "volume"]):
        for d, v in nse_ohlcv.day_marks(part.to_pandas()).items():
            out[d] = (out.get(d, 0) + v) % 2**64
    return out


def to_read(days: list[date], raw: dict[pd.Timestamp, int], opens: dict[pd.Timestamp, int]) -> tuple[list[date], list[date]]:
    """(the sessions the raw pack lacks, those it has whose opens are not known or were read beside other rows)."""
    lacking = [d for d in days if pd.Timestamp(d) not in raw]
    return lacking, [d for d in days if pd.Timestamp(d) in raw and opens.get(pd.Timestamp(d)) != raw[pd.Timestamp(d)]]


def read_all(reader, days: list[date], keep: list[str], workers: int) -> tuple[pd.DataFrame, list[date]]:
    """(the rows of `days` on R2, the sessions that could not be read)."""
    rows = read_history(reader, days, workers, keep=keep)
    rows["date"] = pd.to_datetime(rows["date"])
    return rows, sorted(set(days) - set(rows["date"].dt.date))


def open_pack(reader, old: Path, days: list[date], raw: dict[pd.Timestamp, int], new: Path, workers: int,
              again: bool = False) -> tuple[Path, pd.DataFrame, dict]:
    """(the open pack to use, NSE's rows of the sessions the raw pack lacks, how many sessions were read from R2).

    `old`: the open pack of the run before, if there is one. A session of the raw pack (`raw`, pack_marks) it does not know, or read beside other
    rows, is read for its open and the pack written again to `new`. The newer sessions are read anyway for their rows, each night, until the raw
    pack has them (Saturday), so they are not kept."""
    known: dict[pd.Timestamp, int] = {}
    if old.exists() and not again:
        d = pd.read_parquet(old, columns=["date", "bars"]).drop_duplicates()
        known = {pd.Timestamp(t): int(v) for t, v in zip(d["date"], d["bars"], strict=True)}
    lacking, todo = to_read(days, raw, known)
    print(f"opens: {len(known):,} sessions known; to read from R2: {len(todo):,} for the open alone, {len(lacking)} newer than the raw pack")
    fresh, lost = read_all(reader, lacking, [*nh.KEEP, "open"], workers)
    rows, more = read_all(reader, todo, [*nse_ohlcv.KEYS, "open"], workers)
    use = old
    if len(rows):
        parts = [nse_ohlcv.open_rows(rows, raw)]
        if known:
            parts.insert(0, pd.read_parquet(old, filters=[("date", "not in", [pd.Timestamp(d) for d in todo])]))
        held = pd.concat(parts, ignore_index=True)
        nse_ohlcv.write_opens(held, new)
        use = new
        print(f"the open pack: {len(held):,} rows, {held['date'].nunique():,} sessions, {new.stat().st_size / 1e6:.1f} MB")
    if lost or more:
        first = ", ".join(map(str, sorted([*lost, *more])[:5]))
        raise Stop(f"{len(lost) + len(more)} sessions on R2 could not be read ({first}); what was read of the opens is kept")
    return use, fresh, {"newer_than_the_raw_pack": len(lacking), "for_the_open_alone": len(todo)}


def raw_rows(pack: Path, fresh: pd.DataFrame, opens: Path, days: list[date], symbols: set[str]) -> pd.DataFrame:
    """NSE's rows of `symbols` on `days` with the day's open, as the price job has them: its pack, the newer sessions, and the stock-days
    of NSE's full bhavcopy its daily file left out."""
    from src.loaders.nse_bundle import with_full_extra

    rows = pd.read_parquet(pack, columns=nh.KEEP, filters=[("symbol", "in", sorted(symbols))])
    rows["date"] = pd.to_datetime(rows["date"])
    rows = nse_ohlcv.with_opens(rows, pd.read_parquet(opens, columns=[*nse_ohlcv.KEYS, "open"], filters=[("symbol", "in", sorted(symbols))]))
    rows = pd.concat([rows, fresh[fresh["symbol"].isin(symbols)]], ignore_index=True) if len(fresh) else rows
    rows = rows[rows["date"].isin([pd.Timestamp(d) for d in days])]
    rows, _ = with_full_extra(rows)
    return rows[rows["symbol"].isin(symbols)]


def filled(prices: pd.DataFrame, bse_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(NSE's raw closes with BSE's days filled in, those days), as the price job's build() begins."""
    from src.loaders.nse_identity import current_isins, isin_history

    w = na.wide(prices)
    close, volume = (w[k].set_axis(pd.DatetimeIndex(w[k].index), axis=0) for k in ("close", "volume"))
    close = close.drop(index=na.copied_sessions(close, volume).index, errors="ignore")
    del w, volume
    bse = pd.read_parquet(bse_path, columns=["date", "code", "name", "close", "shares", "isin"])
    close, cells, _ = bse_fill.fill(close, bse, history=isin_history(), current={s: i for i, s in current_isins().items()})
    return close, cells


def make(closes: pd.DataFrame, prices: pd.DataFrame, actions: pd.DataFrame, notes: dict, bse_path: Path) -> tuple[pd.DataFrame, dict]:
    """(the bars, `repeats`) for the published `closes`, from NSE's raw rows with their opens."""
    close, cells = filled(prices, bse_path)
    print(f"days taken from BSE: {len(cells):,}")
    detail = nse_ohlcv.made_with(close, actions, notes, closes.columns)
    bse = None
    if len(cells):
        bse = pd.read_parquet(bse_path, columns=BARS_FROM_BSE, filters=[("code", "in", sorted({int(c) for c in cells["bse_code"]}))])
    return nse_ohlcv.build(closes, detail, nse_ohlcv.day_rows(prices, cells, bse)), detail["repeats"]


def run(args) -> dict:
    from src.loaders.nse_identity import auto_renames
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    closes, report = published(args.site)
    raw_pack, actions_pack = args.pack / job.PACK_FILE, args.pack / job.ACTIONS_PACK_FILE
    for path in (raw_pack, actions_pack, args.bse):
        if not path.exists():
            raise Stop(f"{path.name} could not be downloaded")
    made_from = {f.name: sha256(f) for f in (args.site / job.CLOSE_FILE, raw_pack)}
    archive = R2Archive(R2Config.from_env())
    reader = R2DatasetReader(archive)
    # The sessions and the action files the price job read: a session that reached R2 since belongs to the next build's closes.
    since, until, last = date.fromisoformat(report["since"]), date.fromisoformat(report["until"]), closes.index[-1].date()
    days = sorted(d for d in nh.r2_days(archive, nh.R2_PRICES) if since <= d <= last)
    if not days or days[-1] != last:
        raise Stop(f"R2 lists {len(days)} sessions to {days[-1] if days else 'none'}; the published closes end {last}")

    marks = pack_marks(raw_pack)
    notes = json.loads((npx.DIR / "notes.json").read_text(encoding="utf-8"))
    names = set(pq.read_table(raw_pack, columns=["symbol"])["symbol"].unique().to_pylist())
    args.out.mkdir(parents=True, exist_ok=True)
    opens, fresh, read = open_pack(reader, args.opens, days, marks, args.out / nse_ohlcv.OPEN_PACK_FILE, args.workers, args.again)
    names |= set(fresh["symbol"])
    renames = {**auto_renames({n for n in names if n}), **(notes.get("renames") or {})}
    _, symbols = job.wanted_symbols(notes, renames)
    prices = raw_rows(raw_pack, fresh, opens, days, symbols)
    bc = read_bc_rows(reader, archive, since, until, pack=pd.read_parquet(actions_pack), workers=args.workers)
    actions, _ = job.with_tejhq(read_actions(reader, archive, since, until, bc_rows=bc))
    actions, _ = job.with_known_demergers(actions)
    actions = actions[actions["symbol"].isin(symbols)]
    print(f"{len(prices):,} rows of {len(symbols):,} tickers on {len(days):,} days, {len(actions):,} actions; the published closes end {last}")
    try:
        bars, repeats = make(closes, prices, actions, notes, args.bse)
    except ValueError as exc:
        raise Stop(f"the bars do not come to the published closes: {exc}") from exc
    path = args.out / nse_ohlcv.OHLCV_FILE
    nse_ohlcv.write(bars, path)
    return {"file": path.name, **nse_ohlcv.summary(bars), "repeats": repeats, "bytes": path.stat().st_size, "sha256": sha256(path),
            "made_from": made_from, "sessions_read_from_r2": read, "built": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", type=Path, required=True, help="the folder of the published nse_long_close.parquet and nse_long_report.json")
    ap.add_argument("--pack", type=Path, required=True, help="the folder of nse_raw_pack.parquet and nse_actions_pack.parquet")
    ap.add_argument("--bse", type=Path, required=True, help="BSE's table (bse_daily.parquet)")
    ap.add_argument("--opens", type=Path, default=Path("opens") / nse_ohlcv.OPEN_PACK_FILE, help="the open pack of the run before")
    ap.add_argument("--again", action="store_true", help="read the open of every session from R2 again")
    ap.add_argument("--out", type=Path, default=Path("data_cache/nse_ohlcv"))
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args(argv)
    for name in (nse_ohlcv.OHLCV_FILE, nse_ohlcv.REPORT_FILE, nse_ohlcv.OPEN_PACK_FILE):
        (args.out / name).unlink(missing_ok=True)           # nothing of an earlier run is ever published
    try:
        report = run(args)
    except Stop as exc:
        print(f"::error::{nse_ohlcv.OHLCV_FILE} was not made, and the one before stays: {exc}")
        return 1
    (args.out / nse_ohlcv.REPORT_FILE).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "repeats"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
