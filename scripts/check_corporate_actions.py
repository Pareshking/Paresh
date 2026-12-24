#!/usr/bin/env python3
"""Guard: flag corporate actions sitting in the price history as price moves.

A stock split, bonus issue or demerger can appear in an adjusted price series as
a single session of -50% or -79%. NSE's circuit limits make a move that size
impossible as an actual price move, so anything past the threshold is an action,
not a return -- and a momentum backtest reading it as a return records a
catastrophic loss that never happened.

Findings are appended to data/corporate_actions_log.json, which is append-only:
once a session is flagged it stays on the record with the date it was first
seen. That log is also the beginning of the corporate-actions history a proper
raw-price store would need.

    python scripts/check_corporate_actions.py            # report and log
    python scripts/check_corporate_actions.py --dry-run
    python scripts/check_corporate_actions.py --fail-on-new   # exit 1 on a new find

It scans the Screener store (the ranking's own prices; no Yahoo since
2026-10-02). Screener re-adjusts its
history after an event, but only some days later -- the lag is not fixed. Until
then the event is a step in that series too, and it is logged here so
adjust_ohlc neutralises it before ranking; once Screener restates, the step is
gone and the adjustment switches itself off. Only the daily part is scanned:
the older history is weekly, and five sessions can legitimately move 35%.

Every run, whatever the scan found or could not do, then audits the log as it
stands (log_problems): each event it applies has a usable ratio and date, and
the owner's real-price-move verdicts are still there. A problem is a
`::warning::` on the run, which the green-run scan puts on an issue.

    python scripts/check_corporate_actions.py --audit-only   # the audit alone; exit 1 on a problem

A pull request that edits the log runs the audit alone and fails on a problem
(corporate_actions_log_check.yml, S293 (g), S289 item 61), so a hand edit is
caught before it is merged, not on the night after.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# The log's dates are India's (S264 C10-041): the nightly run is on UTC, a day behind IST after 18:30 UTC.
from src.core.market_time import ist_today  # noqa: E402
from src.engine.corporate_actions import IMPLAUSIBLE_MOVE, detect, summarise  # noqa: E402

LOG_PATH = Path("data/corporate_actions_log.json")


NSE_ACTIONS = Path(__file__).resolve().parents[1] / "data" / "nse_prices" / "actions.parquet"
# NSE's announced actions, 45 days back and 21 ahead, refreshed every morning (sync_nse_reference.py).
NSE_RECENT = Path(__file__).resolve().parents[1] / "data" / "reference" / "nse" / "corporate_actions_recent.json"


def announced_actions(path: Path = NSE_RECENT) -> pd.DataFrame | None:
    """NSE's announced actions (corporate_actions_recent.json) in actions.parquet's columns, or None.

    The committed actions.parquet follows the two-year file and can end days before tonight's
    ex-dates (11 Dec when BOSCHLTD went ex on 23 Dec, S310 L10); this list is current to the morning.
    """
    from src.loaders.nse_bundle import classify_purpose

    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"::warning::no NSE announced-action list at {path} ({type(exc).__name__}): "
              "a split or bonus announced since the action file's last day is matched by ratio alone")
        return None
    out = []
    for r in rows if isinstance(rows, list) else []:
        info = classify_purpose(str(r.get("subject", "")))
        out.append({"symbol": str(r.get("symbol", "")).strip().upper(), "series": r.get("series"),
                    "kind": info["kind"], "ex_date": pd.to_datetime(r.get("exDate"), format="%d-%b-%Y", errors="coerce"),
                    "purpose": str(r.get("subject", "")), "price_factor": info["price_factor"]})
    return pd.DataFrame(out, columns=["symbol", "series", "kind", "ex_date", "purpose", "price_factor"])


def nse_actions(path: Path = NSE_ACTIONS, recent: Path = NSE_RECENT) -> pd.DataFrame | None:
    """NSE's split/bonus/consolidation/demerger/rights rows, or None (then a step across a hole is not seen).

    The action file and the announced list together: one action in both counts once where it is read
    (corporate_actions._announced, _hole_steps)."""
    frames = []
    try:
        frames.append(pd.read_parquet(path))
    except (OSError, ValueError) as exc:
        print(f"::warning::no NSE action file at {path} ({type(exc).__name__}): "
              "a split on the first print after a missing session will not be flagged")
    announced = announced_actions(recent)
    if announced is not None and len(announced):
        frames.append(announced)
    return pd.concat(frames, ignore_index=True) if frames else None


def _load(path: Path) -> dict:
    if not path.exists():
        return {"schema_version": 1, "threshold": IMPLAUSIBLE_MOVE, "events": {}}
    with path.open(encoding="utf-8") as fh:
        log = json.load(fh)
    if "events" not in log:
        raise ValueError(f"{path} is not a corporate-actions log")
    return log


def daily_start(index: pd.Index) -> pd.Timestamp | None:
    """First date of the unbroken daily tail (no gap over 5 days), or None."""
    dates = pd.DatetimeIndex(index).normalize().unique().sort_values()
    if len(dates) < 2:
        return None
    gaps = pd.Series(dates[1:] - dates[:-1]).dt.days.to_numpy()
    start = len(dates) - 1
    while start > 0 and gaps[start - 1] <= 5:
        start -= 1
    return dates[start]


def _closes(source: str) -> tuple[pd.DataFrame, pd.Timestamp | None, str]:
    """(closes to scan, first date to scan from, where they came from).

    The local path FIRST, then the published store. The local path alone is
    what this did until 11 Nov 2026, and on a runner it is never there:
    `screener_loader.load_store` reads a file and nothing writes
    `data_cache/screener_prices.parquet` in CI -- `price_source.fetch_screener_store`
    streams the release asset to a temp file, reads it and deletes it. So every
    nightly run printed "no screener closes to check" and exited 1 in under a
    second, and the step's `|| echo ::warning::` turned that into a warning
    whose wording ("new find or failure") reads like a find. Seven consecutive
    green runs carried it before anybody opened the step log. The check now
    fetches the same store production ranks from when the file is absent, and
    says which it used, so a run that did not scan cannot look like one that
    did.
    """
    if source == "screener":
        from src.core.config import SCREENER_PRICES_FILE
        from src.loaders import screener_loader

        store = screener_loader.load_store(SCREENER_PRICES_FILE)
        where = f"local {SCREENER_PRICES_FILE}"
        if store is None or store.empty:
            from src.loaders.price_source import fetch_screener_store

            store = fetch_screener_store()
            where = "published store (the local file was not there)"
        if store is None or store.empty:
            return pd.DataFrame(), None, "neither the local file nor the published store"
        closes = screener_loader.closes(store)
        start = daily_start(closes.index) if not closes.empty else None
        return closes, start, where
    return pd.DataFrame(), None, "an unknown source"


def confirm_restated(events: dict, closes: pd.DataFrame, since: pd.Timestamp | None,
                     fo_symbols: set[str] | None = None) -> list[str]:
    """Mark F&O moves as corporate actions once Screener has restated them.

    An F&O move that matches no split/bonus ratio is treated as real until
    confirmed (corporate_actions.needs_confirmation). Screener restates a
    demerger's history within days and never restates a crash, so a step that
    is no longer in the Screener series is the confirmation. Only the DAILY
    part counts: across weekly points a crash and its rebound (YESBANK, March
    2020) would look like no step at all. Returns the keys confirmed.
    """
    from src.engine.corporate_actions import (
        CORPORATE_ACTION,
        _step_is_still_present,
        load_fo_symbols,
        needs_confirmation,
    )

    fo = load_fo_symbols() if fo_symbols is None else fo_symbols
    confirmed = []
    for key, event in events.items():
        if event.get("verdict") or not needs_confirmation(event, fo):
            continue
        symbol = event.get("symbol")
        if since is None or symbol not in closes.columns:
            continue
        when = pd.Timestamp(event["date"])
        series = closes[symbol].dropna()
        if when <= since or series.loc[series.index < when].empty \
                or series.loc[series.index >= when].empty:
            continue
        if _step_is_still_present(series, when, float(event["ratio"])):
            continue
        event["verdict"] = CORPORATE_ACTION
        event["verdict_note"] = (f"Screener restated the history (checked "
                                 f"{ist_today().isoformat()}): a corporate action.")
        confirmed.append(key)
    return confirmed


def reclassify(event: dict, row: pd.Series) -> bool:
    """Make a logged step a split/bonus once NSE's announced actions explain it (S310 L10); True if changed.

    A step logged before tonight's announced list reached the check (or before the check read it)
    stays "unclassified", and an F&O stock's is then not neutralised until Screener restates. Only
    an event with no verdict is changed: a person's or the restatement check's word stands.
    """
    if (event.get("verdict") or event.get("kind") == "split/bonus" or row["Kind"] != "split/bonus"
            or not str(row["Looks Like"]).startswith("NSE ")):
        return False
    was = f"{event.get('kind')} ({event.get('looks_like')}, ratio {event.get('ratio')})"
    event.update({"kind": row["Kind"], "looks_like": row["Looks Like"], "ratio": round(float(row["Ratio"]), 6),
                  "reclassified": f"{ist_today().isoformat()}: NSE's announced actions explain the step; was {was}"})
    if pd.notna(row.get("Observed Ratio")):
        event["observed_ratio"] = round(float(row["Observed Ratio"]), 6)
    return True


# The sessions the owner confirmed as real price moves (verdict price_move): they stay on the log so the
# detector never flags them again, and none may be neutralised (POLICYBZR fell 36% on a government
# announcement; corporate_actions.load_events). All seven of the log's; four were left out until S311 (audit U05b-05).
OWNER_PRICE_MOVES = frozenset({
    ("POLICYBZR", "2026-09-24"), ("PATANJALI", "2020-01-27"), ("IDEA", "2020-03-18"), ("EMBDL", "2017-04-17"),
    ("CCAVENUE", "2018-09-28"), ("ALOKINDS", "2020-02-19"), ("ZEEL", "2021-09-14")})
# A ratio past this is not a split or bonus adjust_prices should apply unread.
MAX_RATIO = 20.0


def log_problems(path: str | Path = LOG_PATH) -> list[str]:
    """What is wrong in the log `adjust_prices` applies, one line each; [] when nothing is.

    An audit of the committed file, run with every scan (daily_sync.yml and screener_sync.yml), not a unit
    test: the nightly sync and owner corrections change the file, and the unit suite runs on every commit
    (S264 T01-021, moved from tests/test_corporate_actions_reach_the_ranking.py). `adjust_prices` skips an
    event it cannot read, so each event it would apply needs a ratio in (0, MAX_RATIO) and a date that
    parses; and an owner's "real price move" verdict may not be dropped. The verdicts are read from the log
    itself, not from what `load_events` applies: an F&O move left without its verdict is not applied today
    only while it waits for Screener's restatement (`needs_confirmation`)."""
    import numpy as np

    from src.engine.corporate_actions import PRICE_MOVE, load_events

    events = load_events(path)
    if not events:
        return [f"{path}: no event to apply (the log is missing, unreadable or empty)"]
    problems = []
    try:
        logged = _load(Path(path)).get("events", {}).values()
    except (OSError, ValueError):
        logged = []
    for event in logged:
        if (event.get("symbol"), event.get("date")) in OWNER_PRICE_MOVES and event.get("verdict") != PRICE_MOVE:
            problems.append(f"{event.get('symbol')} {event.get('date')}: the owner's verdict (a real price move) "
                            "is gone")
    for event in events:
        name = f"{event.get('symbol')} {event.get('date')}"
        try:
            ratio = float(event["ratio"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"{name}: no usable ratio ({event.get('ratio')!r})")
        else:
            if not (np.isfinite(ratio) and 0 < ratio < MAX_RATIO):
                problems.append(f"{name}: ratio {ratio} is outside (0, {MAX_RATIO:g})")
        try:
            pd.Timestamp(event["date"])
        except (KeyError, TypeError, ValueError):
            problems.append(f"{name}: the date does not parse")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log", default=str(LOG_PATH))
    ap.add_argument("--threshold", type=float, default=IMPLAUSIBLE_MOVE)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--fail-on-new",
        action="store_true",
        help="Exit non-zero when a session is flagged for the first time, so a "
        "scheduled run surfaces it instead of burying it in a log.",
    )
    ap.add_argument("--source", choices=("screener",), default="screener",
                    help="which price history to scan (only the Screener store since 2026-10-02)")
    ap.add_argument("--audit-only", action="store_true",
                    help="audit the log as it stands and scan nothing: exit 1 when it has a problem "
                    "(the pull-request check)")
    args = ap.parse_args()
    if args.audit_only:
        problems = log_problems(Path(args.log))
        for problem in problems:
            print(f"::error::corporate_actions_log.json: {problem}")
        print(f"{'✗' if problems else '✓'} {len(problems)} problem(s) in {args.log}")
        return 1 if problems else 0
    try:
        return _scan(args)
    finally:
        # Whatever the scan did, and with the events it just added: the log as it stands is audited.
        for problem in log_problems(Path(args.log)):
            print(f"::warning::corporate_actions_log.json: {problem}")


def _scan(args: argparse.Namespace) -> int:
    adj, since, where = _closes(args.source)
    if adj.empty:
        print(f"✗ no {args.source} closes to check: tried {where}. "
              f"The check did NOT run; this is a failure, not a clean result.")
        # 2, not 1: a new find also exits 1, and the two used to be
        # indistinguishable from the workflow, which reported both as
        # "new find or failure".
        return 2

    found = detect(adj, threshold=args.threshold, since=since, actions=nse_actions())
    info = summarise(found)
    scanned = adj.loc[adj.index >= since] if since is not None else adj
    print(
        f"→ scanned {args.source} from {where}: {scanned.shape[0]} sessions x "
        f"{adj.shape[1]} symbols at +/-{args.threshold:.0%}"
    )

    log = _load(Path(args.log))
    events = dict(log.get("events", {}))
    confirmed = confirm_restated(events, adj, since) if args.source == "screener" else []
    for key in confirmed:
        print(f"  CONFIRMED {key}: Screener restated the history -- a corporate action")
    if found.empty and not confirmed:
        print("✓ no implausible sessions")
        return 0
    new_keys: list[str] = []
    reclassified: list[str] = []

    for _, row in found.iterrows():
        key = f"{row['Date']:%Y-%m-%d}:{row['Symbol']}"
        if key in events:
            if reclassify(events[key], row):
                reclassified.append(key)
            continue
        new_keys.append(key)
        events[key] = {
            "date": f"{row['Date']:%Y-%m-%d}",
            "symbol": row["Symbol"],
            "move": round(float(row["Move"]), 6),
            "ratio": round(float(row["Ratio"]), 6),
            "prev_close": round(float(row["Prev Close"]), 4),
            "close": round(float(row["Close"]), 4),
            "looks_like": row["Looks Like"],
            "kind": row["Kind"],
            "first_seen": ist_today().isoformat(),
            "source": args.source,
        }
        if pd.notna(row.get("Last Print")):
            # A step across a hole (C04-034): the ratio is NSE's factor, the move is what the prints show.
            events[key]["last_print"] = f"{row['Last Print']:%Y-%m-%d}"
        if pd.notna(row.get("Observed Ratio")):
            # NSE's factor as the ratio (a hole, or an announced action, S310 L10); the prints' own ratio here.
            events[key]["observed_ratio"] = round(float(row["Observed Ratio"]), 6)

    print(
        f"  {info['total']} flagged ({info['split_like']} split/bonus-like, "
        f"{info['unclassified']} unclassified), {len(new_keys)} new"
    )
    for key in reclassified:
        print(f"::warning::{key}: NSE's announced actions explain this step; it is now a split/bonus and is "
              f"neutralised before ranking ({events[key]['looks_like']})")
    for _, row in found.iterrows():
        mark = "NEW " if f"{row['Date']:%Y-%m-%d}:{row['Symbol']}" in new_keys else "    "
        print(
            f"  {mark}{row['Date']:%Y-%m-%d}  {row['Symbol']:<12} "
            f"{row['Move']:+7.1%}  ratio {row['Ratio']:.4f}  {row['Looks Like']}"
        )

    if info["unclassified"]:
        print(
            "\n  Unclassified sessions match no standard split ratio. The usual "
            "cause is a demerger or spin-off: the parent's price falls, but "
            "shareholders received stock in the new entity, so no economic loss "
            "occurred. Screener restates the parent's history some days later. "
            "Until then the logged step is neutralised before ranking, except "
            "an F&O stock's, which counts as a real move until Screener "
            "restates it (owner, 25 Sep 2026)."
        )

    log["events"] = dict(sorted(events.items()))
    log["threshold"] = args.threshold
    log["last_checked"] = ist_today().isoformat()

    if args.dry_run:
        print("→ dry run; log not written")
    else:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        with Path(args.log).open("w", encoding="utf-8") as fh:
            json.dump(log, fh, indent=2)
            fh.write("\n")
        print(f"✓ wrote {args.log} ({len(events)} events on record)")

    if (new_keys or reclassified) and args.fail_on_new:
        print(f"::warning::{len(new_keys)} newly flagged session(s), {len(reclassified)} reclassified")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
