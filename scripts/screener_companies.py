"""Money in and out, loans and owners of each company, from the pages the weekly earnings job reads (S359).

User, 29 December 2026 ("Yes" to a reader for the five other tables of a company's page) and 31 December ("do the full read in
the 9 January Saturday job"). A step of .github/workflows/screener_earnings.yml, after the quarters are saved, so nothing here can
hold them up. The parser and the store's form: src/loaders/screener_company.py.

    python -I scripts/screener_companies.py every --cache DIR2 --read DIR --from-r2     # each company not in the store yet, once
    python -I scripts/screener_companies.py build --cache DIR --cache DIR2 --store X.parquet --from-r2

``build`` takes what is in hand: the pages the job read for the quarters are kept in DIR and hold these tables too, so an ordinary week
asks for nothing more.

``every`` is the one read of all companies. It asks for those the store lacks, the Nifty Total Market first, at the job's pace
(a pause of 1.5 seconds; measured on 31 December 2026: a page takes 1.0 second and 1 company in 20 needs two, so about 70 minutes for all
1,538; that read was done on 1 January 2027 and its pages are kept on R2, so what is left are the few whose accounts stopped on the group's page). It can stop and go on: after ``--minutes`` no page is begun, what was read is saved, and the next run asks for the rest. When
all are read it asks for nothing: a new listing comes through the quarters' own rule. At the first refusal (HTTP 403 or 429, or a page
that asks for a person) it ends without a second try and writes that into the state file: no later run goes on until a person says so
(``--go-on``, the workflow's input `go_on`).

Writes: the store (R2 ``fundamentals/screener_companies``, every reading, the job starts from it); data/reference/screener_companies.csv,
what the new stock page reads of it (src/newlook/lib/company.py); data/reference/screener_companies_read.json, how far the read of every
company is (this script alone reads it).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import date

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts import screener_earnings as weekly  # noqa: E402
from src.loaders import screener_company as company  # noqa: E402
from src.loaders.screener_quarters import company_data, read_manifest  # noqa: E402

R2_DATASET = "fundamentals/screener_companies"
PAGES_CSV = os.path.join(ROOT, "data", "reference", "screener_companies.csv")
STATE = os.path.join(ROOT, "data", "reference", "screener_companies_read.json")
EVERY_FROM = date(2027, 1, 9)       # user, 31 December 2026: the read of every company is part of the Saturday job of 9 January, not of a run before it
MINUTES = 100                       # with the quarters' own pages (an hour at most) well inside the job's 200


def kind_of(basis: str) -> str:
    """Which saved page company_data() read a company's quarters from: its five tables are taken from the same one, so all figures have one basis."""
    return "standalone" if basis.startswith("standalone (") else "consolidated"


def _page(cache: str, sym: str, kind: str, data: dict) -> company.Company | None:
    path = os.path.join(cache, f"{sym}__{kind}.html")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return company.parse_company(fh.read(), max(data[sym].rows) if sym in data and data[sym].rows else None)


def rows_of(cache: str, newest: str, today: str) -> tuple[pd.DataFrame, dict]:
    """(the rows of a cache's pages, {"pages", "none": companies whose page has no such table, "missing", "unknown", "alone": companies whose
    page of the whole group has accounts that stopped, while the page of the company alone was never asked for}). Of two pages the one whose
    accounts run later stands: a company that lost its last subsidiary files itself alone from then on."""
    manifest = read_manifest(cache) if os.path.exists(os.path.join(cache, "manifest.json")) else {}
    data, basis = company_data(cache, manifest, newest)
    rows, told = [], {"pages": 0, "none": [], "missing": Counter(), "unknown": Counter(), "alone": []}
    for sym in manifest:
        first = kind_of(basis.get(sym, ""))
        got, other = _page(cache, sym, first, data), _page(cache, sym, "consolidated" if first == "standalone" else "standalone", data)
        if other is not None and (got is None or (company.year_end(other.rows) or "") > (company.year_end(got.rows) or "")):
            got = other
        if got is None:
            told["none"].append(sym)
            continue
        if company.stopped(got.rows, newest) and "standalone_url" not in manifest[sym]:
            told["alone"].append(sym)
        told["pages"] += 1
        told["missing"].update(got.missing)
        told["unknown"].update(got.unknown)
        if not got.rows:
            told["none"].append(sym)
        rows += [{"symbol": sym, "read": manifest[sym].get("read", today), **r} for r in got.rows]
    return company.frame(rows), told


def read_store(path: str | None, from_r2: bool) -> pd.DataFrame | None:
    """Every reading kept so far: R2's published store, else a local one. Nothing on R2 yet is the first run; any other fault stops
    the run, or a store of this week's few pages would take the place of all."""
    if from_r2:
        from src.storage.r2 import R2Archive, R2Config
        from src.storage.reader import R2DatasetReader
        try:
            reader = R2DatasetReader(R2Archive(R2Config.from_env()))
            got = reader.read_parquet(reader.resolve_current(R2_DATASET))
            print(f"R2 {R2_DATASET}: {len(got)} rows, {got['symbol'].nunique()} companies")
            return got.drop(columns=["as_of"], errors="ignore")
        except FileNotFoundError:
            print(f"R2 {R2_DATASET}: nothing published yet")
    return pd.read_parquet(path).drop(columns=["as_of"], errors="ignore") if path and os.path.exists(path) else None


def held_by_the_pages(csv: str) -> set[str]:
    return set(pd.read_csv(csv, usecols=["symbol"])["symbol"].astype(str)) if os.path.exists(csv) else set()


def read_state(path: str = STATE) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def left_to_read(symbols: list[str], stored: pd.DataFrame | None, state: dict, first: set[str], in_hand: set[str] = frozenset()) -> list[str]:
    """The companies of the one full read that are still to come, the main list first: not in the store, not read in this very run, and not
    one whose page was asked for before and has no such tables."""
    have = set(stored["symbol"].astype(str)) if stored is not None and len(stored) else set()
    want = [s for s in symbols if s not in have and s not in in_hand and s not in set(state.get("nothing", []))]
    return sorted(want, key=lambda s: (s not in first, s))


def another_form(pages: int, missing: Counter) -> list[str]:
    """The tables that most pages lack: another page than the one this reader knows. One new company without owners is a quiet week."""
    return [k for k, v in missing.items() if pages >= 5 and v > .5 * pages]


def without_tables(manifest: dict, told: dict) -> set[str]:
    """The companies whose page the site does not have, or has without these tables: `every` does not ask for them again. A page that did not
    answer (a fault of the line, a 5xx) is none of them."""
    return {s for s in told["none"] if manifest.get(s, {}).get("status") in (200, 404)}


def write_state(path: str, state: dict) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=1)
        fh.write("\n")


def every(cache: str, read: str | None, from_r2: bool, store: str | None, minutes: float, pause: float, go_on: bool, now: bool,
          today: date | None = None, state_path: str = STATE, fetch=weekly.fetch, universe=None, csv: str = PAGES_CSV) -> int:
    day = today or date.today()
    if day < EVERY_FROM and not now:
        print(f"The read of every company begins on {EVERY_FROM}; nothing asked")
        return 0
    state = read_state(state_path)
    if state.get("refused") and not go_on:
        print(f"::warning::The read of every company was stopped on {state.get('day')} ({state['refused']}); "
              f"{state.get('left')} are left. It goes on only when a person says so (go_on)")
        return 0
    if read and os.path.exists(os.path.join(read, weekly.REFUSED)):
        print("::warning::The site stopped this week's read of the results; the read of every company is left for the next run")
        return 0
    ends = weekly.quarter_ends(day)
    listed, names = universe or weekly.widen_to_every_listed_stock(ends)
    have = read_store(store, from_r2)
    if have is None and (shown := held_by_the_pages(csv)):          # the first filling is not on R2 yet: what the pages have was read
        have = pd.DataFrame({"symbol": sorted(shown)})
    in_hand = set(read_manifest(read)) if read and os.path.exists(os.path.join(read, "manifest.json")) else set()
    # also the few whose accounts stopped on the group's page, read before the page of the company alone was asked for in that case
    alone = [s for s in state.get("alone", []) if s not in in_hand]
    todo = alone + left_to_read(listed(), have, state, weekly.today_list(os.path.join(ROOT, "data", "indices", "ind_niftytotalmarket_list.csv")), in_hand)
    if not todo:
        print("Every company has been read")
        return 0
    refused = fetch(cache, max(pause, 1.5), None, todo, names(), ends[-1], get=weekly.once, minutes=minutes)
    got = read_manifest(cache)
    _, told = rows_of(cache, ends[-1], day.isoformat())
    if not refused and (broken := another_form(told["pages"], told["missing"])):   # nothing of it will be kept: do not ask for them all again next week
        refused = f"the pages have another form: no {', '.join(broken)} on most of {told['pages']}"
    nothing = sorted({*state.get("nothing", []), *without_tables(got, told)})
    left = len(todo) - sum(1 for s in todo if s in got and got[s].get("status") in (200, 404))
    alone = sorted({s for s in alone if s not in got} | set(told["alone"]))
    write_state(state_path, {"day": day.isoformat(), "asked": len(got), "left": left, "refused": refused, "nothing": nothing, "alone": alone})
    print(f"{len(got)} of {len(todo)} companies asked for, {left} left; {len(told['none'])} page(s) without these tables")
    if refused:
        print(f"::error::The read of every company was stopped: {refused}. {left} are left; no run goes on until a person says so (go_on)")
    return 0


def build(caches: list[str], store: str, from_r2: bool, csv: str = PAGES_CSV, today: date | None = None, universe=None, state_path: str = STATE) -> int:
    day = today or date.today()
    ends = weekly.quarter_ends(day)
    made = [rows_of(c, ends[-1], day.isoformat()) for c in caches]
    pages, none = sum(t["pages"] for _, t in made), sum((t["none"] for _, t in made), [])
    if not pages:
        print("No page was read; nothing written")
        return 0
    unknown, missing = sum((t["unknown"] for _, t in made), Counter()), sum((t["missing"] for _, t in made), Counter())
    print(f"{pages} page(s) read for the five tables; without a table: " + (", ".join(f"{k} {v}" for k, v in missing.items()) or "none"))
    if unknown:
        print("::warning::rows this reader does not know, left out: " + "; ".join(f"{t} '{n}' on {k} page(s)" for (t, n), k in unknown.most_common(20)))
    broken = another_form(pages, missing)
    if broken or len(none) == pages:
        print(f"::error::the page has another form: no {', '.join(broken) or 'table'} on most of {pages} page(s); nothing written")
        return 1
    # also of pages kept from an earlier read (scripts/screener_pages_keep.py): the first filling asks the site for nothing, and `every` after it neither
    state = read_state(state_path)
    nothing, alone = set(state.get("nothing", [])), set(state.get("alone", []))
    for c, (_, told) in zip(caches, made, strict=True):
        got = read_manifest(c) if told["pages"] or told["none"] else {}
        nothing |= without_tables(got, told)
        alone = (alone - set(got)) | set(told["alone"])
    if nothing != set(state.get("nothing", [])) or alone != set(state.get("alone", [])):
        write_state(state_path, {"day": day.isoformat(), **state, "nothing": sorted(nothing), "alone": sorted(alone)})
    listed = set((universe or weekly.widen_to_every_listed_stock(ends))[0]())
    new = pd.concat([x for x, _ in made if len(x)], ignore_index=True)
    new = new[new["symbol"].isin(listed)]
    if new.empty:
        print("No page of a listed company; nothing written")
        return 0
    stored = read_store(store, from_r2)
    shown = held_by_the_pages(csv)
    if stored is None and len(shown - set(new["symbol"])) > 5:
        print(f"::error::no store was found, while the pages' copy has {len(shown)} companies: a store of {new['symbol'].nunique()} would take the others off the page. "
              "Publish the first filling to R2 (docs/DATA_CATALOGUE.md, fundamentals/screener_companies), then run again; nothing written")
        return 1
    out = company.merge(stored, new, day.isoformat())
    replaced = out[out["superseded_on"].astype(str) == day.isoformat()]
    print(f"{new['symbol'].nunique()} companies read, {out['symbol'].nunique()} held; {len(replaced)} row(s) of {replaced['symbol'].nunique()} changed since they were read last")
    company.write(out, store, day.isoformat())
    show = company.for_pages(out[~out["symbol"].isin(weekly.not_for_the_pages(listed))])
    show.to_csv(csv, index=False, float_format="%.10g")
    print(f"wrote {store} ({len(out)} rows, {os.path.getsize(store) / 1024:.0f} KB) and {csv} ({len(show)} rows, {os.path.getsize(csv) / 1024:.0f} KB)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("step", choices=["every", "build"])
    ap.add_argument("--cache", required=True, action="append", help="a directory outside the repository with the raw pages (build: one or more)")
    ap.add_argument("--read", help="every: the directory of the pages this run has read already")
    ap.add_argument("--store", help="the full-history parquet to read and write (published to R2)")
    ap.add_argument("--csv", default=PAGES_CSV, help="build: the pages' copy")
    ap.add_argument("--state", default=STATE, help="where the read of every company stands")
    ap.add_argument("--from-r2", action="store_true", help="start from R2's published store")
    ap.add_argument("--minutes", type=float, default=MINUTES, help="every: no page is begun after so many")
    ap.add_argument("--pause", type=float, default=1.5)
    ap.add_argument("--go-on", action="store_true", help="every: go on although the site stopped the run before")
    ap.add_argument("--now", action="store_true", help=f"every: before {EVERY_FROM} too")
    args = ap.parse_args(argv)
    if any(os.path.abspath(c).startswith(ROOT + os.sep) for c in args.cache):
        ap.error("--cache must be outside the repository")
    if args.step == "every":
        return every(args.cache[0], args.read, args.from_r2, args.store, args.minutes, args.pause, args.go_on, args.now, state_path=args.state, csv=args.csv)
    if not args.store:
        ap.error("build needs --store")
    return build(args.cache, args.store, args.from_r2, csv=args.csv, state_path=args.state)


if __name__ == "__main__":
    sys.exit(main())
