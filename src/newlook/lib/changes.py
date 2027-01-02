"""Splits, free shares, offers and split-offs: every day on which the printed price and ours part ways, and why.

The rows are the site's own (nse_adjusted.action_factors, which made our closes): NSE's list of actions against NSE's printed closes of
the last two years. From the day after those closes end, the nightly check of announced actions (data/corporate_actions_log.json) carries on.
A code that changed since stands under today's.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import pandas as pd

from src.core.logger import logger

ROOT = Path(__file__).resolve().parents[3]
LOG = Path("data") / "corporate_actions_log.json"
TAKEN = {"applied", "date swapped", "small, applied", "rights", "demerger", "large dividend"}      # taken out of our prices
BESIDE = {"not in the money", "no move"}                                                          # announced, and the price hardly moved by it
FIRST = ("consolidation", "split", "bonus", "demerger", "scheme", "rights", "dividend")           # which one names a day with two
COLS = ["code", "date", "kind", "factor", "printed", "ours", "before", "after", "status"]
PARTS = {("VEDL", "2026-04-30"): "four parts split off"}      # a split-off of more than one company; every other is one
# a share that ended that day though the exchange's list calls it a split-off. NSE Indices, notice of 3 December 2026: "scheme of amalgamation of Hindware Home
# Innovation Ltd. into Hindware Ltd. ... effective from December 11, 2026 (close of December 10, 2026)"
ENDED = {("HINDWAREAP", "2026-12-11"): "merged into Hindware Ltd."}
OLD_NOTICE = pd.Timedelta(days=6)       # the exchange can date one action twice, some days apart
LATE = pd.Timedelta(days=5)             # the nightly check names the changes of the days to come too: one a few days old still knows this one


def shares(factor: float | None) -> Fraction | None:
    """How many shares one became, as the exact part it was announced with (4/3: three became four); None for what is no plain division of shares."""
    if factor is None or factor != factor or factor <= 0:
        return None
    off = lambda q: abs(float(q) * factor - 1)  # noqa: E731
    k = Fraction(1 / factor).limit_denominator(12)
    if off(k) > .002 and off(whole := Fraction(1 / factor).limit_denominator(100)) < 2e-6:
        k = whole           # 17 free shares for 25: 25 became 42, not the near 3 became 5 (S415)
    return None if off(k) > .01 else k


def of_one_day(rows: list[dict]) -> dict[tuple[str, str], list[tuple[str, float]]]:
    """{(code, day): [(kind, factor), ...]} of the days on which a share was split and gave free shares too (Bosch, 23 December 2026: 10 rupees to 2, and three for
    one): from NSE's list the site holds, and from `rows`, the nightly check's, for the days after it."""
    from src.loaders import nse_prices
    from src.loaders.nse_bundle import classify_purpose
    each: dict[tuple[str, str], dict[str, float]] = {}
    try:
        a = pd.read_parquet(nse_prices.DIR / "actions.parquet", columns=["symbol", "kind", "ex_date", "price_factor"])
        for r in a[a["kind"].isin(["split", "bonus"])].itertuples():
            each.setdefault((r.symbol, str(r.ex_date)[:10]), {})[r.kind] = float(r.price_factor)
    except (OSError, ValueError):
        pass
    for r in rows:
        for what in map(classify_purpose, r.get("terms") or []):
            if what["kind"] in ("split", "bonus"):
                each.setdefault((r["symbol"], str(r.get("session") or r["ex_date"])[:10]), {})[what["kind"]] = float(what["price_factor"])
    return {k: [(kind, v[kind]) for kind in ("split", "bonus")] for k, v in each.items() if len(v) == 2 and all(f == f for f in v.values())}


def words(kind: str, factor: float | None, code: str = "", day=None) -> str:
    """ "1 became 20", "3 became 4", "10 became 1"; "" for what is no plain division of shares."""
    known = {**PARTS, **ENDED}.get((code, str(day)[:10]))
    if known:
        return known
    k = shares(factor) if kind in ("split", "bonus", "consolidation") else None
    if k is None:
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


def checked(day: pd.Timestamp, root: Path = ROOT) -> pd.Timestamp | None:
    """The day to which the nightly check of announced changes stands for everything: `day` itself while it is of these days, its own day when it is older, None
    when its file is not here."""
    from src.engine.action_checks import load_announced
    held = load_announced(root / LOG)
    on = pd.to_datetime(held.get("checked"), errors="coerce")
    return None if not held else day if pd.isna(on) or (on := on.tz_localize(None).normalize()) >= day - LATE else on


def exchange_list(root: Path = ROOT) -> tuple[list[dict], pd.Timestamp | None]:
    """(the changes of NSE's own list of the last weeks and the days to come, as rows of the nightly check that were not checked; the day the list was
    fetched). [] and None when it is not here. It stands in where the check is missing: the terms are the exchange's, whether our closes took them is open."""
    from src.engine.action_checks import KINDS
    from src.loaders.nse_bundle import classify_purpose
    nse, by = root / "data" / "reference" / "nse", {}
    try:
        on = pd.Timestamp(json.loads((nse / "MANIFEST.json").read_text(encoding="utf-8"))["fetched_at_utc"]).tz_localize(None).normalize()
        for r in json.loads((nse / "corporate_actions_recent.json").read_text(encoding="utf-8")):
            what, d = classify_purpose(str(r.get("subject") or "")), pd.to_datetime(r.get("exDate"), format="%d-%b-%Y", errors="coerce")
            if what["kind"] in KINDS and pd.notna(d):
                by.setdefault((str(r.get("symbol") or "").strip().upper(), f"{d:%Y-%m-%d}"), {})[what["kind"]] = what["price_factor"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return [], None
    return [{"symbol": s, "ex_date": d, "kinds": sorted(k), "factor": None if any(f != f for f in k.values()) else round(math.prod(k.values()), 6), "status": "waiting", "by": "exchange"}
            for (s, d), k in by.items()], on if by else None


def rows_of(day: pd.Timestamp, root: Path = ROOT) -> list[dict]:
    """The nightly check's rows; when it is missing or old, NSE's own list beside them, and a line in the log."""
    from src.engine.action_checks import load_announced
    rows, on = load_announced(root / LOG).get("rows", []), checked(day, root)
    if on == day:
        return rows
    more, listed_on = exchange_list(root)
    logger.warning("New look: the nightly check of announced changes (corporate_actions_log.json) is %s: %s.", "not here" if on is None else f"of {on.date()}",
                   "a split of the last days may be missing" if listed_on is None else f"the splits of the last days are those of NSE's list of {listed_on.date()}, not checked")
    have = {(r["symbol"], r["ex_date"]) for r in more}
    return more + [r for r in rows if (r["symbol"], r["ex_date"]) not in have]


def checked_to(day: pd.Timestamp, root: Path = ROOT) -> pd.Timestamp | None:
    """The day to which the changes are checked against the exchange's closes: `day` while the nightly check is here; else the day NSE's printed closes end
    or the day of an old check, whichever is later, and None without either."""
    on = checked(day, root)
    if on == day:
        return day
    from src.loaders import nse_prices
    path = nse_prices.closes_path()
    try:
        days = pd.read_parquet(path, columns=[]).index if path is not None and listed() else []
    except (OSError, ValueError):
        days = []
    last = max((d for d in (on, pd.Timestamp(days[-1]) if len(days) else None) if d is not None), default=None)
    return day if last is not None and last > day else last


def known_to(day: pd.Timestamp, root: Path = ROOT) -> pd.Timestamp | None:
    """The day to which every change is known, checked or not: `day` while the nightly check or NSE's own list is here. The pages say from when on a
    change may be missing."""
    last, on = checked_to(day, root), None
    if last is None or last < day:
        on = exchange_list(root)[1]
    if on is None or last is not None and on < last:
        return last
    return day if on >= day - LATE else on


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
    from src.loaders import nse_prices as site
    if held is None:
        return pd.DataFrame(columns=COLS), pd.DataFrame()
    joined = site.on_todays_codes(held["closes"], held["actions"], held["notes"], of=held.get("of"))
    verdicts, raw, landed = joined.verdicts, joined.closes, joined.landed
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
    from src.loaders import nse_prices
    held = nse_prices.load()
    if held is not None:
        every = held["closes"]
        held["closes"] = every[:day]
        if len(held["closes"]) < len(every):        # cut short: no longer what load() names
            held["of"] = None
    rows, raw = printed(held)
    end = raw.index[-1] if len(raw) else pd.Timestamp("2000-01-01")
    more = announced(rows_of(day), end, rows)
    if held is not None:        # announced for a day after our printed closes, and older than the nightly check looks back
        late = held["actions"]
        late = late[(late["kind"] != "dividend") & (pd.to_datetime(late["ex_date"]) > end)]
        known = {(c, d) for c, d in zip(more["code"], more["date"])}
        seen = "ok" if checked_to(day) == day else "waiting"
        new = [[s, pd.Timestamp(d), first([k]), None if f != f else f, None, None, None, None, seen if pd.Timestamp(d) <= day else "due"]
               for s, d, k, f in late.drop_duplicates(["symbol", "ex_date", "kind"])[["symbol", "ex_date", "kind", "price_factor"]].itertuples(index=False)
               if not any(c == s and abs(pd.Timestamp(d) - x) <= OLD_NOTICE for c, x in known)]
        more = pd.concat([more, pd.DataFrame(new, columns=COLS)]) if new else more
    # a day after the figures' own is still to come, whatever tonight's check says of it; one that has come and is not checked waits
    if len(more):
        more["status"] = more["status"].replace("due", "waiting").where(more["date"] <= day, "due")
    both = pd.concat([x for x in (rows, more) if len(x)]) if len(rows) or len(more) else rows
    both = both.assign(factor=pd.to_numeric(both["factor"]))        # one change whose size nobody named made words of the whole column, and every page that counts with it fell
    return both.sort_values(["date", "code"], ascending=[False, True]).reset_index(drop=True), raw
