"""Catch corporate actions masquerading as price moves.

NSE applies circuit limits of 5%, 10% or 20% to almost everything it lists. A
single session that moves 50% or 79% therefore did not happen as a price move.
It is a stock split, a bonus issue, or a demerger showing up in the price series
as though the money had evaporated.

That distinction matters here more than in most systems, because this is a
momentum strategy. A phantom -79% session is a catastrophic loss in a backtest
that never occurred, and a phantom +100% is a signal to buy something that never
rose. Neither is rare enough to ignore: the two-year frame carries sixteen such
sessions across 750 symbols.

Two different causes, both worth catching:

  SPLIT / BONUS -- an adjusted series is supposed to restate the whole history
  so no jump ever appears. When a jump appears anyway, the adjustment did not
  reach the history in hand. That is a data fault, and a fresh copy fixes it.

  DEMERGER / SPIN-OFF -- vendors often do NOT adjust these. The parent's price
  genuinely falls because value has left it, but the shareholder received shares
  in the new entity, so no economic loss occurred. A fresh copy does not fix
  this one; only tracking the entitlement does.

(Written for yfinance's auto_adjust, the source until Yahoo was retired on
2 Oct 2026; the prices are now Screener's closes and NSE's adjusted closes.)

detect() and summarise() find and classify; they never change a price. Only
adjust_prices() and adjust_ohlc() do, and only in memory: each scales the
history before an event in the committed log (load_events), and only where the
event's step is still in the prices in hand (_step_is_still_present). No file
is rewritten. A wrong correction applied silently is worse than a flagged
anomaly, and telling the two causes apart needs information the price series
does not carry, so a scan alone never adjusts anything.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.loaders.app_pack import resolve as _pack

# Beyond this, a single session is not a price move. NSE's widest ordinary band
# is 20%; index-derivative names can move further on results days, so the
# threshold sits well clear of both to keep the signal clean.
IMPLAUSIBLE_MOVE: float = 0.35

# The threshold for a step on an ex-date NSE announced a split, bonus or consolidation for, when its factor explains
# the step (_announced). A 1:2 bonus is -33.3% and a 1:3 bonus -25%, both under IMPLAUSIBLE_MOVE, so neither was ever
# flagged (S311). NSE's raw closes, 2010-2026: of 102 ex-dates with a factor between 0.55 and 1, 0.35 flags 4, 0.2
# flags 66 and 0.15 flags 76 (a 1:3 bonus is missed at 0.2 when the stock rises 7% that day); on the 545 ex-dates of
# any factor, once the history is restated, 0.15 flags none that 0.35 does not.
ANNOUNCED_MOVE: float = 0.15

# Ratio of today's price to yesterday's for the usual actions. A 1-for-5 split
# leaves the price at a fifth, so the ratio is 0.2.
COMMON_ACTIONS: dict[float, str] = {
    0.1000: "1:10 split",
    0.1250: "1:8 split",
    0.2000: "1:5 split",
    0.2500: "1:4 split",
    0.3333: "1:3 split",
    0.4000: "2:5 split",
    0.5000: "1:2 split or 1:1 bonus",
    0.6667: "3:2 (1:2 bonus)",
    0.7500: "4:3 (1:3 bonus)",
    2.0000: "2:1 reverse split",
    3.0000: "3:1 reverse split",
    5.0000: "5:1 reverse split",
    10.000: "10:1 reverse split",
}

# How close a ratio must sit to a clean action to be called one. Loose enough to
# survive a day's genuine drift on top of the action, tight enough that an
# arbitrary crash is not labelled a split.
RATIO_TOLERANCE: float = 0.04


def classify_ratio(ratio: float) -> tuple[str, float | None]:
    """Name the action a price ratio looks like, and how closely it matches.

    Returns (label, relative distance). An unmatched ratio is reported as a
    possible demerger rather than forced into the nearest split: a demerger
    leaves no clean ratio, and mislabelling one as a split would invite a
    "fix" that corrupts the data further.
    """
    if not np.isfinite(ratio) or ratio <= 0:
        return "unusable price", None
    best_label, best_gap = None, None
    for target, label in COMMON_ACTIONS.items():
        gap = abs(ratio - target) / target
        if best_gap is None or gap < best_gap:
            best_label, best_gap = label, gap
    if best_gap is not None and best_gap <= RATIO_TOLERANCE:
        return best_label, best_gap
    return "unmatched — possible demerger or spin-off", best_gap


# NSE's own action kinds (data/nse_prices/actions.parquet) whose price factor is
# exact. A demerger's or a rights issue's factor depends on prices, not on terms.
EXACT_KINDS: tuple[str, ...] = ("split", "bonus", "consolidation")


def _exact_actions(actions: pd.DataFrame | None, symbols: pd.Index) -> pd.DataFrame | None:
    """NSE's split, bonus and consolidation rows for `symbols` with a date and a factor, or None."""
    if actions is None or len(actions) == 0 or not {"symbol", "kind", "ex_date", "price_factor"} <= set(actions.columns):
        return None
    acts = actions[actions["kind"].isin(EXACT_KINDS) & actions["symbol"].isin(symbols)].copy()
    acts["ex_date"] = pd.to_datetime(acts["ex_date"], errors="coerce")
    acts["price_factor"] = pd.to_numeric(acts["price_factor"], errors="coerce")
    return acts[acts["ex_date"].notna() & (acts["price_factor"] > 0)]


def _announced(acts: pd.DataFrame | None, symbol: str, after: pd.Timestamp, day: pd.Timestamp,
               ratio: float) -> tuple[str, float, float] | None:
    """(label, NSE's factor, gap) when NSE's actions with an ex-date in (after, day] explain `ratio`, else None.

    A split and a bonus on one ex-date multiply: BOSCHLTD, ex 23 Dec 2026, split Rs 10 to Rs 2 (0.2) with a
    3:1 bonus (0.25) is a 0.05 step, which no single ratio in COMMON_ACTIONS is, so the step read
    "unclassified" and an F&O stock kept it as a -95% day until Screener restated (S310 L10). The factor is
    the product of the distinct actions (one action listed in two files counts once), or one of them alone
    (a row that already names both), whichever is nearer the step. It explains the step when the step sits
    nearer it than no move, the rule a step across a hole is held to (_hole_steps), not RATIO_TOLERANCE:
    Bosch also rose on its ex-date (BSE: 55,800 on 22 Dec, 3,265 on 23 Dec, x0.0585, 17% off 0.05), and the
    row carries NSE's factor, so neutralising it removes the action and keeps the day's own move.
    """
    if acts is None or acts.empty or not ratio > 0:
        return None
    hit = acts[(acts["symbol"] == symbol) & (acts["ex_date"] > after) & (acts["ex_date"] <= day)]
    if hit.empty:
        return None
    hit = hit.assign(_f=hit["price_factor"].round(6)).drop_duplicates(["kind", "_f"]).sort_values("ex_date")
    rows = list(hit.itertuples(index=False))
    options = [(float(np.prod([r.price_factor for r in rows])), rows)] + [(float(r.price_factor), [r]) for r in rows]
    factor, used = min(options, key=lambda o: abs(np.log(ratio / o[0])))
    if not abs(ratio - factor) < abs(ratio - 1.0):
        return None
    gap = abs(ratio - factor) / factor

    def named(r) -> str:
        purpose = str(getattr(r, "purpose", "") or "")
        return f"{r.kind} {r.ex_date:%d %b %Y}" + (f" ({purpose})" if purpose and purpose != "nan" else "")

    return "NSE " + "; ".join(named(r) for r in used), factor, gap


def _hole_steps(frame: pd.DataFrame, threshold: float, actions: pd.DataFrame | None) -> list[dict[str, Any]]:
    """Steps on the first print after a hole that NSE's own action file explains (S264 C04-034).

    `detect` compares each close with the previous ROW, so when the vendor has no
    print on the session before a split, the ratio is NaN and the step is never
    flagged. Comparing across the hole with the last real print instead flagged 63
    steps on the Screener store from 7 Jun 2024 to 1 Dec 2026, most of them
    week-on-week on the store's weekly part (most symbols print only on Fridays
    until Sep 2025). None has a split, bonus or consolidation in NSE's file, and the
    one traced in NSE's closes was a real move (PSB, 4 Apr 2025: 43.58 to 28.03 over
    four sessions on 15 to 31 million shares a day, and neither NSE list has a PSB
    action). A logged flag is neutralised, so
    those would have moved ranks. A step across a hole is flagged only when NSE lists a
    split, bonus or consolidation for the stock with its ex-date inside the hole,
    and the step sits nearer NSE's factor than no move. The row is dated on NSE's
    ex-date and carries NSE's factor as its ratio, so neutralising it removes the
    action and keeps the stock's own move over the hole.
    """
    acts = _exact_actions(actions, frame.columns)
    if acts is None:
        return []
    acts = acts.drop_duplicates(["symbol", "ex_date", "kind"]).sort_values("ex_date")
    steps: dict[tuple[str, pd.Timestamp], dict[str, Any]] = {}
    for a in acts.itertuples(index=False):
        printed = frame[a.symbol].dropna()
        before, after = printed[printed.index < a.ex_date], printed[printed.index >= a.ex_date]
        if before.empty or after.empty:
            continue
        last, this = before.index[-1], after.index[0]
        if frame.index.get_loc(this) - frame.index.get_loc(last) < 2:
            continue                                       # no hole: the row test below sees it
        step = steps.setdefault((a.symbol, this), {"last": last, "prev": float(before.iat[-1]),
                                                   "close": float(after.iat[0]), "factor": 1.0, "acts": []})
        step["factor"] *= float(a.price_factor)
        step["acts"].append((a.ex_date, a.kind, str(getattr(a, "purpose", "") or "")))
    rows: list[dict[str, Any]] = []
    for (symbol, _this), s in steps.items():
        observed = s["close"] / s["prev"] if s["prev"] > 0 else np.nan
        factor = s["factor"]
        if not (np.isfinite(observed) and abs(observed - 1.0) > min(threshold, ANNOUNCED_MOVE)
                and abs(observed - factor) < abs(observed - 1.0)):
            continue
        ex_date, kind, purpose = s["acts"][-1]
        rows.append({
            "Date": pd.Timestamp(ex_date), "Symbol": str(symbol), "Move": float(observed - 1.0),
            "Ratio": float(factor), "Prev Close": s["prev"], "Close": s["close"],
            "Looks Like": "NSE " + "; ".join(f"{k} {d:%d %b %Y}" + (f" ({p})" if p else "") for d, k, p in s["acts"]),
            "Match Gap": abs(observed - factor) / factor, "Kind": "split/bonus",
            "Last Print": pd.Timestamp(s["last"]), "Observed Ratio": float(observed),
        })
    return rows


def detect(
    prices: pd.DataFrame,
    threshold: float = IMPLAUSIBLE_MOVE,
    since: Any | None = None,
    actions: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Sessions whose move is too large to be a price move.

    `prices` is adjusted closes, dates by symbol. Returns one row per suspect
    session, worst first, with the action it resembles ("Move" holds a
    fraction: 0.5 is +50%). `actions`, NSE's own
    split/bonus/consolidation rows (symbol, kind, ex_date, price_factor), adds the
    steps that sit on the first print after a hole (`_hole_steps`); without it a
    step across a hole is not seen. It also names a row step before the table of
    single ratios does (`_announced`): a split and a bonus on one ex-date match
    only their product. A step they explain is flagged from ANNOUNCED_MOVE up, not
    `threshold`: a 1:2 or 1:3 bonus is a smaller step than any crash the rule is for (S311).
    """
    if prices is None or prices.empty:
        return pd.DataFrame()

    frame = prices.apply(pd.to_numeric, errors="coerce")
    if since is not None:
        frame = frame.loc[frame.index >= pd.Timestamp(since)]
    if len(frame) < 2:
        return pd.DataFrame()

    ratio = frame / frame.shift(1)
    move = ratio - 1.0
    flagged = move.abs() > threshold
    acts = _exact_actions(actions, frame.columns)
    look = flagged
    if acts is not None and not acts.empty:
        # Smaller steps too, of the stocks NSE lists an action for: kept below only when it explains them.
        look = flagged | (move.abs().gt(ANNOUNCED_MOVE) & frame.columns.isin(acts["symbol"]))

    rows: list[dict[str, Any]] = []
    for date, symbol in zip(*np.where(look.to_numpy())):
        d = frame.index[date]
        s = frame.columns[symbol]
        r = float(ratio.iat[date, symbol])
        if not np.isfinite(r):
            continue
        # NSE's announced actions first (S310 L10), then the table of single ratios. An announced
        # match carries NSE's factor as its ratio, as a step across a hole does, so neutralising it
        # removes the action and keeps the day's own move.
        nse = _announced(acts, str(s), pd.Timestamp(frame.index[date - 1]), pd.Timestamp(d), r)
        if nse is None and not flagged.iat[date, symbol]:
            continue
        label, gap = (nse[0], nse[2]) if nse else classify_ratio(r)
        split_like = nse is not None or (gap is not None and gap <= RATIO_TOLERANCE)
        rows.append(
            {
                "Date": pd.Timestamp(d),
                "Symbol": str(s),
                "Move": float(r - 1.0),
                "Ratio": nse[1] if nse else r,
                "Prev Close": float(frame.iat[date - 1, symbol]),
                "Close": float(frame.iat[date, symbol]),
                "Looks Like": label,
                "Match Gap": gap,
                "Kind": "split/bonus" if split_like else "unclassified",
                **({"Observed Ratio": r} if nse else {}),
            }
        )

    rows += _hole_steps(frame, threshold, actions)
    if not rows:
        return pd.DataFrame()
    out = pd.DataFrame(rows)
    return out.reindex(out["Move"].abs().sort_values(ascending=False).index)


def summarise(found: pd.DataFrame) -> dict[str, Any]:
    if found is None or found.empty:
        return {"total": 0, "split_like": 0, "unclassified": 0, "symbols": []}
    return {
        "total": int(len(found)),
        "split_like": int((found["Kind"] == "split/bonus").sum()),
        "unclassified": int((found["Kind"] == "unclassified").sum()),
        "symbols": sorted(found["Symbol"].unique().tolist()),
        "worst": {
            "symbol": found.iloc[0]["Symbol"],
            "date": found.iloc[0]["Date"].strftime("%Y-%m-%d"),
            "move": float(found.iloc[0]["Move"]),
        },
    }


# ── Neutralising a flagged session ───────────────────────────────────────────

# Anchored to the repository root, not to the working directory.
#
# A relative path made this file resolvable only when the process happened
# to be started from the repo root, and load_events answers a missing file
# with an empty list -- so a different cwd did not fail, it silently stopped
# neutralising every logged split. The screener would then score a stock
# through a phantom crash the vendor never restated (a 1:3 split reads as
# -67%) and bury it, with nothing anywhere saying so. src/loaders/
# indices_loader.py already resolves its data files this way.
LOG_PATH = Path(__file__).resolve().parents[2] / "data" / "corporate_actions_log.json"

# `verdict` values on a flagged session. PRICE_MOVE: confirmed genuine, never
# neutralised. CORPORATE_ACTION: confirmed an action even though the symbol
# trades in F&O (see load_events) -- set by hand, or by the Screener check once
# Screener has restated the history.
PRICE_MOVE = "price_move"
CORPORATE_ACTION = "corporate_action"

# NSE's current F&O underlyings, refreshed by scripts/sync_fo_symbols.py.
FO_SYMBOLS_PATH = LOG_PATH.parent / "nse_fo_symbols.json"


def load_fo_symbols(path: str | Path = FO_SYMBOLS_PATH) -> set[str]:
    """Symbols with F&O contracts, or an empty set (then no F&O rule applies)."""
    import json

    try:
        with Path(_pack(path)).open(encoding="utf-8") as fh:
            return {str(s).strip().upper() for s in json.load(fh).get("symbols", [])}
    except (OSError, ValueError, AttributeError):
        logger.warning("No readable F&O symbol list at %s; the F&O rule is off.", path)
        return set()


def needs_confirmation(event: dict[str, Any], fo_symbols: set[str]) -> bool:
    """An F&O move matching no split/bonus ratio, not yet confirmed an action.

    The +/-35% rule rests on NSE circuit limits (20% at most), and F&O stocks
    have none: YESBANK's March 2020 crash, IDEA's and the PSU banks' rallies,
    POLICYBZR on 2026-09-24 were all real. Owner, 2026-09-25: treat such a move
    as real until Screener restates the history -- a demerger is restated
    within days, a crash never is.
    """
    return (event.get("kind") != "split/bonus"
            and str(event.get("symbol", "")).upper() in fo_symbols
            and event.get("verdict") != CORPORATE_ACTION)


def load_events(path: str | Path = LOG_PATH,
                fo_symbols: set[str] | None = None) -> list[dict[str, Any]]:
    """The flagged sessions to neutralise, or an empty list.

    Left out: sessions confirmed as genuine price moves, and F&O moves not yet
    confirmed as corporate actions (needs_confirmation).
    """
    import json

    # The app-pack copy first, then the check: a pack holding the log where the
    # checkout does not used to read as no log at all (S264 C04-036 b).
    p = Path(_pack(path))
    if not p.exists():
        # Not an error -- a repo with no flagged actions is legitimate -- but it
        # must never be indistinguishable from the log failing to resolve.
        logger.warning(
            "No corporate-actions log at %s; no flagged split, bonus or "
            "demerger will be neutralised before ranking.", p,
        )
        return []
    try:
        with p.open(encoding="utf-8") as fh:
            log = json.load(fh)
    except (ValueError, OSError) as exc:
        # Same stakes as the missing-file case above, and it used to be silent:
        # an unreadable log switches off every neutralisation.
        logger.error(
            "Corporate-actions log %s is unreadable (%s); no flagged split, "
            "bonus or demerger will be neutralised before ranking.",
            p, type(exc).__name__,
        )
        return []
    events = list((log.get("events") or {}).values())
    # A session the owner confirmed as a real price move stays on the record
    # (so the detector never re-flags it) but is never neutralised. The +/-35%
    # rule assumes NSE circuit limits, and F&O stocks have none: POLICYBZR fell
    # 36% on 2026-09-24 on a government announcement, and rescaling its history
    # by 0.64 would have erased a real crash from the ranking.
    fo = load_fo_symbols() if fo_symbols is None else fo_symbols
    return [e for e in events
            if e.get("verdict") != PRICE_MOVE and not needs_confirmation(e, fo)]


def adjust_prices(
    prices: pd.DataFrame, events: list[dict[str, Any]] | None
) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """Remove flagged discontinuities by rescaling the history before each one.

    A 1:2 split halves the price overnight. Scaling every earlier price by the
    same ratio removes the step, leaving the stock's actual trajectory intact --
    which is exactly what the vendor's own adjustment would have done had it
    reached this data.

    Two properties matter more than the arithmetic:

    IT IS NEVER WRITTEN DOWN. The adjustment happens in memory, at read time,
    derived from the flagged event. A patch written into the stored prices
    would instead be applied on top of the vendor's, double-counting the split
    and producing a fresh error harder to spot than the original.

    AND IT IS RE-VERIFIED AGAINST THE PRICES IN HAND. The events come from a
    committed log, not from a live scan, so "the vendor restated it, the guard
    stops flagging it, nothing is applied" was not true of this function: it
    applied every logged event unconditionally. A vendor can restate a
    split-adjusted series weeks after the action (Yahoo, the source until
    2 Oct 2026, did so one to four weeks after for Indian series) -- exactly
    the window this log exists to cover -- and on the day that landed, the history would have
    been scaled by the ratio a SECOND time. A 1:3 split would have read as 1:9.
    So each event is checked against the actual ratio at its own date and
    skipped once the step is gone.

    IT ASSUMES A DEMERGER IS VALUE-NEUTRAL. For a split or bonus that is exact.
    For a demerger it is an approximation: the parent's price genuinely falls,
    but the holder receives shares in the new entity worth roughly the drop, so
    treating the session as no-change is much closer to the truth than booking a
    -65% loss that never happened.

    Returns the adjusted frame and the events actually applied.
    """
    if prices is None or prices.empty or not events:
        return prices, []

    out = prices.copy()
    applied: list[dict[str, Any]] = []
    index = pd.DatetimeIndex(out.index)

    for event in events:
        symbol = event.get("symbol")
        if symbol not in out.columns:
            continue
        try:
            when = pd.Timestamp(event["date"])
            ratio = float(event["ratio"])
        except (KeyError, TypeError, ValueError):
            continue
        if not np.isfinite(ratio) or ratio <= 0:
            continue
        before = index < when
        if not before.any():
            continue
        if not _step_is_still_present(out[symbol], when, ratio):
            # The vendor restated this series; the step the log describes is no
            # longer in the data. Applying the ratio now would re-create the
            # discontinuity it was written to remove.
            continue
        col = out.columns.get_loc(symbol)
        out.iloc[before, col] = out.iloc[before, col] * ratio
        applied.append({**event, "applied": True})

    return out, applied


def _step_is_still_present(
    series: pd.Series, when: pd.Timestamp, ratio: float
) -> bool:
    """Does ``series`` still show the logged discontinuity at ``when``?

    Compares the session's ACTUAL ratio against the logged one. A restated
    series moves normally across that date, so the observed ratio sits near 1.0
    and nowhere near the logged fraction; an unrestated one still carries the
    step. The test is "closer to the logged ratio than to no move at all",
    which needs no threshold of its own and degrades safely: an unreadable or
    absent price returns False, and not adjusting is the reversible mistake.
    """
    values = pd.to_numeric(series, errors="coerce")
    # The first real print on or after the event date. Looking only at the
    # exact session meant a vendor hole on that one day read as "restated" and
    # left the phantom crash in place, visible on the very next print.
    after = values.loc[values.index >= when].dropna()
    at = after.iloc[0] if not after.empty else np.nan
    prior = values.loc[values.index < when].dropna()
    if not np.isfinite(at) or prior.empty:
        return False
    previous = float(prior.iloc[-1])
    if previous <= 0:
        return False
    observed = float(at) / previous
    return abs(observed - ratio) < abs(observed - 1.0)


def adjust_ohlc(
    frames: dict[str, pd.DataFrame], events: list[dict[str, Any]] | None
) -> tuple[dict[str, pd.DataFrame], list[dict[str, Any]]]:
    """Neutralise flagged actions across every PRICE frame at once.

    ``adjust_prices`` fixes one frame. The ranking pipeline reads four --
    adjusted close, close, high and low -- and adjusting a subset is worse than
    adjusting none: a 52-week high drawn from unadjusted highs sits three times
    above a split-adjusted close, so the stock reads as 67% below its own high
    and fails the Near-52W-High gate forever, on a split that never cost a
    holder a rupee.

    VOLUME IS DELIBERATELY NOT ADJUSTED. A split multiplies share count as it
    divides price, so historical volume really is on a different scale after
    one. Nothing here reads it on that horizon: the only consumer is a 20-day
    relative-volume label (MomentumEngine._precompute_signals), which compares the last
    session against the trailing twenty and is blind to a step older than that.
    Adjusting it would buy nothing and quietly change a displayed label.

    Returns the adjusted frames under their original keys, and the events that
    were actually applied (once, not once per frame).
    """
    if not events:
        return dict(frames), []
    out: dict[str, pd.DataFrame] = {}
    applied: list[dict[str, Any]] = []
    for name, frame in frames.items():
        adjusted, used = adjust_prices(frame, events)
        out[name] = adjusted
        if not applied:
            applied = used
    return out, applied


def trustworthy_ath(
    highs: pd.Series,
    peak_dates: pd.Series | None,
    events: list[dict[str, Any]] | None,
) -> pd.Series:
    """Blank all-time highs recorded on a price scale we can no longer identify.

    The 52-week high is computed from the price frame, so adjusting that frame
    fixes it. THE ALL-TIME HIGH IS NOT: it arrives as a separate per-symbol CSV
    that the nightly job rebuilds from its own ten-year download
    (src/loaders/ath_loader.py). Nothing done to the two-year frame in memory
    reaches a number read from that file.

    And momentum.py takes ``max(snapshot_ath, window_high)``. A high left on a
    pre-split scale is by construction the LARGER number, so it wins that max
    and silently defeats the adjustment applied to the frame beside it. On the
    shipped snapshot, ABFRL read -86.5% from a high of 364.4 against a close of
    49.0, across a 1:3 split and a demerger that cost a holder nothing. "At
    What that actually costs, measured on the shipped snapshot rather than
    asserted: the "% ATH" COLUMN was wrong for fourteen names by up to 65
    percentage points -- PGIL read -55.1% against a true -10.0%, INDIAGLYCO
    -77.0% against -11.4% -- and readers sort on that column. The "At ATH" dot
    did NOT change for a single one of them: 17 of 750 lit green before and
    after, because every corrected name still sits outside the -5% threshold
    (STAR is closest at -6.1%). Nor does anything SELECT on it; the Qualified
    list filters on Above 50 EMA and Near 52W High.

    So this is a displayed number, not a gate outcome -- today. STAR is 1.1
    points from lighting up, and the error it would light up from was 24 points
    wide, which is the reason to fix the number rather than wait for the day it
    changes a signal.

    WHY THIS BLANKS RATHER THAN RESCALES. The obvious fix -- multiply the high
    by the action's ratio whenever it predates the action -- is wrong, and the
    shipped data is what proves it. That CSV is MIXED. Measured across the
    fourteen flagged names, eleven highs sat on the pre-action scale and three
    (PGIL, PARAS, TDPOWERSYS) were already restated, because the nightly job
    re-downloaded afresh and Yahoo, the source then (retired 2 Oct 2026),
    restated some Indian symbols and not others.
    The recorded peak date cannot tell the two apart: PGIL's peak predates its
    split and was adjusted anyway. Rescaling on that rule would have divided
    three correct highs by two.

    So this makes no claim about the vendor's state. A corporate action dated
    AFTER the recorded peak means that peak was printed on a scale which may or
    may not survive in the file, and there is no way to tell from the file
    itself -- so the entry is dropped and momentum.py's max() falls through to
    the window high, which this codebase HAS adjusted and can vouch for. An
    action dated before the peak leaves the peak alone: it was printed on the
    current scale.

    The degradation is bounded and already documented -- ath_loader says the
    in-memory fallback "is NOT an all-time high" -- and it self-heals, because
    the next peak the nightly job records on the current scale restores trust.
    A high on a scale the stock no longer trades on is not the safer answer.
    """
    if highs is None or highs.empty or not events:
        return highs
    out = pd.to_numeric(highs, errors="coerce").copy()
    dates = (
        pd.to_datetime(peak_dates, errors="coerce")
        if peak_dates is not None and not peak_dates.empty
        else None
    )

    for event in events:
        symbol = event.get("symbol")
        if symbol not in out.index:
            continue
        try:
            when = pd.Timestamp(event["date"])
        except (KeyError, TypeError, ValueError):
            continue
        if dates is not None and symbol in dates.index:
            peak = dates.loc[symbol]
            if pd.notna(peak) and pd.Timestamp(peak) >= when:
                # Printed after the action, so already on the current scale.
                continue
        out.loc[symbol] = np.nan

    return out
