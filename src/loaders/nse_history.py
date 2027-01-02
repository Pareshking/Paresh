"""NSE's own daily record, as published, for a stretch of sessions.

The deep history the backtest and the Track Record use was Yahoo's, which
restates itself: dividends are folded back into every earlier price, and a vendor
correction rewrites a month that has long closed. NSE's closes are never
restated. They are what traded that day, so a ranking rebuilt from them is the
ranking as it stood, and a stock that has since merged away still has its prices.

This module only gathers the record. fetch_days() downloads each day's bundle
(src/loaders/nse_bundle.py), keeps what a price series needs and caches it one
file a day, so a run that stops resumes where it left off. read_cache() returns
the two tables src/loaders/nse_adjusted.py adjusts. It never adjusts a price.
"""
from __future__ import annotations

import time
from datetime import date, timedelta
from pathlib import Path
from collections.abc import Callable, Iterable

import pandas as pd
import requests

from src.loaders import nse_adjusted as na
from src.loaders import nse_bundle as nb

KEEP = ["date", "mkt", "series", "symbol", "close", "prev_close", "high", "low",
        "volume", "value"]
KEEP_BAR = [*KEEP, "open"]      # the long file's raw pack (S425); one written before 2 Jan 2027 has no opens


def weekdays(since: date, until: date) -> list[date]:
    """Every Monday to Friday in [since, until]; NSE's holidays answer 404."""
    out, d = [], since
    while d <= until:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _paths(cache: Path, day: date) -> tuple[Path, Path, Path]:
    s = day.isoformat()
    return cache / f"prices_{s}.parquet", cache / f"actions_{s}.parquet", cache / f"none_{s}.flag"


def fetch_days(days: Iterable[date], cache: Path, *, pause: float = 1.0,
               log: Callable[[str], None] = print) -> dict[str, int]:
    """Download and cache every day not already held. Stops cleanly if NSE
    refuses (every later day would be refused too) and returns a tally.

    A day is flagged "no bundle" only on NSE's 404. Any other answer (a 5xx, a corrupt zip) is
    counted under "failed" and left unflagged, so read_cache lists it as missing and a later run
    asks again; it used to be flagged as a holiday (S264 C02-021)."""
    cache.mkdir(parents=True, exist_ok=True)
    tally = {"cached": 0, "fetched": 0, "no_bundle": 0, "blocked": 0, "failed": 0}
    session = requests.Session()
    for day in days:
        prices_p, actions_p, none_p = _paths(cache, day)
        if prices_p.exists() or none_p.exists():
            tally["cached"] += 1
            continue
        try:
            files, why = nb.fetch_bundle_status(day, session=session)
        except nb.NSEBlocked as exc:
            tally["blocked"] += 1
            log(f"blocked: {exc}")
            break
        except requests.RequestException as exc:
            log(f"{day}: {type(exc).__name__}; will retry on the next run")
            time.sleep(pause * 3)
            continue
        if files is None and why != "none":
            tally["failed"] += 1
            log(f"{day}: {why}; will retry on the next run")
        elif files is None:
            none_p.write_text("holiday or not published\n")
            tally["no_bundle"] += 1
        else:
            tables = nb.parse_bundle(files, day)
            p = tables["prices"]
            p[p["series"].isin(na.PRICE_SERIES)][KEEP].to_parquet(prices_p)
            tables["corporate_actions"].to_parquet(actions_p)
            tally["fetched"] += 1
        if (tally["fetched"] + tally["no_bundle"]) % 25 == 0:
            log(f"  ... {day} ({tally})")
        time.sleep(pause)
    return tally


def read_cache(cache: Path, since: date, until: date, extra: Iterable[date] = ()
               ) -> tuple[pd.DataFrame, pd.DataFrame, list[date]]:
    """(prices, actions, days with no cache at all) for [since, until].

    `extra` are weekend sessions (a Budget Saturday, a special Sunday), which
    weekdays() cannot know about.
    """
    prices, actions, missing = [], [], []
    days = sorted(set(weekdays(since, until)) | {d for d in extra if since <= d <= until})
    for day in days:
        prices_p, actions_p, none_p = _paths(cache, day)
        if prices_p.exists():
            prices.append(pd.read_parquet(prices_p))
            if actions_p.exists():
                actions.append(pd.read_parquet(actions_p))
        elif not none_p.exists():
            missing.append(day)
    p = pd.concat(prices, ignore_index=True) if prices else pd.DataFrame(columns=KEEP)
    a = pd.concat(actions, ignore_index=True) if actions else pd.DataFrame()
    return p, dedupe_actions(a), missing


# The series is not part of an action's identity: NSE lists one bonus under both the BE and
# EQ lines of the same stock, and each would otherwise be applied.
ACTION_KEY = ["symbol", "purpose", "kind", "ex_date", "record_date", "bc_start", "bc_end"]


def dedupe_actions(actions: pd.DataFrame) -> pd.DataFrame:
    """One row per corporate action.

    NSE's Bc file lists an action on every day its book is open, so the same
    bonus turns up in each daily file until it goes ex. Stacking the days and
    multiplying the factors per (symbol, ex-date) then applied it once per day:
    HDFCBANK's 1:1 bonus, listed in 143 files and under two series, became a
    factor of 3.6e-12 that no price move could confirm, and the stock kept its full
    split drop.
    """
    if actions.empty:
        return actions
    key = [c for c in ACTION_KEY if c in actions.columns]
    return actions.drop_duplicates(subset=key).reset_index(drop=True)


# ── NSE's days as already collected on R2 ────────────────────────────────────
# scripts/nse_collect.py stores each trading day under these datasets every few
# hours, so the monthly job reads them from there instead of asking NSE again.

R2_PRICES = "nse/prices_daily"
R2_ACTIONS = "nse/corporate_actions"
# NSE's corporate-action list, one file per ex-date year (scripts/import_nse_history.py):
# the history before the daily bundles were collected, with face values.
R2_ACTIONS_HISTORY = "nse/corporate_actions_history"


def r2_days(archive, dataset: str = R2_PRICES) -> set[date]:
    """Every session date held on R2 for `dataset`."""
    prefix = f"archive/manifests/{dataset}/"
    out: set[date] = set()
    for key in archive.list_keys(prefix):
        rest = key[len(prefix):]
        if rest.endswith("/current.json"):
            try:
                out.add(date.fromisoformat(rest.split("/", 1)[0]))
            except ValueError:
                continue
    return out


def merge_actions(bc_rows: pd.DataFrame | None, lists: list[pd.DataFrame]) -> pd.DataFrame:
    """NSE's daily Bc rows and its yearly lists, re-classified, one row per action.

    The one merge for every reader of NSE's actions on R2 (S264 C02-020): the long file
    (scripts/nse_history_audit.read_actions) and read_r2 (the NSE two-year closes, the
    former members' NSE tail, the three-source vote). Rows are tagged "bc" or "list". The
    yearly lists come first, so a row both carry keeps its "list" tag, and of a Bc row
    several days carry, the newest day's copy is kept. A Bc row whose ex-date is the
    yearly list's date with day and month swapped is dropped (nse_bundle.drop_swapped_twins:
    ALLCARGO's demerger priced twice, HCG's rights applied twice).
    """
    frames = []
    if bc_rows is not None and len(bc_rows):
        rows = bc_rows.sort_values("r2_day", ascending=False, kind="stable") if "r2_day" in bc_rows else bc_rows
        frames.append(rows.drop(columns="r2_day", errors="ignore").assign(source="bc"))
    frames += [f.assign(source="list") for f in lists if f is not None and len(f)]
    if not frames:
        return pd.DataFrame()
    acts = pd.concat(frames[::-1], ignore_index=True)
    acts = nb.repair_swapped_dates(acts).drop_duplicates(["symbol", "ex_date", "purpose"])
    parsed = pd.DataFrame([nb.classify_purpose(p) for p in acts["purpose"]], index=acts.index)
    acts[["kind", "price_factor"]] = parsed[["kind", "price_factor"]]
    return nb.drop_swapped_twins(nb.fill_ex_dates(acts))


def read_r2(since: date, until: date, *, archive=None, reader=None
            ) -> tuple[pd.DataFrame, pd.DataFrame, list[date]]:
    """(prices, actions, days that could not be read) for the sessions R2 holds in [since, until].

    Prices keep the rows of nse_adjusted.PRICE_SERIES and the columns a price series
    needs. Actions are merged as the long file merges them (merge_actions); of the
    yearly lists, the rows with an ex-date in [since, until] are kept.
    """
    if reader is None:
        from src.storage.r2 import R2Archive, R2Config
        from src.storage.reader import R2DatasetReader

        archive = archive or R2Archive(R2Config.from_env())
        reader = R2DatasetReader(archive)
    elif archive is None:
        archive = reader.archive
    days = sorted(d for d in r2_days(archive) if since <= d <= until)
    ca_days = r2_days(archive, R2_ACTIONS)
    prices, bc, lists, unreadable = [], [], [], []
    for d in days:
        try:
            p = reader.read_parquet(reader.resolve_current(R2_PRICES, as_of=d.isoformat()))
            prices.append(p[p["series"].isin(na.PRICE_SERIES)][KEEP])
            if d in ca_days:
                bc.append(reader.read_parquet(
                    reader.resolve_current(R2_ACTIONS, as_of=d.isoformat())).assign(r2_day=pd.Timestamp(d)))
        except Exception as exc:  # noqa: BLE001  one bad day must not lose the rest
            unreadable.append(f"{d}: {type(exc).__name__}")
    for d in sorted(r2_days(archive, R2_ACTIONS_HISTORY)):
        if not (since.year <= d.year <= until.year):
            continue
        try:
            lists.append(reader.read_parquet(reader.resolve_current(R2_ACTIONS_HISTORY, as_of=d.isoformat())))
        except Exception as exc:  # noqa: BLE001
            unreadable.append(f"actions history {d}: {type(exc).__name__}")
    # The whole lists go into the merge, so a Bc row's swapped twin is seen even when the
    # list's own date lies outside the window; the window applies to the list rows after.
    acts = merge_actions(pd.concat(bc, ignore_index=True) if bc else None, lists)
    if not acts.empty:
        ex = pd.to_datetime(acts["ex_date"], errors="coerce")
        acts = acts[(acts["source"] != "list") | ((ex >= pd.Timestamp(since)) & (ex <= pd.Timestamp(until)))]
        acts = acts.reset_index(drop=True)
    p = pd.concat(prices, ignore_index=True) if prices else pd.DataFrame(columns=KEEP)
    return p, acts, unreadable
