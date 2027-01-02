"""Momentum health for each system: its own members, point in time (S217; owner, 23 Nov 2026).

The Dashboard's momentum tiles read `data/momentum_health.csv`: the Nifty 500's top fifth by our
score against the Nifty 500, from 2010. That file is the same under every system (S193 K3). The owner
chose (23 Nov 2026) "The 750's own stocks from 2021" and "B2": each system's top fifth against the
equal-weighted average of its own members, so the three read alike and none needs an index NSE does
not publish.

Membership per system, each read on the month-end that signals the month:

- 750: NSE's Nifty Total Market (the 500 and the Microcap 250), recorded from 29 Oct 2021.
- 1000: `membership_history.json`'s Nifty 1000, from 30 Oct 2026 (reconstructed until NSE's first
  list, src/engine/nifty1000_backfill.py). No earlier list exists: its record is collected from now.
- nano: the > ₹2,000 Cr list's month-ends in `data/nanocap_membership.json` (from Aug 2026), also
  collected from now.
- 500: `data/momentum_health.csv` itself, which the same monthly run writes first: no second copy (S446).

The tiles read `top` against `bench`, the equal-weighted average (`ew`), points per month.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.engine.extra_universe import SYSTEM_500, SYSTEM_750, SYSTEM_1000, SYSTEM_NANO
from src.loaders.app_pack import resolve as _pack

ROOT = Path(__file__).resolve().parents[2]
INDEX_KEY = {SYSTEM_750: "nifty_total_market", SYSTEM_1000: "nifty_1000"}
SYSTEMS = (SYSTEM_750, SYSTEM_1000, SYSTEM_NANO)
# Fewer months than this and a tile does not name a "deepest fall" or a record: the record is still
# being collected, and the tile says so (a fall in five months is not a fall "since" anything).
MIN_RECORD_MONTHS = 12
BENCH_COLUMN = "ew"


def path(system: str) -> Path:
    if system == SYSTEM_500:
        return ROOT / "data" / "momentum_health.csv"
    return ROOT / "data" / f"momentum_health_{system}.csv"


def membership(system: str) -> dict[str, Any] | None:
    if system == SYSTEM_NANO:
        # The record's own timeline (S259 item 8): this file's copy dated a list effective on 1 Nov at 31 Oct, a
        # Saturday, so the 30 Oct signal close was scored on September's list while the record used October's.
        from src.engine.systems import nano_history
        return nano_history()
    from src.engine import index_universe as iu
    return iu.index_history(INDEX_KEY[system])


def build(system: str, close: pd.DataFrame) -> pd.DataFrame:
    """One row per month the record holds: month, date, top, bottom, spread, n, qualified, ew."""
    from src.engine import index_universe as iu
    from src.engine.momentum_health import monthly_spreads

    hist = membership(system)
    if hist is None:
        return pd.DataFrame(columns=["month", "date", "top", "bottom", "spread", "n", "qualified", "ew"])
    cols = sorted(iu.ever_members(hist) & set(close.columns))
    # `first_month` filters formation month-ends, and iu.first_month is the first month the list GOVERNS (a holding
    # month): a list dated 30 Oct is valid at the 30 Oct formation, which forms November, so the record lost its
    # first month (S310 F9; the 1000 stayed empty to 31 Dec). The first formation is the first month-end on or
    # after the list's own date; a list dated a Saturday after the last session still waits for the next month-end.
    from src.engine.momentum_health import month_ends
    first = iu.first_month(hist)
    base = (hist.get("baseline") or {}).get("date")
    if base:
        formed = [d for d in month_ends(close) if pd.Timestamp(d) >= pd.Timestamp(base)]
        first = pd.Period(formed[0], freq="M") if formed else first
    return monthly_spreads(close[cols].astype("float64"), hist, first_month=first)


def read(system: str) -> pd.DataFrame | None:
    """The system's record, or None when it has none yet."""
    p = path(system)
    if not p.exists():
        return None
    try:
        frame = pd.read_csv(_pack(p))
    except (OSError, ValueError):
        return None
    return frame if len(frame) else None


def for_tiles(frame: pd.DataFrame | None) -> pd.DataFrame | None:
    """The record in the columns the tiles read (`top`, `nifty500`), the benchmark being the system's
    own equal-weighted members (B2)."""
    if frame is None or not len(frame) or BENCH_COLUMN not in frame.columns:
        return None
    return frame.assign(nifty500=frame[BENCH_COLUMN])


def month_so_far(close: pd.DataFrame, members: list[str], as_of: pd.Timestamp) -> float | None:
    """This month to `as_of`: the top fifth by score at the last month-end, equal weight, less all the
    system's members, equal weight (points). The record's rule, run on the month in progress, on
    today's members (the record reads each month-end's). Ranked among the names with a close at the
    month-end; one with no close today counts at its last close (S264 C14-012)."""
    from src.engine.momentum_health import MIN_STOCKS, TOP_FRACTION, held_return
    from src.engine.rank_history import snapshots

    px = close[[c for c in members if c in close.columns]].sort_index()
    px = px.loc[:as_of]
    if px.empty:
        return None
    first = pd.Timestamp(as_of).to_period("M").to_timestamp()
    before = px.index[px.index < first]
    if not len(before) or px.index[-1] < first:
        return None
    t0 = before[-1]
    snap = snapshots(px.loc[:t0], [t0])
    p0 = px.loc[t0]
    day = snap[snap["score"].notna() & p0.reindex(snap["symbol"].to_numpy()).notna().to_numpy()]
    scored = pd.Series(day["score"].to_numpy(), index=day["symbol"].to_numpy())
    ret = held_return(p0, px.ffill().iloc[-1], scored.index)
    if len(scored) < MIN_STOCKS:
        return None
    k = max(int(len(scored) * TOP_FRACTION), 1)
    top = scored.sort_values(ascending=False).index[:k]
    return float(ret[top].mean() - ret[scored.index].mean()) * 100


def tiles(record: pd.DataFrame | None, mtd: float | None, closed: str | None = None) -> list[tuple[str, float | None, str]]:
    """The momentum tiles from the system's own record: 12 months, the last 3, the last month, then
    the month so far. A window the record does not yet cover reads None ("–"), not a shorter window.
    `closed`: the month's name once its last close is in, for the last tile ("December", not "Month so far";
    S284 (c))."""
    import numpy as np

    d = record.dropna(subset=["top", BENCH_COLUMN]).sort_values("month") if record is not None else pd.DataFrame()

    def lead(rows: pd.DataFrame, need: int) -> float | None:
        if len(rows) < need:
            return None
        top = float(np.prod(1 + rows["top"].astype(float) / 100) - 1)
        bench = float(np.prod(1 + rows[BENCH_COLUMN].astype(float) / 100) - 1)
        return (top - bench) * 100

    last = d.iloc[-1]["month"] if len(d) else None
    # The note names the window: the tile ends at the last finished month, not today (S164, staleness audit #7).
    out = [("12 months", lead(d.tail(12), 12),
            "Top fifth of the ranking" + (f", finished months {_span(d.tail(12))}" if len(d) >= 12 else "")),
           ("Last 3 months", lead(d.tail(3), 3), _span(d.tail(3)) if len(d) >= 3 else ""),
           (pd.Period(last, freq="M").strftime("%B") if last else "Last month", lead(d.tail(1), 1), "")]
    out.append((closed or "Month so far", mtd, "Top fifth, at the last month-end"))
    return out


def _span(rows: pd.DataFrame) -> str:
    first, last = pd.Period(rows.iloc[0]["month"], freq="M"), pd.Period(rows.iloc[-1]["month"], freq="M")
    if first.year != last.year:   # "Nov 2025 to Oct 2026"; within one year "Aug to Oct"
        return f"{first.strftime('%b %Y')} to {last.strftime('%b %Y')}"
    return f"{first.strftime('%b')} to {last.strftime('%b')}"


def record_note(record: pd.DataFrame | None, system: str) -> str | None:
    """What a short record says instead of a deepest fall: None once the record is long enough."""
    n = 0 if record is None else len(record)
    if n >= MIN_RECORD_MONTHS:
        return None
    if n == 0:
        # Not a typed date: the 1000's list starts 30 Oct 2026, so its first row is November, not the
        # "December 2026" this said (S193 B).
        first = "its first finished month"
        return (f"This system’s own record begins with {first}. Its deepest fall and recovery are shown "
                f"from {MIN_RECORD_MONTHS} months.")
    since = pd.Period(record["month"].iloc[0], "M").strftime("%B %Y")
    return (f"This system’s own record is being collected from {since}: {n} month{'s' if n != 1 else ''} so far. "
            f"Its deepest fall and recovery are shown from {MIN_RECORD_MONTHS} months.")
