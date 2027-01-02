"""Which price history the ranking is computed from, decided in one place.

The app and the nightly precompute both ask here. Choosing per caller would
let them rank different data while every field of the ranking contract still
matched -- a wrong answer served fast, which is worse than no artifact at all.

The order (owner, 2 Oct 2026): Screener's closes first, NSE's adjusted closes
for the gaps (ranking_frames); NSE's closes alone, as source "nse", on a night
Screener cannot serve. Yahoo was a source until it was retired on 2 Oct 2026.
Screener replaced it because it finishes a session: Yahoo published an Indian
session over a day and a half and sometimes stalled outright (2026-09-17
reached 378 of 750 symbols and had not moved 44 hours later, while Screener
had all 750 the next morning).

WHAT CHANGED WHEN SCREENER TOOK OVER THE RANKING, because it is not a drop-in:

  * No intraday high or low exists in that source at all. The engine already
    falls back to closes when high_df is absent, so the 52-week high becomes a
    high of CLOSES. That is a DIFFERENT QUANTITY, not a worse estimate of the
    same one: on the live universe, at the switch, it moved the "within 5% of
    the 52-week high" gate from 22 names to 50, with 28 names crossing in or out.

  * No ATR, stop loss or chandelier exit. Without a high and a low, true range
    collapses to |close - prev close|, measured at 0.47x the real ATR across 750
    symbols, so they were dropped; the model has no exit or stop rule, and the
    columns were removed (owner, 22 Nov 2026: "we don't have exit or SL so
    remove it"; S264 T04-013).

  * Corporate actions are already applied by Screener. Our own adjustment is a
    no-op there and must stay one: measured before the switch, 0 events applied
    to the Screener frame against 38 to the Yahoo frame, because
    _step_is_still_present sees the step is already gone. Never force it.

FALLING BACK. A source that cannot cover the longest lookback is not usable,
and quietly ranking anyway would publish a table whose 12-month column is NaN
for every symbol. The reach test below is the same one calendar_momentum makes
internally, so this decides in advance what the engine would decide silently;
a Screener store that fails it hands the ranking to NSE's closes (frames_from).
"""

from __future__ import annotations

import io
import os
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from src.core import config, once
from src.core import startup_metrics as metrics
from src.core.config import (
    MOMENTUM_MONTHS,
    RANKING_PRICE_SOURCE,
    SCREENER_STORE_URL,
)
from src.core.logger import logger
from src.loaders import app_source

DOWNLOAD_TIMEOUT_S: int = 30


@dataclass
class PriceFrames:
    """What the engine needs, plus what the caller must say out loud."""

    adj_close: pd.DataFrame
    close: pd.DataFrame
    high: pd.DataFrame | None
    low: pd.DataFrame | None
    volume: pd.DataFrame
    source: str
    intraday: bool
    notes: list[str] = field(default_factory=list)
    # What fill_weekly_from_nse did (None when it did not run).
    weekly_fill: dict | None = None
    # NSE fill steps that raised and were skipped ("step: Error: message").
    # Empty when NSE behaved; the publish gate fails on anything here.
    middle_errors: list[str] = field(default_factory=list)
    # The upstream data state these frames were built from (the app's resolver sets it:
    # Screener store revision, universe, NSE fill files). Empty when nobody set it. A
    # cache keyed on the frames' last row alone is blind to a restatement of older rows;
    # keyed on this as well, it is not (S264 C01-001).
    data_state: str = ""

    @property
    def high_basis(self) -> str:
        """How the 52-week high in this table was measured. For the UI."""
        return "intraday highs" if self.intraday else "closing prices"


def reaches_longest_lookback(index: pd.Index, months: int | None = None) -> bool:
    """Would the longest horizon actually fit in this history?

    calendar_momentum returns NaN for a window whose start predates the frame
    (the guard at 'The data does not reach back far enough'). Asking the same
    question here means a source is rejected BEFORE it produces a table with an
    empty 12-month column, rather than after.
    """
    if index is None or len(index) < 2:
        return False
    want = int(months or max(MOMENTUM_MONTHS))
    dates = pd.DatetimeIndex(index).normalize()
    target = dates[-1] - pd.DateOffset(months=want)
    return bool(target >= dates[0])


def fetch_screener_store(url: str | None = None) -> pd.DataFrame | None:
    """The published screener history, or None. Never raises."""
    if url is None:
        body = app_source.fetch_latest(app_source.SCREENER_STORE, "screener_store")
        if body is not None:
            try:
                frame = pd.read_parquet(io.BytesIO(body))
                if not frame.empty:
                    metrics.note("screener_store_fetch", "ok_r2")
                    app_source.record("screener_store", "r2")
                    return frame
            except Exception as exc:
                logger.info("Screener store from R2 unreadable (%s).", type(exc).__name__)
    target = url or SCREENER_STORE_URL
    started = time.perf_counter()
    tmp_path = None
    resp = None  # streamed: holds a pooled connection until closed
    try:
        resp = requests.get(target, timeout=DOWNLOAD_TIMEOUT_S, stream=True)
        if resp.status_code != 200:
            logger.info("Screener store unavailable (HTTP %s).", resp.status_code)
            metrics.note("screener_store_fetch", f"http_{resp.status_code}")
            return None
        fd, tmp_path = tempfile.mkstemp(suffix=".parquet")
        with os.fdopen(fd, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=1 << 18):
                fh.write(chunk)
        frame = pd.read_parquet(tmp_path)
        metrics.note("screener_store_fetch", "ok")
        if url is None:
            app_source.record("screener_store", "release")
        metrics.note("screener_store_fetch_s", round(time.perf_counter() - started, 2))
        return frame
    except Exception as exc:
        logger.info("Screener store fetch failed (%s).", type(exc).__name__)
        metrics.note("screener_store_fetch", type(exc).__name__)
        return None
    finally:
        if resp is not None:
            resp.close()
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def fetch_screener_store_bytes(url: str | None = None) -> tuple[bytes | None, str]:
    """(the published screener store's raw parquet bytes, where they came from).

    Same order as fetch_screener_store (R2's newest verified revision, then the
    release asset), but the bytes are returned as fetched, so the monthly freeze
    can rank on them and archive the very same bytes (S185): a second download
    could return a store republished in between. (None, reason) on failure.
    """
    if url is None:
        body = app_source.fetch_latest(app_source.SCREENER_STORE, "screener_store")
        if body:
            return body, "r2"
    target = url or SCREENER_STORE_URL
    try:
        resp = requests.get(target, timeout=DOWNLOAD_TIMEOUT_S)
        if resp.status_code != 200:
            return None, f"http_{resp.status_code}"
        return resp.content, "release"
    except Exception as exc:  # noqa: BLE001  the caller refuses to freeze without it
        return None, type(exc).__name__


def from_screener(store: pd.DataFrame) -> PriceFrames | None:
    """Shape the screener store for the engine, or None if it cannot serve.

    high and low are returned as None rather than as copies of the close.
    MomentumEngine reads that as "no intraday data" and uses closes itself,
    which is the same arithmetic -- but passing an explicit None is what keeps
    `intraday` honest.
    """
    if store is None or store.empty:
        return None
    # Any shape that is not a (symbol, field) MultiIndex is refused outright.
    # pandas raises several different things for a wrong-shaped xs, and none of
    # them should reach a caller who only asked which source to rank.
    if not isinstance(store.columns, pd.MultiIndex):
        logger.warning("Screener store has flat columns; not usable.")
        return None
    try:
        close = store.xs("Close", axis=1, level=-1)
        volume = store.xs("Volume", axis=1, level=-1)
    except Exception as exc:
        logger.warning(
            "Screener store has an unexpected shape (%s); not usable.",
            type(exc).__name__,
        )
        return None
    if close.empty or close.shape[1] == 0:
        return None
    if not reaches_longest_lookback(close.index):
        first = pd.DatetimeIndex(close.index)[0].date()
        last = pd.DatetimeIndex(close.index)[-1].date()
        logger.info(
            "Screener history reaches %s-%s, short of the %d-month lookback; "
            "falling back to NSE's closes.",
            first, last, max(MOMENTUM_MONTHS),
        )
        metrics.note("price_source_rejected", "screener_too_short")
        return None
    drop_before_relisting(close, volume)
    read_renamed(close, volume)

    return PriceFrames(
        adj_close=close, close=close, high=None, low=None, volume=volume,
        source="screener", intraday=False,
        notes=[
            "52-week high measured on closing prices, not intraday highs",
        ],
    )


# A gap of more than a year between two of a stock's Screener prints is a new listing, not a halt
# (S264 X00-013). Screener reuses a company page across a delisting or a resolution, so the prints
# before such a gap are another listing's: PIRAMALFIN's 247 prints of 2016-2021 equal NSE's DHFL
# closes to the paisa, HEXT's 215 equal HEXAWARE's, ORCHPHARMA's 148 ORCHIDPHAR's (before its
# resolution) and SWANDEF's 355 RNAVAL's (store of 1 Dec 2026, 10 stocks with such a gap). No
# ranking window reaches across a year, but the counts do: the 50D EMA's 30 prints, the short-history
# flag and the stock page's All chart counted or drew the other listing.
NEW_LISTING_GAP_DAYS = 365


def drop_before_relisting(close: pd.DataFrame, volume: pd.DataFrame | None,
                          gap_days: int = NEW_LISTING_GAP_DAYS) -> dict[str, pd.Timestamp]:
    """Blank, in place, each stock's prints before its last gap of more than `gap_days` days.

    `close` and `volume` are from_screener's own frames, never the shared store. Returns
    {symbol: the first print kept}; a stock with no such gap is left as it is."""
    if close is None or close.empty:
        return {}
    days = pd.DatetimeIndex(close.index).values.astype("datetime64[D]").astype(np.int64)
    valid = close.notna().to_numpy()
    cut: dict[str, pd.Timestamp] = {}
    for j, sym in enumerate(close.columns):
        pos = np.flatnonzero(valid[:, j])
        if len(pos) < 2:
            continue
        jumps = np.flatnonzero(np.diff(days[pos]) > gap_days)
        if len(jumps):
            cut[sym] = pd.Timestamp(close.index[pos[jumps[-1] + 1]])
    for sym, start in cut.items():
        before = close.index < start
        close.loc[before, sym] = np.nan
        if volume is not None and sym in volume.columns:
            volume.loc[before, sym] = np.nan
    if cut:
        logger.info("Screener prints before a gap of over a year dropped for %d stocks (another "
                    "listing's history): %s", len(cut), ", ".join(sorted(map(str, cut))))
    return cut


# A renamed stock read across its two tickers (S272): the closes must agree on at least this many
# sessions both carry, by no more than this share, before the old ticker's later rows are read
# from the new one. Same company and same Screener id, so they agree exactly (SHUKRAPHAR and
# SHUKRAMED: 692 common sessions, no difference, store of 3 Dec 2026); the room is for rounding.
ALIAS_MIN_OVERLAP = 5
ALIAS_MAX_DIFF = 0.005


def _aliased_tickers() -> set[str]:
    """The tickers a list reads a renamed stock's prices under: nse_identity.price_tickers over Nano
    Cap's month-end lists, the only lists it serves (S227: SHUKRAMED from 6 Dec 2026, SHUKRAPHAR
    before). Empty when they cannot be read."""
    try:
        from src.engine import systems
        history = systems.nano_history() or {}
    except Exception as exc:  # noqa: BLE001  (no lists: nothing is read across)
        logger.info("Nano Cap lists unreadable (%s); no renamed ticker read across.", type(exc).__name__)
        return set()
    return {a["new_symbol"] for a in (history.get("aliases") or {}).values() if a.get("new_symbol")}


def read_renamed(close: pd.DataFrame, volume: pd.DataFrame | None, aliased=None) -> list[str]:
    """Join, in place, a renamed stock's two tickers under the one its list reads it under.

    When Screener's id map carries NSE's new ticker too, the sync writes the company's prices under
    the new one and the old ticker stops at its last print (S272: SHUKRAPHAR stopped at its 30 Nov
    2026 close while SHUKRAMED, the same company, went on). nse_identity.price_tickers names the
    ticker the lists read it under:

    - the new one (S227, owner 6 Dec 2026: "let's do it now only");
    - the old one (S272; owner, 4 Dec 2026: "Alias now").

    Either way the joined series is the same splice: the old ticker's rows up to its last print, the
    new ticker's after. SHUKRAMED's own rows miss 39 of SHUKRAPHAR's closes (store of 5 Dec 2026),
    and on 28 Nov 2025, where the closes agree, its volume read 2,176,158 shares; BSE's bhavcopy
    (Shukra, code 524632; NSE listed the stock only on 14 Aug 2026) and SHUKRAPHAR's row read
    291,105. So the history Screener filed under the old ticker stands.

    Only when the two agree wherever both have a close; a pair that disagrees is left as it is, so
    the stock is carried and flagged (pipeline.carried_symbols). `close` and `volume` are
    from_screener's own frames, never the shared store. Returns the tickers filled.

    Only a ticker a list still reads its stock under is filled (`aliased`, by default
    _aliased_tickers). HEG (HEGAM from 22 Sep 2026) and ICICIPRULI (ICICILIFE from 23 Oct) stop
    the same way in the store of 3 Dec, but no list reads the old tickers after the rename (the
    index lists carry HEGAM and ICICILIFE; HEG left Nano at the 30 Sep list), and filling them
    could move a backtest the owner has not seen.
    """
    from src.loaders import nse_identity

    filled: list[str] = []
    pairs = nse_identity.screener_renames(close.columns)
    if pairs:
        keep = _aliased_tickers() if aliased is None else set(aliased)
        pairs = {old: new for old, new in pairs.items() if old in keep or new in keep}
    for old, new in pairs.items():
        target, source = (new, old) if new in keep and old not in keep else (old, new)
        a, b = close[target], close[source]
        last = a.last_valid_index()
        both = a.notna() & b.notna()
        if last is None or int(both.sum()) < ALIAS_MIN_OVERLAP:
            continue
        diff = float((a[both] / b[both] - 1.0).abs().max())
        if not diff <= ALIAS_MAX_DIFF:
            logger.warning("%s and %s disagree by up to %.2f%% on %d common sessions; %s not read from %s.",
                           target, source, diff * 100, int(both.sum()), target, source)
            metrics.note("price_alias_refused", f"{target}<-{source}")
            continue
        # The splice: the old ticker's rows up to its last print, the new ticker's after.
        if target == old:
            rows = (a.isna() & b.notna() & (close.index > last)).to_numpy()
        else:
            rows = b.notna().to_numpy()
        if not rows.any():
            continue
        close.loc[rows, target] = b[rows]
        if volume is not None and target in volume.columns and source in volume.columns:
            volume.loc[rows, target] = volume.loc[rows, source]
        filled.append(target)
        logger.info("%s read from %s: %d session(s), same Screener company.", target, source, int(rows.sum()))
    if filled:
        metrics.note("price_alias_filled", ",".join(filled))
    return filled


# What a reader sees. The internal ids stay as they are -- they are the
# contract term, the config value and what the logs say -- so renaming here
# cannot change which table is accepted or which source is chosen.
_DISPLAY_NAMES: dict[str, str] = {
    "screener": "Personal",
}


def display_name(source: str | None) -> str:
    """The label for the front end. Unknown ids pass through capitalised."""
    key = str(source or "").strip().lower()
    if not key:
        return ""
    return _DISPLAY_NAMES.get(key, key.replace("_", " ").title())


def preferred() -> str:
    """Always "screener": Yahoo is no longer a price source (owner, 2026-10-02).

    RANKING_PRICE_SOURCE is still read so an old UMIYA_PRICE_SOURCE=yahoo
    setting is reported rather than silently honoured.
    """
    if RANKING_PRICE_SOURCE and RANKING_PRICE_SOURCE != "screener":
        logger.warning("UMIYA_PRICE_SOURCE=%s ignored: Screener is the only primary source.",
                       RANKING_PRICE_SOURCE)
    return "screener"


def from_nse(middle_close: pd.DataFrame | None, symbols) -> PriceFrames | None:
    """NSE's adjusted closes as the whole source, for a night Screener cannot serve.

    NSE's committed file carries closes only, so volume is all-missing: the
    liquidity columns go blank rather than being invented.
    """
    if middle_close is None or middle_close.empty:
        return None
    keep = [c for c in middle_close.columns if c in set(symbols)]
    if not keep:
        return None
    close = middle_close[keep].astype(float)
    if not reaches_longest_lookback(close.index):
        metrics.note("price_source_rejected", "nse_too_short")
        return None
    volume = pd.DataFrame(np.nan, index=close.index, columns=keep)
    return PriceFrames(
        adj_close=close, close=close, high=None, low=None, volume=volume,
        source="nse", intraday=False,
        notes=["Screener unavailable: ranked on NSE's own closes (split/bonus adjusted)",
               "52-week high measured on closing prices, not intraday highs",
               "Volume unavailable from NSE's committed file"],
    )


def ranking_frames(store: pd.DataFrame | None, symbols,
                   middle_close: pd.DataFrame | None = None) -> PriceFrames | None:
    """The frame the ranking scores: Screener first, NSE for what it lacks.

    The ONE place the app and the nightly precompute build it, so both rank
    the same frame and the published ranking's contract matches. No Yahoo
    tier (owner, 2026-10-02). When Screener cannot serve, NSE's closes are the
    whole source; None when neither can.
    """
    return frames_from(from_screener(store) if store is not None else None,
                       symbols, middle_close)


def frames_from(chosen: PriceFrames | None, symbols,
                middle_close: pd.DataFrame | None = None) -> PriceFrames | None:
    """ranking_frames for a store already shaped by from_screener (the app memoises that)."""
    if chosen is not None and any(c in set(symbols) for c in chosen.close.columns):
        return keep_and_fill(chosen, symbols, middle_close)
    return from_nse(middle_close, symbols)


# ── Gap fill: Screener first, NSE for what it lacks ──────────────────────────

# Owner, 2026-09-27: "Screener, NSE, and last is Yahoo". NSE took the middle
# place on 2026-10-02 (its corporate-action layer passed the fourth report); the
# Yahoo tier had no caller after that and was removed on 24 Nov 2026 (S167 (c)).
BACKUP_SESSION_COVERAGE = 0.98


FILL_WINDOW_DAYS = 400    # the ranking's 12-month window, with room to spare


def fill_from_backup(primary: pd.DataFrame, backup: pd.DataFrame | None,
                     window_days: int = FILL_WINDOW_DAYS
                     ) -> tuple[pd.DataFrame, int, list]:
    """Primary closes with their gaps filled from the backup's daily MOVES.

    A missing primary price is the last primary price carried forward by the
    backup's one-day return, never the backup's own level: two sources need not
    share an adjustment basis, so their levels can drift apart while their
    daily moves match (Yahoo's dividend adjustment did exactly that when it was
    the backup; since 2 Oct 2026 the backup is NSE's adjusted closes). Only gaps
    after a stock's first primary price are filled -- before it, there is
    nothing to chain from.

    A session newer than the primary's last is added only when the backup has
    it for at least BACKUP_SESSION_COVERAGE of the stocks: a half-published
    day is not a session to rank on.

    Only the last `window_days` are filled: the ranking reads no further back,
    and filling older history would let any difference between the nightly
    precompute's copy of it and the app's make their fingerprints disagree (the
    reason given when the backup was Yahoo, whose two copies did differ).

    Returns (filled frame, cells filled, sessions added).
    """
    if backup is None or backup.empty or primary is None or primary.empty:
        return primary, 0, []
    backup = backup.reindex(columns=primary.columns)
    last = primary.index.max()
    newer = [d for d in backup.index if d > last
             and backup.loc[d].notna().mean() >= BACKUP_SESSION_COVERAGE]
    index = primary.index.union(pd.DatetimeIndex(newer))
    frame = primary.reindex(index)
    moves = backup.reindex(index.union(backup.index)).sort_index()
    moves = (moves / moves.shift(1)).reindex(index)
    before = int(frame.notna().sum().sum())
    values = frame.to_numpy(copy=True)
    step = moves.to_numpy()
    first = int(index.searchsorted(index.max() - pd.Timedelta(days=window_days)))
    for i in range(max(first, 1), len(values)):
        gap = pd.isna(values[i]) & ~pd.isna(values[i - 1]) & ~pd.isna(step[i])
        values[i][gap] = values[i - 1][gap] * step[i][gap]
    filled = pd.DataFrame(values, index=index, columns=primary.columns)
    return filled, int(filled.notna().sum().sum()) - before, newer


# ── A new listing's first sessions, before Screener's first price (S218) ─────
#
# fill_from_backup fills only after a stock's first Screener price. For a new
# listing NSE often has the first sessions Screener lacks: TRIVENIPT listed on
# 12 Oct 2026 (NSE 684.00, BSE 683.85) and Screener starts on 14 Oct, so the
# ranking frame lost its highest close so far. Before a listing's first close
# there is no action to change the basis, so NSE's closes chain backwards from
# Screener's first close by ratio: Screener's level, NSE's path.
#
# Owner, 23 Nov 2026: "From now on: TRIVENIPT and every new listing after it.
# No frozen month changes." Earlier listings (eleven in Jun - Sep 2025, Screener
# weekly then) are left as they are, so no replay of a frozen month moves.
NEW_LISTING_FILL_FROM = pd.Timestamp("2026-10-12")
# Screener must start within this many NSE sessions of the listing; a longer
# lead is not a late start but a different history, left alone.
NEW_LISTING_MAX_SESSIONS = 5
# NSE's and Screener's first common closes must keep one ratio within this, or
# one side has a different basis and nothing is chained.
NEW_LISTING_CHECK_SESSIONS = 10


def extend_new_listings(close: pd.DataFrame, middle: pd.DataFrame | None
                        ) -> tuple[pd.DataFrame, dict]:
    """Close with each recent listing's pre-Screener NSE sessions chained in.

    Only a stock whose first NSE close is on or after NEW_LISTING_FILL_FROM and
    whose first Screener close follows it within NEW_LISTING_MAX_SESSIONS NSE
    sessions; only sessions already in the frame. Returns (frame, {symbol: cells}).
    """
    done: dict = {}
    if middle is None or middle.empty or close is None or close.empty:
        return close, done
    out = close
    seen = middle.notna().to_numpy()            # only a share NSE has first closed since then is looked at
    late = pd.DatetimeIndex(middle.index)[seen.argmax(axis=0)] >= NEW_LISTING_FILL_FROM
    for sym in close.columns.intersection(middle.columns[late & seen.any(axis=0)]):
        nse = middle[sym].dropna()
        scr = close[sym].dropna()
        if nse.empty or scr.empty:
            continue
        listed, first = nse.index[0], scr.index[0]
        if listed < NEW_LISTING_FILL_FROM or listed >= first or first not in nse.index:
            continue
        lead = nse[nse.index < first]
        if len(lead) > NEW_LISTING_MAX_SESSIONS:
            continue
        common = scr.index.intersection(nse.index)[:NEW_LISTING_CHECK_SESSIONS]
        ratio = scr.reindex(common) / nse.reindex(common)
        if len(ratio) < 2 or float(ratio.max() / ratio.min()) - 1 > MIDDLE_MAX_DRIFT:
            continue
        cells = lead[lead.index.isin(close.index)]
        if cells.empty:
            continue
        if out is close:
            out = close.copy()
        out.loc[cells.index, sym] = cells * float(scr.loc[first] / nse.loc[first])
        done[sym] = len(cells)
    return out, done


# ── Screener's weekly stretch, filled with NSE's daily path (TODO S23) ───────
#
# Screener's store is daily for about its latest year and weekly before it.
# The windows are calendar periods, but their volatility and the period Sharpe
# are built from row-to-row returns, so a 9M or 12M window reaching into the
# weekly stretch scores a mix of daily and weekly moves. Owner, 2026-10-07:
# fill the weekly stretch with NSE's daily closes, careful with adjustment.
#
# Splice by RATIO, interval by interval. Between two of Screener's own closes
# pa (day a) and pb (day b) the missing sessions get pa x NSE(t) / NSE(a):
# Screener's level and adjustment basis, NSE's daily path. Every Screener close
# stays exactly as Screener has it. Chaining the whole stretch backwards from
# Screener's first daily close on NSE's returns was the alternative and is not
# used: it carries NSE's adjustment basis (rights and 10%+ dividends taken out,
# which Screener leaves in) into Screener's history, so its levels would part
# from Screener's own weekly closes before every such action.
#
# An interval is filled only when NSE's move from a to b equals Screener's
# within WEEKLY_FILL_TOLERANCE. Otherwise one side adjusted an action the other
# did not (or a close is wrong), and NSE's path would carry that step into
# Screener's series: the interval keeps Screener's weekly closes and is listed.
WEEKLY_FILL_TOLERANCE = 0.02
# A stock's daily stretch starts at the first run of this many Screener closes
# on consecutive NSE sessions. Nothing from there on is filled here (a hole in
# the daily stretch is fill_from_backup's job, as before).
WEEKLY_FILL_DAILY_RUN = 20
# The share of the stocks with a sparse stretch that NSE must fill, or nothing
# is filled (fill_weekly_from_nse says why).
WEEKLY_FILL_MIN_COVERAGE = 0.95


def _daily_start(pos: np.ndarray, run: int) -> int:
    """Index (into a stock's points) where its daily stretch starts.

    `pos` is each Screener close's position in NSE's session calendar. The
    daily stretch starts at the first point followed by `run` steps of exactly
    one session. A series with no such run returns 0: nothing is filled, since
    there is no daily stretch to tell a weekly gap from a hole in daily data.
    """
    one = np.diff(pos) == 1
    if len(one) >= run:
        window = np.convolve(one.astype(int), np.ones(run, dtype=int), mode="valid")
        hit = np.flatnonzero(window == run)
        if len(hit):
            return int(hit[0])
    return 0


def fill_weekly_from_nse(screener: pd.DataFrame, nse: pd.DataFrame | None, *,
                         tolerance: float = WEEKLY_FILL_TOLERANCE,
                         daily_run: int = WEEKLY_FILL_DAILY_RUN,
                         min_coverage: float = WEEKLY_FILL_MIN_COVERAGE,
                         ) -> tuple[pd.DataFrame, dict]:
    """Screener's closes with its weekly stretch filled from NSE's daily moves.

    `screener` is Screener's own closes (NaN where it has none); `nse` is NSE's
    adjusted closes, whose index is NSE's session calendar. Returns (frame,
    report). The frame's index is Screener's plus every NSE session that
    received a fill; no Screener close changes, and nothing is filled before a
    stock's first Screener close, from its daily stretch on, or outside NSE's
    range. The report lists every refused interval (symbol, from, to, how far
    NSE's move differed from Screener's).
    """
    report = {"cells": 0, "symbols": 0, "sparse_symbols": 0, "coverage": None,
              "sessions_added": 0, "intervals_filled": 0, "intervals_refused": 0,
              "refused": [], "skipped": ""}
    if nse is None or nse.empty or screener is None or screener.empty:
        return screener, report
    nse = nse.sort_index()
    sessions = pd.DatetimeIndex(nse.index)
    fills: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    refused: list[dict] = []
    filled_intervals = 0
    sparse = 0
    closes, days = screener.to_numpy(dtype=float), pd.DatetimeIndex(screener.index)
    place = sessions.get_indexer(days)          # each row of Screener's in NSE's calendar, -1 where NSE had no session
    for k, sym in enumerate(screener.columns):
        at = np.flatnonzero((closes[:, k] > 0) & (place >= 0))
        pos = place[at]
        if len(pos) < 2:
            continue
        stop = _daily_start(pos, daily_run)
        if stop < 1 or not (np.diff(pos[: stop + 1]) >= 2).any():
            continue
        sparse += 1          # a stock with a sparse stretch inside NSE's range
        if sym not in nse.columns:
            continue
        n, p = nse[sym].to_numpy(dtype=float), closes[at, k]
        a, b = pos[:stop], pos[1 : stop + 1]
        na_, nb = n[a], n[b]
        told = (b - a >= 2) & np.isfinite(na_) & np.isfinite(nb) & (na_ > 0) & (nb > 0)
        gap = np.zeros(stop)
        gap[told] = (nb[told] / na_[told]) / (p[1 : stop + 1][told] / p[:stop][told]) - 1.0
        for i in np.flatnonzero(told & (np.abs(gap) > tolerance)):
            refused.append({"symbol": sym, "from": str(days[at[i]].date()),
                            "to": str(days[at[i + 1]].date()),
                            "nse_vs_screener": round(float(gap[i]), 4)})
        # every session inside the intervals that agree: Screener's close at the interval's start times NSE's move since
        agree = np.flatnonzero(told & ~(np.abs(gap) > tolerance))
        many = (b - a - 1)[agree]
        of = np.repeat(agree, many)
        inner = a[of] + 1 + np.arange(len(of)) - np.repeat(np.cumsum(many) - many, many)
        v = p[of] * n[inner] / na_[of]
        ok = np.isfinite(v) & (v > 0)
        if ok.any():
            filled_intervals += len(np.unique(of[ok]))
            fills[sym] = (inner[ok], v[ok])
    report["intervals_refused"] = len(refused)
    report["refused"] = refused
    report["sparse_symbols"] = sparse
    report["coverage"] = round(len(fills) / sparse, 4) if sparse else None
    if sparse and len(fills) / sparse < min_coverage:
        # The engine's returns are row to row: an added session on which a
        # stock has no price deletes that stock's weekly return across it. So
        # sessions are added only when NSE fills nearly every stock with a
        # sparse stretch (Nano Cap and Combined reach it with the committed
        # weekly_fill_nano file; without it they keep Screener's frame).
        report["skipped"] = (f"NSE fills {len(fills)} of the {sparse} stocks with a "
                             f"sparse stretch, under {min_coverage:.0%}")
        return screener, report
    if not fills:
        return screener, report
    used = np.unique(np.concatenate([r for r, _ in fills.values()]))
    new_days = sessions[used]
    index = pd.DatetimeIndex(screener.index).union(new_days)
    out = screener.reindex(index)
    before = int(out.notna().to_numpy().sum())
    at = index.get_indexer(sessions)          # NSE session -> row in `out`
    values = out.to_numpy(dtype=float, copy=True)
    for sym, (r, v) in fills.items():
        j = out.columns.get_loc(sym)
        rr = at[r]
        empty = np.isnan(values[rr, j])      # a Screener close is never replaced
        values[rr[empty], j] = v[empty]
    out = pd.DataFrame(values, index=index, columns=screener.columns)
    report.update(
        cells=int(out.notna().to_numpy().sum()) - before,
        symbols=len(fills),
        sessions_added=int((~new_days.isin(screener.index)).sum()),
        intervals_filled=filled_intervals,
    )
    return out, report


MIDDLE_MAX_DRIFT = 0.01   # a stock whose NSE and Screener levels drift past 1% is not filled from NSE


def eligible_middle(primary: pd.DataFrame, middle: pd.DataFrame | None
                    ) -> pd.DataFrame | None:
    """NSE's adjusted closes cut to the stocks that track Screener within 1%.

    Owner, 2026-10-02: NSE is the middle source, "skipping the ~50 stocks still
    off by more than 1%" (fourth NSE report; 6 of Total Market's 751 on 2 Dec 2026,
    so fill_from_backup's 98% gate for a session newer than Screener's still passes:
    99.2% that day, S264 C02-030). Those stocks are not filled
    from NSE (and, since S167 (c), from nothing else). Imported lazily: nse_adjusted imports this module.
    """
    if middle is None or middle.empty or primary is None or primary.empty:
        return None
    from src.loaders import nse_adjusted as na

    drift = na.level_drift(middle, primary)
    good = [c for c in middle.columns if c in drift.index
            and drift.at[c, "max_drift"] <= MIDDLE_MAX_DRIFT]
    return middle[good] if good else None


WEEKLY_FILL_EXTRA = Path(__file__).resolve().parents[2] / "data" / "reference" / "weekly_fill_extra.parquet"
# Nano Cap and Combined (owner, 2026-10-13, TODO S57): NSE's own adjusted closes
# from Oct 2024 for every stock a Nano Cap list has held; NSE's committed file
# holds most of them only from Oct 2026.
WEEKLY_FILL_NANO = WEEKLY_FILL_EXTRA.with_name("weekly_fill_nano.parquet")


def with_weekly_extra(middle_close: pd.DataFrame | None,
                      path: Path | tuple[Path, ...] = (WEEKLY_FILL_EXTRA, WEEKLY_FILL_NANO),
                      wanted: set[str] | None = None) -> pd.DataFrame | None:
    """NSE's closes plus, where they have none, the committed daily closes of the
    stocks NSE's file lacks over Screener's weekly stretch (owner, 2026-10-07:
    BIRET, EMBASSY, JSLL from the long NSE file; SGMART, SHILCTECH, TIMEX,
    PICCADIL from BSE, where they traded before listing on NSE), then the Nano
    Cap stocks' (2026-10-13). Built by scripts/build_weekly_fill_extra.py. Only
    NSE's sessions are used, and every interval still has to agree with
    Screener's own move (WEEKLY_FILL_TOLERANCE). `wanted`: the stocks the caller
    will look at; of the others the files' closes are left out.
    """
    if middle_close is None or middle_close.empty:
        return middle_close
    out = middle_close
    for p in (path,) if isinstance(path, Path) else path:
        try:
            extra = once.file(p, pd.read_parquet)
        except (OSError, ValueError):
            continue
        extra = extra[[c for c in extra.columns if c in wanted]] if wanted is not None else extra
        extra = extra.reindex(index=middle_close.index).astype("float64")
        # combine_first, which goes column by column through 1,200 of them, in one step
        both, more = [c for c in out.columns if c in extra.columns], [c for c in extra.columns if c not in out.columns]
        held = out[both].astype("float64")
        out = pd.concat([out.drop(columns=both), held.where(held.notna(), extra[both]), extra[more]], axis=1)[[*out.columns, *more]]
    return out


def splice_weekly(close: pd.DataFrame, screener: pd.DataFrame,
                  middle_close: pd.DataFrame | None) -> tuple[pd.DataFrame, dict]:
    """`close` (already gap-filled) with Screener's weekly stretch filled from NSE.

    The splice is computed from Screener's own closes (`screener`), never from
    cells another fill wrote, and its values replace only cells Screener has no
    close for. A refused interval keeps whatever `close` already held there.
    """
    spliced, report = fill_weekly_from_nse(screener, with_weekly_extra(middle_close, wanted=set(screener.columns)))
    if spliced is screener:
        return close, report
    index = close.index.union(spliced.index)
    out = close.reindex(index)
    fill = spliced.reindex(index=index, columns=out.columns)
    mask = fill.notna() & screener.reindex(index=index, columns=out.columns).isna()
    return out.mask(mask, fill), report


def daily_history(frame: pd.DataFrame, long_close: pd.DataFrame | None) -> tuple[pd.DataFrame, dict]:
    """`frame` (the ranking frame, or Screener's store) daily over its whole span (S193 B).

    The ranking frame is daily from NSE's committed file (30 Sep 2024) on; before
    that it still has Screener's weekly closes, so a reading a year or more back
    (a 200D EMA, a 52-week window, a percentile since 2017) counts rows that are
    weeks apart. This fills that stretch from NSE's long daily file
    (`src/loaders/nse_long.py`) exactly as `fill_weekly_from_nse` fills the
    ranking's: by ratio between the frame's own closes, every one of which is
    kept, refused where NSE's move differs by more than 2%. No coverage floor:
    nothing here computes a row-to-row return across a session a stock lacks.
    Returns (frame, the fill report); `frame` unchanged when there is no long file.
    """
    if long_close is None or long_close.empty or frame is None or frame.empty:
        return frame, {"cells": 0, "skipped": "no long NSE file"}
    index = pd.DatetimeIndex(frame.index)
    cols = [c for c in frame.columns if c in long_close.columns]
    nse = long_close.reindex(columns=cols)
    nse.index = pd.DatetimeIndex(nse.index).as_unit(index.unit)
    nse = nse[nse.index >= index[0]].astype("float64")
    return fill_weekly_from_nse(frame, nse, min_coverage=0.0)


def _middle_failed(chosen: PriceFrames, step: str, exc: Exception) -> None:
    """Record an NSE step keep_and_fill skipped: log, metric, note, gate."""
    what = f"{step}: {type(exc).__name__}: {exc}"
    logger.exception("%s skipped; ranking on Screener without it.", step)
    metrics.note("price_nse_step_failed", what)
    chosen.middle_errors = list(chosen.middle_errors) + [what]
    chosen.notes = list(chosen.notes) + [
        f"{step} skipped after an error ({type(exc).__name__}); these prices are "
        "Screener's alone for the gaps NSE would have filled"]


PAYOUT_MATCH = 0.02     # Screener's step must match the payout within this, or its closes are left alone


def take_out_payouts(close: pd.DataFrame, middle: pd.DataFrame | None) -> tuple[pd.DataFrame, dict[str, list]]:
    """Screener's closes with payouts of 10% of the price or more taken out (S331, S375).

    Screener applies splits, bonuses, rights and demergers but leaves every dividend in, so FMGOETZE's
    Rs 94 on 4 Sep 2026 reads as an 18% fall its holder did not have. The long file takes such payouts
    out (nse_adjusted.LARGE_DIVIDEND); this gives the ranking the same basis. `middle` is
    nse_prices.middle_close's frame, whose attrs carry the payouts NSE's list proves.

    A payout is applied only when Screener's own step over the ex-date differs from NSE's adjusted
    one by exactly that factor. If Screener already took it out the two steps agree and nothing is
    done; any other difference is left and named. Returns (a new frame, or `close` itself when
    nothing applies; {"applied" | "already out" | "unclear": [symbol date]}).
    """
    report: dict[str, list] = {"applied": [], "already out": [], "unclear": []}
    out = close
    for sym, day, factor in (middle.attrs.get("payouts") or []) if middle is not None else []:
        if sym not in close.columns or sym not in middle.columns:
            continue
        day = pd.Timestamp(day)
        both = close[sym].notna() & middle[sym].reindex(close.index).notna()
        days = close.index[both]
        before, after = days[days < day], days[days >= day]
        if not len(before) or not len(after):
            continue
        a, b = before[-1], after[0]
        step = (close.at[b, sym] / close.at[a, sym]) / (middle.at[b, sym] / middle.at[a, sym])
        name = f"{sym} {day.date()}"
        if abs(step / factor - 1) <= PAYOUT_MATCH:
            if out is close:
                out = close.copy()
            out.loc[out.index < day, sym] *= factor
            report["applied"].append(name)
        else:
            report["already out" if abs(step - 1) <= PAYOUT_MATCH else "unclear"].append(name)
    return out, report


DEMERGER_MAX_GAP = 0.35   # Screener's return over a demerger may differ from NSE's by this; more is another fault


def value_demergers(close: pd.DataFrame, middle: pd.DataFrame | None) -> tuple[pd.DataFrame, dict[str, list]]:
    """Screener's closes with each demerger valued as NSE's long file, and so the Backtest, values it (S331, F93).

    Screener takes out its own estimate of what left and keeps the days the old share then sits at its price
    limit as a fall: TRIVENI read -12.5% over 22-24 Jul 2026, its holder had about +0.7%. The long file reads
    the ex-date's fall and the locked days as what left (owner, 13 Oct and 26 Dec 2026). `middle` is
    nse_prices.middle_close's frame, whose attrs carry (symbol, ex-date session, last locked session,
    the raw price's move over them).

    Over those sessions the closes take NSE's adjusted moves and the earlier ones are scaled to join, so every
    other day's move stays Screener's. When Screener has not yet adjusted, its step is the raw fall, valued the
    same way. Any other difference over DEMERGER_MAX_GAP is left and named. Returns as take_out_payouts does.
    """
    report: dict[str, list] = {"applied": [], "already out": [], "unclear": []}
    out = close
    for sym, first, last, fall in (middle.attrs.get("demergers") or []) if middle is not None else []:
        if sym not in close.columns or sym not in middle.columns:
            continue
        first, last = pd.Timestamp(first), pd.Timestamp(last)
        nse = middle[sym].reindex(close.index)
        days = close.index[close[sym].notna() & nse.notna()]
        before, after = days[days < first], days[days >= last]
        if not len(before) or not len(after):
            continue
        a, b = before[-1], after[0]
        step = (out.at[b, sym] / out.at[a, sym]) / (nse[b] / nse[a])
        name = f"{sym} {first.date()}"
        inside = days[(days > a) & (days < b)]
        want = out.at[b, sym] * nse[inside] / nse[b]
        if abs(step - 1) <= 1e-4 and (not len(inside) or (out.loc[inside, sym] / want - 1).abs().max() <= 1e-4):
            report["already out"].append(name)
        elif abs(step - 1) <= DEMERGER_MAX_GAP or abs(step / fall - 1) <= PAYOUT_MATCH:
            if out is close:
                out = close.copy()
            out.loc[inside, sym] = want.astype(out[sym].dtype)
            out.loc[out.index <= a, sym] *= step
            report["applied"].append(name)
        else:
            report["unclear"].append(name)
    return out, report


def as_the_backtest(close: pd.DataFrame, middle: pd.DataFrame | None) -> tuple[pd.DataFrame, dict[str, list]]:
    """Screener's closes as the Backtest's price file treats a large payout and a company split off: `take_out_payouts`, then `value_demergers`
    (config.RANKING_AS_BACKTEST, S375, S402). The ranking keeps its own price source; only these days, and the level before them, change.
    Returns (closes, {"payouts" | "demergers": what was applied, "unclear": what was left as Screener has it})."""
    done: dict[str, list] = {"payouts": [], "demergers": [], "unclear": []}
    for nse in (middle, _later(middle)):
        close, paid = take_out_payouts(close, nse)
        close, left = value_demergers(close, nse)
        done["payouts"] += paid["applied"]
        done["demergers"] += left["applied"]
        done["unclear"] += paid["unclear"] + left["unclear"]
    if done["unclear"]:
        logger.warning("Left in Screener's closes, its step over the day is not NSE's: %s", ", ".join(done["unclear"]))
    return close, done


def _later(middle: pd.DataFrame | None) -> pd.DataFrame | None:
    """The shares with a step after the last session of `middle`, with the nightly build's closes around it (nse_long.late_steps); None when there is none."""
    later = middle.attrs.get("later") if middle is not None else None
    if not later:
        return None
    frame = pd.DataFrame({s: pd.Series(days, dtype=float) for s, days in later["closes"].items()})
    frame.index = pd.DatetimeIndex(frame.index)
    frame = frame.sort_index()
    frame.attrs.update(payouts=later["payouts"], demergers=later["demergers"])
    return frame


def keep_and_fill(chosen: PriceFrames, symbols,
                  middle_close: pd.DataFrame | None = None, *,
                  weekly_fill: bool | None = None) -> PriceFrames:
    """The chosen frames cut to `symbols`, gaps filled Screener -> NSE (no Yahoo tier: S167 (c), 24 Nov 2026).

    The app and the nightly precompute both call this, so they rank the same
    frame and the published ranking's contract still matches. `middle_close`
    is NSE's adjusted closes (None fills nothing).
    `weekly_fill` (default: config SCREENER_WEEKLY_NSE_FILL) also fills
    Screener's weekly stretch with NSE's daily moves (fill_weekly_from_nse).
    With config.RANKING_AS_BACKTEST on, Screener's closes are first put on the Backtest's basis
    (as_the_backtest), so NSE's moves agree with them over those days and fill them like any other.
    """
    if weekly_fill is None:
        from src.core.config import SCREENER_WEEKLY_NSE_FILL as weekly_fill
    keep = [c for c in chosen.close.columns if c in set(symbols)]
    close = chosen.close[keep]
    if config.RANKING_AS_BACKTEST:
        try:
            close, treated = as_the_backtest(close, middle_close)
            chosen.notes = list(chosen.notes) + [text + ", ".join(treated[k]) for k, text in (
                ("payouts", "Payouts of 10% of the price or more taken out of Screener's closes: "),
                ("demergers", "Companies split off valued as the Backtest values them: ")) if treated[k]]
        except Exception as exc:  # noqa: BLE001
            _middle_failed(chosen, "large payouts and split-offs", exc)
    screener_only = close
    mid_cells, mid_added = 0, []
    # NSE only fills what Screener lacks, so a fault in it must cost the fill,
    # never the ranking: on 2026-10-14 one new listing made level_drift raise
    # and every page load failed until the code was fixed. A skipped step is
    # logged, noted on the frames and fails the publish gate
    # (scripts/check_ranking_frames.py), so it is loud, not silent.
    try:
        middle = eligible_middle(close, middle_close)
        if middle is not None:
            close, mid_cells, mid_added = fill_from_backup(close, middle)
    except Exception as exc:  # noqa: BLE001
        _middle_failed(chosen, "NSE gap fill", exc)
        close, mid_cells, mid_added = screener_only, 0, []
    listed = {}
    try:
        close, listed = extend_new_listings(close, middle_close)
    except Exception as exc:  # noqa: BLE001
        _middle_failed(chosen, "NSE new-listing start", exc)
    if listed:
        metrics.note("price_new_listing_cells", sum(listed.values()))
        chosen.notes = list(chosen.notes) + [
            "First sessions before Screener's first price chained from NSE: "
            + ", ".join(f"{s} {n}" for s, n in sorted(listed.items()))]
    weekly = None
    if weekly_fill and middle_close is not None and not middle_close.empty:
        try:
            close, weekly = splice_weekly(close, screener_only, middle_close)
        except Exception as exc:  # noqa: BLE001
            _middle_failed(chosen, "NSE weekly splice", exc)
            weekly = None
    if weekly is not None:
        chosen.weekly_fill = weekly
        if weekly["cells"]:
            metrics.note("price_weekly_nse_cells", weekly["cells"])
            metrics.note("price_weekly_nse_refused", weekly["intervals_refused"])
            chosen.notes = list(chosen.notes) + [
                f"Screener's weekly stretch filled with NSE's daily moves: {weekly['cells']} "
                f"prices for {weekly['symbols']} stocks, {weekly['sessions_added']} sessions; "
                f"{weekly['intervals_refused']} intervals kept weekly (NSE's move differed "
                f"from Screener's by more than {WEEKLY_FILL_TOLERANCE:.0%})"]
        elif weekly["skipped"]:
            metrics.note("price_weekly_nse_skipped", weekly["skipped"])
    chosen.adj_close = chosen.close = close
    chosen.volume = chosen.volume.reindex(index=close.index, columns=keep)
    if mid_cells or mid_added:
        metrics.note("price_nse_cells", mid_cells)
        metrics.note("price_nse_sessions", ",".join(str(d.date()) for d in mid_added))
        chosen.notes = list(chosen.notes) + [
            f"{mid_cells} missing Screener prices filled from NSE's daily moves"
            + (f"; sessions from NSE: {', '.join(str(d.date()) for d in mid_added)}"
               if mid_added else "")]
    return chosen
