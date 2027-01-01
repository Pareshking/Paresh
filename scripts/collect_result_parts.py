#!/usr/bin/env python3
"""The parts of each quarter's profit as filed: data/reference/nse_result_parts.csv (S398; what it is and who reads it: src/loaders/result_parts.py).

    python scripts/collect_result_parts.py                          # in "Results calendar": the filings that came since are added
    python scripts/collect_result_parts.py --all DIR [DIR ...]      # once: the years behind, as scripts/collect_result_files.py left them
    python scripts/collect_result_parts.py --all FILE.parquet       # the same from R2 fundamentals/nse_result_files

Each night the exchange is asked once for its list of filings (the newest 5,000, more than a quarter's) and then for the data file of each result we do not
have yet, or have in an earlier version: MOST at most, one at a time, so that the busiest nights of a season are carried on the next day. No answer
leaves the file as it was.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import collect_result_files as files  # noqa: E402
from src.loaders import result_parts  # noqa: E402

OUT, MOST = result_parts.FILE, 250
COMPANIES, QUARTERS = (ROOT / "data" / "reference" / f"screener_{n}.csv" for n in ("companies", "quarters"))


def lines_of(kept: list[Path]) -> pd.DataFrame:
    """The lines result_parts.parts asks for, of filings in folders of one file each or in one parquet file; one empty line for a filing without any."""
    rows = []
    for at in kept:
        if at.suffix == ".parquet":
            d = pd.read_parquet(at, columns=files.COLUMNS[:-1])
            rows += list(pd.concat([d.drop_duplicates("file").assign(line="", part="-"), d[d["line"].isin(result_parts.NAMES)]]).itertuples(index=False, name=None))
        for p in sorted(at.rglob("*.json.gz")) if at.is_dir() else ():
            d = json.loads(gzip.decompress(p.read_bytes()))
            one = d["symbol"], d["quarter"], d["group"], d["sent"], d["file"]
            rows += [(*one, "", "", "", "-", "")] + [(*one, *x) for x in d["lines"] if x[0] in result_parts.NAMES]
    return pd.DataFrame(rows, columns=files.COLUMNS[:-1])


def unread(listing: list[dict], held: pd.DataFrame, who: list[str]) -> list[dict]:
    """The filings of `listing` we have not read: of a quarter we have none of, a later version, or the group's where ours is the company's own."""
    have = {(s, q): (bool(g), str(f)) for s, q, g, f in zip(held["symbol"], held["quarter_end"].dt.strftime("%Y-%m-%d"), held["group"], held["filed"].fillna(""))}
    return [r for r in files.wanted(listing, who) if (r["group"], r["sent"][:16]) > have.get((r["symbol"], r["quarter"]), (False, ""))]


def lately(held: pd.DataFrame, minutes: float, ask=None, get=None) -> pd.DataFrame | None:
    """`held` with what was filed since; None when the exchange did not answer."""
    from scripts.collect_results_calendar import CalendarError
    who = pd.read_csv(COMPANIES, usecols=["symbol"])["symbol"].unique().tolist()
    shown = set(pd.read_csv(QUARTERS, usecols=["symbol"])["symbol"]) if QUARTERS.exists() else set()
    if ask is None:
        from src.core import nse_web
        s, s.nse_base = nse_web.session_for(files.PAGE)
        ask, get = lambda: files.listing(s, pages=1), lambda todo, to: files.fetch(s, todo, to, minutes)
    try:
        todo = unread(ask(), held, sorted(who, key=lambda s: s not in shown))
    except (CalendarError, KeyError, ValueError) as exc:
        print(f"::warning::result parts: the list of filings did not answer ({exc}); asked for again tomorrow")
        return None
    print(f"{len(todo):,} filings not read yet" + (f", {MOST} of them tonight" if len(todo) > MOST else ""))
    if not todo:
        return held
    with tempfile.TemporaryDirectory() as to:
        get(todo[:MOST], Path(to))
        new = lines_of([Path(to)])
    return result_parts.latest(pd.concat([held, result_parts.parts(new)], ignore_index=True)) if len(new) else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", type=Path, nargs="+", help="the filings of the years behind")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--minutes", type=float, default=10)
    a = ap.parse_args()
    if a.all:
        rows = result_parts.parts(lines_of(a.all))
    else:
        if not a.out.exists():
            print("::warning::result parts: no file yet; its years behind are built once with --all")
            return 0
        held = pd.read_csv(a.out, parse_dates=["quarter_end"])
        rows = lately(held, a.minutes)
        if rows is None:
            return 0
    text = rows.assign(quarter_end=rows["quarter_end"].dt.strftime("%Y-%m-%d")).to_csv(index=False, lineterminator="\n")
    if not a.out.exists() or a.out.read_text(encoding="utf-8") != text:
        a.out.write_text(text, encoding="utf-8", newline="")
    full = rows.dropna(subset=["sales", "net", "pbt"])
    print(f"{len(rows):,} results of {rows['symbol'].nunique():,} companies, {len(full):,} with their lines, filed to {rows['filed'].max()}, {len(text) / 1e3:.0f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
