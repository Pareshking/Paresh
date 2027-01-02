"""The evidence behind each frozen month (S185, owner 22 Nov 2026).

A frozen month used to be reproducible only while the price data that struck it
was still the data the app reads. October 2026 showed what that costs: the
Screener store carried BSE closes for a fortnight, the 3 Nov freeze struck
October on that store (a SKYGOLD/AKUMS book nobody held), and once the store was
corrected nothing could show which inputs had produced the frozen number
(docs/archive/MONTHS_THAT_DIFFER.md, TODO S89).

At each freeze, for every month it adds, the job now writes one bundle: every
input of the exact `run_backtest` call that struck the month, and its outputs.

    meta.json            system, month, as_of, the run_backtest arguments and its
                         defaults for every setting not passed (since 4 Dec 2026), the
                         record config and the month's fingerprint, the code's
                         git SHA, the month's results at full precision, the
                         book (every tradebook row of the periods that cover the
                         month), and the sha256 of every other member
    frame.parquet        the price frame passed to run_backtest (the record's
                         basis frame with former members added)
    benchmark.parquet    the benchmark closes passed to it
    membership.json      the point-in-time membership it scored against
    screener_store.parquet  the raw Screener store the frame was built from,
                         byte for byte, so the transformation itself can be
                         checked later, not only its output
    no_buy_list.json     only for a book that reads one (S329, the practice book
                         "Best mix"): the dated list of the index it does not buy
    after_sale.json      only for a run under "buy only after a sale" (S390, off): the
                         closes at a price limit it read (run_backtest's `_after_sale`)

The bundle is a zip with fixed timestamps and sorted members, filed on R2 under
`record/freezes/<system>` for its month, as an immutable revision (protected in
scripts/r2_retention.py). Re-running `run_backtest` on a bundle's inputs must
give back the frozen month to the last digit (`replay`,
scripts/replay_frozen_month.py): a later change to the live store can no longer
change what a frozen month was.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

from src.engine import rebalance_calendar

# 2 (4 Dec 2026, S264 C04-046): run_backtest's own defaults are stored beside the arguments the freeze
# passed. A version 1 bundle holds none and replays under the code's defaults of the day, as before.
# 3 (10 Dec 2026, S185 phase 2): the stored books the run held (`pinned_books`, from `pins`) ride in the
# arguments, so the replay holds them too. A version 2 bundle has none and replays unpinned, as it was struck.
# 4 (S329): a book that buys nothing from an index holds that index's dated list as a member of its own
# (no_buy_list.json). Every other book's bundle has the members it had.
BUNDLE_VERSION = 4
# run_backtest's arguments that are not settings: the cache key, the frame, and the data the bundle
# holds itself (sector_map, sector_before, backtest_months and the underscore-named inputs).
_NOT_SETTINGS = frozenset({"prices_hash", "sector_map", "sector_before", "backtest_months"})
DATASET_ROOT = "record/freezes"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)  # zip timestamps: the same inputs give the same bytes
MEMBERS = ("frame.parquet", "benchmark.parquet", "membership.json", "screener_store.parquet")
NO_BUY_LIST = "no_buy_list.json"   # beside MEMBERS, only where the run was given one
AFTER_SALE, AFTER_SALE_VERSION = "after_sale.json", 5   # the same (S390); a bundle without it stays what version 4 is
BOOK_COLUMNS = ["Period", "Period Start", "Action", "Symbol", "Price", "Weight %", "Return %"]
# The day of the review a row belongs to, only on the rows of a later evening of it, when a locked sale finished (S390). Its book
# month is the review's: the evening itself can fall in the half of a month in which a review buys the next month's book.
REVIEW = "Review"


def period_month(start, review=None) -> pd.Timestamp:
    """The first day of the book month of the period from `start` (rebalance_calendar.fill_book), read from its review where it has one (S390)."""
    return rebalance_calendar.fill_book(start if review is None or pd.isna(review) else review)


def system_key(ledger_file: str | Path) -> str:
    """'750' for data/track_record.json, else the ledger's suffix ('nano', 'shadow_high90')."""
    stem = Path(ledger_file).stem
    rest = stem[len("track_record"):].strip("_") if stem.startswith("track_record") else stem
    return rest or "750"


def dataset(system: str) -> str:
    return f"{DATASET_ROOT}/{system}"


def key_root(system: str) -> str:
    return f"archive/{DATASET_ROOT}/{system}"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _parquet_bytes(frame: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    frame.to_parquet(buf, compression="zstd")
    return buf.getvalue()


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        try:
            return value.item()  # numpy scalar
        except (AttributeError, ValueError):
            pass
    return value


def month_book(tradebook: pd.DataFrame | None, month: str) -> list[dict[str, Any]]:
    """Every tradebook row of the periods that cover `month`.

    A calendar month runs from the last month-end close on the book held then,
    to the fill, and on the new book after it (docs/TRACK_RECORD.md): so the
    rows of the period in force on the month's first day, and of each period
    that starts inside the month, buys, holds and exits, with prices and weights.

    A period that starts inside the month but holds a later book month is left
    out (S264 C04-045). From the January 2027 book (S245) a book is bought at the
    last close of the month before: its cost and every return fall in its own
    month, so the month it was bought in earned nothing on it, and that month's
    stored book (append-only, data/record_books.json) would list it a second time.
    """
    if tradebook is None or len(tradebook) == 0:
        return []
    tb = tradebook.copy()
    tb["Period Start"] = pd.to_datetime(tb["Period Start"])
    first = pd.Period(month, freq="M").start_time
    last = pd.Period(month, freq="M").end_time
    starts = sorted(tb["Period Start"].dropna().unique())
    # The period in force when the month opened (it ran from before the first day),
    # and every period that starts within the month, a fill on its first day included.
    before = [s for s in starts if s < first]
    keep = set(s for s in starts if first <= s <= last)
    if before:
        keep.add(before[-1])
    month_start = first.normalize()
    review = tb.groupby("Period Start")[REVIEW].first().to_dict() if REVIEW in tb.columns else {}
    keep = {s for s in keep if period_month(s, review.get(s)) <= month_start}
    rows = tb[tb["Period Start"].isin(keep)]
    cols = [c for c in (*BOOK_COLUMNS, REVIEW) if c in rows.columns]
    out = rows[cols].sort_values(["Period Start", "Symbol", "Action"]).reset_index(drop=True)
    out["Period Start"] = out["Period Start"].dt.strftime("%Y-%m-%d")
    if REVIEW in out.columns:
        out[REVIEW] = pd.to_datetime(out[REVIEW]).dt.strftime("%Y-%m-%d")
    return [_jsonable({k: v for k, v in r.items() if k != REVIEW or isinstance(v, str)}) for r in out.to_dict(orient="records")]


def holdings(book: list[dict[str, Any]]) -> dict[str, list[str]]:
    """{period start: sorted symbols bought or held}: the names a month owned."""
    out: dict[str, set[str]] = {}
    for row in book:
        action = str(row.get("Action", ""))
        if "BUY" in action or "HOLD" in action:
            out.setdefault(str(row["Period Start"]), set()).add(str(row["Symbol"]))
    return {k: sorted(v) for k, v in sorted(out.items())}


def run_defaults(passed: dict[str, Any]) -> dict[str, Any]:
    """run_backtest's defaults for every setting the freeze did not pass.

    A default the record does not pass (every research option; fill_rule_from and
    gap_returns_from too until the record passed them, S245 and S309) was not
    stored, so changing it changed what a frozen month replayed to (S264 C04-046).
    """
    import inspect

    from src.engine.backtester import run_backtest

    return {name: p.default for name, p in inspect.signature(run_backtest).parameters.items()
            if p.default is not inspect.Parameter.empty and not name.startswith("_")
            and name not in _NOT_SETTINGS and name not in passed}


def build(*, system: str, month: str, as_of: pd.Timestamp, frame: pd.DataFrame,
          benchmark: pd.Series, membership: dict | None, screener_store: bytes,
          screener_source: str, kwargs: dict[str, Any], sector_map: dict[str, str],
          actions: list, backtest_months: int, cfg: dict[str, Any], fingerprint: str,
          results: dict[str, float | None], book: list[dict[str, Any]],
          code_sha: str, sector_before: dict[str, dict[str, str]] | None = None,
          no_buy_list: dict | None = None, after_sale: dict | None = None) -> bytes:
    """The bundle's bytes. Deterministic: the same inputs give the same sha256.

    `sector_before`: the labels the cap read before each recorded TradingView change (run_backtest's
    argument, S264 C10-047), kept beside sector_map so the replay caps as the freeze did.
    `no_buy_list`: run_backtest's `_no_buy_list` (S329), None for every book without that rule; `after_sale`: its
    `_after_sale` (S390), the same."""
    members = {
        "frame.parquet": _parquet_bytes(frame),
        "benchmark.parquet": _parquet_bytes(benchmark.rename("close").to_frame()),
        "membership.json": json.dumps(membership, sort_keys=True, default=str).encode(),
        "screener_store.parquet": bytes(screener_store),
    }
    if no_buy_list is not None:
        members[NO_BUY_LIST] = json.dumps(no_buy_list, sort_keys=True, default=str).encode()
    if after_sale is not None:
        members[AFTER_SALE] = json.dumps(after_sale, sort_keys=True).encode()
    defaults = run_defaults(kwargs)
    meta = {
        "bundle_version": BUNDLE_VERSION if after_sale is None else AFTER_SALE_VERSION,
        "system": system,
        "month": month,
        "as_of": pd.Timestamp(as_of).strftime("%Y-%m-%d"),
        "code_sha": code_sha,
        "run_backtest": {
            "kwargs": _jsonable(kwargs),
            # JSON has only lists: the arguments passed as tuples, so replay restores them.
            "tuple_kwargs": sorted(k for k, v in kwargs.items() if isinstance(v, tuple)),
            # Every other setting, at the value the code gave it on the day (S264 C04-046).
            "defaults": _jsonable(defaults),
            "tuple_defaults": sorted(k for k, v in defaults.items() if isinstance(v, tuple)),
            "sector_map": _jsonable(sector_map),
            "sector_before": _jsonable(sector_before or {}),
            "actions": _jsonable(actions),
            "backtest_months": int(backtest_months),
        },
        "config": _jsonable(cfg),
        "fingerprint": fingerprint,
        "results": _jsonable(results),
        "book": book,
        "screener_store": {"source": screener_source, "sha256": _sha(members["screener_store.parquet"]),
                           "bytes": len(members["screener_store.parquet"])},
        "members": {name: _sha(body) for name, body in members.items()},
    }
    members["meta.json"] = json.dumps(meta, sort_keys=True, indent=1, default=str).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, members[name])
    return buf.getvalue()


def read(data: bytes) -> dict[str, Any]:
    """The bundle's contents; raises if a member's sha256 disagrees with meta.json."""
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        raw = {name: zf.read(name) for name in zf.namelist()}
    meta = json.loads(raw["meta.json"])
    for name, digest in meta["members"].items():
        if _sha(raw[name]) != digest:
            raise ValueError(f"bundle member {name} does not match its sha256 in meta.json")
    bench = pd.read_parquet(io.BytesIO(raw["benchmark.parquet"]))["close"]
    return {
        "meta": meta,
        "frame": pd.read_parquet(io.BytesIO(raw["frame.parquet"])),
        "benchmark": bench,
        "membership": json.loads(raw["membership.json"]),
        "screener_store": raw["screener_store.parquet"],
        "no_buy_list": json.loads(raw[NO_BUY_LIST]) if NO_BUY_LIST in raw else None,
        "after_sale": json.loads(raw[AFTER_SALE]) if AFTER_SALE in raw else None,
    }


def _after_last_session(meta: dict[str, Any]) -> str:
    """A rule date after the bundle's last session: every signal it holds takes the rule's legacy branch."""
    return (pd.Timestamp(meta["as_of"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")


# The settings run_backtest gained after the first bundles were built (1 Dec 2026) whose default would change
# a month frozen before them, each with the value that runs the code as it stood then. A bundle that records
# neither the argument nor a default for one replays with that value, not today's default (S185 phase 2,
# 10 Dec 2026: window_rule_from's default None applies S211's on-or-before window to every signal, so the
# 750's and Nano's November bundles, built 1-2 Dec, replayed another 1 Oct book, AKUMS for AVALON and
# RATNAVEER for RPEL). Both rules are forward-dated: before its date a signal takes the code it replaced.
AS_BEFORE_ADDED = {
    "window_rule_from": _after_last_session,   # S211, #812 (5 Dec 2026)
    "gap_returns_from": _after_last_session,   # S264 C04-031, #796 (5 Dec 2026)
}


def run_kwargs(meta: dict[str, Any]) -> dict[str, Any]:
    """The stored run_backtest keyword arguments, with the tuples restored as passed: the
    defaults of the freeze day under the arguments the freeze passed. A version 1 bundle
    stored no defaults, so the code's own apply to it, except a rule added since that
    would reach its months (AS_BEFORE_ADDED). A setting the code no longer takes raises on
    replay rather than being dropped: the month would not be replayed as it was struck."""
    rb = meta["run_backtest"]
    kw = dict(rb.get("defaults") or {})
    kw.update(rb["kwargs"])
    kw.update({name: before(meta) for name, before in AS_BEFORE_ADDED.items() if name not in kw})
    for name in (*rb.get("tuple_defaults", []), *rb.get("tuple_kwargs", [])):
        if isinstance(kw.get(name), list):
            kw[name] = tuple(kw[name])
    return kw


def default_changes(meta: dict[str, Any]) -> list[str]:
    """How today's run_backtest defaults differ from the ones the month was frozen with, one line each.

    Printed under a failed replay (S264 C12-024), which can be a code change as well as a data change.
    """
    rb = meta["run_backtest"]
    recorded = rb.get("defaults")
    restored = [f"{name}: new since the freeze, replayed as the code ran before it ({before(meta)!r})"
                for name, before in sorted(AS_BEFORE_ADDED.items())
                if name not in rb["kwargs"] and name not in (recorded or {})]
    if recorded is None:
        return ["the bundle records no defaults (built before 4 Dec 2026, S264 C04-046): the replay took today's",
                *restored]
    today = _jsonable(run_defaults(rb["kwargs"]))
    lines = [f"{name}: frozen with {recorded[name]!r}, today's default is {today[name]!r}"
             for name in sorted(today) if name in recorded and recorded[name] != today[name]]
    lines += restored
    lines += [f"{name}: new since the freeze, replayed with today's default {today[name]!r}"
              for name in sorted(today) if name not in recorded and name not in AS_BEFORE_ADDED]
    lines += [f"{name}: frozen with {recorded[name]!r}, no longer a run_backtest argument"
              for name in sorted(recorded) if name not in today]
    return lines


def replay(bundle: dict[str, Any]) -> dict[str, Any]:
    """Re-run the month's run_backtest on the bundle's own inputs, with today's code.

    The arguments are the caller's and, for a bundle that records them, the defaults the freeze ran with.
    Returns the month's strategy and benchmark returns at full precision, the
    ledger's rounded values, and the book, for comparison with what was frozen.
    """
    from src.engine.backtester import run_backtest
    from src.engine.track_record import calendar_month_returns

    meta = bundle["meta"]
    rb = meta["run_backtest"]
    # These two are not in run_backtest's cache key (underscore-named), so their hashes go in with the frame's.
    frame_sha = "".join(meta["members"].get(name, "")[:16] for name in ("frame.parquet", NO_BUY_LIST, AFTER_SALE))
    result = run_backtest(
        f"freeze_replay_{meta['system']}_{meta['month']}_{frame_sha}",
        bundle["frame"],
        **run_kwargs(meta),
        sector_map=rb["sector_map"],
        # A bundle from before 4 Dec 2026 holds none: today's labels for every month, as it was struck.
        sector_before=rb.get("sector_before") or None,
        _benchmark_close=bundle["benchmark"],
        backtest_months=rb["backtest_months"],
        _membership=bundle["membership"],
        _actions=rb["actions"],
        _no_buy_list=bundle.get("no_buy_list"),
        _after_sale=bundle.get("after_sale"),
    )
    if result is None:
        raise RuntimeError("the bundle's backtest produced no result")
    period = pd.Period(meta["month"], freq="M")
    strat = calendar_month_returns(result["equity_curve"])
    bench = calendar_month_returns(result["benchmark"])
    s = float(strat.loc[period]) if period in strat.index else None
    b = float(bench.loc[period]) if period in bench.index else None
    return {
        "strategy": s,
        "benchmark": b,
        "ledger": {"strategy": None if s is None else round(s, 6),
                   "benchmark": None if b is None else round(b, 6),
                   "alpha": None if s is None or b is None else round(s - b, 6)},
        "book": month_book(result.get("tradebook"), meta["month"]),
        # Every book the run held or formed, the month after the bundle's included (S185 phase 2's gate).
        "books": held_books(result),
    }


def _named(symbols, weights) -> dict[str, float]:
    return {str(s): float(w) / 100.0 for s, w in zip(symbols, weights)}


def held_books(result: dict[str, Any] | None) -> dict[str, dict[str, float]]:
    """Every book a run held or formed, by the book month it buys ("YYYY-MM"): {symbol: weight as a fraction}.

    The books of the tradebook's periods (names bought or held), and the book formed at the last signal
    (`live_book`, with `live_meta`'s fill), which a freeze at a month's start has formed but not yet run a
    month on: the book the next month will be struck on (S185 phase 2: the gate compares it, owner 10 Dec 2026).
    A book that changed again after its review (S390) counts as the review struck it: what the later evenings made of it
    depends on how far the run's prices reach.
    """
    out: dict[str, dict[str, float]] = {}
    tb = (result or {}).get("tradebook")
    if tb is not None and len(tb) and {"Period Start", "Action", "Symbol", "Weight %"} <= set(tb.columns):
        tb = tb.assign(**{"Period Start": pd.to_datetime(tb["Period Start"])})
        if REVIEW in tb.columns:
            tb = tb[tb[REVIEW].isna()]
        held = tb[tb["Action"].astype(str).str.contains("BUY|HOLD")]
        for start, rows in held.groupby("Period Start"):
            out[f"{rebalance_calendar.fill_book(start):%Y-%m}"] = _named(rows["Symbol"], rows["Weight %"])
    live = (result or {}).get("live_book")
    meta = (result or {}).get("live_meta") or {}
    fill = meta.get("review_fill", meta.get("fill_date"))
    if fill is not None and live is not None and len(live) and {"Symbol", "Weight %"} <= set(live.columns):
        out[f"{rebalance_calendar.fill_book(fill):%Y-%m}"] = _named(live["Symbol"], live["Weight %"])
    out.update({w["month"]: dict(w["book"]) for w in (result or {}).get("waits") or []})
    return dict(sorted(out.items()))


# The freeze gate's weight tolerance (owner, 18 Dec 2026: "0.01 pp"): a new book's weight is the one formed then
# within a hundredth of a percentage point. Screener restates a split or bonus as its own two-decimal prices, and a
# held name keeps its drifted weight, so a restatement moves every weight of a book by rounding alone (a 1:1 bonus
# restated on CUPID: 1.27e-6, launch check of 18 Dec 2026). A name in or out, or a real price correction of more than
# about 0.2% on one held name, still moves it. The pages show weights to a tenth of a percentage point.
GATE_WEIGHT_TOL = 1e-4


def book_moves(today: dict[str, float] | None, then: dict[str, float] | None, tol: float = 1e-9,
               aliases: dict[str, Any] | None = None) -> list[str]:
    """How a book formed today differs from the one formed then, one item each; empty when they are the same.

    The same names, each at the same weight: the owner's rule for the gate is "the same book (names and
    weights)", 10 Dec 2026, a weight the same within `GATE_WEIGHT_TOL` (0.01 pp, 18 Dec 2026), which the gate
    passes; the default here is float noise. With `aliases` (the membership's ticker changes) both
    books are read under today's tickers, so a stock renamed since the bundle was built is one name, not
    "NEW in, OLD out" (rehearsal 1, 15 Dec 2026: SHUKRAPHAR to SHUKRAMED).
    """
    today, then = today or {}, then or {}
    if aliases:
        today, then = _under_ticker_now(today, aliases), _under_ticker_now(then, aliases)
    moves = [f"{s} in" for s in sorted(set(today) - set(then))]
    moves += [f"{s} out" for s in sorted(set(then) - set(today))]
    moves += [f"{s} {then[s] * 100:.4f}% -> {today[s] * 100:.4f}%" for s in sorted(set(today) & set(then))
              if abs(today[s] - then[s]) > tol]
    return moves


def largest_weight_gap(today: dict[str, float] | None, then: dict[str, float] | None,
                       aliases: dict[str, Any] | None = None) -> float:
    """The largest weight difference, as a fraction, over the names both books hold (0.0 when none)."""
    today, then = today or {}, then or {}
    if aliases:
        today, then = _under_ticker_now(today, aliases), _under_ticker_now(then, aliases)
    return max((abs(today[s] - then[s]) for s in set(today) & set(then)), default=0.0)


def publish(data: bytes, *, system: str, month: str, code_sha: str, workdir: Path) -> str:
    """Publish the bundle to R2 as an immutable revision; returns its sha256. Raises on failure."""
    from src.storage.publish import publish as r2_publish      # the library, not the script (S264 C12-016)

    path = Path(workdir) / f"freeze_{system}_{month}.zip"
    path.write_bytes(data)
    return r2_publish(path, dataset=dataset(system), source="monthly_track_record",
                      key_root=key_root(system), pipeline_version=f"s185-{code_sha[:12]}",
                      as_of=month)  # not a release asset: no release fields (S264 C12-015)


def local_publisher(directory: Path | str):
    """A publisher that writes each bundle to `directory`, not R2 (S278's rehearsals, in a sandbox checkout).

    It returns the bundle's sha256, as `publish` does, so the ledger row names it and
    `replay_frozen_month --bundle <directory>/freeze_<system>_<month>.zip` checks it.
    Never used by a scheduled job (tests/test_freeze_bundle.py reads every workflow).
    """
    directory = Path(directory)

    def _publish(data: bytes, *, system: str, month: str, code_sha: str, workdir: Path) -> str:
        directory.mkdir(parents=True, exist_ok=True)
        (directory / f"freeze_{system}_{month}.zip").write_bytes(data)
        return _sha(data)

    return _publish


def fetch(system: str, month: str) -> bytes:
    """The current bundle of `system`'s `month` from R2. Raises when there is none."""
    from src.storage.r2 import R2Archive, R2Config
    from src.storage.reader import R2DatasetReader

    reader = R2DatasetReader(R2Archive(R2Config.from_env()))
    return reader.read_bytes(reader.resolve_current(dataset(system), as_of=month))


# ── The frozen books in git ─────────────────────────────────────────────────
# data/record_books.json: {system: {month: {as_of, freeze_revision,
# screener_store_sha256, book: [tradebook rows]}}}. Written by the monthly
# freeze beside the ledger, append-only like it: pages and the parity check read
# a month's book here, without R2; the bundle on R2 is the evidence behind it.
BOOKS_PATH = Path(__file__).resolve().parents[2] / "data" / "record_books.json"


def load_books(path: Path = BOOKS_PATH) -> dict[str, Any]:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def add_book(books: dict[str, Any], *, system: str, month: str, as_of: str,
             freeze_revision: str | None, screener_store_sha256: str,
             book: list[dict[str, Any]], force: bool = False) -> dict[str, Any]:
    """Record one frozen month's book. An existing month is kept unless `force` (a rebuild)."""
    months = books.setdefault(system, {})
    if month in months and not force:
        return books
    months[month] = {"as_of": as_of, "freeze_revision": freeze_revision,
                     "screener_store_sha256": screener_store_sha256, "book": book}
    books[system] = dict(sorted(months.items()))
    return books


def save_books(books: dict[str, Any], path: Path = BOOKS_PATH) -> None:
    Path(path).write_text(json.dumps(dict(sorted(books.items())), indent=1, sort_keys=True,
                                     default=str) + "\n", encoding="utf-8")


def _under_ticker_now(book: dict[str, float], aliases: dict[str, Any]) -> dict[str, float]:
    """A book with each name under the ticker it trades under now, following the membership's ticker
    changes as backtester._resolve_pins does (S227: SHUKRAPHAR to SHUKRAMED)."""
    out: dict[str, float] = {}
    for symbol, weight in book.items():
        s, seen = str(symbol), set()
        while s in aliases and s not in seen and (aliases[s] or {}).get("new_symbol"):
            seen.add(s)
            s = str(aliases[s]["new_symbol"])
        out[s] = out.get(s, 0.0) + weight
    return out


def pins(system_books: dict[str, Any] | None,
         aliases: dict[str, Any] | None = None) -> dict[str, dict[str, float]]:
    """run_backtest's `pinned_books` from one system's stored books (S185 phase 2, owner 10 Dec 2026: "B").

    {period start (the fill): {symbol: weight as a fraction}}, the names bought or held, each at its
    stored "Weight %" / 100. A month's stored book holds the period in force on its first day as well
    as its own, so a period can be stored twice (October's under November too): the copies must agree,
    or this raises, naming the period, rather than pick one.

    `aliases` (the membership's ticker changes) are followed when the copies are compared: a stock renamed
    between two freezes is one name, stored under its old ticker in the earlier book and its new one in
    the later (rehearsal 1, 15 Dec 2026: November's Nano book holds SHUKRAPHAR, December's freeze wrote
    the same period as SHUKRAMED: without this the pages would stop holding Nano's and Combined's stored
    books from the 1 Jan freeze, and the February freeze would refuse both). The first copy is returned as stored.
    """
    aliases = aliases or {}
    out: dict[str, dict[str, float]] = {}
    seen_in: dict[str, str] = {}
    for month, entry in sorted((system_books or {}).items()):
        periods: dict[str, dict[str, float]] = {}
        for row in (entry or {}).get("book") or []:
            action = str(row.get("Action", ""))
            if "BUY" in action or "HOLD" in action:
                periods.setdefault(str(row["Period Start"]), {})[str(row["Symbol"])] = \
                    float(row["Weight %"]) / 100.0
        for start, book in periods.items():
            if start in out:
                held, now = _under_ticker_now(out[start], aliases), _under_ticker_now(book, aliases)
                if set(held) != set(now) or any(abs(held[s] - now[s]) > 1e-9 for s in now):
                    raise ValueError(f"the stored books of {seen_in[start]} and {month} disagree on the "
                                     f"period from {start}: no pin is taken from either")
            out.setdefault(start, book)
            seen_in.setdefault(start, month)
    return dict(sorted(out.items()))


def later_evenings(system_books: dict[str, Any] | None) -> set[str]:
    """The stored days on which a book changed between two reviews (S390). `pins` holds each as a book of its own, which is no month's book."""
    return {str(row["Period Start"]) for entry in (system_books or {}).values() for row in (entry or {}).get("book") or [] if row.get(REVIEW)}


def pins_digest(pinned: dict[str, dict[str, float]] | None) -> str:
    """A short digest of `pins`' output, for a cache key that must change with the stored books."""
    return _sha(json.dumps(pinned or {}, sort_keys=True).encode())[:16]


def book_differences(stored: list[dict[str, Any]], replayed: list[dict[str, Any]]) -> dict[str, Any]:
    """Names held in one book and not the other, per period start ({} when the same)."""
    a, b = holdings(stored), holdings(replayed)
    out = {}
    for start in sorted(set(a) | set(b)):
        sa, sb = set(a.get(start, [])), set(b.get(start, []))
        if sa != sb:
            out[start] = {"stored_only": sorted(sa - sb), "replay_only": sorted(sb - sa)}
    return out
