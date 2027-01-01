#!/usr/bin/env python3
"""What the index company says lies in its indices at a month's end: the weight of each sector and of the ten largest companies (S389).

    python scripts/collect_index_weights.py            # asks only while the last month's end is not held

One sheet of two pages (PDF) an index, put anew at each month's end at the same address; nothing older is kept there, so each month is written down.
Rides in nse_reference_sync.yml, which has pdftotext and commits data/reference/nse/. About 90 lines a month.

Read by: src/loaders/index_weights.py (Indices: how much of ₹100 lies in finance and in the ten largest; Market, Dashboard, Portfolio: how
much of the market is the Nifty 50 and the 250 micro companies; Sectors: a check of its own weights).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.http_headers import NIFTY_INDICES as HEADERS  # noqa: E402
from src.core.market_time import ist_today  # noqa: E402
from src.loaders import index_weights as iw  # noqa: E402

BASE = "https://www.niftyindices.com/Factsheet/"
SHEETS = {"nifty_50": "ind_nifty50.pdf", "nifty_500": "ind_nifty_500.pdf", "nifty_total_market": "Factsheet_NiftyTotalMarket.pdf"}
PAIR = re.compile(r"(\S(?:.*?\S)?)\s{2,}(\d{1,2}\.\d{1,2})(?=\s|$)")


class NotASheet(ValueError):
    pass


def text_of(body: bytes) -> str:
    if not body.startswith(b"%PDF"):
        raise NotASheet("no PDF")
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(body)
        f.flush()
        return subprocess.run(["pdftotext", "-layout", "-l", "1", f.name, "-"], capture_output=True, text=True, check=True).stdout


def read(text: str, index: str) -> pd.DataFrame:
    """date, index, kind ("sector" or "company"), name, weight. Raises NotASheet when a part does not add up."""
    days = pd.to_datetime(pd.Series(re.findall(r"\b([A-Z][a-z]+ \d{1,2}, \d{4})\b", text)), format="%B %d, %Y", errors="coerce")
    if days.isna().all():
        raise NotASheet("no date")
    sectors, companies, ten = {}, {}, False
    for line in text.split("\n"):
        ten = ten or "Top constituents by weightage" in line
        if line.lstrip().startswith("##"):
            break
        for name, weight in PAIR.findall(line):
            name = re.split(r"\s{2,}", name)[-1]
            if name in iw.SECTORS:
                sectors[name] = float(weight)
            elif ten and re.search(r"[A-Za-z]{2}", name) and name not in iw.NOT_COMPANIES and len(companies) < 10:
                companies[name] = float(weight)
    if not 99 <= sum(sectors.values()) <= 101:
        raise NotASheet(f"the sectors add up to {sum(sectors.values()):.2f}")
    w = list(companies.values())
    if len(w) != 10 or w != sorted(w, reverse=True) or sum(w) > 95:
        raise NotASheet(f"not ten companies, the largest first: {companies}")
    out = [("sector", *x) for x in sectors.items()] + [("company", *x) for x in companies.items()]
    return pd.DataFrame([(f"{days.max():%Y-%m-%d}", index, *x) for x in out], columns=iw.COLUMNS)


def due(held: pd.DataFrame, today: pd.Timestamp) -> list[str]:
    """The indices whose sheet of the last finished month is not held."""
    end = today.to_period("M").start_time - pd.Timedelta(days=6)        # the last days of the month before: the sheet is dated its last session or last day
    return [i for i in SHEETS if held.empty or pd.to_datetime(held.loc[held["index"] == i, "date"]).max() < end or not (held["index"] == i).any()]


def main(argv: list[str] | None = None, get=requests.get, today=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=iw.FILE)
    a = ap.parse_args(argv)
    held, today = pd.read_csv(a.out) if a.out.exists() else pd.DataFrame(columns=iw.COLUMNS), pd.Timestamp(today or ist_today())
    failed = False
    for index in due(held, today):
        try:
            r = get(BASE + SHEETS[index], headers=HEADERS, timeout=60)
            if r.status_code != 200:
                raise NotASheet(f"HTTP {r.status_code}")
            new = read(text_of(r.content), index)
            if not today - pd.Timedelta(days=70) <= pd.Timestamp(new["date"].iloc[0]) <= today:            # the launch date, when the sheet's own is not found
                raise NotASheet(f"dated {new['date'].iloc[0]}")
        except (requests.RequestException, subprocess.CalledProcessError, OSError, ValueError) as exc:
            failed = True
            print(f"::warning::index weights: {index}: {exc}")
            continue
        same = (held["index"] == index) & (held["date"] == new["date"].iloc[0])
        held = pd.concat([x for x in (held[~same], new) if len(x)], ignore_index=True)
        print(f"{index}, {new['date'].iloc[0]}: {(new['kind'] == 'sector').sum()} sectors, the ten largest {new.loc[new['kind'] == 'company', 'weight'].sum():.1f}%")
        if get is requests.get:
            time.sleep(2)
    if len(held):
        held.sort_values(["date", "index"], kind="stable").to_csv(a.out, index=False, lineterminator="\n")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
