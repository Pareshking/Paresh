"""Fetch ~3 years of closes for NSE's sector indices and the Nifty 500 from
Screener's index charts (scratch, for the RRG comparison with StockCharts).

    python scripts/research/fetch_sector_index_closes.py <out_dir>

Kept as the evidence for the RRG removal (docs/PENDING_DELETIONS.md). It stops at the
first ScreenerBlocked, whose contract is "the site asked us to stop, never retried into":
it used to retry three times after one (S264 C14-019), and ran all of this at import.
"""
import sys
import time

import pandas as pd
import requests

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
from src.loaders.screener_loader import ScreenerBlocked, fetch_series, resolve_id  # noqa: E402

IDS = {"NIFTY500": "1272615", "NIFTY50": None, "BANK": "1272670", "IT": "1272649", "PHARMA": "1272672",
       "AUTO": "1272796", "FMCG": "1272711", "METAL": "1272797", "REALTY": "1272692", "MEDIA": "1272799",
       "PSUBANK": "1272693", "FINSERV": "1272803", "PSE": "1272714", "SERVICES": "1272770",
       "ENERGY": "1272671", "INFRA": "1272689", "MIDCAP100": "1272674"}


def main(out: str) -> int:
    time.sleep(90)  # Screener answered 429 to the id scan; let it rest first
    s = requests.Session()
    ids = dict(IDS)
    try:
        ids["NIFTY50"] = resolve_id("NIFTY", s)
    except ScreenerBlocked as exc:
        print(f"Screener asked us to stop: {exc}", file=sys.stderr)
        return 1
    if ids["NIFTY50"] is None:
        print("NIFTY50: Screener has no id for NIFTY; left out", flush=True)
        del ids["NIFTY50"]
    time.sleep(3)
    for days in (400, 1100):
        frames = {}
        for name, cid in ids.items():
            try:
                r = fetch_series(cid, s, days=days)
            except ScreenerBlocked as exc:
                print(f"{days} {name}: Screener asked us to stop ({exc}); nothing more is fetched", file=sys.stderr)
                return 1
            if not r:
                print(days, name, "no data", flush=True)
                continue
            c = r[0].sort_index()
            frames[name] = c
            gap = c.index.to_series().diff().dt.days.median()
            print(f"{days} {name:10} {cid} {c.index[0].date()}..{c.index[-1].date()} n={len(c)} gap={gap:.0f}d",
                  flush=True)
            time.sleep(3)
        pd.DataFrame(frames).to_parquet(f"{out}/sector_closes_{days}d.parquet")
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
