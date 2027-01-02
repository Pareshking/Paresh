#!/usr/bin/env python3
"""Which indices have an exchange-traded fund, and how much of each fund is traded on a usual day: data/index_funds.json (S389, row 9). Once a month.

    python scripts/build_index_funds.py --pack data_cache/nse_long/nse_raw_pack.parquet [--list eq_etfseclist.csv]

The exchange's own list of funds names the index each follows (its column "Underlying Key"); one request of 40 KB, on the first evening of a month. What was
traded comes from the raw daily rows the job "NSE long price file" has just read: the middle day of the last DAYS sessions. The names are matched to the
site's 147 indices by their letters and figures; SAME holds the ones the list writes in another way, matched by hand on 31 December 2026. A fund on an
index of the other exchange or of another house is counted nowhere. Read by the new Indices page (figures/indices.py).
"""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

OUT = ROOT / "data" / "index_funds.json"
LIST = "https://nsearchives.nseindia.com/content/equities/eq_etfseclist.csv"
DAYS, CRORE = 21, 1e7
LEAST = {"funds": 150, "indices": 50}           # 225 funds on 77 indices on 31 December 2026; far fewer is a fault in what was read
SAME = {"niftyhealthcare": "nifty_healthcare_index", "niftycapitalmarket": "nifty_capital_markets", "niftycements": "nifty_cement", "niftyevandnewageautomotive": "nifty_ev_new_age_automotive",
        "niftyinfrastructurelogistics": "nifty_india_infrastructure_logistics", "niftymidsmallcap400momentumquality100": "nifty_midsmallcap400_momentum_quality_100"}


def plain(text: str) -> str:
    t = re.sub(r"[^a-z0-9]", "", str(text).lower().replace("&", "").replace(" and ", " "))
    return re.sub(r"(index|etf)$", "", t)


def matched(funds: pd.DataFrame, keys) -> pd.DataFrame:
    """The funds on shares of India with `key`, the site's own name of the index each follows; without the ones that follow none of `keys`."""
    f = funds.rename(columns=lambda c: c.strip())
    f = f[f["ETF Underlying"].str.strip().str.upper() == "EQUITY"]
    ours = {plain(k): k for k in keys} | {plain(v): v for v in SAME.values() if v in set(keys)}
    name = f["Underlying Key"].fillna("").map(plain)
    key = name.map(lambda n: SAME.get(n) if SAME.get(n) in set(keys) else ours.get(n))
    return pd.DataFrame({"symbol": f["Symbol"].str.strip(), "named": f["Underlying Key"], "key": key})


def usual_day(pack: Path, symbols) -> tuple[pd.Series, pd.Timestamp]:
    """(₹ crore traded on the middle one of the last DAYS sessions, a day without a trade counted as nothing; the last session). The raw file's copies of
    the day before, on holidays, are no sessions."""
    from src.loaders.nse_adjusted import PRICE_SERIES
    from src.loaders.price_limits import copies_in
    d = pd.read_parquet(pack, columns=["date", "mkt", "series", "symbol", "value"], filters=[("symbol", "in", [*symbols, "NIFTYBEES", "RELIANCE"])])
    d = d[d["mkt"].eq("N") & d["series"].isin(PRICE_SERIES) & ~pd.to_datetime(d["date"]).isin(copies_in(pack))]
    v = d.assign(date=pd.to_datetime(d["date"])).pivot_table(index="date", columns="symbol", values="value", aggfunc="sum").sort_index().iloc[-DAYS:]
    return (v.reindex(columns=list(symbols)).fillna(0).median() / CRORE), v.index[-1]


def build(funds: pd.DataFrame, keys, pack: Path) -> dict:
    m = matched(funds, keys)
    own = m[m["key"].notna()].drop_duplicates("symbol")
    crore, to = usual_day(pack, own["symbol"].tolist())
    rows = own.assign(crore=own["symbol"].map(crore)).sort_values(["key", "crore"], ascending=[True, False])
    unknown = sorted(set(m.loc[m["key"].isna() & m["named"].str.upper().str.startswith("NIFTY", na=False), "named"]))
    return {"to": f"{to:%Y-%m-%d}", "funds": {k: [[r.symbol, round(float(r.crore), 4)] for r in g.itertuples()] for k, g in rows.groupby("key")}, "unknown": unknown}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", type=Path, required=True)
    ap.add_argument("--list", type=Path)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    last = pd.to_datetime(pd.read_parquet(a.pack, columns=["date"])["date"]).max()
    try:
        held = json.loads(a.out.read_text(encoding="utf-8"))["to"][:7]
    except (OSError, ValueError, KeyError):
        held = None
    if held == f"{last:%Y-%m}":
        print(f"index funds: held for {held}, nothing asked")
        return 0
    if a.list:
        body = a.list.read_bytes()
    else:
        from build_price_limits import fetch
        body = fetch(LIST)
        if body is None:
            print("::warning::index funds: the exchange has no list of funds there; last month's file stays")
            return 1
    keys = pd.read_parquet(ROOT / "data" / "nse_indices_history.parquet", columns=["key"])["key"].unique()
    out = build(pd.read_csv(io.BytesIO(body), encoding="latin-1"), keys, a.pack)
    n = sum(map(len, out["funds"].values()))
    if n < LEAST["funds"] or len(out["funds"]) < LEAST["indices"]:
        print(f"::error::index funds: only {n} funds on {len(out['funds'])} indices; last month's file stays")
        return 1
    body = ",\n".join(f"{json.dumps(k)}:{json.dumps(v, separators=(',', ':'))}" for k, v in out["funds"].items())
    a.out.write_text(f'{{"to":"{out["to"]}",\n"funds":{{\n{body}\n}},\n"unknown":{json.dumps(out["unknown"])}}}\n', encoding="utf-8")
    print(f"{n} funds on {len(out['funds'])} indices to {out['to']}, {sum(v[0][1] > 10 for v in out['funds'].values())} with one over Rs 10 crore a day; not matched: {', '.join(out['unknown']) or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
