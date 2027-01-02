#!/usr/bin/env python3
"""How many shares each company says it has, from its ownership filings at NSE: data/reference/nse/shares_filed.csv (S461)

    python scripts/collect_filed_shares.py --kept nse_owner_files.parquet --since 2024-09-30 --out shares_filed.csv
    python scripts/collect_filed_shares.py --kept bse.parquet --ask-nothing       # only what is in hand, into the file
    python scripts/collect_filed_shares.py                    # the filings of the last days, one by one, into the file (nightly)

The number of shares on our pages comes from NSE's daily list, which has a new share only once it is admitted to trading. That can be half a year
after the company made it: on 1 January 2027 the list had 24.78 crore shares of Granules, the company's filing of 30 September 27.28. Its page then
said that its founders hold fewer shares than a year ago, when they hold more. A filing gives the total of its own day, exact.

`--kept`: R2 `fundamentals/nse_owner_files`, the newest filing of each company (scripts/collect_owner_files.py). The filing of a year before is read
of every company; those between and before, back to `--since`, only of a company whose number differs from NSE's list on one of the two days or moved
in between. One request at a time, 1.5 seconds apart, the end at the third refusal in a row.

`--ask-nothing`: for the companies that file with BSE alone, whose newest filings `collect_owner_files.py read-bse` and `join` have put in one file.
On 1 January 2027 the list had 4.47 crore shares of Ashika, its filing at BSE 7.39.

Columns: symbol, date (the day the filing counts), shares (all of them: each owner's part is of these), paid (those fully paid, the ones a market
value counts), filed. Read by src/loaders/share_counts.py.
"""
from __future__ import annotations

import argparse
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import collect_owner_files as owners  # noqa: E402
from scripts import collect_result_files as files  # noqa: E402

OUT = ROOT / "data" / "reference" / "nse" / "shares_filed.csv"
COLUMNS = ["symbol", "date", "shares", "paid", "filed"]
ALL = "ShareholdingPatternMember"           # the line of the filing with everybody in it
DAYS = 10                                   # asked again each night: a filing can be corrected a few days later
MOVED = .003                                # a difference that a page could show


def total(lines: list) -> tuple[float, float] | None:
    """(all shares, those fully paid) of one filing's lines; None when it does not say, or says two things."""
    said = {(line, value) for line, _, _, part, value in lines if part == ALL and line in ("NumberOfShares", "NumberOfFullyPaidUpEquityShares")}
    of = dict(said)
    if len(of) < len(said):
        return None
    try:
        n = float(of["NumberOfShares"])
        paid = float(of.get("NumberOfFullyPaidUpEquityShares") or n)
    except (KeyError, ValueError):
        return None
    return (n, paid) if 0 < paid <= n else None


def kept(path: Path) -> pd.DataFrame:
    """The totals of the filings kept on R2."""
    d = pd.read_parquet(path)
    d = d[(d["part"] == ALL) & d["line"].isin(["NumberOfShares", "NumberOfFullyPaidUpEquityShares"])]
    out = []
    for (s, day, sent), g in d.groupby(["symbol", "quarter", "sent"], sort=False):
        if (n := total([(r.line, "", "", r.part, r.value) for r in g.itertuples()])):
            out.append((s, day, *n, str(sent)[:10]))
    return tidy(pd.DataFrame(out, columns=COLUMNS))


def tidy(d: pd.DataFrame) -> pd.DataFrame:
    """One row a company and day, the last filing of it."""
    d = d.copy()
    for c in ("date", "filed"):
        d[c] = pd.to_datetime(d[c], errors="coerce").dt.strftime("%Y-%m-%d")
    for c in ("shares", "paid"):
        d[c] = pd.to_numeric(d[c], errors="coerce").round().astype("Int64")
    d = d[d["date"].notna() & d["shares"].gt(0)]
    return d.sort_values(["symbol", "date", "filed"], kind="stable").drop_duplicates(["symbol", "date"], keep="last")[COLUMNS].reset_index(drop=True)


def listing(s, base: str, since: pd.Timestamp, to: pd.Timestamp) -> list[dict]:
    r = s.get(f"{base}{owners.PATH}", params={"index": "equities", "from_date": f"{since:%d-%m-%Y}", "to_date": f"{to:%d-%m-%Y}"}, timeout=90)
    got = r.json() if r.status_code == 200 else None
    if not isinstance(got, list):
        raise RuntimeError(f"no list of filings came back (HTTP {r.status_code})")
    return got


def of_day(filings: list[dict], day: str, who: set[str] | None = None) -> list[dict]:
    """The last filing of each company that counts `day`."""
    on = f"{pd.Timestamp(day):%d-%b-%Y}".upper()
    these = [r for r in filings if str(r.get("date")).strip().upper() == on]
    names = list(dict.fromkeys(str(r.get("symbol")).strip() for r in these))
    return owners.wanted(these, [n for n in names if who is None or n in who]) if these else []         # in the first days after a quarter nobody has filed yet


def write(d: pd.DataFrame, path: Path) -> None:
    """Beside the file, then in its place: a stopped run leaves no half of it."""
    part = path.with_name(path.name + ".part")
    d.to_csv(part, index=False, lineterminator="\n")
    part.replace(path)


def read(s, todo: list[dict], minutes: float) -> tuple[pd.DataFrame, bool]:
    """(the totals of `todo`, whether all were asked for)."""
    out, refused, end = [], 0, time.monotonic() + 60 * minutes
    for i, r in enumerate(todo):
        if time.monotonic() > end:
            print(f"::warning::out of time at {r['symbol']}, {i:,} of {len(todo):,}")
            return tidy(pd.DataFrame(out, columns=COLUMNS)), False
        time.sleep(files.PAUSE)
        try:
            a = s.get(r["url"], timeout=90)
            if a.status_code == 404:        # the list names it, the file is not there: no refusal, and a later run would stop at the same one
                print(f"{r['symbol']} {r['quarter']}: no such file", flush=True)
                continue
            if a.status_code != 200:
                print(f"{r['symbol']} {r['quarter']}: HTTP {a.status_code}", flush=True)
            got = files.lines(a.content) if a.status_code == 200 else None
        except (OSError, ET.ParseError) as exc:
            print(f"{r['symbol']} {r['quarter']}: {type(exc).__name__}", flush=True)
            got = None
        if got is None:
            refused += 1
            if refused == 3:
                print(f"::warning::three filings in a row did not come, the last {r['symbol']}: stopped at {i:,} of {len(todo):,}")
                return tidy(pd.DataFrame(out, columns=COLUMNS)), False
            time.sleep(20)
            continue
        refused = 0
        if (n := total(got)):
            out.append((r["symbol"], r["quarter"], *n, r["sent"][:10]))
        if i % 200 == 0:
            print(f"{i:,} of {len(todo):,}: {r['symbol']} {r['quarter']} {n}", flush=True)
    return tidy(pd.DataFrame(out, columns=COLUMNS)), True


def unsure(d: pd.DataFrame, held: dict[str, list]) -> set[str]:
    """The companies whose filings between the newest and a year before are worth reading: a number unlike NSE's list, or one that moved."""
    from src.core.config import CRORE
    from src.loaders import share_counts
    out = set()
    for s, g in d.groupby("symbol"):
        ours = [share_counts.on(held.get(s), x) for x in g["date"]]
        n = [v / CRORE for v in g["shares"].astype(float)]
        if any(o is None or abs(v / o - 1) > MOVED for v, o in zip(n, ours, strict=True)) or max(n) / min(n) - 1 > MOVED or \
                len({round(v, 6) for day, v in held.get(s, ()) if day > pd.Timestamp(g["date"].min())}) > 0:
            out.add(s)
    return out


def to_come(d: pd.DataFrame, today: pd.Timestamp) -> str:
    """How many of the companies that filed for the quarter before are not read yet for the newest one, so that a stopped read is seen in the log."""
    newest = today.normalize() - pd.offsets.QuarterEnd(1)
    read_, before = (set(d.loc[d["date"] == f"{q:%Y-%m-%d}", "symbol"]) for q in (newest, newest - pd.offsets.QuarterEnd(1)))
    left = sorted(before - read_)
    return f"quarter to {newest:%d %B %Y}: {len(read_):,} companies read, {len(left):,} of the {len(before):,} of the quarter before still to come" + \
        (f" ({', '.join(left[:10])}{' and others' if len(left) > 10 else ''}); a company has 21 days" if left else "")


def main(argv: list[str] | None = None) -> int:
    from src.core import nse_web
    from src.core.market_time import ist_today
    from src.loaders import share_counts
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kept", type=Path)
    ap.add_argument("--ask-nothing", action="store_true")
    ap.add_argument("--since", default="2024-09-30")
    ap.add_argument("--minutes", type=float, default=20)
    ap.add_argument("--most", type=int, default=400)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.ask_nothing:
        had, new = pd.read_csv(a.out), kept(a.kept or ap.error("--ask-nothing needs --kept"))
        write(d := tidy(pd.concat([had, new])), a.out)
        print(f"shares as filed: {len(d) - len(had):,} filings more, of {d['symbol'].nunique() - had['symbol'].nunique():,} more companies")
        return 0
    today = pd.Timestamp(ist_today())
    try:
        s, base = nse_web.session_for(owners.PAGE)
        if a.kept:
            d, first = kept(a.kept), pd.Timestamp(a.since)
            print(f"kept filings: {len(d):,} companies")
            ago = pd.Timestamp(d["date"].mode()[0]) - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0)
            if a.out.exists():              # what an earlier run had read is not asked for again
                d = tidy(pd.concat([pd.read_csv(a.out), d]))
            write(d, a.out)
            ends = [e for e in pd.date_range(first, today, freq="QE") if e != ago]
            held = share_counts.by_company(filed=None)
            for e in [ago, *reversed(ends)]:
                who = None if e == ago else unsure(d, held)
                there = set(d.loc[d["date"] == f"{e:%Y-%m-%d}", "symbol"])
                todo = [r for r in of_day(listing(s, base, e + pd.Timedelta(days=1), min(e + pd.Timedelta(days=75), today)), f"{e:%Y-%m-%d}", who) if r["symbol"] not in there]
                print(f"{e:%Y-%m-%d}: {len(todo):,} filings to read", flush=True)
                new, whole = read(s, todo, a.minutes)
                d = tidy(pd.concat([d, new]))
                write(d, a.out)
                if not whole:
                    return 1
            return 0
        d = pd.read_csv(a.out)
        have = set(zip(d["symbol"], d["date"], d["filed"], strict=True))
        got = [r for r in listing(s, base, today - pd.Timedelta(days=DAYS), today) if str(r.get("xbrl")).endswith(".xml")]
        days = {pd.to_datetime(r.get("date"), format="%d-%b-%Y", errors="coerce") for r in got}
        todo = [r for e in sorted(x for x in days if pd.notna(x)) for r in of_day(got, f"{e:%Y-%m-%d}") if (r["symbol"], r["quarter"], r["sent"][:10]) not in have]
        new, _ = read(s, todo[:a.most], a.minutes)
        if len(new):
            d = tidy(pd.concat([d, new]))
            write(d, a.out)
        print(f"shares as filed: {len(new):,} filings of {len(todo):,} read")
        print(to_come(d, today))
        return 0
    except (RuntimeError, OSError, ValueError) as exc:
        print(f"::warning::shares as filed were not read ({type(exc).__name__}: {exc}); the file keeps what it had")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
