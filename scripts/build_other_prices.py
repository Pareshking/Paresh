#!/usr/bin/env python3
"""The fear index, government bonds, overnight money and gold by day, for the new pages (S389).

    python scripts/build_other_prices.py --store nse_indices.parquet                              # nse_indices.yml: fear index, bonds, overnight money
    python scripts/build_other_prices.py --pack data_cache/nse_long/nse_raw_pack.parquet           # nse_long_prices.yml: gold

Nothing new is downloaded: the first reads the index store that job has just brought up to date, the second the raw daily rows of the long file.
One thing is asked for once: the fear index before the store's first day (about 20 requests, July 2010 on), from the exchange's history.
A day already written keeps its figure; a night's file that disagrees with it is said in the log and not taken.

Read by: src/loaders/other_prices.py (Dashboard, Market).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.loaders import other_prices as op  # noqa: E402

FEAR_SINCE = pd.Timestamp("2010-07-01")
HISTORY_PATH, HISTORY_PAGE = "/api/historicalOR/vixhistory?from={:%d-%m-%Y}&to={:%d-%m-%Y}", "/reports-indices-historical-vix"
FUND = "GOLDBEES"
SPLITS = (10, 100)                 # how many units one may become; nothing else divides a gold price by ten in a day
MOST_ROWS = 70
MAX_DAY = .15                      # gold's largest day since 2008 in this fund was 10.5% (30 January 2026)


def fear_before(start: pd.Timestamp, first: pd.Timestamp, get=None, wait: float = 2.0) -> pd.Series:
    """The fear index from `start` to the day before `first`, 85 days a request: the exchange answers with 70 days at most. A refusal ends it; what
    came is kept, and the next night goes on from there."""
    from src.core import nse_web
    get = get or (lambda path: nse_web.get(path, page=HISTORY_PAGE)[0])
    out = {}
    while start < first:
        end = min(start + pd.Timedelta(days=85), first - pd.Timedelta(days=1))
        r = get(HISTORY_PATH.format(start, end))
        rows = json.loads(r.content).get("data") if r.status_code == 200 else None
        if rows is None or len(rows) >= MOST_ROWS:
            print(f"::warning::fear index: {f'HTTP {r.status_code}' if rows is None else f'{len(rows)} days at once, some may be missing'} for {start:%b %Y}; asked for again")
            break
        out |= {pd.to_datetime(row["EOD_TIMESTAMP"], format="%d-%b-%Y"): float(row["EOD_CLOSE_INDEX_VAL"]) for row in rows}
        start = end + pd.Timedelta(days=1)
        time.sleep(wait)
    return pd.Series(out, dtype="float64").sort_index()


def merge(held: pd.DataFrame, new: pd.DataFrame, name: str) -> pd.DataFrame:
    """`held` with the days and the empty places `new` fills. A figure already written stays."""
    if held.empty:
        return new.sort_index()
    both = held.index.intersection(new.index)
    a, b = held.loc[both], new.loc[both].reindex(columns=held.columns)
    off = ((a / b - 1).abs() > 1e-4) & a.notna() & b.notna()
    for day in off.index[off.any(axis=1)][:5]:
        print(f"::warning::{name}: {day:%Y-%m-%d} is held as {a.loc[day].tolist()} and comes as {b.loc[day].tolist()}; the held one stays")
    return held.combine_first(new).sort_index()[list(held.columns)]


def readings(store: pd.DataFrame, held: pd.DataFrame, fear=fear_before) -> pd.DataFrame:
    s = store[store["key"].isin(op.KEYS.values())]
    new = s.pivot_table(index=pd.to_datetime(s["date"]), columns="key", values="close", aggfunc="last").reindex(columns=list(op.KEYS.values()))
    new.columns = list(op.KEYS)
    new = new[(new > 0).any(axis=1)]
    if new["vix"].dropna().empty:
        raise ValueError("the index store holds no fear index")
    first = new["vix"].dropna().index[0]
    early = held["vix"].dropna()[:first - pd.Timedelta(days=1)]
    start = FEAR_SINCE if early.empty else early.index[-1] + pd.Timedelta(days=1)
    if (first - start).days > 10:                       # once: the store's own first day follows on it afterwards
        early = fear(start, first)
        if len(early):
            new = new.combine_first(early.to_frame("vix").reindex(columns=new.columns))
    return merge(held, new.astype("float64"), "readings")


def gold(pack: Path, held: pd.DataFrame) -> pd.DataFrame:
    """One unit's close on every session, in today's units. The raw file repeats the day before on holidays: those days go, from `held` too."""
    from src.loaders.price_limits import copies_in
    raw = pd.read_parquet(pack, columns=["date", "close", "volume"], filters=[("symbol", "==", FUND)])
    raw = raw.assign(date=pd.to_datetime(raw["date"]).astype("datetime64[ns]"))
    copies = copies_in(pack)
    raw, held = raw[~raw["date"].isin(copies)], held[~held.index.isin(copies)]
    s = raw[raw["close"] > 0].drop_duplicates("date", keep="last").set_index("date")["close"].sort_index().astype("float64")
    if len(s) < 200:
        raise ValueError(f"only {len(s)} days of {FUND}")
    step = s / s.shift()
    for day in step.index[(step < .5) | (step > 2)]:
        k = next((n for n in SPLITS if abs(step[day] * n - 1) < MAX_DAY), None)
        if k is None:
            raise ValueError(f"{FUND} moved {step[day]:.3f} times on {day:%Y-%m-%d}: neither a split into {SPLITS} nor a day of gold")
        s[:day - pd.Timedelta(days=1)] /= k
        print(f"gold: one unit became {k} on {day:%Y-%m-%d}")
    new = s.round(4).to_frame("close")
    if len(held) and len(both := held.index.intersection(new.index)) and (scale := float((new.loc[both, "close"] / held.loc[both, "close"]).median())) < .5:
        held = held * scale                            # it split since: the days written before are of the older units
    return merge(held, new, "gold")


def _held(path: Path, columns: list[str]) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame(columns=columns, index=pd.DatetimeIndex([], name="date"), dtype="float64")
    return pd.read_csv(path, parse_dates=["date"]).set_index("date")[columns].astype("float64")


def _write(path: Path, d: pd.DataFrame) -> None:
    d.rename_axis("date").to_csv(path, date_format="%Y-%m-%d", float_format="%.10g", lineterminator="\n")
    print(f"{path.name}: {len(d)} days, {d.index[0]:%Y-%m-%d} to {d.index[-1]:%Y-%m-%d}, {path.stat().st_size // 1024} KB; "
          + ", ".join(f"{c} from {d[c].dropna().index[0]:%b %Y}" for c in d if d[c].notna().any()))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--store", type=Path)
    ap.add_argument("--pack", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "data")
    a = ap.parse_args(argv)
    if not a.store and not a.pack:
        ap.error("give --store or --pack")
    if a.store:
        path = a.out / op.READINGS.name
        _write(path, readings(pd.read_parquet(a.store, columns=["date", "key", "close"]), _held(path, list(op.KEYS))))
    if a.pack:
        path = a.out / op.GOLD.name
        _write(path, gold(a.pack, _held(path, ["close"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
