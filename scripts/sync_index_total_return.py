"""NSE's index levels with dividends (its total return index, "TRI"), for the Backtest (S331, owner 27 Dec 2026:
"add the index with dividends").

    python scripts/sync_index_total_return.py          # the days since the file's last, daily in nse_reference_sync.yml
    python scripts/sync_index_total_return.py --seed   # every day from 1 Jun 1999

Writes data/reference/nse/index_total_return.csv: date, then one column per index of the Backtest's universes. Read by
src/loaders/index_total_return.py. A day already held is never rewritten: a different figure for it stops the run, and
so does a day on which the level moves more than 1% apart from the price index in data/benchmarks.csv.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.core.http_headers import NIFTY_INDICES_API, browser  # noqa: E402
from src.loaders.index_total_return import FILE, INDICES, read  # noqa: E402

SITE = "https://www.niftyindices.com"
PAGE = SITE + "/reports/historical-data"
FIRST = pd.Timestamp("1999-06-01")
OVERLAP = 10          # days asked for again, to see that NSE still says what we hold
APART = .01
PRICE = {"nifty_500": "nifty500", "nifty_50": "nifty50"}


def parse(rows: list[dict]) -> pd.Series:
    s = pd.Series({pd.to_datetime(r["Date"], format="%d %b %Y"): float(str(r["TotalReturnsIndex"]).replace(",", "")) for r in rows},
                  dtype=float)
    return s[s > 0].sort_index()


def fetch(start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    web = requests.Session()
    web.get(PAGE, headers=browser(accept="text/html"), timeout=40).raise_for_status()     # its cookies
    out = {}
    for key, name in INDICES.items():
        ask = {"name": name, "startDate": f"{start:%d-%b-%Y}", "endDate": f"{end:%d-%b-%Y}", "indexName": name}
        time.sleep(2)
        r = web.post(SITE + "/BackPage/getTotalReturnIndexString", headers=NIFTY_INDICES_API, timeout=90,
                     data=json.dumps({"cinfo": json.dumps(ask).replace('"', "'")}))
        r.raise_for_status()
        out[key] = parse(r.json())
    return pd.DataFrame(out).rename_axis("date")


def merged(held: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """`held` with the days it lacks; raises when NSE now says otherwise for a day held."""
    both = held.index.intersection(new.index)
    apart = (new.loc[both, held.columns] / held.loc[both] - 1).abs() > 1e-6 if len(held) else pd.DataFrame()
    if apart.to_numpy().any():
        raise ValueError(f"NSE's figure changed for days already held: {[f'{d:%Y-%m-%d}' for d in apart.index[apart.any(axis=1)]]}")
    add = new.loc[new.index.difference(held.index)]
    return add if held.empty else pd.concat([held, add]).sort_index()


def check(levels: pd.DataFrame, price: pd.DataFrame) -> None:
    """The level with dividends moves with the price index, day by day, and gains on it over the whole."""
    for key, col in PRICE.items():
        two = pd.concat([levels[key], price[col]], axis=1, join="inner").dropna()
        moves = two.pct_change().dropna()
        bad = moves[(moves[key] - moves[col]).abs() > APART]
        if len(bad):
            raise ValueError(f"{key}: more than {APART:.0%} apart from the price index on {[f'{d:%Y-%m-%d}' for d in bad.index]}")
        if len(two) > 250 and not two[key].iloc[-1] / two[key].iloc[0] > two[col].iloc[-1] / two[col].iloc[0]:
            raise ValueError(f"{key}: no gain over the price index, so not a level with dividends")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", action="store_true")
    a = ap.parse_args(argv)
    held = pd.DataFrame(columns=list(INDICES), dtype=float) if a.seed else read()
    if held.empty and not a.seed:
        raise SystemExit("no file to add to: run with --seed")
    start = FIRST if a.seed else held.index[-1] - pd.Timedelta(days=OVERLAP)
    out = merged(held, fetch(start, pd.Timestamp.today().normalize()))
    check(out, pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date"))
    out.to_csv(FILE, date_format="%Y-%m-%d", float_format="%.2f", lineterminator="\n")
    print(f"{len(out) - len(held)} days added, {len(out)} held, to {out.index[-1]:%Y-%m-%d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
