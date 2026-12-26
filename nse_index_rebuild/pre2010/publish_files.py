"""The files the Backtest reads for the years before 2010, and the full record they are cut from (S334).

    python nse_index_rebuild/pre2010/publish_files.py raw ZIPS OUT      # every row NSE printed, Nov 1994 to 2009, one parquet
    python nse_index_rebuild/pre2010/publish_files.py files FULL OUT    # from build_prices.py's file: what is published
    python nse_index_rebuild/pre2010/publish_files.py lists             # data/reference/early_lists.json, committed

nse_early_raw.parquet    every share, every line, as NSE printed it: open, high, low, close, volume, value. build_prices.py reads it.
nse_early_full.parquet   each Nifty 500 member's day: the same, with the factor, the adjusted close, the days since its session before,
                         its share of NSE's trading, its industry and sector. The research scripts read it; a new setting starts here.
nse_early_close.parquet  adjusted closes, a column a share, blank on a day without a trade: the Backtest page.
nse_early_value.parquet  traded value in Rs crore, and all of NSE's in ALL: the Backtest page, when a floor is set.
nse_early_report.json    what the build found.

User, 26 Dec 2026: "This will helps in saving all the data so in future if we want to add any additional parameters we can add it".
.github/workflows/nse_early_prices.yml runs it when a file of this folder changes on main.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LISTS = ROOT / "data" / "reference" / "early_lists.json"
ALL = "ALL"                     # no NSE ticker is this word (checked below)
CR = 1e7
# What the build of 26 Dec 2026 held: a later one with less is a failed download, not a correction.
LEAST = {"rows": 1_880_000, "companies": 900, "sessions": 3_090}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod      # read_day is sent to other processes
    spec.loader.exec_module(mod)
    return mod


bp, build = _load("s331_build_prices", HERE / "build_prices.py"), _load("s331_build", HERE / "build.py")


def raw(zips: Path, out: Path) -> Path:
    days = [p for p in sorted(zips.glob("*.zip")) if p.stem <= bp.END.replace("-", "")]
    with ProcessPoolExecutor() as ex:
        rows = pd.concat(ex.map(partial(bp.read_day, every=True), days, chunksize=50), ignore_index=True)
    rows = rows.sort_values(["date", "symbol", "series"], kind="stable")
    if rows["date"].nunique() < 3_700:
        raise SystemExit(f"only {rows['date'].nunique()} sessions read from {zips}: a download failed")
    path = out / "nse_early_raw.parquet"
    rows.to_parquet(path, index=False, compression="zstd")
    print(f"{len(rows):,} rows, {rows['symbol'].nunique():,} tickers, {rows['date'].min():%d %b %Y} to {rows['date'].max():%d %b %Y} -> {path}")
    return path


def files(full: Path, out: Path) -> dict:
    p = pd.read_parquet(full)
    if ALL in set(p["company"]):
        raise SystemExit(f"{ALL} is a ticker")
    close = p.pivot(index="date", columns="company", values="adj_close").astype("float32")
    value = (p.pivot(index="date", columns="company", values="value") / CR).astype("float32")
    # All of NSE's turnover that day, from each row's own share of it: the largest share is the least rounded.
    big = p.loc[p.groupby("date")["market_share"].idxmax()].set_index("date")
    value[ALL] = (big["value"] / big["market_share"] * 1e6 / CR).astype("float32")
    got = {"rows": len(p), "companies": p["company"].nunique(), "sessions": len(close)}
    small = {k: (got[k], LEAST[k]) for k in LEAST if got[k] < LEAST[k]}
    bad = {"a close of 0 or less": int((p["adj_close"] <= 0).sum()), "a row twice": int(p.duplicated(["company", "date"]).sum())}
    if small or any(bad.values()):
        raise SystemExit(f"not published: {small} {bad}")
    out.mkdir(parents=True, exist_ok=True)
    p.to_parquet(out / "nse_early_full.parquet", index=False, compression="zstd")
    close.to_parquet(out / "nse_early_close.parquet", compression="zstd")
    value.to_parquet(out / "nse_early_value.parquet", compression="zstd")
    report = {"built": f"{dt.datetime.now(dt.UTC):%Y-%m-%dT%H:%M:%SZ}", "first_session": f"{close.index[0]:%Y-%m-%d}",
              "last_session": f"{close.index[-1]:%Y-%m-%d}", **got, "actions": len(pd.read_csv(HERE / "actions.csv"))}
    (out / "nse_early_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report))
    return report


def _steps(dated: dict[str, set[str]]) -> dict:
    days = sorted(dated)
    out = {"baseline": {"date": days[0], "symbols": sorted(dated[days[0]])}, "changes": []}
    for a, b in zip(days[:-1], days[1:]):
        if dated[a] != dated[b]:
            out["changes"].append({"date": b, "added": sorted(dated[b] - dated[a]), "removed": sorted(dated[a] - dated[b])})
    return out


def lists() -> dict:
    """The Nifty 500, Nifty 50 and Next 50 before 2010, in the tickers the prices are filed under, and each share's sector."""
    key, names = bp.chains(), build.names()
    of = lambda tickers: {key[t] for t in tickers.split() if t in key}  # noqa: E731
    out = {"nifty_500": _steps({d: set().union(*(of(names[n]["nse_tickers"]) for n in m)) for d, m in build.timeline(build.events()).items()})}
    ix = _load("s331_main_indices", HERE.parent / "main_indices" / "indices.py").timelines()
    for index in ("nifty_50", "nifty_next_50"):
        out[index] = _steps({d: set().union(*(of(t) for t in m.values())) for d, m in ix[index].items() if d < build.END})
    lab = pd.read_csv(HERE / "industry.csv", dtype=str, keep_default_na=False).sort_values("from", kind="stable")
    sec = {}
    for r in lab.itertuples():
        for c in of(names[r.name]["nse_tickers"]) if r.name in names and r.sector else ():
            sec[c] = r.sector
    return {"about": "Written by nse_index_rebuild/pre2010/publish_files.py lists from the folder's own tables; read by src/engine/early_history.py",
            "indices": out, "sectors": dict(sorted(sec.items()))}


def main(argv: list[str]) -> int:
    if argv[:1] == ["raw"]:
        raw(Path(argv[1]), Path(argv[2]))
    elif argv[:1] == ["files"]:
        files(Path(argv[1]), Path(argv[2]))
    elif argv == ["lists"]:
        LISTS.write_text(json.dumps(lists(), separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
        print(LISTS, LISTS.stat().st_size)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
