"""Splits, free shares, offers and split-offs: every day on which the printed price and ours part ways, and why.

The rows are the site's own (nse_adjusted.action_factors, which made our closes): NSE's list of actions against NSE's printed closes of
the last two years. From the day after those closes end, the nightly check of announced actions (data/corporate_actions_log.json) carries on.
A code that changed since stands under today's.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Any

import pandas as pd

from src.core.logger import logger
from src.engine.corporate_actions import LOG_PATH

TAKEN = {"applied", "date swapped", "small, applied", "rights", "demerger", "large dividend"}      # taken out of our prices
BESIDE = {"not in the money", "no move"}                                                          # announced, and the price hardly moved by it
FIRST = ("consolidation", "split", "bonus", "demerger", "scheme", "rights", "dividend")           # which one names a day with two
COLS = ["code", "date", "kind", "factor", "printed", "ours", "before", "after", "status"]
PARTS = {("VEDL", "2026-04-30"): "four parts split off"}      # a split-off of more than one company; every other is one
OLD_NOTICE = pd.Timedelta(days=6)       # the exchange can date one action twice, some days apart
LATE = pd.Timedelta(days=5)             # the nightly check names the changes of the days to come too: one a few days old still knows this one


def words(kind: str, factor: float | None, code: str = "", day=None) -> str:
    """ "1 became 20", "3 became 4", "10 became 1"; "" for what is no plain division of shares."""
    if (code, str(day)[:10]) in PARTS:
        return PARTS[code, str(day)[:10]]
    if kind not in ("split", "bonus", "consolidation") or factor is None or factor != factor or factor <= 0:
        return ""
    k = Fraction(1 / factor).limit_denominator(12)
    if abs(float(k) * factor - 1) > .01:
        return ""
    if k.denominator == 2 and k > 1:
        return f"1 became {float(k):g}"
    return f"{k.denominator} became {k.numerator}"


def first(kinds: set[str] | list[str]) -> str:
    """The one word for a day: "bonus+split" is a split, a scheme of arrangement a part split off."""
    parts = {p for k in kinds for p in k.split("+")}
    kind = next((k for k in FIRST if k in parts), min(parts))
    return "demerger" if kind == "scheme" else kind


def _one(rows: pd.DataFrame) -> dict[str, Any]:
    """Several actions of one share on one day are one change."""
    kind = first(set(rows["kind"]))
    taken = rows[rows["verdict"].isin(TAKEN)]
    factor = float(taken["bc_factor"].where(taken["verdict"] != "demerger", taken["move"]).prod()) if len(taken) else 1.0
    return {"kind": kind, "factor": factor, "move": float(rows["move"].iloc[0])}


def listed() -> bool:
    """Whether NSE's own list of changes is here, with a row in it: without it nobody knows that a share did not change."""
    from src.loaders import nse_prices
    try:
        return len(pd.read_parquet(nse_prices.DIR / "actions.parquet", columns=["symbol"])) > 0
    except (OSError, ValueError):
        return False


def checked(log: Path = LOG_PATH) -> pd.Timestamp | None:
    """The day of the last nightly check of announced changes; None when its file is not here or holds no check."""
    from src.engine.action_checks import load_announced
    on = pd.to_datetime(load_announced(log).get("checked"), errors="coerce")
    return None if pd.isna(on) else on.tz_localize(None).normalize()


def known_to(day: pd.Timestamp, log: Path = LOG_PATH) -> pd.Timestamp | None:
    """The day to which every change is known: `day` while the nightly check is here; else the day NSE's printed closes end or the day of an old check,
    whichever is later, and None without either. The pages say from when on a change may be missing."""
    on = checked(log)
    if on is not None and on >= day - LATE:
        return day
    from src.loaders import nse_prices
    path = nse_prices.closes_path()
    try:
        days = pd.read_parquet(path, columns=[]).index if path is not None and listed() else []
    except (OSError, ValueError):
        days = []
    last = max((d for d in (on, pd.Timestamp(days[-1]) if len(days) else None) if d is not None), default=None)
    return day if last is not None and last > day else last


def old_calendar(day: pd.Timestamp) -> str | None:
    """The day the calendar of board meetings was asked for, when that is more than a few days before `day`: what was announced since is not in it. None
    while it is of these days, and where its day is not known."""
    from src.engine.results_calendar import fetched_on
    on = fetched_on()
    if on is None or on >= day - LATE:
        return None
    logger.warning("New look: the calendar of board meetings (results_calendar.csv) is of %s; the pages say so.", on.date())
    return f"{on:%Y-%m-%d}"


def printed(held: dict | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(changes, NSE's printed closes under today's codes) from what nse_prices.load() holds."""
    from src.loaders import nse_adjusted as na
    from src.loaders import nse_prices as site
    from src.loaders.nse_identity import auto_renames
    if held is None:
        return pd.DataFrame(columns=COLS), pd.DataFrame()
    closes, notes = held["closes"], held["notes"]
    renames = {**auto_renames(set(closes.columns)), **(notes.get("renames") or {})}
    actions = na.basis_actions(held["actions"])
    verdicts = site._action_factors(closes, site.on_trading_symbol(actions, closes, renames))[1]
    landed: dict[str, str] = {}
    raw = site.chain_symbols(closes, renames, [], landed)
    offer = verdicts["kind"].isin(["rights", "demerger", "scheme"])      # a split the price never moved by is a second date for one that it did
    v = verdicts[(verdicts["verdict"].isin(TAKEN) | verdicts["verdict"].isin(BESIDE) & offer) & verdicts["session"].notna()].copy()
    v["code"] = [site.landed_in(landed, s) for s in v["symbol"]]
    out = []
    for (code, day), g in v.groupby(["code", "session"]):
        c, s = _one(g), raw[code].dropna()
        before = s[s.index < day]
        if day not in s.index or before.empty:
            continue
        a, b = float(before.iloc[-1]), float(s[day])
        out.append([code, day, c["kind"], c["factor"], b / a - 1, b / a / c["factor"] - 1, a, b, "ok"])
    rows = pd.DataFrame(out, columns=COLS)
    return rows, raw


def announced(rows: list[dict], after: pd.Timestamp, known: pd.DataFrame | None = None) -> pd.DataFrame:
    """The nightly check's rows from the day after `after`: ok, check, waiting (no close to compare yet), due (still to come). With `known`, the
    older ones too that it has no row for: NSE's monthly file of closes leaves some shares out (BNAGROCHEM, 16 November 2026)."""
    out = []
    for r in rows:
        day = pd.Timestamp(r.get("session") or r["ex_date"])
        if day <= after and (known is None or len(known) and ((known["code"] == r["symbol"]) & ((known["date"] - day).abs() <= OLD_NOTICE)).any()):
            continue
        factor = r.get("factor") or r.get("taken_out")
        out.append([r["symbol"], day, first(r["kinds"]), factor, r.get("printed"), r.get("ours"), None, None, r["status"]])
    return pd.DataFrame(out, columns=COLS)


def table(day: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(every change NSE's list and closes hold and the nightly check adds, those still to come too, newest first; NSE's printed closes)."""
    from src.engine.action_checks import load_announced
    from src.loaders import nse_prices
    if (on := checked()) is None or on < day - LATE:
        logger.warning("New look: the nightly check of announced changes (corporate_actions_log.json) is %s: a change of the last days may be missing.",
                       "not here" if on is None else f"of {on.date()}")
    held = nse_prices.load()
    if held is not None:
        held["closes"] = held["closes"][:day]
    rows, raw = printed(held)
    end = raw.index[-1] if len(raw) else pd.Timestamp("2000-01-01")
    more = announced(load_announced().get("rows", []), end, rows)
    if held is not None:        # announced for a day after our printed closes, and older than the nightly check looks back
        late = held["actions"]
        late = late[(late["kind"] != "dividend") & (pd.to_datetime(late["ex_date"]) > end)]
        known = {(c, d) for c, d in zip(more["code"], more["date"])}
        new = [[s, pd.Timestamp(d), first([k]), None if f != f else f, None, None, None, None, "ok" if pd.Timestamp(d) <= day else "due"]
               for s, d, k, f in late.drop_duplicates(["symbol", "ex_date", "kind"])[["symbol", "ex_date", "kind", "price_factor"]].itertuples(index=False)
               if not any(c == s and abs(pd.Timestamp(d) - x) <= OLD_NOTICE for c, x in known)]
        more = pd.concat([more, pd.DataFrame(new, columns=COLS)]) if new else more
    # a day after the figures' own is still to come, whatever tonight's check says of it; one that has come and is not checked waits
    if len(more):
        more["status"] = more["status"].replace("due", "waiting").where(more["date"] <= day, "due")
    both = pd.concat([x for x in (rows, more) if len(x)]) if len(rows) or len(more) else rows
    return both.sort_values(["date", "code"], ascending=[False, True]).reset_index(drop=True), raw
