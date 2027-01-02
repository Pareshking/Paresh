"""The daily sync of the NSE Momentum Terminal: index lists, sectors, market caps, all-time highs
and the precomputed ranking.

Run by .github/workflows/daily_sync.yml, scheduled at 17:30 UTC (11:00 PM IST) on weekdays, or
locally. Prices are not fetched here: Screener's store (scripts/sync_screener.py) and NSE's
committed file are read as they stand.
"""

import os
import sys
from datetime import datetime

# Ensure repository root is in python path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.loaders.indices_loader import fetch_indices_data, sync_official_nse_indices
from src.loaders.mcap_loader import fetch_market_caps
from src.loaders.tv_loader import reconcile_and_update_tv_classification


# Rankings that could not be precomputed this run, one line each, in the
# data cache. The daily sync's last step fails the run when it is not empty.
PRECOMPUTE_FAILURES = "precompute_failures.txt"


def _to_csv_replacing(frame, path: str) -> None:
    """Write `frame` beside `path`, then put it in place: an interrupted run leaves the old file whole (S264 C07-030)."""
    tmp = path + ".tmp"
    frame.to_csv(tmp, index=False)
    os.replace(tmp, path)


def _rows_on_file(path: str) -> int | None:
    """How many rows the committed CSV holds; None when it is absent or unreadable."""
    import pandas as pd

    try:
        return len(pd.read_csv(path, usecols=[0]))
    except (OSError, ValueError):
        return None


def write_ath_snapshot(snapshot, path: str) -> bool:
    """Write the all-time-high snapshot unless it is much smaller than the one on file (S264 C07-030).

    A partial Screener store gives a short snapshot, and it replaced the full one. The share is
    scripts/sync_nse_reference.py's rule: a feed that loses more than SHRINK_LIMIT of its rows is a broken
    download, not a real change. Refused, the committed snapshot stands and the run warns.
    """
    from scripts.sync_nse_reference import SHRINK_LIMIT

    old_rows = _rows_on_file(path)
    if old_rows and len(snapshot) < old_rows * (1 - SHRINK_LIMIT):
        print(f"::warning::All-time-high snapshot not written: {len(snapshot)} symbols against {old_rows} "
              f"on file, more than {SHRINK_LIMIT:.0%} fewer; the committed snapshot stands.")
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _to_csv_replacing(snapshot, path)
    return True


def carry_forward_gap_fill(snapshot, previous_path: str, gap_fill_list: str):
    """Keep the old AsOf/Source on caps that came from the previous snapshot.

    The loader tops up symbols missing from today's bhavcopy with the committed
    file. Writing those rows back stamped with today's date and "pr_live_zip"
    re-dated a stale number every night: BIRET stayed at Rs 21,867 Cr, labelled
    fresh, from 16 to 19 Nov 2026, while NSE's own file had Rs 26,560 Cr.
    """
    import pandas as pd

    filled = {s for s in gap_fill_list.split(",") if s}
    if not filled or not os.path.exists(previous_path):
        return snapshot
    try:
        prev = pd.read_csv(previous_path, dtype=str)
    except Exception:
        return snapshot
    prev["Symbol"] = prev["Symbol"].astype(str).str.strip().str.upper()
    prev = prev.drop_duplicates("Symbol").set_index("Symbol")
    out = snapshot.copy()
    rows = out["Symbol"].isin(filled)
    for col in ("AsOf", "Source"):
        old = out.loc[rows, "Symbol"].map(prev[col]) if col in prev.columns else None
        out.loc[rows, col] = old.fillna("") if old is not None else ""
    return out


def _cache_dir() -> str:
    from src.core.config import PRICES_FILE
    return os.path.dirname(PRICES_FILE)


def clear_precompute_failures() -> None:
    """Start the run with no failures: the data cache is restored from the last run."""
    path = os.path.join(_cache_dir(), PRECOMPUTE_FAILURES)
    if os.path.exists(path):
        os.remove(path)


def record_precompute_failure(name: str, exc: Exception, out_name: str | None = None) -> None:
    """A ranking that was not precomputed: drop its old table, note it for the last step.

    2026-10-14: the 750's precompute raised, the job printed "skipped" and
    stayed green, and the publish step re-uploaded the 13 Oct table restored
    with the data cache, so nobody was told and the app computed the ranking
    itself all the next day (S85). The old table is removed so it is not
    published again as if it were new.
    """
    from src.core.config import RANKINGS_SNAPSHOT_ASSET
    here = _cache_dir()
    stale = os.path.join(here, out_name or RANKINGS_SNAPSHOT_ASSET)
    if os.path.exists(stale):
        os.remove(stale)
    os.makedirs(here, exist_ok=True)
    with open(os.path.join(here, PRECOMPUTE_FAILURES), "a", encoding="utf-8") as fh:
        fh.write(f"{name}: {type(exc).__name__}: {exc}\n")
    print(f"::error::{name} ranking not precomputed: {type(exc).__name__}: {exc}")


def ranking_source(symbols):
    """(PriceFrames, the adjusted frames, the actions applied): the frame the 750 is ranked on.

    Shared by the ranking precompute below and the daily history's build (scripts/build_daily_history.py,
    S304 B), so the history is filled on the very frame that was ranked and the app holds.
    """
    from src.engine.corporate_actions import adjust_ohlc, load_events
    from src.loaders import price_source, screener_loader
    from src.loaders import nse_prices

    store = screener_loader.load_store()
    if store is None or store.empty:
        store = price_source.fetch_screener_store()
    src = price_source.ranking_frames(store, list(symbols), nse_prices.middle_close(symbols))
    if src is None:
        # Raised, not returned (S264 C07-029): a quiet return left the table the cache step restored to be
        # published as today's, the S85 failure. The callers note it and drop that table.
        raise RuntimeError("neither Screener nor NSE can serve a ranking frame")
    print(f"Ranking source: {src.source} "
          f"({src.adj_close.shape[0]} sessions x {src.adj_close.shape[1]} symbols, "
          f"52-week high on {src.high_basis})")
    for note in src.notes:
        print(f"  note: {note}")

    # Screener already carries its corporate-action adjustments, so this is a
    # no-op there and must stay one -- measured, 0 events applied to the
    # screener frame against 38 to Yahoo's, because _step_is_still_present sees
    # the step is already gone. Running it anyway costs nothing and keeps one
    # code path.
    frames, applied = adjust_ohlc(
        {"adj_close": src.adj_close, "close": src.close,
         "high": src.high if src.high is not None else src.close,
         "low": src.low if src.low is not None else src.close},
        load_events(),
    )
    print(f"Corporate actions neutralised before ranking: {len(applied)}")
    return src, frames, applied


def _precompute_rankings(symbols, universe_df, mcaps, out_name=None) -> None:
    """Rank the Screener frame the app will rank, and stamp it with its own contract.

    Runs the SAME two functions the app runs -- src/engine/pipeline -- so the
    published table is what production would have computed, not a second
    implementation that agrees today and drifts next month.

    The corporate-action neutralisation is applied here too, and in the same
    order, because production applies it before the engine ever sees a price.
    Skipping it would publish a table ranked across phantom crashes that the
    live path has already removed, and the two would disagree on exactly the
    names the guard exists for.
    """
    from src.core.config import PRICES_FILE, RANKINGS_SNAPSHOT_ASSET
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
    from src.engine import pipeline
    from src.loaders.ranking_store import ranking_terms, write_snapshot

    here = os.path.dirname(PRICES_FILE)

    # out_name: another system's file (Nano Cap, Combined;
    # scripts/precompute_systems.py). Default: the 750's.
    #
    # Which history to rank. The app asks the same function
    # (price_source.ranking_frames), so the two cannot drift onto different
    # data while the contract still matches. Screener first, NSE for what it
    # lacks; no Yahoo (owner, 2026-10-02).
    src, frames, applied = ranking_source(symbols)
    if src.weekly_left:
        # Read by scripts/alert_green_scan.py, which opens an issue for it: the table is made all the same (S193).
        print(f"::warning::Weekly fill skipped for {out_name or RANKINGS_SNAPSHOT_ASSET}: {src.weekly_left}")
    adj_close, close_p = frames["adj_close"], frames["close"]
    high_p = frames["high"] if src.intraday else None
    low_p = frames["low"] if src.intraday else None
    vol_p = src.volume

    idx_info = universe_df
    weights = tuple(float(w) for w in DEFAULT_LOOKBACK_WEIGHTS)
    total = sum(weights) or 1.0
    weights = tuple(w / total for w in weights)

    calc = pipeline.build_engine(
        adj_close, high_p, low_p, close_p, vol_p, idx_info, mcaps,
        corporate_actions=applied,
    )
    _calc, rank_df = pipeline.rank_with_weights(
        calc, weights, idx_info, mcaps, close_p,
    )
    if rank_df is None or rank_df.empty:
        raise RuntimeError("the ranking came back empty")          # S264 C07-029, as above

    # The date the ENGINE stopped on, not the frame's last row. The two differ
    # whenever the vendor is still publishing the newest session, and stamping
    # the later one would label this table with a session it never scored.
    as_of = pipeline.ranking_as_of(adj_close)

    terms = ranking_terms(
        price_fingerprint=pipeline.price_fingerprint(adj_close),
        symbols_fingerprint=pipeline.symbols_fingerprint(symbols),
        weights=weights,
        universe=list(universe_df["Symbol"].unique()) if "Symbol" in universe_df else [],
        price_as_of=as_of,
        price_source=src.source,
        # What was ACTUALLY neutralised, not what the log holds. This job
        # re-scans for corporate actions AFTER publishing, so the log the app
        # reads can already have grown past this table -- and the price
        # fingerprint cannot see the difference.
        applied_actions=applied,
    )
    out = os.path.join(here, out_name or RANKINGS_SNAPSHOT_ASSET)
    write_snapshot(out, rank_df, terms)
    mb = os.path.getsize(out) / 1024**2
    print(
        f"Ranking precomputed: {len(rank_df)} rows, {len(rank_df.columns)} columns, "
        f"{mb:.2f} MB -> {out} (as of {as_of})"
    )



def _extra_list_symbols(seen: set) -> list[str]:
    """The > ₹2,000 Cr list's stocks for the committed market-cap snapshot (S193 C, 23 Nov 2026).

    NSE's daily market-cap file carries every listed stock (2,625 on 20 Nov), but only the
    750 and the Nifty 1000 were kept, so the list's own pages divided by the 192 of its 411
    stocks inside the Nifty 1000. The same file carries them: no extra request.
    """
    import pandas as pd

    from src.loaders.extra_universe_loader import LIST_PATH

    try:
        listed = pd.read_csv(LIST_PATH, usecols=["Symbol"])
    except (OSError, ValueError):
        return []
    syms = listed["Symbol"].astype(str).str.strip().str.upper()
    return [s for s in dict.fromkeys(syms) if s and s not in seen]


def _total_market_on_file() -> set[str]:
    """The names the Total Market's list file holds now, NSE's DUMMY rows aside."""
    import pandas as pd

    from src.core.tickers import is_tradeable_symbol
    from src.loaders import indices_loader

    listed = pd.read_csv(indices_loader.INDICES_LOCAL["NIFTY TOTAL MARKET"])
    listed.columns = [str(c).strip() for c in listed.columns]
    return {s for s in listed["Symbol"].astype(str).str.strip().str.upper() if is_tradeable_symbol(s)}


def put_back_universe(downloaded, why: str = "held back (S295)"):
    """The Total Market universe read again from the list update_membership_history.py left on file: the one it put back
    (S310 F19), or NSE's with its due notices applied (S330).

    Read as every reader after this job reads it: the committed copy, which step 2 stamped fresh, so
    nothing is downloaded. A reload that does not hold exactly the file's names is not ranked: the 750's
    precompute is noted as failed and the app ranks live, as it did on a refused night before.
    """
    reloaded = fetch_indices_data(["NIFTY TOTAL MARKET"], prefer_local=True)
    names = _total_market_on_file()
    if reloaded.empty or set(reloaded["Symbol"]) != names:
        print(f"::warning::The Total Market list was {why}, and the universe read again does not "
              "match the list on file; the 750's ranking is not precomputed tonight.")
        return None
    print(f"Total Market {why}: ranking the list on file ({len(names)} names), not the "
          f"downloaded one ({downloaded['Symbol'].nunique()}).")
    return reloaded


def run_daily_sync() -> None:
    """Synchronizes all NSE market data, constituents and price histories."""
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Starting daily automated sync...")

    # 1. Sync official index constituents
    print("\n--- 1. Syncing Official NSE Index Constituents ---")
    sync_res = sync_official_nse_indices(force=True)
    print(
        f"Synced {sync_res.get('total_stocks', 0)} total unique stocks across indices."
    )

    # 2. Load universe
    #
    # prefer_local=False: this is the job that REFRESHES data/indices/*.csv, so
    # it must not read yesterday's copy of them. Step 1 downloaded five of the
    # six moments ago in this same process, and the loader reuses those bytes
    # rather than asking niftyindices for them a second time
    # (indices_loader._DOWNLOAD_MEMO), so this step downloads only NIFTY TOTAL
    # MARKET -- the one list step 1 leaves alone. Six requests for six files
    # per run, where the two steps together used to make eleven.
    print("\n--- 2. Loading Market Universe ---")
    universe_df = fetch_indices_data(["NIFTY TOTAL MARKET"], prefer_local=False)
    if universe_df.empty:
        print("[ERROR] Universe load returned empty.")
        sys.exit(1)

    # A list not downloaded tonight is named on the run (S197), so the green-run alert reads it.
    from src.loaders.indices_loader import list_failure_warnings
    for line in list_failure_warnings(sync_res):
        print(line)

    # 2b. Record tonight's lists in the membership history before anything reads them (S310 F19).
    #
    # A list that moves more of an index than its bound is not recorded, and the committed list is put
    # back in its place (S295, scripts/update_membership_history.py). That ran after this script, so the
    # TradingView reconcile, the market caps and the 750's table below read the refused list, and the
    # table went to the release and to R2's dated snapshots; the app saw the restored file and ranked
    # live. Every list is on disk by now (step 1 the others, step 2 the Total Market).
    print("\n--- 2b. Recording Index Membership ---")
    from scripts import update_membership_history

    unranked = None
    refused = update_membership_history.main()
    # The history step also writes NSE's due notices into the file (S330), and the list on file is the one to rank.
    why = ("held back (S295)" if "nifty_total_market" in refused else
           "changed by NSE's due notices (S330)" if _total_market_on_file() != set(universe_df["Symbol"]) else None)
    if why:
        reread = put_back_universe(universe_df, why)
        if reread is None:
            unranked = f"the Total Market list was {why} and could not be read again from the list on file"
        else:
            universe_df = reread

    symbols = universe_df["Symbol"].unique().tolist()
    print(f"Universe contains {len(symbols)} tickers.")

    # 3. Reconcile TradingView taxonomy
    print("\n--- 3. Reconciling TradingView Taxonomy ---")
    reconcile_and_update_tv_classification(universe_df)

    # Until 2 Oct 2026 this job also downloaded Yahoo's prices, after the
    # market caps on purpose: the market-cap fetch is what asks NSE for a
    # bhavcopy, and its 200 confirms that the market traded that day. With the
    # price step first, the run of 17 Sep 2026 dropped the newest session
    # seconds before that confirmation came. The price download went with
    # Yahoo; the confirmation is still recorded (step 5).

    # 4. Fetch market caps
    print("\n--- 4. Fetching Market Capitalizations ---")
    # Always fetch, never read the disk cache. The cache window used to be 30
    # hours against a 24-hour cadence, so the cache was ALWAYS "fresh" and this
    # job committed yesterday's market caps every single day, refreshing them
    # only on the weekly full run. The window is now 22 hours
    # (MCAP_CACHE_MAX_AGE_S) which fixes that on its own, but this job does not
    # rely on it: a run whose entire purpose is a current snapshot should fetch,
    # not consult a heuristic sized for interactive sessions -- and it stays
    # correct if the cadence or the window ever changes.
    # The Nifty 1000's 250 beyond the 750 too (S175): the same NSE file carries them,
    # so this costs no request, and the Nifty 1000 system reads their caps from the
    # committed snapshot like the 750's.
    from src.core.config import RECORDED_INDICES_LOCAL
    cap_symbols = list(symbols)
    n1000_path = RECORDED_INDICES_LOCAL.get("NIFTY 1000")
    if n1000_path and os.path.exists(n1000_path):
        import pandas as pd
        n1000 = pd.read_csv(n1000_path)
        n1000.columns = [str(c).strip() for c in n1000.columns]
        seen = set(cap_symbols)
        cap_symbols += [s for s in n1000.get("Symbol", pd.Series(dtype=str)).astype(str).str.strip().str.upper()
                        if s not in seen]
    cap_symbols += _extra_list_symbols(set(cap_symbols))
    mcaps = fetch_market_caps(cap_symbols, force_refresh=True)
    print(f"Market cap cache updated for {len(mcaps)} tickers.")

    # 5. Write down which date NSE just confirmed.
    #
    # The fetch above downloads a bhavcopy for a specific date and walks back
    # until one answers with 200. That answer IS the exchange saying the market
    # traded that day, and it was being thrown away: on 2026-09-16 this job
    # dropped the 09-16 price row at 20% coverage three seconds before fetching
    # NSE's bhavcopy FOR 09-16. Recording it costs no extra request.
    try:
        from src.core import startup_metrics as _m
        from src.loaders.trading_days import record_confirmed

        _facts = _m.snapshot().get("facts", {})
        _seen = {
            str(_facts[k]) for k in ("mcap_pr_date", "mcap_pr_fetched_date")
            if _facts.get(k)
        }
        if _seen:
            _added, _total = record_confirmed(_seen)
            print(
                f"Trading days confirmed by NSE: +{_added} new, {_total} on record."
            )
    except Exception as exc:
        # A warning, not a print (S264 C07-030): the price sync reads this record so as not to drop a real session.
        print(f"::warning::Trading-day record skipped: {type(exc).__name__}: {exc}")

    # (The Yahoo price download and the zero-volume calendar learning that read
    # it stood here until 2 Oct 2026, when the owner retired Yahoo as a source.
    # Prices come from Screener's store, scripts/sync_screener.py in its own
    # workflow, and NSE's committed file.)

    # 6. Write the market caps to the repository's snapshot.
    # This job runs on GitHub Actions, where NSE is reachable. Whether
    # production on Streamlit Cloud can reach it too is NOT established -- the
    # claim that NSE refuses that host traces back to the same silent failure
    # that turned out to be our own logging bug, so treat it as unverified
    # until someone reads mcap_path from a live session. Either way, writing
    # the snapshot here is worth it: production reads one committed file.
    from src.core import startup_metrics as _metrics

    _facts = _metrics.snapshot().get("facts", {})
    _mcap_path = str(_facts.get("mcap_path") or "unknown")
    _as_of = _facts.get("mcap_pr_date")

    # If the loader fell through to the file THIS JOB wrote last time,
    # nothing new was fetched: rewriting it as-is would launder a stale
    # snapshot as a fresh one (2026-08-18: NSE's archive was not yet
    # published at 22:29 IST). There is no second door any more -- the Yahoo
    # sweep went with Yahoo (owner, 2026-10-02) -- so the file stands.
    # Still the repo snapshot means NSE did not answer, so the committed file
    # stands as it is -- undated, but not re-dated to today either.
    if _mcap_path == "repo_snapshot":
        print("No fresh market caps from NSE; snapshot left untouched.")
    elif len(mcaps) > 0:
        import pandas as pd

        from src.core.config import REPO_MCAP_FILE

        os.makedirs(os.path.dirname(REPO_MCAP_FILE), exist_ok=True)
        snapshot = (
            pd.DataFrame({"Symbol": mcaps.index, "MarketCap": mcaps.values})
            .dropna()
            .sort_values("Symbol")
        )
        snapshot = snapshot[snapshot["MarketCap"] > 0]
        # Stamp the trade date this snapshot represents, so production can say
        # how old its market caps are instead of presenting them undated.
        snapshot["AsOf"] = _as_of or ""
        # Which door the number came in through (mcap_loader: NSE's live file,
        # its disk cache, or this repository's snapshot). Until 2 Oct 2026 a
        # Yahoo figure (price x its own share count) could stand here too.
        snapshot["Source"] = _mcap_path
        snapshot = carry_forward_gap_fill(
            snapshot, REPO_MCAP_FILE, str(_facts.get("mcap_repo_gap_fill_list") or ""))
        _to_csv_replacing(snapshot, REPO_MCAP_FILE)
        print(
            f"Repository market cap snapshot written: {len(snapshot)} symbols "
            f"(source={_mcap_path}, as of {_as_of or 'undated'}) -> {REPO_MCAP_FILE}"
        )
    else:
        print("No market caps resolved; leaving the repository snapshot untouched.")

    # 7. All-time highs from Screener's whole history (about ten years).
    #
    # Production ranks on a shorter window because every calendar-momentum
    # pass walks that frame row by row. This job has no such constraint, so it
    # takes the high once a day from the store and commits one row per symbol.
    # The store's weekly years are filled from NSE's long daily file first
    # (S193 B): a high between two weekly closes was missed.
    print("\n--- 7. Computing All-Time Highs ---")
    try:
        from src.core.config import REPO_ATH_FILE
        from src.loaders import screener_loader
        from src.loaders.ath_loader import build_ath_snapshot

        from src.loaders import nse_long

        store = screener_loader.load_store()
        _long = nse_long.load(with_value=False)
        if _long is None:
            print("WARNING: the long NSE file is unreachable; all-time highs from Screener's closes alone.")
        snapshot = build_ath_snapshot(symbols, store if store is not None and not store.empty else None,
                                      _long[0] if _long is not None else None)
        if snapshot.empty:
            print("No long-history highs returned; leaving the ATH snapshot untouched.")
        elif write_ath_snapshot(snapshot, REPO_ATH_FILE):
            print(
                f"All-time-high snapshot written: {len(snapshot)} symbols "
                f"(Screener closes{', weekly years filled from NSE' if _long is not None else ''}) -> {REPO_ATH_FILE}"
            )
    except Exception as exc:
        # A failure here must not cost the rest of the sync. Production falls
        # back to its in-memory window and labels the column accordingly.
        print(f"::warning::All-time-high snapshot skipped: {type(exc).__name__}: {exc}")

    # 8. Precompute the ranking.
    #
    # Thirty of the eighty-nine seconds of a production cold start were spent
    # here, deriving five calendar-period passes and every signal column over
    # 750 symbols while a reader watched a spinner. It is the same arithmetic
    # on the same frame every time, and this job holds that frame on a runner
    # where nobody is waiting. The frame is price_source.ranking_frames -- the
    # same call the app makes -- so production's fingerprint check matches.
    print("\n--- 8. Precomputing the Ranking ---")
    clear_precompute_failures()
    try:
        if unranked:
            raise RuntimeError(unranked)    # never rank a list the history refused (step 2b)
        # The 750's caps only: the snapshot above also holds the Nifty 1000's other 250.
        _precompute_rankings(symbols, universe_df, mcaps.reindex(symbols).dropna())
    except Exception as exc:
        # Production computes the ranking itself when this is missing, so the
        # rest of the sync goes on; the run fails at its last step (S85).
        print(f"Ranking precompute skipped: {type(exc).__name__}: {exc}")
        record_precompute_failure("750", exc)

    print(
        f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}] All daily sync tasks completed successfully!"
    )


if __name__ == "__main__":
    run_daily_sync()
