"""S390: "New buy only after existing shares sold": what it changes, told by the program's own record run (model_record.record_run_uncached), each record
run twice, as it is and with the rule (engine/buy_after_sale.py). Read only; two tables:

1. the past: every month the rule would have changed, chained from the record's first month on the rule's own books, no stored book held;
2. the book of one month (`--book`): every month before it held as it is stored, the rule from that month on.

The Recommendation is a practice book and not under the switch; it is shown because it was counted (docs/archive/S390_LOCKED_SHARES_2027-01-01.md).

    python scripts/research/after_sale_tables.py [screener_prices.parquet] [--from 2026-01] [--book 2027-01] [--json out.json]
"""
from __future__ import annotations

import argparse
import io
import json
import logging
import sys
from pathlib import Path
from unittest import mock

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.engine import buy_after_sale, model_record as mr, track_record as tr  # noqa: E402
from src.engine.extra_universe import SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NANO  # noqa: E402
from src.loaders import extra_universe_loader as xl, price_source, screener_loader  # noqa: E402
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402
from src.loaders.price_loader import fetch_benchmark_history  # noqa: E402

PRACTICE = tr.SHADOWS["recommendation"]
RECORDS = {"Nifty 750": SYSTEM_750, "Nifty 1000": SYSTEM_1000, "Ultra Nano": SYSTEM_NANO, "Combined": SYSTEM_COMBINED, "Recommendation": None}


def members(system: str) -> list[str]:
    core = fetch_indices_data(["NIFTY TOTAL MARKET"])["Symbol"].unique().tolist()
    more = {SYSTEM_750: lambda: [], SYSTEM_1000: lambda: list(xl.nifty_1000_members()["Symbol"])}.get(system, lambda: list(xl.members()["Symbol"]))()
    return list(dict.fromkeys(more if system == SYSTEM_NANO else core + more))


def record_run(name: str, closes: pd.DataFrame, bench: pd.Series, since: str | None, stored: bool) -> dict:
    """The record's run as its page makes it, with the rule from `since` on (None: without it), its frozen months held as `stored` or struck again."""
    system, books = RECORDS[name] or SYSTEM_750, mr.freeze_bundle.load_books() if stored else {}
    without = {k: v for k, v in (PRACTICE.config if RECORDS[name] is None else tr.RECORD_CONFIG).items() if k != buy_after_sale.KEY}
    given = {"RECORD_CONFIG": {**without, **({buy_after_sale.KEY: since} if since else {})}}
    if RECORDS[name] is None:
        given["inception"], books = lambda system: PRACTICE.inception, {system: books.get("shadow")}
    px = closes[[s for s in members(system) if s in closes.columns]].astype(float)
    with mock.patch.multiple(mr, **given), mock.patch.object(mr.freeze_bundle, "load_books", lambda *a: books):
        return mr.record_run_uncached(px, bench, system)


def months(r: dict) -> pd.Series:
    """Each month's return in %, the one in progress last."""
    m, live = tr.calendar_month_returns(r["equity_curve"]).copy(), r["live_meta"]
    if live.get("strategy_mtd") is not None:
        m[pd.Period(live["mtd_period"], "M")] = live["strategy_mtd"]
    return 100 * m.sort_index()


def told(review: dict, sessions: pd.DatetimeIndex) -> list[str]:
    """What waited at one review, for whom, and how many sessions: a sentence each."""
    def late(day) -> str:
        n = int(((sessions > review["fill"]) & (sessions <= day)).sum())
        return f"{n} session{'s' * (n != 1)}"

    out = []
    for d in review["deals"]:
        sold = list(d["sold"])
        for b in d["bought"]:
            planned = b["planned"] or b["share"]                  # a stored evening keeps what was bought, not what was planned
            instead = "" if b["share"] == planned else f", and {b['share']} was bought in its place ({b['why']})"
            whom = f"for {sold.pop(0)}" if sold else "at its upper limit"
            out.append(f"{planned} waited {late(d['day'])}, {whom}{instead}")
        out += [f"{s} sold {late(d['day'])} later" for s in sold]
    return out + [f"{b['share']} still waits" for b in review["still"]["waiting"]] + [f"{s} still locked" for s in review["still"]["locked"]]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("store", nargs="?", help="Screener's store as a file; without it, the published one")
    ap.add_argument("--from", dest="since", default="2026-01", help="table 1: the first book month under the rule")
    ap.add_argument("--book", default="2027-01", help="table 2: the month whose book is told")
    ap.add_argument("--json", help="write both tables' figures here too")
    a = ap.parse_args()
    logging.disable(logging.INFO)
    store = a.store or io.BytesIO(price_source.fetch_screener_store_bytes()[0])
    closes, bench, kept = screener_loader.closes(pd.read_parquet(store)), fetch_benchmark_history(period="5y"), {}
    print(f"Prices to {closes.index[-1]:%d %b %Y}, the benchmark to {bench.index[-1]:%d %b %Y}\n\n1. THE PAST, every month the rule changes, in %")
    for name in RECORDS:
        off, on = (record_run(name, closes, bench, since, False) for since in (None, a.since))
        x, y = (m[m.index < pd.Period(a.book, "M")] for m in map(months, (off, on)))
        sessions, kept[name] = on["equity_curve"].index, {"past": {str(p): [x[p], y[p]] for p in x.index}}
        for w in on["waits"]:
            p = pd.Period(w["month"], "M")
            if p in x.index and abs(x[p] - y[p]) > 5e-5:
                print(f"  {name:15}{p:%b %Y}{x[p]:9.2f} -> {y[p]:7.2f}   {'; '.join(told(w, sessions)) or 'nothing waited: the book before it was another one'}")
        total = [100 * float((1 + m / 100).prod() - 1) for m in (x, y)]
        kept[name]["start to date"] = total
        print(f"  {name:15}{len(x):2} months {total[0]:7.1f} -> {total[1]:7.1f}")
    print(f"\n2. THE BOOK OF {a.book}, from the books held before it")
    for name in RECORDS:
        off, on = (record_run(name, closes, bench, since, True) for since in (None, a.book))
        w = next((w for w in on.get("waits") or [] if w["month"] == a.book), None)
        if w is None:
            print(f"  {name}: no book of that month")
            continue
        p, late = pd.Period(a.book, "M"), [b["share"] for b in w["waiting"]]
        gone = [float(months(r).get(p, float("nan"))) for r in (off, on)]
        kept[name]["book"] = {"month": gone, "locked": w["locked"], "sells": w["sells"], "bought": [s for s in w["buys"] if s not in late], "waiting": w["waiting"],
                              "deals": [{"day": f"{d['day']:%Y-%m-%d}", "sold": d["sold"], "bought": d["bought"]} for d in w["deals"]], "still": w["still"],
                              "shares": len(on["live_book"])}
        locked = ", ".join(f"{s} {100 * x:.1f}%" for s, x in w["locked"].items()) or "none"
        print(f"  {name}: {len(w['locked'])} of {len(w['sells'])} sales locked on {w['fill']:%d %b} ({locked})\n"
              f"    bought that evening: {', '.join(kept[name]['book']['bought']) or 'none'}\n"
              f"    waiting: {', '.join(b['share'] + (' (upper limit)' if b['for'] == 'limit' else '') for b in w['waiting']) or 'none'}")
        for d in w["deals"]:
            print(f"    {d['day']:%d %b}: sold {', '.join(d['sold']) or 'none'}; bought {', '.join(b['share'] for b in d['bought']) or 'none'}")
        print(f"    still waiting: {', '.join(b['share'] for b in w['still']['waiting']) or 'none'}; still locked: {', '.join(w['still']['locked']) or 'none'}; {len(on['live_book'])} shares held\n"
              f"    the month to {on['live_meta']['as_of']:%d %b}: {gone[0]:.2f}% -> {gone[1]:.2f}%")
    if a.json:
        Path(a.json).write_text(json.dumps(kept, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
