#!/usr/bin/env python3
"""The hour each company's results became known: data/results_told.csv (S397; what it is and who reads it: src/loaders/results_told.py).

    python scripts/collect_results_told.py                                         # in "Results calendar": the last days' announcements are added
    python scripts/collect_results_told.py --all nse_announcements.parquet         # once: the years behind (R2 events/nse_announcements)

Each night the exchange is asked for its announcements since the newest hour in the file, three days at least (one to three requests). A result stands
with the first hour it was told; a later announcement of the same quarter changes nothing. No answer leaves the file as it was, and the next night
asks for the days missed too.
"""
from __future__ import annotations

import argparse
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.loaders import results_told  # noqa: E402

OUT, SINCE = ROOT / "data" / "results_told.csv", pd.Timestamp("2018-12-31")
FILED, CALENDAR = ROOT / "data" / "reference" / "nse" / "results_filed.parquet", ROOT / "data" / "results_calendar.csv"
LEAST, MOST_BACK = 3, 120          # days asked for again each night; the longest gap a night makes good (the pack of the years behind serves beyond)


def packed(rows: pd.DataFrame) -> pd.DataFrame:
    """symbol, quarter (YYYY-MM), told (YYYY-MM-DD HH:MM), the first hour of each."""
    d = rows[rows["quarter"] >= SINCE].sort_values("told").drop_duplicates(["symbol", "quarter"]).sort_values(["symbol", "quarter"])
    return pd.DataFrame({"symbol": d["symbol"], "quarter": d["quarter"].dt.strftime("%Y-%m"), "told": d["told"].dt.strftime("%Y-%m-%d %H:%M")})


def unpacked(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, keep_default_na=False, dtype=str)
    return pd.DataFrame({"symbol": d["symbol"], "quarter": pd.PeriodIndex(d["quarter"], freq="M").end_time.normalize(), "told": pd.to_datetime(d["told"], format="%Y-%m-%d %H:%M")})


def meetings(path: Path | None = None) -> pd.DataFrame:
    """symbol, day: the board meetings called to pass results (data/results_calendar.csv, the step before this one in the job)."""
    path = path or CALENDAR
    if not path.exists():
        return pd.DataFrame({"symbol": pd.Series(dtype=object), "day": pd.Series(dtype="datetime64[ns]")})
    d = pd.read_csv(path, keep_default_na=False, dtype=str)
    d = d[d["results"] == "1"]
    return pd.DataFrame({"symbol": d["symbol"], "day": pd.to_datetime(d["date"], format="%Y-%m-%d")})


def behind(said: pd.DataFrame, filed: pd.DataFrame) -> pd.DataFrame:
    """The years behind: by the announcements alone, and by the exchange's list of filed results, which says what a bare outcome was about (between
    July and November 2022 two in three companies wrote nothing more). The first hour of the two stands."""
    sure = results_told.news_hours(filed[filed["quarter"] >= SINCE], said).dropna(subset=["news"])
    return pd.concat([results_told.by_quarter(said), sure[["symbol", "quarter", "news"]].rename(columns={"news": "told"})], ignore_index=True)


def lately(held: pd.DataFrame, today: date, ask=None, wait: float = 2.0, met: pd.DataFrame | None = None) -> pd.DataFrame | None:
    """`held` with the results told since; None when a window did not answer."""
    from scripts import collect_announcements as ca
    from scripts.collect_results_calendar import CalendarError
    start = min(held["told"].max().date(), today - timedelta(days=LEAST))
    if start < today - timedelta(days=MOST_BACK):
        print(f"::error::results told: the file ends on {start:%d %b %Y}; build it again from R2 events/nse_announcements with --all")
        return None
    if ask is None:
        s = ca.session()
        ask = lambda a, b: ca.read(s, a, b)  # noqa: E731
    rows = []
    for a, b in ca.windows(start, today):
        try:
            rows += ask(a, b)
        except (CalendarError, ValueError) as exc:
            print(f"::warning::results told: {a:%d %b %Y} to {b:%d %b %Y} did not answer ({exc}); asked for again tomorrow")
            return None
        time.sleep(wait)
    new = results_told.by_quarter(ca.frame(rows), met)
    return pd.concat([held, new], ignore_index=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", type=Path, help="the announcements of the years behind")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    if a.all:
        d = pd.read_parquet(a.all, columns=["symbol", "at", "type", "text"])
        rows = behind(d[d["at"] > SINCE], pd.read_parquet(FILED, columns=["symbol", "quarter", "filed"]))
    else:
        from src.core.market_time import ist_today
        if not a.out.exists():
            print("::warning::results told: no file yet; its years behind are built once with --all")
            return 0
        held = unpacked(a.out)
        rows = lately(held, ist_today(), met=meetings())
        if rows is None:
            return 0
        print(f"{len(packed(rows)) - len(held)} results told since {held['told'].max():%d %b %Y}")
    out = packed(rows)
    text = out.to_csv(index=False, lineterminator="\n")
    if not a.out.exists() or a.out.read_text(encoding="utf-8") != text:
        a.out.write_text(text, encoding="utf-8", newline="")
    print(f"{len(out):,} results of {out['symbol'].nunique():,} companies, {out['told'].min()} to {out['told'].max()}, {len(text) / 1e3:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
