"""Audit R2's NSE history, 2010 to date: missing days, corporate actions, jumps, renames.

    python scripts/nse_history_audit.py --since 2010-01-01 --out reports/nse_audit

Read only. Reads every session in nse/prices_daily (16 at a time), the
corporate actions (daily Bc files and NSE's yearly list) and nse/closed_days,
then reports:

1. COVERAGE. Sessions held per year; weekdays held neither as a session nor as
   a known closed day (asked of NSE by nse_collect until there are none); and,
   independently of any calendar, sessions whose previous close NSE printed
   does not match our previous session's close for most stocks -- a session
   missing between them (nse_adjusted.gap_days).
2. CORPORATE ACTIONS. Every split, bonus, consolidation and demerger with the
   verdict nse_adjusted.action_factors gives it: applied where the price moved
   by its factor, or "no move" / "no price".
3. UNEXPLAINED JUMPS. One-day moves beyond 1.8x either way that no applied
   action explains (nse_adjusted.unexplained_jumps): a missed action or a bad
   print.
4. RENAMES. Automatic renames (nse_identity) joined, and those the continuity
   check refused.

Writes report.md (also the job summary), summary.json and CSV detail to --out.
With --fail-on-limits the exit code is 1 when a count is worse than its known
baseline (scripts/audit_limits.py, HISTORY_LIMITS; S47), after the report is
written, so the job still publishes it. It is 1 as well, flag or not, when a
session R2 holds could not be read after the retries: the report names them
and counts them apart (S264 C11-034).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import audit_limits  # noqa: E402
from src.loaders import nse_adjusted as na  # noqa: E402
from src.loaders import nse_history as nh  # noqa: E402
from src.loaders import price_rules  # noqa: E402

CLOSED = "nse/closed_days"
# A weekday becomes a known closed day only once NSE has had no bundle for it this
# long (scripts/nse_collect.py CLOSED_AFTER_DAYS): a newer missing weekday is not yet a fault.
SETTLE_DAYS = 7


weekdays = nh.weekdays     # every Monday to Friday, one copy (S264 C02-017)


def missing_weekdays(held: set[date], closed: set[date], start: date, end: date) -> list[date]:
    """Weekdays in [start, end] held neither as a session nor as a known closed day."""
    return [d for d in weekdays(start, end) if d not in held and d not in closed]


RETRIES, RETRY_PAUSE_S = 3, 5


def read_history(reader, days: list[date], workers: int = 16, log=print) -> pd.DataFrame:
    """Every session's price rows (stock series only, the columns the audit needs)."""
    def one(d):
        p = reader.read_parquet(reader.resolve_current(nh.R2_PRICES, as_of=d.isoformat()))
        return p[p["series"].isin(na.PRICE_SERIES)][nh.KEEP_BAR]

    frames, failed = [], []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i, (d, fut) in enumerate(zip(days, [pool.submit(one, d) for d in days])):
            try:
                frames.append(fut.result())
            except Exception:  # noqa: BLE001
                failed.append(d)
            if (i + 1) % 500 == 0:
                log(f"  read {i + 1}/{len(days)} sessions")
    # Read again one at a time, with a pause: on 7 Nov 2026 the Saturday full
    # re-read lost 6 scattered sessions of 4,742 to ClientError under 16
    # parallel reads (R2 throttling) and the build refused to publish.
    bad = []
    for attempt in range(1, RETRIES + 1):
        if not failed:
            break
        log(f"  retry {attempt}/{RETRIES}: {len(failed)} sessions, one at a time")
        time.sleep(RETRY_PAUSE_S * attempt)
        again, bad = [], []
        for d in failed:
            try:
                frames.append(one(d))
            except Exception as exc:  # noqa: BLE001
                again.append(d)
                bad.append(f"{d}: {type(exc).__name__}")
        failed = again
    if bad:
        log(f"  unreadable: {len(bad)} {bad[:5]}")
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=nh.KEEP_BAR)


REREAD_DAYS = 10   # the newest Bc days are read again each build: a late revision is picked up


def read_bc_rows(reader, archive, since: date, until: date, *, pack: pd.DataFrame | None = None,
                 workers: int = 16, log=print) -> pd.DataFrame:
    """Every daily Bc file's rows in [since, until], each tagged with its R2 day (`r2_day`).

    One request pair per day, 16 at a time (owner, 2026-10-07: the build spent
    ~32 of its ~33 minutes reading these one by one). With `pack` (the rows a
    previous build read) only the days it lacks, and the newest REREAD_DAYS,
    are read. A day that cannot be read stops the build: an action lost to a
    failed request would leave every earlier close unadjusted.
    """
    days = sorted(d for d in nh.r2_days(archive, nh.R2_ACTIONS) if since <= d <= until)
    have = set(pd.to_datetime(pack["r2_day"]).dt.date) if pack is not None and len(pack) else set()
    fresh_from = days[-REREAD_DAYS] if len(days) >= REREAD_DAYS else (days[0] if days else None)
    todo = [d for d in days if d not in have or (fresh_from is not None and d >= fresh_from)]

    def one(d):
        return (reader.read_parquet(reader.resolve_current(nh.R2_ACTIONS, as_of=d.isoformat()))
                .assign(r2_day=pd.Timestamp(d)))

    frames, bad = [], []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for d, fut in zip(todo, [pool.submit(one, d) for d in todo]):
            try:
                frames.append(fut.result())
            except Exception as exc:  # noqa: BLE001
                bad.append(f"{d}: {type(exc).__name__}")
    if bad:
        raise RuntimeError(f"{len(bad)} corporate-action days on R2 could not be read: {bad[:5]}")
    log(f"corporate actions: {len(days)} days on R2, {len(todo)} read, {len(days) - len(todo)} from the pack")
    kept = pack[pd.to_datetime(pack["r2_day"]).dt.date.isin(set(days) - set(todo))] \
        if pack is not None and len(pack) else None
    parts = [f for f in [kept, *frames] if f is not None and len(f)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def read_actions(reader, archive, since: date, until: date, *,
                 bc_rows: pd.DataFrame | None = None) -> pd.DataFrame:
    """Daily Bc rows and every yearly list, merged by nse_history.merge_actions (S264 C02-020).

    `bc_rows` (read_bc_rows' result) saves reading the daily files again.
    """
    if bc_rows is None:
        bc_rows = read_bc_rows(reader, archive, since, until)
    lists = [reader.read_parquet(reader.resolve_current(nh.R2_ACTIONS_HISTORY, as_of=d.isoformat()))
             for d in sorted(nh.r2_days(archive, nh.R2_ACTIONS_HISTORY))]
    return nh.merge_actions(bc_rows, lists)


def unread_sessions(held: set[date], prices: pd.DataFrame) -> list[date]:
    """Sessions R2 holds whose price rows read_history could not read (after its retries)."""
    read = set(pd.to_datetime(prices["date"]).dt.date) if len(prices) else set()
    return sorted(set(held) - read)


def audit(prices: pd.DataFrame, actions: pd.DataFrame, held: set[date], closed: set[date],
          since: date, until: date, unread: list[date] | tuple = ()) -> dict:
    """The four sections of the report.

    `unread` are sessions R2 holds that could not be read. They are counted apart
    (S264 C11-034): not in the sessions per year, not as missing weekdays (R2 has
    them), and the session after one is not called a gap day, which its previous
    close would otherwise make it.
    """
    from src.loaders import nse_prices as npx
    from src.loaders.nse_identity import auto_renames

    w = na.wide(prices)
    close = w["close"]
    close.index = pd.DatetimeIndex(close.index)
    factors, verdicts = na.action_factors(close, actions)
    factors.index = close.index
    jumps = na.unexplained_jumps(close, factors)
    gaps = na.gap_days(close, w["prev_close"].set_axis(close.index))
    unread = sorted(set(unread))
    if unread and len(gaps):
        idx = close.index
        after = {idx[i] for i in idx.searchsorted([pd.Timestamp(u) for u in unread], side="right") if i < len(idx)}
        gaps = gaps[~gaps.index.isin(list(after))]
    copies = na.copied_sessions(close, w["volume"].set_axis(close.index))
    from src.loaders.nse_calendar import impossible_sessions

    calendar = impossible_sessions(close.index)
    renames = auto_renames(set(close.columns))
    refused: list[str] = []
    npx.chain_raw(close, factors, renames, refused)   # raw closes: the join is checked before adjusting
    return {
        "per_year": pd.Series([d.year for d in set(held) - set(unread)]).value_counts().sort_index(),
        "unread": unread,
        "missing": missing_weekdays(held, closed, since, until),
        "gap_days": gaps,
        "copies": copies,
        "calendar": calendar,
        "verdicts": verdicts,
        "jumps": jumps,
        "renames": len([o for o in renames if o in close.columns]),
        "refused": refused,
        "stocks": close.shape[1],
    }


def write(result: dict, out: Path, since: date, until: date) -> str:
    out.mkdir(parents=True, exist_ok=True)
    v, j = result["verdicts"], result["jumps"]
    v.to_csv(out / "actions.csv", index=False)
    j.to_csv(out / "jumps.csv", index=False)
    pd.DataFrame({"date": result["missing"]}).to_csv(out / "missing_weekdays.csv", index=False)
    result["gap_days"].rename("share").to_csv(out / "gap_days.csv")
    pd.DataFrame({"refused": result["refused"]}).to_csv(out / "renames_refused.csv", index=False)

    lines = [f"# NSE history audit {since} → {until}", "",
             f"{sum(result['per_year'])} sessions, {result['stocks']} stocks.", "",
             "## 1. Coverage", ""]
    unread = result.get("unread", [])
    if unread:
        lines += [f"**Sessions on R2 that could not be read: {len(unread)}** — "
                  f"{', '.join(str(d) for d in unread[:15])}. They are not counted as sessions, missing "
                  "weekdays or gap days; this audit is incomplete until they are read.", ""]
    lines += ["| Year | Sessions |", "|---|---|"]
    lines += [f"| {y} | {n} |" for y, n in result["per_year"].items()]
    lines += ["", f"**Weekdays neither held nor a known closed day: {len(result['missing'])}**"
              + (f" — first {', '.join(str(d) for d in result['missing'][:15])}" if result["missing"] else ""),
              "", f"**Sessions whose previous close says a session is missing before them: "
              f"{len(result['gap_days'])}**"]
    for d, share in result["gap_days"].head(20).items():
        lines.append(f"- {pd.Timestamp(d).date()}: {share:.0%} of stocks")
    copies = result.get("copies", pd.Series(dtype=float))
    lines += ["", f"**Sessions that copy the one before (a holiday stored as a trading day): "
              f"{len(copies)}**" + (f" — {', '.join(str(pd.Timestamp(d).date()) for d in copies.index[:40])}"
                                   if len(copies) else "")]
    cal = result.get("calendar", {})
    lines += ["", f"**Sessions on a day NSE cannot trade (weekend not announced, fixed or published "
              f"holiday): {len(cal)}**"]
    lines += [f"- {d}: {why}" for d, why in sorted(cal.items())[:40]]
    lines += ["", "## 2. Corporate actions (split, bonus, consolidation, demerger)", "",
              "| Verdict | Actions |", "|---|---|"]
    lines += [f"| {k} | {n} |" for k, n in v["verdict"].value_counts().items()] if len(v) else ["| — | 0 |"]
    nomove = v[v["verdict"] == "no move"] if len(v) else v
    if len(nomove):
        lines += ["", "Not confirmed by the price (first 25):", ""]
        lines += [f"- {r.symbol} {pd.Timestamp(r.date).date()} {r.kind} ×{r.bc_factor:.4g}"
                  for r in nomove.head(25).itertuples()]
    lines += ["", f"## 3. Unexplained jumps (beyond 1.8× either way): {len(j)}", ""]
    if len(j):
        by_year = j.groupby(pd.to_datetime(j["date"]).dt.year).size()
        lines += ["| Year | Jumps |", "|---|---|"] + [f"| {y} | {n} |" for y, n in by_year.items()]
        lines += ["", "Most recent 30:", ""]
        lines += [f"- {r.symbol} {pd.Timestamp(r.date).date()} ×{r.move:.3f}" for r in j.head(30).itertuples()]
    lines += ["", f"## 4. Renames: {result['renames']} in the data; "
              f"{len(result['refused'])} refused by the continuity check", ""]
    lines += [f"- {r}" for r in result["refused"][:40]]
    text = "\n".join(lines) + "\n"
    (out / "report.md").write_text(text, encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({
        "sessions": int(sum(result["per_year"])), "stocks": int(result["stocks"]),
        "missing_weekdays": len(result["missing"]),
        "missing_weekdays_settled": len([d for d in result["missing"]
                                         if d <= until - timedelta(days=SETTLE_DAYS)]),
        "gap_days": int(len(result["gap_days"])),
        "copied_sessions": int(len(result.get("copies", ()))),
        "unread_sessions": len(result.get("unread", [])),
        "calendar_flags": int(len(result.get("calendar", {}))),
        "actions": {k: int(n) for k, n in v["verdict"].value_counts().items()} if len(v) else {},
        "unexplained_jumps": int(len(j)), "renames": result["renames"],
        "renames_refused": len(result["refused"])}, indent=1) + "\n")
    return text


def main(argv=None) -> int:
    """Judged by the rules the long file is built with (src/loaders/price_rules.py)."""
    with price_rules.newest_rules():
        return run(argv)


def run(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", type=date.fromisoformat, default=date(2008, 1, 1))
    ap.add_argument("--until", type=date.fromisoformat, default=None)
    ap.add_argument("--out", type=Path, default=Path("reports/nse_audit"))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--fail-on-limits", action="store_true",
                    help="exit 1 when a finding is worse than its baseline (scripts/audit_limits.py)")
    args = ap.parse_args(argv)

    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    archive = R2Archive(R2Config.from_env())
    reader = R2DatasetReader(archive)
    until = args.until or date.today() - timedelta(days=1)
    held = {d for d in nh.r2_days(archive, nh.R2_PRICES) if args.since <= d <= until}
    closed = nh.r2_days(archive, CLOSED)
    print(f"R2 holds {len(held)} sessions in [{args.since}, {until}], {len(closed)} known closed days")
    prices = read_history(reader, sorted(held), args.workers)
    unread = unread_sessions(held, prices)
    actions = read_actions(reader, archive, args.since, until)
    print(f"prices {len(prices):,} rows, actions {len(actions):,}")
    result = audit(prices, actions, held, closed, args.since, until, unread=unread)
    text = write(result, args.out, args.since, until)
    print(text)
    limits = check_limits(args.out) if args.fail_on_limits else 0
    if unread:
        # As build_nse_long_prices does after the same read: an audit that could not read
        # every session is not a clean one (S264 C11-034). The report is written first.
        print(f"::error::{len(unread)} sessions on R2 could not be read "
              f"({', '.join(map(str, unread[:5]))}); the audit is incomplete")
        return 1
    return limits


def check_limits(out: Path, log=print) -> int:
    """1 when summary.json breaks a HISTORY_LIMITS limit (each line an ::error:: annotation)."""
    docs = audit_limits.load([out / "summary.json"])
    return audit_limits.report(audit_limits.check(docs, audit_limits.HISTORY_LIMITS), "NSE history", log)


if __name__ == "__main__":
    sys.exit(main())
