#!/usr/bin/env python3
"""S278: rehearse the January cycle in a sandbox checkout, nothing published.

Plan, inputs and pass rules: docs/archive/S278_REHEARSAL_PLAN_2026-12-05.md.

    python scripts/rehearse_january.py init --sandbox DIR [--ref HEAD]
    python scripts/rehearse_january.py prepare --sandbox DIR --store screener_prices.parquet \
        --closes nse_closes.parquet --through 2026-12-30

`init` makes DIR a detached git worktree of --ref and marks it as a sandbox.

`prepare` writes, inside the marked sandbox only:
- one row per session after each file's last real date, through --through. Each
  price moves by a made-up daily step (a seeded random walk, --sigma, 1.5% a day
  by default; --sigma 0 carries every price flat). The step depends only on the
  name and the date, so a stock moves the same in every file. Flat prices would
  make the 31 Dec and 1 Jan closes equal, and a fill one session off would pass;
  moving prices also change the ranks, so the January book differs from
  December's and the buys and sells are exercised. Volumes, P/E, P/B and yields
  are carried flat;
- the files: data/nse_prices/closes.parquet (read before the published copy,
  nse_prices.closes_path), data/benchmarks.csv, data/benchmark_indices.csv,
  data/nse_indices_recent.csv (the sessions after data/nse_indices_history.parquet,
  which is left alone: nse_indices.read_compact joins the two),
  data/nse_total_market.csv and data/former_member_prices.parquet;
- the Screener store, to DIR/serve/screener_prices.parquet. Serve that folder with
  `python -m http.server` and point UMIYA_SCREENER_URL at it: with no R2 keys the
  store is read from that URL (config.SCREENER_STORE_URL).

The sessions are the weekdays NSE's holiday file does not name. A year the file
does not cover yet counts every weekday, and the run says so.

The prices after the last real close are made up, so a rehearsal tests the
mechanics only: dates, rules, files, the freeze, the replay and the pages.

Then run the cycle's offline steps under `faketime`, in the order the plan
gives, with `update_track_record --archive-dir`.
"""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".rehearsal-sandbox"
SOURCE = "rehearsal"
SIGMA = 0.015
WIDE = ("data/former_member_prices.parquet",)
LONG = {  # file -> the column naming the series
    "data/benchmark_indices.csv": "index",
    "data/nse_indices_recent.csv": "key",
}
PRICE_FIELDS = {"Close", "close", "nifty500", "nifty50"}  # the store's per-stock field; the CSVs' columns
# One index has a different name in each file; it must move the same in all of them, or the cross-checks
# between them (benchmark_indices.cross_check, build_benchmarks --audit) refuse the made-up rows.
BENCHMARK_COLUMNS = {"nifty500": "nifty_500", "nifty50": "nifty_50"}


def benchmark_index_names() -> dict[str, str]:
    """data/benchmark_indices.csv's keys -> their name in NSE's index files (nifty50 -> nifty_50)."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import benchmark_indices
    return {k: benchmark_indices.nse_key(k) for k in benchmark_indices.SERIES}


def path(name: str, days: list[pd.Timestamp], sigma: float) -> np.ndarray:
    """The made-up price of `name` on each of `days`, as a multiple of its last real close: the product of
    one N(0, sigma) log step per day, seeded by the name and the date (so the same in every file)."""
    if not sigma or not days:
        return np.ones(len(days))
    steps = [np.random.default_rng(int.from_bytes(
        hashlib.sha256(f"{name}|{d:%Y-%m-%d}".encode()).digest()[:8], "big")).standard_normal() for d in days]
    return np.exp(np.cumsum(sigma * np.asarray(steps)))


def sessions(after, through, holidays_csv: Path) -> tuple[list[pd.Timestamp], list[int]]:
    """The weekdays after `after` through `through` that the holiday file does not name, and the
    years among them that the file does not cover (every weekday counts there)."""
    hol = pd.read_csv(holidays_csv)
    days = set(pd.to_datetime(hol["date"]).dt.normalize())
    covered = {d.year for d in days}
    out = [d for d in pd.bdate_range(pd.Timestamp(after) + pd.Timedelta(days=1), pd.Timestamp(through))
           if d not in days]
    return out, sorted({d.year for d in out} - covered)


def extend_wide(frame: pd.DataFrame, days: list[pd.Timestamp], sigma: float = 0.0) -> pd.DataFrame:
    """`frame` (dates down, series across) with a row per new day: its last row, each price column moved
    along `path` (columns (symbol, field) move when field is a price; plain columns are all prices)."""
    new = [d for d in days if d > frame.index.max()]
    if not new:
        return frame
    tail = pd.DataFrame([frame.iloc[-1].to_numpy()] * len(new), index=pd.DatetimeIndex(new),
                        columns=frame.columns)
    for col in frame.columns:
        name, field = col if isinstance(col, tuple) else (col, "close")
        if field in PRICE_FIELDS:
            tail[col] = tail[col].to_numpy(dtype=float) * path(str(name), new, sigma)
    tail = tail.astype(frame.dtypes.to_dict())
    tail.index.name = frame.index.name
    return pd.concat([frame, tail])


def extend_long(frame: pd.DataFrame, days: list[pd.Timestamp], key: str, sigma: float = 0.0,
                names: dict[str, str] | None = None) -> pd.DataFrame:
    """A long file (date, key, values): the last row of each key still current (on the file's last
    date) on every new day, its close moved along `path` (under its name in `names`, if there). A series
    that stopped earlier stays stopped."""
    names = names or {}
    dates = pd.to_datetime(frame["date"])
    last = frame.assign(_d=dates).sort_values("_d").groupby(key, sort=False).tail(1)
    last = last[last["_d"] == dates.max()]
    rows = []
    for _, row in last.iterrows():
        new = [d for d in days if d > row["_d"]]
        for d, f in zip(new, path(names.get(str(row[key]), str(row[key])), new, sigma)):
            r = row.drop("_d").copy()
            r["date"] = d if pd.api.types.is_datetime64_any_dtype(frame["date"]) else d.strftime("%Y-%m-%d")
            for c in PRICE_FIELDS & set(r.index):
                r[c] = float(r[c]) * f
            if "source" in r.index:
                r["source"] = SOURCE
            rows.append(r)
    if not rows:
        return frame
    return pd.concat([frame, pd.DataFrame(rows, columns=frame.columns)], ignore_index=True)


def _require_sandbox(sandbox: Path) -> Path:
    sandbox = sandbox.resolve()
    if not (sandbox / MARKER).exists():
        raise SystemExit(f"{sandbox} is not a rehearsal sandbox (no {MARKER}); run `init` first.")
    return sandbox


def init(sandbox: Path, ref: str) -> int:
    sandbox = sandbox.resolve()
    if sandbox.exists():
        raise SystemExit(f"{sandbox} exists; give a new folder.")
    subprocess.run(["git", "worktree", "add", "--detach", str(sandbox), ref], cwd=ROOT, check=True)
    (sandbox / MARKER).write_text(f"S278 rehearsal sandbox of {ref}; its data/ is scratch, never committed.\n")
    print(f"sandbox {sandbox} at {ref}")
    return 0


def prepare(sandbox: Path, store: Path, closes: Path, through: str, sigma: float = SIGMA) -> int:
    sandbox = _require_sandbox(sandbox)
    hol = sandbox / "data" / "reference" / "nse" / "holidays.csv"
    report = []

    def plan(last) -> list[pd.Timestamp]:
        days, uncovered = sessions(last, through, hol)
        if uncovered:
            report.append(f"no NSE holidays for {uncovered}: every weekday there counts as a session")
        return days

    st = pd.read_parquet(store)
    serve = sandbox / "serve"
    serve.mkdir(exist_ok=True)
    out = extend_wide(st, plan(st.index.max()), sigma)
    out.to_parquet(serve / "screener_prices.parquet")
    report.append(f"store {st.index.max():%Y-%m-%d} -> {out.index.max():%Y-%m-%d} ({len(out) - len(st)} sessions)")

    nse = pd.read_parquet(closes)
    path_ = sandbox / "data" / "nse_prices" / "closes.parquet"
    out = extend_wide(nse, plan(nse.index.max()), sigma)
    out.to_parquet(path_)
    report.append(f"NSE closes -> {out.index.max():%Y-%m-%d}")

    bench_path = sandbox / "data" / "benchmarks.csv"
    bench = pd.read_csv(bench_path)
    last = pd.Timestamp(bench["date"].iloc[-1])
    days = plan(last)
    add = pd.DataFrame([{**bench.iloc[-1].to_dict(), "date": d.strftime("%Y-%m-%d"), "source": SOURCE} for d in days])
    for c in ("nifty500", "nifty50"):
        if len(add):
            add[c] = add[c].astype(float) * path(BENCHMARK_COLUMNS[c], days, sigma)
    if len(add):
        pd.concat([bench, add], ignore_index=True).to_csv(bench_path, index=False)
    report.append(f"benchmarks.csv +{len(add)}")

    tm_path = sandbox / "data" / "nse_total_market.csv"  # date, close: the pages' Nifty Total Market
    tm = pd.read_csv(tm_path)
    days = plan(pd.Timestamp(tm["date"].iloc[-1]))
    if days:
        add = pd.DataFrame({"date": [d.strftime("%Y-%m-%d") for d in days],
                            "close": float(tm["close"].iloc[-1]) * path("nifty_total_market", days, sigma)})
        pd.concat([tm, add], ignore_index=True).to_csv(tm_path, index=False)
    report.append(f"nse_total_market.csv +{len(days)}")

    for rel in WIDE:
        p = sandbox / rel
        f = pd.read_parquet(p)
        extend_wide(f, plan(f.index.max()), sigma).to_parquet(p)
        report.append(f"{rel} -> {through}")
    for rel, key in LONG.items():
        p = sandbox / rel
        f = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
        days = plan(pd.to_datetime(f["date"]).max())
        g = extend_long(f, days, key, sigma, benchmark_index_names() if key == "index" else None)
        (g.to_parquet(p, index=False) if p.suffix == ".parquet" else g.to_csv(p, index=False))
        report.append(f"{rel} +{len(g) - len(f)} rows")
    for line in dict.fromkeys(report):
        print("  " + line)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("init")
    a.add_argument("--sandbox", type=Path, required=True)
    a.add_argument("--ref", default="HEAD")
    p = sub.add_parser("prepare")
    p.add_argument("--sandbox", type=Path, required=True)
    p.add_argument("--store", type=Path, required=True, help="screener_prices.parquet (the release asset)")
    p.add_argument("--closes", type=Path, required=True, help="nse_closes.parquet (the release asset)")
    p.add_argument("--through", required=True, help="the last session to add, e.g. 2026-12-30")
    p.add_argument("--sigma", type=float, default=SIGMA, help="the made-up daily price step (0: flat)")
    args = ap.parse_args(argv)
    if args.cmd == "init":
        return init(args.sandbox, args.ref)
    return prepare(args.sandbox, args.store, args.closes, args.through, args.sigma)


if __name__ == "__main__":
    sys.exit(main())
