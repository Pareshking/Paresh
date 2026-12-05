#!/usr/bin/env python3
"""S278: rehearse the January cycle in a sandbox checkout, nothing published.

Plan, inputs and pass rules: docs/archive/S278_REHEARSAL_PLAN_2026-12-05.md.

    python scripts/rehearse_january.py init --sandbox DIR [--ref HEAD]
    python scripts/rehearse_january.py prepare --sandbox DIR --store screener_prices.parquet \
        --closes nse_closes.parquet --long DIR_OF_LONG_FILES --through 2026-12-30
    faketime "2026-12-30 16:30:00" python scripts/rehearse_january.py night --sandbox DIR \
        --cache CACHE --url http://127.0.0.1:8765 [--momentum]
    faketime "2026-12-30 16:30:00" python scripts/rehearse_january.py status --sandbox DIR --session 2026-12-30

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
  store is read from that URL (config.SCREENER_STORE_URL);
- with --long (a folder holding the release's nse_long_close.parquet, nse_long_value.parquet
  and nse_long_report.json), NSE's long file to DIR/serve/, the closes walked as above, the
  traded value flat and the report re-dated; UMIYA_NSE_LONG_URL points at the same folder
  (the Backtest's prices, breadth and the all-time highs' weekly years read it);
- market caps (data/nse_market_caps.csv: the caps of the last date moved with their stock's
  price), all-time highs (data/nse_all_time_highs.csv: raised where a made-up close passes
  them), NSE's sessions (data/nse_trading_days.json) and the flows: data/fii_dii_flows.csv,
  data/nsdl_fpi_daily.csv and data/nse_dii.csv (two sessions behind, as NSE posts it). A
  flow is a made-up draw around the last 20 sessions, seeded by its date, so a month can end
  bought or sold;
- the four "last fetched" stamps (STAMPS), re-dated to the evening of --through. They claim a
  fetch the sandbox did not make; they keep the pages from calling those files late.

`night` runs the night's writers that need no network, in the sandbox, in the night's
order: the 750's precompute (scripts/sync_data.py's step 8, from the sandbox's store,
caps and lists), scripts/precompute_systems.py for the other three systems, then
scripts/build_breadth_history.py (breadth, the signal tests, qualified_now.json) and,
with --momentum (days 2-6 of a month), scripts/build_momentum_health.py. The ranking
tables are copied to DIR/serve/, where the app reads all four through UMIYA_RANKINGS_URL
(ranking_store.snapshot_url), so the pages show whether they use the night's tables. R2
and AWS keys are dropped from its environment: nothing is read from or written to R2.

`status` lists every file the Configuration page dates, against --session, by that page's
rules (config_view.file_dates): which are behind after `prepare` and `night`.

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
import json
import os
import shutil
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
LONG_FILES = ("nse_long_close.parquet", "nse_long_value.parquet", "nse_long_report.json")
# Dated JSON files a night's job re-stamps when it fetches (the key the Configuration page dates them by, and the
# other stamps written with it). The sandbox has no network for those jobs, so `prepare` re-dates them.
STAMPS = {
    "data/indices_sync_meta.json": ("timestamp", "last_attempt_timestamp"),
    "data/nse_fo_symbols.json": ("as_of",),
    "data/corporate_actions_log.json": ("last_checked",),
    "data/results_calendar_meta.json": ("fetched_on",),
}
DII_LAG = 2  # sessions: NSE posts its category workbook about two sessions late (datasets.py, nse_dii.csv)
# The 750's precompute, as scripts/sync_data.py's step 8 runs it, from the sandbox's own lists and caps.
PRECOMPUTE_750 = (
    "from scripts.sync_data import _precompute_rankings\n"
    "from src.loaders.indices_loader import fetch_indices_data\n"
    "from src.loaders.mcap_loader import fetch_market_caps\n"
    "u = fetch_indices_data(['NIFTY TOTAL MARKET'])\n"
    "s = u['Symbol'].unique().tolist()\n"
    "_precompute_rankings(s, u, fetch_market_caps(s).reindex(s).dropna())\n"
)
# One index has a different name in each file; it must move the same in all of them, or the cross-checks
# between them (benchmark_indices.cross_check, build_benchmarks --audit) refuse the made-up rows.
BENCHMARK_COLUMNS = {"nifty500": "nifty_500", "nifty50": "nifty_50"}


def benchmark_index_names() -> dict[str, str]:
    """data/benchmark_indices.csv's keys -> their name in NSE's index files (nifty50 -> nifty_50)."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import benchmark_indices
    return {k: benchmark_indices.nse_key(k) for k in benchmark_indices.SERIES}


def draw(key: str) -> float:
    """One N(0, 1) draw seeded by `key` alone: the same key gives the same number in every run and file."""
    return float(np.random.default_rng(int.from_bytes(
        hashlib.sha256(key.encode()).digest()[:8], "big")).standard_normal())


def path(name: str, days: list[pd.Timestamp], sigma: float) -> np.ndarray:
    """The made-up price of `name` on each of `days`, as a multiple of its last real close: the product of
    one N(0, sigma) log step per day, seeded by the name and the date (so the same in every file)."""
    if not sigma or not days:
        return np.ones(len(days))
    steps = [draw(f"{name}|{d:%Y-%m-%d}") for d in days]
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


def extend_long_files(src: Path, serve: Path, plan, through: str, sigma: float) -> list[str]:
    """NSE's long file (closes walked, traded value flat, the report re-dated) from `src` to `serve`."""
    real = pd.read_parquet(src / LONG_FILES[0])
    close = extend_wide(real, plan(real.index.max()), sigma)
    close.to_parquet(serve / LONG_FILES[0])
    value = pd.read_parquet(src / LONG_FILES[1])
    extend_wide(value, plan(value.index.max()), 0.0).to_parquet(serve / LONG_FILES[1])
    report = json.loads((src / LONG_FILES[2]).read_text(encoding="utf-8"))
    last = f"{close.index.max():%Y-%m-%d}"
    report.update(last_session=last, until=last, sessions=len(close), built=through,
                  rehearsal=f"S278: sessions after {report.get('until')} are made up")
    (serve / LONG_FILES[2]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    return [f"long file {real.index.max():%Y-%m-%d} -> {last} ({len(close) - len(real)} sessions)"]


def extend_caps(caps: pd.DataFrame, plan, sigma: float) -> tuple[pd.DataFrame, int]:
    """The caps dated on the file's last date, moved with their stock's made-up price and re-dated to the last
    new session; older rows (a stock the last file lacked) keep their date, as the daily sync keeps them."""
    dates = pd.to_datetime(caps["AsOf"], errors="coerce")
    last = dates.max()
    days = plan(last)
    if not days:
        return caps, 0
    caps = caps.copy()
    cur = dates == last
    caps.loc[cur, "MarketCap"] = [float(c) * float(path(str(s), days, sigma)[-1])
                                  for s, c in zip(caps.loc[cur, "Symbol"], caps.loc[cur, "MarketCap"])]
    caps.loc[cur, "AsOf"] = f"{days[-1]:%Y-%m-%d}"
    if "Source" in caps.columns:
        caps.loc[cur, "Source"] = SOURCE
    return caps, int(cur.sum())


def extend_highs(highs: pd.DataFrame, store: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """All-time highs raised where a close in the store after the file's AsOf passes them, re-dated to the
    store's last session. The store's closes are the highs' basis (ath_loader.build_ath_snapshot)."""
    as_of = pd.Timestamp(str(highs["AsOf"].iloc[0]))
    closes = store.xs("Close", axis=1, level=-1)
    new = closes[closes.index > as_of].apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all")
    if new.empty:
        return highs, 0
    highs = highs.copy()
    peak = highs["Symbol"].map(new.max())
    up = peak > highs["ATH"]
    when = new.idxmax()
    highs.loc[up, "ATH"] = peak[up]
    highs.loc[up, "ATHDate"] = [f"{when[s]:%Y-%m-%d}" for s in highs.loc[up, "Symbol"]]
    highs["AsOf"] = f"{new.index.max():%Y-%m-%d}"
    return highs, int(up.sum())


def _spread(net: pd.Series) -> float:
    """The made-up nets' scale (₹ Cr): the recent nets' standard deviation, or 1,000 when there are too few rows
    to have one (one row gives 0; the sample SD gave NaN, which `or` did not catch)."""
    sd = float(net.std(ddof=0))  # the site's convention (test_volatility_convention), on made-up nets
    return sd if np.isfinite(sd) and sd > 0 else 1000.0


def extend_flows(flows: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/fii_dii_flows.csv with a row per category per day: the last 20 sessions' mean buying, and a net
    drawn around their spread, seeded by the category and the date."""
    if not days:
        return flows
    dates = pd.to_datetime(flows["date"])
    rows = []
    for cat in flows.loc[dates == dates.max(), "category"]:
        recent = flows[flows["category"] == cat].tail(20)
        buy, spread = float(recent["buy"].mean()), _spread(recent["net"])
        for d in days:
            net = round(spread * draw(f"flows|{cat}|{d:%Y-%m-%d}"), 2)
            rows.append({"date": f"{d:%Y-%m-%d}", "category": cat, "buy": round(buy, 2),
                         "sell": round(buy - net, 2), "net": net, "fetched_at": f"{d:%Y-%m-%d}T14:45:00Z"})
    add = pd.DataFrame(rows, columns=flows.columns).sort_values(["date", "category"])
    return pd.concat([flows, add], ignore_index=True)


def extend_nsdl(nsdl: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/nsdl_fpi_daily.csv with a row per day: a net drawn around the last 20 sessions' spread, nothing in
    the primary market, the dollar figure at the recent rate."""
    if not days:
        return nsdl
    recent = nsdl.tail(20)
    buy, spread = float(recent["exchange_buy"].mean()), _spread(recent["exchange_net"])
    big = recent.loc[recent["equity_net"].abs().idxmax()]
    rate = float(big["equity_net_usd_mn"]) / float(big["equity_net"]) if float(big["equity_net"]) else 0.11
    rows = []
    for d in days:
        net = round(spread * draw(f"nsdl|{d:%Y-%m-%d}"), 2)
        rows.append({"date": f"{d:%Y-%m-%d}", "exchange_buy": round(buy, 2), "exchange_sell": round(buy - net, 2),
                     "exchange_net": net, "primary_net": 0.0, "equity_net": net,
                     "equity_net_usd_mn": round(net * rate, 2), "source": SOURCE})
    return pd.concat([nsdl, pd.DataFrame(rows, columns=nsdl.columns)], ignore_index=True)


def extend_dii(dii: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/nse_dii.csv's day rows for `days`, as the last 20 day rows' mean buying and a drawn net."""
    if not days:
        return dii
    recent = dii[dii["kind"] == "day"].tail(20)
    buy, spread = float(recent["buy"].mean()), _spread(recent["net"])
    scope = recent["scope"].iloc[-1]
    rows = []
    for d in days:
        net = round(spread * draw(f"dii|{d:%Y-%m-%d}"), 2)
        rows.append({"kind": "day", "period": f"{d:%Y-%m-%d}", "buy": round(buy, 2), "sell": round(buy - net, 2),
                     "net": net, "scope": scope})
    return pd.concat([dii, pd.DataFrame(rows, columns=dii.columns)], ignore_index=True)


def restamp(meta: dict, keys: tuple[str, ...], day: str) -> dict:
    """`meta` with each of `keys` re-dated to `day`'s evening (16:00 UTC, 21:30 IST), in the form it holds:
    a plain date, or a time with its zone."""
    out = dict(meta)
    for k in keys:
        if k in out:
            out[k] = day if len(str(out[k])) == 10 else f"{day}T16:00:00+00:00"
    if "last_synced" in out:   # indices_sync_meta's text stamps, written with its timestamp
        text = pd.Timestamp(day).strftime("%d %b %Y") + ", 21:30"
        out["last_synced"] = text
        if "last_attempt" in out:
            out["last_attempt"] = text
    return out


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


def prepare(sandbox: Path, store: Path, closes: Path, through: str, sigma: float = SIGMA,
            long_dir: Path | None = None) -> int:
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
    store_out = out
    if long_dir is not None:
        report += extend_long_files(long_dir, serve, plan, through, sigma)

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
    data = sandbox / "data"
    caps, n = extend_caps(pd.read_csv(data / "nse_market_caps.csv"), plan, sigma)
    caps.to_csv(data / "nse_market_caps.csv", index=False)
    report.append(f"nse_market_caps.csv: {n} caps moved and re-dated")
    highs, n = extend_highs(pd.read_csv(data / "nse_all_time_highs.csv"), store_out)
    highs.to_csv(data / "nse_all_time_highs.csv", index=False)
    report.append(f"nse_all_time_highs.csv: {n} new highs, AsOf {highs['AsOf'].iloc[0]}")
    td_path = data / "nse_trading_days.json"
    td = json.loads(td_path.read_text(encoding="utf-8"))
    add = [f"{d:%Y-%m-%d}" for d in plan(max(td["trading_days"]))]
    td["trading_days"] = sorted(set(td["trading_days"]) | set(add))
    td_path.write_text(json.dumps(td, indent=1) + "\n", encoding="utf-8")
    report.append(f"nse_trading_days.json +{len(add)}")
    p = data / "fii_dii_flows.csv"
    f = pd.read_csv(p)
    g = extend_flows(f, plan(pd.to_datetime(f["date"]).max()))
    g.to_csv(p, index=False)
    report.append(f"fii_dii_flows.csv +{len(g) - len(f)} rows")
    p = data / "nsdl_fpi_daily.csv"
    f = pd.read_csv(p)
    g = extend_nsdl(f, plan(pd.to_datetime(f["date"]).max()))
    g.to_csv(p, index=False)
    report.append(f"nsdl_fpi_daily.csv +{len(g) - len(f)} rows")
    p = data / "nse_dii.csv"
    f = pd.read_csv(p)
    days = plan(pd.to_datetime(f.loc[f["kind"] == "day", "period"]).max())
    g = extend_dii(f, days[:-DII_LAG] if len(days) > DII_LAG else [])
    g.to_csv(p, index=False)
    report.append(f"nse_dii.csv +{len(g) - len(f)} day rows ({DII_LAG} sessions behind, as NSE posts it)")
    for rel, keys in STAMPS.items():
        p = sandbox / rel
        p.write_text(json.dumps(restamp(json.loads(p.read_text(encoding="utf-8")), keys, through), indent=1)
                     + "\n", encoding="utf-8")
    report.append(f"re-stamped, not fetched: {', '.join(Path(r).name for r in STAMPS)}")
    for line in dict.fromkeys(report):
        print("  " + line)
    return 0


def night_env(cache: Path, url: str) -> dict[str, str]:
    """The environment of the night's writers and of the sandbox's app: no R2 or AWS keys, the cache in
    `cache`, the store, the long file and the ranking tables from the sandbox's folder at `url`."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    url = url.rstrip("/")
    env.update(PYTHONPATH=".", UMIYA_DATA_DIR=str(cache), UMIYA_SCREENER_URL=f"{url}/screener_prices.parquet",
               UMIYA_NSE_LONG_URL=url, UMIYA_RANKINGS_URL=f"{url}/rankings.parquet")
    return env


def night_steps(momentum: bool, reference_long: Path | None = None) -> list[tuple[str, list[str]]]:
    """(label, python arguments) in the night's order: the daily sync's precompute (the 750's, then the other
    three), the long file's breadth, momentum's record on days 2-6, and the Backtest's weekly reference from
    `reference_long` (the long file as the last Sunday's run read it)."""
    steps = [("precompute 750", ["-c", PRECOMPUTE_750]),
             ("precompute nano, combined, 1000", ["scripts/precompute_systems.py"]),
             ("breadth, signal tests, qualified now", ["scripts/build_breadth_history.py"])]
    if momentum:
        steps.append(("momentum's record", ["scripts/build_momentum_health.py"]))
    if reference_long is not None:
        steps.append(("backtest reference", ["scripts/build_backtest_reference.py", "--long", str(reference_long)]))
    return steps


def last_sunday_cut(close: pd.DataFrame, today) -> pd.DataFrame:
    """The long file as backtest_reference.yml's Sunday run reads it: the sessions before the last Sunday on or
    before `today`."""
    today = pd.Timestamp(today).normalize()
    sunday = today - pd.Timedelta(days=(today.day_of_week + 1) % 7)
    return close[close.index < sunday]


def night(sandbox: Path, cache: Path, url: str, momentum: bool = False) -> int:
    sandbox = _require_sandbox(sandbox)
    cache.mkdir(parents=True, exist_ok=True)
    env = night_env(cache.resolve(), url)
    long_close = sandbox / "serve" / LONG_FILES[0]
    reference_long = None
    if long_close.exists():
        reference_long = cache.resolve() / "backtest_reference_long.parquet"
        cut = last_sunday_cut(pd.read_parquet(long_close), pd.Timestamp.today())
        cut.to_parquet(reference_long)
        print(f"  backtest reference from the long file to {cut.index.max():%Y-%m-%d} (the last Sunday's run)")
    else:
        print("  backtest reference: not run (no long file in serve/; prepare --long)")
    failed = []
    for label, args in night_steps(momentum, reference_long):
        run = subprocess.run([sys.executable, *args], cwd=sandbox, env=env, capture_output=True, text=True)
        log = cache / f"night_{label.split(',')[0].replace(' ', '_').replace(chr(39), '')}.log"
        log.write_text(run.stdout + run.stderr, encoding="utf-8")
        bad = run.returncode != 0 or "precompute skipped" in run.stdout or "Ranking precompute skipped" in run.stdout
        if bad:
            failed.append(label)
        print(f"  {label}: {'FAILED' if bad else 'ok'} (rc {run.returncode}; {log})")
    tables = sorted(cache.glob("rankings*.parquet"))
    for t in tables:
        shutil.copy2(t, sandbox / "serve" / t.name)
    print(f"  ranking tables to serve/: {', '.join(t.name for t in tables) or 'none'}")
    print(f"  app: cd {sandbox} && " + " ".join(f"{k}={env[k]}" for k in
          ("UMIYA_DATA_DIR", "UMIYA_SCREENER_URL", "UMIYA_NSE_LONG_URL", "UMIYA_RANKINGS_URL"))
          + " streamlit run app.py (without R2 or AWS keys)")
    return 1 if failed else 0


def status(sandbox: Path, session: str) -> int:
    """The Configuration page's file table for the sandbox's data/, against `session`; 1 if any is behind."""
    sandbox = _require_sandbox(sandbox)
    sys.path.insert(0, str(ROOT))
    from src.ui.views.config_view import file_dates
    rows = file_dates(pd.Timestamp(session), root=str(sandbox / "data"))
    behind = [r for r in rows if "behind" in r["Status"].lower() or r["Status"] == "Not checked"]
    for r in rows:
        print(f"  {'BEHIND ' if r in behind else ''}{r['File']}: {r['Latest']} ({r['Status']})")
    print(f"  {len(behind)} of {len(rows)} behind their rule on {session}")
    return 1 if behind else 0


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
    p.add_argument("--long", type=Path, help="a folder with the release's " + ", ".join(LONG_FILES))
    n = sub.add_parser("night")
    n.add_argument("--sandbox", type=Path, required=True)
    n.add_argument("--cache", type=Path, required=True, help="the sandbox's UMIYA_DATA_DIR")
    n.add_argument("--url", required=True, help="where DIR/serve is served, e.g. http://127.0.0.1:8765")
    n.add_argument("--momentum", action="store_true", help="also momentum's record (days 2-6 of a month)")
    s = sub.add_parser("status")
    s.add_argument("--sandbox", type=Path, required=True)
    s.add_argument("--session", required=True, help="the prices' date, e.g. 2026-12-30")
    args = ap.parse_args(argv)
    if args.cmd == "init":
        return init(args.sandbox, args.ref)
    if args.cmd == "night":
        return night(args.sandbox, args.cache, args.url, args.momentum)
    if args.cmd == "status":
        return status(args.sandbox, args.session)
    return prepare(args.sandbox, args.store, args.closes, args.through, args.sigma, args.long)


if __name__ == "__main__":
    sys.exit(main())
