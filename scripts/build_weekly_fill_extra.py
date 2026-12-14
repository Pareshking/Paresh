#!/usr/bin/env python3
"""Daily closes for the stocks NSE's committed file lacks over Screener's weekly stretch.

    python scripts/build_weekly_fill_extra.py --long nse_long_close.parquet --bse bse_daily.parquet
    python scripts/build_weekly_fill_extra.py --nano --raw-pack nse_raw_pack.parquet \
        --actions-pack nse_actions_pack.parquet --actions-list r2 --bse bse_daily.parquet
    python scripts/build_weekly_fill_extra.py --nano --if-missing ...   # only when a Nano Cap stock is not on file

Owner, 2026-10-07 (TODO S23): fill Screener's weekly stretch with daily
closes for these seven too. data/nse_prices (the app's NSE file) has no REIT
rows and starts JSLL in Aug 2025; four stocks traded only on BSE until they
listed on NSE (SGMART Sep 2025, SHILCTECH Nov 2025, TIMEX Apr 2026, PICCADIL
Jul 2025). The stretch (Oct 2024 - Sep 2025) is history, so the file is built
once and committed; price_source.splice_weekly reads it only where NSE's file
has no close, and the same 2% check against Screener's own weekly moves
applies to every interval.

Sources: the long NSE file (release data-latest; adjusted) for BIRET, EMBASSY
and JSLL; BSE's bhavcopy (scripts/bse_bhavcopy.py; raw, as traded) for the
four, the BSE code found by the ISIN in data/reference/nse/equity_l.csv.
Only NSE sessions are kept (the frame's calendar), and only days BSE traded.

`--nano` (owner, 13 Oct 2026, TODO S57: "do it") writes a second file,
data/reference/weekly_fill_nano.parquet, so Nano Cap and Combined get the same
fill: NSE's own closes for every stock any Nano Cap list has held (the current
list and data/nanocap_membership.json), from 1 Oct 2024, read from the long
file's raw-history pack (every NSE row, SME series included) and adjusted
exactly as the app's NSE file is (nse_prices.adjusted_close with the actions
pack and NSE's yearly list: splits, bonuses, consolidations, demergers and
rights, merged as the long file merges them); before a stock listed on NSE,
BSE's closes (--bse), scaled to NSE's adjustment at the first NSE session. NSE's committed
file holds most of these stocks only from Oct 2026. The daily sync runs it
with `--if-missing`, so a stock that joins the list later is added without a
hand step. A rebuild keeps every column the file held outside today's 750, and
refuses to write one that lost any (S264 C10-037): a stock that left the Nifty
1000 keeps the closes a past month was priced on. --allow-drop writes it once
a person has checked the loss.

`--with-band` (S198 (e), 14 Dec 2026) adds the Ultra Nano price band
(data/indices/ind_ultra_nano_band.csv, every state), the stocks the January 2027
Nano list is drawn from. Without them the Ultra Nano frame's weekly fill is
skipped whole: measured 14 Dec on the folded store, NSE filled 234 of its 377
stocks with a weekly stretch (62%, under WEEKLY_FILL_MIN_COVERAGE); with them,
375 (99.5%). A flag, as --with-nifty-1000 was (S175, #615): the committed-file
test holds the file to the default set until a nightly has written the band.
The band gains 1-10 stocks a night (5-12 Dec 2026), so stocks only the band
wants rebuild the file (a ~530 MB pack download and a ~2 MB commit) only when
more than BAND_REBUILD_SHARE of the band is missing; a list member missing
rebuilds it at once, and every rebuild takes the whole band.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "reference" / "weekly_fill_extra.parquet"
NANO_OUT = ROOT / "data" / "reference" / "weekly_fill_nano.parquet"
NANO_START = pd.Timestamp("2024-10-01")
FROM_LONG = ("BIRET", "EMBASSY", "JSLL")
FROM_BSE = ("SGMART", "SHILCTECH", "TIMEX", "PICCADIL")
START, END = pd.Timestamp("2024-10-01"), pd.Timestamp("2025-10-01")

NOTES = ROOT / "data" / "nse_prices" / "notes.json"


def bse_actions(path: Path = NOTES) -> list[dict]:
    """The actions applied to BSE's raw closes: data/nse_prices/notes.json's corrections for the BSE-only
    stocks dated inside the stretch. Such an action, before the stock listed on NSE, is in no NSE list, so
    each close before its date is multiplied by its factor (the long file's rule). The SHILCTECH bonus was
    typed here until S264 C10-037 (owner, 4 Dec 2026: a price correction lives in notes.json with its
    evidence); a correction dated outside the stretch is NSE's file's own, not this one's."""
    notes = json.loads(path.read_text(encoding="utf-8"))
    return [{"symbol": c["symbol"], "ex_date": c["before"], "factor": float(c["factor"]), "evidence": c["evidence"]}
            for c in notes.get("corrections") or []
            if c["symbol"] in FROM_BSE and START < pd.Timestamp(c["before"]) <= END]


ACTIONS = bse_actions()


def isins(path: Path = ROOT / "data" / "reference" / "nse" / "equity_l.csv") -> dict[str, str]:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    key = next(k for k in rows[0] if k.strip().upper() == "ISIN NUMBER")
    return {r["SYMBOL"].strip(): r[key].strip() for r in rows}


def build(long_close: pd.DataFrame, bse: pd.DataFrame, isin_of: dict[str, str]) -> tuple[pd.DataFrame, list[dict]]:
    sessions = long_close.index[(long_close.index >= START) & (long_close.index <= END)]
    out = pd.DataFrame(index=sessions, dtype=float)
    notes = []
    for s in FROM_LONG:
        out[s] = long_close[s].reindex(sessions)
        notes.append({"symbol": s, "source": "nse_long_close", "days": int(out[s].notna().sum())})
    b = bse.copy()
    b["date"] = pd.to_datetime(b["date"])
    b = b[(b["date"] >= START) & (b["date"] <= END) & (b["shares"] > 0) & (b["close"] > 0)]
    for s in FROM_BSE:
        codes = sorted(set(b.loc[b["isin"].astype("string").str.strip() == isin_of[s], "code"]))
        if len(codes) != 1:
            raise SystemExit(f"{s}: ISIN {isin_of[s]} maps to BSE codes {codes}, not one")
        rows = b[b["code"] == codes[0]].drop_duplicates("date").set_index("date")["close"]
        out[s] = rows.reindex(sessions)
        for a in (x for x in ACTIONS if x["symbol"] == s):
            out.loc[out.index < pd.Timestamp(a["ex_date"]), s] *= a["factor"]
        notes.append({"symbol": s, "source": f"bse code {codes[0]} (ISIN {isin_of[s]})",
                      "days": int(out[s].notna().sum())})
    out.index.name = "date"
    return out.astype("float64"), notes


def the_750(root: Path = ROOT) -> set[str]:
    """Today's Total Market list: the 750, whose frame is not this file's to fill."""
    tm = pd.read_csv(root / "data" / "indices" / "ind_niftytotalmarket_list.csv")
    tm.columns = [str(c).strip() for c in tm.columns]
    return set(tm["Symbol"].astype(str).str.strip().str.upper())


def on_file(path: Path, root: Path = ROOT) -> set[str]:
    """The stocks `path` holds outside today's 750 (none without the file): a rebuild keeps them (S264 C10-037)."""
    if not path.exists():
        return set()
    return set(pd.read_parquet(path).columns.astype(str)) - the_750(root)


def nano_symbols(root: Path = ROOT) -> set[str]:
    """Every stock the Nano Cap list holds now or held at any month-end on file,
    less today's 750: the 750's frame is not this file's to change (S57 was asked
    for Nano Cap and Combined; KMEW, once on the list, would take BSE closes)."""
    from src.loaders import extra_universe_loader as xl

    syms = set(xl.members()["Symbol"].astype(str))
    path = root / "data" / "nanocap_membership.json"
    if path.exists():
        for month in json.loads(path.read_text()).get("months", {}).values():
            syms |= {str(x).strip().upper() for x in month.get("symbols", [])}
    return syms - the_750(root)


def fill_symbols(root: Path = ROOT) -> set[str]:
    """nano_symbols plus the Nifty 1000's members outside the 750: the stocks the file fills.

    Owner, 22 Nov 2026: the Nifty 1000's other members follow the 750's price process
    ("same process we must follow"), so Screener's weekly stretch is filled for them too.
    The daily sync's `--nano --if-missing` rebuilds the file when one is not on it.
    """
    syms = nano_symbols(root)
    path = root / "data" / "indices" / "ind_nifty1000_list.csv"
    if path.exists():
        listed = pd.read_csv(path)
        listed.columns = [str(c).strip() for c in listed.columns]
        syms |= set(listed["Symbol"].astype(str).str.strip().str.upper()) - the_750(root)
    return syms


# --with-band --if-missing: stocks only the band wants rebuild the file when more than this share of the band
# is missing (11 of 563 on 14 Dec 2026), about weekly on the 5-12 Dec churn; the band's frame then stays at 98%
# or more of WEEKLY_FILL_MIN_COVERAGE's 95%.
BAND_REBUILD_SHARE = 0.02


def band_symbols(root: Path = ROOT) -> set[str]:
    """The Ultra Nano price band's stocks, every state, less today's 750 (none without the band file).

    scripts/build_ultra_nano_band.py writes it nightly: ₹800 Cr or more outside the Nifty 1000, the stocks the
    January 2027 Nano list is drawn from (S198 (e)).
    """
    path = root / "data" / "indices" / "ind_ultra_nano_band.csv"
    if not path.exists():
        return set()
    band = pd.read_csv(path)
    band.columns = [str(c).strip() for c in band.columns]
    return set(band["Symbol"].dropna().astype(str).str.strip().str.upper()) - the_750(root)


def listed_after(symbols: set[str], day, root: Path = ROOT) -> set[str]:
    """The `symbols` NSE listed after `day` (its equity list's DATE OF LISTING).

    The file is read from the raw-history pack, which ends on its own last session; a
    stock listed after it has no row to fill yet and joins at the next rebuild after
    the pack covers it (CRYSTALCP and MAHACOAL, listed 26-27 Nov 2026 against a file
    ending 20 Nov). Its days since listing come from NSE's daily file meanwhile.
    """
    path = root / "data" / "reference" / "nse" / "equity_l.csv"
    try:
        eq = pd.read_csv(path, dtype=str)
    except OSError:
        return set()
    eq.columns = [str(c).strip() for c in eq.columns]
    listed = pd.to_datetime(eq["DATE OF LISTING"].str.strip(), format="%d-%b-%Y", errors="coerce")
    late = set(eq.loc[listed > pd.Timestamp(day), "SYMBOL"].astype(str).str.strip().str.upper())
    return set(symbols) & late


def file_end(path: Path):
    """The last session `path` holds, or None without the file."""
    if not path.exists():
        return None
    return pd.read_parquet(path).index.max()


def missing(path: Path, symbols: set[str]) -> set[str]:
    """The symbols `path` has no column for (all of them when there is no file)."""
    if not path.exists():
        return set(symbols)
    import pyarrow.parquet as pq

    have = set(pq.ParquetFile(path).schema_arrow.names)
    return set(symbols) - have


def list_actions(source: str) -> pd.DataFrame:
    """NSE's yearly corporate-action list: a folder or zip of the API's y<year>.json
    files (release data-latest, ref_nse_action_list_api_*.zip), or "r2" for the
    copy scripts/import_nse_history.py keeps on R2 (needs the R2 secrets)."""
    from src.loaders import nse_backfill as bf, nse_history as nh

    if source == "r2":
        from src.storage.r2 import R2Archive, R2Config
        from src.storage.reader import R2DatasetReader

        archive = R2Archive(R2Config.from_env())
        reader = R2DatasetReader(archive)
        frames = [reader.read_parquet(reader.resolve_current(nh.R2_ACTIONS_HISTORY, as_of=d.isoformat()))
                  for d in sorted(nh.r2_days(archive, nh.R2_ACTIONS_HISTORY))]
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    import zipfile

    path, rows = Path(source), []
    if path.is_dir():
        for f in sorted(path.rglob("y*.json")):
            rows += json.loads(f.read_text(encoding="utf-8"))
    else:
        with zipfile.ZipFile(path) as z:
            for name in sorted(n for n in z.namelist() if Path(n).name.startswith("y") and n.endswith(".json")):
                rows += json.loads(z.read(name))
    return bf.api_actions(rows)


def merged_actions(bc_rows: pd.DataFrame, yearly: pd.DataFrame) -> pd.DataFrame:
    """The daily Bc rows and the yearly list, one row per action, as
    scripts/nse_history_audit.read_actions merges them for the long file."""
    from src.loaders import nse_bundle as nb

    frames = []
    if len(yearly):
        frames.append(yearly.assign(source="list"))
    if len(bc_rows):
        rows = bc_rows.sort_values("r2_day", ascending=False, kind="stable") if "r2_day" in bc_rows else bc_rows
        frames.append(rows.drop(columns="r2_day", errors="ignore").assign(source="bc"))
    if not frames:
        return pd.DataFrame()
    acts = pd.concat(frames, ignore_index=True)
    acts = nb.repair_swapped_dates(acts).drop_duplicates(["symbol", "ex_date", "purpose"])
    parsed = pd.DataFrame([nb.classify_purpose(p) for p in acts["purpose"]], index=acts.index)
    acts[["kind", "price_factor"]] = parsed[["kind", "price_factor"]]
    return nb.drop_swapped_twins(acts)


def before_nse(adjusted: pd.DataFrame, raw_close: pd.DataFrame, bse: pd.DataFrame,
               isin_of: dict[str, str]) -> tuple[pd.DataFrame, list[dict]]:
    """`adjusted` with BSE's closes for the sessions before a stock's first NSE close.

    A stock that traded only on BSE before listing on NSE (ADVAIT, JAYKAY,
    SHUKRAPHAR) has no NSE row then. BSE's closes are raw: each is scaled by the
    stock's adjustment at its first NSE session (adjusted / raw close that day),
    so actions after listing reach them as they reach NSE's own closes. An
    action before listing is in no NSE list; the weekly fill's 2% check refuses
    that week. The BSE code is the one BSE files the stock's current ISIN under
    (its older rows too, whatever ISIN they carry); a stock with no single code
    is left out and listed.
    """
    out, notes = adjusted.copy(), []
    b = bse[(bse["shares"] > 0) & (bse["close"] > 0)].copy()
    b["date"] = pd.to_datetime(b["date"])
    b_isin = b["isin"].astype("string").str.strip()
    for s in adjusted.columns:
        first = adjusted[s].first_valid_index()
        if first is None or first <= adjusted.index[0] or s not in isin_of:
            continue
        codes = sorted(set(b.loc[b_isin == isin_of[s], "code"]))
        if len(codes) != 1:
            notes.append({"symbol": s, "bse": f"ISIN {isin_of[s]} maps to codes {codes}; not filled"})
            continue
        ref = raw_close.at[first, s] if s in raw_close.columns else float("nan")
        if not (pd.notna(ref) and ref > 0):
            continue
        scale = float(adjusted.at[first, s]) / float(ref)
        rows = b[b["code"] == codes[0]].drop_duplicates("date").set_index("date")["close"]
        days = adjusted.index[adjusted.index < first]
        vals = rows.reindex(days) * scale
        if not vals.notna().any():
            continue
        out.loc[days, s] = out.loc[days, s].fillna(vals.astype("float32"))
        notes.append({"symbol": s, "bse": f"code {codes[0]}", "days": int(vals.notna().sum()),
                      "until": str(first.date())})
    return out, notes


def build_nano(raw: pd.DataFrame, actions: pd.DataFrame, symbols: set[str],
               notes: dict | None = None, bse: pd.DataFrame | None = None,
               ) -> tuple[pd.DataFrame, dict]:
    """NSE-adjusted closes from NANO_START for `symbols`, as the app's NSE file adjusts them.

    `raw` is NSE's bhavcopy rows (the long file's raw pack), `actions` NSE's
    corporate-action rows (merged_actions: its actions pack and the yearly
    list, which alone carries many SME splits). A renamed stock's old symbol is
    read too and joined under the current one (nse_identity).
    """
    import src.engine.pipeline  # noqa: F401  (import order: avoids a circular import)
    from scripts.sync_nse_prices import keep_actions
    from src.loaders import nse_adjusted as na, nse_prices as npx
    from src.loaders.nse_identity import auto_renames

    raw = raw[pd.to_datetime(raw["date"]) >= NANO_START]
    wide = na.wide(raw)["close"]
    wide.index = pd.DatetimeIndex(wide.index)
    olds = {o for o, a in auto_renames(set(wide.columns)).items() if a["new_symbol"] in symbols}
    closes = wide[sorted((set(symbols) | olds) & set(wide.columns))]
    adjusted, report = npx.adjusted_close(closes, keep_actions(actions, set(closes.columns)),
                                          sorted(symbols), notes=notes)
    if bse is not None and len(bse):
        adjusted, report["from_bse"] = before_nse(adjusted, closes, bse, isins())
    adjusted.index.name = "date"
    return adjusted.astype("float32"), report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--long", type=Path)
    ap.add_argument("--bse", type=Path)
    ap.add_argument("--nano", action="store_true", help="build weekly_fill_nano.parquet instead")
    ap.add_argument("--raw-pack", type=Path, help="--nano: nse_raw_pack.parquet (release data-latest)")
    ap.add_argument("--actions-pack", type=Path, help="--nano: nse_actions_pack.parquet (release data-latest)")
    ap.add_argument("--actions-list", default=None,
                    help="--nano: NSE's yearly action list, a folder/zip of y<year>.json or 'r2'")
    ap.add_argument("--if-missing", action="store_true",
                    help="--nano: exit 0 when every Nano Cap stock is on file; else, with no packs "
                         "given, name the missing ones and exit 3")
    ap.add_argument("--nano-only", action="store_true",
                    help="--nano: only the Nano Cap list (nano_symbols), the set before 23 Nov 2026")
    ap.add_argument("--with-band", action="store_true",
                    help="--nano: add the Ultra Nano price band (band_symbols) to the set, S198 (e)")
    ap.add_argument("--allow-drop", action="store_true",
                    help="--nano: write a rebuild that lost a column the file held outside the 750")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    if args.nano:
        out = args.out or NANO_OUT
        listed = nano_symbols() if args.nano_only else fill_symbols()
        band = band_symbols() if args.with_band else set()
        symbols = listed | band
        lacking = missing(out, symbols)
        end = file_end(out)
        if end is not None and lacking:
            late = listed_after(lacking, end)
            if late:
                print(f"listed after the file's last session ({end:%d %b %Y}), not yet fillable: "
                      f"{', '.join(sorted(late))}")
            lacking -= late
        if (args.if_missing and lacking and not lacking & listed
                and len(lacking) <= BAND_REBUILD_SHARE * len(band)):
            print(f"{len(lacking)} Ultra Nano band stocks not on file, {BAND_REBUILD_SHARE:.0%} of the band's "
                  f"{len(band)} or fewer; the next rebuild takes them: {', '.join(sorted(lacking)[:20])}")
            return 0
        if args.if_missing and not lacking:
            print(f"{out.name}: all {len(symbols)} Nano Cap stocks on file")
            return 0
        if not (args.raw_pack and args.actions_pack):
            if args.if_missing:
                print(f"{len(lacking)} Nano Cap stocks not on file: {', '.join(sorted(lacking)[:20])}")
                return 3
            ap.error("--nano needs --raw-pack and --actions-pack")
        from src.loaders import nse_prices as npx

        data = npx.load()
        yearly = list_actions(args.actions_list) if args.actions_list else pd.DataFrame()
        actions = merged_actions(pd.read_parquet(args.actions_pack), yearly)
        print(f"actions: {len(actions):,} ({len(yearly):,} from the yearly list)")
        bse = (pd.read_parquet(args.bse, columns=["date", "code", "close", "shares", "isin"])
               if args.bse else None)
        had = on_file(out)
        if had - symbols:
            print(f"kept from {out.name}, on no list now: {', '.join(sorted(had - symbols))}")
        frame, report = build_nano(pd.read_parquet(args.raw_pack), actions,
                                   symbols | had, notes=data["notes"] if data else None, bse=bse)
        lost = had - set(frame.columns)
        if lost and not args.allow_drop:
            print(f"::error::{out.name} not written: the rebuild has no closes for {len(lost)} stocks the "
                  f"file holds ({', '.join(sorted(lost)[:20])}); the committed file is kept. "
                  f"--allow-drop writes it once the loss is checked.")
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        frame.to_parquet(out, compression="zstd")
        print({k: v for k, v in report.items() if k != "renames_landed"})
        print(f"wrote {out}: {frame.shape[0]} sessions x {frame.shape[1]} stocks "
              f"({len(lacking)} were not on file)")
        return 0
    if not (args.long and args.bse):
        ap.error("--long and --bse are required (or --nano)")
    args.out = args.out or OUT
    frame, notes = build(pd.read_parquet(args.long),
                         pd.read_parquet(args.bse, columns=["date", "code", "close", "shares", "isin"]), isins())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(args.out)
    for n in notes:
        print(n)
    print(f"wrote {args.out}: {frame.shape[0]} sessions x {frame.shape[1]} stocks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
