"""
Market Capitalization loader with 3-tier fallback architecture:
1. NSE PR Bhavcopy zip (single request covering ~2800 stocks)
2. The market caps the daily sync committed to the repository
No Yahoo layer since 2026-10-02 (owner: Screener first, NSE second).
"""

from __future__ import annotations

import io
import os
import threading
import zipfile
from datetime import date, datetime
from collections.abc import Sequence

import pandas as pd
import requests

from src.core import nse_web
from src.core import startup_metrics as metrics
from src.core.config import HTTP_HEADERS, MCAP_PR_FILE, REPO_MCAP_FILE
from src.loaders.app_pack import resolve as _pack
from src.core.market_time import recent_trading_days, session_is_downloadable
from src.core.logger import logger


class _NSEBlocked(Exception):
    """NSE refused the client outright rather than lacking the file.

    A 401/403 means every other date will be refused too, so walking further
    back is guaranteed waste. On a cold start that cost up to five sequential
    15s requests before the fallback even began.
    """


def _fetch_mcap_from_pr_zip(target_date: datetime | date) -> dict[str, float]:
    """Download NSE Bhavcopy PR zip and extract mcap*.csv.

    Returns an empty dict when the archive for that date is simply not there
    (not published yet, or a holiday) -- the caller should try an earlier day.
    Raises _NSEBlocked when NSE refuses the client, where trying earlier days
    cannot help.
    """
    zip_date = target_date.strftime("%d%m%y")
    csv_date = target_date.strftime("%d%m%Y")
    zip_url = (
        f"https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR{zip_date}.zip"
    )
    csv_filename = f"mcap{csv_date}.csv"

    try:
        resp = nse_web.archive_get(zip_url, requests.get, nse_web.is_zip, headers=HTTP_HEADERS, timeout=15)
        # Say what actually came back, per date. "NSE is unreachable from CI"
        # was believed here for a long time on the strength of a code comment
        # and a fetch that failed quietly -- and a 404 for an archive that is
        # simply not published yet looks identical, from the outside, to a
        # refusal. They call for opposite responses: wait, or stop trying.
        metrics.note(f"mcap_pr_status_{target_date.isoformat()}", resp.status_code)
        if resp.status_code in (401, 403, 429):
            logger.warning(
                "NSE PR archive refused this client for %s: HTTP %s",
                target_date, resp.status_code,
            )
            raise _NSEBlocked(f"HTTP {resp.status_code}")
        if resp.status_code != 200:
            logger.info(
                "NSE PR archive for %s: HTTP %s (not published yet, or a holiday)",
                target_date, resp.status_code,
            )
            return {}

        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            names = zf.namelist()
            match = (
                csv_filename
                if csv_filename in names
                else next((n for n in names if n.lower().startswith("mcap")), None)
            )
            if not match:
                return {}

            with zf.open(match) as f:
                df = pd.read_csv(f)

        df.columns = df.columns.str.strip()
        col_sym = next((c for c in df.columns if "symbol" in c.lower()), None)
        col_mcap = next((c for c in df.columns if "market cap" in c.lower()), None)

        if not col_sym or not col_mcap:
            return {}

        df[col_sym] = df[col_sym].astype(str).str.strip().str.upper()
        df[col_mcap] = pd.to_numeric(
            df[col_mcap].astype(str).str.strip().str.replace(",", ""),
            errors="coerce",
        )
        df = df[df[col_mcap].notna() & (df[col_mcap] > 0)]

        # Series that can carry a main-board index constituent.  EQ is normal
        # rolling settlement, BE trade-for-trade, BL/BT block-deal windows.
        # RR (REITs) and IV (InvITs) are index constituents too: the Total
        # Market list carries BAGMANE, BIRET and EMBASSY as RR, and NSE's mcap
        # file prints their cap (PR201126.zip: BAGMANE Rs 359,686,000,000 =
        # 3,400,000,000 units x 105.80). Leaving RR out cost all three their
        # live cap (log, 20 Nov 2026: 2,598 = EQ 2,407 + BE 191). SME (SM/ST/
        # SZ), BZ and the rest stay out.
        #
        # Several series for one symbol on one day: the best rank wins, EQ
        # first (the regular close), then BE/RR/IV, then block-deal windows --
        # the same order nse_adjusted.SERIES_RANK uses for prices.
        # S258: taken from nse_adjusted, not kept here, so the two cannot drift; BL/BT (block-deal
        # windows) are a cap's last resort only, which prices never read.
        from src.loaders.nse_adjusted import SERIES_RANK
        _SERIES_RANK = {**{s: r for s, r in SERIES_RANK.items() if r <= 1}, "BL": 2, "BT": 2}
        col_series = next((c for c in df.columns if c.lower().strip() == "series"), None)
        if col_series is not None:
            df = df.copy()
            rank = df[col_series].astype(str).str.strip().str.upper().map(_SERIES_RANK)
            df = (df.assign(_r=rank)[rank.notna()]
                    .sort_values("_r", kind="stable")
                    .drop(columns="_r"))
        df = df.drop_duplicates(subset=[col_sym], keep="first")

        result: dict[str, float] = df.set_index(col_sym)[col_mcap].to_dict()
    except _NSEBlocked:
        raise
    except Exception as e:
        # A timeout or DNS failure is not a refusal either, and swallowing it
        # at debug level is how this stayed a mystery.
        logger.warning(
            "NSE PR fetch failed for %s (%s: %s)", target_date, type(e).__name__, e
        )
        metrics.note(f"mcap_pr_error_{target_date.isoformat()}", type(e).__name__)
        return {}

    # OUTSIDE the try, deliberately. This log line used to sit inside it and
    # called target_date.date() -- but recent_trading_days() hands out
    # datetime.date, which has no .date(). So every fetch downloaded the zip,
    # opened it, parsed the CSV and built this dict, and then the LOGGING threw
    # AttributeError, the handler caught it, and the caller got {}. NSE was
    # answering perfectly every single day; the result was discarded on the way
    # out the door, and the silence was read as "NSE blocks this host".
    #
    # Nothing that merely reports on a result belongs where it can destroy one.
    logger.info(
        "Loaded NSE PR market cap: %d stocks for %s", len(result), target_date
    )
    metrics.note("mcap_pr_fetched_date", target_date.isoformat())
    return result


# One bhavcopy is published per trading day, so the cache is worth re-checking
# about once a day -- but the window has to sit BELOW the 24-hour cadence, not
# above it. At 30 hours a cache written on one nightly run was still "fresh" on
# the next, which is how the daily sync came to commit the previous day's
# market caps every single day. 22 hours keeps roughly two hours of slack for a
# late run (GitHub's scheduler has been firing this job ~28 minutes behind its
# cron) while guaranteeing the following day's run sees the cache as stale.
#
# The sync no longer depends on this -- it passes force_refresh=True, because a
# job whose purpose is a current snapshot should not consult a heuristic sized
# for interactive sessions. This governs the app's own reads.
MCAP_CACHE_MAX_AGE_S: int = 22 * 60 * 60
# How long a page waits for NSE in all (S418): with the committed copy to fall back on, and without one.
VISITOR_WAIT_S: float = 6.0
VISITOR_WAIT_ALONE_S: float = 45.0


def _snapshot_as_of() -> str:
    """The newest AsOf in the committed market caps (the pack's copy when it holds a newer one), or ""."""
    try:
        snap = pd.read_csv(_pack(REPO_MCAP_FILE), usecols=["AsOf"], dtype=str)
    except Exception:  # noqa: BLE001 -- absent or unreadable: no newer day to prefer
        return ""
    stamped = [v.strip() for v in snap["AsOf"].dropna() if v.strip()]
    return max(stamped) if stamped else ""


def _is_mcap_cache_fresh() -> bool:
    if not os.path.exists(MCAP_PR_FILE):
        return False
    try:
        df = pd.read_parquet(MCAP_PR_FILE)
        if df.empty:
            return False
        if "TradeDate" not in df.columns:
            # Written before the trade date travelled with the data. Treating it
            # as fresh keeps that gap alive forever: the disk path cannot report
            # a date, so the daily sync stamps its committed snapshot with an
            # empty AsOf and "Market caps" reads "date unknown" in the footer.
            # One refetch re-stamps it.
            return False
        last = pd.Timestamp(df["LastUpdated"].max())
        return (datetime.now() - last).total_seconds() < MCAP_CACHE_MAX_AGE_S
    except Exception:
        return False


def _live_caps() -> tuple[dict[str, float], str]:
    """(the market caps of the newest NSE PR archive there is, its day), kept in MCAP_PR_FILE; ({}, "") when NSE has none or refuses."""
    # Walk back through recent trading days: today's archive is not
    # published until after the close, and a holiday has no archive at
    # all, so the newest date that actually returns data wins. A holiday
    # costs one failed lookup; so does a weekend day, and that is the
    # price of catching a Muhurat session (8 Nov 2026 was a Sunday and
    # NSE published PR081126.zip for it). The 200 is also what records
    # the day as a trading day, so the walk has to ask.
    for td in recent_trading_days(6, probe_weekends=True):
        metrics.incr("mcap_pr_zip_attempts")
        try:
            nse_map = _fetch_mcap_from_pr_zip(td)
        except _NSEBlocked as exc:
            # Every earlier date would be refused too. Stop immediately
            # instead of burning the remaining attempts.
            metrics.note("mcap_pr_blocked", str(exc))
            logger.warning(f"NSE PR archive refused the client ({exc}); "
                           "skipping remaining dates and using fallback.")
            break
        if nse_map:
            try:
                # TradeDate travels with the data. It is a property of the
                # bhavcopy, not of how the bhavcopy was obtained, so the
                # disk-cache path below can report it too. Without it that
                # path knew the caps but not their date, and the daily sync
                # stamped the committed snapshot with an empty AsOf --
                # which dropped "Market caps" out of the freshness ribbon.
                cache_df = pd.DataFrame(
                    [
                        {"Symbol": k, "MarketCap": v,
                         "TradeDate": td.isoformat(),
                         "LastUpdated": datetime.now()}
                        for k, v in nse_map.items()
                    ]
                )
                os.makedirs(os.path.dirname(MCAP_PR_FILE) or ".", exist_ok=True)
                # Put in place whole: a visitor may read it while this thread writes (S418).
                part = f"{MCAP_PR_FILE}.{os.getpid()}.{threading.get_ident()}.part"
                cache_df.to_parquet(part, compression="snappy")
                os.replace(part, MCAP_PR_FILE)
            except Exception as exc:
                logger.warning("NSE PR market-cap cache write failed (%s).", type(exc).__name__)
            return nse_map, td.isoformat()
    return {}, ""


def _snapshot_is_enough(symbols: Sequence[str]) -> bool:
    """Does the committed copy hold every symbol asked for, of the newest session that can be out by now?

    S418 (1 Jan 2027): a freshly started server asked NSE for the archive while the first visitor waited, although the
    copy beside it was of the same day. NSE sent it slowly: the page stood for 126 seconds.
    """
    from src.loaders.nse_calendar import not_a_session

    day = next((d for d in recent_trading_days(8) if session_is_downloadable(d) and not not_a_session(d)), None)
    if day is None or _snapshot_as_of() < day.isoformat():
        return False
    try:
        held = pd.read_csv(_pack(REPO_MCAP_FILE), usecols=["Symbol", "MarketCap"])
    except Exception:  # noqa: BLE001 -- unreadable: NSE is asked
        return False
    held = held[pd.to_numeric(held["MarketCap"], errors="coerce") > 0]
    return {str(s).strip().upper() for s in symbols} <= set(held["Symbol"].astype(str).str.strip().str.upper())


def _live_caps_within(seconds: float) -> tuple[dict[str, float], str]:
    """`_live_caps`, waited for at most `seconds` in all (S418): what comes later is in the cache for the next visitor.

    The request's own time limit counts from one piece of the answer to the next, so a slow server never reached it.
    """
    got: list[tuple[dict[str, float], str]] = []
    asking = threading.Thread(target=lambda: got.append(_live_caps()), name="market-caps", daemon=True)
    asking.start()
    asking.join(seconds)
    if asking.is_alive():
        metrics.note("mcap_pr_late", f"{seconds:g}s")
        logger.warning("NSE PR archive not here after %g s; the committed market caps are used until it is.", seconds)
    return got[0] if got else ({}, "")


def fetch_market_caps(symbols: Sequence[str], force_refresh: bool = False) -> pd.Series:
    """
    Fetches market caps in Rs for requested symbols.
    """
    master: dict[str, float] = {}

    # Layer 1: NSE PR cache
    if not force_refresh and _is_mcap_cache_fresh():
        try:
            cache = pd.read_parquet(MCAP_PR_FILE)
            dated = []
            if "TradeDate" in cache.columns:
                dated = [
                    str(v).strip() for v in cache["TradeDate"].dropna().astype(str)
                    if str(v).strip()
                ]
            newer = _snapshot_as_of()
            if dated and newer > dated[0]:
                # S302 (11 Dec 2026): the live app kept 9 Dec's caps from this cache, "fresh" for 22 hours from
                # when it was written, while the pack beside it held 10 Dec's; the ribbon read "Late: Market caps".
                # A newer day in the committed snapshot outranks the cache's age.
                metrics.note("mcap_pr_cache_superseded", f"{dated[0]}<{newer}")
                logger.info("NSE PR market cap cache (%s) is older than the snapshot (%s); not used.",
                            dated[0], newer)
            else:
                master = cache.set_index("Symbol")["MarketCap"].to_dict()
                metrics.note("mcap_path", "pr_disk_cache")
                if dated:
                    metrics.note("mcap_pr_date", dated[0])
                    metrics.note("mcap_as_of", dated[0])
                logger.info(f"NSE PR market cap cache hit: {len(master)} stocks")
        except Exception as e:
            logger.warning(f"NSE PR cache read error: {e}")
            master = {}

    # Layer 1b: Live NSE PR Bhavcopy zip. A visitor waits for it only when the committed copy is older or lacks a
    # symbol, and then a few seconds; the nightly sync (force_refresh) always asks, and waits.
    if not master and (force_refresh or not _snapshot_is_enough(symbols)):
        logger.info("Attempting live NSE PR zip for market caps…")
        live, day = _live_caps() if force_refresh else _live_caps_within(
            VISITOR_WAIT_S if _snapshot_as_of() else VISITOR_WAIT_ALONE_S)
        if live:
            master.update(live)
            metrics.note("mcap_path", "pr_live_zip")
            metrics.note("mcap_pr_date", day)
            metrics.note("mcap_as_of", day)

    # Layer 1c: market caps committed to the repository by the daily sync.
    # Used in two situations:
    # (a) Production cannot reach the NSE PR archive at all (NSE blocks the
    #     cloud host's IP) -- this file is then the only source.
    # (b) The live NSE PR zip succeeded but did not cover all constituents:
    #     a stock that hit a circuit breaker or was temporarily moved to the
    #     BE/BL series on that specific day is absent from the EQ bhavcopy,
    #     but is still a valid index member with a known market cap from the
    #     prior day's sync, which this top-up supplies.
    # The pack's copy when it holds a newer one, as Dashboard and Portfolio read it (S259 item 7): the
    # Screener table read the committed file and could sit a night behind the other pages.
    repo_file = _pack(REPO_MCAP_FILE)
    if os.path.exists(repo_file):
        gap = [s for s in symbols if s not in master]
        repo_is_source = not master
        if not master or gap:
            try:
                repo_caps = pd.read_csv(repo_file)
                repo_caps["Symbol"] = repo_caps["Symbol"].astype(str).str.strip().str.upper()
                repo_caps["MarketCap"] = pd.to_numeric(repo_caps["MarketCap"], errors="coerce")
                repo_caps = repo_caps[repo_caps["MarketCap"].notna() & (repo_caps["MarketCap"] > 0)]
                repo_map = repo_caps.set_index("Symbol")["MarketCap"].to_dict()
                if repo_map:
                    if not master:
                        master = repo_map
                        metrics.note("mcap_path", "repo_snapshot")
                    else:
                        filled = {s: repo_map[s] for s in gap if s in repo_map}
                        if filled:
                            master.update(filled)
                            metrics.note("mcap_repo_gap_fill", len(filled))
                            # Which caps are yesterday's file, not today's NSE:
                            # the sync keeps their old AsOf/Source rather than
                            # re-dating them (BIRET sat at one value, re-stamped
                            # "today, pr_live_zip", from 16 to 19 Nov 2026).
                            metrics.note("mcap_repo_gap_fill_list",
                                         ",".join(sorted(filled)))
                            logger.info(
                                "Repo snapshot gap-fill: %d symbol(s) not in today's bhavcopy: %s",
                                len(filled), ", ".join(sorted(filled)),
                            )
                    # The snapshot's date only when the snapshot is the source. A top-up of a few
                    # symbols kept the live day's date off the header: the older file's AsOf overwrote
                    # it, so every cap read as a day older than NSE's file it came from (S224 (g)).
                    # The topped-up symbols are named in mcap_repo_gap_fill_list.
                    if "AsOf" in repo_caps.columns and repo_is_source:
                        # The newest AsOf, as _snapshot_as_of and Production QA read it (S303 F3): the
                        # first row is whichever symbol sorts first, and a carried-forward row is older.
                        stamped = [v.strip() for v in repo_caps["AsOf"].dropna().astype(str) if v.strip()]
                        if stamped:
                            metrics.note("mcap_as_of", max(stamped))
                    logger.info(f"Repository market cap snapshot: {len(repo_map)} stocks")
            except Exception as e:
                logger.warning(f"Repository market cap snapshot unreadable: {e}")
                if not master:
                    master = {}

    # No Yahoo layer (owner, 2026-10-02): a stock neither NSE's bhavcopy nor
    # the committed snapshot carries stays without a cap, and says so.
    missing = [s for s in symbols if s not in master]
    if missing:
        metrics.note("mcap_unresolved_list", ",".join(sorted(missing)))
        logger.warning("No market cap from NSE or the snapshot for %d symbols: %s",
                       len(missing), ", ".join(sorted(missing)))

    vmap = {s: master[s] for s in symbols if s in master}
    metrics.note("mcap_symbols_requested", len(symbols))
    metrics.note("mcap_symbols_resolved", len(vmap))
    metrics.note("mcap_symbols_missing", len(symbols) - len(vmap))
    return pd.Series(vmap, dtype=float)

