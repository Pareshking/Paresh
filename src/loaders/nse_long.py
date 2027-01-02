"""The long NSE price file the 2010+ backtest runs on, read from the data-latest release.

scripts/build_nse_long_prices.py writes it from R2's NSE bhavcopy (2008 to date)
and nse_long_prices.yml uploads it weekly:

    nse_long_close.parquet   closes adjusted for splits, bonuses, consolidations,
                             demergers (price-confirmed), rights issues priced under
                             the market and dividends of 10% or more
                             (docs/DATA_CORRECTNESS.md §2a), renames joined
    nse_long_value.parquet   traded value per session, Rs crore
    nse_long_report.json     what the build found

The files are cached in DATA_DIR, each with the revision it is (a `.revision`
file beside it: R2's SHA-256, or the release asset's ETag). A copy is kept while
it is the revision published now and replaced as soon as it is not, whatever
its age (S214; the 24-hour copy kept a republished week out for a day, the flaw
S210 fixed for the NSE closes). When neither R2 nor the release can be asked,
the copy on disk is used as it is, with a warning past CACHE_TTL_S. Never
raises: anything unreachable returns None and the page says so.

Where they come from (S142, owner 17 Nov 2026: "Yes weekly"): R2 first, the
same weekly build published as R2_DATASETS, each revision checked against its
SHA-256 by the reader; the release only when R2 is off or cannot serve them.
"Off" is R2_STREAMLIT_READER_ENABLED unset, or no keys where every loader
looks for them, app_source.r2_config(): the environment, then Streamlit's [r2]
secrets (S264 C02-023). The flag is the long file's alone: the other loaders
read R2 whenever the keys are there.
The release links stop working for the app if the repository goes private.
The value and report files are taken from the same build date as the closes
(as_of = the last session), so one read never mixes two weeks.

With config.ONE_PRICE_FILE on, load, load_columns, load_value, names and published
answer from the one price file, 1997 to date (src/loaders/price_history.py, S402):
the same columns from the same first day, so no caller knows. The three files
above are read when it is off or that file cannot be had.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from src.core.config import DATA_DIR, NSE_LONG_BASE_URL
# The app's own logger: under getLogger(__name__) these lines never reached the
# Streamlit Cloud log (owner's log of 17 Nov 2026 had none), so whether the
# Backtest's long file came from R2 or the release could not be read there.
from src.core.logger import logger
from src.loaders import price_history


# The long file's first session: scripts/build_nse_long_prices.py starts NSE's bhavcopy here, so the all-time
# high the Backtest can read starts here too (the Backtest and Configuration forms quote it; S264 C08-022, C08-032).
FIRST_DAY = pd.Timestamp("2008-01-01")

CLOSE_FILE = "nse_long_close.parquet"
VALUE_FILE = "nse_long_value.parquet"
REPORT_FILE = "nse_long_report.json"
# Only for the log: a copy older than this, used because nothing could be asked, is a warning.
CACHE_TTL_S = 24 * 3600
TIMEOUT_S = 120

# nse_long_prices.yml publishes the three files here every Saturday; the report
# (JSON) as a one-row table, report_to_parquet(), because the R2 publisher reads
# parquet. Retention keeps the newest two dates (scripts/r2_retention.py).
R2_DATASETS = {
    CLOSE_FILE: "prices/nse_long_close",
    VALUE_FILE: "prices/nse_long_value",
    REPORT_FILE: "prices/nse_long_report",
}
REPORT_COLUMN = "report_json"


def _dataset(name: str) -> str:
    return R2_DATASETS.get(name) or price_history.R2_DATASETS[name]


def _is_closes(name: str) -> bool:
    """Whether the one price file answers for `name`: the setting is on and it is the closes that are asked for."""
    return name == CLOSE_FILE and price_history.on()


def report_to_parquet(report_json: Path | str, out: Path | str) -> Path:
    """The build report as a one-row parquet: as_of (its last session) and the JSON text."""
    text = Path(report_json).read_text(encoding="utf-8")
    last = json.loads(text).get("last_session")
    if not last:
        raise ValueError("the report has no last_session to date it by")
    out = Path(out)
    pd.DataFrame({"as_of": [str(last)], REPORT_COLUMN: [text]}).to_parquet(out, index=False)
    return out


def _report_text(parquet_bytes: bytes) -> bytes:
    from io import BytesIO

    frame = pd.read_parquet(BytesIO(parquet_bytes))
    return str(frame[REPORT_COLUMN].iloc[0]).encode("utf-8")


def _revision_file(path: Path) -> Path:
    return path.with_name(path.name + ".revision")


def _held_revision(path: Path) -> str | None:
    """The revision the copy on disk was saved as, or None (no copy, or saved before S214)."""
    try:
        return _revision_file(path).read_text(encoding="utf-8").strip() or None if path.exists() else None
    except OSError:
        return None


def _write(cache: Path, name: str, data: bytes, revision: str) -> Path:
    cache.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=cache, suffix=".part")
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    path = cache / name
    os.replace(tmp, path)
    _revision_file(path).write_text(revision, encoding="utf-8")
    return path


def _stale(path: Path, name: str) -> Path | None:
    """The copy on disk when nothing could be asked: used as it is, logged as unchecked."""
    if not path.exists():
        return None
    age_h = (time.time() - path.stat().st_mtime) / 3600
    (logger.info if age_h * 3600 < CACHE_TTL_S else logger.warning)(
        "Long NSE file %s: neither R2 nor the release answered; using the copy on disk "
        "(%.0f h old, revision %s) unchecked.", name, age_h, (_held_revision(path) or "unknown")[:16])
    return path


def _note_source(name: str, path: Path | None, how: str) -> None:
    """Which revision a page read and how (S214): "r2:<sha16> held", "release:<etag> downloaded", in the
    page's hidden metrics, so production's answer is read from the site rather than its log."""
    try:
        from src.core import startup_metrics as metrics
        held = (_held_revision(path) if path is not None else None) or "none"
        metrics.note(f"{name.split('.')[0]}_revision", f"{held[:24]} {how}")
    except Exception:  # noqa: BLE001  telemetry never breaks a load
        pass


def _from_r2(name: str, cache: Path, as_of: str | None = None, dataset: str | None = None) -> tuple[Path | None, str | None]:
    """(cached path, as_of) of `name` at R2's current revision, or (None, None) when R2 is off or fails.

    Off is the flag unset or `app_source.r2_config()` answering None; the keys are read as the NSE
    closes, the app pack, the ranking store and the price source read them (S264 C02-023). The flag
    is kept: without it every job holding R2 keys (the CI builds of published files) would read R2's
    copy of the long file where it reads the release's today.

    The copy on disk is kept when it was saved as that revision; otherwise the
    revision is read (size and SHA-256 checked against the manifest)."""
    try:
        from r2.consumers import r2_streamlit
        from src.loaders.app_source import r2_config

        config = r2_config() if r2_streamlit.enabled() else None
        if config is None:
            return None, None
        from src.storage.r2 import R2Archive
        from src.storage.reader import R2DatasetReader

        reader = R2DatasetReader(R2Archive(config))
        ref = reader.resolve_current(dataset or _dataset(name), as_of=as_of)
        revision = f"r2:{ref.revision_sha256}"
        PUBLISHED_AT[revision] = str((getattr(ref, "manifest", None) or {}).get("created_at") or "")
        path = cache / name
        if _held_revision(path) == revision:
            _note_source(name, path, "held")
            _just_read(path, revision, as_of)
            return path, ref.as_of
        data = reader.read_bytes(ref)          # size and SHA-256 checked against the manifest
        if name == REPORT_FILE:
            data = _report_text(data)
        path = _write(cache, name, data, revision)
        _note_source(name, path, "downloaded")
        _just_read(path, revision, as_of)
        logger.info("Long NSE file %s from R2 (as_of %s, revision %s).", name, ref.as_of, ref.revision_sha256[:16])
        return path, ref.as_of
    except Exception as exc:  # noqa: BLE001  the release is the fallback
        logger.info("Long NSE file %s not read from R2 (%s); trying the release.", name, type(exc).__name__)
        return None, None


def _fetch(name: str, base: str, cache: Path, as_of: str | None = None,
           try_r2: bool = True, dataset: str | None = None) -> Path | None:
    """The asset on disk at the revision published now: R2's, else the release's (its ETag,
    asked with a one-byte ranged GET, as nse_prices does: HEAD gives 401 on the signed
    URL); the copy on disk if neither answers; None if there is nothing at all."""
    path = cache / name
    if try_r2:
        got, _ = _from_r2(name, cache, as_of, *((dataset,) if dataset else ()))
        if got is not None:
            return got
    url = f"{base}/{name}"
    try:
        probe = requests.get(url, headers={"Range": "bytes=0-0"}, timeout=30, stream=True)
        try:
            etag = probe.headers.get("ETag", "").strip() if probe.status_code in (200, 206) else ""
            code = probe.status_code
        finally:
            probe.close()
        if code not in (200, 206):
            logger.info("Long NSE file %s unavailable (HTTP %s).", name, code)
            return _stale(path, name)
        if etag and _held_revision(path) == f"release:{etag}":
            _note_source(name, path, "held")
            _just_read(path, f"release:{etag}")
            return path
        resp = requests.get(url, timeout=TIMEOUT_S)
        if resp.status_code != 200 or not resp.content:
            logger.info("Long NSE file %s unavailable (HTTP %s).", name, resp.status_code)
            return _stale(path, name)
        tag = resp.headers.get("ETag", "").strip() or etag
        out = _write(cache, name, resp.content, f"release:{tag}" if tag else "release:unknown")
        _note_source(name, out, "downloaded")
        _just_read(out, f"release:{tag}" if tag else "release:unknown")
        return out
    except Exception as exc:  # noqa: BLE001  a stale copy beats none
        logger.info("Long NSE file %s fetch failed (%s).", name, type(exc).__name__)
        return _stale(path, name)


# published(): (time of the last question, the answer, when R2 last gave it). The closes alone; load() and load_columns() ask each time, as before.
PUBLISHED_RECHECK_S = 600
R2_SILENT_S = 6 * 3600                  # so long the last answer of R2 stands while R2 does not answer
_PUBLISHED: dict[str, tuple[float, str | None, float | None]] = {}
PUBLISHED_AT: dict[str, str] = {}       # a revision -> when it was published, where R2 says it


def _just_read(path: Path, revision: str, as_of: str | None = None) -> None:
    """A page has just read this revision, so published() tells it from now on: the answer of nine minutes ago would stand for the file before, and what was made
    from the new one be kept under the old one's name (S456). The release's only where it gave the name so far; not a reading of a day that was asked for."""
    asked, now = _PUBLISHED.get(str(path)), time.monotonic()
    if revision.startswith("r2:") and not as_of:
        _PUBLISHED[str(path)] = (now, revision, now)
    elif revision.startswith("release:") and asked is not None and asked[2] is None:
        _PUBLISHED[str(path)] = (now, revision, None)


def asked_lately(name: str = CLOSE_FILE, cache: Path | str = DATA_DIR) -> bool:
    """Whether published() has its answer at hand."""
    asked = _PUBLISHED.get(str(Path(cache) / name))
    return asked is not None and time.monotonic() - asked[0] < PUBLISHED_RECHECK_S


def published(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR, name: str = CLOSE_FILE, dataset: str | None = None) -> str | None:
    """The revision of the closes (or of `name`, the build's report; a file of another module with its `dataset`) that load() would read now, without reading them: what R2's pointer names, else the release's ETag, else the
    copy on disk; None when there is none. Asked at most every PUBLISHED_RECHECK_S.
    While R2 does not answer its last answer stands, and it is asked again in a minute: the release names the same closes another way, and one question
    that failed gave every kept page of the site a new name for ten minutes (S415). Once load() has written the release's copy here, that copy gives the name (S422).
    For the names of the new pages' figures (src/newlook/lib/version.py), which must not cost 19 MB after a restart (S393)."""
    if dataset is None and _is_closes(name) and (one := published(base, cache, price_history.CLOSE_FILE)) is not None:
        return one                      # with its `dataset` a file is asked for itself
    path = Path(cache) / name
    key, now = str(path), time.monotonic()
    asked = _PUBLISHED.get(key)
    if asked is not None and now - asked[0] < PUBLISHED_RECHECK_S:
        return asked[1]
    found, said, at = _named_on_r2(name, *((dataset,) if dataset else ())), asked[2] if asked else None, now
    if found is not None:
        said = now
    elif said is not None and now - said < R2_SILENT_S and not (_held_revision(path) or "").startswith("release:"):
        found, at = asked[1], now - PUBLISHED_RECHECK_S + 60
    else:
        found = _named_by_release(base, name) or _held_revision(path)
    _PUBLISHED[key] = (at, found, said)
    return found


def held_closes(cache: Path | str = DATA_DIR) -> str:
    """The name of the file on this machine's disk that holds the closes the site reads."""
    one = price_history.CLOSE_FILE
    return one if price_history.on() and (Path(cache) / one).is_file() else CLOSE_FILE


def _as_published(base: str, cache: Path, name: str = CLOSE_FILE) -> Path | None:
    """The closes on disk while they are the revision published() named; None when they are not, or no copy is here."""
    path = cache / name
    named = published(base, cache, name)
    return path if named and _held_revision(path) == named else None


def _named_on_r2(name: str = CLOSE_FILE, dataset: str | None = None) -> str | None:
    try:
        from r2.consumers import r2_streamlit
        from src.loaders.app_source import r2_config

        config = r2_config() if r2_streamlit.enabled() else None
        if config is None:
            return None
        from src.storage.r2 import R2Archive
        from src.storage.reader import R2DatasetReader

        ref = R2DatasetReader(R2Archive(config)).resolve_current(dataset or _dataset(name))
        PUBLISHED_AT[f"r2:{ref.revision_sha256}"] = str((ref.manifest or {}).get("created_at") or "")
        return f"r2:{ref.revision_sha256}"
    except Exception as exc:  # noqa: BLE001  the release is asked next, as _fetch does
        logger.info("Long NSE file: its revision on R2 not read (%s).", type(exc).__name__)
        return None


def _named_by_release(base: str, name: str = CLOSE_FILE) -> str | None:
    try:
        probe = requests.get(f"{base}/{name}", headers={"Range": "bytes=0-0"}, timeout=30, stream=True)
        try:
            etag = probe.headers.get("ETag", "").strip() if probe.status_code in (200, 206) else ""
        finally:
            probe.close()
        return f"release:{etag}" if etag else None
    except Exception:  # noqa: BLE001  the copy on disk is what a page would read then
        return None


def load(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR, *,
         with_value: bool = True) -> tuple[pd.DataFrame, pd.DataFrame | None, dict] | None:
    """(adjusted closes, traded value in Rs Cr, build report), or None if unavailable.

    with_value=False leaves the traded-value file (~24 MB) undownloaded and
    returns None in its place: it is read only when a liquidity floor is set,
    so the first open of the history tab fetches half as much (owner,
    2026-10-03: the file must not make the backtest load late).
    """
    cache = Path(cache)
    if price_history.on() and (one := price_history.load(base, cache)) is not None:
        value = price_history.load_value(base, cache) if with_value else None
        if not with_value or value is not None:
            return one[0], value, one[2]
    names = (CLOSE_FILE, REPORT_FILE) + ((VALUE_FILE,) if with_value else ())
    # The closes first; the other files from the same build date when they come from R2.
    got, as_of = _from_r2(CLOSE_FILE, cache)
    paths = {CLOSE_FILE: got or _fetch(CLOSE_FILE, base, cache, try_r2=False)}
    paths.update({n: _fetch(n, base, cache, as_of) for n in names if n != CLOSE_FILE})
    if any(p is None for p in paths.values()):
        return None
    try:
        close = pd.read_parquet(paths[CLOSE_FILE])
        report = json.loads(paths[REPORT_FILE].read_text(encoding="utf-8"))
        value = pd.read_parquet(paths[VALUE_FILE]) if with_value else None
    except Exception as exc:  # noqa: BLE001
        logger.info("Long NSE file unreadable (%s).", type(exc).__name__)
        return None
    close.index = pd.DatetimeIndex(close.index)
    if close.empty:
        return None
    if value is not None:
        value.index = pd.DatetimeIndex(value.index)
        value = value.astype("float32")
    # float32 as stored: 16 years x 1,400 names is ~27 MB a field, not 54.
    return close.astype("float32"), value, report


def load_columns(columns, base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR,
                 start: str | pd.Timestamp | None = None, lately: bool = False) -> pd.DataFrame | None:
    """The adjusted closes of `columns` only (those the file has), from `start`, or None.

    For the pages that read history a year or more back (S193 B: Market, Sectors,
    a stock's chart): reading the columns asked for keeps the whole file (~29 MB
    in memory) out of a page that needs one stock or one universe. Same file and
    revision rules as load(); never raises. `lately`: what published() was told in
    the last ten minutes will do, for a page that is made for one share after another
    (the question took 0.3 of its 0.45 s; S393).
    """
    wanted = list(dict.fromkeys(str(c) for c in columns))
    if not wanted:
        return None
    cache = Path(cache)
    if price_history.on():
        name = price_history.CLOSE_FILE
        got = price_history.read((_as_published(base, cache, name) if lately else None) or _fetch(name, base, cache))
        if got is not None:
            close = price_history.from_split(got, wanted)
            if close is not None and start is not None:
                close = close[close.index >= pd.Timestamp(start)]
            return None if close is None or close.empty else close
    path = (_as_published(base, cache) if lately else None) or _from_r2(CLOSE_FILE, cache)[0]
    path = path or _fetch(CLOSE_FILE, base, cache, try_r2=False)
    if path is None:
        return None
    try:
        import pyarrow.parquet as pq

        names = set(pq.read_schema(path).names)
        keep = [c for c in wanted if c in names]
        if not keep:
            return None
        close = pd.read_parquet(path, columns=keep)
    except Exception as exc:  # noqa: BLE001
        logger.info("Long NSE file unreadable (%s).", type(exc).__name__)
        return None
    close.index = pd.DatetimeIndex(close.index)
    if start is not None:
        close = close[close.index >= pd.Timestamp(start)]
    return None if close.empty else close.astype("float32")


def names(cache: Path | str = DATA_DIR) -> list[str]:
    """Every share the closes on this machine's disk hold; empty when no copy is here. Nothing is fetched."""
    import pyarrow.parquet as pq

    path = Path(cache) / held_closes(cache)
    if not path.is_file():
        return []
    if path.name == price_history.CLOSE_FILE and (got := price_history.read(path)) is not None:
        return price_history.late(got[0], got[1])
    return [c for c in pq.read_schema(path).names if c != "date" and not c.startswith("__")]


# The steps of the last months travel in the build's report with the closes around them, for the ranking on a day the two-year NSE closes do not
# hold yet: those are extended once a month, after the evening the buy and sell list is made for (nse_prices.middle_close, S402).
LATE_DAYS, LATE_BEFORE = 75, 10         # as far back as a step may lie, for a month end that failed once; the sessions before it


def late_closes(close: pd.DataFrame, report: dict[str, Any]) -> dict[str, dict[str, float]]:
    """{share: {day: adjusted close}} of every share with a payout or a split-off of `report` in the last LATE_DAYS, from LATE_BEFORE sessions before it."""
    out: dict[str, dict[str, float]] = {}
    since = close.index[-1] - pd.Timedelta(days=LATE_DAYS)
    first: dict[str, pd.Timestamp] = {}
    for share, day, *more in [*report.get("payouts", []), *report.get("demergers", [])]:
        if share in close.columns and pd.Timestamp(more[0] if len(more) > 1 else day) >= since:
            first[share] = min(first.get(share, pd.Timestamp(day)), pd.Timestamp(day))
    for share, day in sorted(first.items()):
        held = close[share].dropna()
        held = held.iloc[max(int(held.index.searchsorted(day)) - LATE_BEFORE, 0):]
        out[share] = {str(d.date()): float(v) for d, v in held.items()}
    return out


def report_path(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> Path | None:
    """The build's report as published now, on disk; None when there is none. Asked for at most every PUBLISHED_RECHECK_S while the copy here is that one."""
    return _as_published(base, Path(cache), REPORT_FILE) or _fetch(REPORT_FILE, base, Path(cache))


def late_steps(after: pd.Timestamp, shares, base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> dict[str, Any]:
    """{"payouts", "demergers", "closes"} of `shares` whose step ends after the session `after`, from the last night's build; {} when there is none."""
    path = report_path(base, cache)
    if path is None:
        logger.warning("No report of the nightly price build: a large payout or a split-off after %s stays a fall in the ranking.", pd.Timestamp(after).date())
        return {}
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        closes, want = report.get("late_closes") or {}, set(shares)
        paid = [(s, str(d)[:10], float(f)) for s, d, f in report.get("payouts", []) if s in want and s in closes and pd.Timestamp(d) > after]
        left = [(s, str(a)[:10], str(b)[:10], float(f)) for s, a, b, f in report.get("demergers", []) if s in want and s in closes and pd.Timestamp(b) > after]
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        logger.warning("The nightly price build's report could not be read (%s: %s).", type(exc).__name__, exc)
        return {}
    return {"payouts": paid, "demergers": left, "closes": {s: closes[s] for s in sorted({s for s, *_ in [*paid, *left]})}} if paid or left else {}


def demergers_left(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> list[tuple[str, str]] | None:
    """[(code, ex-date)] of every split-off on NSE's list that the published file has not taken out, as its build found them; None when that is not known."""
    path = _fetch(REPORT_FILE, base, Path(cache))
    if path is None:
        return None
    try:
        lines = json.loads(path.read_text(encoding="utf-8")).get("demergers_not_taken_out")
        return None if lines is None or any(str(q).startswith("not checked") for q in lines) else [(s, d) for s, d in (str(q).split(":")[0].split(" ") for q in lines)]
    except (OSError, ValueError, AttributeError) as exc:
        logger.info("The long file's report could not be read (%s).", type(exc).__name__)
        return None


def load_value(base: str = NSE_LONG_BASE_URL, cache: Path | str = DATA_DIR) -> pd.DataFrame | None:
    """The traded-value file alone (Rs Cr), or None if unavailable."""
    if price_history.on() and (one := price_history.load_value(base, cache)) is not None:
        return one
    path = _fetch(VALUE_FILE, base, Path(cache))
    if path is None:
        return None
    try:
        value = pd.read_parquet(path)
    except Exception as exc:  # noqa: BLE001
        logger.info("Long NSE value file unreadable (%s).", type(exc).__name__)
        return None
    value.index = pd.DatetimeIndex(value.index)
    return value.astype("float32")


def average_value(value: pd.DataFrame) -> pd.DataFrame:
    """Trailing average traded value in Rs crore: the input liquidity.passes() reads."""
    from src.engine import liquidity

    return liquidity.average_traded_value(value)
