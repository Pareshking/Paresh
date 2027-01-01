#!/usr/bin/env python3
"""The long NSE price file for backtests from 2010: adjusted closes and traded value, 2008 to date.

    python scripts/build_nse_long_prices.py --out data_cache/nse_long          # needs the R2 secrets

Owner, 2026-10-03: backtest any index from Jan 2010. Reads every session in R2's
nse/prices_daily (NSE's bhavcopy, 2008 on) and the corporate actions (daily Bc
files and NSE's yearly list), keeps every stock any index ever listed
(data/membership_history.json) plus the old tickers of its renames, and writes:

    nse_long_close.parquet   closes adjusted for splits, bonuses, consolidations
                             and demergers, each confirmed by the price (small
                             bonuses on NSE's word), and for rights issues
                             priced under the market (nse_adjusted.rights_factor;
                             owner, 2026-10-03); renames joined under today's
                             ticker. Dividends only of 10% of the price or more
                             (nse_adjusted.LARGE_DIVIDEND).
    nse_long_value.parquet   traded value per session, in Rs crore (NSE's own
                             TOTTRDVAL, which no split changes), joined the same way.
    nse_long_ohlcv.parquet   the same closes with the day's open, high, low and
                             volume on their basis, one row a stock and session
                             (src/loaders/nse_ohlcv.py; S338).
    nse_long_report.json     what was built: sessions, symbols, unpriced names,
                             renames joined and refused, gaps filled from BSE.
    bse_fill_cells.csv       every close taken from BSE (symbol, date, BSE code,
                             BSE close), and bse_fill_gaps.csv every gap looked
                             at, filled or refused and why (src/loaders/bse_fill.py).

Stretches NSE has no row for while BSE traded the stock (an NSE-only gap,
docs/DATA_CORRECTNESS.md section 6) are filled with BSE's raw close before any
factor is applied, so every action reaches those days as it reaches NSE's own
(owner, 2026-10-07, TODO S38). --bse names BSE's table (bse_daily.parquet,
scripts/bse_bhavcopy.py); without it nothing is filled and the report says so.

Read only on R2. The workflow nse_long_prices.yml uploads the three files to
the data-latest release, which src/loaders/nse_long.py reads.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import src.engine.pipeline  # noqa: E402,F401  (import order: avoids a circular import)
from scripts.nse_history_audit import read_actions, read_bc_rows, read_history  # noqa: E402
from src.core.config import CRORE  # noqa: E402
from src.engine.backtester import SAME_COMPANY  # noqa: E402
from src.engine.index_universe import all_ever_members  # noqa: E402
from src.loaders import bse_fill  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_history as nh  # noqa: E402
from src.loaders import nse_long as nl  # noqa: E402
from src.loaders import nse_prices as npx  # noqa: E402
from src.loaders import nse_ohlcv  # noqa: E402
from src.loaders import nse_value  # noqa: E402
from src.loaders.screener_walk import settled_early  # noqa: E402

CLOSE_FILE = "nse_long_close.parquet"
VALUE_FILE = "nse_long_value.parquet"
REPORT_FILE = "nse_long_report.json"
FILL_CELLS_FILE = "bse_fill_cells.csv"
FILL_GAPS_FILE = "bse_fill_gaps.csv"
PACK_FILE = "nse_raw_pack.parquet"
ACTIONS_PACK_FILE = "nse_actions_pack.parquet"


def wanted_symbols(notes: dict, renames: dict) -> tuple[list[str], set[str]]:
    """(the symbols the file keeps, the raw tickers to read for them).

    The raw set adds the old ticker of every rename into a kept name, so the
    years before a ticker change are read and joined.
    """
    return with_renames(all_ever_members() | set(SAME_COMPANY) | set(notes.get("renames") or {}), renames)


def with_renames(keep, renames: dict) -> tuple[list[str], set[str]]:
    """(the kept symbols with each rename's successor, the raw tickers to read for them).

    The same join for the long file and for any other set (scripts/s198_measure.py).
    """
    keep = set(keep)
    succ = {old: (a["new_symbol"] if isinstance(a, dict) else str(a)) for old, a in renames.items()}
    keep |= {succ[s] for s in keep if s in succ}
    raw = set(keep) | {old for old, new in succ.items() if new in keep}
    return sorted(keep), raw


TEJHQ_ACTIONS = Path(__file__).resolve().parents[1] / "data" / "reference" / "tejhq_actions.csv"
PRICE_KINDS = ("split", "bonus", "consolidation", "demerger", "bonus_preference")


DEMERGERS = Path(__file__).resolve().parents[1] / "data" / "reference" / "known_demergers.csv"


def with_known_demergers(actions: pd.DataFrame, path: Path = DEMERGERS) -> tuple[pd.DataFrame, int]:
    """NSE's actions plus a demerger row for each scheme a source says was one (S331; each row has its source).

    NSE lists many demergers only as a "Scheme Of Arrangement", which a merger can be too, so nse_adjusted
    prices one only on a fall over 15% (SCHEME_CAP). Wipro 2013 and Reliance Capital 2017 fell 8 to 12% and stayed
    as losses. The demerger's own fall still prices it.
    """
    d = pd.read_csv(path, parse_dates=["ex_date"])
    rows = d.assign(series="EQ", date=d["ex_date"], purpose="Demerger (known_demergers.csv)", kind="demerger", price_factor=np.nan)[
        ["date", "series", "symbol", "ex_date", "purpose", "kind", "price_factor"]]
    return pd.concat([actions, rows], ignore_index=True), int(len(rows))


SPLIT_OFF_DAYS = 400          # a new company lists within this many days of the parent's ex-date


def missed_demergers(prices: pd.DataFrame, actions: pd.DataFrame, factor_days: pd.DataFrame) -> list[str]:
    """Demergers NSE's daily file proves that the build did not take out (S331).

    NSE sets a demerged company's first "previous close" to its parent's last close before the
    ex-date. So a new share whose first previous close is that close of a stock with a scheme or
    demerger on NSE's list is that stock's demerger, whether or not the parent's price fell:
    ZEEMEDIA 2017 and WELCORP 2014 did not fall enough for the rule to see one. `prices` is every
    raw row; `factor_days` our closes over NSE's raw ones (dates x raw tickers), a demerger taken out
    being a step in it. Each line names the parent, its ex-session and the new share: a
    correction in notes.json, with its source, is the fix.
    """
    p = prices.loc[prices["series"].isin(na.PRICE_SERIES), ["date", "symbol", "close", "prev_close"]].sort_values("date")
    first = p.drop_duplicates("symbol")
    first = first[(first["date"] > p["date"].min() + pd.Timedelta(days=15)) & (first["prev_close"] > 0)]
    by_close = first.groupby(first["prev_close"].round(2))
    kinds = actions[actions["kind"].isin(["demerger", "scheme"])].copy()
    kinds["ex"] = pd.to_datetime(kinds["ex_date"], errors="coerce")
    own = {s: g.drop_duplicates("date", keep="last").set_index("date")["close"] for s, g in p[p["symbol"].isin(kinds["symbol"])].groupby("symbol")}
    out = []
    for r in kinds.dropna(subset=["ex"]).drop_duplicates(["symbol", "ex"]).itertuples():
        s = own.get(r.symbol)
        if s is None or r.symbol not in factor_days.columns:
            continue
        before, after = s[s.index < r.ex], s[s.index >= r.ex]
        if before.empty or after.empty or round(float(before.iloc[-1]), 2) not in by_close.groups:
            continue
        new = by_close.get_group(round(float(before.iloc[-1]), 2))
        new = new[(new["date"] > r.ex) & (new["date"] <= r.ex + pd.Timedelta(days=SPLIT_OFF_DAYS)) & (new["symbol"] != r.symbol)]
        f = factor_days[r.symbol].dropna()
        a, b = f[f.index < r.ex], f[f.index >= r.ex]
        if len(new) and len(a) and len(b) and abs(float(a.iloc[-1] / b.iloc[0]) - 1) < 0.002:
            out.append(f"{r.symbol} {after.index[0].date()}: {', '.join(new['symbol'])} listed on {new['date'].iloc[0].date()}")
    return sorted(set(out))


_CONVERTIBLE_RIGHTS = re.compile(r"\d+\s*(?:CCDS?|CCPS|FCDS?|PCDS?|ZCCBS?)\b.*\b(?:FOR|PER)\b|\d+\s*(?:PCCPS|CCPS|ZCCB)")
_HAS_PRICE = re.compile(r"PRE?M|\bPAR\b(?!T)")


def rights_without_a_price(actions: pd.DataFrame, factor_days: pd.DataFrame) -> list[str]:
    """Rights issues NSE lists without their price, or as convertible debentures, that the build did not take out (S331).

    INDHOTEL's "9 Ccds For Every 40 Equity Shares" (18 Jul 2014, x0.917) stayed a fall in the published file. Each line is for a
    correction in notes.json with its source; one priced above the market, or in debentures only, needs none.
    """
    text = actions["purpose"].fillna("").str.upper()
    a = actions[((actions["kind"] == "rights") & ~text.str.contains(_HAS_PRICE)) | text.str.contains(_CONVERTIBLE_RIGHTS)]
    out = []
    for symbol, day, purpose in zip(a["symbol"], pd.to_datetime(a["ex_date"], errors="coerce"), a["purpose"]):
        if pd.isna(day) or symbol not in factor_days.columns:
            continue
        f = factor_days[symbol].dropna()
        before, after = f[f.index < day].tail(5), f[f.index >= day].head(5)
        if len(before) and len(after) and abs(float(before.iloc[0] / after.iloc[-1]) - 1) < 0.002:
            out.append(f"{symbol} {day.date()}: {purpose}")
    return sorted(set(out))


def with_tejhq(actions: pd.DataFrame, path: Path = TEJHQ_ACTIONS,
               days: int = 5) -> tuple[pd.DataFrame, int]:
    """NSE's actions plus TejHQ's where NSE lists none for that stock nearby.

    Gaps only (scripts/build_tejhq_actions.py): one event worded two ways must
    not multiply into a factor no price confirms (#348). Each added row still
    has to be confirmed by the price, like every action.
    """
    try:
        t = pd.read_csv(path, parse_dates=["ex_date"])
    except OSError:
        return actions, 0
    ours = actions[actions["kind"].isin(PRICE_KINDS)] if len(actions) else actions
    near: dict[str, list[pd.Timestamp]] = {}
    for sym, ex in zip(ours.get("symbol", []), pd.to_datetime(ours.get("ex_date", []), errors="coerce")):
        if pd.notna(ex):
            near.setdefault(sym, []).append(ex)
    gap = pd.Timedelta(days=days)
    add = t[[not any(abs(ex - e) <= gap for e in near.get(sym, []))
             for sym, ex in zip(t["symbol"], t["ex_date"])]]
    rows = add.assign(series="EQ", date=add["ex_date"])[
        ["date", "series", "symbol", "ex_date", "purpose", "kind", "price_factor"]]
    return pd.concat([actions, rows], ignore_index=True), int(len(rows))


def build(prices: pd.DataFrame, actions: pd.DataFrame, notes: dict, renames: dict,
          keep: list[str], *, bse: pd.DataFrame | None = None, isin_history: pd.DataFrame | None = None,
          current_isins: dict[str, str] | None = None, fill_log: dict | None = None, detail: dict | None = None
          ) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(adjusted closes, traded value in Rs Cr, report) for `keep`, from NSE's raw rows.

    `bse` (BSE's table) fills NSE-only gaps in the RAW closes before anything is
    adjusted (src/loaders/bse_fill.py); `fill_log`, when given, receives the
    filled cells and every gap's verdict ("cells", "gaps"). Traded value is not
    filled: it is NSE's own turnover, and NSE dealt nothing those days. `detail` is passed on to
    nse_prices.adjusted_close: what the closes were made with, for ohlcv_file.
    """
    w = na.wide(prices)
    for k in w:
        w[k].index = pd.DatetimeIndex(w[k].index)
    # A holiday stored as a copy of the session before is not a trading day: it
    # would add a zero-return day to every window (nse_adjusted.copied_sessions).
    copies = na.copied_sessions(w["close"], w["volume"])
    w = {k: f.drop(index=copies.index, errors="ignore") for k, f in w.items()}
    close, value = w["close"], w["value"]
    if bse is not None:
        close, cells, gap_rows = bse_fill.fill(close, bse, history=isin_history, current=current_isins)
        fill_report = bse_fill.summary(cells, gap_rows)
    else:
        cells = pd.DataFrame(columns=bse_fill.CELL_COLUMNS)
        gap_rows = pd.DataFrame(columns=bse_fill.GAP_COLUMNS)
        fill_report = {"status": "no BSE table given: nothing filled", "cells_filled": 0}
    if fill_log is not None:
        fill_log.update(cells=cells, gaps=gap_rows)
    # Rupees on every day: R2's 2010-2018 mirror rows carry value x 1e5 (src/loaders/nse_value.py).
    day_ratio = (value / (close * w["volume"])).replace([np.inf, -np.inf], np.nan).median(axis=1)
    rescaled = day_ratio[nse_value.is_scaled(day_ratio)].index
    value = value.copy()
    value.loc[rescaled] = value.loc[rescaled] / nse_value.MIRROR_SCALE
    adj, report = npx.adjusted_close(close, actions, keep, notes=notes, detail=detail)
    report["copied_sessions_dropped"] = [str(d.date()) for d in copies.index]
    report["bse_fill"] = fill_report
    # Left after that, a day NSE cannot have traded (src/loaders/nse_calendar.py):
    # an announced special session missing from its list, or a new kind of error.
    from src.loaders.nse_calendar import impossible_sessions

    report["calendar_flags"] = {str(d): why for d, why in impossible_sessions(close.index).items()}
    # Traded value is not adjusted (a split changes the share count, not the rupees
    # traded); it is joined across renames exactly as the closes were.
    val = npx.join_landed(value, report["renames_landed"])
    for s in adj.columns:
        if s not in val.columns:
            succ = npx.landed_in(report["renames_landed"], s)
            if succ in val.columns:
                val[s] = val[succ]
    val = (val.reindex(index=adj.index, columns=adj.columns) / CRORE).astype("float32")
    # Units check: NSE's value over close x volume is ~1 (the day's average price
    # over its close) whatever the file format; a year far from 1 means a unit slip.
    # No filter on the ratio: a unit slip must show in the table, not drop out of it.
    ratio = (value / (close * w["volume"])).replace([np.inf, -np.inf], np.nan).stack()
    ratio = ratio[ratio > 0]
    report["value_days_rescaled_from_x1e5"] = int(len(rescaled))
    report["value_over_close_x_volume_by_year"] = {
        int(y): round(float(r), 3) for y, r in ratio.groupby(ratio.index.get_level_values(0).year).median().items()}
    return adj, val, report


def ohlcv_file(close: pd.DataFrame, detail: dict, prices: pd.DataFrame, cells: pd.DataFrame, bse_path: Path | None,
               path: Path) -> dict:
    """Write nse_long_ohlcv.parquet and return what the report says of it.

    A fault here leaves the file out and says so: the closes the site runs on are never held up by it.
    """
    try:
        bse = None
        if len(cells):
            bse = pd.read_parquet(bse_path, columns=["date", "code", "open", "high", "low", "shares", "value"],
                                  filters=[("code", "in", sorted({int(c) for c in cells["bse_code"]}))])
        bars = nse_ohlcv.build(close, detail, nse_ohlcv.day_rows(prices, cells, bse))
        nse_ohlcv.write(bars, path)
        return {**nse_ohlcv.summary(bars), "repeats": detail["repeats"]}
    except Exception as exc:  # noqa: BLE001
        path.unlink(missing_ok=True)
        print(f"::error::{path.name} was not built: {type(exc).__name__}: {exc}")
        return {"error": f"{type(exc).__name__}: {exc}"}


def price_actions_file(close: pd.DataFrame, detail: dict, then: pd.DataFrame, notes: dict, early: Path, path: Path) -> None:
    """Write `price_actions.csv` (S342, src/loaders/price_actions.py) and beside it every step of the one price file no row names.

    `early` holds nse_early_close.parquet and nse_early_full.parquet. Asked for by hand: no workflow passes it and nothing reads the table yet."""
    from importlib.util import module_from_spec, spec_from_file_location

    from scripts.build_price_history import close as one_close
    from src.loaders import price_actions as pa

    folder = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "pre2010"
    spec = spec_from_file_location("pre2010_build_prices", folder / "build_prices.py")
    pre = module_from_spec(spec)
    spec.loader.exec_module(pre)
    repeats, day = detail["repeats"], lambda f: f.set_axis(pd.DatetimeIndex(f.index).as_unit("ns"), axis=0)  # noqa: E731
    full = pd.read_parquet(early / "nse_early_full.parquet", columns=["company", "date", "close", "factor"])
    old = pa.early_rows(pd.read_csv(folder / "actions.csv", parse_dates=["date"]), full, pre.chains(), repeats)
    new = pa.long_rows(detail, then, notes, pd.read_csv(DEMERGERS, parse_dates=["ex_date"]), close.columns)
    table = pa.merge(old, new, {c: pd.Timestamp(close[c].first_valid_index()) for c in close.columns})
    whole, _ = one_close(pd.read_parquet(early / "nse_early_close.parquet"), close)
    raw = day(detail["raw"])
    traded = pd.DataFrame({c: raw[repeats.get(c, c)] for c in close.columns}).reindex(index=whole.index, columns=whole.columns)
    before = day(full.pivot(index="date", columns="company", values="close")).reindex(index=whole.index, columns=whole.columns)
    left = pa.unnamed(table, whole, traded.where(traded.notna(), before), repeats)
    table.to_csv(path, index=False)
    left.to_csv(path.with_name(path.stem + "_unnamed.csv"), index=False)
    print(f"{path}: {len(table):,} rows, {int(table['taken_out'].sum()):,} taken out; {len(left)} steps of the file have no row")
    print(left.to_string(index=False) if len(left) else "")


def default_until(now=None, early=None) -> date:
    """The last session to read: today (IST) once its close has settled at 22:30 IST, else yesterday (S262). `early`: the
    proof that it settled before that, from the published store (screener_walk.settled_early, S413).

    It was the runner's UTC date less a day, so a build started after the settle on an IST evening (1 Dec 2026,
    23:22 IST, by hand) stopped a session short and Market and Backtest read 30 Nov. One rule with the Screener
    sync's (market_time.session_is_downloadable, S252)."""
    from src.core.market_time import ist_now, session_is_downloadable

    today = (now or ist_now()).date()
    return today if session_is_downloadable(today, now=now, early=early) else today - timedelta(days=1)


def run_fields(from_tejhq, since, until, days) -> dict:
    """What nse_long_report.json says about the run. `built` is the IST date, as `until` is (S264 C10-033: it was the
    runner's UTC date, a day behind `until` for a build started after 00:00 IST)."""
    from src.core.market_time import ist_today

    return {"actions_from_tejhq": from_tejhq, "built": ist_today().isoformat(), "since": str(since),
            "until": str(until), "sessions_on_r2": len(days),
            "basis": "nse_raw_adjusted_split_bonus_consolidation_demerger_rights_large_dividends"}


def date_as_text(value):
    """A date in the report as YYYY-MM-DD (its payouts and demergers carry them). Anything else JSON cannot write still stops the build."""
    if isinstance(value, date):
        return value.isoformat()[:10]
    raise TypeError(f"{type(value).__name__} in {REPORT_FILE}: {value!r}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", type=date.fromisoformat, default=nl.FIRST_DAY.date())
    ap.add_argument("--until", type=date.fromisoformat, default=None)
    ap.add_argument("--out", type=Path, default=Path("data_cache/nse_long"))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--bse", type=Path, default=None,
                    help="BSE's table (bse_daily.parquet): fill NSE-only gaps from it (bse_fill.py)")
    ap.add_argument("--settled-store", type=Path, default=None,
                    help="the published Screener store, whose record says whether today's session settled before 22:30 IST (S413)")
    ap.add_argument("--pack", type=Path, default=None,
                    help="raw-history pack from the last build: only sessions it lacks are read "
                         "from R2, and the updated pack is written to --out")
    ap.add_argument("--actions-pack", type=Path, default=None,
                    help="the daily corporate-action rows the last build read (nse_actions_pack.parquet): "
                         "only the days it lacks, and the newest few, are read from R2")
    ap.add_argument("--price-actions", type=Path, default=None, metavar="EARLY",
                    help="also write price_actions.csv, every action the prices take out from 1997 (S342): the folder of nse_early_*.parquet")
    args = ap.parse_args(argv)

    from src.loaders.nse_identity import auto_renames
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    archive = R2Archive(R2Config.from_env())
    reader = R2DatasetReader(archive)
    until = args.until or default_until(early=settled_early(str(args.settled_store)) if args.settled_store else None)
    notes = json.loads((npx.DIR / "notes.json").read_text(encoding="utf-8"))
    days = sorted(d for d in nh.r2_days(archive, nh.R2_PRICES) if args.since <= d <= until)
    print(f"R2 holds {len(days)} sessions in [{args.since}, {until}]")

    # The raw-history pack (nse_raw_pack.parquet on the release): every row a
    # build has read, so the next reads from R2 only the sessions since. One
    # request per session made a full build ~35 minutes (owner, 2026-10-03:
    # speed it up); workflow input full=yes reads every session again.
    packed = pd.DataFrame()
    if args.pack is not None and args.pack.exists():
        packed = pd.read_parquet(args.pack)
        packed["date"] = pd.to_datetime(packed["date"])
        print(f"pack: {len(packed):,} rows, {packed['date'].nunique()} sessions to "
              f"{packed['date'].max().date()}")
        if "open" not in packed:
            print("The pack has no opens (written before S338): they stay blank for its sessions until a build reads "
                  "every session again (full=yes, or Saturday's), and nse_long_ohlcv.parquet is not published until then.")
    have = set(packed["date"].dt.date) if len(packed) else set()
    fresh = read_history(reader, [d for d in days if d not in have], args.workers)
    print(f"read from R2: {len(fresh):,} rows, {fresh['date'].nunique() if len(fresh) else 0} sessions")
    # Every session R2 lists must be read: a session lost to a failed request
    # would leave the file (and the pack the next build starts from) short.
    asked = [d for d in days if d not in have]
    got = set(pd.to_datetime(fresh["date"]).dt.date) if len(fresh) else set()
    lost = sorted(set(asked) - got)
    if lost:
        print(f"::error::{len(lost)} sessions on R2 could not be read ({', '.join(map(str, lost[:5]))}...)")
        return 1
    prices = pd.concat([packed, fresh], ignore_index=True) if len(packed) else fresh
    prices["date"] = pd.to_datetime(prices["date"])
    args.out.mkdir(parents=True, exist_ok=True)
    prices.to_parquet(args.out / PACK_FILE, index=False, compression="zstd")
    prices = prices[prices["date"].dt.date.isin(set(days))]
    # The stock-days Pd left out, from NSE's full bhavcopy (S276, scripts/nse_full_extra.py); Pd's rows stand.
    from src.loaders.nse_bundle import with_full_extra

    prices, full_added = with_full_extra(prices)
    print(f"full bhavcopy: {full_added:,} stock-days Pd left out added")
    renames = {**auto_renames(set(prices["symbol"].dropna().unique())), **(notes.get("renames") or {})}
    keep, raw = wanted_symbols(notes, renames)
    every_row = prices
    prices = prices[prices["symbol"].isin(raw)]
    # The daily corporate-action files, through their own pack (owner, 2026-10-07:
    # one request pair per day, one at a time, was ~32 of the build's ~33 minutes).
    # Every factor is still worked out again from all of them below.
    old_bc = None
    if args.actions_pack is not None and args.actions_pack.exists():
        old_bc = pd.read_parquet(args.actions_pack)
    bc_rows = read_bc_rows(reader, archive, args.since, until, pack=old_bc, workers=args.workers)
    if len(bc_rows):
        bc_rows.to_parquet(args.out / ACTIONS_PACK_FILE, index=False, compression="zstd")
    actions, from_tejhq = with_tejhq(read_actions(reader, archive, args.since, until, bc_rows=bc_rows))
    actions, known_demergers = with_known_demergers(actions)
    print(f"demergers NSE lists only as a scheme: {known_demergers} added from known_demergers.csv")
    actions = actions[actions["symbol"].isin(raw)] if len(actions) else actions
    print(f"keeping {len(keep)} symbols ({len(raw)} raw tickers): "
          f"{len(prices):,} price rows, {len(actions):,} actions")

    bse = isin_hist = current = None
    if args.bse is not None and args.bse.exists():
        from src.loaders.nse_identity import current_isins, isin_history

        bse = pd.read_parquet(args.bse, columns=["date", "code", "name", "close", "shares", "isin"])
        isin_hist = isin_history()
        current = {sym: isin for isin, sym in current_isins().items()}
        print(f"BSE table: {len(bse):,} rows to {pd.to_datetime(bse['date']).max().date()}")
    elif args.bse is not None:
        print(f"::warning::no BSE table at {args.bse}: NSE-only gaps stay empty")
    log: dict = {}
    detail: dict = {}
    close, value, report = build(prices, actions, notes, renames, keep, bse=bse, isin_history=isin_hist,
                                 current_isins=current, fill_log=log, detail=detail)
    args.out.mkdir(parents=True, exist_ok=True)
    log["cells"].to_csv(args.out / FILL_CELLS_FILE, index=False)
    log["gaps"].to_csv(args.out / FILL_GAPS_FILE, index=False)
    last = report["renames_landed"]
    raw_close = na.wide(prices)["close"]
    raw_close.index = pd.DatetimeIndex(raw_close.index)
    ours = {s: npx.landed_in(last, s) for s in raw_close.columns}
    factor_days = pd.DataFrame({s: close[c].reindex(raw_close.index) / raw_close[s] for s, c in ours.items() if c in close.columns})
    # NSE's list names a company by its later ticker (RELMEDIA) while the prices of the day are under the old one (ADLABSFILM)
    then = npx.on_trading_symbol(actions, raw_close, renames)
    report["demergers_not_taken_out"] = missed_demergers(every_row, then, factor_days)
    report["rights_without_a_price"] = rights_without_a_price(then, factor_days)
    for line in report["rights_without_a_price"]:
        print(f"rights issue with no price: {line}")
    for line in report["demergers_not_taken_out"]:
        print(f"::warning::a demerger the price file has not taken out: {line} (add a sourced correction to notes.json)")
    print("BSE fill:", json.dumps(report["bse_fill"]))
    close.to_parquet(args.out / CLOSE_FILE, compression="zstd")
    value.to_parquet(args.out / VALUE_FILE, compression="zstd")
    report["ohlcv"] = ohlcv_file(close, detail, prices, log["cells"], args.bse, args.out / nse_ohlcv.OHLCV_FILE)
    if args.price_actions is not None:
        price_actions_file(close, detail, then, notes, args.price_actions, args.out / "price_actions.csv")
    report = {**report, **run_fields(from_tejhq, args.since, until, days), "full_bhavcopy_rows_added": full_added}
    (args.out / REPORT_FILE).write_text(json.dumps(report, indent=1, default=date_as_text) + "\n", encoding="utf-8")
    sizes = {f: round((args.out / f).stat().st_size / 1e6, 1) for f in (CLOSE_FILE, VALUE_FILE)}
    print(f"wrote {close.shape[1]} symbols x {len(close)} sessions "
          f"({report['first_session']} to {report['last_session']}); MB {sizes}; "
          f"{len(report['unpriced'])} unpriced; {len(report['renames_not_joined'])} renames refused; "
          f"{len(report['copied_sessions_dropped'])} copied sessions (holidays) dropped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
