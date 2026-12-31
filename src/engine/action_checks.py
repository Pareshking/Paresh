"""Did each announced split, bonus, rights issue or demerger reach our prices? (S325, owner, 24 Dec 2026)

NSE's list names the action weeks ahead (scripts/sync_nse_reference.py). On its ex-date NSE's own close drops by the
announced ratio. Our price is right when its move that day is NSE's with the ratio taken out: SBCL, bonus 2:1, ex
24 Dec 2026, printed 1,165.40 then 385.40 (-66.9%), which is -0.8% once each old share counts as three.

The check is independent of how the price was corrected. Whether the source sent an adjusted history or our own rule
rescaled it (corporate_actions.adjust_prices), the same comparison is made with NSE's printed closes.

`announced_checks` is pure: frames in, rows out. scripts/check_corporate_actions.py runs it each night and stores the
rows in data/corporate_actions_log.json ("announced"); Configuration's Data health reads them.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.engine.corporate_actions import ANNOUNCED_MOVE, LOG_PATH, adjust_prices
from src.loaders.app_pack import resolve as _pack

KINDS = ("split", "consolidation", "bonus", "bonus_preference", "rights", "demerger", "scheme")
DAYS_BACK, DAYS_AHEAD = 45, 21      # NSE's list as we download it (sync_nse_reference.CA_DAYS, CA_DAYS_AHEAD)
AGREE = 0.005                       # the three-source vote's rule: moves within 0.5 points are the same move

# due      the ex-date is after our last session
# waiting  it cannot be checked: NSE's close or ours for that session is not in, or the ratio is not known
# ok       our move that day is NSE's with the action taken out
# check    it is not
DUE, WAITING, OK, CHECK = "due", "waiting", "ok", "check"


NSE_RECENT = LOG_PATH.parent / "reference" / "nse" / "corporate_actions_recent.json"


def announced_list(path: Path = NSE_RECENT) -> pd.DataFrame:
    """NSE's announced actions, DAYS_BACK to DAYS_AHEAD of this morning, in actions.parquet's columns.

    Raises OSError or ValueError when it cannot be read: each caller says so in its own words."""
    from src.loaders.nse_bundle import classify_purpose

    rows = json.loads(Path(_pack(path)).read_text(encoding="utf-8"))
    out = []
    for r in rows if isinstance(rows, list) else []:
        info = classify_purpose(str(r.get("subject", "")))
        out.append({"symbol": str(r.get("symbol", "")).strip().upper(), "series": r.get("series"),
                    "kind": info["kind"], "ex_date": pd.to_datetime(r.get("exDate"), format="%d-%b-%Y", errors="coerce"),
                    "purpose": str(r.get("subject", "")), "price_factor": info["price_factor"]})
    return pd.DataFrame(out, columns=["symbol", "series", "kind", "ex_date", "purpose", "price_factor"])


def _step(s: pd.Series | None, ex: pd.Timestamp) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """(the last session before `ex`, the first on or after it) with a close of ours, or None without both."""
    if s is None:
        return None
    s = pd.to_numeric(s, errors="coerce").dropna()
    before, after = s.index[s.index < ex], s.index[s.index >= ex]
    return (before[-1], after[0]) if len(before) and len(after) else None


def _move(s: pd.Series | None, days: tuple[pd.Timestamp, pd.Timestamp]) -> float:
    """The close of the second day over the first's; nan when either is missing."""
    if s is None or not set(days) <= set(s.index):
        return np.nan
    first, second = (float(s.at[d]) for d in days)
    return second / first if first > 0 else np.nan


def _col(frame: pd.DataFrame | None, symbol: str) -> pd.Series | None:
    return frame[symbol] if frame is not None and symbol in frame.columns else None


def _ratios(verdicts: pd.DataFrame) -> dict[tuple[str, pd.Timestamp], float]:
    """{(symbol, ex-date): the announced ratio, nan when it cannot be known}: a rights issue whose issue price the
    list does not give, or a split or bonus NSE's own price did not move by. Several actions on one day multiplied. A rights issue's is the
    theoretical ex-rights price over the last close (nse_adjusted.rights_factor). Dividends are left out: ours stay
    in the price, as in the ranking."""
    used = verdicts[verdicts["verdict"].isin(["applied", "date swapped", "small, applied", "rights"])]
    known = {k: float(v) for k, v in used.groupby(["symbol", "date"])["bc_factor"].prod().items()}
    unsure = verdicts[verdicts["verdict"].isin(["no terms", "no move"]) & (verdicts["kind"] != "dividend")
                      & ~verdicts["kind"].isin(["demerger", "scheme"])]
    return known | dict.fromkeys(zip(unsure["symbol"], unsure["date"]), np.nan)


def _agrees(ours: float, printed: float, factor: float, demerger: bool) -> bool:
    """Is `ours` the printed move with the action taken out?"""
    if demerger:
        # NSE gives no ratio. A fall under 15% cannot be told from an ordinary day; a larger one must be gone.
        return abs(printed - 1) < ANNOUNCED_MOVE or abs(ours - 1) < abs(ours - printed)
    return abs(ours - printed / factor) <= AGREE


def announced_checks(actions: pd.DataFrame | None, closes: pd.DataFrame, nse_closes: pd.DataFrame | None,
                     events: list[dict[str, Any]], today: pd.Timestamp, *, back: int = DAYS_BACK,
                     ahead: int = DAYS_AHEAD) -> list[dict[str, Any]]:
    """One row per stock and ex-date in the window, newest first, for the stocks `closes` holds.

    actions: NSE's list (check_corporate_actions.nse_actions). closes: our price store, before our own rule.
    nse_closes: NSE's printed closes, dates x symbols. events: the sessions our rule rescales (load_events)."""
    from src.loaders.nse_adjusted import action_factors

    if actions is None or actions.empty or closes.empty:
        return []
    today = pd.Timestamp(today).normalize()
    a = actions[actions["kind"].isin(KINDS) & actions["ex_date"].between(today - pd.Timedelta(days=back),
                                                                          today + pd.Timedelta(days=ahead))
                & actions["symbol"].isin(closes.columns)].copy()
    if a.empty:
        return []
    a["_f"] = pd.to_numeric(a["price_factor"], errors="coerce").round(6)
    a = a.drop_duplicates(["symbol", "ex_date", "kind", "_f"])
    names = sorted(set(a["symbol"]))
    held = [s for s in names if nse_closes is not None and s in nse_closes.columns]
    # Every kind of row, not the window's alone: a rights issue's face value is read off the stock's other rows.
    ratios = _ratios(action_factors(nse_closes[held], actions[actions["symbol"].isin(held)])[1]) if held else {}
    ours, applied = adjust_prices(closes[names], events)
    by_rule = {(e["symbol"], str(e["date"])) for e in applied}
    last = closes.index.max()
    rows = []
    for (symbol, ex), g in a.groupby(["symbol", "ex_date"], sort=False):
        row = {"symbol": symbol, "ex_date": f"{ex:%Y-%m-%d}", "kinds": sorted(set(g["kind"])),
               "terms": [" ".join(str(p).split()) for p in g["purpose"]],
               "factor": round(float(g["_f"].prod()), 6) if g["_f"].notna().all() else None}
        days = _step(_col(ours, symbol), ex)
        printed = _move(_col(nse_closes, symbol), days) if days else np.nan
        no_ratio = bool({"demerger", "scheme"} & set(row["kinds"]))
        factor = 1.0 if no_ratio else ratios.get((symbol, ex), 1.0)
        if ex > last:
            row["status"] = DUE
        elif days is None or not np.isfinite(printed) or not np.isfinite(factor):
            row["status"] = WAITING
        else:
            move = _move(ours[symbol], days)
            # Six places: the Data page rounds once, to one decimal of a per cent. Four places first read S. P. Apparels
            # -78.2470% as -0.7825, then "-78.3%" (S351 row 19).
            row.update(session=f"{days[1]:%Y-%m-%d}", printed=round(printed - 1, 6), ours=round(move - 1, 6),
                       by="rule" if (symbol, f"{days[1]:%Y-%m-%d}") in by_rule else "source",
                       status=OK if _agrees(move, printed, factor, no_ratio) else CHECK)
            if not no_ratio and factor != 1:
                row["taken_out"] = round(factor, 6)
        rows.append(row)
    return sorted(rows, key=lambda r: (r["ex_date"], r["symbol"]), reverse=True)


_FACE = re.compile(r"(?:RS|RE)\.?\s*([\d.]+).*?TO\s*(?:RS|RE)\.?\s*([\d.]+)", re.IGNORECASE)
_RATIO = re.compile(r"(\d+)\s*:\s*(\d+)")


def _whole(x: float) -> str:
    return f"{x:.0f}" if abs(x - round(x)) < 1e-6 else f"{x:g}"


def label(row: dict[str, Any]) -> str:
    """The action in a reader's words: "Bonus 3:1 and split 5 for 1", "Rights issue 2:7", "Demerger"."""
    parts = []
    for text in row.get("terms") or []:
        face, ratio = _FACE.search(text.replace("/-", " ")), _RATIO.search(text)
        up = text.upper()
        if face:
            old, new = float(face.group(1)), float(face.group(2))
            parts.append(f"split {_whole(old / new)} for 1" if old > new else f"consolidation 1 for {_whole(new / old)}")
        elif "RIGHT" in up or "RHT" in up:
            parts.append("rights issue" + (f" {ratio.group(1)}:{ratio.group(2)}" if ratio else ""))
        elif "BONUS" in up:
            parts.append("bonus" + (f" {ratio.group(1)}:{ratio.group(2)}" if ratio else ""))
    if not parts:
        parts = [k.replace("_", " ") for k in row.get("kinds") or ["corporate action"]]
    said = " and ".join(dict.fromkeys(parts))
    return said[:1].upper() + said[1:]


def scaling(row: dict[str, Any]) -> str:
    """What the action does to the older prices, when NSE's ratio is a whole number: "older prices ÷ 5"; else ""."""
    f = row.get("factor")
    if not f or f == 1:
        return ""
    up = f > 1
    n = f if up else 1 / f
    return f"older prices {'×' if up else '÷'}\u00a0{_whole(round(n, 4))}"


def night_lines(rows: list[dict[str, Any]], session: pd.Timestamp) -> list[str]:
    """What the night's log says: a line for each action whose ex-date `session` was the first to trade, and a
    warning for each that did not reach our prices."""
    out = []
    for r in rows:
        name = f"{r['symbol']}, {label(r)}, ex {pd.Timestamp(r['ex_date']):%-d %b %Y}"
        if r["status"] == CHECK:
            out.append(f"::warning::{name}: did NOT reach our prices. NSE printed {r['printed']:+.1%}, ours moved "
                       f"{r['ours']:+.1%}")
        elif r["status"] == OK and r["session"] == f"{session:%Y-%m-%d}":
            how = "taken out by our own rule" if r["by"] == "rule" else "adjusted at the source"
            out.append(f"✓ {name}: {how}. NSE printed {r['printed']:+.1%}, ours moved {r['ours']:+.1%}")
        elif r["status"] == WAITING:
            out.append(f"→ {name}: not checked (no NSE close for that day, or its terms are not in NSE's list)")
    return out


def load_announced(path: str | Path = LOG_PATH) -> dict[str, Any]:
    """{"checked": date, "rows": [...], "rule_now": n} as the last night's run stored it; {} before the first."""
    try:
        got = json.loads(Path(_pack(path)).read_text(encoding="utf-8")).get("announced")
    except (OSError, ValueError, AttributeError):
        return {}
    return got if isinstance(got, dict) and isinstance(got.get("rows"), list) else {}
