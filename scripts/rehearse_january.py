#!/usr/bin/env python3
"""S278, S458: rehearse a month-end in a sandbox checkout, nothing published.

Plan, inputs and pass rules: docs/archive/S278_REHEARSAL_PLAN_2026-12-05.md. Written for 30 December 2026 to
1 January 2027; every date is an argument, and `dates` names those of any month (S458, the end of January 2027:
docs/archive/S458_LEFT/END_OF_JANUARY.md).

    python scripts/rehearse_january.py dates --month 2027-01

    python scripts/rehearse_january.py init --sandbox DIR [--ref HEAD]
    python scripts/rehearse_january.py prepare --sandbox DIR --store screener_prices.parquet \
        --closes nse_closes.parquet --long DIR_OF_LONG_FILES --through 2026-12-30 [--closes-through 2026-12-01]
    faketime "2026-12-30 16:30:00" python scripts/rehearse_january.py night --sandbox DIR \
        --cache CACHE --url http://127.0.0.1:8765 [--momentum] [--skip "backtest reference"]
    faketime "2026-12-30 16:30:00" python scripts/rehearse_january.py status --sandbox DIR --session 2026-12-30
    faketime "2026-12-30 17:30:00" python scripts/rehearse_january.py plans --sandbox DIR --cache CACHE \
        --url http://127.0.0.1:8765 --out plans.json
    python scripts/rehearse_january.py traded --plans plans.json --books books.csv
    faketime "2027-01-01 19:00:00" python scripts/rehearse_january.py freeze --sandbox DIR --cache CACHE \
        --url http://127.0.0.1:8765 --archive BUNDLES --month 2026-12 [--twice] [--trial] [--out first.json]
        [--same-as first.json]
    faketime "2027-01-01 15:30:00" python scripts/rehearse_january.py freeze-faults --sandbox DIR --cache CACHE \
        --url http://127.0.0.1:8765
    faketime "2027-01-01 15:30:00" python scripts/rehearse_january.py books --sandbox DIR --cache CACHE \
        --url http://127.0.0.1:8765 --out on.csv
    python scripts/rehearse_january.py late-list --sandbox DIR --cache CACHE --url http://127.0.0.1:8765 \
        --signal 2027-01-28 [--effective 2027-01-29]
    python scripts/rehearse_january.py off --sandbox DIR --change s245 --dest OFF_DIR
    python scripts/rehearse_january.py diff --on on.csv --off off.csv

`init` makes DIR a detached git worktree of --ref and marks it as a sandbox.

`dates` prints the days of a month's end by NSE's calendar in this checkout: the signal, the purchase, the day of the
index list the book is ranked on, the first session after, the first night the freeze can save the month, and the next
signal, each with the clock (UTC) its night runs at.

`prepare` writes, inside the marked sandbox only:
- one row per session after each file's last real date, through --through. Each
  price moves by a made-up daily step (a seeded random walk, --sigma, 1.5% a day
  by default; --sigma 0 carries every price flat). The step depends only on the
  name and the date, so a stock moves the same in every file. Flat prices would
  make the 31 Dec and 1 Jan closes equal, and a fill one session off would pass;
  moving prices also change the ranks, so the January book differs from
  December's and the buys and sells are exercised. Volumes, P/E, P/B and yields
  are carried flat;
- the files: data/nse_prices/closes.parquet (read before the published copy,
  nse_prices.closes_path), data/benchmarks.csv, data/benchmark_indices.csv,
  data/nse_indices_recent.csv (the sessions after data/nse_indices_history.parquet,
  which is left alone: nse_indices.read_compact joins the two),
  data/nse_total_market.csv and data/former_member_prices.parquet;
- --closes-through DATE leaves NSE's closes at that session, as on a real night: the published file is extended only by
  the monthly freeze (publish_nse_closes.sh), so until then it ends where the month before's freeze left it. `freeze`
  extends it first, as the workflow does. Without the argument the file goes through --through, as in December;
- the Screener store, to DIR/serve/screener_prices.parquet. Serve that folder with
  `python -m http.server` and point UMIYA_SCREENER_URL at it: with no R2 keys the
  store is read from that URL (config.SCREENER_STORE_URL);
- with --long (a folder holding the release's nse_long_close.parquet, nse_long_value.parquet
  and nse_long_report.json), NSE's long file to DIR/serve/, the closes walked as above, the
  traded value flat and the report re-dated; UMIYA_NSE_LONG_URL points at the same folder
  (the Backtest's prices, breadth and the all-time highs' weekly years read it);
- market caps (data/nse_market_caps.csv: the caps of the last date moved with their stock's
  price), all-time highs (data/nse_all_time_highs.csv: raised where a made-up close passes
  them), NSE's sessions (data/nse_trading_days.json) and the flows: data/fii_dii_flows.csv,
  data/nsdl_fpi_daily.csv and data/nse_dii.csv (two sessions behind, as NSE posts it). A
  flow is a made-up draw around the last 20 sessions, seeded by its date, so a month can end
  bought or sold;
- the four "last fetched" stamps (STAMPS), re-dated to the evening of --through. They claim a
  fetch the sandbox did not make; they keep the pages from calling those files late.

`night` runs the night's writers that need no network, in the sandbox, in the night's
order: the month-end Nano list (scripts/build_extra_universe.py, on the sandbox's caps
instead of R2's: `nano_list`; it builds January's Ultra Nano list on the 30 Dec night),
the 750's precompute (scripts/sync_data.py's step 8, from the sandbox's store,
caps and lists), scripts/precompute_systems.py for the other three systems, the 750's own
timeline (scripts/build_membership_history.py, then its --check-copies), the former-member
prices (scripts/sync_former_member_prices.py --only-if-out-of-date, as the daily sync runs it after
the list: the 30 Dec night prices the names the new list drops), then
scripts/build_breadth_history.py (breadth, the signal tests, qualified_now.json) and,
with --momentum (days 2-6 of a month), scripts/build_momentum_health.py. The ranking
tables are copied to DIR/serve/, where the app reads all four through UMIYA_RANKINGS_URL
(ranking_store.snapshot_url), so the pages show whether they use the night's tables. R2
and AWS keys are dropped from its environment: nothing is read from or written to R2.

`status` lists every file the Configuration page dates, against --session, by that page's
rules (config_view.file_dates): which are behind after `prepare` and `night`.

`plans` (S458; after the signal night's `night`) writes what each running system would sell and buy, read through the new
pages' own loader (src/newlook/lib/systems.load): the plan Actions shows, whether the night's stored ranking was taken
("published") or the page had to rank again and why, the holdings and candidates with no close that day.

`traded` (S458; `books` on a sandbox prepared --through the purchase) compares each system's plan with what its record
traded: the same names sold and bought, filled on the day the plan named. Exit 1 at any difference.

`freeze` (S458; a sandbox prepared --through the first session after the month) runs every freeze the workflow runs, its
commands read from the workflow file, each bundle written to BUNDLES instead of R2, then replays each bundle. It fails
unless every running record gains exactly --month and no month before it moves, and prints each record's month and the
book it holds next. --twice runs the commands once more on the ledgers just written: they must write nothing. --trial
puts the ledgers back at the end. --out keeps the result; --same-as compares with a kept one, which is the freeze run a
day late: `freeze --trial --out first.json`, `prepare --through` the next session, `freeze --same-as first.json`; each
month, its book and the next book must be the same. A bundle of the month before in BUNDLES
(freeze_<record>_<month>.zip) is the one the freeze's gate compares the new book with (`_books_formed_then`).

`freeze-faults` (S311; a sandbox prepared --through a first session of a month, or the day after, before its freeze) meets the two
nights a freeze must survive and that `prepare`'s complete files never show it (audit of 23 Dec 2026, L1 and L2):
- a benchmark behind the prices: data/benchmarks.csv is cut at the finished month's end (a session, on the first freeze
  night; two when the freeze is a day late) and the 750's freeze is run into a folder. It must refuse, with no ledger changed. The file is put back;
- a queued freeze run: two copies of the sandbox on a local bare origin, both started from the same commit. The
  first freezes and pushes with the workflow's own commit step; the second then checks out what the workflow's
  checkout names (the branch's tip; no `ref` is its trigger commit) and freezes. It must write nothing.
Each freeze is the real `update_track_record.py --archive-dir`; the sandbox's own ledgers are left as they were.

`late-list` (S330; a sandbox prepared --through a signal, not under faketime: it calls `faketime` itself) meets the
night on which NSE changes its Nifty Total Market file after our run. A made-up notice takes a name the 750's book keeps
out of the Total Market (and of the parts that hold it) and puts the best-ranked name of the Nifty 1000 outside it in,
from --effective (default: the fill's session). The signal night, the sessions after it and the evening of the book's
member day (rebalance_calendar.member_day) are run twice: NSE's files changed by our run of the evening before the
effective day, and only after it. The list, the ranking, the Actions plan and the record's trades must be the same both
ways, and the record must trade what the plan said. The same two runs without the notice show the fault the notice
closes (S278, case "A-late"); they must differ, or the case proves nothing.

`books` writes each system's current model book as the pages show it: the record's book
(`canonical_book.current_book`, on the deep frame the app passes, corporate actions applied) and
Portfolio's whole shares (`book_series`). The frame is the sandbox's store for the universe of
the system's ranking table in DIR/serve, so run `night` first.

`off` makes OFF_DIR a sandbox at DIR's commit with DIR's data/ and serve/ and the code DIR changed since
that commit (`carry_code`), and turns one launch
change off there: its one line (CHANGES) moved to 2099, so the change starts after any book the
rehearsal makes. It prints the files that use the constant: none means an off run cannot differ
yet, and a file that only words a page with it cannot move a book. Run `books` on OFF_DIR too (the record
is rebuilt there, on OFF_DIR's code; run `night` there first only when the change moves what the night
writes: S198 (e) moves the Nano list, so `off` puts its files back as committed and says to), then `diff`
lists, per system, the names only
one book holds and the weights and share counts that differ (the plan's "The effect of each
change on the book").

The sessions are the weekdays NSE's holiday file does not name. A year the file
does not cover yet counts every weekday, and the run says so.

The prices after the last real close are made up, so a rehearsal tests the
mechanics only: dates, rules, files, the freeze, the replay and the pages.

Then run the cycle's offline steps under `faketime`, in the order the plan
gives, with `update_track_record --archive-dir`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".rehearsal-sandbox"
SOURCE = "rehearsal"
SIGMA = 0.015
WIDE = ("data/former_member_prices.parquet",)
LONG = {  # file -> the column naming the series
    "data/benchmark_indices.csv": "index",
    "data/nse_indices_recent.csv": "key",
}
PRICE_FIELDS = {"Close", "close", "nifty500", "nifty50"}  # the store's per-stock field; the CSVs' columns
LONG_FILES = ("nse_long_close.parquet", "nse_long_value.parquet", "nse_long_report.json")
# Dated JSON files a night's job re-stamps when it fetches (the key the Configuration page dates them by, and the
# other stamps written with it). The sandbox has no network for those jobs, so `prepare` re-dates them.
STAMPS = {
    "data/indices_sync_meta.json": ("timestamp", "last_attempt_timestamp"),
    "data/nse_fo_symbols.json": ("as_of",),
    "data/corporate_actions_log.json": ("last_checked", "announced.checked"),   # the second: the new pages' "splits after ... are not checked"
    "data/results_calendar_meta.json": ("fetched_on",),
}
DII_LAG = 2  # sessions: NSE posts its category workbook about two sessions late (datasets.py, nse_dii.csv)
# The 750's precompute, as scripts/sync_data.py's step 8 runs it, from the sandbox's own lists and caps.
PRECOMPUTE_750 = (
    "from scripts.sync_data import _precompute_rankings\n"
    "from src.loaders.indices_loader import fetch_indices_data\n"
    "from src.loaders.mcap_loader import fetch_market_caps\n"
    "u = fetch_indices_data(['NIFTY TOTAL MARKET'])\n"
    "s = u['Symbol'].unique().tolist()\n"
    "_precompute_rankings(s, u, fetch_market_caps(s).reindex(s).dropna())\n"
)
# The month-end Nano list (scripts/build_extra_universe.py), which the daily sync runs before the precompute. It reads
# its market caps from R2, which the sandbox has not, so `night` runs it on caps made from the sandbox's own files
# (`nano_list`). Without it January's Nano book would be ranked on December's list and S198 (e) never rehearsed.
NANO_LIST = (
    "import sys\n"
    "from scripts.rehearse_january import nano_list\n"
    "sys.exit(nano_list())\n"
)

# The daily sync's step 2b (scripts/sync_data.py): the index notices due by the sandbox's date, applied to the
# membership history and the Nifty 1000's list. Rehearsals 1 and 2 (r4-r6) left it out, so the 1000 was ranked on 30 Dec
# on its list from before ind_prs11122026.pdf (INDIAGLYCO out, MILKYMIST in from 31 Dec; S278).
MEMBERSHIP = (
    "from scripts import update_membership_history as u\n"
    "print('membership history changed:', u.main())\n"
)
# One index has a different name in each file; it must move the same in all of them, or the cross-checks
# between them (benchmark_indices.cross_check, build_benchmarks --audit) refuse the made-up rows.
BENCHMARK_COLUMNS = {"nifty500": "nifty_500", "nifty50": "nifty_50"}
# The launch changes an "off" run turns off, one at a time: (file, the one line that switches it on from January
# 2027).
CHANGES = {
    "s245": ("src/engine/rebalance_calendar.py", 'LAST_SESSION_FILL_FROM = "2027-01"'),
    "whole_share": ("src/engine/book_accounting.py", 'WHOLE_SHARE_TOLERANCE_FROM = "2027-01"'),
    "s198e": ("src/engine/ultra_nano.py", 'SWITCH_BOOK = pd.Timestamp("2027-01-01")'),
    "s211": ("src/engine/track_record.py", '"window_rule_from": "2026-12-30",'),
    "s226": ("src/engine/track_record.py", '"nse_sector_cap_from": "2027-01",'),
    "s329": ("src/engine/track_record.py", 'LATER_SIGNAL = "2026-12-30"'),
}
# Files a night writes by a change's rule: an off run puts them back as committed, so `night` on the copy rebuilds
# them by the off rule (the Nano list is built once a month and is not rebuilt while its month is on file).
REBUILT_BY_NIGHT = {"s198e": ("data/nanocap_membership.json", "data/indices/ind_nanocap_list.csv")}
OFF_YEAR = "2099"
SYSTEM_KEYS = ("750", "nano", "1000", "combined")
LEDGER_FILES = ("track_record*.json", "record_books.json")
FREEZE_WORKFLOW = Path(".github/workflows/monthly_track_record.yml")
# Each system's current book as the pages show it, run inside a sandbox (its own code and data): the record's book
# on the deep frame app.py passes (the store for the system's universe, corporate actions applied), and Portfolio's
# whole shares from book_series. Arguments: the CSV to write, the systems.
BOOKS = (
    "import sys\n"
    "import pandas as pd\n"
    "from src.core.config import MODEL_BOOK_CAPITAL\n"
    "from src.engine.corporate_actions import adjust_ohlc, load_events\n"
    "from src.engine.systems import inception, ledger_path\n"
    "from src.engine.track_record import load_ledger\n"
    "from src.loaders import price_source as ps\n"
    "from src.loaders.price_loader import fetch_benchmark_history\n"
    "from src.loaders.ranking_store import asset_name, read_snapshot\n"
    "from src.ui.book_series import book_series\n"
    "from src.ui.canonical_book import current_book\n"
    "out, systems = sys.argv[1], sys.argv[2].split(',')\n"
    "close = ps.from_screener(pd.read_parquet('serve/screener_prices.parquet')).close\n"
    "bench = fetch_benchmark_history(period='5y')\n"
    "events = load_events()\n"
    "rows = []\n"
    "for system in systems:\n"
    "    rank, meta = read_snapshot(f'serve/{asset_name(system)}')\n"
    "    universe = set(map(str, meta['universe']))\n"
    "    deep = close[[c for c in close.columns if c in universe]].copy()\n"
    "    adjusted, applied = adjust_ohlc({'close': deep}, events)\n"
    "    deep = adjusted['close'] if applied else deep\n"
    "    book, record = current_book(deep, bench, system)\n"
    "    ledger = load_ledger(ledger_path(system), inception(system))\n"
    "    series = book_series(book, record, ledger, rank, deep, bench, MODEL_BOOK_CAPITAL)\n"
    "    shares = series.table.set_index('Symbol')['Shares'] if series is not None else pd.Series(dtype=float)\n"
    "    for _, r in book.iterrows():\n"
    "        rows.append({'system': system, 'Symbol': r['Symbol'], 'Weight %': r['Weight %'],\n"
    "                     'Shares': shares.get(r['Symbol']), 'Entry Date': r['Entry Date'],\n"
    "                     'Entry Price': r['Entry Price'], 'Price Now': r['Price Now'],\n"
    "                     'Rank at Rebalance': r['Rank at Rebalance'],\n"
    "                     'fill_date': book.attrs.get('fill_date'), 'as_of': book.attrs.get('as_of')})\n"
    "    print(f'{system}: {len(book)} names, fill {book.attrs.get(\"fill_date\")}, as of {book.attrs.get(\"as_of\")}')\n"
    "pd.DataFrame(rows).to_csv(out, index=False)\n"
)
# The signal night's plan for the 750, as Actions gathers it (src/ui/views/actions_page.gather), run inside a sandbox: the
# record's book, model_plan, the ranking in serve/ with app.py's exit average. Argument: the JSON to write.
PLAN = (
    "import json, sys\n"
    "import pandas as pd\n"
    "from src.engine.corporate_actions import adjust_ohlc, load_events\n"
    "from src.engine.exit_watch import with_exit_average\n"
    "from src.engine.model_record import average_closes\n"
    "from src.loaders import price_source as ps\n"
    "from src.loaders.price_loader import fetch_benchmark_history\n"
    "from src.loaders.ranking_store import asset_name, read_snapshot\n"
    "from src.ui.canonical_book import current_book\n"
    "from src.ui.model_plan import model_plan\n"
    "from src.ui.views.actions_view import next_rebalance\n"
    "close = ps.from_screener(pd.read_parquet('serve/screener_prices.parquet')).close\n"
    "rank, meta = read_snapshot(f\"serve/{asset_name('750')}\")\n"
    "deep = close[[c for c in close.columns if c in set(map(str, meta['universe']))]].copy()\n"
    "adjusted, applied = adjust_ohlc({'close': deep}, load_events())\n"
    "deep = adjusted['close'] if applied else deep\n"
    "bench = fetch_benchmark_history(period='5y')\n"
    "rank = with_exit_average(rank, average_closes(deep, '750'))\n"
    "check, fill = next_rebalance(deep.index.max())\n"
    "book, record = current_book(deep, bench, '750')\n"
    "plan = model_plan(book, record, rank, deep, bench, '750', check)\n"
    "ranks = rank.set_index(rank['Symbol'].astype(str))['Rank']\n"
    "json.dump({'check': f'{check:%Y-%m-%d}', 'fill': f'{fill:%Y-%m-%d}', 'book': sorted(book['Symbol']),\n"
    "           'sells': sorted(plan.sells), 'buys': sorted(plan.buys),\n"
    "           'off_list': sorted(plan.off_list), 'ranks': {k: float(v) for k, v in ranks.items() if pd.notna(v)},\n"
    "           'universe': sorted(map(str, meta['universe']))}, open(sys.argv[1], 'w'))\n"
)


def benchmark_index_names() -> dict[str, str]:
    """data/benchmark_indices.csv's keys -> their name in NSE's index files (nifty50 -> nifty_50)."""
    sys.path.insert(0, str(ROOT))
    from src.loaders import benchmark_indices
    return {k: benchmark_indices.nse_key(k) for k in benchmark_indices.SERIES}


def draw(key: str) -> float:
    """One N(0, 1) draw seeded by `key` alone: the same key gives the same number in every run and file."""
    return float(np.random.default_rng(int.from_bytes(
        hashlib.sha256(key.encode()).digest()[:8], "big")).standard_normal())


def path(name: str, days: list[pd.Timestamp], sigma: float) -> np.ndarray:
    """The made-up price of `name` on each of `days`, as a multiple of its last real close: the product of
    one N(0, sigma) log step per day, seeded by the name and the date (so the same in every file)."""
    if not sigma or not days:
        return np.ones(len(days))
    steps = [draw(f"{name}|{d:%Y-%m-%d}") for d in days]
    return np.exp(np.cumsum(sigma * np.asarray(steps)))


def sessions(after, through, holidays_csv: Path) -> tuple[list[pd.Timestamp], list[int]]:
    """The weekdays after `after` through `through` that the holiday file does not name, and the
    years among them that the file does not cover (every weekday counts there)."""
    hol = pd.read_csv(holidays_csv)
    days = set(pd.to_datetime(hol["date"]).dt.normalize())
    covered = {d.year for d in days}
    out = [d for d in pd.bdate_range(pd.Timestamp(after) + pd.Timedelta(days=1), pd.Timestamp(through))
           if d not in days]
    return out, sorted({d.year for d in out} - covered)


def extend_wide(frame: pd.DataFrame, days: list[pd.Timestamp], sigma: float = 0.0) -> pd.DataFrame:
    """`frame` (dates down, series across) with a row per new day: its last row, each price column moved
    along `path` (columns (symbol, field) move when field is a price; plain columns are all prices)."""
    new = [d for d in days if d > frame.index.max()]
    if not new:
        return frame
    tail = pd.DataFrame([frame.iloc[-1].to_numpy()] * len(new), index=pd.DatetimeIndex(new),
                        columns=frame.columns)
    for col in frame.columns:
        name, field = col if isinstance(col, tuple) else (col, "close")
        if field in PRICE_FIELDS:
            tail[col] = tail[col].to_numpy(dtype=float) * path(str(name), new, sigma)
    tail = tail.astype(frame.dtypes.to_dict())
    tail.index.name = frame.index.name
    return pd.concat([frame, tail])


def extend_long(frame: pd.DataFrame, days: list[pd.Timestamp], key: str, sigma: float = 0.0,
                names: dict[str, str] | None = None) -> pd.DataFrame:
    """A long file (date, key, values): the last row of each key still current (on the file's last
    date) on every new day, its close moved along `path` (under its name in `names`, if there). A series
    that stopped earlier stays stopped."""
    names = names or {}
    dates = pd.to_datetime(frame["date"])
    last = frame.assign(_d=dates).sort_values("_d").groupby(key, sort=False).tail(1)
    last = last[last["_d"] == dates.max()]
    rows = []
    for _, row in last.iterrows():
        new = [d for d in days if d > row["_d"]]
        for d, f in zip(new, path(names.get(str(row[key]), str(row[key])), new, sigma)):
            r = row.drop("_d").copy()
            r["date"] = d if pd.api.types.is_datetime64_any_dtype(frame["date"]) else d.strftime("%Y-%m-%d")
            for c in PRICE_FIELDS & set(r.index):
                r[c] = float(r[c]) * f
            if "source" in r.index:
                r["source"] = SOURCE
            rows.append(r)
    if not rows:
        return frame
    return pd.concat([frame, pd.DataFrame(rows, columns=frame.columns)], ignore_index=True)


def extend_long_files(src: Path, serve: Path, plan, through: str, sigma: float) -> list[str]:
    """NSE's long file (closes walked, traded value flat, the report re-dated) from `src` to `serve`."""
    real = pd.read_parquet(src / LONG_FILES[0])
    close = extend_wide(real, plan(real.index.max()), sigma)
    close.to_parquet(serve / LONG_FILES[0])
    value = pd.read_parquet(src / LONG_FILES[1])
    extend_wide(value, plan(value.index.max()), 0.0).to_parquet(serve / LONG_FILES[1])
    report = json.loads((src / LONG_FILES[2]).read_text(encoding="utf-8"))
    last = f"{close.index.max():%Y-%m-%d}"
    report.update(last_session=last, until=last, sessions=len(close), built=through,
                  rehearsal=f"S278: sessions after {report.get('until')} are made up")
    (serve / LONG_FILES[2]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    return [f"long file {real.index.max():%Y-%m-%d} -> {last} ({len(close) - len(real)} sessions)"]


def extend_caps(caps: pd.DataFrame, plan, sigma: float) -> tuple[pd.DataFrame, int]:
    """The caps dated on the file's last date, moved with their stock's made-up price and re-dated to the last
    new session; older rows (a stock the last file lacked) keep their date, as the daily sync keeps them."""
    dates = pd.to_datetime(caps["AsOf"], errors="coerce")
    last = dates.max()
    days = plan(last)
    if not days:
        return caps, 0
    caps = caps.copy()
    cur = dates == last
    caps.loc[cur, "MarketCap"] = [float(c) * float(path(str(s), days, sigma)[-1])
                                  for s, c in zip(caps.loc[cur, "Symbol"], caps.loc[cur, "MarketCap"])]
    caps.loc[cur, "AsOf"] = f"{days[-1]:%Y-%m-%d}"
    if "Source" in caps.columns:
        caps.loc[cur, "Source"] = SOURCE
    return caps, int(cur.sum())


def extend_highs(highs: pd.DataFrame, store: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """All-time highs raised where a close in the store after the file's AsOf passes them, re-dated to the
    store's last session. The store's closes are the highs' basis (ath_loader.build_ath_snapshot)."""
    as_of = pd.Timestamp(str(highs["AsOf"].iloc[0]))
    closes = store.xs("Close", axis=1, level=-1)
    new = closes[closes.index > as_of].apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all")
    if new.empty:
        return highs, 0
    highs = highs.copy()
    peak = highs["Symbol"].map(new.max())
    up = peak > highs["ATH"]
    when = new.idxmax()
    highs.loc[up, "ATH"] = peak[up]
    highs.loc[up, "ATHDate"] = [f"{when[s]:%Y-%m-%d}" for s in highs.loc[up, "Symbol"]]
    highs["AsOf"] = f"{new.index.max():%Y-%m-%d}"
    return highs, int(up.sum())


def _spread(net: pd.Series) -> float:
    """The made-up nets' scale (₹ Cr): the recent nets' standard deviation, or 1,000 when there are too few rows
    to have one (one row gives 0; the sample SD gave NaN, which `or` did not catch)."""
    sd = float(net.std(ddof=0))  # the site's convention (test_volatility_convention), on made-up nets
    return sd if np.isfinite(sd) and sd > 0 else 1000.0


def extend_flows(flows: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/fii_dii_flows.csv with a row per category per day: the last 20 sessions' mean buying, and a net
    drawn around their spread, seeded by the category and the date."""
    if not days:
        return flows
    dates = pd.to_datetime(flows["date"])
    rows = []
    for cat in flows.loc[dates == dates.max(), "category"]:
        recent = flows[flows["category"] == cat].tail(20)
        buy, spread = float(recent["buy"].mean()), _spread(recent["net"])
        for d in days:
            net = round(spread * draw(f"flows|{cat}|{d:%Y-%m-%d}"), 2)
            rows.append({"date": f"{d:%Y-%m-%d}", "category": cat, "buy": round(buy, 2),
                         "sell": round(buy - net, 2), "net": net, "fetched_at": f"{d:%Y-%m-%d}T14:45:00Z"})
    add = pd.DataFrame(rows, columns=flows.columns).sort_values(["date", "category"])
    return pd.concat([flows, add], ignore_index=True)


def extend_nsdl(nsdl: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/nsdl_fpi_daily.csv with a row per day: a net drawn around the last 20 sessions' spread, nothing in
    the primary market, the dollar figure at the recent rate."""
    if not days:
        return nsdl
    recent = nsdl.tail(20)
    buy, spread = float(recent["exchange_buy"].mean()), _spread(recent["exchange_net"])
    big = recent.loc[recent["equity_net"].abs().idxmax()]
    rate = float(big["equity_net_usd_mn"]) / float(big["equity_net"]) if float(big["equity_net"]) else 0.11
    rows = []
    for d in days:
        net = round(spread * draw(f"nsdl|{d:%Y-%m-%d}"), 2)
        rows.append({"date": f"{d:%Y-%m-%d}", "exchange_buy": round(buy, 2), "exchange_sell": round(buy - net, 2),
                     "exchange_net": net, "primary_net": 0.0, "equity_net": net,
                     "equity_net_usd_mn": round(net * rate, 2), "source": SOURCE})
    return pd.concat([nsdl, pd.DataFrame(rows, columns=nsdl.columns)], ignore_index=True)


def extend_dii(dii: pd.DataFrame, days: list[pd.Timestamp]) -> pd.DataFrame:
    """data/nse_dii.csv's day rows for `days`, as the last 20 day rows' mean buying and a drawn net."""
    if not days:
        return dii
    recent = dii[dii["kind"] == "day"].tail(20)
    buy, spread = float(recent["buy"].mean()), _spread(recent["net"])
    scope = recent["scope"].iloc[-1]
    rows = []
    for d in days:
        net = round(spread * draw(f"dii|{d:%Y-%m-%d}"), 2)
        rows.append({"kind": "day", "period": f"{d:%Y-%m-%d}", "buy": round(buy, 2), "sell": round(buy - net, 2),
                     "net": net, "scope": scope})
    return pd.concat([dii, pd.DataFrame(rows, columns=dii.columns)], ignore_index=True)


def restamp(meta: dict, keys: tuple[str, ...], day: str) -> dict:
    """`meta` with each of `keys` re-dated to `day`'s evening (16:00 UTC, 21:30 IST), in the form it holds:
    a plain date, or a time with its zone. "a.b" is the key b of the table a."""
    out = dict(meta)
    for k in keys:
        table, _, inner = k.partition(".")
        if inner and isinstance(out.get(table), dict):
            out[table] = restamp(out[table], (inner,), day)
        elif k in out:
            out[k] = day if len(str(out[k])) == 10 else f"{day}T16:00:00+00:00"
    if "last_synced" in out:   # indices_sync_meta's text stamps, written with its timestamp
        text = pd.Timestamp(day).strftime("%d %b %Y") + ", 21:30"
        out["last_synced"] = text
        if "last_attempt" in out:
            out["last_attempt"] = text
    return out


def _require_sandbox(sandbox: Path) -> Path:
    sandbox = sandbox.resolve()
    if not (sandbox / MARKER).exists():
        raise SystemExit(f"{sandbox} is not a rehearsal sandbox (no {MARKER}); run `init` first.")
    return sandbox


def init(sandbox: Path, ref: str) -> int:
    sandbox = sandbox.resolve()
    if sandbox.exists():
        raise SystemExit(f"{sandbox} exists; give a new folder.")
    subprocess.run(["git", "worktree", "add", "--detach", str(sandbox), ref], cwd=ROOT, check=True)
    (sandbox / MARKER).write_text(f"S278 rehearsal sandbox of {ref}; its data/ is scratch, never committed.\n")
    print(f"sandbox {sandbox} at {ref}")
    return 0


def prepare(sandbox: Path, store: Path, closes: Path, through: str, sigma: float = SIGMA,
            long_dir: Path | None = None, closes_through: str | None = None) -> int:
    sandbox = _require_sandbox(sandbox)
    hol = sandbox / "data" / "reference" / "nse" / "holidays.csv"
    report = []

    def plan(last) -> list[pd.Timestamp]:
        days, uncovered = sessions(last, through, hol)
        if uncovered:
            report.append(f"no NSE holidays for {uncovered}: every weekday there counts as a session")
        return days

    st = pd.read_parquet(store)
    serve = sandbox / "serve"
    serve.mkdir(exist_ok=True)
    out = extend_wide(st, plan(st.index.max()), sigma)
    out.to_parquet(serve / "screener_prices.parquet")
    report.append(f"store {st.index.max():%Y-%m-%d} -> {out.index.max():%Y-%m-%d} ({len(out) - len(st)} sessions)")
    store_out = out
    if long_dir is not None:
        report += extend_long_files(long_dir, serve, plan, through, sigma)

    nse = pd.read_parquet(closes)
    path_ = sandbox / "data" / "nse_prices" / "closes.parquet"
    until = pd.Timestamp(closes_through or through)
    out = extend_wide(nse, [d for d in plan(nse.index.max()) if d <= until], sigma)
    out.to_parquet(path_)
    report.append(f"NSE closes -> {out.index.max():%Y-%m-%d}"
                  + (" (where the month before's freeze left them)" if closes_through else ""))

    bench_path = sandbox / "data" / "benchmarks.csv"
    bench = pd.read_csv(bench_path)
    last = pd.Timestamp(bench["date"].iloc[-1])
    days = plan(last)
    add = pd.DataFrame([{**bench.iloc[-1].to_dict(), "date": d.strftime("%Y-%m-%d"), "source": SOURCE} for d in days])
    for c in ("nifty500", "nifty50"):
        if len(add):
            add[c] = add[c].astype(float) * path(BENCHMARK_COLUMNS[c], days, sigma)
    if len(add):
        pd.concat([bench, add], ignore_index=True).to_csv(bench_path, index=False)
    report.append(f"benchmarks.csv +{len(add)}")

    tm_path = sandbox / "data" / "nse_total_market.csv"  # date, close: the pages' Nifty Total Market
    tm = pd.read_csv(tm_path)
    days = plan(pd.Timestamp(tm["date"].iloc[-1]))
    if days:
        add = pd.DataFrame({"date": [d.strftime("%Y-%m-%d") for d in days],
                            "close": float(tm["close"].iloc[-1]) * path("nifty_total_market", days, sigma)})
        pd.concat([tm, add], ignore_index=True).to_csv(tm_path, index=False)
    report.append(f"nse_total_market.csv +{len(days)}")

    for rel in WIDE:
        p = sandbox / rel
        f = pd.read_parquet(p)
        extend_wide(f, plan(f.index.max()), sigma).to_parquet(p)
        report.append(f"{rel} -> {through}")
    for rel, key in LONG.items():
        p = sandbox / rel
        f = pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)
        days = plan(pd.to_datetime(f["date"]).max())
        g = extend_long(f, days, key, sigma, benchmark_index_names() if key == "index" else None)
        (g.to_parquet(p, index=False) if p.suffix == ".parquet" else g.to_csv(p, index=False))
        report.append(f"{rel} +{len(g) - len(f)} rows")
    data = sandbox / "data"
    caps, n = extend_caps(pd.read_csv(data / "nse_market_caps.csv"), plan, sigma)
    caps.to_csv(data / "nse_market_caps.csv", index=False)
    report.append(f"nse_market_caps.csv: {n} caps moved and re-dated")
    highs, n = extend_highs(pd.read_csv(data / "nse_all_time_highs.csv"), store_out)
    highs.to_csv(data / "nse_all_time_highs.csv", index=False)
    report.append(f"nse_all_time_highs.csv: {n} new highs, AsOf {highs['AsOf'].iloc[0]}")
    td_path = data / "nse_trading_days.json"
    td = json.loads(td_path.read_text(encoding="utf-8"))
    add = [f"{d:%Y-%m-%d}" for d in plan(max(td["trading_days"]))]
    td["trading_days"] = sorted(set(td["trading_days"]) | set(add))
    td_path.write_text(json.dumps(td, indent=1) + "\n", encoding="utf-8")
    report.append(f"nse_trading_days.json +{len(add)}")
    p = data / "fii_dii_flows.csv"
    f = pd.read_csv(p)
    g = extend_flows(f, plan(pd.to_datetime(f["date"]).max()))
    g.to_csv(p, index=False)
    report.append(f"fii_dii_flows.csv +{len(g) - len(f)} rows")
    p = data / "nsdl_fpi_daily.csv"
    f = pd.read_csv(p)
    g = extend_nsdl(f, plan(pd.to_datetime(f["date"]).max()))
    g.to_csv(p, index=False)
    report.append(f"nsdl_fpi_daily.csv +{len(g) - len(f)} rows")
    p = data / "nse_dii.csv"
    f = pd.read_csv(p)
    days = plan(pd.to_datetime(f.loc[f["kind"] == "day", "period"]).max())
    g = extend_dii(f, days[:-DII_LAG] if len(days) > DII_LAG else [])
    g.to_csv(p, index=False)
    report.append(f"nse_dii.csv +{len(g) - len(f)} day rows ({DII_LAG} sessions behind, as NSE posts it)")
    for rel, keys in STAMPS.items():
        p = sandbox / rel
        p.write_text(json.dumps(restamp(json.loads(p.read_text(encoding="utf-8")), keys, through), indent=1)
                     + "\n", encoding="utf-8")
    report.append(f"re-stamped, not fetched: {', '.join(Path(r).name for r in STAMPS)}")
    for line in dict.fromkeys(report):
        print("  " + line)
    return 0


def offline_caps(root: Path) -> pd.DataFrame:
    """One day of nse/market_caps as build_extra_universe reads it from R2 (symbol, series, mcap in rupees, security),
    made from the files under `root`: the caps of data/nse_market_caps.csv's last date (the ranked stocks, moved by
    `prepare`), then the Ultra Nano band's stocks that file lacks (data/indices/ind_ultra_nano_band.csv, at their real
    caps of the band's date). Series and name come from NSE's equity list (the band's own series first); a stock the
    list does not name gets no series, so the list's screen leaves it out as it leaves out SME stocks. No category
    column, so `extra_universe.members` reads every row as listed."""
    from src.core.config import CRORE

    data = root / "data"
    caps = pd.read_csv(data / "nse_market_caps.csv")
    asof = pd.to_datetime(caps["AsOf"], errors="coerce")
    caps = caps[asof == asof.max()]
    out = pd.DataFrame({"symbol": caps["Symbol"].astype(str).str.strip(),
                        "mcap": pd.to_numeric(caps["MarketCap"], errors="coerce"), "series": None})
    band_path = data / "indices" / "ind_ultra_nano_band.csv"
    if band_path.exists():
        band = pd.read_csv(band_path)
        band = band[~band["Symbol"].astype(str).str.strip().isin(set(out["symbol"]))]
        out = pd.concat([out, pd.DataFrame({"symbol": band["Symbol"].astype(str).str.strip(),
                                            "mcap": pd.to_numeric(band["MarketCapCr"], errors="coerce") * CRORE,
                                            "series": band["Series"].astype(str).str.strip()})],
                        ignore_index=True)
    eq = pd.read_csv(data / "reference" / "nse" / "equity_l.csv", dtype=str)
    eq.columns = [c.strip() for c in eq.columns]
    eq = eq.assign(SYMBOL=eq["SYMBOL"].str.strip()).drop_duplicates("SYMBOL").set_index("SYMBOL")
    out["series"] = out["series"].fillna(out["symbol"].map(eq["SERIES"].str.strip()))
    out["security"] = out["symbol"].map(eq["NAME OF COMPANY"]).fillna("")
    return out.dropna(subset=["mcap"]).reset_index(drop=True)


def nano_list(root: Path = ROOT) -> int:
    """scripts/build_extra_universe.py as the daily sync runs it (only when a list is due), with R2 answered from
    the files under `root`: the sessions held are NSE's confirmed sessions (data/nse_trading_days.json) and the caps
    file's date, and every day asked is answered with `offline_caps`, which says so when the day differs from the
    caps' own. Its own refusals (a short Nifty 1000 file, a list shorter than the rule allows) stand. `night` runs
    it in the sandbox under faketime, before the precompute."""
    from contextlib import ExitStack
    from unittest import mock

    import scripts.build_extra_universe as build
    import src.storage.r2 as r2
    import src.storage.reader as reader

    data = root / "data"
    caps = offline_caps(root)
    asof = pd.to_datetime(pd.read_csv(data / "nse_market_caps.csv")["AsOf"], errors="coerce").max().date()
    days = json.loads((data / "nse_trading_days.json").read_text(encoding="utf-8"))["trading_days"]
    held = {pd.Timestamp(d).date() for d in days} | {asof}

    class NoKeys:
        @staticmethod
        def from_env():
            return None

    class Archive:
        def __init__(self, config):
            pass

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_current(self, dataset, as_of):
            if as_of != asof.isoformat():
                print(f"  rehearsal: the caps of {asof} answer for {as_of} (the sandbox holds one day of caps)")
            return as_of

        def read_parquet(self, key):
            return caps

    with ExitStack() as stack:
        stack.enter_context(mock.patch.object(r2, "R2Config", NoKeys))
        stack.enter_context(mock.patch.object(r2, "R2Archive", Archive))
        stack.enter_context(mock.patch.object(reader, "R2DatasetReader", Reader))
        stack.enter_context(mock.patch.object(build, "present_dates", lambda archive, dataset: held))
        return build.main([])


def night_env(cache: Path, url: str) -> dict[str, str]:
    """The environment of the night's writers and of the sandbox's app: no R2 or AWS keys, the cache in
    `cache`, the store, the long file and the ranking tables from the sandbox's folder at `url`."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    url = url.rstrip("/")
    env.update(PYTHONPATH=".", UMIYA_DATA_DIR=str(cache), UMIYA_SCREENER_URL=f"{url}/screener_prices.parquet",
               UMIYA_NSE_LONG_URL=url, UMIYA_RANKINGS_URL=f"{url}/rankings.parquet")
    return env


def night_steps(momentum: bool, reference_long: Path | None = None) -> list[tuple[str, list[str]]]:
    """(label, python arguments) in the night's order: the month-end Nano list (`nano_list`), the notices due that
    night (`MEMBERSHIP`, the daily sync's step 2b), the daily sync's precompute (the 750's, then the other three),
    the 750's own timeline and the check that both Total Market timelines agree, its former-member prices (offline, NSE's tail on R2 is not read: a leaver keeps the sandbox store's closes), the
    long file's breadth, momentum's record on days 2-6, and the Backtest's weekly reference from `reference_long`
    (the long file as the last Sunday's run read it)."""
    steps = [("nano list", ["-c", NANO_LIST]),
             ("membership history", ["-c", MEMBERSHIP]),
             ("precompute 750", ["-c", PRECOMPUTE_750]),
             ("precompute nano, combined, 1000", ["scripts/precompute_systems.py"]),
             # The daily sync's "Record index membership" and "The two Total Market timelines agree": the 750's own
             # timeline (the top level of data/membership_history.json), which the 750's record, Actions' sells and
             # Portfolio read. Without them (r7 and r8, 24-25 Dec) a Total Market list that follows NSE's notice moved
             # the 750's rankings but not its record: the 30 Dec Actions page read no trade, the January book sold
             # SHYAMMETL and bought GLENMARK. A disagreement fails the night here; the daily sync fails in its last step.
             ("750 timeline", ["scripts/build_membership_history.py"]),
             ("the two Total Market timelines agree", ["scripts/build_membership_history.py", "--check-copies"]),
             # The daily sync's "Rebuild former-member prices" step, after the list: on the 30 Dec night it prices the names
             # the Ultra Nano list drops, which December's book still holds. Without it, rehearsal 1 (15 Dec) read Nano's
             # December on the 31 Dec Portfolio as +2.8% against the frozen +3.96%, with another January book.
             ("former-member prices", ["scripts/sync_former_member_prices.py", "--only-if-out-of-date"]),
             ("breadth, signal tests, qualified now", ["scripts/build_breadth_history.py"])]
    if momentum:
        steps.append(("momentum's record", ["scripts/build_momentum_health.py"]))
    if reference_long is not None:
        steps.append(("backtest reference", ["scripts/build_backtest_reference.py", "--long", str(reference_long)]))
    return steps


def last_sunday_cut(close: pd.DataFrame, today) -> pd.DataFrame:
    """The long file as backtest_reference.yml's Sunday run reads it: the sessions before the last Sunday on or
    before `today`."""
    today = pd.Timestamp(today).normalize()
    sunday = today - pd.Timedelta(days=(today.day_of_week + 1) % 7)
    return close[close.index < sunday]


def night(sandbox: Path, cache: Path, url: str, momentum: bool = False, skip: tuple[str, ...] = ()) -> int:
    sandbox = _require_sandbox(sandbox)
    cache.mkdir(parents=True, exist_ok=True)
    env = night_env(cache.resolve(), url)
    labels = [label for label, _ in night_steps(True, Path("any"))]
    unknown = sorted(set(skip) - set(labels))
    if unknown:
        raise SystemExit(f"no such step: {', '.join(unknown)}; the steps are {', '.join(labels)}")
    long_close = sandbox / "serve" / LONG_FILES[0]
    reference_long = None
    if "backtest reference" in skip:
        pass
    elif long_close.exists():
        reference_long = cache.resolve() / "backtest_reference_long.parquet"
        cut = last_sunday_cut(pd.read_parquet(long_close), pd.Timestamp.today())
        cut.to_parquet(reference_long)
        print(f"  backtest reference from the long file to {cut.index.max():%Y-%m-%d} (the last Sunday's run)")
    else:
        print("  backtest reference: not run (no long file in serve/; prepare --long)")
    failed = []
    for label, args in night_steps(momentum, reference_long):
        if label in skip:
            print(f"  {label}: left out (--skip)")
            continue
        run = subprocess.run([sys.executable, *args], cwd=sandbox, env=env, capture_output=True, text=True)
        log = cache / f"night_{label.split(',')[0].replace(' ', '_').replace(chr(39), '')}.log"
        log.write_text(run.stdout + run.stderr, encoding="utf-8")
        bad = run.returncode != 0 or "precompute skipped" in run.stdout or "Ranking precompute skipped" in run.stdout
        if bad:
            failed.append(label)
        print(f"  {label}: {'FAILED' if bad else 'ok'} (rc {run.returncode}; {log})")
    tables = sorted(cache.glob("rankings*.parquet"))
    for t in tables:
        shutil.copy2(t, sandbox / "serve" / t.name)
    print(f"  ranking tables to serve/: {', '.join(t.name for t in tables) or 'none'}")
    print(f"  app: cd {sandbox} && " + " ".join(f"{k}={env[k]}" for k in
          ("UMIYA_DATA_DIR", "UMIYA_SCREENER_URL", "UMIYA_NSE_LONG_URL", "UMIYA_RANKINGS_URL"))
          + " streamlit run app.py (without R2 or AWS keys)")
    return 1 if failed else 0


def status(sandbox: Path, session: str) -> int:
    """The Configuration page's file table for the sandbox's data/, against `session`; 1 if any is behind."""
    sandbox = _require_sandbox(sandbox)
    sys.path.insert(0, str(ROOT))
    from src.ui.views.config_view import file_dates
    rows = file_dates(pd.Timestamp(session), root=str(sandbox / "data"))
    behind = [r for r in rows if "behind" in r["Status"].lower() or r["Status"] == "Not checked"]
    for r in rows:
        print(f"  {'BEHIND ' if r in behind else ''}{r['File']}: {r['Latest']} ({r['Status']})")
    print(f"  {len(behind)} of {len(rows)} behind their rule on {session}")
    return 1 if behind else 0


def _ledgers(root: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for pattern in LEDGER_FILES for p in sorted((root / "data").glob(pattern))}


def _freeze(root: Path, env: dict[str, str], archive: Path, log: Path) -> int:
    """The 750's freeze as the workflow's first freeze step runs it, its bundles in `archive` instead of R2."""
    run = subprocess.run([sys.executable, "scripts/update_track_record.py", "--archive-dir", str(archive)],
                         cwd=root, env=env, capture_output=True, text=True)
    log.write_text(run.stdout + run.stderr, encoding="utf-8")
    return run.returncode


def lagging_benchmark(sandbox: Path, env: dict[str, str], work: Path, freeze=_freeze) -> list[str]:
    """L1: the freeze on a benchmarks.csv that ends with the finished month, short of the new month's sessions (one, on the
    first freeze night). The faults found, none when it refused."""
    path = sandbox / "data" / "benchmarks.csv"
    whole, before = path.read_bytes(), _ledgers(sandbox)
    lines = whole.decode("utf-8").splitlines()
    last = lines[-1].split(",")[0]
    kept = [line for line in lines if line[:7] != last[:7]]
    log = work / "lagging_benchmark.log"
    try:
        path.write_text("\n".join(kept) + "\n", encoding="utf-8")
        rc = freeze(sandbox, env, work / "bundles_lagging", log)
        after = _ledgers(sandbox)
    finally:
        path.write_bytes(whole)
        for name, content in before.items():
            (sandbox / "data" / name).write_bytes(content)
    faults = []
    if rc == 0:
        faults.append(f"the freeze ended green with the benchmark at {kept[-1].split(',')[0]}, behind the "
                      f"prices ({last}): a month nobody froze would raise no alert")
    elif "✗ the benchmark ends" not in log.read_text(encoding="utf-8"):
        faults.append(f"the freeze failed (rc {rc}) for another reason than the benchmark")
    if after != before:
        faults.append("it changed " + ", ".join(sorted(n for n in after if after[n] != before.get(n))))
    return [f"{f} ({log})" for f in faults]


def _workflow_step(workflow: Path, match) -> dict:
    import yaml

    doc = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    return next(s for job in doc["jobs"].values() for s in job["steps"] if match(s))


def queued_freeze(sandbox: Path, env: dict[str, str], work: Path, freeze=_freeze) -> list[str]:
    """L2: two freeze runs created on one commit, the second started after the first pushed. The faults found."""
    def git(cwd: Path, *args: str) -> str:
        return subprocess.run(["git", "-c", "user.name=rehearsal", "-c", "user.email=rehearsal@example.invalid", *args],
                              cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

    workflow = sandbox / FREEZE_WORKFLOW
    commit = _workflow_step(workflow, lambda s: "commit_and_push.sh" in s.get("run", ""))["run"]
    checkout = _workflow_step(workflow, lambda s: str(s.get("uses", "")).startswith("actions/checkout"))
    ref = str((checkout.get("with") or {}).get("ref") or "")
    if ref not in ("", "${{ github.sha }}", "${{ github.ref_name }}", "${{ github.ref }}", "main"):
        raise SystemExit(f"{FREEZE_WORKFLOW}: the checkout's ref {ref!r} is not one this rehearsal knows")

    work = work / "queued"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    origin, first, second = work / "origin.git", work / "first", work / "second"
    git(work, "init", "-q", "--bare", "-b", "main", str(origin))
    # The sandbox as it stands (its commit plus its made-up sessions) is the commit both runs were created on. NSE's
    # closes are git-ignored (R2 holds them), so each copy is given them.
    git(work, "init", "-q", "-b", "main", str(first))
    names = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=sandbox,
                           check=True, capture_output=True, text=True).stdout.split("\0")
    for name in names:
        if name and not name.startswith("serve/") and (sandbox / name).is_file():
            (first / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(sandbox / name, first / name)
    git(first, "add", "-A")
    git(first, "commit", "-q", "-m", "the sandbox")
    git(first, "remote", "add", "origin", str(origin))
    git(first, "push", "-q", "-u", "origin", "main")
    trigger = git(first, "rev-parse", "HEAD")
    git(work, "clone", "-q", str(origin), str(second))
    closes = Path("data/nse_prices/closes.parquet")

    faults = []
    wrote: dict[str, list[str]] = {}
    tips = [trigger]
    for name, root in (("first", first), ("second", second)):
        git(root, "fetch", "-q", "origin")
        git(root, "reset", "-q", "--hard", trigger if name == "second" and ref in ("", "${{ github.sha }}")
            else "origin/main")
        if (sandbox / closes).exists():
            shutil.copy2(sandbox / closes, root / closes)
        log, held = work / f"{name}.log", _ledgers(root)
        rc = freeze(root, env, work / f"bundles_{name}", log)
        wrote[name] = sorted(n for n, content in _ledgers(root).items() if content != held.get(n))
        run = subprocess.run(["bash", "-c", commit], cwd=root, capture_output=True, text=True,
                             env={**env, "PUSH_BACKOFF_SECONDS": "0"})
        with log.open("a", encoding="utf-8") as fh:
            fh.write(run.stdout + run.stderr)
        tips.append(git(origin, "rev-parse", "main"))
        if rc or run.returncode:
            faults.append(f"the {name} run failed (freeze rc {rc}, commit rc {run.returncode}; {log})")
    if tips[1] == trigger:
        faults.append(f"the first run froze nothing ({work / 'first.log'}): prepare the sandbox --through the first "
                      "session of a month not yet frozen")
    elif wrote["second"] or tips[2] != tips[1]:
        # On the same prices both runs write the same numbers and git drops the second's commit: what it wrote is the
        # fault, whether or not it reached the branch (a night later its prices are not the first's).
        faults.append(f"the second run froze a frozen month again ({', '.join(wrote['second'])}"
                      + ("; pushed" if tips[2] != tips[1] else "; the same as the first's, so not pushed")
                      + f"; {work / 'second.log'})")
    return faults


def freeze_faults(sandbox: Path, cache: Path, url: str) -> int:
    sandbox = _require_sandbox(sandbox)
    if not _served(url):
        raise SystemExit(f"nothing serves {url}: run `python -m http.server` in {sandbox / 'serve'} first.")
    work = cache.resolve() / "freeze_faults"
    work.mkdir(parents=True, exist_ok=True)
    # As the workflow's job: read this checkout, not the published app pack.
    env = {**night_env(cache.resolve(), url), "APP_PACK_OFF": "1"}
    bad = 0
    for label, step in (("a benchmark behind the prices", lagging_benchmark), ("a queued freeze run", queued_freeze)):
        faults = step(sandbox, env, work)
        bad += bool(faults)
        print(f"  {label}: {'FAILED' if faults else 'ok'}" + "".join(f"\n    {f}" for f in faults), flush=True)
    return 1 if bad else 0


def month_end(month) -> dict[str, str]:
    """The days of `month`'s end by NSE's calendar in this checkout: the signal, the fill, the day whose index list the
    book is ranked on, the first session after, the first night the freeze can save the month (the workflow's own
    timer, UTC), and the next signal."""
    import yaml

    sys.path.insert(0, str(ROOT))
    from src.engine import rebalance_calendar as rc
    from src.loaders import nse_calendar

    month = pd.Period(month, "M")
    signal, fill = rc.next_rebalance(month.start_time)
    if signal.to_period("M") != month:
        raise SystemExit(f"{month} has no signal of its own: the next one is {signal:%Y-%m-%d}")
    after = rc._next_session(fill)
    timers = yaml.safe_load((ROOT / FREEZE_WORKFLOW).read_text(encoding="utf-8"))[True]["schedule"]   # `on:` reads as True
    minute, hour, days = timers[0]["cron"].split()[:3]
    first, last = map(int, days.split("-"))
    nights = [pd.Timestamp(year=after.year, month=after.month, day=d, hour=int(hour), minute=int(minute)) for d in range(first, last + 1)]
    lock = next((n for n in nights if n.date() >= after.date()), None)
    return {"signal": f"{signal:%Y-%m-%d}", "fill": f"{fill:%Y-%m-%d}", "list": f"{rc.member_day(signal):%Y-%m-%d}",
            "after": f"{after:%Y-%m-%d}", "freeze": f"{lock:%Y-%m-%d %H:%M:%S}" if lock is not None else "",
            "next": f"{rc.next_rebalance(after)[0]:%Y-%m-%d}", "covered": str(nse_calendar.covers(after.year)).lower()}


def dates(month) -> int:
    d = month_end(month)
    print(f"  {pd.Period(month, 'M')}: the signal {d['signal']}, its night `faketime \"{d['signal']} {LATE_CLOCK}\"`")
    print(f"  the purchase {d['fill']}, its night `faketime \"{d['fill']} {LATE_CLOCK}\"`; the book's index list is that of {d['list']}")
    print(f"  the first session after {d['after']}, its night `faketime \"{d['after']} {LATE_CLOCK}\"`")
    print(f"  the freeze `faketime \"{d['freeze']}\"` (UTC), the first night with {d['after']} on file" if d["freeze"] else
          f"  no freeze night of the workflow comes after {d['after']}: the month would wait for a start by hand")
    print(f"  the next signal {d['next']}" + ("" if d["covered"] == "true" else "; NSE's holidays for that year are not in the file yet"))
    return 0


# What each running system would trade, through the new pages' own loader, run inside a sandbox. Arguments: the JSON to
# write, the systems.
PLANS = (
    "import json, sys\n"
    "import pandas as pd\n"
    "from src.core import startup_metrics as metrics\n"
    "from src.engine.exit_watch import no_close, qualified_ranks\n"
    "from src.engine.rebalance_calendar import next_rebalance\n"
    "from src.loaders.price_loader import fetch_benchmark_history\n"
    "from src.newlook.lib import systems\n"
    "bench, out, said = fetch_benchmark_history(period='5y'), {}, {}\n"
    "metrics.note = lambda name, text: said.update({name: text})\n"
    "for system in sys.argv[2].split(','):\n"
    "    y = systems.load(system, bench)\n"
    "    check, fill = next_rebalance(y.as_of)\n"
    "    q = qualified_ranks(y.ranking, held=y.book['Symbol'].tolist(), rules=y.rules)\n"
    "    ranks = y.ranking.set_index(y.ranking['Symbol'].astype(str))['Rank']\n"
    "    out[system] = {'as_of': f'{y.as_of:%Y-%m-%d}', 'check': f'{check:%Y-%m-%d}', 'fill': f'{fill:%Y-%m-%d}',\n"
    "                   'ranking': said.get(f'newlook_list_{system}'), 'book': sorted(y.book['Symbol']),\n"
    "                   'book_fill': f\"{pd.Timestamp(y.record['live_meta']['fill_date']):%Y-%m-%d}\",\n"
    "                   'sells': sorted(y.plan.sells), 'buys': sorted(y.plan.buys), 'holds': sorted(y.plan.holds),\n"
    "                   'off_list': dict(y.plan.off_list or {}), 'no_close': sorted(y.ranking.loc[no_close(y.ranking), 'Symbol'].astype(str)),\n"
    "                   'places': {str(k): int(v) for k, v in q.items() if pd.notna(v)},\n"
    "                   'ranks': {k: float(v) for k, v in ranks.items() if pd.notna(v)}}\n"
    "    print(f\"{system}: at {out[system]['as_of']} for {out[system]['check']}: sells {len(y.plan.sells)}, buys {len(y.plan.buys)}; \"\n"
    "          f\"the stored ranking {out[system]['ranking']}\")\n"
    "json.dump(out, open(sys.argv[1], 'w'), indent=1)\n"
)


def running_systems() -> list[str]:
    """The live systems whose record still runs (Combined ended with December 2026)."""
    sys.path.insert(0, str(ROOT))
    from src.engine import systems
    from src.engine.extra_universe import SYSTEMS
    return [s for s in SYSTEMS if systems.last_month(s) is None]


def plans(sandbox: Path, cache: Path, url: str, out: Path, systems: list[str]) -> int:
    sandbox = _require_sandbox(sandbox)
    if not _served(url):
        raise SystemExit(f"nothing serves {url}/screener_prices.parquet; serve {sandbox / 'serve'} there first")
    cache.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([sys.executable, "-c", PLANS, str(out.resolve()), ",".join(systems)], cwd=sandbox,
                         env={**night_env(cache.resolve(), url), "APP_PACK_OFF": "1"}, capture_output=True, text=True)
    (cache / "plans.log").write_text(run.stdout + run.stderr, encoding="utf-8")
    for line in run.stdout.splitlines():
        if line.split(":")[0] in systems:          # the loaders' own log lines are in plans.log
            print("  " + line)
    if run.returncode:
        print(f"  plans FAILED (rc {run.returncode}; {cache / 'plans.log'})")
        return run.returncode
    got = json.loads(out.read_text(encoding="utf-8"))
    for system, p in got.items():
        print(f"  {system} sells {', '.join(p['sells']) or 'none'}\n  {system} buys {', '.join(p['buys']) or 'none'}")
        if p["no_close"]:
            print(f"  {system}: no close on {p['as_of']}: {', '.join(p['no_close'])}")
    return 0


def trade_faults(planned: dict, held: pd.DataFrame) -> list[str]:
    """Where the record's books (`books`' rows) did not trade each system's plan (`plans`' answer): the names, the day."""
    faults = []
    for system, p in planned.items():
        rows = held[held["system"] == system]
        if rows.empty:
            faults.append(f"{system}: no book")
            continue
        now, before = set(rows["Symbol"]), set(p["book"])
        for what, want, got in (("sold", p["sells"], before - now), ("bought", p["buys"], now - before)):
            if set(want) != got:
                faults.append(f"{system}: {what} {', '.join(sorted(got)) or 'none'}, planned {', '.join(sorted(want)) or 'none'}")
        fill = str(rows["fill_date"].iloc[0])[:10]
        if fill != p["fill"]:
            faults.append(f"{system}: filled on {fill}, planned for {p['fill']}")
    return faults


def traded(plans_json: Path, books_csv: Path) -> int:
    planned = json.loads(plans_json.read_text(encoding="utf-8"))
    faults = trade_faults(planned, pd.read_csv(books_csv, dtype={"system": str, "Symbol": str}))
    print("\n".join("  " + f for f in faults) or f"  every trade as planned: {', '.join(planned)}")
    return 1 if faults else 0


def freeze_runs(workflow: Path) -> list[list[str]]:
    """The arguments of every `update_track_record.py` call the freeze workflow makes, in its order, its loops
    (`for BOOK in a b; do`) written out."""
    import shlex

    import yaml

    runs = []
    for job in yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"].values():
        for step in job["steps"]:
            if "inputs." in str(step.get("if", "")):        # only when a person asks for it, never on a scheduled night
                continue
            name, values = "", [""]
            for line in str(step.get("run", "")).splitlines():
                loop = re.match(r"\s*for (\w+) in (.+?); do", line)
                if loop:
                    name, values = loop[1], loop[2].split()
                elif line.strip() == "done":
                    name, values = "", [""]
                call = re.search(r"python scripts/update_track_record\.py([^|&#{\\]*)", line)
                if call:
                    words = shlex.split(call[1])
                    runs += [[v if name and w in (f"${name}", f"${{{name}}}") else w for w in words] for v in values]
    return runs


def record_key(args: list[str]) -> str:
    """The record a freeze call writes, as freeze_bundle.system_key names it: "750", "nano", "shadow", "shadow_mid25"."""
    if "--shadow" in args:
        rest = args[args.index("--shadow") + 1:]
        return "shadow" + (f"_{rest[0]}" if rest and not rest[0].startswith("-") else "")
    return args[args.index("--system") + 1] if "--system" in args else "750"


def ledger_file(record: str) -> str:
    return "track_record.json" if record == "750" else f"track_record_{record}.json"


# Each bundle of one month in a folder replayed as the workflow's last step does (replay_frozen_month.check), and the books
# that replay forms: the month's and the next one's. Run inside a sandbox. Arguments: the JSON to write, the folder, the month.
REPLAY = (
    "import json, sys\n"
    "from pathlib import Path\n"
    "from scripts import replay_frozen_month as r\n"
    "from src.engine import freeze_bundle as fb\n"
    "out = {}\n"
    "for path in sorted(Path(sys.argv[2]).glob(f'freeze_*_{sys.argv[3]}.zip')):\n"
    "    data = path.read_bytes()\n"
    "    meta = fb.read(data)['meta']\n"
    "    ledger = r._ledger_path(meta['system'])\n"
    "    row = json.loads(ledger.read_text()) if ledger.exists() else None\n"
    "    out[meta['system']] = {'failures': r.check(data, ledger=row, books=fb.load_books()), 'books': fb.replay(fb.read(data))['books']}\n"
    "json.dump(out, open(sys.argv[1], 'w'), default=str)\n"
)


def silent_records(records: list[str], month: str) -> list[str]:
    """The ledgers that must gain nothing at `month`'s freeze: a record that ended before it, a practice book that begins
    after it."""
    sys.path.insert(0, str(ROOT))
    from src.engine import systems
    from src.engine.freeze_bundle import system_key
    from src.engine.track_record import SHADOWS

    begins = {system_key(b.ledger_path): b.inception for b in SHADOWS.values()}
    m = pd.Period(month, "M")
    return [ledger_file(r) for r in records
            if (r in begins and m < begins[r]) or (r not in begins and (m < systems.inception(r) or m > (systems.last_month(r) or m)))]


def freeze_faults_of(before: dict[str, bytes], after: dict[str, bytes], silent: list[str], month: str) -> list[str]:
    """What is wrong between two states of the ledgers: a running record that did not gain exactly `month`, one of `silent`
    that gained anything, a month or a stored book before it that moved."""
    faults = []
    for name in sorted(after):
        was, now = (json.loads(b) if b else {} for b in (before.get(name), after[name]))
        if name == "record_books.json":
            for record, months in now.items():
                old = was.get(record, {})
                new = sorted(set(months) - set(old))
                moved = sorted(m for m in old if months.get(m) != old[m])
                faults += [f"{record}: the stored book of {m} moved" for m in moved]
                faults += [f"{record}: stored books {', '.join(new)}, not {month}"] if new not in ([], [month]) else []
            continue
        old, new = was.get("months", {}), now.get("months", {})
        gained = sorted(set(new) - set(old))
        faults += [f"{name}: {m} moved" for m in sorted(old) if new.get(m) != old[m]]
        want = [] if name in silent else [month]
        if gained != want:
            faults.append(f"{name}: gained {', '.join(gained) or 'nothing'}, expected {', '.join(want) or 'nothing'}")
    return faults


def freeze_differences(first: dict, second: dict) -> list[str]:
    """How two kept results of `freeze` differ, record by record: the month's figures, its book and the next one's."""
    lines = []
    for record in sorted(set(first) | set(second)):
        a, b = first.get(record), second.get(record)
        if a is None or b is None:
            lines.append(f"{record}: only in the {'first' if b is None else 'second'}")
            continue
        for what in ("strategy", "benchmark", "alpha", "config", "overlay"):
            if a["row"].get(what) != b["row"].get(what):
                lines.append(f"{record}: {what} {a['row'].get(what)}, then {b['row'].get(what)}")
        for book in sorted(set(a["books"]) | set(b["books"])):
            one, two = a["books"].get(book, {}), b["books"].get(book, {})
            if set(one) != set(two):
                lines.append(f"{record}: the {book} book {', '.join(sorted(set(one) - set(two))) or 'nothing'} out, "
                             f"{', '.join(sorted(set(two) - set(one))) or 'nothing'} in")
            elif any(abs(one[s] - two[s]) > 1e-9 for s in one):
                lines.append(f"{record}: the {book} book's weights moved, the most {max(abs(one[s] - two[s]) for s in one) * 100:.6f} points")
    return lines


def freeze(sandbox: Path, cache: Path, url: str, archive: Path, month: str, twice: bool = False, trial: bool = False,
           out: Path | None = None, same_as: Path | None = None) -> int:
    sandbox = _require_sandbox(sandbox)
    if not _served(url):
        raise SystemExit(f"nothing serves {url}: run `python -m http.server` in {sandbox / 'serve'} first.")
    archive, work = archive.resolve(), cache.resolve() / "freeze"
    for folder in (archive, work):
        folder.mkdir(parents=True, exist_ok=True)
    env = {**night_env(cache.resolve(), url), "APP_PACK_OFF": "1"}
    # The workflow's "Extend NSE closes from R2": to the store's last session.
    closes, store = sandbox / "data" / "nse_prices" / "closes.parquet", sandbox / "serve" / "screener_prices.parquet"
    nse, last = pd.read_parquet(closes), pd.read_parquet(store).index.max()
    days, _ = sessions(nse.index.max(), last, sandbox / "data" / "reference" / "nse" / "holidays.csv")
    if days:
        extend_wide(nse, days, SIGMA).to_parquet(closes)
        print(f"  NSE's closes {nse.index.max():%Y-%m-%d} -> {last:%Y-%m-%d}, as the freeze job extends them")
    runs = {record_key(args): args for args in freeze_runs(sandbox / FREEZE_WORKFLOW)}
    silent = silent_records(list(runs), month)
    before, faults = _ledgers(sandbox), []

    def all_records(tag: str) -> None:
        for record, args in runs.items():
            run = subprocess.run([sys.executable, "scripts/update_track_record.py", *args, "--archive-dir", str(archive)],
                                 cwd=sandbox, env=env, capture_output=True, text=True)
            log = work / f"{tag}_{record}.log"
            log.write_text(run.stdout + run.stderr, encoding="utf-8")
            if run.returncode:
                why = [line for line in run.stdout.splitlines() if line.startswith("✗")]
                faults.append(f"{record}: refused (rc {run.returncode}; {why[-1] if why else log})")

    try:
        all_records("first")
        after = _ledgers(sandbox)
        faults += freeze_faults_of(before, after, silent, month)
        missing = [r for r in runs if ledger_file(r) not in silent and ledger_file(r) not in after]
        faults += [f"{r}: no ledger written" for r in missing]
        answer = work / "replay.json"
        run = subprocess.run([sys.executable, "-c", REPLAY, str(answer), str(archive), month], cwd=sandbox, env=env,
                             capture_output=True, text=True)
        (work / "replay.log").write_text(run.stdout + run.stderr, encoding="utf-8")
        replayed = json.loads(answer.read_text(encoding="utf-8")) if run.returncode == 0 else {}
        if run.returncode:
            faults.append(f"the bundles were not replayed ({work / 'replay.log'})")
        results = {}
        for record in runs:
            row = json.loads(after.get(ledger_file(record), b"{}") or b"{}").get("months", {}).get(month)
            if row is None or record not in replayed:
                continue
            faults += replayed[record]["failures"]
            books = {k: v for k, v in replayed[record]["books"].items() if k >= month}
            results[record] = {"row": row, "books": books}
            new = sorted(k for k in books if k > month)
            was, now = set(books.get(month, {})), set(books[new[-1]]) if new else set()
            print(f"  {record}: {month} {row['strategy']:+.2%}, index {row['benchmark']:+.2%}, {len(was)} names"
                  + (f"; {new[-1]}: {len(now)} names, sold {', '.join(sorted(was - now)) or 'none'}, bought "
                     f"{', '.join(sorted(now - was)) or 'none'}" if new else "; no next book"))
        if out:
            out.write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
        if same_as:
            moved = freeze_differences(json.loads(same_as.read_text(encoding="utf-8")), json.loads(json.dumps(results, default=str)))
            faults += moved
            print(f"  against {same_as.name}: " + ("the same months, books and next books" if not moved else f"{len(moved)} differences"))
        if twice:
            all_records("second")
            again = _ledgers(sandbox)
            wrote = sorted(n for n in again if again[n] != after.get(n))
            faults += [f"run again, the freeze wrote {n}" for n in wrote]
            print("  run again: " + ("nothing written" if not wrote else "WROTE " + ", ".join(wrote)))
    finally:
        if trial:
            for name in _ledgers(sandbox):
                if name not in before:
                    (sandbox / "data" / name).unlink()
            for name, content in before.items():
                (sandbox / "data" / name).write_bytes(content)
            print("  --trial: the ledgers are as they were")
    print("  freeze: " + ("FAILED\n    " + "\n    ".join(faults) if faults else f"ok, {len(runs)} records run, each bundle replayed"))
    return 1 if faults else 0


# `late-list` (S330): the steps of `night_steps` that make the 750's list, ranking and timeline, and when the daily sync
# reaches them (UTC; 22:35 IST). On an evening between, only the list is read.
LATE_FULL = ("membership history", "precompute 750", "750 timeline", "the two Total Market timelines agree",
             "former-member prices")
LATE_LIST_ONLY = ("membership history", "750 timeline", "the two Total Market timelines agree")
LATE_CLOCK = "17:05:00"
LATE_NOTICE = "rehearsal_late_list.pdf"


def swap_row(text: str, out: str, row: str) -> str:
    """An NSE list file's `text` with the line of `out` taken out and `row`, a line of another list, added at its end."""
    lines = text.splitlines()
    at = [c.strip() for c in lines[0].split(",")].index("Symbol")
    kept = [line for line in lines if line.split(",")[at].strip() != out]
    if len(kept) != len(lines) - 1:
        raise SystemExit(f"{out} has {len(lines) - len(kept)} rows in a list it should have one in")
    return "\r\n".join([*kept, row]) + "\r\n"


def strongest_outside(close: pd.DataFrame, names: set[str]) -> str:
    """The name of `names` with a full year of closes that rose most over the last six months (126 sessions): a stock
    the 750 would rank high, so that its joining matters to the book."""
    have = close[[c for c in close.columns if c in names]]
    have = have.loc[:, have.tail(252).notna().all()]
    return str((have.iloc[-1] / have.iloc[-127]).idxmax())


def late_list(sandbox: Path, cache: Path, url: str, signal: str, effective: str | None = None,
              sigma: float = SIGMA) -> int:
    """NSE changes the Total Market's file after the signal night's run, or before it: see the top of this file."""
    import contextlib
    import io

    sandbox = _require_sandbox(sandbox)
    if not _served(url):
        raise SystemExit(f"nothing serves {url}: run `python -m http.server` in {sandbox / 'serve'} first.")
    if shutil.which("faketime") is None:
        raise SystemExit("late-list runs its nights under `faketime`; it is not on PATH")
    sys.path.insert(0, str(ROOT))
    from scripts.update_membership_history import INDEX_KEYS, RECORDED
    from src.engine import index_notices, index_rules, rebalance_calendar
    from src.loaders import nse_calendar
    from src.loaders import price_source

    night_ = pd.Timestamp(signal)
    book_day = rebalance_calendar.member_day(night_)
    ahead = [pd.Timestamp(d) for d in nse_calendar.sessions(night_, book_day + pd.Timedelta(days=10))]
    day = pd.Timestamp(effective) if effective else ahead[1]
    last = next(d for d in ahead if d >= book_day)
    if not ahead[1] <= day <= pd.Timestamp(index_notices.horizon(night_)):
        raise SystemExit(f"--effective must be from {ahead[1]:%Y-%m-%d} to {index_notices.horizon(night_)}, the days whose "
                         "change can reach this book")
    eve = max(d for d in ahead if d < day)
    evenings = [d for d in ahead if d <= max(last, day)]
    long_dir = sandbox / "serve"
    if not (long_dir / LONG_FILES[0]).exists():
        raise SystemExit("the record reads NSE's long file: run `prepare` with --long")

    work = cache.resolve() / "late_list"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    for folder in ("data", "serve"):
        shutil.copytree(sandbox / folder, work / "start" / folder)
    files = {INDEX_KEYS[name]: Path(os.path.relpath(path_, ROOT)) for name, path_ in RECORDED.items()}
    served = {k: (sandbox / rel).read_bytes().decode("utf-8-sig") for k, rel in files.items()}
    lists = {k: set(pd.read_csv(io.StringIO(text))["Symbol"].astype(str).str.strip()) for k, text in served.items()}
    ledger = Path("data/reference/nse") / index_notices.TOTAL_MARKET_LEDGER.name
    steps = {label: args for label, args in night_steps(False)}
    bad: list[str] = []

    def run(name: str, label: str, args: list[str], when: pd.Timestamp) -> None:
        env = {**night_env(work / name / "cache", url), "APP_PACK_OFF": "1", "INDICES_LOCAL_MAX_AGE_S": "100000000"}
        out = subprocess.run(["faketime", f"{when:%Y-%m-%d} {LATE_CLOCK}", sys.executable, *args], cwd=sandbox, env=env,
                             capture_output=True, text=True)
        log = work / name / f"{when:%Y-%m-%d}_{label.split(',')[0].replace(' ', '_')}.log"
        log.write_text(out.stdout + out.stderr, encoding="utf-8")
        if out.returncode or "precompute skipped" in out.stdout:
            bad.append(f"{name}, {when:%d %b}: {label} failed (rc {out.returncode}; {log})")

    def start(name: str) -> None:
        for folder in ("data", "serve"):
            # Written over, not removed: serve/ is the running file server's folder.
            shutil.copytree(work / "start" / folder, sandbox / folder, dirs_exist_ok=True)
        (work / name / "cache").mkdir(parents=True)

    def evening(name: str, when: pd.Timestamp, labels: tuple[str, ...]) -> None:
        for label in labels:
            run(name, label, steps[label], when)
        for table in sorted((work / name / "cache").glob("rankings*.parquet")):
            shutil.copy2(table, sandbox / "serve" / table.name)

    def plan_of(name: str) -> dict:
        run(name, "plan", ["-c", PLAN, str(work / name / "plan.json")], night_)
        got = work / name / "plan.json"
        return json.loads(got.read_text(encoding="utf-8")) if got.exists() else {}

    # The swap: a name the plan keeps goes, a strong one of the Nifty 1000 comes.
    start("as served")
    evening("as served", night_, LATE_FULL)
    plan = plan_of("as served")
    if bad:
        print("\n".join("  " + b for b in bad))
        return 1
    kept = [s for s in plan["book"] if s not in plan["sells"] and s in lists[index_notices.TOTAL_MARKET]]
    out = min(kept, key=lambda s: plan["ranks"].get(s, 1e9))
    close = price_source.from_screener(pd.read_parquet(sandbox / "serve" / "screener_prices.parquet")).close
    into = strongest_outside(close, lists["nifty_1000"] - lists[index_notices.TOTAL_MARKET])
    row = next(line for line in served["nifty_1000"].splitlines() if line.split(",")[2].strip() == into)
    moves = [k for k in index_rules.SIZES if k != "nifty_1000" and out in lists[k]]
    changed = {**served, **{k: swap_row(served[k], out, row) for k in moves}}
    box = {"included": [into], "excluded": [out]}
    notice = {"issued": f"{night_ - pd.Timedelta(days=14):%Y-%m-%d}", "notice": LATE_NOTICE, "title": "made up by late-list",
              "effective": f"{day:%Y-%m-%d}", "mentions": True, "kind": "table", **box,
              "parts": {k: box for k in moves if k != index_notices.TOTAL_MARKET}}
    print(f"  signal {night_:%d %b %Y}, fill {ahead[1]:%d %b}, the book's list of {book_day:%d %b}; the made-up notice: {out} out, "
          f"{into} in from {day:%d %b}, in {', '.join(moves)}")
    print(f"  without it the plan sells {', '.join(plan['sells']) or 'none'}, buys {', '.join(plan['buys']) or 'none'}")

    def case(name: str, known: bool, late: bool) -> dict:
        start(name)
        path_ = sandbox / ledger
        if known:
            held = json.loads(path_.read_text(encoding="utf-8")) if path_.exists() else {"notices": []}
            path_.write_text(json.dumps({**held, "notices": [*held["notices"], notice]}, indent=1) + "\n", encoding="utf-8")
        else:
            path_.unlink(missing_ok=True)
        got: dict = {}
        for when in evenings:
            if when == evenings[-1]:
                with contextlib.redirect_stdout(io.StringIO()):
                    prepare(sandbox, sandbox / "serve" / "screener_prices.parquet", sandbox / "data" / "nse_prices" / "closes.parquet",
                            f"{when:%Y-%m-%d}", sigma, long_dir)
            tonight = changed if when > eve or (when == eve and not late) else served
            for k, rel in files.items():
                (sandbox / rel).write_bytes(tonight[k].encode("utf-8"))
            evening(name, when, LATE_FULL if when in (night_, evenings[-1]) else LATE_LIST_ONLY)
            if when == night_:
                got["plan"] = plan_of(name)
                got["list"] = (sandbox / files[index_notices.TOTAL_MARKET]).read_text(encoding="utf-8")
        run(name, "book", ["-c", BOOKS, str(work / name / "book.csv"), "750"], evenings[-1])
        if (work / name / "book.csv").exists():
            book = pd.read_csv(work / name / "book.csv", dtype={"Symbol": str})
            got["book"] = book.drop(columns="system").to_csv(index=False)
            got["fill"] = str(book["fill_date"].iloc[0])[:10]
            before, now = set(got["plan"].get("book", [])), set(book["Symbol"])
            got["sold"], got["bought"] = sorted(before - now), sorted(now - before)
        record = json.loads((sandbox / "data" / "membership_history.json").read_text(encoding="utf-8"))
        got["timeline"] = [record["indices"][index_notices.TOTAL_MARKET]["changes"][-3:], record.get("changes", [])[-3:]]
        logs = "".join(f.read_text(encoding="utf-8") for f in sorted((work / name).glob("*membership_history.log")))
        got["said"] = [line for line in logs.splitlines() if line.startswith(f"::warning::{index_notices.TOTAL_MARKET}")]
        return got

    def words(names: list[str]) -> str:
        return ", ".join(names) or "none"

    results = {}
    for name, known, late in (("notice, file changed before our run", True, False), ("notice, file changed after our run", True, True),
                              ("no notice, file changed before our run", False, False),
                              ("no notice, file changed after our run", False, True)):
        r = results[name] = case(name, known, late)
        if "sold" not in r or not r["plan"]:
            continue
        r["same"] = (r["plan"]["sells"], r["plan"]["buys"]) == (r["sold"], r["bought"])
        print(f"  {name}: the plan sells {words(r['plan']['sells'])}, buys {words(r['plan']['buys'])}; the record (fill {r['fill']}) "
              f"sold {words(r['sold'])}, bought {words(r['bought'])}: {'the same' if r['same'] else 'NOT THE SAME'}", flush=True)
        for line in r["said"]:
            print(f"    {line}")
    start("end")
    if not bad:
        (first, second), (third, fourth) = list(results.values())[:2], list(results.values())[2:]
        bad += [f"with the notice, {what} depends on when NSE changed its file" for what in
                ("plan", "list", "book", "timeline", "sold", "bought") if first[what] != second[what]]
        bad += [f"{name}: the record did not trade the plan" for name, r in results.items() if "no notice" not in name and not r["same"]]
        bad += [f"{name}: the book filled on {r['fill']}, not {ahead[1]:%Y-%m-%d}" for name, r in results.items()
                if r["fill"] != f"{ahead[1]:%Y-%m-%d}"]
        if out not in first["sold"]:
            bad.append(f"{out} left the list and was not sold")
        if third["same"] and fourth["same"]:
            bad.append("without the notice the record traded the plan both times: this swap proves nothing")
    print("  late list: " + ("FAILED\n    " + "\n    ".join(bad) if bad else "ok"))
    return 1 if bad else 0


def moved(line: str) -> str:
    """`line` with its year (the first 20xx in it) moved to OFF_YEAR: S211's rule starts at the 30 Dec 2026 signal."""
    return re.sub(r"\b20\d\d\b", OFF_YEAR, line, count=1)


def constant(line: str) -> str:
    """The name a CHANGES line sets: `NAME = ...`, or a config key `"key": ...`."""
    return line.split(" = ")[0].strip() if " = " in line else line.split(":")[0].strip().strip('"')


def switch_off(text: str, line: str) -> str:
    """`text` with `line`'s year moved to OFF_YEAR. Stops unless `line` occurs exactly once, so a change whose line
    has moved or been copied is not silently left on."""
    n = text.count(line)
    if n != 1:
        raise SystemExit(f"expected one {line!r}, found {n}: the change's line has moved; update CHANGES")
    return text.replace(line, moved(line))


def readers(root: Path, name: str, defined_in: str) -> list[str]:
    """The Python files under src/ and scripts/ that use `name`: any that names it, and the file defining it when
    it names it again past the definition (book_accounting reads its tolerance's month in the same module)."""
    out = []
    for folder in ("src", "scripts"):
        for f in sorted((root / folder).rglob("*.py")):
            rel = f.relative_to(root).as_posix()
            if f.name == Path(__file__).name:  # this script names every change's constant in CHANGES
                continue
            n = f.read_text(encoding="utf-8", errors="replace").count(name)
            if n > (1 if rel == defined_in else 0):
                out.append(rel)
    return out


def carry_code(sandbox: Path, dest: Path) -> list[str]:
    """Copy into `dest` the code the sandbox holds that its commit does not: files changed or added since HEAD,
    and files deleted since HEAD removed. data/ and serve/ are copied whole by `off`, and the marker is the
    copy's own. Without this, an off copy is made from the commit alone and silently runs without the fixes a
    rehearsal is trying (15 Dec: the pins' rename fix was missing from every off copy)."""
    def git(*args: str) -> list[str]:
        out = subprocess.run(["git", *args], cwd=sandbox, capture_output=True, text=True, check=True).stdout
        return [p for p in out.split("\0") if p]

    def code(rel: str) -> bool:
        return rel != MARKER and not rel.startswith(("data/", "serve/"))

    deleted = [p for p in git("diff", "--name-only", "-z", "--diff-filter=D", "HEAD") if code(p)]
    changed = [p for p in git("diff", "--name-only", "-z", "--diff-filter=d", "HEAD") if code(p)]
    changed += [p for p in git("ls-files", "--others", "--exclude-standard", "-z") if code(p)]
    for rel in changed:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sandbox / rel, dest / rel)
    for rel in deleted:
        (dest / rel).unlink(missing_ok=True)
    return sorted(changed) + [f"{rel} (deleted)" for rel in sorted(deleted)]


def off(sandbox: Path, change: str, dest: Path) -> int:
    sandbox = _require_sandbox(sandbox)
    rel, line = CHANGES[change]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=sandbox, capture_output=True, text=True,
                          check=True).stdout.strip()
    init(dest, head)
    dest = dest.resolve()
    carried = carry_code(sandbox, dest)
    if carried:
        print(f"  carried {len(carried)} code file(s) the sandbox changed since {head[:7]}: {', '.join(carried)}")
    for folder in ("data", "serve"):
        if (sandbox / folder).exists():
            shutil.copytree(sandbox / folder, dest / folder, dirs_exist_ok=True)
    p = dest / rel
    p.write_text(switch_off(p.read_text(encoding="utf-8"), line), encoding="utf-8")
    rebuilt = REBUILT_BY_NIGHT.get(change, ())
    if rebuilt:
        subprocess.run(["git", "checkout", "HEAD", "--", *rebuilt], cwd=dest, check=True)
    with (dest / MARKER).open("a", encoding="utf-8") as fh:
        fh.write(f"off: {change}, {rel}: {line} moved to {OFF_YEAR}; data/ and serve/ copied from {sandbox}"
                 + (f"; code carried: {', '.join(carried)}" if carried else "")
                 + (f"; {', '.join(rebuilt)} as committed" if rebuilt else "") + "\n")
    used = readers(dest, constant(line), rel)
    print(f"  {change} off in {dest}: {rel}: {moved(line)}")
    print(f"  used in {len(used)} file(s){': ' + ', '.join(used) if used else ''}"
          + ("" if used else "; nothing uses it, so this off run cannot differ yet"))
    if rebuilt:
        print(f"  {', '.join(rebuilt)} put back as committed: run `night` on {dest} (same fake time) before `books`, "
              "so they are rebuilt by the off rule")
    return 0


def _served(url: str) -> bool:
    """Is the sandbox's store at `url`? The 750's record reads it there as well as from the file (its price
    basis), so a book read with the file server down could take another path than the app's."""
    import urllib.request
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{url.rstrip('/')}/screener_prices.parquet",
                                                           method="HEAD"), timeout=5) as r:
            return r.status == 200
    except OSError:
        return False


def books(sandbox: Path, cache: Path, url: str, out: Path, systems: list[str]) -> int:
    sandbox = _require_sandbox(sandbox)
    if not _served(url):
        raise SystemExit(f"nothing serves {url}/screener_prices.parquet; serve {sandbox / 'serve'} there first")
    cache.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([sys.executable, "-c", BOOKS, str(out.resolve()), ",".join(systems)], cwd=sandbox,
                         env=night_env(cache.resolve(), url), capture_output=True, text=True)
    log = cache / "books.log"
    log.write_text(run.stdout + run.stderr, encoding="utf-8")
    for line in run.stdout.splitlines():
        print("  " + line)
    print(f"  books -> {out} ({'ok' if run.returncode == 0 else 'FAILED'}, rc {run.returncode}; {log})")
    return run.returncode


def book_diff(on: pd.DataFrame, off_: pd.DataFrame) -> list[str]:
    """Per system: the fill dates, the names only one book holds, and the names both hold at another weight
    (0.01 point) or, when both fill on the same date, another share count.

    The weight is the one struck at the fill, and a kept name's struck weight is its weight drifted to that fill
    (backtester's live book). So when the two books fill on different dates every kept name differs by the drift
    between them; then only the count and the largest gap are given, not each name."""
    lines = []
    for system in [s for s in SYSTEM_KEYS if s in set(on["system"]) | set(off_["system"])]:
        a = on[on["system"] == system].set_index("Symbol")
        b = off_[off_["system"] == system].set_index("Symbol")
        fill_a = a["fill_date"].iloc[0] if len(a) else None
        fill_b = b["fill_date"].iloc[0] if len(b) else None
        only_a, only_b = sorted(set(a.index) - set(b.index)), sorted(set(b.index) - set(a.index))
        both = sorted(set(a.index) & set(b.index))
        same_fill = fill_a == fill_b
        moved = [s for s in both
                 if abs(float(a.at[s, "Weight %"]) - float(b.at[s, "Weight %"])) >= 0.01
                 or (same_fill and a.at[s, "Shares"] != b.at[s, "Shares"])]
        lines.append(f"{system}: on {len(a)} names, fill {fill_a}; off {len(b)} names, fill {fill_b}")
        lines.append(f"  only on ({len(only_a)}): {', '.join(only_a) or 'none'}")
        lines.append(f"  only off ({len(only_b)}): {', '.join(only_b) or 'none'}")
        if not same_fill:
            gap = max((abs(float(a.at[s, "Weight %"]) - float(b.at[s, "Weight %"])) for s in both), default=0.0)
            lines.append(f"  held by both at another weight: {len(moved)} of {len(both)}, the largest gap "
                         f"{gap:.2f} points (a kept name's weight drifts with its price between the two fills; "
                         "shares are not compared)")
            continue
        lines.append(f"  held by both at another weight or share count: {len(moved)}")
        for s in moved:
            lines.append(f"    {s}: weight {float(a.at[s, 'Weight %']):.2f}% on, {float(b.at[s, 'Weight %']):.2f}% off"
                         f"; shares {a.at[s, 'Shares']} on, {b.at[s, 'Shares']} off")
    return lines


def diff(on_csv: Path, off_csv: Path) -> int:
    read = {"dtype": {"system": str, "Symbol": str}}
    for line in book_diff(pd.read_csv(on_csv, **read), pd.read_csv(off_csv, **read)):
        print(line)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dates")
    d.add_argument("--month", required=True, help="the month whose end is rehearsed, e.g. 2027-01")
    a = sub.add_parser("init")
    a.add_argument("--sandbox", type=Path, required=True)
    a.add_argument("--ref", default="HEAD")
    p = sub.add_parser("prepare")
    p.add_argument("--sandbox", type=Path, required=True)
    p.add_argument("--store", type=Path, required=True, help="screener_prices.parquet (the release asset)")
    p.add_argument("--closes", type=Path, required=True, help="nse_closes.parquet (the release asset)")
    p.add_argument("--through", required=True, help="the last session to add, e.g. 2026-12-30")
    p.add_argument("--sigma", type=float, default=SIGMA, help="the made-up daily price step (0: flat)")
    p.add_argument("--long", type=Path, help="a folder with the release's " + ", ".join(LONG_FILES))
    p.add_argument("--closes-through", help="leave NSE's closes at this session, where the month before's freeze left them")
    n = sub.add_parser("night")
    n.add_argument("--sandbox", type=Path, required=True)
    n.add_argument("--cache", type=Path, required=True, help="the sandbox's UMIYA_DATA_DIR")
    n.add_argument("--url", required=True, help="where DIR/serve is served, e.g. http://127.0.0.1:8765")
    n.add_argument("--momentum", action="store_true", help="also momentum's record (days 2-6 of a month)")
    n.add_argument("--skip", action="append", default=[], metavar="STEP", help="leave out this step (its label, e.g. 'backtest reference')")
    s = sub.add_parser("status")
    s.add_argument("--sandbox", type=Path, required=True)
    s.add_argument("--session", required=True, help="the prices' date, e.g. 2026-12-30")
    f = sub.add_parser("freeze-faults")
    f.add_argument("--sandbox", type=Path, required=True)
    f.add_argument("--cache", type=Path, required=True, help="the sandbox's UMIYA_DATA_DIR")
    f.add_argument("--url", required=True, help="where DIR/serve is served")
    pl = sub.add_parser("plans")
    tr = sub.add_parser("traded")
    fr = sub.add_parser("freeze")
    for q in (pl, fr):
        q.add_argument("--sandbox", type=Path, required=True)
        q.add_argument("--cache", type=Path, required=True, help="the sandbox's UMIYA_DATA_DIR")
        q.add_argument("--url", required=True, help="where DIR/serve is served")
    pl.add_argument("--out", type=Path, required=True, help="the JSON to write")
    pl.add_argument("--systems", default="", help="default: every system whose record runs")
    tr.add_argument("--plans", type=Path, required=True, help="what `plans` wrote on the signal night")
    tr.add_argument("--books", type=Path, required=True, help="what `books` wrote after the purchase")
    fr.add_argument("--archive", type=Path, required=True, help="the folder for the bundles, in place of R2")
    fr.add_argument("--month", required=True, help="the month to save, e.g. 2027-01")
    fr.add_argument("--twice", action="store_true", help="run it again on the ledgers just written: nothing may change")
    fr.add_argument("--trial", action="store_true", help="put the ledgers back at the end")
    fr.add_argument("--out", type=Path, help="keep each record's month and books in this JSON")
    fr.add_argument("--same-as", type=Path, help="a kept JSON this freeze must agree with")
    la = sub.add_parser("late-list")
    la.add_argument("--sandbox", type=Path, required=True, help="prepared --through the signal")
    la.add_argument("--cache", type=Path, required=True, help="a folder for its logs and tables")
    la.add_argument("--url", required=True, help="where DIR/serve is served")
    la.add_argument("--signal", required=True, help="the signal session, e.g. 2027-01-28")
    la.add_argument("--effective", help="the made-up notice's day; default the fill's session")
    la.add_argument("--sigma", type=float, default=SIGMA, help="as `prepare` was given")
    b = sub.add_parser("books")
    b.add_argument("--sandbox", type=Path, required=True)
    b.add_argument("--cache", type=Path, required=True, help="the sandbox's UMIYA_DATA_DIR")
    b.add_argument("--url", required=True, help="where DIR/serve is served")
    b.add_argument("--out", type=Path, required=True, help="the CSV to write")
    b.add_argument("--system", action="append", choices=SYSTEM_KEYS, help="one system (repeat); default all four")
    o = sub.add_parser("off")
    o.add_argument("--sandbox", type=Path, required=True, help="the 'all on' sandbox, prepared")
    o.add_argument("--change", required=True, choices=sorted(CHANGES))
    o.add_argument("--dest", type=Path, required=True, help="a new folder for the copy")
    d = sub.add_parser("diff")
    d.add_argument("--on", type=Path, required=True)
    d.add_argument("--off", type=Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "dates":
        return dates(args.month)
    if args.cmd == "plans":
        return plans(args.sandbox, args.cache, args.url, args.out, [s for s in args.systems.split(",") if s] or running_systems())
    if args.cmd == "traded":
        return traded(args.plans, args.books)
    if args.cmd == "freeze":
        return freeze(args.sandbox, args.cache, args.url, args.archive, args.month, args.twice, args.trial, args.out, args.same_as)
    if args.cmd == "freeze-faults":
        return freeze_faults(args.sandbox, args.cache, args.url)
    if args.cmd == "late-list":
        return late_list(args.sandbox, args.cache, args.url, args.signal, args.effective, args.sigma)
    if args.cmd == "books":
        return books(args.sandbox, args.cache, args.url, args.out, args.system or list(SYSTEM_KEYS))
    if args.cmd == "off":
        return off(args.sandbox, args.change, args.dest)
    if args.cmd == "diff":
        return diff(args.on, args.off)
    if args.cmd == "init":
        return init(args.sandbox, args.ref)
    if args.cmd == "night":
        return night(args.sandbox, args.cache, args.url, args.momentum, tuple(args.skip))
    if args.cmd == "status":
        return status(args.sandbox, args.session)
    return prepare(args.sandbox, args.store, args.closes, args.through, args.sigma, args.long, args.closes_through)


if __name__ == "__main__":
    sys.exit(main())
