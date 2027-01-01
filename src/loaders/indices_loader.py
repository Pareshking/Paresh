"""
Index constituents loader with live official NSE sync, multi-tier caching, and local fallbacks.
"""

from __future__ import annotations

import io
import json
import math
import os
import time
from datetime import UTC, datetime
from typing import Any
from collections.abc import Sequence

import pandas as pd
import requests
import streamlit as st

from src.core.config import (
    DATA_DIR,
    HTTP_HEADERS,
    INDICES_LOCAL,
    INDICES_URLS,
    RECORDED_INDICES_LOCAL,
    RECORDED_INDICES_URLS,
    REPO_DATA_DIR,
    SHORT_FORMS,
)
from src.core.logger import logger
from src.core.tickers import is_tradeable_symbol
from src.engine.extra_universe import UNCLASSIFIED
from src.loaders.app_pack import resolve as _pack

SYNC_META_FILE = os.path.join(REPO_DATA_DIR, "indices_sync_meta.json")

# When each constituent CSV in data/indices/ was last written from a live
# download, under this key in the sync metadata. It is additive and feeds no
# displayed figure: "last_synced", "total_stocks" and "indices" still move only
# on a complete five-index sync (see sync_official_nse_indices below).
LOCAL_FETCH_KEY = "local_csv_fetched"


def _local_max_age_s() -> float:
    """How old the committed CSV may be before it is downloaded again.

    The daily sync writes and COMMITS data/indices/*.csv, so a checkout that is
    up to a day old already holds the bytes a download would return. 24 hours
    is one cadence of the job that writes them: miss a night and the readers go
    back to downloading, exactly as they did before this cache existed.
    """
    return float(os.getenv("INDICES_LOCAL_MAX_AGE_S", 24 * 3600))


def _download_memo_s() -> float:
    """How long one process may reuse a CSV it has already downloaded.

    run_daily_sync() downloads the five lists in step 1 and then loads the
    universe in step 2, seconds later, in the same process: 11 requests for 6
    files. Minutes, not hours -- fetch_indices_data's own TTL is an hour, and a
    warm app asking again after that must really ask.
    """
    return float(os.getenv("INDICES_DOWNLOAD_MEMO_S", 600))


# url -> (time.monotonic() when fetched, decoded CSV text). Written by every
# live download, read only by _fetch_indices_impl: a reader may reuse bytes
# this process just fetched, but the Configuration tab's "sync now" button
# (sync_official_nse_indices(force=True)) must always really ask.
_DOWNLOAD_MEMO: dict[str, tuple[float, str]] = {}
# Why the last download of a URL that returned None had its body refused, so the
# sync's error names the reason ("40 rows, fewer than 135"), not "fetch failed".
_REFUSED: dict[str, str] = {}


def _memoised(url: str) -> str | None:
    hit = _DOWNLOAD_MEMO.get(url)
    if hit is None:
        return None
    age = time.monotonic() - hit[0]
    if age > _download_memo_s():
        return None
    return hit[1]


def reset_download_memo() -> None:
    """Forget what this process has downloaded (tests; a long-lived process)."""
    _DOWNLOAD_MEMO.clear()


def _download_index_csv(
    idx_name: str,
    url: str,
    delays: Sequence[float],
    check=None,
    use_memo: bool = False,
) -> str | None:
    """Download one constituent CSV, at most once per URL per process.

    `delays` is how long to wait after each failed attempt (0 for none), so
    each caller keeps its own retry rhythm. `check(text)` returns why a 200's
    body cannot be used ("" when it can): a refused body is logged, tried
    again, and never memoised, so no reader is handed it later.
    """
    if use_memo:
        memo = _memoised(url)
        if memo is not None:
            logger.debug("%s: reusing the copy this process already downloaded.", idx_name)
            return memo
    _REFUSED.pop(url, None)
    for attempt, delay in enumerate(delays):
        try:
            resp = requests.get(url, headers=HTTP_HEADERS, timeout=15)
            if resp.status_code == 200 and len(resp.content) > 200:
                text = resp.content.decode("utf-8-sig", errors="replace")
                problem = check(text) if check is not None else ""
                if not problem:
                    _REFUSED.pop(url, None)
                    _DOWNLOAD_MEMO[url] = (time.monotonic(), text)
                    return text
                _REFUSED[url] = problem
                logger.warning(f"{idx_name}: download refused, {problem} (attempt {attempt+1}/{len(delays)})")
            else:
                logger.warning(
                    f"{idx_name}: HTTP {resp.status_code} (attempt {attempt+1}/{len(delays)})"
                )
        except Exception as e:
            logger.warning(f"Attempt {attempt+1}/{len(delays)} failed for {idx_name}: {e}")
        if delay:
            time.sleep(delay)
    return None


# The lists this process read from the committed copy because the download failed or was refused
# (Layer 2 of _fetch_indices_impl), with why. The nightly job names each one (list_failures).
FALLBACKS: dict[str, str] = {}


def list_failures(meta: dict[str, Any] | None) -> dict[str, str]:
    """Every constituent list this process did not download, with why: the ranked lists the sync could not
    fetch (`last_attempt_errors`), the recorded ones (`last_attempt_recorded_errors`, the Nifty 1000 and 500) and any
    list a later load fell back to (FALLBACKS, the Total Market). Each is read from its committed copy, so a
    change NSE made since that copy was written is in neither the night's rankings nor its membership record
    (S197: a missed day is reported, not bridged in silence)."""
    meta = meta or {}
    out = dict(meta.get("last_attempt_errors") or {})
    out.update(meta.get("last_attempt_recorded_errors") or {})
    for name, why in FALLBACKS.items():
        out.setdefault(name, why)
    return out


def list_failure_warnings(meta: dict[str, Any] | None) -> list[str]:
    """One `::warning::` line per list in list_failures, for the nightly job (scripts/sync_data.py). A failed
    list download was a log line only, which the alert on green runs (scripts/alert_green_scan.py, S116) does
    not read: a night ranked and recorded on the previous list said nothing, and on a signal night that list
    chooses the month's book."""
    return [f"::warning::{name}'s constituent list was not downloaded tonight ({why}). Tonight's rankings and "
            "membership record use the committed copy, so a change NSE made since it was last downloaded is in "
            "neither; it is dated to the first night the list downloads (S197)."
            for name, why in sorted(list_failures(meta).items())]


# A recorded list shorter than this share of its name's count is a broken
# download, not a reconstitution: keep yesterday's file rather than record a
# mass exit (Nifty 1000 has 1,000 members by construction).
_RECORDED_MIN_ROWS = {"NIFTY 1000": 950, "NIFTY 500": 475}

# Every list is refused when it is shorter than this share of the copy it would replace. NSE's lists
# keep their size through a reconstitution (the Nifty 50 is 50 names, the Midcap 150 is 150), so a
# short one is a broken download, not an index event (S264 C02-007: a 40-name NIFTY NEXT 50 once
# reached main, and the universe lost 50 real stocks without a word).
_MIN_SHARE_OF_PREVIOUS = 0.9


def _rows_in(path: str | None) -> int | None:
    """Rows in the file at `path` itself (not the R2 pack's copy: this is the file a download replaces)."""
    if not path or not os.path.exists(path):
        return None
    try:
        return len(pd.read_csv(path))
    except (OSError, ValueError):
        return None


def _list_problem(idx_name: str, text: str | None, replaces: str | None = None) -> str:
    """Why a downloaded constituent list cannot be used, or "" when it can (S264 C02-007).

    The one check every download passes before it is memoised, written or read. It needs a symbol
    and an industry column (the reader skips a list without either, which dropped the whole index
    from the universe), and at least the name's floor (_RECORDED_MIN_ROWS) and 90% of the rows in
    the file at `replaces`, when there is one. It used to be a 200 of more than 200 bytes with a
    symbol column."""
    if text is None:
        return "no body"
    try:
        df = pd.read_csv(io.StringIO(text))
    except Exception as exc:  # noqa: BLE001 - any parse failure is a refusal, said
        return f"unreadable ({type(exc).__name__})"
    cols = {str(c).strip().lower() for c in df.columns}
    if not cols & {"symbol", "ticker"}:
        return "no symbol column"
    if not cols & {"industry", "sector", "macro economic sector"}:
        return "no industry column"
    floor = _RECORDED_MIN_ROWS.get(idx_name, 1)
    before = _rows_in(replaces)
    if before:
        floor = max(floor, math.ceil(before * _MIN_SHARE_OF_PREVIOUS))
    if len(df) < floor:
        return f"{len(df)} rows, fewer than {floor}"
    return ""


def _sync_recorded_indices(results: dict[str, Any]) -> None:
    """Download the lists that are recorded but not ranked (RECORDED_INDICES_URLS).

    Kept out of results["downloaded"]/["errors"], which decide whether the
    ranked universe's sync was complete: a failed Nifty 1000 download must not
    mark the 750's sync as failed, nor its count enter the universe size.
    """
    results.setdefault("recorded", {})
    results.setdefault("recorded_errors", {})
    for idx_name, url in RECORDED_INDICES_URLS.items():
        path = RECORDED_INDICES_LOCAL[idx_name]
        text = _download_index_csv(idx_name, url, delays=(1, 1, 1),
                                   check=lambda t, _n=idx_name, _p=path: _list_problem(_n, t, _p))
        if text is None:
            why = f"{_REFUSED.get(url) or 'download failed'}; keeping the committed list"
            results["recorded_errors"][idx_name] = why
            logger.warning(f"[SYNC] {idx_name}: {why}")
            continue
        problem = _list_problem(idx_name, text, path)
        if problem:
            results["recorded_errors"][idx_name] = f"{problem}; keeping the committed list"
            logger.warning(f"[SYNC] {idx_name}: {problem}; keeping the committed list")
            continue
        df = pd.read_csv(io.StringIO(text))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        results["recorded"][idx_name] = {"count": len(df), "time": _stamp()}
        logger.info(f"[SYNC] Recorded {idx_name} ({len(df)} constituents) -> {path}")


def _now() -> datetime:
    """The sync stamps' clock: UTC, aware, so the zone is written with every stamp (S264 C01-020, C02-008).

    They were `datetime.now()` with no zone, which on GitHub's runners and the app's container is UTC: the
    same instants, now saying so. Configuration shows them in IST (config_view.sync_time_ist), and the
    "Latest" date (datasets.read_date) stays the UTC date it always read. The "03 Dec 2026, 20:45" texts
    keep their format, a UTC clock as before."""
    return datetime.now(UTC)


def _stamp() -> str:
    return _now().isoformat()


def committed_copy_age_s(idx_name: str, meta: dict[str, Any] | None = None) -> float | None:
    """Seconds since data/indices/<idx>.csv was last written from a download.

    None when there is no local file, or no record of one being fetched: an
    unstamped copy is treated as stale, so a reader downloads as before.
    """
    local_path = INDICES_LOCAL.get(idx_name)
    if not local_path or not os.path.exists(local_path):
        return None
    meta = get_sync_metadata() if meta is None else meta
    stamp = (meta.get(LOCAL_FETCH_KEY) or {}).get(idx_name)
    if not stamp:
        return None
    try:
        when = datetime.fromisoformat(str(stamp))
    except ValueError:
        return None
    # The stamps are UTC with the zone written (S264 C01-020); one with no zone was written by datetime.now()
    # before that and is read on this machine's clock, as it always was.
    when = when if when.tzinfo is not None else when.astimezone()
    return (datetime.now(UTC) - when).total_seconds()


def _committed_copy_is_fresh(idx_name: str, meta: dict[str, Any] | None = None) -> bool:
    age = committed_copy_age_s(idx_name, meta)
    return age is not None and 0 <= age <= _local_max_age_s()


def _record_local_fetches(fetched: dict[str, str], meta: dict[str, Any] | None = None) -> None:
    """Stamp the CSVs just written from a download, keeping every other key."""
    if not fetched:
        return
    meta = get_sync_metadata(packed=False) if meta is None else meta
    stamps = dict(meta.get(LOCAL_FETCH_KEY) or {})
    stamps.update(fetched)
    meta[LOCAL_FETCH_KEY] = stamps
    _save_sync_metadata(meta)


def get_sync_metadata(*, packed: bool = True) -> dict[str, Any]:
    """Reads index sync metadata from disk: the R2 pack's copy for a reader, the file itself for a
    writer (`packed=False`), which would otherwise write back a pack's older copy over stamps
    committed since (S264 C02-018)."""
    if os.path.exists(SYNC_META_FILE):
        try:
            with open(_pack(SYNC_META_FILE) if packed else SYNC_META_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception as exc:
            logger.warning("Unreadable %s (%s); treating as absent.", SYNC_META_FILE, type(exc).__name__)
    # Every key the successful path writes appears here too, holding None or a
    # zero. Callers may then read the shape unconditionally: a run that has
    # never succeeded reports "no sync yet" rather than a missing key, and a
    # failed run preserving these values keeps the same shape as a good one.
    return {
        "last_synced": None,
        "timestamp": None,
        "total_stocks": 0,
        "indices": {},
    }


def _save_sync_metadata(meta: dict[str, Any]) -> None:
    """Saves index sync metadata to disk."""
    try:
        os.makedirs(os.path.dirname(SYNC_META_FILE), exist_ok=True)
        with open(SYNC_META_FILE, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
    except Exception as e:
        logger.warning(f"Could not save sync metadata: {e}")


def sync_official_nse_indices(force: bool = True) -> dict[str, Any]:
    """
    Downloads live constituent CSVs directly from official niftyindices.com servers
    and writes them to data/indices/ on disk, keeping the repo 100% up to date with
    recent rebalances, mergers, and delistings.
    """
    results: dict[str, Any] = {"success": True, "downloaded": {}, "errors": {}}
    os.makedirs(os.path.join(DATA_DIR, "indices"), exist_ok=True)

    total_unique_stocks: set[str] = set()
    # idx -> when its committed CSV was written from this run's download.
    local_fetched: dict[str, str] = {}

    for idx_name, url in INDICES_URLS.items():
        if idx_name == "NIFTY TOTAL MARKET":
            continue  # Total Market is maintained as the canonical master CSV.

        downloaded_ok = False
        local_path = INDICES_LOCAL.get(idx_name)
        # Three attempts, a second apart, each refusing a 200 whose body fails
        # _list_problem. The memo is deliberately NOT read here: this is also
        # the Configuration tab's "sync now", and a forced sync must really
        # ask niftyindices.
        text_content = _download_index_csv(
            idx_name, url, delays=(1, 1, 1),
            check=lambda t, _n=idx_name, _p=local_path: _list_problem(_n, t, _p),
        )
        problem = (_REFUSED.get(url, "") if text_content is None
                   else _list_problem(idx_name, text_content, local_path))
        if problem:
            logger.warning(f"[SYNC] {idx_name}: {problem}; keeping the committed list")
        if text_content is not None and not problem:
            try:
                df = pd.read_csv(io.StringIO(text_content))
                df.columns = [c.strip() for c in df.columns]
                sym_col = next(
                    (c for c in df.columns if c.lower() in ("symbol", "ticker")),
                    None,
                )
                if sym_col and local_path:
                    os.makedirs(os.path.dirname(local_path), exist_ok=True)
                    with open(local_path, "w", encoding="utf-8") as f:
                        f.write(text_content)
                    logger.info(
                        f"[SYNC] Synced {idx_name} ({len(df)} constituents) -> {local_path}"
                    )
                    results["downloaded"][idx_name] = {
                        "count": len(df),
                        "status": "Updated",
                        "time": _stamp(),
                    }
                    total_unique_stocks.update(
                        df[sym_col].astype(str).str.strip().str.upper()
                    )
                    local_fetched[idx_name] = _stamp()
                    downloaded_ok = True
            except Exception as e:
                logger.warning(f"Could not store {idx_name}: {e}")

        if not downloaded_ok:
            results["errors"][idx_name] = (f"Download refused ({problem}); using existing fallback" if problem
                                           else "Live fetch failed; using existing fallback")
            results["success"] = False

    _sync_recorded_indices(results)

    # A run that fetched NOTHING must not stamp itself as a sync.
    #
    # This block used to overwrite last_synced unconditionally, so the run on
    # 2026-08-29 -- in which all five downloads failed, fifteen requests, not
    # one byte of constituent data -- recorded "last_synced: 29 Aug 2026,
    # 01:04" alongside "total_stocks: 0". The Configuration tab read that and
    # announced a green "Engine Active (0 Stocks)" under a reassuring
    # timestamp. The date recorded when the JOB RAN and was displayed as when
    # the DATA was refreshed, which are not the same fact and diverge exactly
    # when it matters.
    #
    # The headline figures now move only on a COMPLETE sync. A partial one
    # still writes each CSV it managed to fetch -- that is per-index and
    # already done above -- but its constituent count would be a real
    # undercount, and publishing an undercount as the universe size is how a
    # partial failure comes to look like a shrinking market.
    now = _now()
    meta = get_sync_metadata(packed=False)
    complete = bool(results["downloaded"]) and not results["errors"]

    if complete:
        meta.update({
            "last_synced": now.strftime("%d %b %Y, %H:%M"),
            "timestamp": now.isoformat(),
            "total_stocks": len(total_unique_stocks),
            "indices": results["downloaded"],
        })

    # Always recorded, success or not: "when did this last run" is a real
    # question, it is just a different one from "how current is the data".
    meta["last_attempt"] = now.strftime("%d %b %Y, %H:%M")
    meta["last_attempt_timestamp"] = now.isoformat()
    meta["last_attempt_fetched"] = len(results["downloaded"])
    meta["last_attempt_errors"] = results["errors"]
    meta["last_attempt_recorded_errors"] = results.get("recorded_errors") or {}
    meta["last_attempt_ok"] = complete

    # Which committed CSVs this run rewrote from a download, so the readers
    # below (and precompute_systems, and the app) can use them instead of
    # downloading the same bytes again.
    if local_fetched:
        stamps = dict(meta.get(LOCAL_FETCH_KEY) or {})
        stamps.update(local_fetched)
        meta[LOCAL_FETCH_KEY] = stamps

    _save_sync_metadata(meta)
    return meta


def _fetch_indices_impl(
    selected_indices: Sequence[str] | None = None,
    prefer_local: bool = True,
) -> pd.DataFrame:
    """Core logic to fetch, parse, and auto-persist index constituent CSVs.

    `prefer_local` (the default) reads the committed data/indices/*.csv when the
    sync metadata says they were downloaded within INDICES_LOCAL_MAX_AGE_S. The
    daily sync writes and commits those files, so a reader was downloading the
    same bytes the checkout already held -- 6 requests on every cold start and
    again every hour, and 6 more from precompute_systems minutes after the sync
    wrote them. The job that REFRESHES the files passes prefer_local=False, so
    nothing here can let a committed copy go unrefreshed: a day without a
    successful sync makes the stamps stale and every reader downloads again,
    exactly as before.
    """
    stock_map: dict[str, dict[str, Any]] = {}
    discarded: list[str] = []
    nse_failed: list[str] = []
    meta_now = get_sync_metadata()
    local_fetched: dict[str, str] = {}
    loaded: dict[str, int] = {}   # index -> members read, this call

    for idx_name, url in INDICES_URLS.items():
        csv_text: str | None = None
        is_live = False

        # Layer 0: the committed copy, while the sync that writes it is current.
        if prefer_local and _committed_copy_is_fresh(idx_name, meta_now):
            local_path = INDICES_LOCAL.get(idx_name)
            try:
                with open(_pack(local_path), encoding="utf-8-sig", errors="replace") as f:
                    csv_text = f.read()
                logger.debug(f"{idx_name}: using the committed copy ({local_path})")
            except Exception as e:
                logger.warning(f"{idx_name}: committed copy unreadable: {e}")
                csv_text = None

        # Layer 1: Live NSE download (3 attempts with exponential backoff),
        # checked as the sync's are before it is persisted or read (C02-007).
        if csv_text is None:
            local_path = INDICES_LOCAL.get(idx_name)
            csv_text = _download_index_csv(
                idx_name, url, delays=(1, 2, 0), use_memo=True,
                check=lambda t, _n=idx_name, _p=local_path: _list_problem(_n, t, _p),
            )
            if csv_text is not None:
                is_live = True
                # A reader's own download of the Total Market follows NSE's notices, as the nightly job's file does
                # (S330). The job itself (prefer_local False) needs NSE's file as served: its history step applies them.
                if prefer_local and idx_name == "NIFTY TOTAL MARKET":
                    from src.core.market_time import ist_today
                    from src.loaders.notice_lists import total_market_text
                    csv_text = total_market_text(csv_text, ist_today())
                FALLBACKS.pop(idx_name, None)   # a later load in the same run downloaded it
                # Auto-persist fresh content to disk so local offline copy is never stale
                local_path = INDICES_LOCAL.get(idx_name)
                if local_path:
                    try:
                        os.makedirs(os.path.dirname(local_path), exist_ok=True)
                        with open(local_path, "w", encoding="utf-8") as f:
                            f.write(csv_text)
                        logger.debug(f"Persisted live {idx_name} to disk")
                        local_fetched[idx_name] = _stamp()
                    except Exception as e:
                        logger.debug(f"Could not persist {idx_name} to disk: {e}")

        # Layer 2: Fall back to local CSV from repo
        if csv_text is None:
            local_path = INDICES_LOCAL.get(idx_name)
            if local_path and os.path.exists(local_path):
                try:
                    with open(_pack(local_path), encoding="utf-8-sig", errors="replace") as f:
                        csv_text = f.read()
                    logger.info(f"{idx_name}: using local fallback ({local_path})")
                    FALLBACKS[idx_name] = f"{_REFUSED.get(url) or 'download failed'}; using the committed list"
                except Exception as e:
                    logger.error(f"{idx_name}: local fallback read failed: {e}")

        if csv_text is None:
            logger.error(
                f"{idx_name}: failed after 3 attempts + no local fallback — skipping"
            )
            nse_failed.append(idx_name)
            continue

        # Parse CSV
        try:
            df = pd.read_csv(io.StringIO(csv_text))
            df.columns = [c.strip() for c in df.columns]
            sym_col = next(
                (c for c in df.columns if c.lower() in ("symbol", "ticker")), None
            )
            ind_col = next(
                (
                    c
                    for c in df.columns
                    if c.lower() in ("industry", "sector", "macro economic sector")
                ),
                None,
            )
            if not (sym_col and ind_col):
                logger.warning(
                    f"{idx_name}: columns not recognized: {list(df.columns[:5])}"
                )
                continue

            count = 0
            name_col = next(
                (
                    c
                    for c in df.columns
                    if "company" in c.lower() or "name" in c.lower()
                ),
                None,
            )
            for _, row in df.iterrows():
                symbol = str(row[sym_col]).strip().upper()
                if not is_tradeable_symbol(symbol):
                    discarded.append(symbol)
                    continue
                comp_name = (
                    str(row[name_col]).strip()
                    if name_col and pd.notna(row[name_col])
                    else symbol
                )
                if symbol not in stock_map:
                    stock_map[symbol] = {
                        "company_name": comp_name,
                        "industry": str(row[ind_col]).strip() if pd.notna(row[ind_col]) else UNCLASSIFIED,
                        "indices": set(),
                    }
                stock_map[symbol]["indices"].add(idx_name)
                count += 1
            loaded[idx_name] = count
            logger.debug(f"{idx_name}: loaded {count} stocks (live={is_live})")
        except Exception as e:
            logger.error(f"{idx_name}: parse error: {e}")

    if nse_failed:
        logger.warning(
            f"NSE blocked {len(nse_failed)} indices: {', '.join(nse_failed)}"
        )

    if discarded:
        logger.debug(f"Discarded {len(discarded)} dummy/invalid symbols")

    rows = []
    for sym, info in stock_map.items():
        tags = sorted(
            SHORT_FORMS.get(i, i) for i in info["indices"] if SHORT_FORMS.get(i, i)
        )
        rows.append(
            {
                "Symbol": sym,
                "Company Name": info.get("company_name", sym),
                "Industry": info["industry"],
                "Indices": ", ".join(tags),
            }
        )

    full = pd.DataFrame(rows)
    logger.info(
        f"Loaded total universe: {len(full)} unique stocks from {len(INDICES_URLS)} indices"
    )

    # Record what was loaded when nothing is recorded yet (read as the file stands: it is written back).
    # A load is not a sync: it may have read the committed copies, so it writes no last_synced or timestamp
    # ("Never synced" until a sync stamps one), and each index's own member count, not the universe's
    # (S264 C02-008: Nifty 50 was recorded with 752).
    meta = get_sync_metadata(packed=False)
    if not meta.get("last_synced") and not meta.get("indices") and not full.empty:
        stamps = dict(meta.get(LOCAL_FETCH_KEY) or {})
        stamps.update(local_fetched)
        meta.update({
            "total_stocks": len(full),
            "indices": {k: {"count": n, "status": "Loaded"} for k, n in loaded.items()},
            LOCAL_FETCH_KEY: stamps,
        })
        _save_sync_metadata(meta)
    else:
        # Stamp whichever committed CSVs this call rewrote from a download, so
        # the next reader (precompute_systems; the app's next cold start) takes
        # them from disk. Every other key is preserved.
        _record_local_fetches(local_fetched, meta)

    if full.empty or not selected_indices:
        return full

    keep = full["Symbol"].map(
        lambda s: bool(
            stock_map.get(s, {"indices": set()})["indices"] & set(selected_indices)
        )
    )
    filtered = full[keep].reset_index(drop=True)
    logger.info(
        f"Selected indices filter: {len(filtered)} stocks matching {selected_indices}"
    )
    return filtered


@st.cache_data(show_spinner=False, ttl=3600)  # 1 hour: universe membership is a live production input
def fetch_indices_data(
    selected_indices: Sequence[str] | None = None,
    prefer_local: bool = True,
) -> pd.DataFrame:
    """Public cached loader for index constituents.

    prefer_local=False is for the job that REFRESHES data/indices/*.csv
    (scripts/sync_data.py); every other caller reads the committed copy while
    that job's stamp is current.
    """
    key = tuple(sorted(selected_indices or []))
    return _fetch_indices_impl(list(key), prefer_local=prefer_local)
