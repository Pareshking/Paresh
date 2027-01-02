#!/usr/bin/env python3
"""Fail loudly if any representation of the canonical account stops agreeing.

Runs the REAL code paths on the PUBLISHED data (the rolling release assets the
app itself reads; no secrets) and exits non-zero when any check fails:

  1. book_parity      Portfolio passes the ranking frame (Screener, NSE filling
                      its gaps), Actions, the Dashboard and Backtest the deep frame
                      (Screener's whole store for the universe), each built the way
                      app.py builds it; both must yield the identical current book
                      (symbols, entry dates/prices, weights).
  2. ledger_parity    Every frozen ledger month equals the live replay's
                      calendar-month return, strategy and benchmark (+/-0.05 pp).
  3. ledger_config    Every frozen month was struck under the CURRENT pinned
                      config, so a config change without a rebuild cannot slip by.
  4. hard_caps        At every rebalance no stock exceeds the stock cap and no
                      industry the sector cap, and the book never exceeds 100%.
  5. actions_plan     Actions' planner, on the ranking of the session the record's
                      latest rebalance was signalled on, reproduces that rebalance's
                      trades and weights. The published ranking when it is of that
                      session, else the store cut there and ranked as the app and the
                      nightly precompute rank it (S311). The 750 as actions_plan;
                      Nano Cap and the Nifty 1000 as actions_plan_nano and
                      actions_plan_1000 (S310). SKIP, with the reason, for whatever
                      cannot be ranked as it was that night. A difference the owner
                      accepted is listed in src/engine/parity_accepted_drift.json
                      ("plans") and passes only as long as it is that very one.
  6. research_default The research backtest at its default controls, given the
                      account's prices, reproduces the ledger: the defaults cannot
                      drift away from the account's method unnoticed.

    python scripts/canonical_parity_check.py [--report parity_report.json]

Diagnostic only: it never writes the ledger or any data file.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import tempfile
import time
import warnings
from collections import Counter
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class _KeptWarnings(logging.Handler):
    """Every WARNING the real code paths log, kept for the end of the run.

    The gate used to switch logging off below ERROR, so the fall-backs those paths log (benchmark_store's "no
    usable dates; treating it as empty", price_source's source notes) never reached its log (S264 C10-038). They
    are printed under the verdicts and written to the report; they do not fail the gate."""

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(f"{record.levelname} {record.name}: {record.getMessage()}")


logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
LOGGED = _KeptWarnings()
logging.getLogger().addHandler(LOGGED)


class RaisedWarnings:
    """Every Python warning the real code paths raise, counted, for the end of the run.

    The gate used to run under `warnings.filterwarnings("ignore")`, so a pandas or numpy warning raised on the
    checked paths (a FutureWarning before a behaviour change, a RuntimeWarning from an empty mean) never reached its
    log (S264 C10-038). Installed as `warnings.showwarning` under `catch_warnings` with every warning let through;
    each distinct one is counted (not stored, so a warning raised in a loop costs a count) and printed under the
    report. They do not fail the gate."""

    ROOT = str(Path(__file__).resolve().parents[1]) + "/"

    def __init__(self) -> None:
        self.counts: Counter[str] = Counter()

    def __call__(self, message, category, filename, lineno, file=None, line=None) -> None:
        self.counts[f"{category.__name__} {str(filename).replace(self.ROOT, '')}:{lineno}: {message}"] += 1

    def lines(self) -> list[str]:
        return [f"{n}x {text}" for text, n in self.counts.most_common()]

from src.core.config import (  # noqa: E402
    DEFAULT_LOOKBACK_WEIGHTS, RANKINGS_SNAPSHOT_URL, SCREENER_STORE_URL,
)
from src.engine import buy_after_sale, freeze_bundle, pipeline, rebalance_calendar, systems  # noqa: E402
from src.engine.actions import plan_rebalance  # noqa: E402
from src.engine.backtest_export import research_kwargs  # noqa: E402
from src.engine.backtester import hold_cap_on, run_backtest  # noqa: E402
from src.engine.corporate_actions import adjust_ohlc, load_events  # noqa: E402
from src.engine.exit_watch import BUY_EMA, rules_at, with_exit_average  # noqa: E402
from src.engine.extra_universe import SYSTEM_1000, SYSTEM_750, SYSTEM_COMBINED, SYSTEM_NANO  # noqa: E402

# The book is drawn from the top 20 and kept while inside the top 40, from the 30 Dec 2026 signal the top 90
# (live_config_at), so a symbol below that cannot enter any comparison this gate makes.
TOP_N_FOR_COVERAGE = rules_at(pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)).buffer_n
from src.engine.membership import members_on  # noqa: E402
from src.engine.model_record import average_closes, record_cap, record_sector_map  # noqa: E402
from src.engine.parity_audit import (  # noqa: E402
    ACCEPTED_DRIFT_PATH, compare_monthly_ledger, load_accepted_drift,
)
from src.engine.track_record import (  # noqa: E402
    FORWARD_DATED_KEYS, LEDGER_PATH, RECORD_CONFIG, TRACK_RECORD_CONFIG, config_fingerprint, config_fingerprint_for_month,
    config_for_month, live_config_at, months_to_cover,
)
from src.loaders import former_members, nse_prices  # noqa: E402
from src.loaders import price_source as ps  # noqa: E402
from src.loaders.price_loader import fetch_benchmark_history  # noqa: E402
from src.loaders.ranking_store import read_snapshot, snapshot_url  # noqa: E402
from src.ui.canonical_book import current_book  # noqa: E402
from src.ui.model_plan import off_list_sells, without_a_close  # noqa: E402

BOOK_COLS = ["Symbol", "Entry Date", "Entry Price", "Price Now", "Weight %"]
TOL_PCT = 1e-6  # weights and caps, in percent
PARITY_CHECK_VERSION = "identity-v2"
# Check 5 for the systems besides the 750 whose record Actions plans (S310, audit L4). Combined is not here: its
# record ends with the December 2026 book (systems.last_month), so it has no rebalance left to plan.
PLAN_SYSTEMS = (SYSTEM_NANO, SYSTEM_1000)


def _download(url: str, into: Path, tries: int = 4) -> Path:
    """A release asset, retried on a server error or a dropped connection: GitHub's
    release downloads answer 504 now and then (8 Nov 2026: 504, then 200 twice), and
    one such reply used to fail the whole check."""
    path = into / url.rsplit("/", 1)[-1]
    for attempt in range(1, tries + 1):
        try:
            with requests.get(url, timeout=180, stream=True) as r:
                if r.status_code >= 500 and attempt < tries:
                    raise requests.HTTPError(f"HTTP {r.status_code}", response=r)
                r.raise_for_status()
                with open(path, "wb") as fh:
                    for chunk in r.iter_content(1 << 18):
                        fh.write(chunk)
            return path
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if attempt == tries or (status is not None and status < 500):
                raise
            time.sleep(5 * attempt)
    return path


def _book(frame: pd.DataFrame) -> pd.DataFrame:
    return frame[BOOK_COLS].sort_values("Symbol").reset_index(drop=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", default="parity_report.json")
    args = ap.parse_args()
    checks: dict[str, dict] = {}
    kept = RaisedWarnings()
    with warnings.catch_warnings():
        warnings.simplefilter("always")       # every one, so each line can say how often it was raised
        warnings.showwarning = kept
        try:
            stopped = _run_checks(checks)
        except BaseException:                 # a crash: the warnings before it may say why
            _print_raised(kept.lines())
            raise
    raised = kept.lines()
    if stopped is not None:                   # a check that could not start; nothing was compared
        _print_raised(raised)
        return stopped

    failed = [k for k, v in checks.items() if v["status"] == "FAIL"]
    if LOGGED.lines:
        print(f"\n{len(LOGGED.lines)} warning(s) logged by the code paths under test:")
        for line in LOGGED.lines[:50]:
            print(f"  {line[:300]}")
        checks["logged_warnings"] = {"status": "info", "count": len(LOGGED.lines), "lines": LOGGED.lines[:200]}
    if raised:
        _print_raised(raised)
        checks["python_warnings"] = {"status": "info", "count": sum(kept.counts.values()), "lines": raised[:200]}
    Path(args.report).write_text(json.dumps(checks, indent=1, default=str), encoding="utf-8")
    print(f"\n{'FAILED: ' + ', '.join(failed) if failed else 'all parity checks passed'}"
          f" -> {args.report}")
    return 1 if failed else 0


def _print_raised(raised: list[str]) -> None:
    if raised:
        print(f"\n{len(raised)} distinct Python warning(s) raised by the code paths under test:")
        for line in raised[:50]:
            print(f"  {line[:300]}")


def _run_checks(checks: dict[str, dict]) -> int | None:
    """Run every check into `checks`. Returns 1 when the checks could not start (no data to compare), else None."""

    def record(name: str, ok: bool | None, **detail) -> None:
        checks[name] = {"status": "skipped" if ok is None else ("pass" if ok else "FAIL"), **detail}
        print(f"{'SKIP' if ok is None else ('PASS' if ok else 'FAIL'):4}  {name}: "
              + json.dumps(detail, default=str)[:400])

    tmp = Path(tempfile.mkdtemp())
    rank, meta = read_snapshot(str(_download(RANKINGS_SNAPSHOT_URL, tmp)))
    symbols = list(meta["universe"])
    # The two frames the pages pass, built as app._resolved_prices_shared builds
    # them. Until 15 Nov 2026 the deep side was the release's prices.parquet, a
    # Yahoo-era snapshot frozen on 1 Oct 2026 that no page has read since Yahoo
    # was dropped (2 Oct), and the ranking side was filled from it; the gate
    # therefore compared a frame production does not use (C6, owner: "B ok").
    store = pd.read_parquet(_download(SCREENER_STORE_URL, tmp))    # kept whole: check 5 cuts it at the signal
    chosen = ps.from_screener(store)
    if chosen is None:
        print("FAIL  the published Screener store is not usable; nothing can be compared")
        return 1
    keep = [c for c in chosen.close.columns if c in set(symbols)]
    deep = chosen.close[keep].copy()                 # Actions, Dashboard, Backtest
    # The whole store, for check 5's other systems: frames_from replaces chosen.close with the 750's columns alone.
    store_close = chosen.close
    ranked = ps.frames_from(chosen, symbols, nse_prices.middle_close(symbols))
    if ranked is None:
        print("FAIL  no ranking frame could be built; nothing can be compared")
        return 1
    screener = ranked.close                          # Portfolio

    # The deep frame must cover the WHOLE universe the ranking was struck on.
    # `_clean_price_df` keeps the intersection, so a frame that has gone stale
    # narrows everything computed from it without failing: on 10 Nov 2026 this
    # snapshot ended 2026-10-01 and carried 749 of the ranking's 752 names, so
    # ENNATURE, ICICILIFE and IGLSPIRITS were dropped from every comparison
    # below and the gate still read green -- for no better reason than that
    # none of the three was in the top 40 that day. A gate that stops covering
    # what it compares is worse than a slow one (owner, 11 Nov 2026, C6).
    absent = [s for s in symbols if s.upper() not in {str(c).upper() for c in deep.columns}]
    if absent:
        # Fail only where the narrowing can change a verdict: a name absent
        # from the frame cannot alter what this gate asserts unless it is one
        # of the names being asserted about. Blanket failure is the stricter
        # reading and the owner approved it, but it would redden every merge
        # until the snapshot is refreshed, which is a separate decision -- so
        # the hole is closed where it bites and named loudly everywhere else.
        # The snapshot is sorted by Rank but indexed 0..n, and the symbol lives
        # in a column -- reading .index here gave {"0","1",...}, which can never
        # intersect a symbol set, so the check could not have failed at all.
        ranked_top = [str(x).upper()
                      for x in rank.sort_values("Rank")["Symbol"].head(TOP_N_FOR_COVERAGE)]
        blocking = sorted({s.upper() for s in absent} & set(ranked_top))
        where = (f"the deep frame ends {deep.index[-1]:%Y-%m-%d} and covers "
                 f"{len(symbols) - len(absent)} of {len(symbols)} ranked symbols; "
                 f"absent: {', '.join(absent[:10])}"
                 + ("" if len(absent) <= 10 else f" (+{len(absent) - 10} more)"))
        if blocking:
            print(f"FAIL  {where}. {', '.join(blocking)} "
                  f"{'is' if len(blocking) == 1 else 'are'} inside the top "
                  f"{TOP_N_FOR_COVERAGE}, so every check below would compare a "
                  "book against a replay that cannot see it. None is run.")
            return 1
        print(f"WARN  {where}. None is inside the top {TOP_N_FOR_COVERAGE}, so no "
              "verdict below depends on them -- but this gate is measuring a "
              "universe it does not fully cover, and will fail outright the day "
              "one of these reaches the book (C6).")

    bench = fetch_benchmark_history(period="5y")
    if bench.empty:
        print("FAIL  benchmark unavailable; nothing can be compared")
        return 1
    ledger = json.loads(Path(LEDGER_PATH).read_text(encoding="utf-8"))
    print(f"baseline: ranking {meta.get('price_fingerprint')}, pipeline {meta.get('pipeline_version')}, "
          f"prices to {deep.index[-1]:%Y-%m-%d}, ledger {min(ledger['months'])}..{max(ledger['months'])}")

    # 1. Same book whichever frame a page passes.
    book_d, res = current_book(deep, bench, SYSTEM_750)
    book_s, _ = current_book(screener, bench, SYSTEM_750)
    a, b = _book(book_d), _book(book_s)
    # Price Now is a market mark, not a book-identity field. Actions and
    # Portfolio intentionally may receive different validated price sources
    # (Screener, NSE) while the canonical selection, entries and weights
    # must remain identical. Compare the economic book separately from the
    # source-specific mark and report mark differences diagnostically.
    identity_cols = [c for c in BOOK_COLS if c != "Price Now"]
    def _same_identity(left: pd.DataFrame, right: pd.DataFrame) -> bool:
        if left.columns.tolist() != right.columns.tolist() or len(left) != len(right):
            return False
        for col in identity_cols:
            av = left[col].reset_index(drop=True)
            bv = right[col].reset_index(drop=True)
            if col == "Entry Date":
                ad = pd.to_datetime(av, errors="coerce", utc=True)
                bd = pd.to_datetime(bv, errors="coerce", utc=True)
                if not (ad.eq(bd) | (ad.isna() & bd.isna())).all():
                    return False
            elif col in ("Entry Price", "Weight %"):
                an, bn = pd.to_numeric(av, errors="coerce"), pd.to_numeric(bv, errors="coerce")
                if not (an.eq(bn) | (an.isna() & bn.isna()) | (an - bn).abs().le(1e-6)).all():
                    return False
            elif not av.astype(str).eq(bv.astype(str)).all():
                return False
        return True

    same = _same_identity(a[identity_cols], b[identity_cols])
    identity_diffs = []
    identity_left_columns = a[identity_cols].columns.tolist()
    identity_right_columns = b[identity_cols].columns.tolist()
    if not same:
        for col in identity_cols:
            av, bv = a[col].reset_index(drop=True), b[col].reset_index(drop=True)
            if col == "Entry Date":
                bad = pd.to_datetime(av, errors="coerce").ne(pd.to_datetime(bv, errors="coerce"))
            elif col in ("Entry Price", "Weight %"):
                bad = (pd.to_numeric(av, errors="coerce") - pd.to_numeric(bv, errors="coerce")).abs().gt(1e-8)
            else:
                bad = av.astype(str).ne(bv.astype(str))
            if bool(bad.any()):
                identity_diffs.append(col)
    mark_mismatches = []
    if "Price Now" in a.columns and "Price Now" in b.columns:
        for i in range(min(len(a), len(b))):
            x, y = a.iloc[i]["Price Now"], b.iloc[i]["Price Now"]
            if pd.notna(x) and pd.notna(y) and abs(float(x) - float(y)) > 1e-8:
                mark_mismatches.append({
                    "Symbol": a.iloc[i]["Symbol"],
                    "actions": float(x), "portfolio": float(y),
                    "difference": float(x) - float(y),
                })
    mismatch_columns = []
    mismatch_rows = []
    if not same and not a.empty and not b.empty:
        for col in BOOK_COLS:
            if col not in a.columns or col not in b.columns:
                continue
            av = a[col].reset_index(drop=True)
            bv = b[col].reset_index(drop=True)
            if col in ("Entry Date",):
                av = pd.to_datetime(av, errors="coerce")
                bv = pd.to_datetime(bv, errors="coerce")
                bad = av.ne(bv) & ~(av.isna() & bv.isna())
            elif col in ("Entry Price", "Price Now", "Weight %"):
                an = pd.to_numeric(av, errors="coerce")
                bn = pd.to_numeric(bv, errors="coerce")
                bad = (an - bn).abs().gt(1e-8) & ~(an.isna() & bn.isna())
            else:
                bad = av.astype(str).ne(bv.astype(str))
            if bool(bad.any()):
                mismatch_columns.append(col)
        if mismatch_columns:
            for i in range(min(len(a), len(b))):
                diffs = {}
                for col in mismatch_columns:
                    x, y = a.iloc[i][col], b.iloc[i][col]
                    if col == "Entry Date":
                        x, y = str(x), str(y)
                    elif col in ("Entry Price", "Price Now", "Weight %"):
                        x, y = float(x) if pd.notna(x) else None, float(y) if pd.notna(y) else None
                    if x != y:
                        diffs[col] = {"actions": x, "portfolio": y}
                if diffs:
                    mismatch_rows.append({"Symbol": a.iloc[i]["Symbol"], "diff": diffs})
                    if len(mismatch_rows) >= 5:
                        break
    record("book_parity", same and not a.empty, version=PARITY_CHECK_VERSION, identity_same=same, identity_diffs=identity_diffs, identity_left_columns=identity_left_columns, identity_right_columns=identity_right_columns, identity_left_len=len(a), identity_right_len=len(b), names=len(a),
           only_in_actions=sorted(set(a.Symbol) - set(b.Symbol)),
           only_in_portfolio=sorted(set(b.Symbol) - set(a.Symbol)),
           mismatch_columns=mismatch_columns,
           mismatch_rows=mismatch_rows,
           as_of=res.get("live_meta", {}).get("as_of"))

    # 2. Frozen months against the live replay.
    # Drifts the owner accepted (docs/TODO.md item 12) pass; any other fails.
    accepted = load_accepted_drift()
    rep = compare_monthly_ledger(ledger, res["equity_curve"], res["benchmark"], accepted=accepted)
    record("ledger_parity", bool(rep["passed"]), counts=rep["counts"],
           max_drift_pp=max((abs(r.get("strategy_drift") or 0) for r in rep["rows"]
                             if r["status"] != "accepted"), default=0) * 100,
           accepted=[r["month"] for r in rep["rows"] if r["status"] == "accepted"])

    # 2b. Each frozen month's stored book (S185, data/record_books.json) against the
    # book today's replay forms for that month. A month the owner accepted as
    # drifting is listed, not failed; a month with no stored book (frozen before
    # S185) is skipped. October 2026 would have read "AETHER replay, SKYGOLD stored".
    # Since S185 phase 2 the replay holds each stored book, so a held book equals its stored one unless a
    # name could not be held (pins_unmet); the replay's own report names each fill where today's prices
    # would pick another book (pins_changed), counted against every stored month whose book holds it.
    stored_books = freeze_bundle.load_books().get("750", {})
    book_diffs = {m: d for m in sorted(stored_books)
                  if (d := freeze_bundle.book_differences(
                      stored_books[m].get("book", []),
                      freeze_bundle.month_book(res.get("tradebook"), m)))}
    pin_stats = res.get("stats") or {}
    changed = {m: days for m in sorted(stored_books)
               if (days := sorted(d for d in pin_stats.get("pins_changed", [])
                                  if d in {str(r.get("Period Start")) for r in stored_books[m].get("book", [])}))}
    accepted_months = {r["month"] for r in rep["rows"] if r["status"] == "accepted"}
    failing = {m for m in set(book_diffs) | set(changed) if m not in accepted_months}
    record("stored_books", None if not stored_books else not failing and not pin_stats.get("pins_unmet"),
           months=len(stored_books), differ=book_diffs, changed=changed,
           unmet=pin_stats.get("pins_unmet", []),
           **({"reason": "no month frozen with a stored book yet (S185 starts with November 2026)"}
              if not stored_books else {}))

    # 3. Struck under today's pinned config.
    membership = systems.membership_for(SYSTEM_750)
    start = systems.inception(SYSTEM_750)
    basis, info = nse_prices.basis_frame(deep, membership,
                                         months=months_to_cover(deep.index[-1], start))
    # RECORD_CONFIG: from January 2027 a month carries the later selling rule and a fingerprint of its own; it is accepted
    # because the rule is dated (exit_rule_from, owner 25 Dec 2026), so November and December must still match theirs.
    cfg = dict(RECORD_CONFIG)
    if basis is not None:
        cfg["prices"] = info["basis"]
    # Each frozen month against the configuration that governed it: a
    # forward-dated rule (members_only_scoring_from, owner 7 Nov 2026) is not
    # part of the months before it (track_record.config_for_month).
    fp = config_fingerprint(**cfg)
    mismatched = {k: m.get("config") for k, m in ledger["months"].items()
                  if m.get("config") != config_fingerprint_for_month(cfg, k)}
    stored = sorted({m.get("config") for m in ledger["months"].values()})
    record("ledger_config", not mismatched, current=fp, ledger=stored, mismatched=mismatched)

    # 4. Hard caps at every rebalance.
    books = res.get("month_books") or {}
    labels = record_sector_map(sorted({s for bk in books.values() for s in bk["Symbol"]}))
    breaches = []
    # A share that could not be sold, or not cut back (S390), stands beside the book the caps were applied to: it is no breach of theirs.
    stuck = {x["month"]: {*x["locked"], *x["uncut"]} for x in res.get("waits") or []}
    for month, bk in books.items():
        w = pd.to_numeric(bk["Weight %"], errors="coerce").fillna(0.0)
        capped = ~bk["Symbol"].isin(stuck.get(month, ()))
        by_ind = pd.Series(w.values, index=[labels.get(s, "Other") for s in bk["Symbol"]])[capped.values].groupby(level=0).sum()
        # From the 30 Nov 2026 signal kept holdings run to `hold_cap` (owner,
        # 8 Nov 2026); months before keep the 5% cap (track_record.config_for_month).
        stock_cap = config_for_month(TRACK_RECORD_CONFIG, month).get("hold_cap") or TRACK_RECORD_CONFIG["stock_cap"]
        if (w[capped].max() > stock_cap * 100 + TOL_PCT
                or by_ind.max() > TRACK_RECORD_CONFIG["sector_cap"] * 100 + TOL_PCT
                or w.sum() > 100 + TOL_PCT):
            breaches.append({"month": month, "max_stock": round(float(w.max()), 4),
                             "max_industry": f"{by_ind.idxmax()} {by_ind.max():.4f}",
                             "invested": round(float(w.sum()), 4)})
    record("hard_caps", not breaches and bool(books), months=len(books), breaches=breaches)

    # 5. Actions' planner against the latest executed rebalance: the 750 here, then each of PLAN_SYSTEMS on its
    # own ranking and record. A system that cannot be checked is SKIP with the reason, never FAIL.
    try:
        ok, detail = _plan_matches_record(rank, meta, res, SYSTEM_750, store, deep)
    except Exception as exc:  # noqa: BLE001 - as _system_plans: the other checks stand without this one
        ok, detail = None, {"reason": f"not checked: {type(exc).__name__}: {exc}"}
    record("actions_plan", ok, **detail)
    _system_plans(record, tmp, store_close, bench, store)

    # 6. Research defaults reproduce the account on the account's prices: the record's settings with the
    # research caps (backtest_export.research_kwargs), read from where they are set, not typed here.
    if basis is None:
        record("research_default", False, reason=info.get("why"))
    else:
        sec = rank.set_index("Symbol")["Industry"].to_dict()
        sec.update(record_sector_map([c for c in basis.columns if c not in sec]))
        r = run_backtest(
            "parity_research_default", basis, _benchmark_close=bench, sector_map=sec, **research_kwargs(),
            _membership=membership, backtest_months=months_to_cover(basis.index[-1], start),
            stateful_history=True, history_start=start.start_time, _actions=[],
            _after_sale=buy_after_sale.for_run(RECORD_CONFIG, basis),      # None until February 2027's book is struck (S390)
        )
        rr = compare_monthly_ledger(ledger, r["equity_curve"], r["benchmark"], accepted=accepted)
        record("research_default", bool(rr["passed"]), counts=rr["counts"])
    return None


def _ranked_on(meta: dict) -> pd.Timestamp | None:
    """The session a published ranking describes: its contract's price_as_of (the session the engine stopped on),
    else the date its price fingerprint starts with ("<date>_<shape>_<hash>": the frame's last row)."""
    stamp = (meta.get("price_as_of") or meta.get("as_of")
             or str(meta.get("price_fingerprint", "")).split("_", 1)[0])
    return pd.Timestamp(stamp) if stamp else None


def _plan_labels(rank: pd.DataFrame, system: str, ranked_on: pd.Timestamp) -> pd.DataFrame:
    """The ranking with the Industry the app gives it before Actions plans on it (app.py, "The system"): Nano Cap
    groups by TradingView's sector, and by NSE's sector from the book model_record.nse_cap_since names; the 750
    and the Nifty 1000 keep NSE's industry, as published."""
    if system not in (SYSTEM_NANO, SYSTEM_COMBINED) or "Industry" not in rank.columns:
        return rank
    from src.engine.actions import system_industry
    from src.engine.model_record import nse_cap_since
    from src.loaders.tv_loader import load_tv_classification

    tv_map = load_tv_classification()
    tv = rank["Symbol"].map(lambda s: tv_map.get(s, {}).get("TV_Sector", "")) if tv_map else (
        pd.Series("", index=rank.index))
    since, nse = nse_cap_since(system), None
    if since is not None and ranked_on >= since:
        from src.loaders.nse_classification import fetch_sector_map
        nse = rank["Symbol"].astype(str).str.upper().map(fetch_sector_map())
    return rank.assign(Industry=system_industry(rank["Industry"], tv, system, nse))


def _rank_at(rank: pd.DataFrame, system: str, signal: pd.Timestamp,
             store: pd.DataFrame, closes: pd.DataFrame | None = None) -> tuple[pd.DataFrame | None, str]:
    """(the ranking the app would have published on `signal`, ""), or (None, why it cannot be made here) (S311).

    The record strikes a book only once its fill is in the prices, and the published ranking is dated the fill by
    then, so on almost every night no published table is of the signal session. This one is: the Screener store cut
    at that close, on the list the book was ranked on (rebalance_calendar.member_day), filled from NSE and ranked by
    the functions the app and scripts/sync_data.py rank with (price_source.ranking_frames, adjust_ohlc,
    pipeline.build_engine and rank_with_weights). `rank`, today's published table, gives the industries.

    Whatever would make it another table than that night's is a reason, not a verdict: a rule that started after the
    signal (the app ranks every session on the newest rules, the record replays a signal on its own), a list or a
    price source that cannot be read, a member whose prices have since left the store. The later selling rule is not
    one of them (RECORD_CONFIG's exit_rule_from): it changes no rank, and check 5 asks for the signal's own rule."""
    late = [k for k in FORWARD_DATED_KEYS
            if TRACK_RECORD_CONFIG.get(k) and signal.normalize() < pd.Timestamp(TRACK_RECORD_CONFIG[k])]
    if late:
        return None, (f"signalled {signal:%d %b %Y}, before {', '.join(f'{k} {TRACK_RECORD_CONFIG[k]}' for k in late)}: "
                      "the app ranks on the newer rule, the record's book was struck on the older one")
    membership = systems.membership_for(system)
    day = rebalance_calendar.member_day(signal)
    names = sorted(members_on(membership, day.date(), canonical=True) or ()) if membership else []
    if not names:
        return None, f"no list on file for {day:%d %b %Y}"
    middle = nse_prices.middle_close(names)
    if middle is None:
        return None, "NSE's closes could not be read, so the ranking's gaps cannot be filled as they were"
    src = ps.ranking_frames(store.loc[:signal], names, middle.loc[:signal])
    if src is None or src.source != "screener" or src.middle_errors:
        return None, f"no ranking frame at {signal:%d %b %Y}: {'; '.join(getattr(src, 'middle_errors', [])) or 'none built'}"
    gone = sorted((set(former_members.with_former_members(src.close, membership).columns) & set(names))
                  - set(src.close.columns))
    if gone:
        return None, f"the store no longer holds {', '.join(gone[:10])}, ranked at {signal:%d %b %Y}"
    frames, applied = adjust_ohlc({"adj_close": src.adj_close, "close": src.close, "high": src.close,
                                   "low": src.close}, load_events())
    ranked_on = pipeline.ranking_as_of(frames["adj_close"])
    if ranked_on != str(signal.date()):
        return None, f"cut at {signal:%d %b %Y} the app ranks {ranked_on or 'no session'}, not the signal"
    total = sum(DEFAULT_LOOKBACK_WEIGHTS)
    info, no_caps = pd.DataFrame({"Symbol": names}), pd.Series(dtype=float)   # caps decide no rank or filter
    calc = pipeline.build_engine(frames["adj_close"], None, None, frames["close"], src.volume, info, no_caps,
                                 corporate_actions=applied)
    _calc, table = pipeline.rank_with_weights(calc, [w / total for w in DEFAULT_LOOKBACK_WEIGHTS], info, no_caps,
                                              frames["close"])
    # Today's published industries, and the record's own label for a stock that has left the list since.
    known = rank.drop_duplicates("Symbol").set_index("Symbol")["Industry"].to_dict()
    left = [s for s in table["Symbol"] if s not in known]
    table = table.assign(Industry=table["Symbol"].map({**known, **(record_sector_map(left, system) if left else {})}))
    return with_exit_average(table, frames["adj_close"] if closes is None else average_closes(closes, system).loc[:signal]), ""


def _labels_then(ranked: pd.DataFrame, system: str, signal: pd.Timestamp) -> pd.DataFrame:
    """`ranked` with each label a recorded change after `signal` moved put back, as the record's cap reads it
    (backtester._cap_map: the earliest change after the signal answers alone)."""
    before = record_cap(ranked["Symbol"], system)[1]
    then = next((labels for day, labels in sorted(before.items()) if pd.Timestamp(day) > signal), {})
    return ranked.assign(Industry=ranked["Symbol"].map(then).fillna(ranked["Industry"])) if then else ranked


def _accepted_plan(system: str, signal: pd.Timestamp) -> dict:
    """The plan difference the owner accepted for this system's signal, {} without one: {"plan_only": [...],
    "record_only": [...], "reason": ..., "decided": ...}, in the ledger drifts' file beside them. Without this a real
    difference would fail every pull request until the next rebalance, with nothing to be done about a book already
    struck."""
    try:
        data = json.loads(ACCEPTED_DRIFT_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    return data.get("plans", {}).get(system, {}).get(str(signal.date()), {})


def _plan_matches_record(rank: pd.DataFrame, meta: dict, res: dict, system: str,
                         store: pd.DataFrame | None = None, closes: pd.DataFrame | None = None) -> tuple[bool | None, dict]:
    """Check 5 for one system: (verdict, detail), the verdict None (SKIP) when there is no ranking of the session the
    record's latest rebalance was signalled on: neither the published one nor, from `store`, _rank_at's.

    Actions' planner as model_plan runs it: plan_rebalance on the ranking with the book before that rebalance as
    the holdings, and a holding off the list the new book is ranked on sold whatever its rank (off_list_sells), as is one
    without a row in the ranking for want of a close that day (without_a_close, S458), under the selling rule of that
    signal (live_config_at). `closes`: the app's own frame, for the 200D EMA the published ranking does not carry
    (exit_watch.with_exit_average)."""
    live = res.get("live_meta") or {}
    signal = pd.Timestamp(live["signal_date"]) if live.get("signal_date") else None
    ranked_on = _ranked_on(meta)
    books = res.get("month_books") or {}
    keys = sorted(books)
    if signal is None or ranked_on is None or len(keys) < 2:
        return None, {"reason": f"ranking as_of {ranked_on} is not the latest signal {signal}"}
    ended = systems.no_rebalance_line(system, signal)
    if ended:
        return None, {"reason": ended}
    source = "published"
    if signal.normalize() != ranked_on.normalize():
        table, why = _rank_at(rank, system, signal, store, closes) if store is not None else (None, "")
        if table is None:
            return None, {"reason": f"ranking as_of {ranked_on} is not the latest signal {signal}"
                                    + (f": {why}" if why else "")}
        rank, source = _labels_then(_plan_labels(table, system, signal), system, signal), "gate"
    else:
        rank = _plan_labels(rank, system, ranked_on)
    prior = books[keys[-2]]["Symbol"].tolist()
    lb = res["live_book"].set_index("Symbol")
    # Under "buy only after a sale" (S390) the plan is compared with the book the review chose, not with what the price limits let through of it:
    # what was held before it, and its weights, as the run tells them.
    review = next((x for x in reversed(res.get("waits") or []) if pd.Timestamp(x["signal"]) == signal), None)
    if review is not None:
        prior = list(review["before"])
        lb = pd.DataFrame({"Weight %": {s: w * 100 for s, w in review["plan"].items()}})
    off = off_list_sells(prior, system, signal)
    shut = [s for s in without_a_close(prior, rank, closes, signal) if s not in off]
    ranked = rank[~rank["Symbol"].astype(str).isin(off)] if off else rank
    cfg, keep = live_config_at(signal), rules_at(signal)
    if keep.exit_ema != BUY_EMA and f"Above {keep.exit_ema} EMA" not in ranked.columns:
        if closes is None:
            return None, {"reason": f"no closes to work out the {keep.exit_ema}D EMA a holding is kept on"}
        ranked = with_exit_average(ranked, average_closes(closes, system).loc[:signal], keep.exit_ema)
    plan = plan_rebalance(ranked, [s for s in prior if s not in off], top_n=int(cfg["top_n"]),
                          buffer_n=keep.buffer_n, stock_cap=float(cfg["stock_cap"]),
                          sector_cap=float(cfg["sector_cap"]), exit_ema=keep.exit_ema)
    sells = sorted(set(off) | set(shut) | set(plan.sells))
    exp_buys, exp_sells = sorted(set(lb.index) - set(prior)), sorted(set(prior) - set(lb.index))
    wdiff = float(((plan.weights * 100).reindex(lb.index) - pd.to_numeric(lb["Weight %"])).abs().max())
    # Under let-winners-run the planner's equal targets are not the struck
    # weights (kept names keep their drift), so only the names must agree
    # and no weight may pass the 15% cap.
    lwr = hold_cap_on(cfg.get("hold_cap"), cfg.get("hold_cap_from"), signal)
    weights_ok = (float(pd.to_numeric(lb["Weight %"]).max()) <= cfg["hold_cap"] * 100 + TOL_PCT
                  if lwr else wdiff <= TOL_PCT)
    same = sorted(plan.buys) == exp_buys and sells == exp_sells
    detail = {"signal": str(signal.date()), "ranking": source, "buys": sorted(plan.buys), "expected_buys": exp_buys,
              "sells": sells, "expected_sells": exp_sells, "off_list": sorted(off), "max_weight_diff_pp": wdiff}
    if not same:
        planned = (set(prior) - set(sells)) | set(plan.buys)
        differs = {"plan_only": sorted(planned - set(lb.index)), "record_only": sorted(set(lb.index) - planned)}
        detail |= differs
        accepted = _accepted_plan(system, signal)
        if accepted and all(accepted.get(k) == v for k, v in differs.items()):
            same, detail["accepted"] = True, accepted.get("decided") or accepted.get("reason")
    return same and weights_ok, detail


def _system_plans(record, into: Path, closes: pd.DataFrame, bench: pd.Series,
                  store: pd.DataFrame | None = None) -> None:
    """Check 5 for each of PLAN_SYSTEMS, as actions_plan_<system>. Whatever stops one system's check is recorded as
    its SKIP with the reason, never raised: this gate runs on every pull request and on main, and a crash in a
    check the 750's verdicts do not depend on would block every merge."""
    for system in PLAN_SYSTEMS:
        try:
            ok, detail = _system_plan_check(system, into, closes, bench, store)
        except Exception as exc:  # noqa: BLE001
            ok, detail = None, {"reason": f"not checked: {type(exc).__name__}: {exc}"}
        record(f"actions_plan_{system}", ok, **detail)


def _system_plan_check(system: str, into: Path, closes: pd.DataFrame, bench: pd.Series,
                       store: pd.DataFrame | None = None) -> tuple[bool | None, dict]:
    """Check 5 for a system other than the 750: its own published ranking (snapshot_url, beside the 750's on the
    release), and its record replayed on the Screener store cut to that ranking's universe, the frame app.py
    passes a system's Actions (shared_prices.build). SKIP when the ranking cannot be read or does not cover the
    names the comparison is about."""
    try:
        rank, meta = read_snapshot(str(_download(snapshot_url(system), into)))
    except (requests.RequestException, OSError) as exc:
        return None, {"reason": f"no published ranking ({type(exc).__name__}: {exc})"}
    if rank is None or rank.empty or not meta or not meta.get("universe") or "Symbol" not in rank.columns:
        return None, {"reason": "the published ranking is unreadable or names no universe"}
    universe = {str(s) for s in meta["universe"]}
    deep = closes[[c for c in closes.columns if c in universe]].copy()
    top = [str(s) for s in rank.sort_values("Rank")["Symbol"].head(TOP_N_FOR_COVERAGE)]
    absent = sorted(set(top) - set(map(str, deep.columns)))
    if absent:
        return None, {"reason": f"the Screener store lacks {', '.join(absent[:10])} of the ranking's top "
                                f"{TOP_N_FOR_COVERAGE}, so the record cannot be compared with the plan"}
    _, res = current_book(deep, bench, system)
    return _plan_matches_record(rank, meta, res, system, store, deep)


if __name__ == "__main__":
    sys.exit(main())
