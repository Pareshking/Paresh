"""One row for each share's whole life, 1997 to 2009: what traded, when it was in the Nifty 500, its actions, its gaps, how it ended (S331). Research only.

    python nse_index_rebuild/pre2010/lives.py data_cache/nse_long_1997_2009.parquet    # writes lives.csv beside this file

`problems` is what a backtest should know of a share, and is empty when nothing is open: a member with no price, an ending or a gap nobody has explained,
index days with no trade for over 30 days, an action worked out from the price and not found in a source.
The reasons themselves are kept by hand, each with its source: endings.csv, gaps.csv, actions.csv.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import build_prices  # noqa: E402

LAST = pd.Timestamp("2009-12-31")


def spells(lists: dict[str, frozenset[str]]) -> dict[str, list[tuple[str, str]]]:
    """{company's name: [(first day in the index, first day out, or '')]}."""
    out: dict[str, list[tuple[str, str]]] = {}
    before: frozenset[str] = frozenset()
    for day in sorted(lists):
        for n in lists[day] - before:
            out.setdefault(n, []).append((day, ""))
        for n in before - lists[day]:
            out[n][-1] = (out[n][-1][0], day)
        before = lists[day]
    return out


def lives(prices: pd.DataFrame, names: dict, lists: dict, actions: pd.DataFrame, endings: pd.DataFrame, gaps: pd.DataFrame, key: dict[str, str]) -> pd.DataFrame:
    who: dict[str, list[str]] = {}
    for n, r in names.items():
        t = r["nse_tickers"].split()
        who.setdefault(key[t[0]] if t else n, []).append(n)
    inside, ended = spells(lists), endings.set_index("company")
    traded = {c: g for c, g in prices.groupby("company")}
    rows = []
    for c, ns in sorted(who.items()):
        g, sp, bad = traded.get(c), sorted(s for n in ns for s in inside.get(n, [])), []
        act, gap = actions[actions["ticker"].map(key) == c], gaps[gaps["company"] == c]
        r = {"company": c, "names": " | ".join(ns), "tickers": "", "first_trade": "", "last_trade": "", "sessions": 0,
             "in_index": " ".join(f"{a}/{b}" for a, b in sp), "actions": len(act), "gaps": len(gap)}
        if g is None:
            bad.append("no price")
            days = pd.DatetimeIndex([])
        else:
            days = pd.DatetimeIndex(g["date"])
            r.update(tickers=" ".join(dict.fromkeys(g["symbol"])), first_trade=str(days[0].date()), last_trade=str(days[-1].date()), sessions=len(days))
        idle = 0
        for a, b in sp:
            a, b = pd.Timestamp(a), pd.Timestamp(b) if b else LAST
            seen = pd.DatetimeIndex([a, *days[(days > a) & (days < b)], b])
            idle = max(idle, int((seen[1:] - seen[:-1]).days.max()))
        r["longest_wait_in_index"] = idle
        if idle > 30:
            bad.append(f"{idle} days in the index with no trade")
        r["how_it_ended"] = "trading at the end of 2009"
        if c in ended.index:
            e = ended.loc[c]
            r["how_it_ended"] = e["how"] + (f", went on as {e['continues_as']}" if e["continues_as"] else "")
            if e["how"] == "open":
                bad.append("ending not explained")
            elif e["proof"] == "weak source":
                bad.append("ending from a weak source")
        elif g is not None and days[-1] < LAST - pd.Timedelta(days=30):
            bad.append("ended with no row in endings.csv")
        if n := int((gap["why"] == "not found").sum()):
            bad.append(f"{n} gap{'s' * (n > 1)} not explained")
        if n := int((act["note"] == "inferred").sum()):
            bad.append(f"{n} action{'s' * (n > 1)} inferred from the price")
        rows.append({**r, "problems": "; ".join(bad)})
    return pd.DataFrame(rows)


def main(argv: list[str]) -> int:
    read = dict(dtype=str, keep_default_na=False)
    out = lives(pd.read_parquet(argv[0], columns=["company", "symbol", "date"], filters=[("exchange", "==", "NSE")]), build.names(), build.timeline(build.events()),
                pd.read_csv(HERE / "actions.csv", **read), pd.read_csv(HERE / "endings.csv", **read), pd.read_csv(HERE / "gaps.csv", **read), build_prices.chains())
    out.to_csv(HERE / "lives.csv", index=False, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    print(f"{len(out)} shares, {(out['problems'] == '').sum()} with nothing open")
    print(out["problems"].str.split("; ").explode().str.replace(r"^\d+ ", "", regex=True).value_counts().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
