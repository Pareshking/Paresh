"""The book's industry and size at every rebalance, kept (owner, 20 Nov 2026).

"Industry exposure and book by size we should record and save, it gives trend
to understand how portfolio moved over the period."

One row per (rebalance fill date, kind, name): kind "industry" (the labels that
book's cap read, `model_record.record_cap`: Nano Cap's NSE sector from the January
2027 book, the books before it keeping theirs, S226) or "size" (Large, Mid, Small,
Micro, by NSE's index lists ON THAT DATE from data/membership_history.json;
Nano Cap for the Nifty 1000's other 250 and Ultra Nano Cap outside the 1000, from 30 Oct 2026;
"Other" before then for a name in none of them). Weight is the book's weight at the fill,
in percent.

`data/book_exposure.csv` keeps every rebalance once written: `merge` adds the
dates the file lacks and never rewrites one it has, so a later change to an
index list or to an industry label does not rewrite the past. The monthly
Track Record run appends (scripts/update_track_record.py); the page reads the
file and works out only the rebalances it does not have yet (the live month).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from src.loaders.app_pack import resolve as _pack

PATH = Path(__file__).resolve().parents[2] / "data" / "book_exposure.csv"
FIELDS = ["date", "kind", "name", "weight"]
SIZES = ("Large", "Mid", "Small", "Micro", "Nano Cap", "Ultra Nano Cap", "Other")
# Nifty 100 = Nifty 50 + Next 50 is "Large", as the Dashboard's size lists. "Nano Cap" is the
# Nifty 1000's other 250 and "Ultra Nano Cap" everything outside the 1000 (owner, 23 Nov 2026),
# from the index's history, which starts 30 Oct 2026: before it, outside the four lists is
# "Other", as the kept rows say. Last, so a name in an NSE size list keeps that size.
# The one tier table (S264 C04-026): this file's size label, the Dashboard's "Book by size" label
# (src/engine/book_risk.py), NSE's list file of today in data/indices, and the index's key in
# data/membership_history.json. The two label sets are page wording and stay as they are.
SIZE_TIERS = (("Large", "Nifty 100", "ind_nifty50list.csv", "nifty_50"),
              ("Large", "Nifty 100", "ind_niftynext50list.csv", "nifty_next_50"),
              ("Mid", "Midcap 150", "ind_niftymidcap150list.csv", "nifty_midcap_150"),
              ("Small", "Smallcap 250", "ind_niftysmallcap250list.csv", "nifty_smallcap_250"),
              ("Micro", "Microcap 250", "ind_niftymicrocap250_list.csv", "nifty_microcap_250"),
              ("Nano Cap", "Nano Cap", "ind_nifty1000_list.csv", "nifty_1000"))
SIZE_INDICES = tuple((size, key) for size, _label, _file, key in SIZE_TIERS)


def books(tradebook: pd.DataFrame) -> dict[pd.Timestamp, pd.Series]:
    """Each rebalance's book: fill date -> weight by symbol (bought and kept lines)."""
    if tradebook is None or tradebook.empty or not {"Period", "Action", "Symbol", "Weight %"} <= set(tradebook.columns):
        return {}
    held = tradebook[tradebook["Action"].astype(str).str.contains("BUY|HOLD", regex=True)]
    out = {}
    for period, g in held.groupby("Period", sort=False):
        start = pd.to_datetime(str(period).split("→")[0].strip(), errors="coerce")
        if pd.isna(start):
            continue
        w = pd.to_numeric(g.set_index("Symbol")["Weight %"], errors="coerce").dropna()
        if len(w):
            out[pd.Timestamp(start)] = w.groupby(level=0).sum()
    return dict(sorted(out.items()))


def size_of(symbols, on: pd.Timestamp, membership: dict) -> dict[str, str]:
    from src.engine.membership import members_on
    out: dict[str, str] = {}
    known_1000 = False
    for label, key in SIZE_INDICES:
        hist = (membership.get("indices") or {}).get(key)
        mem = members_on(hist, on, canonical=True) if hist else None
        known_1000 = known_1000 or (key == "nifty_1000" and bool(mem))
        for s in symbols:
            if s not in out and mem and s in mem:
                out[s] = label
    rest = "Ultra Nano Cap" if known_1000 else "Other"
    return {s: out.get(s, rest) for s in symbols}


def signal_of(fill, sessions=None) -> pd.Timestamp:
    """The signal session of a book filled at `fill`: the session before it in `sessions`, as run_backtest fills on
    the session after its signal (S245); the weekday before when `sessions` holds none before it."""
    fill = pd.Timestamp(fill)
    if sessions is not None and len(sessions):
        idx = pd.DatetimeIndex(sessions)
        prior = idx[idx < fill]
        if len(prior):
            return pd.Timestamp(prior.max())
    return fill - pd.offsets.BDay(1)


def cap_labels(industry: dict[str, str], before: dict[str, dict[str, str]] | None, signal) -> dict[str, str]:
    """The labels the record's cap read at `signal`, by run_backtest's own rule (backtester._cap_map): the earliest
    `before` date after the signal answers with its map over `industry`; with none after it, `industry` (S226)."""
    if not industry:
        return industry
    day = pd.Timestamp(signal)
    for since, labels in sorted(((pd.Timestamp(k), v) for k, v in (before or {}).items() if v),
                                key=lambda kv: kv[0]):
        if day < since:
            return {**industry, **labels}
    return industry


def exposure(tradebook: pd.DataFrame, industry: dict[str, str], membership: dict,
             before: dict[str, dict[str, str]] | None = None, sessions=None) -> pd.DataFrame:
    """Each rebalance's industry and size rows. `industry` and `before` are run_backtest's `sector_map` and
    `sector_before` (model_record.record_cap), so each book reads the labels its cap read at its signal, the session
    before its fill in `sessions` (S226: Nano Cap's January 2027 book on NSE's sector, the books before it not)."""
    rows = []
    for d, w in books(tradebook).items():
        labels = cap_labels(industry, before, signal_of(d, sessions)) if before else industry
        ind = w.groupby(w.index.map(lambda s, m=labels: m.get(s, "–"))).sum()
        size = w.groupby(w.index.map(size_of(list(w.index), d, membership))).sum()
        rows += [(d, "industry", k, round(float(v), 2)) for k, v in ind.items()]
        rows += [(d, "size", k, round(float(size.get(k, 0.0)), 2)) for k in SIZES]
    return pd.DataFrame(rows, columns=FIELDS)


def load(path: Path = PATH) -> pd.DataFrame:
    """The kept exposure history, empty when there is none.

    The app-pack copy is resolved before the file is looked for: a checkout
    without the file but a pack holding it used to read as no history, and
    the page then rebuilt every past book from today's labels (S264 C04-024).
    """
    p = Path(_pack(path))
    if not p.exists():
        return pd.DataFrame(columns=FIELDS)
    f = pd.read_csv(p, parse_dates=["date"])
    return f[FIELDS]


def merge(kept: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """The kept rebalances as they are, plus the new dates only."""
    kept = kept if kept is not None else pd.DataFrame(columns=FIELDS)
    have = set(pd.to_datetime(kept["date"])) if len(kept) else set()
    add = new[~pd.to_datetime(new["date"]).isin(have)] if len(new) else new
    out = pd.concat([kept, add], ignore_index=True) if len(add) else kept.copy()
    return out.sort_values(["date", "kind", "weight"], ascending=[True, True, False]).reset_index(drop=True)


def save(frame: pd.DataFrame, path: Path = PATH) -> None:
    f = frame.copy()
    f["date"] = pd.to_datetime(f["date"]).dt.strftime("%Y-%m-%d")
    f.to_csv(path, index=False)
