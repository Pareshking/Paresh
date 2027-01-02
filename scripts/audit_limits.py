"""Limits that fail a job when an audit's findings get worse than the known baseline (S47).

    python scripts/audit_limits.py long --audit audit --report data_cache/nse_long/nse_long_report.json

The audits write what they find to small JSON summaries; until 13 Oct 2026 no
job read them, so a regression (a new fake move, a new level step where ours is
the odd one, a session lost from R2) published green. Each limit below is the
count, or share, the latest run of that audit reported, with the run it comes
from: today's state passes, a worse one fails. A finding that is fixed or
explained lowers the baseline: tighten the constant in the same change.

Counts are maxima (a missing entry in a count table is 0). Shares are minima,
less SHARE_TOLERANCE: a share drifts by about a tenth of a point a week
without anything being wrong (Yahoo 0.8946 on 7 Oct, 0.8938 on 10 Oct).
A value that is not a finite number (NaN: nothing was compared) breaks its
limit, and every reference must show it was compared (LONG_COMPARED), so a
count of 0 breaks against it means none, not "not looked at" (S264 C10-012).

`nse_history_audit.py --fail-on-limits` checks HISTORY_LIMITS against its own
summary; `nse_long_prices.yml` runs this script after its audits.
"""

from __future__ import annotations

import argparse
import json
import math
import numbers
import sys
from dataclasses import dataclass
from pathlib import Path

# A share may fall this far below its baseline before the job fails.
SHARE_TOLERANCE = 0.005


@dataclass(frozen=True)
class Limit:
    file: str            # the summary the value is read from
    path: tuple          # keys into it
    bound: float | frozenset   # the limit; for "names", the names allowed
    kind: str = "max"    # "max": a count no higher than bound; "min": a share no lower;
                         # "names": every entry ("OLD->NEW: why") named in bound (S247 (b))


def _share(baseline: float) -> float:
    return round(baseline - SHARE_TOLERANCE, 4)


# --- The NSE history audit (scripts/nse_history_audit.py, R2's raw history) ---
# Baseline: run 41762106737 (4 Nov 2026, the first scheduled run, 2008-01-01 to
# 2026-11-03), read from its log (S47, tightened 15 Nov 2026). The 2 Oct run
# (37047812302) gave 87 / 584 / 1,401 / 142; #348 (one action counted twice),
# the weekend sessions of 3 Oct and #350's wordings brought them down. The
# missing-weekday limit stays at 35: the log gives the unsettled total (35,
# all 2008 holidays among the first 15 listed), not the settled count.
HISTORY_MISSING_WEEKDAYS = 35       # weekdays neither held nor a known closed day (2008 holidays)
HISTORY_GAP_DAYS = 73               # sessions whose previous close says one is missing before them
# 82 -> 84 (S253, 1 Dec 2026): reading NSE's INTDIV adds two large dividends the price does not
# confirm, so they stay unapplied: SETCO Rs 13 on 6 Feb 2026 (79% of the close, the price fell 5%)
# and PTC Rs 23 dated 8 Oct 2026 (NSE's yearly list has it on 10 Aug, applied there).
HISTORY_ACTIONS_NO_MOVE = 84        # actions the price does not confirm
HISTORY_UNEXPLAINED_JUMPS = 922     # one-day moves beyond 1.8x no action explains
HISTORY_RENAMES_REFUSED = 56        # automatic renames the continuity check refused
# Not in the 2 Oct summary: the 73 holiday copies the mirror filed (docs/PRICE_PIPELINE.md,
# "Which days are sessions"), also 73 in run 38043565842's raw audit and in the 4 Nov run.
HISTORY_COPIED_SESSIONS = 73

HISTORY_LIMITS = (
    # Weekdays of the last week are left out: a holiday becomes a known closed
    # day only a week later (nse_collect.CLOSED_AFTER_DAYS).
    Limit("summary.json", ("missing_weekdays_settled",), HISTORY_MISSING_WEEKDAYS),
    Limit("summary.json", ("gap_days",), HISTORY_GAP_DAYS),
    Limit("summary.json", ("actions", "no move"), HISTORY_ACTIONS_NO_MOVE),
    Limit("summary.json", ("unexplained_jumps",), HISTORY_UNEXPLAINED_JUMPS),
    Limit("summary.json", ("renames_refused",), HISTORY_RENAMES_REFUSED),
    Limit("summary.json", ("copied_sessions",), HISTORY_COPIED_SESSIONS),
)

# --- The long price file's audits (nse_long_prices.yml) ---
# Baseline: the scheduled build of 10 Oct 2026, run 38043565842 (sessions to
# 9 Oct); the same counts as the 7 Oct build, run 37670495104.

# audit_long_prices.py, summary.json: big moves (beyond 21%) the references call fake or
# split evenly on, and level breaks where ours is the side that moved, per reference.
LONG_FAKE_DOWN = 1
LONG_FAKE_UP = 2
LONG_DISPUTED_DOWN = 2
LONG_DISPUTED_UP = 1
# S426, 2 Jan 2027 (F109; docs/archive/S426_AUDIT_LIMITS_2027-01-02.md): the build that took in the 74 corrections of notes.json
# and the demergers no source had priced (run 53238451336) passed nine of the limits here. Each new break, by name and day, is one
# of those corrections, each with its own document; the references leave the same events in their closes, so they now stand further
# from ours. Of the fall in the share of days within 2%, 0.967 of eod2's 0.97 points, 0.988 of source B's 0.99 and all of
# Yahoo's 0.33 come from the corrected shares. The two new large moves: RELMEDIA 31 Jul 2009, KWALITY 15 Jun 2010 (TejHQ has it).
# TejHQ 211 -> 216 (1 Dec 2026, runs 46562672541, 46564245514, 46571447841): five new breaks, all in stocks the file took on
# with the Nifty 1000 on 23 Nov (MANGLMCEM 2011-07-28 and 2013-07-18, MPSLTD 2012-11-22 and
# 2019-11-06, XPROINDIA 2012-06-28). 215 was set on ONGC 2022-11-21 being gone; it is not: its step
# is 0.95238, on the 5% line, so it flips between builds. NSE's action record: INTDIV Rs 6.75, ex
# 21 Nov 2022, a dividend TejHQ adjusts and this file does not (S247 (a) lists such breaks by name). Three are NSE's large
# dividends (MPSLTD Rs 50, XPROINDIA Rs 2.50, MANGLMCEM Rs 6: large_dividends.csv), which TejHQ
# adjusts and this file does not; SS agrees with ours on all three stocks on every day it has.
# Source B 446 -> 149, Yahoo 421 -> 176 (3 Dec 2026, S264 C10-013): a break is now counted once per event, not on every
# day within 10 common days of it, so the same build counts fewer. Measured on the long file published 2 Dec
# (12:36Z) against the release's references (2 Oct snapshots): Source B 445 -> 149, Yahoo 420 -> 176; the other four
# and every level share unchanged. Left at 446 and 421, about 300 new breaks would have passed unseen.
LONG_BREAKS_OURS = {"eod2": 7, "marketlens": 16, "source_b": 152, "yahoo": 175, "ss": 0}
# TejHQ takes dividends out of its closes and this file does not, so a count of all its breaks rose with every company that
# paid one (211 -> 216 above), and ONGC's, on the 5% line, came and went. S247 (a), (d), 1 Jan 2027: 195 of the 216 are a
# dividend on NSE's own list, by name in summary.json's breaks_by_dividend (MANGLMCEM 18 Jul 2013 Rs 6 and MPSLTD 22 Nov
# 2012 Rs 5 among them, until then unchecked). The limit is on the 21 that none explains; measured on the file of 24 Dec 2026.
# 21 -> 27 (S426, 2 Jan 2027): ASIANHOTNR, GUJNRECOKE, SFCL, VIYASH, WELCORP and ZEEMEDIA, each on the day of its correction.
LONG_BREAKS_TEJHQ_UNEXPLAINED = 27
# Share of common days within 2% of each reference (TejHQ and MarketLens adjust
# differently by design: their shares are not limits).
# SS 0.9806 -> 0.9813 (S247, 1 Jan 2027): the reference is SS's own store, renewed every Friday, in place of the copy of 1 Oct
# 2026, against which each new split, demerger or large dividend cost up to 0.1 points at once (0.9806 on 7 Oct, 0.9792 on the
# file of 31 Dec, nothing wrong in it). Measured on that file, store to 24 Dec, last 1,000 sessions: 1,306 stocks, 0.9813, no
# break on our side; every other count as with the copy. On the days both hold, the store is nearer for 12 stocks, further for none.
# Yahoo 0.8938 -> 0.8882, eod2 0.8774 -> 0.8659, source B 0.9162 -> 0.9038 (S426, 2 Jan 2027, above).
LONG_WITHIN_2PCT = {"yahoo": 0.8882, "eod2": 0.8659, "source_b": 0.9038, "ss": 0.9813}
# S264 C10-012 (2 Dec 2026): each reference must show it was compared, or its break count of 0
# and its share proved nothing (a reference sharing no stock wrote a NaN share; one left out of
# the run wrote no breaks). Stocks with 60+ common days and those days, per reference, in run
# 46574959032 (1 Dec 2026, the last audited build); a run below COMPARED_FLOOR of either fails.
LONG_COMPARED = {"yahoo": (1198, 3_767_393), "eod2": (1205, 3_778_262), "source_b": (1088, 3_294_080),
                 "ss": (1306, 1_163_949), "marketlens": (1414, 4_346_714), "tejhq": (1465, 3_943_951)}
COMPARED_FLOOR = 0.9

# audit_against_screener.py, screener_summary.json.
SCREENER_WITHIN_2PCT = 0.9781
# 265 -> 240 (S426, 2 Jan 2027): 260 on the file of 24 Dec; the corrections took twenty of our lone steps away.
SCREENER_STEPS_OURS = 240           # lasting level steps where ours is the side that moved

# audit_against_screener.py on the LIVE Screener store, screener_live_summary.json (S310, audit U05b-02, F28). The copy
# above ends 2 Oct 2026, so after it nothing compared the long file with Screener but the nightly step check, which
# sees only 50%+ moves: CUB's 1:3 bonus of 7 Dec 2026 left unapplied (a x0.75 step) passed both. Since 2026-01-01, the
# store's daily part. A lasting step of 5%+ where OURS moved (an action our build missed, or a wrong notes.json factor)
# fails the Saturday build unless it is named here with its reason. One where Screener moved is, so far, a payout or a
# scheme the long file takes out and Screener keeps (owner, 3 Oct 2026: dividends of 10%+ come out of the long file),
# so it is printed as a warning (LONG_WARNINGS) and listed in the summary, not a failure: a hand edit for every new
# one would hold the file each time. Named here, an explained step stays quiet. Measured on the files published
# 22 Dec 2026: 1,220 stocks, 289,631 intervals, 100.0% within 2%, and these four steps, all Screener's side, none of
# ours. Each is on NSE's yearly action list (the 19 Dec Saturday audit's large_dividends.csv, whose ex-day move of
# NSE's raw close equals Screener's to 4 decimals) or its daily file:
SCREENER_LIVE_STEPS = frozenset({
    # Rs 10 (Rs 7 interim, Rs 3 special), 12.8% of 78.20; NSE's raw close x0.8541 that day, Screener's x0.8541.
    # The long file takes out a dividend of 10%+ (owner, 3 Oct 2026); Screener keeps it.
    "JAGRAN 2026-06-05",
    # Rs 23 interim, 11.3% of 203.30; NSE's raw close and Screener's x0.8755, the long file's x0.9886.
    "PTC 2026-08-10",
    # Rs 94 (Rs 7.50 interim, Rs 86.50 special), 15.3% of 613.70; Screener x0.8171, the long file x0.9703 (S213).
    "FMGOETZE 2026-09-04",
    # A demerger, ex and record date 6 Oct 2026 (NSE's daily action file, "DEMERGER"): the long file prices it from
    # NSE's list (x1.0 that day), Screener's series moves x1.0867.
    "VERANDA 2026-10-06",
    # Preference shares of Rs 70 for a share, a payout of 10%+ (F80; notes.json since S426): the long file x1.0445, Screener x0.9364.
    "SIYSIL 2026-08-21",
    # Locked at the lower limit for two days after its demerger of 22 Jul 2026; those days are part of its fall (owner, 26 Dec 2026;
    # F93: holders had +0.7% once the new share traded). The long file x1.0, Screener x0.9501.
    "TRIVENI 2026-07-23",
})
# Stocks and intervals compared in that run: under COMPARED_FLOOR of either, the run compared too little to say.
SCREENER_LIVE_COMPARED = (1220, 289_631)

# audit_raw_bars.py, raw_summary.json: NSE's own rows.
RAW_CLOSE_BELOW_LOW = 137           # all in series T0 (docs/PRICE_PIPELINE.md)
RAW_CLOSE_ABOVE_HIGH = 103
RAW_AVG_OUTSIDE_RANGE = 1372        # rounding on tiny volumes
RAW_ISIN_CHANGED = 0                # a symbol change whose ISIN changed: a different company
# S264 C10-015 (2 Dec 2026): symbol changes up to June 2021 that isin_history.csv (2011 - 2021) cannot
# judge, so RAW_ISIN_CHANGED cannot see them: 137 before Jun 2011 and 3 dated 2019 for symbols gone before
# 2011. Fixed history, so a rise means a back-dated NSE entry or an old stock new to the file: check its ISINs
# by hand. Measured on the published long file (1 Dec, 1,533 stocks) and the reference files of 1 Dec
# (ddf0fd4); the old rule on the same inputs gives run 46574959032's 226 and 98 exactly.
RAW_NO_ISIN_HISTORY = 140
# S264 C10-015 (11 Dec 2026; owner: "No limit, report it"): symbol changes after June 2021 that no source judges are reported as "after the
# ISIN history, not judged" and held by no limit, as before: a limit would hold the Saturday file back for a
# rename BSE cannot confirm (a thin stock whose BSE and NSE closes differ by more than 2%), and for every rename
# on a night BSE's table is not downloaded (the build only warns then; the count goes 5 -> 13). What changed is
# the judging: audit_raw_bars.isin_lineage now takes BSE's ISIN on both sides of the change (BSE's file has ISINs
# from July 2024; the scrip found by the new symbol's ISIN, confirmed by NSE's closes within 2%), or today's ISIN
# of the symbol NSE's list leads to, and sets apart an old symbol with no NSE price (a listing's placeholder). On
# the long file of 10 Dec, the reference files of 10 Dec and the release's BSE table and raw pack (to 4 Dec):
# 19 -> 5 not judged, no ISIN changed (a changed ISIN still fails, RAW_ISIN_CHANGED). The 5 were renamed before
# BSE's file carried ISINs: GAMMNINFRA->AJRINFRA 2021 and GATI->ACLGATI 2023 (the new symbol gone),
# KPIGLOBAL->KPIGREEN 2022, JTLINFRA->JTLIND 2022, MFL->EPIGRAL 2023 (no ISIN before the change).
RAW_HOLIDAY_COPIES = 73             # sessions the build drops
# S310 (audit U05b-04, F28): a session the Nifty 50's history has and R2 does not ("a session NSE traded that R2
# lacks"), which the build cannot see (it checks only the sessions R2 lists), so the file published without it and
# showed a two-day move as one. 0 in the 19 Dec 2026 Saturday audit (raw_summary.json).
RAW_SESSIONS_R2_LACKS = 0

# verify_bse_fill.py, bse_fill_verify.json: days taken from BSE.
# 7 Dec 2026 (S276, owner: "We should and we must fill all those holes, Now"): bse_fill.MIN_GAP 5 -> 1 adds
# 1,272 cells, and a reference that repeats its own previous close while ours moved is no longer a check of
# the day (Yahoo carries NSE's last close forward on days NSE did not trade). On the published file and its
# refs the old fill reads 26 outliers and 0.9911 under that rule (was 42 and 0.9858; GRAUWEIL 17 of the 26); the new fill 71 and
# 0.9813. The 45 new: 44 checked by Yahoo alone, 2008-2014, none by source B (the 378 new cells source B covers
# all agree) and 1 by Screener (SMSPHARMA 4 Oct 2013, a 9-share BSE trade at 174.85 between NSE's 168.45
# and 165.05). Measured locally; confirm on the first manual build after the merge (TODO S276).
BSE_SHARE_WITHIN_2PCT = 0.9813      # of filled cells a reference covers
BSE_OUTLIER_CELLS = 71              # GRAUWEIL 17, eight others 9, the 45 above (docs/DATA_CORRECTNESS.md section 6)

# The build's report, nse_long_report.json.
REPORT_UNPRICED = 1                 # TRIVENIPT
# 16 -> 17 (1 Dec 2026): PONDYOXIDE->POCL (2,980 days between the series) and SABTN->AQYLON
# (+1,055% across the change), both first in the file with the Nifty 1000 and > Rs 2,000 Cr lists
# of 23-30 Nov; each a real break, left unjoined as the other 15 (21 Nov build: 15).
# (REPORT_RENAMES_NOT_JOINED, the count of 17, went 2 Dec 2026, S264 C10-011: the limit is the names below.)
# S247 (b), 1 Dec 2026: the renames left unjoined, by name, so a new one fails even when an old one
# drops out (a count let one replace another unseen). Each is a real break (S16, S25; POCL and AQYLON
# above). A new entry needs its evidence here.
RENAMES_NOT_JOINED = frozenset({
    "3IINFOTECH->3IINFOLTD", "ALOKTEXT->ALOKINDS", "BAJAJAUTO->BAJAJHLDNG", "CHEMPLAST->CHEMPLASTS",
    "DHFL->PIRAMALFIN", "DIAPOWER->DIACABS", "HEXAWARE->HEXT", "NTL->NEUEON", "SUJANATOW->NTL",
    "ORCHIDPHAR->ORCHPHARMA", "PILANIINV->PILANIINVS", "RNAVAL->SWANDEF", "PONDYOXIDE->POCL",
    "RUCHISOYA->PATANJALI", "SABTN->AQYLON", "SUNCLAYTON->TVSHLTD", "TUBEINVEST->CHOLAHLDNG",
})

LONG_LIMITS = (
    Limit("summary.json", ("big_moves", "down fake"), LONG_FAKE_DOWN),
    Limit("summary.json", ("big_moves", "up fake"), LONG_FAKE_UP),
    Limit("summary.json", ("big_moves", "down disputed"), LONG_DISPUTED_DOWN),
    Limit("summary.json", ("big_moves", "up disputed"), LONG_DISPUTED_UP),
    *(Limit("summary.json", ("breaks_by", ref, "ours"), n) for ref, n in LONG_BREAKS_OURS.items()),
    Limit("summary.json", ("breaks_unexplained", "tejhq"), LONG_BREAKS_TEJHQ_UNEXPLAINED),
    *(Limit("summary.json", (f"{ref}_levels", "days_within_2pct"), _share(s), "min")
      for ref, s in LONG_WITHIN_2PCT.items()),
    *(Limit("summary.json", (f"{ref}_levels", key), int(n * COMPARED_FLOOR), "min")
      for ref, ns in LONG_COMPARED.items() for key, n in zip(("stocks", "common_days"), ns)),
    Limit("screener_summary.json", ("intervals_within_2pct",), _share(SCREENER_WITHIN_2PCT), "min"),
    Limit("screener_summary.json", ("level_shifts_ours_moved",), SCREENER_STEPS_OURS),
    Limit("screener_live_summary.json", ("level_shift_names_ours_moved",), SCREENER_LIVE_STEPS, "names"),
    *(Limit("screener_live_summary.json", (key,), int(n * COMPARED_FLOOR), "min")
      for key, n in zip(("symbols_compared", "intervals"), SCREENER_LIVE_COMPARED)),
    Limit("raw_summary.json", ("bar_exceptions", "close below low"), RAW_CLOSE_BELOW_LOW),
    Limit("raw_summary.json", ("bar_exceptions", "close above high"), RAW_CLOSE_ABOVE_HIGH),
    Limit("raw_summary.json", ("bar_exceptions", "average price outside the range"), RAW_AVG_OUTSIDE_RANGE),
    Limit("raw_summary.json", ("symbol_changes", "ISIN changed"), RAW_ISIN_CHANGED),
    Limit("raw_summary.json", ("symbol_changes", "no ISIN history"), RAW_NO_ISIN_HISTORY),
    Limit("raw_summary.json", ("calendar", "dropped by the build (a holiday copy?)"), RAW_HOLIDAY_COPIES),
    Limit("raw_summary.json", ("calendar", "a session NSE traded that R2 lacks"), RAW_SESSIONS_R2_LACKS),
    Limit("bse_fill_verify.json", ("share_of_cells_with_a_reference",), _share(BSE_SHARE_WITHIN_2PCT), "min"),
    Limit("bse_fill_verify.json", ("outlier_cells",), BSE_OUTLIER_CELLS),
    Limit("nse_long_report.json", ("unpriced",), REPORT_UNPRICED),
    Limit("nse_long_report.json", ("renames_not_joined",), RENAMES_NOT_JOINED, "names"),
)


# Read as the limits are, but printed as warnings and never failing the job (S310): a Screener-side lasting step not
# named in SCREENER_LIVE_STEPS, which the summary lists.
LONG_WARNINGS = (
    Limit("screener_live_summary.json", ("level_shift_names_screener_moved",), SCREENER_LIVE_STEPS, "names"),
)


# SS's store is renewed every Friday and read on Saturday (S247). Older than this it has stopped, and would age as the copy did:
# a warning, since the long file is not at fault. The share limit above still holds it.
SS_DAYS_BEHIND = 21
LONG_STALE = (Limit("summary.json", ("ss_levels", "days_behind"), SS_DAYS_BEHIND),)


class Missing(KeyError):
    """A summary, or a section of one, the audit did not write: the audit itself failed."""


def _normalise(doc: dict) -> dict:
    """audit_long_prices' breaks come as a list of {ref, who, n}: index them by ref and side."""
    if isinstance(doc.get("breaks"), list) and "breaks_by" not in doc:
        by: dict = {}
        for b in doc["breaks"]:
            by.setdefault(b["ref"], {})[b["who"]] = b["n"]
        doc = {**doc, "breaks_by": by}
    return doc


def value(doc: dict, path: tuple, kind: str = "max"):
    """The value at `path`. A count missing from a count table that exists is 0
    (the audits write only the verdicts they found); anything else missing raises."""
    cur = doc
    for i, key in enumerate(path):
        if not isinstance(cur, dict):
            raise Missing("/".join(path))
        if key not in cur:
            if kind == "max" and i > 0:
                return 0                  # e.g. no "up fake" move, no break against a reference
            raise Missing("/".join(path))
        cur = cur[key]
    if kind == "names":
        return list(cur)
    if isinstance(cur, (list, tuple, set, dict)):
        return len(cur)
    return cur


def _finite(v) -> bool:
    return isinstance(v, numbers.Real) and not isinstance(v, bool) and math.isfinite(v)


def _bound(b) -> str:
    return str(b) if isinstance(b, int) else f"{b:g}"     # 3390653, not 3.39065e+06


def check(docs: dict[str, dict], limits) -> list[str]:
    """One line per limit broken (or summary missing); empty when every limit holds."""
    broken = []
    for lim in limits:
        name = f"{lim.file}: {' / '.join(lim.path)}"
        if lim.file not in docs:
            broken.append(f"{name}: no {lim.file} (the audit did not run to the end)")
            continue
        try:
            v = value(_normalise(docs[lim.file]), lim.path, lim.kind)
        except Missing:
            broken.append(f"{name}: not in the summary")
            continue
        if v is None:
            broken.append(f"{name}: no value")
        elif lim.kind != "names" and not _finite(v):
            # NaN < bound and NaN > bound are both False: a NaN would pass either kind.
            broken.append(f"{name}: {v} is not a number (nothing was compared)")
        elif lim.kind == "names":
            new = sorted({str(e).split(":")[0].strip() for e in v} - set(lim.bound))
            if new:
                broken.append(f"{name}: not on the named list: {', '.join(new)}")
        elif lim.kind == "max" and v > lim.bound:
            broken.append(f"{name}: {v} > {_bound(lim.bound)} allowed")
        elif lim.kind == "min" and v < lim.bound:
            broken.append(f"{name}: {v} < {_bound(lim.bound)} required")
    return broken


def load(paths) -> dict[str, dict]:
    """{file name: parsed JSON} for those of `paths` that exist."""
    out = {}
    for p in map(Path, paths):
        if p.is_file():
            out[p.name] = json.loads(p.read_text(encoding="utf-8"))
    return out


def report(broken: list[str], what: str, log=print) -> int:
    """Print the outcome (as GitHub annotations) and the exit code: 1 when a limit broke."""
    if not broken:
        log(f"{what}: every audit limit holds")
        return 0
    for line in broken:
        log(f"::error::{what} audit limit: {line}")
    log(f"{what}: {len(broken)} audit limit(s) broken; see scripts/audit_limits.py for each baseline")
    return 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("which", choices=("long", "history"))
    ap.add_argument("--audit", type=Path, required=True, help="the directory the audits wrote to")
    ap.add_argument("--report", type=Path, default=None, help="nse_long_report.json (long only)")
    args = ap.parse_args(argv)
    limits = LONG_LIMITS if args.which == "long" else HISTORY_LIMITS
    files = [args.audit / f for f in {lim.file for lim in limits} if f != "nse_long_report.json"]
    if args.report is not None:
        files.append(args.report)
    docs = load(files)
    if args.which == "long":
        for line in check(docs, [w for w in LONG_WARNINGS if w.file in docs]):
            print(f"::warning::long price file: a lasting step where Screener moved, not named in audit_limits.py "
                  f"(a payout or scheme the long file takes out? name it with its evidence): {line}")
        for line in check(docs, [w for w in LONG_STALE if w.file in docs]):
            print(f"::warning::long price file: SS's store has not been renewed for three weeks (see ss_sync.yml's Friday runs): {line}")
    broken = check(docs, limits)
    return report(broken, "long price file" if args.which == "long" else "NSE history")


if __name__ == "__main__":
    sys.exit(main())
