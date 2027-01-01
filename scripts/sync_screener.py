"""Nightly screener.in pull, accumulated into our own price history.

This store is the ranking's first price source: sync_data.py's precompute and
the app rank on Screener first and NSE for what it lacks (price_source.ranking_frames;
owner, 2 Oct 2026, when Yahoo was retired). It runs in its own workflow
(screener_sync.yml), apart from the daily sync, so a Screener outage cannot fail
the run that refreshes the index lists and market caps.

WHY SCREENER. It serves a session the morning after it closes. Yahoo, the source
before it, published an Indian session over a day and a half and sometimes
stalled: on 17 Sep 2026 it reached 378 of 750 symbols and stayed there for over
two days, while Screener had every missing name.

WHAT IT COSTS. One request per symbol per night, paced, which put a 30-symbol
sample at 1.74s each and projects the full universe at ~22 minutes.

THE LIMIT THAT SHAPES EVERYTHING. Daily resolution reaches back about a year
and is downsampled to weekly beyond it. There is no way to ask for more. So the
archive cannot be bought in one request -- it is accumulated, one night at a
time, which is why this job ran for weeks before anything read the store. Every
night not collected is a day of daily history that cannot be recovered later.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pandas as pd  # noqa: E402

from src.core import startup_metrics as metrics  # noqa: E402
from src.core.config import (  # noqa: E402
    SCREENER_DAYS,
    SCREENER_DEEP_CHECK_DAYS,
    SCREENER_DEEP_CHECK_FILE,
    SCREENER_DEEP_HISTORY_DAYS,
    SCREENER_DELAY_S,
    SCREENER_PRICES_FILE,
)
from src.core import early_settle  # noqa: E402
from src.core.market_time import (  # noqa: E402
    ist_now, parse_instant, proven_settled, session_is_downloadable)
from src.loaders import screener_loader as sl  # noqa: E402
from src.loaders.indices_loader import fetch_indices_data  # noqa: E402
from src.loaders.screener_walk import cut_short_session, mark_cut_short, mark_early  # noqa: E402


def _drop_unsettled(frame: pd.DataFrame, now=None, early: datetime | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Drop any session whose close is not yet final at `now`: today's before 22:30 IST (DOWNLOAD_SETTLES), unless
    `early` proves it settled and the walk confirmed the proof (confirmed_early, S413).

    The rule is the vendor's settle, not the 15:30 bell. It is what lets the job be scheduled before 22:30 IST (S252,
    1 Dec 2026): GitHub starts it hours late, and when it starts early it leaves today's bar to the catch-up's 23:07
    IST slot. run() passes the walk's start in IST (S310, audit U04-05): a walk takes about 52 minutes, and judged
    at its end, a run started between about 21:38 and 22:30 IST kept the closes of the stocks it fetched before
    22:30. A row kept tonight stands until the next night's fetch replaces it (merge_into_store prefers tonight's
    value), so a close taken before the settle would carry that night's ranks and published store."""
    if frame is None or frame.empty:
        return frame, []
    idx = pd.DatetimeIndex(frame.index)
    keep = [session_is_downloadable(d.date(), now=now, early=early) for d in idx]
    dropped = [str(d.date()) for d, k in zip(idx, keep) if not k]
    return frame.loc[keep], dropped


def early_proof(started_ist: datetime) -> datetime | None:
    """The proof this run was started with (S413: SCREENER_EARLY, from scripts/early_look.py through the catch-up), or None:
    none given, switched off, not of today, past 22:30 anyway, or today waits for 22:30 whatever was proven."""
    early = parse_instant(os.getenv("SCREENER_EARLY"))
    day = started_ist.date()
    if session_is_downloadable(day, now=started_ist) or not proven_settled(day, early, now=started_ist):
        return None
    if why := early_settle.day_problem(day):
        print(f"Started with a proof that {day} has settled, not used: {why} (S413).")
        return None
    return early


def confirmed_early(frame: pd.DataFrame, early: datetime | None, asked: list[str], nse, *, cut_short: bool = False,
                    what: str = "the ranked lists") -> datetime | None:
    """`early` when every close this walk fetched today bears it out against NSE's own file (early_settle.walk_problem),
    else None: today's row is then dropped and the session waits for 22:30 (S413). Judged before anything is written, so a
    session kept early is in the store for the whole walk or not at all. `nse`: NSE's file, read after the walk."""
    if early is None or frame is None or frame.empty:
        return None
    try:
        why = early_settle.walk_problem(nse, sl.closes(frame), sl.volumes(frame), set(asked), cut_short=cut_short)
    except Exception as exc:   # a check that cannot be made is no proof
        why = f"the check failed ({type(exc).__name__}: {exc})"
    if why:
        print(f"::warning::Today's closes are not kept before 22:30 IST for {what}: {why}. The session settles at 22:30 as "
              "before (S413).")
        return None
    print(f"Today's session is kept before 22:30 IST for {what}: its closes are NSE's, by NSE's file of {early:%H:%M} (S413).")
    return early


def nse_file_of(day: date):
    """NSE's file of `day`, read from NSE again at the end of a walk (S413), or None (said why)."""
    from scripts.early_look import read_nse
    try:
        nse, why = read_nse(day)
    except Exception as exc:   # NSE refused or did not answer: no proof
        nse, why = None, f"{type(exc).__name__}: {exc}"
    if nse is None:
        print(f"NSE's file of {day} could not be read again: {why}")
    return nse


def _tradable_universe_symbols(symbols: list[str]) -> list[str]:
    """Canonical current symbols, excluding explicit DUMMY placeholders."""
    return sorted({
        str(symbol).strip().upper()
        for symbol in symbols
        if str(symbol).strip() and not str(symbol).strip().upper().startswith("DUMMY")
    })


def _validate_current_price_coverage(
    current_symbols: list[str], close_frame: pd.DataFrame
) -> tuple[list[str], list[str]]:
    """Return (missing_columns, empty_columns) for the current tradable universe.

    A symbol column is not enough: an all-NaN column is not usable price
    history. This is the publication gate that prevents a 749/750 store from
    being treated as complete after a new-symbol acquisition.
    """
    current = _tradable_universe_symbols(current_symbols)
    available = {
        str(column).strip().upper()
        for column in close_frame.columns
    } if close_frame is not None and not close_frame.empty else set()

    missing = sorted(set(current) - available)
    empty = sorted(
        symbol for symbol in set(current) & available
        if close_frame[symbol].notna().sum() == 0
    )
    return missing, empty


PENDING_FILE = Path(__file__).resolve().parents[1] / "data" / "screener_pending_history.json"


def write_pending_history(symbols: list[str], path: Path | None = None, today: str | None = None) -> dict:
    """Record the index members Screener has no history for yet, with the date each was first missed.

    The workflow fails the run while the list is non-empty, and the app names
    them, so a stock Screener never serves cannot go unnoticed.
    """
    path = Path(path) if path else PENDING_FILE
    try:
        before = json.loads(path.read_text(encoding="utf-8")).get("symbols", {})
    except (OSError, ValueError, AttributeError):
        before = {}
    from src.core.market_time import ist_today

    day = today or ist_today().isoformat()
    now = {sym: before.get(sym, day) for sym in sorted(set(symbols))}
    out = {"note": "Index members with no Screener price history yet; written by scripts/sync_screener.py.",
           "symbols": now}
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


def current_universe_delta(current_symbols: list[str], stored_symbols: list[str]) -> tuple[list[str], list[str]]:
    """Return (new_current, exited) using symbol identity only.

    Index reclassification is deliberately invisible here: if a symbol already
    exists in the Screener store, moving from SMALL250 to MID150 is not a new
    security and must not trigger a historical download. Conversely, a symbol
    newly present in the authoritative NSE universe is an acquisition event,
    even when another old symbol for the same index has disappeared.
    """
    current = {str(s).strip().upper() for s in current_symbols if str(s).strip()}
    stored = {str(s).strip().upper() for s in stored_symbols if str(s).strip()}
    return sorted(current - stored), sorted(stored - current)


def _concat_fresh(*frames: pd.DataFrame) -> pd.DataFrame:
    """Combine independent Screener fetches without manufacturing columns."""
    usable = [frame for frame in frames if frame is not None and not frame.empty]
    if not usable:
        return pd.DataFrame()
    result = pd.concat(usable, axis=1)
    if result.columns.duplicated().any():
        result = result.loc[:, ~result.columns.duplicated(keep="last")]
    return result.sort_index()


def fetch_new_history(symbols: list[str], ids: dict[str, str]):
    """Full history for stocks the store has never held: ten years AND the daily year.

    Screener answers a ten-year request with WEEKLY prices, so a newcomer
    fetched only that way sat in the store with one price a week until the
    next night's daily pass. On 2026-09-27 the 416 new extra stocks showed
    807/1167 priced on 21-24 Sep for exactly that reason, and a stock ranked
    on weekly closes for a day is ranked wrong. So a newcomer gets both
    requests in the same run, the daily year laid over the weekly decade.
    """
    deep, ids, unresolved = sl.fetch_universe(
        symbols, days=SCREENER_DEEP_HISTORY_DAYS, ids=ids, delay_s=SCREENER_DELAY_S)
    if deep.empty or str(metrics.snapshot().get("facts", {}).get("screener_run_complete")) == "no":
        return deep, ids, unresolved
    served = sorted(set(sl.closes(deep).columns))
    daily, ids, _ = sl.fetch_universe(served, days=SCREENER_DAYS, ids=ids,
                                      delay_s=SCREENER_DELAY_S)
    if daily.empty:
        return deep, ids, unresolved
    return daily.combine_first(deep).sort_index(), ids, unresolved


def _deep_check_due(today: date | None = None, path: str = SCREENER_DEEP_CHECK_FILE) -> bool:
    """Is tonight the night to compare the whole history with Screener's?

    Kept as a date next to the store rather than a weekday, so a late or
    skipped run shifts the check instead of losing it for a week.
    SCREENER_DEEP_CHECK=1 forces it.
    """
    if os.getenv("SCREENER_DEEP_CHECK") == "1":
        return True
    try:
        with open(path, encoding="utf-8") as fh:
            last = date.fromisoformat(json.load(fh)["last"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return ((today or date.today()) - last).days >= SCREENER_DEEP_CHECK_DAYS


EXTRA_LIST = os.path.join(os.path.dirname(__file__), "..", "data", "indices", "ind_nanocap_list.csv")
# Nifty 1000 (recorded, not yet ranked): its members outside the 750 are collected the same way,
# so their history is in the store before the Nifty 1000 system ranks them (S175, PR 2).
RECORDED_LIST = os.path.join(os.path.dirname(__file__), "..", "data", "indices", "ind_nifty1000_list.csv")


def gated_universe(core: list[str], path: str | None = None) -> list[str]:
    """The 750, then the Nifty 1000's other members: the symbols the night is gated on.

    The Nifty 1000 members outside the 750 are held to the 750's rules (owner,
    22 Nov 2026: "check how nifty 750 works"): a newcomer gets its history
    forced, one Screener cannot serve is recorded as pending and fails the run
    (after everything else is published), and one that loses its history
    blocks publication. Before, they were best-effort extras, and a member that
    left the ₹2,000 Cr list stopped being fetched at all (13 of them had no
    30 Oct close, S194). The 750 stay first, so a run the site stops partway
    loses the 1000's extras before any of the 750. Without the list, the 750.
    """
    target = path or RECORDED_LIST
    if not os.path.exists(target):
        return list(core)
    have = set(core)
    listed = _tradable_universe_symbols(pd.read_csv(target)["Symbol"].dropna().tolist())
    return list(core) + [s for s in listed if s not in have]


def extra_symbols(core: list[str], path: str | None = None) -> list[str]:
    """The stocks of the extra lists not already in the 750 (empty without a list).

    The lists are the ₹2,000 Cr list and the Nifty 1000 (or `path` alone).
    Collected after the 750 and best effort: none of them is part of the
    coverage gate, so a stock Screener cannot serve never fails the night the
    750 depend on (src/engine/extra_universe.py).
    """
    out: set[str] = set()
    for p in ([path] if path else [EXTRA_LIST, RECORDED_LIST]):
        if not os.path.exists(p):
            continue
        frame = pd.read_csv(p)
        out |= set(_tradable_universe_symbols(frame["Symbol"].dropna().tolist()))
    return sorted(out - set(core))


# The Ultra Nano Cap price band (S198 (c)): stocks of ₹800 Cr or more outside the Nifty 1000, from
# scripts/build_ultra_nano_band.py. Those not collected above go into the store the app loads, after the night's
# prices are written there and on their own time budget, so a stock that joins Ultra Nano Cap at a month-end has
# its ten years in the store it is ranked from that night (S198 (e) D1: one store for the ranking, the R2 copy,
# the freeze bundles and the corporate-action audit).
BAND_LIST = os.path.join(os.path.dirname(__file__), "..", "data", "indices", "ind_ultra_nano_band.csv")
# The band's own store, 7-8 Dec 2026 (S198 (c)): folded into the main store once (fold_band_store), then retired.
BAND_STORE = os.path.join(os.path.dirname(SCREENER_PRICES_FILE), "screener_ultra_nano.parquet")
# The band starts no new group once the run is this old: the job's ceiling is 90 minutes, and the publish steps
# after this script take about 4. A group not reached is fetched the next night (new stocks stay new).
BAND_BUDGET_MIN = 70.0
BAND_GROUP = 50

# The band's NSE check (S198 (e), 14 Dec 2026). From 23 Oct to 4 Dec 2026 Screener served BSE's close for at least 37
# band stocks (DATA_CORRECTNESS, the S198 (e) PR 1 row), while the record's basis is NSE's (S89), and the three-source
# vote (check_screener_outvotes.py) refuses the whole store, the 750's prices with it, past 10 outvoted stocks. SS holds
# 72 of the band's 321, so the vote alone would see few of them. Each band stock's newest BAND_CHECK_DAYS are compared
# with NSE's close, split- and bonus-adjusted as the vote adjusts it; a stock a paisa or more off on more than
# BAND_CHECK_SHARE of at least BAND_CHECK_SESSIONS sessions with both is not written tonight and keeps what is stored.
# Measured 14 Dec: 0 of 345 judged band stocks held (every one matched to the paisa); on the 23 Oct-4 Dec episode
# BSE's close was off NSE's on 52-100% of sessions for all 37. The daily year is fetched every night, so a stock held
# back loses no session once it passes.
BAND_CHECK_DAYS = 21
BAND_CHECK_SESSIONS = 5
BAND_CHECK_SHARE = 0.25
BAND_CHECK_PAISA = 0.0075     # a paisa, less float noise


def band_symbols(skip: list[str], path: str | None = None) -> tuple[list[str], str]:
    """(the band's stocks not in `skip`, the date of the caps it was built from); ([], "") without a list."""
    target = path or BAND_LIST
    if not os.path.exists(target):
        return [], ""
    frame = pd.read_csv(target)
    have = set(skip)
    keep = set(_tradable_universe_symbols(frame["Symbol"].dropna().tolist())) - have
    # The list's order, largest first, so a night cut short by the budget has the buyable stocks.
    names = list(dict.fromkeys(s for s in frame["Symbol"].dropna().astype(str).str.strip().str.upper() if s in keep))
    as_of = str(frame["AsOf"].dropna().iloc[0]) if "AsOf" in frame and frame["AsOf"].notna().any() else ""
    return names, as_of


def _site_stopped() -> bool:
    return str(metrics.snapshot().get("facts", {}).get("screener_run_complete")) == "no"


def band_nse_closes(start: date, end: date, read=None) -> pd.DataFrame | None:
    """NSE's close for every security in [start, end], from its daily files on R2, split- and bonus-adjusted as the
    vote adjusts them (scripts/reconcile_report.py: read_r2, load_actions, complete_nse); None when R2 cannot be read.

    The same read's closes as printed, volumes and action rows ride on the frame (`as_printed`), for the extras'
    NSE close (S324): no second download.
    """
    from scripts import reconcile_report as rr   # R2 and NSE's adjustment, read only when the band runs

    got = (read or rr.read_r2)(start, end)
    if not got or got[0] is None or got[0].empty:
        return None
    prices = got[0]
    actions = rr.load_actions(None, got[1])
    symbols = sorted(prices["symbol"].astype(str).str.strip().str.upper().unique())
    out = rr.complete_nse(None, symbols, prices, actions, pd.Timestamp(start), pd.Timestamp(end))
    if out is not None:
        from src.loaders import nse_adjusted

        wide = nse_adjusted.wide(prices)
        out.attrs["as_printed"] = AsPrinted(wide["close"].reindex(out.index), wide["volume"].reindex(out.index),
                                            actions)
    return out


class AsPrinted:
    """NSE's unadjusted closes and volumes over the check's frame, and the action rows read with them (S324).

    Carried in the frame's attrs. pandas copies attrs on most operations; this hands back itself."""

    def __init__(self, close: pd.DataFrame, volume: pd.DataFrame, actions: pd.DataFrame | None):
        self.close, self.volume, self.actions = close, volume, actions

    def __deepcopy__(self, memo):
        return self


def band_check(frame: pd.DataFrame, nse: pd.DataFrame) -> tuple[list[str], list[str]]:
    """(held, not judged) among the stocks in `frame`, over its newest BAND_CHECK_DAYS: held when Screener's close is a
    paisa or more off NSE's on more than BAND_CHECK_SHARE of at least BAND_CHECK_SESSIONS sessions that have both."""
    c = sl.closes(frame)
    if c.empty:
        return [], []
    end = pd.Timestamp(c.index.max())
    c = c.loc[end - pd.Timedelta(days=BAND_CHECK_DAYS):end]
    ref = nse.reindex(index=c.index, columns=c.columns).astype(float)
    both = c.notna() & ref.notna()
    off = ((c - ref).abs() >= BAND_CHECK_PAISA) & both
    n, k = both.sum(), off.sum()
    held = sorted(str(s) for s in c.columns if n[s] >= BAND_CHECK_SESSIONS and k[s] > BAND_CHECK_SHARE * n[s])
    unjudged = sorted(str(s) for s in c.columns if n[s] < BAND_CHECK_SESSIONS)
    return held, unjudged


def _only(frame: pd.DataFrame, keep) -> pd.DataFrame:
    return frame.loc[:, frame.columns.get_level_values(0).astype(str).isin(set(keep))]


def nse_for_checks(today: date | None = None, read=None) -> pd.DataFrame | None:
    """NSE's closes for the extras' and the band's checks, or None (printed as a warning) when R2 cannot be read.

    Three weeks and a week's slack: a run on a Monday checks up to Friday's close. Read once, before the night's
    write (S310, audit U04-02), so the extras are checked before they are stored; a failed read costs no price."""
    today = today or date.today()
    try:
        nse = (read or band_nse_closes)(today - timedelta(days=BAND_CHECK_DAYS + 7), today)
    except Exception as exc:   # best effort: the night's prices do not wait on R2
        print(f"  NSE's daily files on R2 could not be read ({type(exc).__name__}: {exc})")
        nse = None
    if nse is None:
        print("::warning::NSE's daily files on R2 could not be read: the extra universe is written unchecked tonight "
              "and the Ultra Nano band is neither folded nor fetched (S198 e, S310: both are checked against NSE's "
              "close). The night's prices are stored.")
    return nse


# The extras' NSE check starts with this session (S310). A held stock has no close that night, and on a signal night
# a member with no close is not bought and a holding is sold (L4), so the 30 Dec 2026 launch signal and the 31 Dec
# fill run exactly as before; the owner confirms the rule before the 28 Jan 2027 signal.
EXTRAS_CHECK_FROM = date(2027, 1, 1)


def hold_extras_off_nse(frame: pd.DataFrame, extras: list[str], nse: pd.DataFrame | None,
                        today: date | None = None) -> tuple[pd.DataFrame, list[str]]:
    """(tonight's frame less the extras whose close is not NSE's, those held) (S310, audit U04-02; owner's call,
    decided by rule, owner to confirm).

    From the 31 Dec night the Ultra Nano list feeds extra_symbols, and the band skips what is collected above, so
    its members were written with no per-stock check: only the S92 vote, which sees few of them and refuses the
    whole store, the 750's prices with it, past 10 outvoted. 31 of the 37 stocks Screener served BSE's close for in
    Oct-Dec 2026 are on the January list. They get the band's check (band_check) on the band's terms: a stock held
    is not written tonight and keeps what is stored; it is fetched again the next night. Without NSE's closes they
    are written unchecked, as before (nse_for_checks warns).

    Only from EXTRAS_CHECK_FROM: `today` (the run's IST date) and tonight's newest session must both have reached
    it, so a 31 Dec night that GitHub starts after midnight IST still writes the 31 Dec closes as before.

    A held stock's Screener close is never written. After the night's write it gets NSE's close instead, where
    S324's rules allow (fill_extras_from_nse)."""
    if frame is None or frame.empty or not extras:
        return frame, []
    newest = pd.Timestamp(frame.index.max()).date()
    if min(today or ist_now().date(), newest) < EXTRAS_CHECK_FROM:
        print(f"Extra universe NSE check (S310): starts with the {EXTRAS_CHECK_FROM:%d %b %Y} session; tonight's "
              f"newest is {newest}, so the extras are written unchecked, as before.")
        return frame, []
    if nse is None:
        return frame, []
    served = sorted(set(sl.closes(frame).columns.astype(str)) & set(extras))
    if not served:
        return frame, []
    held, unjudged = band_check(_only(frame, served), nse)
    print(f"Extra universe NSE check (S310): newest {BAND_CHECK_DAYS} days, {len(served) - len(unjudged)} of "
          f"{len(served)} judged; held back {len(held)}: {held[:30]}; not judged (under {BAND_CHECK_SESSIONS} "
          f"sessions with both) {len(unjudged)}: {unjudged[:30]}")
    if not held:
        return frame, []
    print(f"::warning::Extra universe: {len(held)} stock(s) not written tonight, their Screener close is not NSE's "
          f"(S310, as the band's S198 e); they keep their stored rows, and get NSE's close after the write where "
          f"S324's rules allow: {held[:30]}")
    return _only(frame, set(frame.columns.get_level_values(0).astype(str)) - set(held)), held


# S324 (owner, 24 Dec 2026: "NSE wins if we don't have screener data"). From EXTRAS_CHECK_FROM an extra with no
# Screener close tonight (not served, or held above) gets NSE's close, so it is neither left unbought nor sold for a
# missing price. NSE's kinds (nse_bundle.classify_purpose) that step a price: a stock with one is not filled.
FILL_STEP_KINDS = ("split", "consolidation", "bonus", "bonus_preference", "demerger", "scheme", "rights")
# Actions NSE's wording leaves as "other" that can step a price too.
_OTHER_STEP = re.compile(r"(?:CAPITAL REDUCTION|REDUCTION (?:OF|IN) (?:SHARE )?CAPITAL|RETURN OF CAPITAL|AMALGAMATION|"
                         r"\bMERGER|ARRANGEMENT|RECONSTRUCTION)", re.IGNORECASE)


# Two exchanges close a stock within a few per cent of each other (largest seen Oct-Dec 2026: 6%). A stored close
# further from NSE's of the same session is on another basis, an event no list names, and nothing is filled onto it.
FILL_BASIS_GAP = 0.10


def fill_actions(tonight: pd.Timestamp, read_with_prices: pd.DataFrame | None = None) -> pd.DataFrame | None:
    """NSE's price-stepping actions (symbol, kind, ex_date), or None when the list cannot be read (S324).

    The committed action file and the announced list (as check_corporate_actions.nse_actions reads them), plus the
    rows read with tonight's closes. Both committed files must be readable, and the announced list (45 days back,
    21 ahead) must reach tonight: one that ends before it is stale and could miss tonight's ex-date."""
    from scripts import check_corporate_actions as cca

    recent = cca.announced_actions(cca.NSE_RECENT)
    if recent is None or recent.empty or not recent["ex_date"].max() >= tonight:
        return None
    try:
        committed = pd.read_parquet(cca.NSE_ACTIONS)
    except (OSError, ValueError):
        return None
    frames = [f for f in (committed, recent, read_with_prices) if f is not None and not f.empty]
    rows = pd.concat([f.reindex(columns=["symbol", "kind", "ex_date", "purpose"]) for f in frames], ignore_index=True)
    rows["ex_date"] = pd.to_datetime(rows["ex_date"], errors="coerce")
    step = rows["kind"].isin(FILL_STEP_KINDS) | (
        (rows["kind"] == "other") & rows["purpose"].astype(str).str.contains(_OTHER_STEP))
    return rows[step & rows["ex_date"].notna()]


def nse_fill(store: pd.DataFrame, extras: list[str], nse: pd.DataFrame | None, volume: pd.DataFrame | None,
             actions: pd.DataFrame | None) -> tuple[pd.DataFrame, dict[str, list[str]], dict[str, list[str]]]:
    """(the rows to add to `store`, {session: stocks filled}, {reason: stocks left without tonight's close}) (S324).

    For each extra with no close on the store's newest session ("tonight"): every session of the store in the check's
    BAND_CHECK_DAYS, from EXTRAS_CHECK_FROM, that lacks its close gets NSE's close as printed. That is on the
    store's basis when nothing has stepped the price since S, the last earlier session whose stored close is NSE's
    (a session where it is another exchange's proves no basis; with none that is NSE's, S is the first both have).
    A close chained from another exchange's would carry its gap to NSE's onward. A session is added to no stock's
    calendar. Not filled: NSE has no close for it tonight; no session both have within `nse`; the last such session's
    closes over FILL_BASIS_GAP apart; the action list cannot be read; an action with an ex-date after S up to
    tonight; or an NSE move beyond IMPLAUSIBLE_MOVE from one print to the next after S up to tonight (demergers no
    list names). `nse` is NSE's closes as printed; `volume` NSE's, or None."""
    from src.engine.corporate_actions import IMPLAUSIBLE_MOVE

    closes = sl.closes(store)
    tonight = pd.Timestamp(closes.index.max())
    first = max(tonight - pd.Timedelta(days=BAND_CHECK_DAYS), pd.Timestamp(EXTRAS_CHECK_FROM))
    window = closes.index[(closes.index >= first) & (closes.index <= tonight)]
    cells: dict[tuple[str, str], dict] = {}
    filled: dict[str, list[str]] = {}
    left: dict[str, list[str]] = {}
    for sym in sorted(set(extras)):
        stored = closes[sym].dropna() if sym in closes.columns else pd.Series(dtype=float)
        if tonight in stored.index:
            continue
        printed = nse[sym].dropna() if nse is not None and sym in nse.columns else pd.Series(dtype=float)
        printed = printed[printed > 0]
        why = ("no stored close to chain from" if stored.empty else
               "NSE's closes could not be read" if nse is None else
               "NSE's action list could not be read" if actions is None else
               "NSE has no close for it tonight" if tonight not in printed.index else None)
        if why:
            left.setdefault(why, []).append(sym)
            continue
        both = stored.index.intersection(printed.index).sort_values()
        same = both[(stored[both] - printed[both]).abs() < BAND_CHECK_PAISA]
        moves = printed / printed.shift(1) - 1.0
        ex_dates = actions.loc[actions["symbol"] == sym]
        for day in window.difference(stored.index).intersection(printed.index):
            before = both[both < day]
            why = None
            if before.empty:
                why = "no earlier session with both a stored and an NSE close in the check's frame"
            elif abs(float(stored[before[-1]]) / float(printed[before[-1]]) - 1.0) > FILL_BASIS_GAP:
                why = f"its stored close of {before[-1]:%d %b %Y} is not on NSE's level"
            else:
                proven = same[same < day]
                last = proven[-1] if len(proven) else before[0]
                hit = ex_dates[(ex_dates["ex_date"] > last) & (ex_dates["ex_date"] <= tonight)]
                big = moves[(moves.index > last) & (moves.index <= tonight) & (moves.abs() > IMPLAUSIBLE_MOVE)]
                if not hit.empty:
                    why = (f"NSE lists a {hit['kind'].iloc[0]} with ex-date "
                           f"{hit['ex_date'].iloc[0]:%d %b %Y}")
                elif not big.empty:
                    why = f"NSE's close moved {big.iloc[0]:+.0%} on {big.index[0]:%d %b %Y}"
            if why:
                if day == tonight:
                    left.setdefault(why, []).append(sym)
                continue
            traded = (float(volume.at[day, sym]) if volume is not None and sym in volume.columns
                      and day in volume.index else float("nan"))
            cells.setdefault((sym, "Close"), {})[day] = round(float(printed[day]), 2)
            cells.setdefault((sym, "Volume"), {})[day] = traded
            filled.setdefault(f"{day:%Y-%m-%d}", []).append(sym)
    rows = pd.DataFrame(cells, dtype="float64").sort_index() if cells else pd.DataFrame()
    return rows, dict(sorted(filled.items())), left


def fill_extras_from_nse(merged: pd.DataFrame, fetched: pd.DataFrame, extras: list[str], nse: pd.DataFrame | None,
                         today: date | None = None, path: str | None = None) -> pd.DataFrame:
    """After the night's write: NSE's close for the extras left without one (S324, nse_fill). Returns the store.

    `merged` is the store just written, `fetched` tonight's frame. The date guard is hold_extras_off_nse's: the run's
    IST date and tonight's newest fetched session must both have reached EXTRAS_CHECK_FROM. A second write of the
    store, so Screener's row, when it serves one, replaces the filled one (merge_into_store: tonight's value wins).
    Best effort: the night's prices are already stored, and a failure here is a warning."""
    if not extras or merged is None or merged.empty or fetched is None or fetched.empty:
        return merged
    if min(today or ist_now().date(), pd.Timestamp(fetched.index.max()).date()) < EXTRAS_CHECK_FROM:
        return merged
    try:
        closes = sl.closes(merged)
        tonight = pd.Timestamp(closes.index.max())
        printed = nse.attrs.get("as_printed") if nse is not None else None
        actions = fill_actions(tonight, printed.actions if printed else None) if nse is not None else None
        rows, filled, left = nse_fill(merged, extras, printed.close if printed else nse,
                                      printed.volume if printed else None, actions)
        if not rows.empty:
            merged, _, _ = sl.merge_into_store(rows, path=path)
            print("Extra universe, NSE's close for Screener's (S324): "
                  + "; ".join(f"{day}: {', '.join(names)}" for day, names in filled.items()))
        if left:
            print(f"Extra universe, left without a close for {tonight:%Y-%m-%d} (S324): "
                  + "; ".join(f"{why}: {', '.join(names)}" for why, names in sorted(left.items())))
    except Exception as exc:   # best effort: the night's prices are already stored
        print(f"::warning::Extra universe: NSE's close could not be filled in (S324, {type(exc).__name__}: {exc}); "
              "the night's prices were stored before it.")
    return merged


def fold_band_store(path: str | None = None, store: str | None = None,
                    nse: pd.DataFrame | None = None) -> list[str]:
    """Fold the band's retired store into the main store, then remove the local copy (S198 (e) D1). Returns the
    stocks folded in.

    Only stocks the main store does not hold are taken: the band fetched them from Screener the way the main path
    fetches a new stock (ten years weekly plus the daily year), so this is their first fetch moved, not a second
    source. A stock the main store holds keeps its own series, so a second fold changes nothing. Only the store's own
    dates are taken (the 8 Dec band added 238 sessions the store has no row for, and moved a Dashboard table), and
    only stocks the NSE check passes (band_check). One held back, or not judged, is left to collect_band, which
    fetches it as new. Without NSE's closes nothing is folded and the copy stays for the next night.
    """
    source = path or BAND_STORE
    if not os.path.exists(source):
        return []
    if nse is None:
        print("::warning::Ultra Nano band store not folded tonight: NSE's closes could not be read to check it.")
        return []
    band = sl.load_store(source)
    stored = sl.load_store(store)
    if stored.empty:
        print("Ultra Nano band store not folded: the main store holds no session to fold it into.")
        return []
    have = set(sl.closes(stored).columns.astype(str))
    take = sorted(set(sl.closes(band).columns.astype(str)) - have) if not band.empty else []
    held: list[str] = []
    unjudged: list[str] = []
    if take:
        part = _only(band, take)
        part = part.loc[part.index.isin(stored.index)]          # the store's own dates: the fold adds none
        held, unjudged = band_check(part, nse)
        take = [s for s in take if s not in set(held) | set(unjudged)]
        if take:
            sl.merge_into_store(_only(part, take), path=store)
    os.remove(source)
    print(f"Ultra Nano band store folded into the main store (S198 e): {len(take)} stocks added"
          + (f", e.g. {take[:10]}" if take else "")
          + f"; left to tonight's fetch: held by the NSE check {len(held)} {held[:30]}, "
          f"not judged {len(unjudged)} {unjudged[:30]}; its local copy removed.")
    return take


def collect_band(skip: list[str], ids: dict[str, str], started: datetime,
                 path: str | None = None, store: str | None = None, now=datetime.now,
                 nse: pd.DataFrame | None = None, started_ist: datetime | None = None,
                 early: datetime | None = None, nse_file=None) -> dict[str, str]:
    """Fetch the band into the main store; print what was served, held, not served and not reached. Returns the ids.

    Best effort, like the extras: nothing here gates the night, and it runs after the night's prices are in the
    store, so a failure here costs them nothing. A stock new to the store gets ten years weekly plus the daily
    year, one already there the daily year; the deep check's weekly decade is for the ranked stocks only. Only the
    store's own dates are written (the band adds no session), and only stocks the NSE check passes (band_check):
    without NSE's closes (`nse`) nothing is fetched. `started_ist`: the run's start, at which today's close is judged
    settled or not, as for the night's prices (S310, audit U04-05; None: the time now). `early`, `nse_file`: the proof
    the night's prices were kept on before 22:30 IST and NSE's file, which the band's closes must bear out too (S413).
    """
    names, as_of = band_symbols(skip, path)
    if not names:
        print("Ultra Nano band (S198 c): no band list, or every stock in it is collected above; nothing fetched.")
        return ids
    if nse is None:
        print("::warning::Ultra Nano band not fetched tonight: NSE's closes could not be read to check it.")
        return ids
    target = store      # None: the store the app loads (screener_loader.SCREENER_PRICES_FILE)
    whole = sl.load_store(target)
    stored = sl.closes(whole)
    have = set(stored.columns.astype(str)) if not stored.empty else set()
    new = [s for s in names if s not in have]
    old = [s for s in names if s in have]
    parts: list[pd.DataFrame] = []
    reached = 0
    for group, is_new in [(new[i:i + BAND_GROUP], True) for i in range(0, len(new), BAND_GROUP)] + \
                         [(old[i:i + BAND_GROUP], False) for i in range(0, len(old), BAND_GROUP)]:
        if _site_stopped() or (now() - started).total_seconds() / 60 >= BAND_BUDGET_MIN:
            break
        if is_new:
            got, ids, _ = fetch_new_history(group, ids)
        else:
            got, ids, _ = sl.fetch_universe(group, days=SCREENER_DAYS, ids=ids, delay_s=SCREENER_DELAY_S)
        parts.append(got)
        reached += len(group)
    frame = _concat_fresh(*parts)
    served = sorted(set(sl.closes(frame).columns.astype(str))) if not frame.empty else []
    held: list[str] = []
    unjudged: list[str] = []
    if not frame.empty:
        early = confirmed_early(frame, early, served, nse_file, what="the Ultra Nano band")
        frame, dropped = _drop_unsettled(frame, now=started_ist, early=early)
        outside = int((~frame.index.isin(whole.index)).sum())
        frame = frame.loc[frame.index.isin(whole.index)]       # the store's own dates: the band adds no session
        held, unjudged = band_check(frame, nse)
        priced = sl.closes(frame)
        # A stock left with no close on the store's dates is not written: an empty column would make it "stored", and
        # the next night would fetch it the daily year only, without its ten years.
        frame = _only(frame, set(priced.columns[priced.notna().any()].astype(str)) - set(held))
        print(f"  NSE check (S198 e): newest {BAND_CHECK_DAYS} days, {len(served) - len(unjudged)} judged; "
              f"held back {len(held)}: {held[:30]}; not judged (under {BAND_CHECK_SESSIONS} sessions with both) "
              f"{len(unjudged)}: {unjudged[:30]}; {outside} session(s) the store has no row for left out")
        if held:
            print(f"::warning::Ultra Nano band: {len(held)} stock(s) not written tonight, their Screener close is "
                  f"not NSE's (S198 e): {held[:30]}")
    if not frame.empty:
        rebased: dict = {}
        merged, new_rows, _ = sl.merge_into_store(frame, path=target, rebased=rebased)
        c = sl.closes(merged)
        print(f"  store after the band: {merged.shape[0]} sessions x {c.shape[1]} stocks, +{new_rows} new "
              f"session(s)" + (f"; dropped unsettled {dropped}" if dropped else ""))
        for sym, info in sorted(rebased.items()):     # as the main merge prints them: this rewrites history
            print(f"  REBASED {sym} (band): factors {info['factors']} from {info['boundaries']}, "
                  f"{info['dates_rescaled']} stored date(s) back to {info['oldest_date']}")
    not_served = sorted(set((new + old)[:reached]) - set(served))
    print(f"Ultra Nano band (S198 c): {len(names)} stocks from ₹800 Cr outside the Nifty 1000 not collected above "
          f"(caps of {as_of or 'an unknown date'}); served {len(served)} "
          f"({len(set(served) & set(new))} new, ten years weekly plus the daily year), held back {len(held)}; "
          f"not served {len(not_served)}: {not_served[:30]}; not reached tonight {len(names) - reached}"
          + (" (the site asked us to stop)" if _site_stopped() else
             f" (the {BAND_BUDGET_MIN:.0f}-minute budget)" if reached < len(names) else ""))
    return ids


def _record_deep_check(today: date | None = None, path: str = SCREENER_DEEP_CHECK_FILE) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"last": (today or date.today()).isoformat()}, fh)


def unfinished_session(cut_short: bool, stored: pd.DataFrame, merged: pd.DataFrame, before: date | None) -> date | None:
    """The session this walk leaves partly fetched, or None (S311, audit U04-03).

    Its newest session, when Screener stopped the walk before the ranked lists were done and that session is new to
    the store, or was already left unfinished by the walk `before`. A walk cut short on a day with no new session (a
    weekend, or a run before the 22:30 IST settle) loses nothing the store did not already hold."""
    if not cut_short or merged.empty:
        return None
    newest = pd.Timestamp(merged.index.max())
    if stored.empty or newest > pd.Timestamp(stored.index.max()) or before == newest.date():
        return newest.date()
    return None


def run() -> int:
    started = datetime.now()
    # Today's close is judged settled or not at the walk's start, on India's clock (S310, audit U04-05): runners
    # keep UTC, and _drop_unsettled reads a naive time as IST, so `started` above must not be passed.
    started_ist = ist_now()
    print(f"[{started:%Y-%m-%d %H:%M:%S}] Screener sync starting…")
    early = early_proof(started_ist)
    if early:
        print(f"Today's session settled before 22:30 IST, by NSE's file of {early:%H:%M}; its closes are checked after the "
              "walk, before any is kept (S413).")

    universe_df = fetch_indices_data(["NIFTY TOTAL MARKET"])
    if universe_df.empty or "Symbol" not in universe_df:
        print("[ERROR] Universe load returned empty; nothing to fetch.")
        return 1
    core = _tradable_universe_symbols(universe_df["Symbol"].dropna().unique().tolist())
    symbols = gated_universe(core)
    print(f"Universe: {len(symbols)} tradable symbols (DUMMY excluded): "
          f"{len(core)} of the 750, {len(symbols) - len(core)} more of the Nifty 1000")

    stored = sl.load_store()
    stored_closes = sl.closes(stored)
    stored_symbols = stored_closes.columns.astype(str).str.strip().str.upper().tolist() if not stored_closes.empty else []
    extras = extra_symbols(symbols)
    print(f"Extra universe (best effort, after the 750): {len(extras)} symbols")
    new_current, _ = current_universe_delta(symbols, stored_symbols)
    _, exited = current_universe_delta(symbols + extras, stored_symbols)
    print(f"Stored Screener symbols: {len(set(stored_symbols))}")
    print(f"New current symbols requiring history: {len(new_current)}")
    if new_current:
        print(f"  FORCED Screener historical acquisition: {new_current}")
    print(f"Exited current symbols (history retained, no further acquisition): {len(exited)}")

    # The session a walk before this one left unfinished, if the store still says so (S311); read before any write.
    unfinished = cut_short_session(sl.SCREENER_PRICES_FILE)

    ids = sl.load_ids()
    print(f"Known company ids: {len(ids)} (the rest resolve on first sight)")

    # A newly arrived current symbol gets its own acquisition pass first. This
    # is intentionally separate from the ordinary nightly sweep: it makes
    # universe churn a hard data-integrity gate rather than something that can
    # be missed because a later broad fetch was partial or rate-limited.
    forced = pd.DataFrame()
    forced_unresolved: list[str] = []
    pending: list[str] = []
    if new_current:
        forced, ids, forced_unresolved = fetch_new_history(new_current, ids)
        forced_closes = sl.closes(forced)
        forced_missing, forced_empty = _validate_current_price_coverage(new_current, forced_closes)
        pending = sorted(set(forced_missing) | set(forced_empty))
        if pending:
            # A just-listed member Screener has no page for yet (TRIVENIPT on
            # 9 Oct 2026) used to stop the whole night here, so no stock got
            # that session. It is recorded and the run fails at the end, after
            # everyone else is published (owner, 10 Oct 2026).
            print(f"::error::New index members with no Screener history yet: {pending}")
            if forced_missing:
                print(f"  missing columns: {forced_missing}")
            if forced_empty:
                print(f"  empty price series: {forced_empty}")
            if forced_unresolved:
                print(f"  unresolved: {forced_unresolved}")

        for symbol in [s for s in new_current if s not in pending]:
            series = forced_closes[symbol].dropna()
            print(
                f"  {symbol}: {len(series)} price rows, "
                f"{str(series.index.min())[:10]} -> {str(series.index.max())[:10]}"
            )
        print(f"  Forced acquisition complete: {len(new_current) - len(pending)}/{len(new_current)} symbols")

    # Existing current symbols continue through the normal paced sweep. New
    # symbols are excluded because they were already fetched above; this avoids
    # doubling requests while preserving the explicit forced-acquisition gate.
    regular_symbols = [symbol for symbol in symbols if symbol not in set(new_current)]
    deep = _deep_check_due()
    days = SCREENER_DEEP_HISTORY_DAYS if deep else SCREENER_DAYS
    if deep:
        print(f"DEEP CHECK tonight: fetching {days} days (weekly) for every symbol to "
              "compare the whole stored history with Screener's current basis.")
    frame_regular = pd.DataFrame()
    unresolved: list[str] = []
    if regular_symbols:
        frame_regular, ids, unresolved = sl.fetch_universe(
            regular_symbols, days=days, ids=ids, delay_s=SCREENER_DELAY_S
        )
    frame_extra = pd.DataFrame()
    if extras and str(metrics.snapshot().get("facts", {}).get("screener_run_complete")) != "no":
        have = set(stored_symbols)
        extra_new = [x for x in extras if x not in have]
        extra_old = [x for x in extras if x in have]
        parts = []
        extra_unresolved: list[str] = []
        for group, is_new in ((extra_new, True), (extra_old, False)):
            if not group:
                continue
            if is_new:
                got, ids, miss = fetch_new_history(group, ids)
            else:
                got, ids, miss = sl.fetch_universe(group, days=days, ids=ids,
                                                   delay_s=SCREENER_DELAY_S)
            parts.append(got)
            extra_unresolved += miss
            if str(metrics.snapshot().get("facts", {}).get("screener_run_complete")) == "no":
                break
        frame_extra = _concat_fresh(*parts)
        served = frame_extra.shape[1] // 2 if not frame_extra.empty else 0
        print(f"Extra universe: {served}/{len(extras)} served "
              f"({len(extra_new)} new, fetched with ten years weekly plus the daily year); "
              f"{len(extra_unresolved)} not served: {extra_unresolved[:20]}")
    elif extras:
        print("Extra universe skipped: the site asked us to stop during the 750.")
    # The ranked lists only: the band after them is best effort (S311).
    cut_short = _site_stopped()
    frame = _concat_fresh(forced, frame_regular, frame_extra)
    unresolved = forced_unresolved + unresolved
    sl.save_ids(ids)
    print(f"Fetched {frame.shape[1] // 2 if not frame.empty else 0} symbols; "
          f"{len(unresolved)} unresolved")
    if unresolved[:8]:
        print(f"  unresolved sample: {unresolved[:8]}")

    if frame.empty:
        print("Nothing came back; leaving the store untouched.")
        return 1

    nse_file = nse_file_of(started_ist.date()) if early else None
    early = confirmed_early(frame, early, symbols + extras, nse_file, cut_short=cut_short)
    frame, dropped = _drop_unsettled(frame, now=started_ist, early=early)
    if dropped:
        print(f"Dropped {len(dropped)} unsettled session(s): {dropped}")

    # NSE's closes, read before the night's write so the extras (the Ultra Nano list from 31 Dec) are checked as the
    # band is, from the 1 Jan 2027 session (S310, audit U04-02); the band still runs after the write, below.
    nse = nse_for_checks()
    fetched = frame
    frame, _held_extras = hold_extras_off_nse(frame, extras, nse, today=started_ist.date())

    rebased: dict = {}
    merged, new_rows, preserved = sl.merge_into_store(frame, rebased=rebased, weekly=deep)
    c = sl.closes(merged)
    # A restated split/bonus/demerger: older stored prices moved onto
    # Screener's new basis. Printed per symbol, because this rewrites history.
    print(f"Restatements applied to older history: {len(rebased)} symbol(s)")
    for sym, info in sorted(rebased.items()):
        print(f"  REBASED {sym}: factors {info['factors']} from {info['boundaries']}, "
              f"{info['dates_rescaled']} stored date(s) back to {info['oldest_date']}"
              f"{', volume too' if info['volume_rescaled'] else ''}")
    if deep and str(metrics.snapshot().get("facts", {}).get("screener_run_complete")) != "no":
        _record_deep_check()

    # NSE's close for the extras Screener left without one (S324): after the write, so it is checked against the basis
    # the store is now on, and a failure costs no price.
    merged = fill_extras_from_nse(merged, fetched, extras, nse, today=started_ist.date())
    c = sl.closes(merged)

    # After the night's prices are written, so the band can never cost them a price (S198 (c), (e) D1).
    try:
        if nse is not None:       # without NSE's closes nse_for_checks has warned: the band waits a night
            fold_band_store(nse=nse)
            ids = collect_band(symbols + extras, ids, started, nse=nse, started_ist=started_ist, early=early,
                               nse_file=nse_file)
            sl.save_ids(ids)
    except Exception as exc:   # best effort: the night's prices are already stored
        print(f"::warning::Ultra Nano band collection failed ({type(exc).__name__}: {exc}); "
              "the night's prices were stored before it, and each write replaces the store whole.")

    # After the last write of the store, as each write drops the record (S311, audit U04-03).
    session = unfinished_session(cut_short, stored, merged, unfinished)
    if session is not None:
        mark_cut_short(sl.SCREENER_PRICES_FILE, session)
        print(f"::warning::Screener stopped the walk partway: the store holds {session} for part of the ranked lists "
              "only. What arrived is kept; the catch-up walks again, at most twice a session.")
    if early and pd.Timestamp(merged.index.max()).date() == started_ist.date():
        mark_early(sl.SCREENER_PRICES_FILE, early)        # who reads the store tonight knows its session is settled (S413)

    # Final universe-vs-store gate. Publication must never proceed with a
    # current tradable symbol absent from the merged Screener history.
    missing, empty = _validate_current_price_coverage(symbols, c)
    print(
        f"Universe/price-store reconciliation: "
        f"{len(symbols) - len(missing) - len(empty)}/{len(symbols)} symbols have usable Close history"
    )
    # New members still waiting on Screener are recorded, not a reason to stop.
    # A member that HAD history and lost it still is.
    missing = [m for m in missing if m not in pending]
    empty = [e for e in empty if e not in pending]
    write_pending_history(pending)
    if missing or empty:
        if missing:
            print(f"[ERROR] Missing current-universe price symbols: {missing}")
        if empty:
            print(f"[ERROR] Current-universe symbols with empty Close history: {empty}")
        print("[ERROR] Refusing successful completion/publication until coverage is complete.")
        return 3

    print(f"Store: {merged.shape[0]} sessions x {c.shape[1]} symbols "
          f"({str(c.index[0])[:10]} -> {str(c.index[-1])[:10]})")
    print(f"  +{new_rows} new session(s), {preserved} cell(s) preserved from earlier runs")

    cov = c.notna().sum(axis=1)
    print("last 5 sessions by coverage:")
    for d in c.index[-5:]:
        print(f"  {str(d)[:10]}  {int(cov.loc[d]):4d}/{c.shape[1]}  "
              f"{cov.loc[d] / c.shape[1] * 100:5.1f}%")

    facts = metrics.snapshot().get("facts", {})
    if str(facts.get("screener_run_complete")) == "no":
        print("NOTE: the site asked us to stop partway. What arrived is kept; "
              "the rest is left for the next run.")
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Screener sync done "
          f"({(datetime.now() - started).total_seconds() / 60:.1f} min).")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
