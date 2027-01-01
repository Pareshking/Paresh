"""Publish and consume a precomputed ranking table.

Thirty of the eighty-nine seconds of a production cold start went into
``build_engine`` -- five calendar-period passes and every signal column, over
750 symbols, on one shared Streamlit Cloud core, while a reader watched a
spinner. Nothing about that work needs a reader present. It is the same
arithmetic on the same frame every time, and the nightly sync job already
fetches that frame on a runner where nobody is waiting.

So the job ranks it once and publishes the answer. This module is the contract
between the two.

IT IS AN ACCELERATOR, NOT A DEPENDENCY. Every failure path returns None and the
app computes the ranking itself, exactly as before. A missing asset, an
unreachable release, a corrupt file, a stale fingerprint -- all of them cost a
slow cold start, never a wrong number and never an outage.

WHAT MAKES IT SAFE IS THE FINGERPRINT, NOT THE FRESHNESS. A precomputed table
is a cache of a pure function, so it is valid only if every input matches:
the price frame it was ranked from and the session it ends on, the price
source, the corporate actions applied, the universe, the weights and the
pipeline version (contract() below). All of them are written into the parquet's
own metadata and re-checked before a single row is used. Serving a ranking that does not match
the reader's configuration would be a wrong answer delivered fast, which is
worse than the spinner it replaces -- so the check is exact, and anything it
cannot verify is discarded.

What makes the fingerprint match in practice: the app and the job build the
frame in one place (price_source.ranking_frames) from the same published
Screener store, and the store keeps a session only once its close is final
(DOWNLOAD_SETTLES, 22:30 IST, or earlier on a proof, S413; scripts/sync_screener.py). Until Oct 2026 this
rested on a published Yahoo price snapshot that production seeded from; that
snapshot is retired.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from typing import Any

import pandas as pd
import requests

from src.core import startup_metrics as metrics
from src.core.config import (
    RANKINGS_SNAPSHOT_ASSET,
    RANKINGS_SNAPSHOT_URL,
)
from src.loaders import app_source
from src.core.logger import logger

DOWNLOAD_TIMEOUT_S: int = int(os.getenv("UMIYA_RANKINGS_TIMEOUT_S", "30"))
# An HTML error page is small; a real ranking table for 750 symbols is not.
MIN_PLAUSIBLE_BYTES: int = 10_000
# The parquet key-value metadata slot the contract is written into.
META_KEY: bytes = b"umiya_ranking_contract"


def actions_digest(applied: list[dict[str, Any]] | None) -> str:
    """Fingerprint the corporate actions that were neutralised before ranking.

    THE PRICE FINGERPRINT CANNOT SEE THESE, and that is not obvious. A
    corporate action rewrites history BEFORE its own date and deliberately
    leaves the current price alone -- neutralising ABFRL's 1:3 split rewrites
    168 rows of the shipped snapshot and changes the last row not at all. So
    the frame's last row, its shape and its last date are all identical with
    and without the adjustment, and price_fingerprint returns the same string
    either way.

    Which means the event set is an input to the ranking that every other
    field in the contract is blind to. Without this, a table built under one
    set of events would be served against a different set, with the contract
    passing: exactly the hit-that-should-have-been-a-miss the rest of this
    module exists to prevent.

    Not hypothetical. The daily sync publishes the ranking at its precompute step and
    re-scans for corporate actions afterwards, so the run of 2026-09-16
    precomputed with 12 applied events and then appended a thirteenth (PGIL,
    2026-08-03) to the log the app reads. One run, two event sets, one
    fingerprint.

    Only APPLIED events count. An event the vendor has since restated is
    skipped by adjust_prices on both sides, so it must not enter the digest --
    otherwise the log growing an entry nobody acts on would force a miss.
    """
    if not applied:
        return "none"
    parts = sorted(
        f"{e.get('symbol')}|{e.get('date')}|{round(float(e.get('ratio', 0) or 0), 6)}"
        for e in applied
    )
    return hashlib.md5("~".join(parts).encode()).hexdigest()[:12]


def contract(
    *,
    price_fingerprint: str,
    symbols_fingerprint: str,
    weights,
    pipeline_version: str,
    universe: list[str] | None = None,
    price_as_of: str | None = None,
    applied_actions: list[dict[str, Any]] | None = None,
    price_source: str | None = None,
) -> dict[str, Any]:
    """Everything that must match before a precomputed table may be used."""
    return {
        "actions_digest": actions_digest(applied_actions),
        # WHICH history produced this table: "screener" (Screener's closes,
        # NSE's for the gaps) or "nse" (NSE's closes alone, on a night Screener
        # cannot serve). They are not interchangeable (NSE's file carries no
        # volume, so the liquidity columns differ), and a table built from one
        # must not be served for the other, which is why it is a contract term
        # rather than a note. Written when the other source was Yahoo, retired
        # 2 Oct 2026, whose intraday highs gave a different 52-week high.
        "price_source": str(price_source or "").strip().lower(),
        "price_fingerprint": price_fingerprint,
        "symbols_fingerprint": symbols_fingerprint,
        # Rounded, because a float round-trip through JSON must not be the
        # reason a valid table is rejected. Six places is far finer than any
        # weight a slider can express.
        "weights": [round(float(w), 6) for w in weights],
        "pipeline_version": pipeline_version,
        "universe": sorted(universe or []),
        "price_as_of": price_as_of or "",
    }


def ranking_terms(
    *,
    price_fingerprint: str,
    symbols_fingerprint: str,
    weights,
    universe: list[str],
    price_as_of: str,
    applied_actions: list[dict[str, Any]] | None,
    price_source: str | None,
) -> dict[str, Any]:
    """The contract as both call sites build it: the publisher (scripts/sync_data._precompute_rankings)
    and the reader (app._precomputed_ranking). One function, every term required, so a term one side
    fills and the other leaves at contract()'s default cannot reject every valid table again (app.py
    once left price_as_of out; S264 T01-020). The pipeline version is the running code's."""
    from src.engine import pipeline

    return contract(
        price_fingerprint=price_fingerprint,
        symbols_fingerprint=symbols_fingerprint,
        weights=weights,
        pipeline_version=pipeline.PIPELINE_VERSION,
        universe=universe,
        price_as_of=price_as_of,
        applied_actions=applied_actions,
        price_source=price_source,
    )


def matches(published: dict[str, Any] | None, expected: dict[str, Any]) -> tuple[bool, str]:
    """Does a published contract satisfy the one the caller needs?

    Returns (ok, reason). The reason is logged on a miss, because "the
    precompute did not hit" is otherwise indistinguishable from "the precompute
    does not exist", and those need very different fixes.
    """
    if not published:
        return False, "no contract recorded"
    # price_source is compared like the rest: a table ranked on NSE's closes
    # alone must not stand in for one ranked on Screener's (see contract()).
    #
    # A snapshot written before this field existed carries "", so it will not
    # satisfy a configured source -- the precompute misses once and the app
    # computes instead, which is the safe direction and self-healing on the
    # next nightly write.
    for field in ("pipeline_version", "symbols_fingerprint", "price_fingerprint",
                  "actions_digest", "price_source", "price_as_of"):
        if str(published.get(field, "")) != str(expected[field]):
            return False, f"{field} differs"
    if [round(float(w), 6) for w in published.get("weights", [])] != expected["weights"]:
        return False, "weights differ"
    if list(published.get("universe", [])) != expected["universe"]:
        return False, "universe differs"
    return True, "ok"


def write_snapshot(path: str, rank_df: pd.DataFrame, contract_: dict[str, Any]) -> str:
    """Write the ranking plus its contract as one self-describing file.

    The contract travels INSIDE the parquet rather than beside it. A sidecar
    JSON is one more asset to upload, one more to download, and one more way
    for the two to arrive out of step -- at which point the app would check a
    contract that does not describe the table it is holding.
    """
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.Table.from_pandas(rank_df, preserve_index=False)
    meta = dict(table.schema.metadata or {})
    meta[META_KEY] = json.dumps(contract_).encode("utf-8")
    table = table.replace_schema_metadata(meta)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    pq.write_table(table, path, compression="zstd")
    return path


def read_snapshot(path: str) -> tuple[pd.DataFrame | None, dict[str, Any] | None]:
    """Read a ranking snapshot and its contract. Never raises."""
    try:
        import pyarrow.parquet as pq

        table = pq.read_table(path)
        raw = (table.schema.metadata or {}).get(META_KEY)
        published = json.loads(raw.decode("utf-8")) if raw else None
        return table.to_pandas(), published
    except Exception as exc:
        logger.warning(
            "Ranking snapshot unreadable (%s: %s); ranking will be computed.",
            type(exc).__name__, exc,
        )
        return None, None


def asset_name(system: str = "750") -> str:
    """The release asset a system's precomputed ranking is published as."""
    return RANKINGS_SNAPSHOT_ASSET if system == "750" else f"rankings_{system}.parquet"


def snapshot_url(system: str = "750") -> str:
    """Where a system's table is downloaded from when R2 does not serve it: beside the 750's.

    Unset, UMIYA_RANKINGS_URL leaves the 750's on the release, so every system reads its release asset, as
    before. Set (a staging copy, an end-to-end test, a rehearsal sandbox), it moves all four together: a
    sandbox serves the tables its own night wrote, and the rehearsal checks that the pages use them (S278
    gap 2). Before, it moved the 750's alone, and the other three systems always read production's tables."""
    return f"{RANKINGS_SNAPSHOT_URL.rsplit('/', 1)[0]}/{asset_name(system)}"


def dataset_name(system: str = "750") -> str:
    """The R2 dataset a system's precomputed ranking is archived under."""
    return app_source.RANKINGS if system == "750" else f"{app_source.RANKINGS}_{system}"


def _label(system: str) -> str:
    return "rankings" if system == "750" else f"rankings_{system}"


def _snapshot_from_r2(system: str = "750") -> tuple[pd.DataFrame | None, dict[str, Any] | None]:
    """The ranking table from R2, verified, or (None, None)."""
    body = app_source.fetch_latest(dataset_name(system), _label(system))
    if body is None or len(body) < MIN_PLAUSIBLE_BYTES:
        return None, None
    fd, tmp_path = tempfile.mkstemp(suffix=".parquet")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(body)
        frame, published = read_snapshot(tmp_path)
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
    if frame is None or frame.empty:
        return None, None
    app_source.record(_label(system), "r2")
    return frame, published


def fetch_snapshot(url: str | None = None,
                   system: str = "750") -> tuple[pd.DataFrame | None, dict[str, Any] | None]:
    """Download the published ranking table, or return (None, None).

    Never raises and never blocks indefinitely. The caller's fallback is to
    compute the ranking, which is what it did before this existed.
    """
    if url is None:
        got = _snapshot_from_r2(system)
        if got[0] is not None:
            return got
    target = url or snapshot_url(system)
    started = time.perf_counter()
    tmp_path = None
    resp = None  # streamed: holds a pooled connection until closed
    try:
        resp = requests.get(target, timeout=DOWNLOAD_TIMEOUT_S, stream=True)
        # One quick retry on a server error: GitHub's release downloads answer 504
        # now and then (8 Nov 2026: 504, then 200 twice), and the fallback, a full
        # recompute, costs far more than a two-second wait.
        if resp.status_code >= 500:
            resp.close()
            time.sleep(2)
            resp = requests.get(target, timeout=DOWNLOAD_TIMEOUT_S, stream=True)
        if resp.status_code != 200:
            logger.info(
                "Ranking snapshot unavailable (HTTP %s); computing instead.",
                resp.status_code,
            )
            metrics.note("ranking_snapshot", f"http_{resp.status_code}")
            return None, None

        fd, tmp_path = tempfile.mkstemp(suffix=".parquet")
        size = 0
        with os.fdopen(fd, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=1 << 18):
                if chunk:
                    fh.write(chunk)
                    size += len(chunk)

        if size < MIN_PLAUSIBLE_BYTES:
            logger.warning("Ranking snapshot was only %d bytes; ignoring it.", size)
            metrics.note("ranking_snapshot", "too_small")
            return None, None

        frame, published = read_snapshot(tmp_path)
        if frame is None or frame.empty:
            metrics.note("ranking_snapshot", "empty")
            return None, None

        elapsed = time.perf_counter() - started
        metrics.note("ranking_snapshot_seconds", round(elapsed, 2))
        metrics.note("ranking_snapshot_mb", round(size / 1024**2, 2))
        logger.info(
            "Ranking snapshot fetched: %d rows, %.2f MB in %.1fs",
            len(frame), size / 1024**2, elapsed,
        )
        if url is None:
            app_source.record(_label(system), "release")
        return frame, published

    except Exception as exc:
        logger.info(
            "Ranking snapshot could not be used (%s: %s); computing instead.",
            type(exc).__name__, exc,
        )
        metrics.note("ranking_snapshot", f"error_{type(exc).__name__}")
        return None, None
    finally:
        if resp is not None:
            resp.close()
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
