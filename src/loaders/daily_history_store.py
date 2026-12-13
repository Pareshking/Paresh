"""The Sectors and Market pages' daily history, built by the nightly job and published (S304 B).

Owner, 13 Dec 2026: "Build it in the nightly job and publish it". src/ui/daily_history.frame fills the
ranking frame's weekly stretch (before 30 Sep 2024) from NSE's long daily file, so a reading a year or
more back counts sessions, not weeks. On the first visit to Sectors or Market after each new price
frame the app built that fill itself: 2.7 s on this machine for 2,533 sessions x 750 stocks, more on
Streamlit Cloud's shared core, while the reader waited.

The fill is a pure function of three things: the ranking frame, the long file's columns over its span,
and the code. scripts/build_daily_history.py builds it with build() each night and publishes it to R2.
nse_long_prices.yml runs it right after publishing the long file, on the frame the ranking precompute
uses (scripts/sync_data.ranking_source). It is not built in the daily sync, because the long file is
rebuilt after that sync: the daily sync would stamp the night before's long file, and the copy would
never match. The app takes it with published() only when all
three fingerprints match the inputs it holds and the frame it read hashes to the result's own
fingerprint, stamped beside them. Otherwise it builds the fill itself, exactly as before.

IT IS AN ACCELERATOR, NOT A DEPENDENCY, as src/loaders/ranking_store.py is: every failure returns None.
R2 only, no release copy: when R2 cannot serve it the app builds the fill, which costs the seconds this
saves and nothing else. It is read without app_source.fetch_latest, which marks the pages' footer
"backup copy" when R2 fails: that note is for data the pages show, and this copy only saves time.

Readers: src/ui/daily_history._built (the Sectors and Market pages' history_prices). Not the
Dashboard's (`daily_history.frame(px[ranked])`, the ranked stocks only, a different frame) nor a stock
page's (`stock_close`, one stock): their frames are not the one published, so they build as before.
"""

from __future__ import annotations

import io
import json

import pandas as pd

from src.core import startup_metrics as metrics
from src.core.logger import logger

DATASET = "snapshots/daily_history"
FILE = "daily_history.parquet"
META_KEY = b"umiya_daily_history_contract"
# A real history for 750 stocks is ~11 MB; an error page or an empty frame is not.
MIN_PLAUSIBLE_BYTES = 10_000
# The inputs that must match, in the order a miss reports them.
TERMS = ("code_fingerprint", "frame_fingerprint", "long_fingerprint")


def long_columns(prices: pd.DataFrame) -> tuple[pd.DataFrame | None, str]:
    """The long file's closes for `prices`' stocks over its span, and their fingerprint ("-" when none).

    One function for the job and the app, so the two read the same columns from the same date."""
    from src.engine.pipeline import price_fingerprint
    from src.loaders import nse_long

    long = nse_long.load_columns(prices.columns, start=pd.DatetimeIndex(prices.index)[0])
    return long, (price_fingerprint(long) if long is not None else "-")


def contract(*, frame_fingerprint: str, long_fingerprint: str, code_fingerprint: str,
             out_fingerprint: str, as_of: str = "") -> dict[str, str]:
    """The three inputs, the result's own fingerprint, and the frame's last session (for the log only)."""
    return {"frame_fingerprint": frame_fingerprint, "long_fingerprint": long_fingerprint,
            "code_fingerprint": code_fingerprint, "out_fingerprint": out_fingerprint, "as_of": as_of}


def build(prices: pd.DataFrame, path: str) -> dict[str, str] | None:
    """The nightly job's side: fill `prices` (the ranking frame) and write it to `path` with its contract.

    None, and nothing written, when there is nothing to fill (no long file): the app then serves
    `prices` itself, as it does today. Raises on any other failure; the job reports it."""
    from src.core import disk_memo
    from src.engine.pipeline import price_fingerprint
    from src.loaders import price_source

    long, long_fp = long_columns(prices)
    out, report = price_source.daily_history(prices, long)
    if out is prices:
        return None
    terms = contract(frame_fingerprint=price_fingerprint(prices), long_fingerprint=long_fp,
                     code_fingerprint=disk_memo.code_fingerprint(), out_fingerprint=price_fingerprint(out),
                     as_of=str(pd.DatetimeIndex(prices.index)[-1].date()))
    write(path, out, terms)
    logger.info("Daily history built: %d prices filled for %d stocks, %d sessions added -> %s",
                report.get("cells", 0), report.get("symbols", 0), report.get("sessions_added", 0), path)
    return terms


def write(path: str, out: pd.DataFrame, terms: dict[str, str]) -> str:
    """`out` with its contract inside the parquet's own metadata (no sidecar to arrive out of step)."""
    import os

    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pa.Table.from_pandas(out, preserve_index=True)
    meta = dict(table.schema.metadata or {})
    meta[META_KEY] = json.dumps(terms).encode("utf-8")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    pq.write_table(table.replace_schema_metadata(meta), path, compression="zstd")
    return path


def read(body: bytes) -> tuple[pd.DataFrame | None, dict | None]:
    """The frame and its contract from a published file's bytes, or (None, None). Never raises."""
    try:
        import pyarrow.parquet as pq

        table = pq.read_table(io.BytesIO(body))
        raw = (table.schema.metadata or {}).get(META_KEY)
        return table.to_pandas(), (json.loads(raw.decode("utf-8")) if raw else None)
    except Exception as exc:  # noqa: BLE001  an unreadable copy is built instead
        logger.info("Published daily history unreadable (%s); building it.", type(exc).__name__)
        return None, None


def _from_r2() -> bytes | None:
    """The newest verified revision on R2 (size and SHA-256 checked against its manifest), or None."""
    try:
        from src.loaders.app_source import r2_config
        from src.storage.r2 import R2Archive
        from src.storage.reader import R2DatasetReader

        config = r2_config()
        if config is None:
            metrics.note("daily_history_r2", "not_configured")
            return None
        reader = R2DatasetReader(R2Archive(config))
        return reader.read_bytes(reader.resolve_current(DATASET))
    except Exception as exc:  # noqa: BLE001  the app builds the fill instead
        metrics.note("daily_history_r2", type(exc).__name__)
        logger.info("Published daily history not read from R2 (%s); building it.", type(exc).__name__)
        return None


def published(frame_fingerprint: str, long_fingerprint: str, code_fingerprint: str,
              *, fetch=_from_r2) -> tuple[pd.DataFrame, str] | None:
    """The app's side: (the published history, its fingerprint) when it was built from exactly these
    inputs, else None. Noted in the startup metrics as daily_history_published: hit, or miss_<why>."""
    from src.engine.pipeline import price_fingerprint

    def miss(why: str) -> None:
        metrics.note("daily_history_published", f"miss_{why}")
        logger.info("Published daily history not used (%s); building it.", why.replace("_", " "))

    body = fetch()
    if body is None or len(body) < MIN_PLAUSIBLE_BYTES:
        miss("none")
        return None
    frame, terms = read(body)
    if frame is None or frame.empty or not terms:
        miss("unreadable")
        return None
    expected = {"frame_fingerprint": frame_fingerprint, "long_fingerprint": long_fingerprint,
                "code_fingerprint": code_fingerprint}
    for term in TERMS:
        if str(terms.get(term, "")) != str(expected[term]):
            miss(term.removesuffix("_fingerprint"))
            return None
    out_fp = price_fingerprint(frame)
    if out_fp != terms.get("out_fingerprint"):
        miss("out")
        return None
    metrics.note("daily_history_published", "hit")
    logger.info("Published daily history used (%s, %d sessions x %d stocks).",
                terms.get("as_of", "?"), frame.shape[0], frame.shape[1])
    return frame, out_fp
