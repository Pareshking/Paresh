"""Adjusted prices from NSE's own daily files.

Owner, 2026-09-27: build NSE adjusted prices and compare the rankings they
give with Screener's; only then make NSE the middle source. It is now the
ranking's second source (Screener first, NSE for what Screener lacks; no Yahoo
since 2 Oct 2026) and builds the long file from 2010.

The adjustment comes from NSE's corporate-actions file (Bc), checked against
the price. NSE's daily price file does NOT adjust its previous close for an
action: on ADANIPOWER's 1:5 split (ex 22 Sep 2025) it printed a previous close
of 709.40 against a close of 170.25 (checked in the first comparison run,
where every split and bonus was missed). So:

  1. each split, bonus or consolidation parsed from Bc (classify_purpose)
     is placed on the first session on or after its ex-date;
  2. it is applied only if the price agrees: the close that session over the
     last close before it is nearer the action's factor than to 1, and
     within 1.5x of it. Bc lists some actions twice under different dates;
     only the date the price actually moved passes. Bc also prints some
     ex-dates month-first; when the listed date fails, the date with day
     and month exchanged is tried;
  2b. a demerger has no factor in its text: it is priced at the ex-date's
     own fall (the value that left with the new company);
  3. every price before the ex-date is multiplied by the factor, volumes
     divided by it.

Ordinary dividends are not adjusted (neither does Screener), which keeps the
series comparable with Screener's; a dividend of LARGE_DIVIDEND of the close or
more is (owner, 3 Oct 2026). Price jumps beyond 1.8x either way with
no confirmed action are listed (demergers, special cases) but not adjusted.

Pure functions; scripts/nse_compare.py does the I/O.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

if TYPE_CHECKING:       # at run time only as_price_frames needs it, and it brings R2's library, which the catch-up does not install
    from src.loaders.price_source import PriceFrames

# Prices read every series that is the company's ordinary share, ranked so a
# day traded in more than one takes the main board's price (owner,
# 2026-10-03: the right stock and the right price, whatever the series). A
# stock moved to BZ (trade-for-trade, companies in default or out of
# compliance) dropped out of the price file -- 4,921 stock-days over 33
# stocks since 2008 (UNITECH, JYOTISTRUC, SUPREMEINF) -- and its return to EQ
# read as one fake jump over the gap. Not read: bonds (N1-N9, NA-NZ), gold
# bonds and G-secs (GB, GS), MF, depository receipts (DR), warrants (W*),
# partly paid shares (P1, another price), block deals (BL, negotiated) and
# E1/X1. The Nano Cap universe is picked by its own list, extra_universe.SERIES (EQ and BE).
SERIES_RANK = {"EQ": 0, "BE": 1, "RR": 1, "IV": 1, "BZ": 2, "T0": 3, "SM": 4, "ST": 4, "SZ": 5}
PRICE_SERIES = tuple(SERIES_RANK)
STEP_TOL = 1e-3                # |factor - 1| above this is an adjustment


def price_rows(prices: pd.DataFrame) -> pd.DataFrame:
    """The one row a stock's day is read from: stocks only, and of several series the best ranked (SERIES_RANK)."""
    p = prices[prices["series"].isin(PRICE_SERIES) & (prices["symbol"].fillna("") != "")].copy()
    p["_r"] = p["series"].map(SERIES_RANK).fillna(9)
    return (p.sort_values(["date", "symbol", "_r"])
             .drop_duplicates(["date", "symbol"], keep="first"))


def wide(prices: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Long NSE rows -> {field: dates x symbols} for close, prev_close, high, low, volume, value.

    Stocks only (index rows dropped); a symbol traded in more than one series
    on a day takes the best ranked (SERIES_RANK: EQ, then BE, then BZ ...).
    """
    p = price_rows(prices)
    out = {}
    for field in ("close", "prev_close", "high", "low", "volume", "value"):
        out[field] = (p.pivot(index="date", columns="symbol", values=field)
                        .sort_index().astype(float))
    return out


GAP_SHARE = 0.25              # more stocks than this stepping on one day: a missing session
CONFIRM_BAND = np.log(1.5)    # the session's move must be within 1.5x of the action's factor
JUMP = np.log(1.8)            # an unexplained move beyond this either way is listed
ACTION_KINDS = ("split", "bonus", "consolidation")
# Every kind the price basis reads: one list, so the long file, the two-year store (scripts/sync_nse_prices.keep_actions)
# and a former member's tail are adjusted for the same actions. The two-year store kept only splits, bonuses,
# consolidations, demergers and rights, so a scheme NSE filed for a demerger and a dividend of 10% or more stayed in
# its closes while the long file took them out (S264 C02-024).
BASIS_KINDS = ACTION_KINDS + ("demerger", "scheme", "rights", "dividend")
# Preference shares given free are read too where NSE's whole list is at hand, as the long file's build has it (_preference_bonus).
# The two-year store keeps them only while config.RANKING_AS_BACKTEST is on: until then a payout stays in behind the ranking and the record (S331, F80).
READ_KINDS = BASIS_KINDS + ("bonus_preference",)


def basis_actions(actions: pd.DataFrame, kinds: tuple[str, ...] = BASIS_KINDS) -> pd.DataFrame:
    """The rows of `actions` the price basis reads (`kinds`)."""
    if actions is None or actions.empty or "kind" not in actions.columns:
        return actions
    return actions[actions["kind"].isin(kinds)]
DEMERGER_FLOOR, DEMERGER_CAP = 0.05, 0.98   # a demerger's fall is applied only inside this
# A scheme of arrangement is priced as a demerger only on a fall beyond 15%:
# a merger or capital change under the same words leaves the price where it
# trades, and an ordinary down day on its ex-date must stay a real move.
SCHEME_CAP = 0.85
SMALL_FACTOR, SMALL_DAYS = 0.7, 45
# After a demerger the old share can sit at its lower price limit for days (GFLLIMITED 2019: 13 sessions, 95.95 to 42.05; GREENPLY
# 2019: four). Those falls are part of the demerger's (user, 26 Dec 2026: "Yes"); runs up stay a return: against what the holder
# really had, old and new share together, the rule is nearer in 11 of 13 runs down and in 3 of 10 runs up (S331).
LOCK_LIMITS = (0.05, 0.10, 0.20)
LOCK_MIN_DAYS = 2             # one day at a limit is an ordinary move
LOCK_TICK, LOCK_BAND = 0.06, 0.0015   # the limit price is rounded to a tick; the band is for dear shares


def gap_days(close: pd.DataFrame, prev_close: pd.DataFrame,
             tol: float = STEP_TOL, share: float = GAP_SHARE) -> pd.Series:
    """Days whose previous close is not our previous session's close for most stocks.

    That is a session missing from the record -- NSE traded (a Budget Sunday,
    a muhurat session) and we hold no file for it. Returns the share of
    stocks differing, for those days.
    """
    last = close.ffill().shift(1)
    pc = prev_close.reindex_like(close)
    both = last.notna() & pc.notna()
    differs = ((pc / last - 1).abs() > tol) & both
    frac = differs.sum(axis=1) / both.sum(axis=1).replace(0, np.nan)
    return frac[frac > share]


COPY_SHARE = 0.9              # more stocks than this unchanged in close AND volume: a copy


def copied_sessions(close: pd.DataFrame, volume: pd.DataFrame,
                    share: float = COPY_SHARE) -> pd.Series:
    """Sessions that repeat the one before: an NSE holiday stored as a trading day.

    R2 holds a file for nearly every NSE holiday from 2021 (26 Jan, 15 Aug,
    Diwali...; 2024 shows 265 "sessions" in a year of 262 weekdays), each a copy
    of the session before it, so the next day's previous close still matches.
    A real session never leaves nearly every stock's close and volume exactly
    unchanged. Returns the share of stocks repeated, for those days.
    """
    c, v = close.sort_index(), volume.reindex_like(close.sort_index())
    both = c.notna() & c.shift(1).notna() & v.notna() & v.shift(1).notna()
    same = (c == c.shift(1)) & (v == v.shift(1)) & both
    frac = same.sum(axis=1) / both.sum(axis=1).replace(0, np.nan)
    return frac[frac > share]


def _parsed(actions: pd.DataFrame) -> pd.DataFrame:
    """One row per (symbol, ex-date): the product of its parsed price factors.

    Demergers carry no factor in their text (it depends on the prices); they
    are kept with a NaN factor and priced from the move on the ex-date.
    """
    known = actions["kind"].isin(ACTION_KINDS) & actions["price_factor"].notna()
    a = actions[(known | actions["kind"].isin(("demerger", "scheme"))) & actions["ex_date"].notna()].copy()
    # One date type whatever the store held (dates, strings, other resolutions).
    a["date"] = pd.to_datetime(a["ex_date"]).dt.normalize().astype("datetime64[ns]")
    # One action, once. NSE lists the same split in its daily Bc file and in its
    # yearly corporate-action list, worded differently, so both rows survive a
    # dedupe on the text; multiplied, a 1:2 split became x0.25, which no price
    # move confirms, and the split went unapplied (HDFCBANK 2019, ADANIPOWER 2025:
    # 500 of 584 unconfirmed actions in the 2008-2026 audit, 3 Oct 2026). Two
    # different actions on one day (BAJFINANCE 2025: bonus and split) still multiply.
    a = a.assign(_f=a["price_factor"].round(6)).drop_duplicates(["symbol", "date", "kind", "_f"])
    return (a.groupby(["symbol", "date"], as_index=False)
             .agg(kind=("kind", lambda k: "+".join(sorted(set(k)))),
                  bc_factor=("price_factor", lambda f: f.prod() if f.notna().any() else np.nan)))


def _swapped(day: pd.Timestamp) -> pd.Timestamp | None:
    """The date with day and month exchanged, when that is a different date."""
    if day.day > 12 or day.day == day.month:
        return None
    return pd.Timestamp(year=day.year, month=day.day, day=day.month)


def _move_at(s: pd.Series, when: pd.Timestamp):
    """(first session on or after `when`, its close over the last close before it)."""
    if s.index.is_monotonic_increasing:         # the same two closes, looked up: 2,500 actions are asked for, each of a column of two years and more
        v, at = s.to_numpy(), int(s.index.searchsorted(when))
        later, earlier = np.flatnonzero(~np.isnan(v[at:])), np.flatnonzero(~np.isnan(v[:at]))
        if not later.size or not earlier.size:
            return None, np.nan
        return s.index[at + later[0]], float(v[at + later[0]] / v[earlier[-1]])
    after, before = s[s.index >= when].dropna(), s[s.index < when].dropna()
    if after.empty or before.empty:
        return None, np.nan
    return after.index[0], float(after.iloc[0] / before.iloc[-1])


def _confirms(move: float, factor: float) -> bool:
    off = abs(np.log(move / factor))
    return off < CONFIRM_BAND and off < abs(np.log(move))


def locked_moves(s: pd.Series, day: pd.Timestamp) -> list[tuple[pd.Timestamp, float]]:
    """[(session, its move)] for the unbroken run of sessions at the lower daily limit straight after `day`."""
    after, run = s[s.index >= day].dropna(), []
    for prev, now, when in zip(after.iloc[:-1], after.iloc[1:], after.index[1:]):
        if prev < 2 or not any(abs(now - prev * (1 - lim)) <= max(LOCK_TICK, LOCK_BAND * prev) for lim in LOCK_LIMITS):
            break
        run.append((when, float(now / prev)))
    return run if len(run) >= LOCK_MIN_DAYS else []


def action_factors(close: pd.DataFrame, actions: pd.DataFrame
                   ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(factors: dates x symbols, 1 except on a confirmed ex-date; one row per action).

    Each action's verdict:
      applied        the price moved by its factor on the ex-date
      date swapped   it did so on the date with day and month exchanged (Bc
                     files print some ex-dates month-first: E2E, MCX, VGL)
      demerger       a demerger, priced at the ex-date's own fall (the value
                     that left with the new company), as Screener does;
                     the days it then stays at its lower limit too (locked_moves)
      no move        the price did not move by it -- a duplicate date, or a
                     factor the market did not see
      duplicate      the same action already applied on that session: the Bc
                     file's 2 Jan and the yearly list's 1 Feb (month-first) for
                     MCX's 2026 split both landed on 2 Jan and both confirmed,
                     so the split was applied twice (audit, 2026-10-03)
      no price       no session for the stock around the ex-date
      small, applied a bonus or split too small for the price to confirm
                     (factor >= SMALL_FACTOR), applied once on NSE's word
      rights         a rights issue priced under the market (rights_factor)
      no terms       a rights issue whose issue price the list does not give
      not in the money  a rights issue at or above the last close
      large dividend a payout of LARGE_DIVIDEND of the last close or more
    """
    close = close.copy()
    close.index = pd.DatetimeIndex(close.index).astype("datetime64[ns]")
    factors = pd.DataFrame(1.0, index=close.index, columns=close.columns)
    rows = []
    done: set[tuple] = set()
    small: list[tuple] = []
    for r in _parsed(actions).itertuples(index=False):
        out = {"symbol": r.symbol, "date": r.date, "kind": r.kind,
               "bc_factor": r.bc_factor, "session": pd.NaT, "move": np.nan}
        until, taken = pd.NaT, np.nan                  # a demerger's last session locked at its limit; all it took out
        if r.symbol not in close.columns:
            rows.append({**out, "verdict": "no price"})
            continue
        s = close[r.symbol]
        day, move = _move_at(s, r.date)
        if day is None:
            rows.append({**out, "verdict": "no price"})
            continue
        verdict, factor = "no move", np.nan
        if np.isnan(r.bc_factor):                      # demerger, or a scheme
            cap = SCHEME_CAP if r.kind == "scheme" else DEMERGER_CAP
            if DEMERGER_FLOOR < move < cap:
                verdict, factor = "demerger", move
        elif _confirms(move, r.bc_factor):
            verdict, factor = "applied", r.bc_factor
        else:
            alt = _swapped(r.date)
            if alt is not None:
                alt_day, alt_move = _move_at(s, alt)
                if alt_day is not None and _confirms(alt_move, r.bc_factor):
                    verdict, factor, day, move = "date swapped", r.bc_factor, alt_day, alt_move
        key = (r.symbol, day, r.kind, round(float(factor), 6) if verdict != "demerger" else "d")
        if verdict != "no move" and key in done:
            verdict = "duplicate"
        elif verdict != "no move":
            done.add(key)
            factors.at[day, r.symbol] *= factor
            for when, lock in locked_moves(s, day) if verdict == "demerger" else ():
                factors.at[when, r.symbol] *= lock
                until, taken = when, lock * (factor if np.isnan(taken) else taken)
        elif SMALL_FACTOR <= r.bc_factor < 1:
            small.append((len(rows), r, day, move))
        rows.append({**out, "session": day, "move": move, "verdict": verdict, "until": until, "taken": taken})
    # A small bonus moves the price less than an ordinary day can (KTKBANK 1:10
    # on 17 Mar 2020, KARURVYSYA 1:10 in 2018, GOLDIAM 1:3 in 2026: the Screener
    # audit, 3 Oct 2026), so the price cannot confirm it. NSE listed it; apply
    # it unless the same action is already applied within SMALL_DAYS (the Bc
    # file and the yearly list can date one action differently), on its own
    # date or on the date with day and month exchanged (a month-first Bc row
    # lands up to 11 months away; S264 C02-012).
    for i, r, day, _move in small:
        f = round(float(r.bc_factor), 6)
        alt = _swapped(r.date)
        alt_day = _move_at(close[r.symbol], alt)[0] if alt is not None else None
        near = [d for d in (day, alt_day) if d is not None]
        if any(k[0] == r.symbol and k[2] == r.kind and k[3] == f
               and any(abs((k[1] - d).days) <= SMALL_DAYS for d in near) for k in done):
            rows[i]["verdict"] = "duplicate"
            continue
        done.add((r.symbol, day, r.kind, f))
        factors.at[day, r.symbol] *= r.bc_factor
        rows[i]["verdict"] = "small, applied"
    for r in _rights(actions).itertuples(index=False):
        out = {"symbol": r.symbol, "date": r.date, "kind": "rights", "bc_factor": np.nan,
               "session": pd.NaT, "move": np.nan}
        if r.symbol not in close.columns:
            rows.append({**out, "verdict": "no price"})
            continue
        s = close[r.symbol]
        day, move = _move_at(s, r.date)
        if day is None:
            rows.append({**out, "verdict": "no price"})
            continue
        before = float(s[s.index < r.date].dropna().iloc[-1])
        factor = rights_factor(before, r.issue_price, r.ratio_new, r.ratio_held)
        verdict = "no terms" if np.isnan(r.issue_price) else "not in the money"
        if np.isfinite(factor) and factor < 1 - STEP_TOL and (factor > RIGHTS_FLOOR or _confirms(move, factor)):
            verdict = "rights"
            factors.at[day, r.symbol] *= factor
        rows.append({**out, "bc_factor": factor, "session": day, "move": move, "verdict": verdict})
    # One payout once a session. The two lists can date one dividend on two days
    # that open on the same session (a holiday, then the next session); each
    # would pass the move check, and the factor was applied twice (S264 C02-012).
    # The larger reading is applied, the other is a duplicate.
    paid: dict[tuple, tuple[int, float, float]] = {}
    for r in _dividends(actions).itertuples(index=False):
        if r.symbol not in close.columns:
            continue
        s = close[r.symbol]
        day, move = _move_at(s, r.date)
        if day is None:
            continue
        before = float(s[s.index < r.date].dropna().iloc[-1])
        y = r.amount / before
        if y < LARGE_DIVIDEND:
            continue
        out = {"symbol": r.symbol, "date": r.date, "kind": "dividend", "session": day, "move": move}
        # A split, bonus or split-off of the same session is out already: what is left of the fall is the payout's (S402; no payout
        # of this size has shared its day since 2008).
        own = move / factors.at[day, r.symbol]
        # The price must have fallen by at least half the payout: a text that
        # reads as a large amount the market never paid out is not applied.
        if y < 1 and own < 1 - y / 2:
            # The holder's return on the ex-date is (close + dividend) / last
            # close, so the factor is close / (close + dividend) = move / (move + y).
            # (P - D) / P, used until 11 Nov 2026, booked a fall the holder did
            # not have whenever the price did not drop by exactly the payout:
            # PFIZER 5 Dec 2013, -5.03% instead of -3.97% (the US port's audit
            # found the same in Yahoo's factor, docs/DATA_CORRECTNESS.md).
            factor = own / (own + y)
            rows.append({**out, "bc_factor": factor, "verdict": "large dividend"})
            first = paid.get((r.symbol, day))
            if first is None or r.amount > first[1]:
                if first is not None:
                    rows[first[0]]["verdict"] = "duplicate"
                paid[(r.symbol, day)] = (len(rows) - 1, r.amount, factor)
            else:
                rows[-1]["verdict"] = "duplicate"
        else:
            rows.append({**out, "bc_factor": 1 - y, "verdict": "no move"})
    # One payout under two dates (S342): NSE's daily file repeats some with day and month exchanged (FMGOETZE Rs 94: 9 Apr
    # for 4 Sep 2026; JAGRAN, PTC) or some days late (GRAPHITE 2019). The date with the larger fall is the payout's.
    for (sym, day), (i, amount, _factor) in sorted(paid.items(), key=lambda x: -rows[x[1][0]]["move"]):
        if any(s == sym and d != day and a == amount and rows[j]["verdict"] == "large dividend"
               and (abs((d - day).days) <= REPEAT_DAYS or _swapped(rows[i]["date"]) == rows[j]["date"])
               for (s, d), (j, a, _f) in paid.items()):
            rows[i]["verdict"] = "duplicate"
    for (sym, day), (i, _amount, factor) in paid.items():
        if rows[i]["verdict"] == "large dividend":
            factors.at[day, sym] *= factor
    cols = ["symbol", "date", "kind", "bc_factor", "session", "move", "verdict", "until", "taken"]
    return factors, pd.DataFrame(rows, columns=cols)


# The verdicts of action_factors that applied an action's own ratio.
RATIO_VERDICTS = ("applied", "date swapped", "small, applied")


def share_factors(factors: pd.DataFrame, verdicts: pd.DataFrame) -> pd.DataFrame:
    """The part of `factors` that multiplied the shares: splits, bonuses and consolidations (S338).

    Read from each action's verdict, not from the factor's size: a demerger, a rights issue and a large dividend move the
    price and leave the count of old shares alone, so volume is divided by this and never by `factors`. A bonus and
    a dividend of one ex-date are two verdicts; a split filed with a scheme keeps the split's ratio.
    """
    out = pd.DataFrame(1.0, index=factors.index, columns=factors.columns)
    if verdicts.empty:
        return out
    v = verdicts[verdicts["verdict"].isin(RATIO_VERDICTS) & verdicts["bc_factor"].notna()
                 & verdicts["kind"].astype(str).str.contains("|".join(ACTION_KINDS))]
    for r in v.itertuples(index=False):
        out.at[r.session, r.symbol] *= float(r.bc_factor)
    return out


# Large dividends (owner, 2026-10-03: option 1). Ordinary dividends stay
# unadjusted, like Screener and the live system, so History and Live stay on
# one basis; a payout of LARGE_DIVIDEND of the last close or more is a return
# of capital the holder kept, not a fall: PFIZER's Rs 360 on 5 Dec 2013 (21%),
# WYETH's Rs 145 the same day, PATNI 2010, IDFC 2023 (23 events, 2008-2026).
# Factor C / (C + D) on the ex-date, C its close (since 11 Nov 2026; was (P - D) / P).
LARGE_DIVIDEND = 0.10
REPEAT_DAYS = 10              # the same amount again this soon is one payout listed twice
PREFERENCE_FACE = 10.0        # rupees: every bonus preference share NSE has listed with a ratio has this face value but ZEEL's Re 1


def _preference_bonus(actions: pd.DataFrame) -> pd.DataFrame:
    """One row per (symbol, ex-date) bonus of preference shares: its face value for each share held.

    A payout in paper: SIYSIL gave 4 + 3 preference shares of Rs 10 for each share on 21 Aug 2026, Rs 70 on a price of 647.55
    (S331). NSE lists the two series as two rows, and each again in its daily file: a ratio counts once. Most are
    far under LARGE_DIVIDEND (TVSMOTOR 2025 Rs 40 on 3,295) and change nothing.
    """
    a = actions[(actions["kind"] == "bonus_preference") & actions["ex_date"].notna() & (actions["symbol"] != "ZEEL")].copy()
    ratio = a["purpose"].fillna("").str.upper().str.extract(r"(?:NCRPS|RPS|NCPS|PREF[A-Z ]*)\D*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)")
    a["amount"] = pd.to_numeric(ratio[0]) / pd.to_numeric(ratio[1]) * PREFERENCE_FACE
    a["date"] = pd.to_datetime(a["ex_date"]).dt.normalize().astype("datetime64[ns]")
    a = a[a["amount"] > 0].drop_duplicates(["symbol", "date", "amount"])
    return a.groupby(["symbol", "date"], as_index=False)["amount"].sum()


def _dividends(actions: pd.DataFrame) -> pd.DataFrame:
    """One row per (symbol, ex-date) dividend: every amount its text names, added.

    "Final Rs 6.50 And Special Rs 60" is 66.50. A rights text quoting a
    premium ("Rht1:5@Prem-Rs100/Div-Rs2") is not a payout. The Bc file and the
    yearly list both carry most dividends: the larger reading is kept once.
    """
    from src.loaders.nse_bundle import dividend_amount

    cols = ["symbol", "date", "amount"]
    if "kind" not in actions or "purpose" not in actions or actions.empty:
        return pd.DataFrame(columns=cols)
    text = actions["purpose"].fillna("").str.upper()
    a = actions[(actions["kind"] == "dividend") & actions["ex_date"].notna()
                & ~text.str.contains(r"RI?GH?TS?\b|\bRHT")].copy()
    paper = _preference_bonus(actions)
    if a.empty and paper.empty:
        return pd.DataFrame(columns=cols)
    a["date"] = pd.to_datetime(a["ex_date"]).dt.normalize().astype("datetime64[ns]")
    a["amount"] = [dividend_amount(t) for t in a["purpose"].fillna("")]
    a = pd.concat([a[["symbol", "date", "amount"]], paper], ignore_index=True)
    a = a[a["amount"] > 0]
    return (a.groupby(["symbol", "date"], as_index=False)["amount"].max())[cols]


# Rights issues (owner, 2026-10-03: rights of index stocks may be corrected).
# Yahoo, source B, Screener and NSE's MarketLens adjust them; without it the
# ex-date's fall reads as a loss the holder did not have (M&MFIN 1:1 at Rs 50
# on 22 Jul 2020: -33% in one session; CENTRALBK 2011, NDTV 2025, NCC 2014 --
# the Screener audit found 74 such steps). The standard factor: the
# theoretical ex-rights price over the last close before the ex-date,
#     (held x P + new x S) / ((held + new) x P),   S = face value + premium.
# Only an issue priced under the market moves the price; a factor below
# RIGHTS_FLOOR is a misread unless the ex-date's fall confirms it (F98: TIL 28:10 at par,
# 26 Mar 2024, x0.276, and SADHNANIQ 8:1 at par, 18 Feb 2026, x0.270, fell to x0.28 and x0.30).
RIGHTS_FLOOR = 0.3


def rights_factor(close_before: float, issue_price: float, new: float, held: float) -> float:
    """Price factor of a rights issue of `new` shares per `held` at `issue_price`."""
    if not (close_before > 0 and new > 0 and held > 0 and issue_price >= 0) or issue_price >= close_before:
        return np.nan
    return (held * close_before + new * issue_price) / ((held + new) * close_before)


def _rights(actions: pd.DataFrame) -> pd.DataFrame:
    """One row per (symbol, ex-date) rights issue: ratio and issue price.

    The purpose text gives the ratio and the premium; the face value comes
    from NSE's yearly list (face_value), from the same row or, when a daily
    Bc row lacks it, from the symbol's nearest row that has one.
    """
    from src.loaders.nse_bundle import classify_purpose

    cols = ["symbol", "date", "ratio_new", "ratio_held", "issue_price"]
    if "kind" not in actions or "purpose" not in actions or actions.empty:
        return pd.DataFrame(columns=cols)
    a = actions[(actions["kind"] == "rights") & actions["ex_date"].notna()].copy()
    if a.empty:
        return pd.DataFrame(columns=cols)
    if "date" in a:
        a["_pub"] = a["date"]                     # the day the Bc file listed it
    a["date"] = pd.to_datetime(a["ex_date"]).dt.normalize().astype("datetime64[ns]")
    parsed = pd.DataFrame([classify_purpose(p) for p in a["purpose"].fillna("")], index=a.index)
    a["ratio_new"], a["ratio_held"], a["premium"] = parsed["ratio_new"], parsed["ratio_held"], parsed["amount"]
    fv = pd.to_numeric(actions.get("face_value"), errors="coerce") if "face_value" in actions else None
    if fv is not None and fv.notna().any():
        known = actions.assign(_fv=fv, _d=pd.to_datetime(actions["ex_date"], errors="coerce"))
        known = known[known["_fv"] > 0]
        a["face_value"] = fv.reindex(a.index)
        for i in a.index[a["face_value"].isna()]:
            k = known[known["symbol"] == a.at[i, "symbol"]]
            if len(k):
                a.at[i, "face_value"] = k.loc[(k["_d"] - a.at[i, "date"]).abs().idxmin(), "_fv"]
        a["face_value"] = _settled_face_value(a, known, actions)
    else:
        a["face_value"] = np.nan
    a["issue_price"] = a["face_value"] + a["premium"]
    a = a[a["ratio_new"].notna() & a["ratio_held"].notna()]
    return _one_row_per_issue(a)[cols].reset_index(drop=True)


def _one_row_per_issue(a: pd.DataFrame) -> pd.DataFrame:
    """One rights issue once, though the Bc file and the yearly list both carry it.

    On one ex-date, the row with terms is kept. The two lists can also date one
    issue differently: AJOONI's Rights 1:1 at a Rs 3 premium stood on 2 May 2024
    (the Bc file of 29 Apr) and on 7 May (the yearly list), and its factor was
    applied on both (S264 C02-012). Rows of one symbol with the same ratio and
    issue price within SMALL_DAYS are one issue: the yearly list's date wins, as
    in nse_bundle.drop_swapped_twins, else the newest Bc file's.
    """
    a = a.assign(_terms=a["issue_price"].notna(),
                 _list=(a["source"] == "list") if "source" in a else False,
                 _pub=pd.to_datetime(a["_pub"], errors="coerce") if "_pub" in a else pd.NaT)
    a = a.sort_values(["_terms", "_list", "_pub", "issue_price"], ascending=[False, False, False, True],
                      na_position="last", kind="stable").drop_duplicates(["symbol", "date"])
    kept: list = []
    for i, r in zip(a.index, a.itertuples(index=False)):
        if any(k.symbol == r.symbol and k.ratio_new == r.ratio_new and k.ratio_held == r.ratio_held
               and (k.issue_price == r.issue_price or (np.isnan(k.issue_price) and np.isnan(r.issue_price)))
               and abs((k.date - r.date).days) <= SMALL_DAYS for _j, k in kept):
            continue
        kept.append((i, r))
    return a.loc[[i for i, _r in kept]].sort_values(["symbol", "date"])


def _settled_face_value(rights: pd.DataFrame, known: pd.DataFrame,
                        actions: pd.DataFrame) -> pd.Series:
    """Each rights row's face value, checked against the stock's own history.

    A face value changes only through a split or a consolidation. When a
    rights row states one that differs from the stock's latest earlier row,
    and no split or consolidation lies between them, the earlier value
    stands: NSE's list gave INFIBEAM's Rights 67:267 of 26 Jun 2025 a face
    value of Rs 10 although every row since the 2017 split says Re 1, which
    priced the issue at Rs 19 instead of Rs 10 (TODO S108).
    """
    fv = rights["face_value"].copy()
    earlier = known[known["kind"] != "rights"] if "kind" in known else known
    changes = actions[actions.get("kind", pd.Series(index=actions.index, dtype=object))
                      .isin(["split", "consolidation"])]
    change_days = pd.to_datetime(changes["ex_date"], errors="coerce")
    for i in rights.index:
        sym, day, stated = rights.at[i, "symbol"], rights.at[i, "date"], fv.at[i]
        prior = earlier[(earlier["symbol"] == sym) & (earlier["_d"] < day)]
        if not (stated > 0) or prior.empty:
            continue
        last = prior.loc[prior["_d"].idxmax()]
        moved = ((changes["symbol"] == sym) & (change_days > last["_d"]) & (change_days <= day)).any()
        if not moved and last["_fv"] != stated:
            fv.at[i] = last["_fv"]
    return fv


def unexplained_jumps(close: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Session moves beyond 1.8x either way that no applied action explains."""
    move = close / close.ffill().shift(1)
    big = (np.log(move.where(move > 0)).abs() > JUMP) & (factors.reindex_like(close) == 1.0)
    s = move.where(big).stack().dropna()
    return (s.rename("move").reset_index()
             .rename(columns={"level_0": "date", "level_1": "symbol"})
             [["symbol", "date", "move"]].sort_values("date", ascending=False))


def factor_after(factors: pd.DataFrame) -> pd.DataFrame:
    """For each day, the product of the factors dated after it."""
    f = factors.fillna(1.0)
    return f.iloc[::-1].cumprod().iloc[::-1].shift(-1).fillna(1.0)


def adjust(frame: pd.DataFrame, factors: pd.DataFrame) -> pd.DataFrame:
    """Every price multiplied by the product of the factors dated after it."""
    return frame * factor_after(factors.reindex_like(frame))


def adjusted_frames(prices: pd.DataFrame, actions: pd.DataFrame
                    ) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    """({close, high, low, volume, value} adjusted, the factors, each action's verdict)."""
    w = wide(prices)
    f, verdicts = action_factors(w["close"], actions)
    f.index = w["close"].index
    out = {k: adjust(w[k], f) for k in ("close", "high", "low")}
    # Volume moves the other way: a 1:5 split quintuples the share count.
    out["volume"] = w["volume"] / factor_after(f.reindex_like(w["volume"]))
    out["value"] = w["value"]
    return out, f, verdicts


def events(factors: pd.DataFrame) -> pd.DataFrame:
    """One row per (symbol, date) where NSE adjusted the previous close."""
    s = factors.stack()
    s = s[(s - 1).abs() > STEP_TOL]
    return (s.rename("factor").reset_index()
             .rename(columns={"level_0": "date", "level_1": "symbol"})
             [["symbol", "date", "factor"]])


def as_price_frames(adjusted: dict[str, pd.DataFrame], symbols: list[str] | None = None,
                    intraday: bool = False) -> PriceFrames:
    """The engine's input, like price_source.from_screener's.

    intraday=False ranks on closes exactly as the Screener ranking does, so
    a comparison measures the prices, not the high/low basis.
    """
    from src.loaders.price_source import PriceFrames

    cols = [s for s in (symbols or adjusted["close"].columns) if s in adjusted["close"].columns]
    close = adjusted["close"][cols]
    return PriceFrames(
        adj_close=close, close=close,
        high=adjusted["high"][cols] if intraday else None,
        low=adjusted["low"][cols] if intraday else None,
        volume=adjusted["volume"][cols], source="nse", intraday=intraday,
        notes=["NSE closes, adjusted with the Bc file's splits and bonuses, price-confirmed"],
    )


def level_drift(nse_close: pd.DataFrame, other_close: pd.DataFrame,
                sessions: int = 400) -> pd.DataFrame:
    """Per stock, how far the NSE/other price ratio wanders over the window.

    Two correctly adjusted series differ by a constant at most (none, for
    Screener); a drift means one side adjusted an action the other did not.
    """
    common = [c for c in nse_close.columns if c in other_close.columns]
    a = nse_close[common].tail(sessions)
    b = other_close.reindex(index=a.index, columns=common)
    ratio = a / b
    med = ratio.median()
    dev = (ratio / med - 1).abs()
    # A stock the two sources share no day for (a new listing whose first
    # Screener close is after NSE's last, 2026-10-14) has nothing to measure:
    # it gets no row, so no caller treats it as checked. idxmax raises on an
    # all-NA column in pandas 3, which took the whole app down that night.
    measured = dev.columns[dev.notna().any()]
    out = pd.DataFrame({
        "median_ratio": med,
        "max_drift": dev.max(),
        "worst_date": dev[measured].idxmax().reindex(dev.columns),
        "days": ratio.notna().sum(),
    })
    return out.dropna(subset=["max_drift"]).sort_values("max_drift", ascending=False)


def compare_rankings(a: pd.DataFrame, b: pd.DataFrame, top: tuple[int, ...] = (20, 50)) -> dict:
    """Two ranking tables (Symbol, Rank) side by side."""
    m = a[["Symbol", "Rank"]].merge(b[["Symbol", "Rank"]], on="Symbol", how="outer",
                                    suffixes=("_a", "_b"))
    both = m.dropna()
    out = {
        "a_rows": int(a["Rank"].notna().sum()), "b_rows": int(b["Rank"].notna().sum()),
        "common": len(both),
        # Spearman as the Pearson correlation of ranks: pandas' own
        # method="spearman" needs scipy, which the app does not install.
        "spearman": (float(both["Rank_a"].rank().corr(both["Rank_b"].rank()))
                     if len(both) > 2 else float("nan")),
        "only_a": sorted(m.loc[m["Rank_b"].isna(), "Symbol"]),
        "only_b": sorted(m.loc[m["Rank_a"].isna(), "Symbol"]),
    }
    for n in top:
        ta = set(a.nsmallest(n, "Rank")["Symbol"])
        tb = set(b.nsmallest(n, "Rank")["Symbol"])
        out[f"top{n}_overlap"] = len(ta & tb)
        out[f"top{n}_only_a"] = sorted(ta - tb)
        out[f"top{n}_only_b"] = sorted(tb - ta)
    both = both.assign(shift=(both["Rank_a"] - both["Rank_b"]).abs())
    out["largest_moves"] = both.sort_values("shift", ascending=False).head(15)
    return out
