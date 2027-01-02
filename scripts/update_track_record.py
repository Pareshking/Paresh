#!/usr/bin/env python3
"""Freeze newly closed months into the track record ledger.

Run monthly. Every month it writes is written ONCE: re-running this script,
today or next year, must not change a single number already in the file. That
is the entire contract -- see src/engine/track_record.py for why.

    python scripts/update_track_record.py              # write closed months
    python scripts/update_track_record.py --dry-run    # report, write nothing
    python scripts/update_track_record.py --force      # rewrite history (loud)
    python scripts/update_track_record.py --system nano
    python scripts/update_track_record.py --shadow

--system picks the record: 750 (default, data/track_record.json), nano or
combined (their own ledgers, from October 2026). Each is scored on its own
point-in-time membership (src/engine/systems.py).

--shadow freezes the Recommendation's shadow record instead: the 750 under
SHADOW_CONFIG, in data/track_record_shadow.json, from November 2026 (owner,
12 Oct 2026). It is never traded and never changes the live records.
--shadow <book> freezes another practice book (SHADOWS). "best_mix" also reads
the Nifty 100's dated list and refuses without it (S329).
"""

from __future__ import annotations

import argparse
from datetime import datetime, UTC
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.core.config import BENCHMARK_SYMBOL  # noqa: E402
from src.engine.backtester import IndexListMissing, run_backtest  # noqa: E402
from src.engine.parity_audit import compare_monthly_ledger, load_accepted_book, load_accepted_drift  # noqa: E402
from src.engine.parity_audit import drift_a_new_book_can_clear, freeze_refusal, pins_refusal  # noqa: E402
from src.engine.track_record import (  # noqa: E402
    BREADTH_INDEX,
    SHADOW_CASH_YIELD,
    SHADOW_SWITCH_COST,
    SHADOWS,
    breadth_on,
    overlay_month,
    RECORD_CONFIG,
    config_fingerprint_for_month,
    finalize_months,
    load_ledger,
    months_to_cover,
    run_backtest_kwargs,
    save_ledger,
    summary_stats,
)
from src.engine import systems  # noqa: E402
from src.engine.model_record import record_cap  # noqa: E402
from src.engine.extra_universe import RUN, SYSTEM_500, SYSTEM_750, SYSTEM_1000, SYSTEM_NAMES, SYSTEM_NANO  # noqa: E402
from src.engine.index_universe import index_history  # noqa: E402
from src.engine.systems import unpriced_members  # noqa: E402,F401  (also read as utr.unpriced_members)
from src.engine import membership as membership_mod  # noqa: E402
from src.engine.membership import describe  # noqa: E402
from src.engine import freeze_bundle  # noqa: E402
from src.engine import index_notices  # noqa: E402
from src.engine import rebalance_calendar  # noqa: E402
from src.loaders import former_members, nse_prices, price_source  # noqa: E402
from src.loaders import extra_universe_loader as xl  # noqa: E402
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402
from src.loaders.price_loader import fetch_benchmark_history  # noqa: E402


def record_setup(system: str, shadow: bool = False,
                 ledger: str | None = None) -> tuple[str, str, pd.Period, dict]:
    """(system, ledger file, inception, configuration) for one record.

    The shadow record is the 750's universe and membership under its own pinned
    configuration, ledger and inception; every other record is its system's own.
    """
    if shadow:
        if system != SYSTEM_750:
            raise SystemExit("--shadow is the Nifty 750's; it takes no --system")
        book = SHADOWS[_shadow_key(shadow)]
        return system, ledger or str(book.ledger_path), book.inception, dict(book.config)
    return (system, ledger or str(systems.ledger_path(system)), systems.inception(system),
            dict(RECORD_CONFIG))


def _shadow_key(shadow) -> str:
    """`--shadow` alone is the Recommendation (the workflow's first call); else its key."""
    key = "recommendation" if shadow is True else str(shadow)
    if key not in SHADOWS:
        raise SystemExit(f"--shadow {key!r}: one of {', '.join(SHADOWS)}")
    return key


def add_overlay(ledger: dict, added: list[str], book, curve: pd.Series, closes: pd.DataFrame,
                breadth_membership: dict | None) -> list[str]:
    """For a book with a breadth rule, the overlay of each newly frozen month, beside it.

    The signal is the close that signals the month's book, as for the engine's
    own book (the last session before it; from the January 2027 book the
    second-last, S245). Returns what it printed, for the log.
    """
    if not book.breadth_rule or not added:
        return []
    threshold, low = book.breadth_rule
    lines, months = [], ledger["months"]
    for key in sorted(added):
        period = pd.Period(key, freq="M")
        from src.engine import rebalance_calendar as rc
        signal_day = rc.signal_day(period - 1, pd.DatetimeIndex(closes.index))
        if signal_day is None or signal_day not in closes.index:
            continue
        breadth = breadth_on(closes, breadth_membership, signal_day)
        exposure = 1.0 if breadth is None or breadth > threshold else low
        # The record's first month switches from nothing: the engine's own entry cost is in the curve already, so a
        # book that starts at 50% paid 15 bps for leaving a 100% it never held (S311, the audit's D3, approved
        # 24 Dec 2026, before December was struck). A later month whose previous one has no overlay still pays from 100%.
        first = not any(m.get("overlay") for k, m in months.items() if pd.Period(k, freq="M") < period)
        prev = months.get(str(period - 1), {}).get("overlay", {}).get("exposure", exposure if first else 1.0)
        ret = overlay_month(curve, period, exposure, prev)
        months[key]["overlay"] = {
            "rule": f"{low:.0%} invested when breadth <= {threshold:.0%}",
            "signal": signal_day.strftime("%Y-%m-%d"),
            "breadth": None if breadth is None else round(breadth, 4),
            "exposure": exposure,
            "strategy": None if ret is None else round(ret, 6),
            "cash_yield": SHADOW_CASH_YIELD,
            "switch_cost": SHADOW_SWITCH_COST,
        }
        lines.append(f"  overlay {key}: breadth "
                     f"{'n/a' if breadth is None else f'{breadth:.1%}'} on {signal_day:%d %b %Y}"
                     f" -> {exposure:.0%} invested, {'n/a' if ret is None else f'{ret:+.2%}'}")
    return lines


def _keep_exposure(tradebook, sector_map, sector_before=None, sessions=None) -> None:
    """The 750 book's industry and size at each rebalance the file lacks (src/engine/book_exposure.py), under the
    labels each book's cap read: the freeze's own `sector_map` and `sector_before` (record_cap, S226), each book's
    signal being the session before its fill in `sessions`."""
    import json
    from src.engine import book_exposure as bx
    try:
        membership = json.loads((Path(__file__).resolve().parents[1] / "data" / "membership_history.json").read_text())
        new = bx.exposure(tradebook, sector_map, membership, before=sector_before, sessions=sessions)
        kept = bx.load()
        out = bx.merge(kept, new)
        if len(out) != len(kept):
            bx.save(out)
            print(f"→ book exposure: {out['date'].nunique()} rebalances kept ({out['date'].nunique() - kept['date'].nunique() if len(kept) else out['date'].nunique()} new)")
    except Exception as exc:  # the ledger is what matters; never stop a freeze over this
        print(f"::warning::book exposure not updated: {exc}")


def _code_sha() -> str:
    sha = os.environ.get("GITHUB_SHA")
    if sha:
        return sha
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"],
                                       cwd=Path(__file__).resolve().parents[1], text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def _archive_months(added, ledger, *, system_key, as_of, frame, benchmark, membership,
                    store_bytes, store_source, kwargs, sector_map, actions, backtest_months,
                    cfg, fingerprint, result, force, publish=True, publisher=None,
                    books_path=None, sector_before=None, no_buy_list=None):
    """Build and publish one evidence bundle per added month (S185); return the books.

    Raises on any failure, before anything is written. On success each added
    month's ledger row gets `freeze_revision` (the bundle's sha256 on R2) and
    `screener_store_sha256`, and the returned books (data/record_books.json)
    hold the month's tradebook rows. `publish=False` (--no-archive) records the
    month with no freeze_revision.
    """
    from src.engine.track_record import calendar_month_returns

    if publish and publisher is None:
        from src.storage.r2 import R2Config
        R2Config.from_env()  # raises when R2 is not configured: no freeze without evidence
        publisher = freeze_bundle.publish
    code_sha = _code_sha()
    strat = calendar_month_returns(result["equity_curve"])
    bench = calendar_month_returns(result["benchmark"])
    store_sha = freeze_bundle._sha(store_bytes)
    books = freeze_bundle.load_books(books_path or freeze_bundle.BOOKS_PATH)
    revisions = {}
    with tempfile.TemporaryDirectory() as tmp:
        for month in added:
            period = pd.Period(month, freq="M")
            row = ledger["months"][month]
            book_rows = freeze_bundle.month_book(result.get("tradebook"), month)
            data = freeze_bundle.build(
                system=system_key, month=month, as_of=as_of, frame=frame, benchmark=benchmark,
                membership=membership, screener_store=store_bytes, screener_source=store_source,
                kwargs=kwargs, sector_map=sector_map, sector_before=sector_before, actions=list(actions or []),
                backtest_months=backtest_months, cfg=cfg, fingerprint=fingerprint(period),
                results={"strategy": float(strat.loc[period]),
                         "benchmark": float(bench.loc[period]) if period in bench.index else None,
                         "ledger_strategy": row["strategy"], "ledger_benchmark": row["benchmark"],
                         "ledger_alpha": row["alpha"]},
                book=book_rows, code_sha=code_sha, no_buy_list=no_buy_list,
            )
            revision = publisher(data, system=system_key, month=month, code_sha=code_sha,
                                 workdir=Path(tmp)) if publish else None
            revisions[month] = (revision, book_rows)
            print(f"  evidence {month}: {len(data):,} bytes, "
                  + (f"revision {revision[:16]}" if revision else "NOT published (--no-archive)"))
    for month, (revision, book_rows) in revisions.items():
        ledger["months"][month]["freeze_revision"] = revision
        ledger["months"][month]["screener_store_sha256"] = store_sha
        freeze_bundle.add_book(books, system=system_key, month=month,
                               as_of=pd.Timestamp(as_of).strftime("%Y-%m-%d"),
                               freeze_revision=revision, screener_store_sha256=store_sha,
                               book=book_rows, force=force)
    return books


def _bundle_bytes(system: str, month: str, archive_dir: str | None) -> bytes:
    """A month's bundle: from the rehearsal's archive directory when it holds one, else R2's current revision."""
    if archive_dir:
        local = Path(archive_dir) / f"freeze_{system}_{month}.zip"
        if local.exists():
            return local.read_bytes()
    return freeze_bundle.fetch(system, month)


def _books_formed_then(result: dict, pinned: dict, added: list[str], *, system: str, archive_dir: str | None,
                       prior: dict | None = None, aliases: dict | None = None, fetch=None,
                       strict: bool = True) -> str | None:
    """None when each book the new months are struck on that is not stored is the book formed at the time, else why.

    The book formed at the time is the one the month before's bundle forms when replayed (its live book, formed
    at the signal before that freeze): the book the pages showed and the model book bought. Names must agree, and
    each weight within 0.01 pp (`freeze_bundle.book_moves`, `GATE_WEIGHT_TOL`; owner, 18 Dec 2026: "0.01 pp"), each
    read under today's tickers (`aliases`).

    strict (a drift is being cleared, owner 10 Dec 2026: "Stop if new book moves"): a month with nothing to
    compare with stops the freeze. Not strict (no drift; rehearsal 1, 15 Dec 2026, owner to confirm): a moved
    book still stops it, but a month whose every book is stored, a month before struck in the same run, or a
    month before frozen with no bundle or not in the record at all (`prior`, the ledger's months before this
    run) has nothing to compare with, and is said, not refused, as before. A bundle that should exist and cannot
    be read or replayed stops it, except in a rehearsal (`archive_dir`), which has no R2 and so cannot hold the
    real bundles: there an unread bundle is said, not refused (a bundle read that does not replay still stops it).

    A moved book passes only when it is, name by name and within the same tolerance, the one book the owner accepted
    for this record and month (`load_accepted_book`), and the log says so; any other move is refused as before.
    """
    tradebook = result.get("tradebook")
    today = freeze_bundle.held_books(result)
    # The pins are keyed "YYYY-MM-DD" and the tradebook's starts are Timestamps: read both as days (a Timestamp
    # is never in a dict of strings, so until 15 Dec every stored period was compared as well).
    stored_days = {f"{pd.Timestamp(start):%Y-%m-%d}" for start in (pinned or {})}
    for month in sorted(added):
        before = str(pd.Period(month, freq="M") - 1)
        books = sorted({f"{rebalance_calendar.fill_book(pd.Timestamp(r['Period Start'])):%Y-%m}"
                        for r in freeze_bundle.month_book(tradebook, month)
                        if f"{pd.Timestamp(r['Period Start']):%Y-%m-%d}" not in stored_days})
        why = None
        if not books:
            why = f"{month}: today's run holds no book of it to compare with the one formed then"
        elif before in added:
            why = f"{month}: {before} is struck in the same run, so no bundle holds the book formed then"
        elif not strict and before not in (prior or {}):
            why = f"{month}: {before} is not in this record, so no freeze formed the book"
        elif not strict and not ((prior or {}).get(before) or {}).get("freeze_revision"):
            why = f"{month}: {before} was frozen with no bundle, so the book formed then is not known"
        if why:
            if strict:
                return why
            print(f"→ {why}; not compared")
            continue
        try:
            data = (fetch or _bundle_bytes)(system, before, archive_dir)
        except Exception as exc:  # noqa: BLE001 - any failure means the book formed then is not known
            if archive_dir and not strict:
                print(f"→ {month}: this rehearsal holds no {before} bundle ({type(exc).__name__}); not compared")
                continue
            return f"{month}: the {before} bundle was not replayed ({type(exc).__name__}: {exc})"
        try:
            bundle = freeze_bundle.read(data)
            got = freeze_bundle.replay(bundle)
        except Exception as exc:  # noqa: BLE001 - any failure means the book formed then is not known
            return f"{month}: the {before} bundle was not replayed ({type(exc).__name__}: {exc})"
        want = bundle["meta"]["results"]
        if any((got[n] is None) != (want.get(n) is None)
               or (got[n] is not None and abs(got[n] - want[n]) > 1e-12) for n in ("strategy", "benchmark")):
            return f"{month}: the {before} bundle does not replay its own month, so its books are not known"
        for key in books:
            moves = freeze_bundle.book_moves(today.get(key), got["books"].get(key),
                                             tol=freeze_bundle.GATE_WEIGHT_TOL, aliases=aliases)
            accepted = load_accepted_book(system, key) if moves and key in today and key in got["books"] else None
            if accepted and not freeze_bundle.book_moves(today[key], accepted["book"],
                                                         tol=freeze_bundle.GATE_WEIGHT_TOL, aliases=aliases):
                print(f"→ {month}: the {key} book moved since {before}'s freeze formed it ({', '.join(moves[:10])}); it is "
                      f"the book accepted ({accepted['decided']}): {accepted['reason']}")
                continue
            if key not in today or key not in got["books"] or moves:
                return (f"{month}: the {key} book moved since {before}'s freeze formed it ("
                        + (", ".join(moves[:10]) if moves else "not formed by both runs") + ")")
            # A move inside the tolerance is said, to the digit, so a restatement's rounding is on the record.
            gap = freeze_bundle.largest_weight_gap(today[key], got["books"][key], aliases=aliases)
            within = f"; weights within 0.01 pp, the largest difference {gap * 100:.6f} pp" if gap > 1e-9 else ""
            print(f"→ {month}: the {key} book is the one {before}'s freeze formed ({len(today[key])} names{within})")
    return None


def _new_book_gate(refusal: str, parity: dict, result: dict, pinned: dict, added: list[str], *,
                   system: str, archive_dir: str | None, fetch=None, aliases: dict | None = None) -> str | None:
    """None when every red month may be struck past, else the refusal, with why (S185 phase 2).

    Owner, 10 Dec 2026: "Stop if new book moves". A drift in a month whose own book is not stored (the 750's
    January to September 2026) is listed, and the new month is struck, when each book it is struck on that is not
    stored is the book formed at the time (`_books_formed_then`, strict). A bundle that is missing, or that does
    not replay its own month to the last digit, says nothing about the book formed then, so the freeze stops,
    as it did before.
    """
    # A month with its own book stored (October 2026 on for the 750, every month of the other systems).
    stored = {f"{rebalance_calendar.fill_book(pd.Timestamp(start)):%Y-%m}" for start in (pinned or {})}
    drifted = drift_a_new_book_can_clear(parity, stored)
    if drifted is None:
        return refusal
    why = _books_formed_then(result, pinned, added, system=system, archive_dir=archive_dir, aliases=aliases,
                             fetch=fetch, strict=True)
    if why:
        return f"{refusal}; {why}"
    print(f"→ drift listed, not refused (S185 phase 2, owner 10 Dec 2026: \"Stop if new book moves\"): "
          f"{', '.join(drifted)}; no book {', '.join(sorted(added))} is struck on has moved")
    return None


def months_cut_by_benchmark(as_of: pd.Timestamp, benchmark: pd.Series, start: pd.Period,
                            skip: set[str] | frozenset[str] = frozenset()) -> int:
    """How many completed months the benchmark's last close takes away from those the prices cover (S309, L1).
    `skip`: months already in the ledger, as for the session check (L11).

    The backtest never runs one side past the other's last close (backtester: the frame is cut to the benchmark's
    end), so with `benchmarks.csv` a session behind on the 1st, December was "not complete": no month was added, the
    run said "no new closed months" and exited 0, and the freeze could pass all five nights without December.
    A month already frozen is not this run's to drop (S278 rehearsal 2, 24 Dec 2026): counted, it failed a 2-5 Jan
    run whose benchmark step was late with nothing left to freeze, and the alert named a month already frozen."""
    end = pd.Timestamp(benchmark.dropna().index.max()).normalize()
    current = pd.Period(pd.Timestamp(as_of), freq="M")
    cut = months_to_cover(pd.Timestamp(as_of).normalize(), start) - months_to_cover(end, start)
    return sum(str(current - k) not in skip for k in range(1, max(cut, 0) + 1))


def missing_sessions(index: pd.DatetimeIndex, as_of: pd.Timestamp, start: pd.Period, months: int,
                     skip: set[str] | frozenset[str] = frozenset()) -> dict[str, list[str]]:
    """{month: [sessions]} for each NSE session (nse_calendar) of the completed months this run would freeze that the
    price frame lacks (S309, L11). `skip`: months already in the ledger.

    sync_nse_prices appends any newer session without checking the ones before it, and a frozen month is never
    rewritten: a 31 Dec that failed to download, with 1 Jan on file, was struck out of December (and the January
    fill) by a freeze that ran before the 14-day look-back fetched it again. A year NSE's list does not cover is not
    judged. Over the two-year file (Oct 2024 to Dec 2026) the calendar expected 475 sessions and the file lacked none."""
    from src.loaders.nse_calendar import covers, not_a_session

    have = set(pd.DatetimeIndex(index).normalize())
    current = pd.Period(pd.Timestamp(as_of), freq="M")
    out: dict[str, list[str]] = {}
    for k in range(1, months + 1):
        month = current - k
        if month < start or str(month) in skip or not covers(month.year):
            continue
        days = pd.bdate_range(month.start_time, month.end_time)
        lacking = [d.date().isoformat() for d in days if not not_a_session(d.date()) and d not in have]
        if lacking:
            out[str(month)] = lacking
    return out


def whole_until(closes: pd.DataFrame) -> pd.Timestamp:
    """The share file's own last session for a list: the last one nearly all its shares have a close of (S466).

    Not its last row: when Screener stops a walk partway the smaller companies, fetched last, have no close there (S311).
    Not each share's last close: a suspended share, or one that left, is a share in twenty at most, and holds no month back.
    The thinnest session of 2026 had 98.5% of a list's shares (30 October, the Ultra Nano Cap)."""
    held = closes.notna().sum(axis=1)
    return pd.Timestamp(closes.index[held >= 0.95 * held.rolling(21, min_periods=1).max()][-1])


def late_closes(files: dict[str, tuple[pd.Timestamp, list[str]]], membership: dict | None, index: pd.DatetimeIndex,
                start: pd.Period, months: int, skip: set[str] | frozenset[str] = frozenset(),
                until: pd.Period | None = None) -> list[str]:
    """Why a month may not be written yet: some members' closes come from one price file alone, and it ends before the
    month's last session (S466). A line for each month and file; nothing when every file is there.

    `files`: {a file's name: (its last session, the shares no other file prices)}. Asked of the members the month was ranked
    on and of the next month's, whose portfolio is bought at that last close. `skip`: months in the ledger; `until`: the
    last month the list may hold. In a play of 1 Feb 2027 with a share file that ended 28 January, the Ultra Nano Cap's
    January was written for good with 61 members at their closes of the 28th (+1.16% for +1.00%)."""
    out = []
    for month in (start + k for k in range(months)):
        last = index[index <= month.end_time][-1]
        late = {name: (end, set(alone)) for name, (end, alone) in files.items() if alone and end < last}
        if not late or str(month) in skip or (until is not None and month > until):
            continue
        days = [rebalance_calendar.signal_day(m, index) for m in (month - 1, month)]
        members = {s for d in days if membership and d is not None for s in
                   membership_mod.members_on(membership, rebalance_calendar.member_day(d), canonical=True) or ()}
        for name, (end, alone) in late.items():
            waiting = alone & members if membership else alone
            if waiting:
                out.append(f"{month}: {len(waiting)} member(s) are priced from {name} alone, and it ends {end:%d %b %Y}, "
                           f"before the month's last session ({last:%d %b %Y})")
    return out


def _gaps(adj_close, membership, start: pd.Period, months: int, frozen: set[str],
          live: pd.Period | None) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """({signal day: members without a close} of the worked-out months, the same of the live ones), frozen months apart.

    A live month waits until every member is priced; a month worked out afterwards (before `live`, systems.recorded_from) has
    nothing to wait for, so its gaps are named and it is made. RELINFRA traded on Mondays only from 22 Dec 2025 to 30 Jan
    2026: the exchange itself has no close of it on two of the Nifty 500's signal days (S446)."""
    every = {str(start + k) for k in range(months)}
    worked = {m for m in every if live is not None and pd.Period(m, freq="M") < live}
    named = unpriced_members(adj_close, membership, start, months, skip=frozen | (every - worked)) if worked else {}
    return named, unpriced_members(adj_close, membership, start, months, skip=frozen | worked)


def _no_evidence(system: str, ledger: dict, start: pd.Period, months: int, archive_dir: str | None) -> str | None:
    """Why the next month of a system with a date in `systems.recorded_from` (the Nifty 500, S446) is not struck: nothing holds
    the portfolio formed when it was decided. None for every other system, whose runs say "not compared" and go on.

    Without this the scheduled job would start the Nifty 500's record by itself, or strike January 2027 on a portfolio formed
    in February. The first write is one run by hand (--force --note, docs/archive/S446_NIFTY_500/REHEARSAL.md)."""
    held = ledger.get("months") or {}
    new = [str(start + k) for k in range(months) if str(start + k) not in held]
    if systems.recorded_from(system) is None or not new:
        return None
    before = str(pd.Period(new[0], freq="M") - 1)
    if before not in held:
        return f"{before} is not in the record; its first write is made by hand, once, with --force --note"
    if not held[before].get("freeze_revision"):
        return f"{before} was written without its evidence file, so the portfolio formed then is not known"
    if archive_dir and not (Path(archive_dir) / f"freeze_{system}_{before}.zip").exists():
        return f"the evidence file of {before} is not in {archive_dir}, so the portfolio formed then is not known"
    return None


def _late_list(system: str, membership: dict | None, index: pd.DatetimeIndex, start: pd.Period, months: int,
               frozen: set[str]) -> str | None:
    """Why a live portfolio of the Nifty 500 may not be locked: NSE's list changed after the night that decided it, and no
    notice on record says so. The portfolio shown that night and the one the record buys would be two (S446, PLAN.md 1.6).

    Asked of each month to strike and of the one being formed. A change with its notice, or one that
    data/reference/membership_accepted.json accepts by name, passes: the list was the same on both days, or a person looked."""
    live = systems.recorded_from(system)
    if live is None or not membership:
        return None
    from scripts.update_membership_history import accepted_change
    dates = index_notices.change_dates(index_notices.load_for(index_notices.NIFTY_500, index_notices.TOTAL_MARKET_LEDGER))
    for month in (start + k for k in range(months)):
        signal = rebalance_calendar.signal_day(month - 1, index)
        if month < live or str(month) in frozen or signal is None:
            continue
        day = rebalance_calendar.member_day(signal)
        then, now = (membership_mod.members_on(membership, d, canonical=True) or set() for d in (signal, day))
        def told(name: str, how: str, after=f"{signal:%Y-%m-%d}", to=f"{day:%Y-%m-%d}") -> bool:
            return after < dates.get((name, how), "") <= to
        added = sorted(s for s in now - then if not told(s, "added"))
        removed = sorted(s for s in then - now if not told(s, "removed"))
        if (added or removed) and not accepted_change(index_notices.NIFTY_500, added, removed):
            return (f"NSE's list changed after the signal night of {signal:%d %b %Y} with no notice on record "
                    f"({', '.join(added) or 'none'} in, {', '.join(removed) or 'none'} out), so the portfolio of {month:%B %Y} "
                    "is not the one shown that night")
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--system", default=SYSTEM_750, choices=list(RUN))
    ap.add_argument("--shadow", nargs="?", const=True, default=False,
                    help="a shadow record instead of the live one: alone, the Recommendation "
                         f"(750, from Nov 2026); or one of: {', '.join(SHADOWS)}")
    ap.add_argument("--ledger", default=None,
                    help="defaults to the system's own ledger")
    ap.add_argument("--indices", nargs="+", default=["NIFTY TOTAL MARKET"])
    ap.add_argument(
        "--period",
        default="5y",
        help="Benchmark history to read. Must cover inception plus a 12-month "
        "formation window before it.",
    )
    ap.add_argument("--prices", choices=["screener", "nse"], default="screener",
                    help="price basis: screener (Screener's closes, NSE's where it has none; "
                    "the default for every system) or nse (NSE closes as published, "
                    "data/nse_prices). No Yahoo basis since 2026-10-02.")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--note",
        default="",
        help="Why a --force rebuild was done; stored in the ledger's `rebuilds` log.",
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="Rewrite months already recorded. This destroys the record's "
        "immutability guarantee; use only for a deliberate rebuild.",
    )
    ap.add_argument(
        "--no-archive",
        action="store_true",
        help="Freeze without publishing the month's evidence bundle to R2 (a local "
        "run with no R2 credentials). The month is recorded with no freeze_revision. "
        "Never used by the scheduled job (S185).",
    )
    ap.add_argument(
        "--archive-dir",
        default=None,
        help="Freeze with each month's evidence bundle written to this folder, not R2 (S278's "
        "rehearsals, in a sandbox checkout). The row names the bundle's sha256, so "
        "replay_frozen_month --bundle checks it. Never used by a scheduled job.",
    )
    args = ap.parse_args()
    if args.archive_dir and args.no_archive:
        ap.error("--archive-dir and --no-archive: choose one")

    system, ledger_file, start, cfg = record_setup(args.system, args.shadow, args.ledger)
    book = SHADOWS[_shadow_key(args.shadow)] if args.shadow else None
    print(f"→ system: {system}{f' (shadow record: {book.name})' if book else ''} · ledger {ledger_file} "
          f"· inception {start}")

    core: list[str] = []
    if system != SYSTEM_NANO:
        print(f"→ universe: {args.indices}")
        idx_info = fetch_indices_data(args.indices)
        core = idx_info["Symbol"].unique().tolist() if not idx_info.empty else []
    extra: list[str] = []
    if system != SYSTEM_750:
        listed = xl.added_list(system)
        if system == SYSTEM_500:
            # Its own 500, not the 750 they are part of: a wider frame moved January to August 2026 by up to 1.4 points
            # a month (docs/archive/S446_NIFTY_500/PLAN.md, 1.4). Without NSE's list the universe is empty: refused below.
            own = set(listed["Symbol"])
            core = [s for s in core if s in own]
        extra = [s for s in listed["Symbol"] if s not in set(core)]
    symbols = core + extra
    if not symbols:
        print("✗ universe is empty; refusing to write a record from no data")
        return 1
    print(f"  {len(symbols)} symbols ({len(core)} in the 750, {len(extra)} "
          f"{'Nano Cap' if system == SYSTEM_1000 else '₹2,000 Cr list'})")

    # Screener's store holds both the 750 and the Nano Cap list; it is the
    # frame's base, and basis_frame below lays NSE under it (owner, 2026-10-02:
    # Screener first, NSE second, no Yahoo).
    # The raw bytes, fetched once: the frame is built from them and the same bytes
    # go into the month's evidence bundle (S185), never a second download that the
    # nightly job may have replaced in between.
    store_bytes, store_source = price_source.fetch_screener_store_bytes()
    try:
        store = pd.read_parquet(io.BytesIO(store_bytes)) if store_bytes else None
    except Exception as exc:  # noqa: BLE001
        print(f"✗ Screener's store is unreadable ({type(exc).__name__}); refusing to freeze")
        return 1
    if store is None or store.empty or not isinstance(store.columns, pd.MultiIndex):
        print(f"✗ Screener's store is unavailable ({store_source}); refusing to freeze months without it")
        return 1
    print(f"  Screener store: {len(store_bytes):,} bytes from {store_source}, "
          f"sha256 {freeze_bundle._sha(store_bytes)[:16]}")
    closes = store.xs("Close", axis=1, level=-1)
    closes.index = pd.DatetimeIndex(closes.index).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    adj_close = closes[[s for s in symbols if s in closes.columns]].astype(float)
    if adj_close.empty:
        print("✗ no Screener closes for this universe")
        return 1
    print(f"  Screener closes for {adj_close.shape[1]} of {len(symbols)} symbols")
    share_file_to = whole_until(adj_close)

    benchmark = fetch_benchmark_history(period=args.period)
    if benchmark.empty:
        print(f"✗ benchmark {BENCHMARK_SYMBOL} unavailable; refusing to record "
              "a strategy return with no benchmark beside it")
        return 1

    as_of = pd.Timestamp(adj_close.index[-1])
    months = months_to_cover(as_of, start)
    print(f"→ data as of {as_of:%d %b %Y}; covering {months} completed months "
          f"back to {start}")
    if months <= 0:
        print("  nothing has closed since inception yet")
        return 0

    # Point-in-time index membership, where we have it. Without this the
    # backtest scores every month against TODAY's constituent list.
    bad = membership_mod.unreadable_reason()
    if bad:
        print(f"✗ {membership_mod.HISTORY_PATH.name} cannot be read ({bad}); refusing to freeze months "
              "scored against today's index list instead of each signal day's (S264 C05-020)")
        return 1
    membership = systems.membership_for(system)
    if membership:
        info = describe(membership)
        print(f"→ membership history: {info['first']} → {info['last']}, "
              f"{info['current_size']} constituents, "
              f"{info['total_churn']} additions/removals recorded")
    else:
        print("→ no membership history; months will use the current universe")

    # The index's former members need prices too, or the record is scored
    # against survivors only (data/former_member_prices.parquet, kept by
    # scripts/sync_former_member_prices.py).
    basis = args.prices   # screener or nse: argparse refuses any other (S264 C07-039)
    # Screener's closes, as on the live ranking (owner, 2026-10-01); NSE's closes as
    # published, adjusted only for splits, bonuses and demergers, fill what Screener
    # lacks. No Yahoo tier since 2 Oct 2026, and the corporate-action log is not
    # applied to these series (actions = [] below).
    nse, info = nse_prices.basis_frame(adj_close, membership, months=months,
                                       screener=store if basis == "screener" else None)
    if nse is None:
        print(f"✗ price basis unavailable ({info.get('why')}); refusing to freeze "
              "months on a different basis under the NSE fingerprint (there is no other "
              "basis: Yahoo was retired on 2 Oct 2026)")
        return 1
    if basis == "screener" and info["basis"] != nse_prices.BASIS_SCREENER:
        print("✗ Screener's store is unavailable; refusing to freeze months on another basis "
              "under the Screener fingerprint (use --prices nse to choose NSE deliberately)")
        return 1
    cfg["prices"] = info["basis"]
    print(f"→ prices: {info['basis']}"
          + (f" ({info.get('share_of_cells_from_screener', 0):.0%} of cells from Screener; NSE only: "
             f"{len(info.get('base_only_names', []))} names)" if info.get("screener") else "")
          + f"; NSE file {info['symbols_priced']} of {info['symbols_wanted']} "
          f"names, sessions to {info['last_session_on_file']} on file "
          f"(frame to {info['frame_last_session']}); from the other source: "
          f"{', '.join(info['other_source_names'] + info['other_source_history']) or 'none'}")
    # A frozen month needs NSE's own closes through its last session, not the other
    # source's moves carried over a gap: refuse a file that lags it by days.
    if pd.Timestamp(info["last_session_on_file"]) < as_of - pd.Timedelta(days=3):
        print(f"✗ the NSE file ends {info['last_session_on_file']}, behind the price data "
              f"({as_of:%Y-%m-%d}); run scripts/sync_nse_prices.py --update first")
        return 1
    # The window is counted back from the frame's end, and NSE's file can be
    # the earlier to reach a new month: its first session of the month may be
    # on file before Screener's store has that bar.
    as_of = pd.Timestamp(nse.index[-1])
    months = months_to_cover(as_of, start)
    print(f"→ NSE sessions through {as_of:%d %b %Y}; covering {months} completed months")
    adj_close, actions = nse, []
    n_before = adj_close.shape[1]
    adj_close = former_members.with_former_members(adj_close, membership)
    unpriceable = [s for s in former_members.unavailable() if s not in adj_close.columns]
    print(f"→ former members priced: {adj_close.shape[1] - n_before} added to the "
          f"{n_before}-stock frame; unpriceable: "
          f"{', '.join(unpriceable) or 'none'}")

    # S309 (L1): a benchmark behind the prices cuts the backtest short, and the month it drops was skipped in silence.
    # A month already in the ledger is the record: not this run's to drop (as for L11 below).
    in_ledger = set() if args.force else set(load_ledger(ledger_file, start).get("months") or {})
    cut = months_cut_by_benchmark(as_of, benchmark, start, skip=in_ledger)
    if cut:
        print(f"✗ the benchmark ends {pd.Timestamp(benchmark.dropna().index.max()):%d %b %Y}, behind the prices "
              f"({as_of:%d %b %Y}): {cut} completed month(s) would not be frozen. Refusing; the daily sync's benchmark "
              "step brings data/benchmarks.csv up, and the next scheduled freeze run tries again")
        return 1
    # S309 (L11): every NSE session of a month this run would freeze must be in the frame.
    lacking = missing_sessions(adj_close.index, as_of, start, months, skip=in_ledger)
    if lacking:
        for month, days in lacking.items():
            print(f"✗ {month}: NSE session(s) {', '.join(days)} not in the price frame")
        print("✗ refusing to freeze a month without all its sessions (a frozen month is never rewritten); the next "
              "NSE price update reads the last 14 days again, and the next scheduled freeze run tries again")
        return 1
    # S466: nor while some members' closes, held by one file alone, do not reach the month's last session.
    late_files = late_closes({
        "the share file": (share_file_to, info.get("screener_only_names", []) + info["other_source_names"]),
        "NSE's file": (pd.Timestamp(info["last_session_on_file"]), info.get("base_only_names", [])),
    }, membership, pd.DatetimeIndex(adj_close.index), start, months, skip=in_ledger, until=systems.last_month(system))
    if late_files:
        print("\n".join(f"✗ {line}" for line in late_files))
        print("✗ refusing to freeze a month on closes of an earlier day; the next scheduled freeze run tries again")
        return 1

    unproven = None if args.force or book else _no_evidence(system, load_ledger(ledger_file, start), start, months, args.archive_dir)
    if unproven:
        print(f"✗ refusing to freeze the {SYSTEM_NAMES[system]}: {unproven}")
        return 1

    # The Nifty 1000's ~250 extra members are still being priced (S175): a month is
    # frozen only when every member of its signal close has a close that day, so a
    # book is never formed from the part of the index we happen to hold.
    # The Nifty 500's are all in the 750, and a member without a close was left out of it in silence (S446): the same.
    if system in (SYSTEM_1000, SYSTEM_500):
        # Only the months this run will freeze: a past month already in the ledger is
        # the record, and a close lost from it later must not block every new month.
        frozen = set() if args.force else set(load_ledger(ledger_file, start).get("months") or {})
        # The Nifty 500's: also the portfolio this freeze forms and its evidence file locks, the month after the last one
        # struck. Else a close missing on 28 January would be found on 1 March, when February is struck (S446).
        forming = months + (system == SYSTEM_500 and any(str(start + k) not in frozen for k in range(months)))
        if forming > months:
            late = _late_list(system, membership, pd.DatetimeIndex(adj_close.index), start, forming, frozen)
            if late:
                print(f"✗ refusing to freeze the {SYSTEM_NAMES[system]}: {late}")
                return 1
        named, gaps = _gaps(adj_close, membership, start, forming, frozen, systems.recorded_from(system))
        for day, names in named.items():
            print(f"  ! {day}: {SYSTEM_NAMES[system]} worked out without {', '.join(names)}: no close that day")
        if gaps:
            for day, names in gaps.items():
                print(f"✗ {day}: {len(names)} {SYSTEM_NAMES[system]} member(s) without a close: "
                      f"{', '.join(names[:20])}{' …' if len(names) > 20 else ''}")
            print(f"✗ refusing to freeze the {SYSTEM_NAMES[system]} until every member is priced")
            return 1

    # Per month: a forward-dated rule (members_only_scoring_from) is part of
    # the fingerprint only of the months it governs (track_record.config_for_month).
    def fingerprint(period):
        return config_fingerprint_for_month(cfg, period)
    print(f"  config fingerprint (current month): {fingerprint(pd.Period(as_of, freq='M'))}")

    # Every argument of this call goes into the month's evidence bundle (S185).
    run_kwargs = run_backtest_kwargs(cfg)
    # Beside the ledger it describes (data/record_books.json for the scheduled job).
    books_path = Path(ledger_file).with_name(freeze_bundle.BOOKS_PATH.name)
    # S185 phase 2 (owner, 10 Dec 2026: "B"): every month with a stored book is held as stored, so the
    # month being frozen forms from the book the record held, not from a replay of every month since
    # inception. A --force rebuild re-strikes its months from the rule, so it takes no pin.
    try:
        pinned = {} if args.force else freeze_bundle.pins(
            freeze_bundle.load_books(books_path).get(freeze_bundle.system_key(ledger_file)),
            (membership or {}).get("aliases"))
    except ValueError as exc:
        print(f"✗ refusing to freeze: {exc}")
        return 1
    run_kwargs["pinned_books"] = pinned or None
    if pinned:
        print(f"→ stored books held as stored (S185 phase 2): {', '.join(pinned)}")
    # The one book that buys nothing from an index (S329): that index's dated list, or no month. A frozen month is
    # never rewritten, so a book struck without the rule would stay in this record under its name.
    no_buy = None
    if cfg.get("no_buy_index"):
        no_buy = index_history(cfg["no_buy_index"])
        if no_buy is None:
            print(f"✗ no dated list of {cfg['no_buy_index']} in {membership_mod.HISTORY_PATH.name}; refusing to freeze "
                  f"{book.name if book else system} without the rule that reads it")
            return 1
        print(f"→ not bought: {cfg['no_buy_index']}, {describe(no_buy)['current_size']} stocks on its latest list")
    # The labels in force at each month's signal: today's, those before a recorded TradingView change (S264
    # C10-047; {} until the first), and nano's NSE sector from the January 2027 book (S226), earlier books kept
    # on the labels they were struck with (model_record.record_cap).
    sector_map, sector_before = record_cap(adj_close.columns, system, cfg)
    try:
        result = run_backtest(
            f"trackrecord_{system}{f'_shadow_{book.key}' if book else ''}_{as_of:%Y%m%d}_{months}",
            adj_close,
            **run_kwargs,
            sector_map=sector_map,
            sector_before=sector_before,
            _benchmark_close=benchmark,
            backtest_months=months,
            _membership=membership,
            _actions=actions,
            _no_buy_list=no_buy,
        )
    except IndexListMissing as exc:
        print(f"✗ refusing to freeze {book.name if book else system}: {exc}, and its rules buy nothing from that index")
        return 1
    if result is None:
        print("✗ backtest produced no result (insufficient history?)")
        return 1

    stats = result["stats"]
    for day in stats.get("pins_changed", []):
        print(f"  ! {day}: today's prices would pick another book than the one stored; the stored book stands")
    pin_refusal = pins_refusal(stats)
    pit_from = stats.get("pit_from")
    print(f"→ survivorship-free rebalances: {stats.get('pit_periods', 0)} of "
          f"{stats.get('pit_periods', 0) + stats.get('current_universe_periods', 0)}"
          + (f", from {pit_from}" if pit_from else ""))

    ledger = load_ledger(ledger_file, start)
    before = len(ledger.get("months", {}))
    prior_months = dict(ledger.get("months", {}))

    # Read-only comparison of both frozen return series. Stored closed months
    # remain authoritative and are never silently rewritten; a red comparison
    # (a drift not accepted) stops a new month being struck below (S92).
    parity = compare_monthly_ledger(
        ledger, result["equity_curve"], result["benchmark"], accepted=load_accepted_drift(system=system)
    )
    counts = parity["counts"]
    print(
        "→ frozen-ledger parity: "
        f"{counts['match']} match, {counts['accepted']} accepted, {counts['drift']} drift, "
        f"{counts['missing_recomputed_period']} missing periods, "
        f"{counts['not_comparable']} not comparable "
        f"(tolerance ±{parity['tolerance']:.4%})"
    )
    for row in parity["rows"]:
        if row["status"] == "drift":
            series = row.get("drifted_series", [])
            details = ", ".join(
                f"{name} {row[f'{name}_stored']:+.2%} → "
                f"{row[f'{name}_recomputed']:+.2%} "
                f"(Δ {row[f'{name}_drift']:+.2%})"
                for name in series
            )
            print(f"  ! drift {row['month']}: {details} — stored value stands")
        elif row["status"] == "missing_recomputed_period":
            print(
                f"  ! missing recomputed data for {row['month']}: "
                f"{', '.join(row['missing_series'])}"
            )
        elif row["status"] == "not_comparable":
            print(f"  ! {row['month']}: ledger row has no comparable returns")

    ledger, added, skipped = finalize_months(
        ledger,
        result["equity_curve"],
        result["benchmark"],
        fingerprint=fingerprint,
        as_of=as_of,
        data_as_of=as_of,
        pit_from=pit_from,
        force=args.force,
        until=systems.last_month(system),
        recorded_from=systems.recorded_from(system),
    )

    if book is not None and book.breadth_rule:
        from src.engine import index_universe as iu
        for line in add_overlay(ledger, added, book, result["equity_curve"], adj_close,
                                iu.index_history(BREADTH_INDEX)):
            print(line)

    # S92 (owner, 7 Nov 2026): no month is struck while the replay disagrees
    # with a frozen month the owner has not accepted. October 2026 was struck
    # on 3 Nov with September already drifting here, on a Screener store that
    # carried BSE closes (S89). A --force rebuild is the deliberate exception.
    refusal = pin_refusal or freeze_refusal(parity)
    aliases = (membership or {}).get("aliases")
    if refusal and not pin_refusal and added and not args.force:
        refusal = _new_book_gate(refusal, parity, result, pinned, added, aliases=aliases,
                                 system=freeze_bundle.system_key(ledger_file), archive_dir=args.archive_dir)
    elif not refusal and added and not args.force:
        # No drift: the new book must still be the one formed at the time (rehearsal 1, 15 Dec 2026: a book
        # moved by a restated close inside its lookback was struck, as no month drifted; owner to confirm).
        moved = _books_formed_then(result, pinned, added, system=freeze_bundle.system_key(ledger_file),
                                   archive_dir=args.archive_dir, prior=prior_months, aliases=aliases, strict=False)
        if moved:
            refusal = f"the new book is not the one formed at the time ({moved})"
    if refusal and added and not args.force:
        print(f"✗ refusing to freeze {', '.join(added)}: {refusal}")
        return 1

    if args.force and added:
        # A rebuild replaces frozen numbers, so the file says so: when, which
        # months, what they were struck under before, and what they are now.
        replaced = sorted({m.get("config") for m in prior_months.values() if m.get("config")})
        ledger.setdefault("rebuilds", []).append({
            "on": datetime.now(UTC).strftime("%Y-%m-%d"),
            "months": added,
            "replaced_configs": replaced,
            # `fingerprint` is per month since the forward-dated rules (audit,
            # 8 Nov 2026: storing the function made the rebuild unwritable).
            "config": sorted({fingerprint(pd.Period(k, freq="M")) for k in added}),
            "prices": cfg["prices"],
            "membership": ("point in time" + (f" from {pit_from}" if pit_from else "")),
            "former_members_unpriceable": unpriceable,
            "previous_values": {k: prior_months[k]["strategy"] for k in added if k in prior_months},
            "note": args.note,
        })
    # One basis for the whole file, or none claimed: a ledger that mixes months struck
    # on different bases must not label them all with one.
    # Each month against its own fingerprint (a set of strings against a set
    # holding the function was always False, so price_basis was always dropped).
    if all(m.get("config") == fingerprint(pd.Period(k, freq="M")) for k, m in ledger["months"].items()):
        ledger["price_basis"] = cfg["prices"]
    else:
        ledger.pop("price_basis", None)
    print(f"→ {before} months on file; {len(added)} added, {len(skipped)} "
          f"already frozen")
    retired = systems.last_month(system)
    if retired is not None and pd.Period(as_of, freq="M") > retired + 1:
        print(f"→ {system} was retired after {retired}; no later month is frozen (S198 (e))")
    for key in added:
        e = ledger["months"][key]
        b = e["benchmark"]
        print(f"  + {key}  strategy {e['strategy']:+.2%}"
              + (f"  bench {b:+.2%}  alpha {e['alpha']:+.2%}" if b is not None else ""))

    if args.dry_run:
        print("→ dry run; nothing written")
        return 0
    books = None
    if added:
        # S185: no month is frozen without its evidence. The bundles are published
        # first; a failure writes nothing (no ledger, no book) and fails the step.
        try:
            books = _archive_months(
                added, ledger, system_key=freeze_bundle.system_key(ledger_file), as_of=as_of,
                frame=adj_close, benchmark=benchmark, membership=membership,
                store_bytes=store_bytes, store_source=store_source, kwargs=run_kwargs,
                sector_map=sector_map, sector_before=sector_before, actions=actions, backtest_months=months, cfg=cfg,
                fingerprint=fingerprint, result=result, force=args.force, no_buy_list=no_buy,
                publish=not args.no_archive, books_path=books_path,
                publisher=freeze_bundle.local_publisher(args.archive_dir) if args.archive_dir else None,
            )
        except Exception as exc:  # noqa: BLE001
            print(f"✗ refusing to freeze {', '.join(added)}: the evidence bundle was not "
                  f"published ({type(exc).__name__}: {exc}); nothing written")
            return 1
    if system == SYSTEM_750 and not book:
        _keep_exposure(result.get("tradebook"), sector_map, sector_before, adj_close.index)
    if not added and not args.force:
        print("→ no new closed months; file untouched")
        return 0

    if books is not None:
        freeze_bundle.save_books(books, books_path)
    save_ledger(ledger, ledger_file)
    s = summary_stats(ledger)
    print(f"✓ wrote {ledger_file}: {s['months']} months, "
          f"{s['first']} → {s['last']}, total {s['total_return']:+.2%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
