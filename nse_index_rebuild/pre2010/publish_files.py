"""The files the Backtest reads for the years before 2010, and the full record they are cut from (S334).

    python nse_index_rebuild/pre2010/publish_files.py raw ZIPS OUT      # every row NSE printed, Nov 1994 to 2009, one parquet
    python nse_index_rebuild/pre2010/publish_files.py bse OUT           # BSE's daily table, from R2
    python nse_index_rebuild/pre2010/publish_files.py files FULL OUT    # from build_prices.py's file: what is published
    python nse_index_rebuild/pre2010/publish_files.py ohlcv FULL BSE OUT   # the whole adjusted bar (S338); BSE is bse_history.parquet
    python nse_index_rebuild/pre2010/publish_files.py lists             # data/reference/early_lists.json, committed

nse_early_raw.parquet          every share, every line, as NSE printed it: open, high, low, close, volume, value. build_prices.py reads it.
nse_before_2010_full.parquet   each Nifty 500 member's day: the same, with the factor, the adjusted close, the days since its session before,
                               its share of NSE's trading, its industry and sector. The research scripts read it; a new setting starts here.
nse_before_2010_close.parquet  adjusted closes, a column a share, NSE's or on a day without one BSE's; blank when neither traded: the fixed
                               input of the one price file (scripts/build_price_history.py).
nse_before_2010_value.parquet  traded value in Rs crore on NSE and BSE together, and in ALL that of all of NSE and of these companies on BSE: the
                               same file's traded value. BSE had 43% of the money in these companies in 1998-2000 (F91).
nse_early_ohlcv.parquet        the same closes with the day's open, high, low and volume on their basis, one row a share and session, the columns of
                               src/loaders/nse_ohlcv.py. For another site of the owner's; on the release only, no page here reads it.
nse_before_2010_report.json    what the build found.

**nse_early_close, _value and _full.parquet are not written any more (S402).** They stay as they were on 2 January 2027: with
config.ONE_PRICE_FILE off the Backtest reads them, and its figures are those of that day. They go on the user's word alone.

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
MADE = "nse_before_2010"        # the names src/loaders/price_history.py gives its input (EARLY_CLOSE, EARLY_VALUE, EARLY_FULL)
ALL = "ALL"                     # no NSE ticker is this word (checked below)
CR = 1e7
# What the build of 27 Dec 2026 held: a later one with less is a failed download, not a correction.
LEAST = {"rows": 1_975_000, "rows_from_bse": 90_000, "companies": 900, "sessions": 3_090}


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


def bse(out: Path) -> Path:
    """R2's copy of BSE's daily table; its size and SHA-256 are checked against the manifest."""
    sys.path.insert(0, str(ROOT))
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    reader = R2DatasetReader(R2Archive(R2Config.from_env()))
    ref = reader.resolve_current("reference/bse_history")
    path = out / "bse_history.parquet"
    path.write_bytes(reader.read_bytes(ref))
    print(f"BSE's table of {ref.as_of}, {path.stat().st_size / 1e6:.0f} MB")
    return path


def files(full: Path, out: Path) -> dict:
    p = pd.read_parquet(full)
    if ALL in set(p["company"]):
        raise SystemExit(f"{ALL} is a ticker")
    close = p.pivot(index="date", columns="company", values="adj_close").astype("float32")
    p["both"] = p["value"].fillna(0.0) + p["bse_value"].fillna(0.0)
    value = (p.pivot(index="date", columns="company", values="both") / CR).astype("float32")
    p = p.drop(columns="both")
    # All of NSE's turnover that day, from each row's own share of it: the largest share is the least rounded.
    big = p.loc[p.groupby("date")["market_share"].idxmax()].set_index("date")
    value[ALL] = ((big["value"] / big["market_share"] * 1e6 + p.groupby("date")["bse_value"].sum()) / CR).astype("float32")
    got = {"rows": len(p), "rows_from_bse": int(p["exchange"].eq("BSE").sum()), "companies": p["company"].nunique(), "sessions": len(close)}
    small = {k: (got[k], LEAST[k]) for k in LEAST if got[k] < LEAST[k]}
    bad = {"a close of 0 or less": int((p["adj_close"] <= 0).sum()), "a row twice": int(p.duplicated(["company", "date"]).sum())}
    if small or any(bad.values()):
        raise SystemExit(f"not published: {small} {bad}")
    out.mkdir(parents=True, exist_ok=True)
    p.to_parquet(out / f"{MADE}_full.parquet", index=False, compression="zstd")
    close.to_parquet(out / f"{MADE}_close.parquet", compression="zstd")
    value.to_parquet(out / f"{MADE}_value.parquet", compression="zstd")
    report = {"built": f"{dt.datetime.now(dt.UTC):%Y-%m-%dT%H:%M:%SZ}", "first_session": f"{close.index[0]:%Y-%m-%d}",
              "last_session": f"{close.index[-1]:%Y-%m-%d}", **got, "actions": len(pd.read_csv(HERE / "actions.csv"))}
    (out / f"{MADE}_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report))
    return report


def ohlcv(full: Path, bse_file: Path, out: Path) -> dict:
    """nse_early_ohlcv.parquet from build_prices.py's file: on a day taken from BSE, BSE's own open, high and low."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import nse_ohlcv

    key = bp.chains()
    p = pd.read_parquet(full, columns=["company", "date", "open", "high", "low", "close", "volume", "value", "bse_value", "factor", "adj_close", "series", "exchange"])
    p = p.sort_values(["company", "date"], kind="stable").reset_index(drop=True)
    p["share_factor"] = bp.share_factors(p, pd.read_csv(HERE / "actions.csv", parse_dates=["date"]), key)
    b = pd.read_parquet(bse_file, columns=["company", "date", "open", "high", "low", "close", "volume"])
    b = b[b["date"].le(p["date"].max()) & b["close"].gt(0)].astype({"company": str, "volume": float})
    b["company"] = b["company"].map(lambda names: sorted({key.get(t, t) for t in names.split()}))        # as bse_days.add reads it
    b = b.explode("company").drop_duplicates(["company", "date", "close", "volume"]).set_index(["company", "date", "close", "volume"])
    taken = p["exchange"].eq("BSE")
    bars = b.reindex(pd.MultiIndex.from_frame(p.loc[taken, ["company", "date", "close", "volume"]]))
    p["value"] = p["value"].where(~taken, p["bse_value"]).astype("float32")
    prices = ["open", "high", "low"]
    p.loc[taken, prices] = bars[prices].to_numpy()
    p[prices] = p[prices].where(p[prices] > 0)
    for f in prices:
        p[f] = (p[f] * p["factor"]).astype("float32")
    p = p.rename(columns={"company": "ticker", "close": "raw_close", "factor": "price_factor"}).assign(
        close=p["adj_close"].astype("float32"), volume=(p["volume"] / p["share_factor"]).astype("float32"), raw_close=p["close"].astype("float32"))
    p = p.astype({"ticker": "category", "series": "category", "exchange": "category", "date": "datetime64[ns]"})[nse_ohlcv.COLUMNS]
    out.mkdir(parents=True, exist_ok=True)
    nse_ohlcv.write(p, out / nse_ohlcv.EARLY_FILE)
    report = nse_ohlcv.summary(p)
    print(json.dumps(report))
    if report["rows"] < LEAST["rows"]:
        raise SystemExit(f"not published: {report['rows']:,} rows")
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
    lives = pd.read_csv(HERE / "lives.csv", dtype=str)
    life = {}
    for r in lives.itertuples():
        life.setdefault(r.company, []).append((r.first_trade, r.last_trade))

    def one_of(tickers: str, day: str) -> set[str]:
        """The company's key that day: a name whose tickers became two companies (Bajaj Auto, TVS, Sterlite) counts once."""
        k = of(tickers)
        if len(k) < 2:
            return k
        then = {c for c in k if any(a <= max(day, bp.START) <= b for a, b in life.get(c, ()))}
        if len(then) != 1:
            raise SystemExit(f"{tickers} on {day}: {sorted(then)}")
        return then

    for index in ("nifty_50", "nifty_next_50"):
        out[index] = _steps({d: set().union(*(one_of(t, d) for t in m.values())) for d, m in ix[index].items() if d < build.END})
    lab = pd.read_csv(HERE / "industry.csv", dtype=str, keep_default_na=False).sort_values("from", kind="stable")
    sec = {}
    for r in lab.itertuples():
        for c in of(names[r.name]["nse_tickers"]) if r.name in names and r.sector else ():
            sec[c] = r.sector
    ends = pd.read_csv(HERE / "endings.csv", dtype=str, keep_default_na=False)
    nothing = sorted({key.get(c, c) for c in ends.loc[ends["holder_got"].str.startswith("nothing"), "company"]})
    return {"about": "Written by nse_index_rebuild/pre2010/publish_files.py lists from the folder's own tables; read by src/engine/early_history.py",
            "indices": out, "sectors": dict(sorted(sec.items())),
            # Its holder was paid, or kept the successor: the last price stands (period_rules). `nothing`: the terms gave him nothing.
            "paid": [c for c in bp.ended("merged", "restructured", "delisted", key=key) if c not in nothing], "nothing": nothing}


def main(argv: list[str]) -> int:
    if argv[:1] == ["raw"]:
        raw(Path(argv[1]), Path(argv[2]))
    elif argv[:1] == ["bse"]:
        bse(Path(argv[1]))
    elif argv[:1] == ["files"]:
        files(Path(argv[1]), Path(argv[2]))
    elif argv[:1] == ["ohlcv"]:
        ohlcv(Path(argv[1]), Path(argv[2]), Path(argv[3]))
    elif argv == ["lists"]:
        LISTS.write_text(json.dumps(lists(), separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
        print(LISTS, LISTS.stat().st_size)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
